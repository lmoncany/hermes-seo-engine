#!/usr/bin/env python3
"""Competitor + authority intelligence: answer WHY someone outranks the client.

Three jobs, each independently useful:
  --serp "<keyword>"   who actually ranks, and what kind of page it is
  --authority a,b,c    backlink profile of the client vs named competitors
  --diagnose "<kw>"    both, plus a verdict on whether content can win

Costs (observed 2026-12): SERP ~$0.0004/call, backlinks ~$0.0067/domain.

Usage
-----
  compete.py --client safenet --diagnose "installateur alarme bordeaux"
  compete.py --client safenet --authority "verisure.fr,securitas.fr"
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.parse

CLIENTS_PATH = os.environ.get(
    "SEO_CLIENTS_PATH", "/root/.hermes/seo-clients/clients.json"
)

# Pages that rank but that a normal business site does not compete with
# head-on: directories, marketplaces, social networks, map listings.
AGGREGATORS = (
    "pagesjaunes.fr", "118712.fr", "mappy.com", "yelp.", "instagram.com",
    "facebook.com", "linkedin.com", "youtube.com", "tripadvisor.",
    "travaux.com", "123secu.fr", "booking.com", "expedia.", "getyourguide.",
    "viator.com", "reddit.com", "quora.com", "amazon.", "wikipedia.org",
    "google.com", "pinterest.", "tiktok.com", "x.com", "twitter.com",
)


def load_client(slug):
    reg = json.load(open(CLIENTS_PATH))
    if slug not in reg:
        known = ", ".join(sorted(k for k in reg if not k.startswith("_")))
        sys.exit(f"unknown client '{slug}'. known: {known}")
    c = reg[slug]
    if c.get("status", "").startswith("BLOCKED") and "--force" not in sys.argv:
        print(f"!! {slug} IS BLOCKED: {c['status']}", file=sys.stderr)
        sys.exit(2)
    return c


def treg(args, payload=None, timeout=200):
    cmd = ["treg", "--json", "call"] + args
    if payload is not None:
        cmd += ["--data", json.dumps(payload)]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if p.returncode != 0:
        print(f"  ! treg failed: {p.stderr.strip()[:200]}", file=sys.stderr)
        return None, 0
    try:
        d = json.loads(p.stdout)
    except json.JSONDecodeError:
        print(f"  ! unparseable: {p.stdout[:200]}", file=sys.stderr)
        return None, 0
    tr = d.get("result", {})
    tr = tr.get("_treg", {}) if isinstance(tr, dict) else {}
    cost = tr.get("charged_micro") or d.get("_treg", {}).get("charged_micro") or 0
    return d, cost


def host(url):
    try:
        return urllib.parse.urlparse(url).netloc.lower().replace("www.", "")
    except Exception:
        return ""


def serp(keyword, country, language, limit=10):
    d, cost = treg(
        ["treg.google.serp.organic", "--method", "POST"],
        {"q": keyword, "country": country, "language": language, "limit": limit},
    )
    if not d:
        return [], 0
    out = d.get("result", {}).get("output", {}) or {}
    rows = out.get("results") or []
    return [
        {"pos": i, "url": r.get("url") or r.get("link") or "",
         "title": r.get("title", "")}
        for i, r in enumerate(rows, 1)
    ], cost


def backlinks(domain):
    d, cost = treg(
        ["treg.web.backlinks.summary", "--method", "POST"], {"target": domain}
    )
    if not d:
        return None, 0
    s = (d.get("result", {}).get("output", {}) or {}).get("summary", {}) or {}
    return {
        "domain": domain,
        "referring_domains": s.get("root_domains_to_root_domain")
        or s.get("root_domains_to_subdomain")
        or s.get("root_domains_to_page"),
        "backlinks": s.get("external_pages_to_root_domain")
        or s.get("pages_to_root_domain"),
        "nofollow_domains": s.get("nofollow_root_domains_to_subdomain"),
        "last_crawled": s.get("last_crawled"),
        "http_code": s.get("http_code"),
    }, cost


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--client", required=True)
    ap.add_argument("--serp")
    ap.add_argument("--authority", help="comma-separated competitor domains")
    ap.add_argument("--diagnose", help="keyword: run SERP + authority + verdict")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--locale", help="override client serpstat db, e.g. g_uk, g_fr")
    ap.add_argument("--language", help="override SERP language, e.g. en, fr")
    a = ap.parse_args()

    c = load_client(a.client)
    se = a.locale or c.get("serpstat_db", "g_us")
    country = (se.split("_")[-1]) or "us"
    language = a.language or (c.get("language", "en").split(",")[0].strip() or "en")
    client_host = host(c["domain"])
    spent = 0

    kw = a.diagnose or a.serp
    rows = []
    if kw:
        rows, cost = serp(kw, country, language)
        spent += cost
        print(f"== SERP :: {kw!r} ({country}/{language})\n")
        aggs, real, client_pos = 0, [], None
        for r in rows:
            h = host(r["url"])
            is_agg = any(x in h for x in AGGREGATORS)
            tag = "[directory]" if is_agg else "           "
            mine = "  <== CLIENT" if h == client_host else ""
            print(f"  {r['pos']:2d} {tag} {h[:42]:44s}{mine}")
            if is_agg:
                aggs += 1
            else:
                real.append(h)
            if h == client_host:
                client_pos = r["pos"]
        print()
        print(f"  directories/marketplaces in top {len(rows)}: {aggs}")
        print(f"  real competitor sites: {len(set(real))}")
        if client_pos:
            print(f"  client ranks at position {client_pos}")
        else:
            print("  client NOT in top results")
        print()
        if rows and aggs >= len(rows) * 0.6:
            print("  >> VERDICT: directory-dominated SERP. A content page will")
            print("     struggle regardless of quality. The winning move is")
            print("     presence IN those directories plus Google Business")
            print("     Profile and local signals — not another blog post.\n")
        elif rows:
            print("  >> VERDICT: real sites rank here. Content and authority")
            print("     can win. Compare backlink profiles below.\n")

    comps = []
    if a.authority:
        comps = [d.strip() for d in a.authority.split(",") if d.strip()]
    elif a.diagnose:
        seen = []
        for r in rows:
            h = host(r["url"])
            if h and h != client_host and not any(x in h for x in AGGREGATORS):
                if h not in seen:
                    seen.append(h)
        comps = seen[:3]

    if comps:
        print(f"== authority :: {client_host} vs {len(comps)} competitor(s)\n")
        targets = [client_host] + comps
        results = []
        for t in targets:
            r, cost = backlinks(t)
            spent += cost
            if r:
                results.append(r)
        for r in results:
            mine = "  <== CLIENT" if r["domain"] == client_host else ""
            print(
                f"  {r['domain'][:34]:36s} ref_domains={str(r['referring_domains']):>6s} "
                f"backlinks={str(r['backlinks']):>7s} crawled={r['last_crawled']}{mine}"
            )
        print()
        me = next((r for r in results if r["domain"] == client_host), None)
        others = [r for r in results if r["domain"] != client_host]
        if me and others and me["referring_domains"]:
            best = max(
                others, key=lambda r: r["referring_domains"] or 0
            )
            if (best["referring_domains"] or 0) > (me["referring_domains"] or 0) * 2:
                print(
                    f"  >> {best['domain']} has {best['referring_domains']} referring "
                    f"domains vs the client's {me['referring_domains']}."
                )
                print("     This is an authority gap, not a content gap. Better")
                print("     copy alone will not close it — link acquisition will.\n")
            else:
                print("  >> Authority is comparable. Content quality and intent")
                print("     match are the deciding factors; this is winnable.\n")
        if me and me.get("http_code") and me["http_code"] >= 400:
            print(
                f"  !! the backlink crawler last saw HTTP {me['http_code']} on "
                f"{me['domain']} ({me['last_crawled']}) — check availability\n"
            )

    if not kw and not comps:
        ap.error("give --serp, --authority or --diagnose")

    print(f"== settled treg spend this run: ${spent/1_000_000:.4f}")


if __name__ == "__main__":
    main()
