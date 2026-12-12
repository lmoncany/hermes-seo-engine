#!/usr/bin/env python3
"""Build a cached link + structure map for an SEO client.

Solves the two things that waste the most tool calls per article:
  1. re-discovering the site's URL structure from scratch
  2. writing internal links that 301 (or 404) because the real path
     is nested under a parent

Writes /root/.hermes/seo-clients/cache/<slug>.json containing every
public URL with its FINAL resolved location and status, plus (for
WordPress) category ids and recent-post context.

Usage
-----
  sitemap.py --client safenet              # build/refresh the cache
  sitemap.py --client safenet --resolve    # also HEAD every URL (slower, authoritative)
  sitemap.py --client safenet --find alarme   # query the cache, no network
"""
import argparse
import base64
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse

CLIENTS_PATH = os.environ.get(
    "SEO_CLIENTS_PATH", "/root/.hermes/seo-clients/clients.json"
)
CACHE_DIR = os.environ.get("SEO_CACHE_DIR", "/root/.hermes/seo-clients/cache")


def load_client(slug, allow_blocked=False):
    reg = json.load(open(CLIENTS_PATH))
    if slug not in reg:
        known = ", ".join(sorted(k for k in reg if not k.startswith("_")))
        sys.exit(f"unknown client '{slug}'. known: {known}")
    c = reg[slug]
    if c.get("status", "").startswith("BLOCKED") and not allow_blocked:
        print(f"!! {slug} IS BLOCKED: {c['status']}", file=sys.stderr)
        print(f"!! {c.get('notes','')}", file=sys.stderr)
        print("!! Re-run with --force to map it anyway.", file=sys.stderr)
        sys.exit(2)
    return c


def sh(cmd, timeout=90):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    return p.stdout


def wp_auth_header(client):
    """Read the Basic auth header out of the Hermes MCP config. Never echo it."""
    cfg = client.get("auth_from_config")
    if not cfg:
        return None
    path, key = cfg["path"], cfg["mcp_key"]
    txt = open(path).read()
    block = re.search(
        rf"{re.escape(key)}:(.*?)(?=\n\s{{0,2}}\w[\w-]*:\s*\n|\n\w|\Z)", txt, re.S
    )
    if not block:
        return None
    m = re.search(r"Authorization:\s*(\S+\s*\S*)", block.group(1))
    return m.group(1).strip() if m else None


def wp_collect(client, auth):
    base = client["wp_api"].rstrip("/")
    hdr = f'-H "Authorization: {auth}"' if auth else ""
    out = {"pages": [], "posts": [], "categories": [], "post_types": []}

    for kind, per in (("pages", 100), ("posts", 100)):
        page = 1
        while page <= 5:
            raw = sh(
                f'curl -s {hdr} "{base}/wp/v2/{kind}'
                f'?per_page={per}&page={page}&status=publish'
                f'&_fields=id,slug,link,title,categories,date"'
            )
            try:
                batch = json.loads(raw)
            except json.JSONDecodeError:
                break
            if not isinstance(batch, list) or not batch:
                break
            for it in batch:
                out[kind].append(
                    {
                        "id": it["id"],
                        "slug": it["slug"],
                        "url": it["link"],
                        "title": re.sub(r"<[^>]+>", "", it["title"]["rendered"]),
                        "categories": it.get("categories", []),
                        "date": (it.get("date") or "")[:10],
                    }
                )
            if len(batch) < per:
                break
            page += 1

    raw = sh(f'curl -s {hdr} "{base}/wp/v2/categories?per_page=100&_fields=id,name,slug,count"')
    try:
        out["categories"] = json.loads(raw)
    except json.JSONDecodeError:
        pass

    raw = sh(f'curl -s {hdr} "{base}/wp/v2/types"')
    try:
        out["post_types"] = sorted(json.loads(raw).keys())
    except Exception:
        pass
    return out


def sitemap_collect(client):
    """Static sites (Astro/Next/Hugo): read the XML sitemap."""
    urls, seen = [], set()
    sm_cfg = client.get("sitemap") or "/sitemap.xml"
    # The registry may hold either a full URL or a path relative to the domain.
    if sm_cfg.startswith(("http://", "https://")):
        start = sm_cfg
    else:
        start = client["domain"].rstrip("/") + "/" + sm_cfg.lstrip("/")

    # A SPA catch-all serves index.html for every path, including the sitemap
    # URL. Detect that before building a map full of duplicate homepages.
    # But a CDN rate limiter also answers with HTML, and that is NOT a
    # catch-all — calling it one produces a false "site cannot rank" verdict.
    CHALLENGE = ("vercel security checkpoint", "security checkpoint",
                 "just a moment", "attention required", "cf-browser-verification",
                 "checking your browser")

    def fetch_sitemap(url, tries=4):
        """A CDN challenge is transient. Retry with backoff before judging."""
        delay = 20
        for attempt in range(tries):
            body = sh(f'curl -sL --max-time 25 "{url}"')
            low = body.lower()
            if "<urlset" in low or "<sitemapindex" in low:
                return body, None
            if any(c in low for c in CHALLENGE):
                if attempt < tries - 1:
                    print(f"   CDN challenge on {url}; retrying in {delay}s "
                          f"({attempt + 1}/{tries - 1})")
                    time.sleep(delay)
                    delay *= 2
                    continue
                return body, "challenge"
            return body, "not-xml"
        return "", "challenge"

    probe, problem = fetch_sitemap(start)
    if problem == "challenge":
        sys.exit(
            f"!! {start} kept returning a CDN challenge page after retries.\n"
            "!! This is a rate limiter, NOT evidence of a crawlability problem.\n"
            "!! Wait several minutes and retry. Do not report it as a defect."
        )
    if probe.lstrip()[:200].lower().lstrip().startswith("<!doctype html") or (
        "<html" in probe[:400].lower() and "<urlset" not in probe[:2000].lower()
        and "<sitemapindex" not in probe[:2000].lower()
    ):
        sys.exit(
            f"!! {start} returned HTML, not XML.\n"
            "!! The site is almost certainly a SPA catch-all serving index.html\n"
            "!! for every path. There are no distinct URLs to map or rank.\n"
            "!! This needs prerendering/SSR and a real sitemap before SEO work."
        )

    queue = [start]
    while queue and len(urls) < 3000:
        sm = queue.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        xml, _ = fetch_sitemap(sm)
        subs = re.findall(r"<sitemap>.*?<loc>(.*?)</loc>", xml, re.S)
        queue += [s.strip() for s in subs]
        if subs:
            continue
        for loc in re.findall(r"<url>.*?<loc>(.*?)</loc>", xml, re.S):
            loc = loc.strip()
            path = urllib.parse.urlparse(loc).path
            urls.append({"url": loc, "slug": path.strip("/").split("/")[-1] or "home",
                         "path": path})

    if not urls:
        # An empty map is never a real result for a live site. Writing a
        # 0-page cache silently is how a "site has no pages" claim gets made.
        sys.exit(
            f"!! parsed 0 URLs from {start}.\n"
            "!! The sitemap was unreachable, challenged by a CDN, or not XML.\n"
            "!! Refusing to write an empty cache. Investigate before planning."
        )
    return {"pages": urls, "posts": [], "categories": [], "post_types": []}


def resolve(entries, concurrency=8):
    """HEAD each URL, record the FINAL url + status. Flags 301s before you link."""
    import concurrent.futures

    def one(e):
        out = sh(
            f'curl -s -o /dev/null -L --max-time 15 '
            f'-w "%{{http_code}} %{{url_effective}} %{{num_redirects}}" "{e["url"]}"',
            timeout=25,
        ).split()
        if len(out) >= 3:
            e["status"] = int(out[0])
            e["final_url"] = out[1]
            e["redirects"] = int(out[2])
            e["canonical_ok"] = e["redirects"] == 0 and e["status"] == 200
        return e

    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as ex:
        return list(ex.map(one, entries))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--client", required=True)
    ap.add_argument("--resolve", action="store_true")
    ap.add_argument("--find")
    ap.add_argument("--force", action="store_true", help="map a BLOCKED client anyway")
    a = ap.parse_args()

    os.makedirs(CACHE_DIR, exist_ok=True)
    cache_file = os.path.join(CACHE_DIR, f"{a.client}.json")

    if a.find:
        if not os.path.exists(cache_file):
            sys.exit("no cache yet — run without --find first")
        data = json.load(open(cache_file))
        q = a.find.lower()
        hits = [
            e
            for e in data["pages"] + data["posts"]
            if q in e.get("slug", "").lower()
            or q in e.get("title", "").lower()
            or q in e.get("url", "").lower()
        ]
        for e in hits[:40]:
            fu = e.get("final_url", e["url"])
            st = e.get("status", "?")
            if st != 200:
                warn = f"  <-- BROKEN ({st}) do not link"
            elif e.get("redirects", 0) > 0:
                warn = "  <-- link THIS resolved url (source redirects)"
            else:
                warn = ""
            print(f"{st} {fu}{warn}")
        if not hits:
            print("(no match)")
        return

    c = load_client(a.client, allow_blocked=a.force)
    kind = c.get("platform", "wordpress")
    print(f"== mapping {a.client} ({c['domain']}) platform={kind}")

    if kind == "wordpress":
        auth = wp_auth_header(c)
        print(f"   auth: {'loaded from config' if auth else 'anonymous'}")
        data = wp_collect(c, auth)
    else:
        data = sitemap_collect(c)

    data["client"] = a.client
    data["domain"] = c["domain"]
    data["platform"] = kind

    if a.resolve:
        targets = data["pages"] + data["posts"]
        print(f"   resolving {len(targets)} urls...")
        resolve(targets)
        bad = [e for e in targets if not e.get("canonical_ok", True)]
        data["redirect_warnings"] = [
            {"from": e["url"], "to": e.get("final_url"), "status": e.get("status")}
            for e in bad
        ]
        print(f"   {len(bad)} url(s) do not serve 200 directly — recorded")

    from datetime import datetime, timezone

    data["built_at"] = datetime.now(timezone.utc).isoformat()
    json.dump(data, open(cache_file, "w"), ensure_ascii=False, indent=1)
    print(
        f"== wrote {cache_file}: {len(data['pages'])} pages, "
        f"{len(data['posts'])} posts, {len(data['categories'])} categories"
    )
    if data.get("categories"):
        print("   categories: " + ", ".join(
            f"{x['name']}={x['id']}" for x in data["categories"][:12]
        ))


if __name__ == "__main__":
    main()
