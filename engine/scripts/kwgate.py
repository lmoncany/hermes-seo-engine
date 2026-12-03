#!/usr/bin/env python3
"""Keyword gate: run BEFORE drafting any SEO article, for any client.

Pulls (a) real search volume/difficulty via treg, (b) the client's own
Search Console striking-distance queries, then prints a VERDICT telling
you whether the topic is an SEO play, a brand/seasonal play, or a trap.

Usage
-----
  kwgate.py --client acme-wp --keywords "cambriolage entreprise,prevention cambriolage"
  kwgate.py --client acme-static --keywords "lake garda in march" --locale g_uk
  kwgate.py --client acme-wp --ideas "prevention cambriolage"   # expand a seed
  kwgate.py --client acme-wp --striking                          # GSC only, no spend

Costs (settled, observed 2026-12): volume ~$0.0005/keyword found,
ideas ~$0.0135/seed, Search Console free. Nothing is called without a flag.
"""
import argparse
import json
import os
import subprocess
import sys

CLIENTS_PATH = os.environ.get(
    "SEO_CLIENTS_PATH", "/root/.hermes/seo-clients/clients.json"
)


def load_client(slug):
    if not os.path.exists(CLIENTS_PATH):
        sys.exit(f"no client registry at {CLIENTS_PATH} — see skill README")
    reg = json.load(open(CLIENTS_PATH))
    if slug not in reg:
        known = ", ".join(sorted(k for k in reg if not k.startswith("_")))
        sys.exit(f"unknown client '{slug}'. known: {known}")
    c = reg[slug]
    if c.get("status", "").startswith("BLOCKED"):
        print(f"!! {slug} IS BLOCKED: {c['status']}", file=sys.stderr)
        print(f"!! {c.get('notes','')}", file=sys.stderr)
        print(
            "!! Fix the blocker before spending on keyword data. "
            "Re-run with --force to override.",
            file=sys.stderr,
        )
        if "--force" not in sys.argv:
            sys.exit(2)
    if c.get("gsc_access", "").startswith("siteUnverifiedUser") or not c.get(
        "gsc_property"
    ):
        print(
            f"   note: no verified Search Console access for {slug} — "
            "striking-distance data will be empty",
            file=sys.stderr,
        )
    return c


def treg(args, payload=None):
    cmd = ["treg", "--json", "call"] + args
    if payload is not None:
        cmd += ["--data", json.dumps(payload)]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if p.returncode != 0:
        print(f"  ! treg failed: {p.stderr.strip()[:300]}", file=sys.stderr)
        return None
    try:
        return json.loads(p.stdout)
    except json.JSONDecodeError:
        print(f"  ! unparseable treg output: {p.stdout[:300]}", file=sys.stderr)
        return None


def volume(keywords, se):
    body = {
        "method": "SerpstatKeywordProcedure.getKeywordsInfo",
        "id": "1",
        "params": {"keywords": keywords, "se": se},
    }
    d = treg(["serpstat.google.keywords.volume", "--method", "POST"], body)
    if not d:
        return [], 0
    rows = d.get("result", {}).get("result", {}).get("data", [])
    return rows, d.get("_treg", {}).get("charged_micro", 0)


def ideas(seed, se, limit=50):
    body = {
        "method": "SerpstatKeywordProcedure.getRelatedKeywords",
        "id": "1",
        "params": {"keyword": seed, "se": se, "page_size": limit},
    }
    d = treg(["serpstat.google.keywords.ideas", "--method", "POST"], body)
    if not d:
        return [], 0
    rows = d.get("result", {}).get("result", {}).get("data", [])
    return rows, d.get("_treg", {}).get("charged_micro", 0)


def striking(site, start, end, low=8.0, high=25.0, rowlimit=250):
    body = {
        "startDate": start,
        "endDate": end,
        "dimensions": ["query"],
        "rowLimit": rowlimit,
    }
    d = treg(
        [
            "google-search-console.performance",
            "--method",
            "POST",
            "--query",
            f"siteUrl={site}",
        ],
        body,
    )
    if not d:
        return []
    rows = d.get("result", {}).get("rows", [])
    hits = [r for r in rows if low <= r["position"] <= high]
    return sorted(hits, key=lambda r: -r["impressions"])


def verdict(rows, requested):
    """Classify each requested keyword. Returns (lines, has_seo_play)."""
    found = {r["keyword"].lower(): r for r in rows}
    lines, seo_play = [], False
    for kw in requested:
        r = found.get(kw.lower())
        if not r:
            lines.append(
                f"  ZERO-VOLUME  {kw!r} — no recorded volume. "
                "NOT an SEO target. Brand/seasonal/newsletter content only."
            )
            continue
        v = r.get("region_queries_count") or 0
        diff = r.get("difficulty")
        cpc = r.get("cost") or 0
        types = r.get("types") or []
        lang = r.get("lang")
        flags = []
        if "kn_graph_card" in types or "news" in types:
            flags.append("NEWS/ENTITY SERP — likely wrong intent, check manually")
        if "ai_overview" in types:
            flags.append("AI Overview present — GEO/citation opportunity")
        if lang and lang != "fr" and "g_fr" in str(types):
            flags.append(f"provider reports lang={lang}")
        if cpc >= 2:
            flags.append(f"high commercial value (CPC {cpc:.2f})")
        if v >= 50 and (diff is None or diff <= 20):
            seo_play = True
            tag = "SEO TARGET "
        elif v >= 50:
            tag = "HARD       "
        else:
            tag = "THIN       "
        lines.append(
            f"  {tag}  {kw!r} vol={v} diff={diff} cpc={cpc:.2f}"
            + (f"\n               ! " + " | ".join(flags) if flags else "")
        )
    return lines, seo_play


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--client", required=True)
    ap.add_argument("--keywords", help="comma-separated candidates to score")
    ap.add_argument("--ideas", help="seed keyword to expand")
    ap.add_argument("--striking", action="store_true", help="GSC striking distance (free)")
    ap.add_argument("--locale", help="override client's serpstat db, e.g. g_fr, g_uk")
    ap.add_argument("--start", default=None)
    ap.add_argument("--end", default=None)
    ap.add_argument("--min-vol", type=int, default=50)
    ap.add_argument("--force", action="store_true", help="override a BLOCKED client")
    a = ap.parse_args()

    c = load_client(a.client)
    se = a.locale or c.get("serpstat_db", "g_us")
    spent = 0
    print(f"== keyword gate :: {a.client} ({c.get('domain','?')}) db={se}\n")

    if a.keywords:
        kws = [k.strip() for k in a.keywords.split(",") if k.strip()]
        rows, cost = volume(kws, se)
        spent += cost
        print(f"-- volume check ({len(kws)} candidates)")
        lines, has_play = verdict(rows, kws)
        print("\n".join(lines))
        print()
        if not has_play:
            print("  >> VERDICT: no viable SEO target in this list.")
            print("     Either expand with --ideas, or publish as brand/seasonal")
            print("     content and say so explicitly to the client.\n")
        else:
            print("  >> VERDICT: at least one viable SEO target. Proceed.\n")

    if a.ideas:
        rows, cost = ideas(a.ideas, se)
        spent += cost
        rows = [r for r in rows if (r.get("region_queries_count") or 0) >= a.min_vol]
        rows.sort(key=lambda r: -(r.get("region_queries_count") or 0))
        print(f"-- keyword ideas for {a.ideas!r} (vol >= {a.min_vol})")
        for r in rows[:30]:
            print(
                f"  {r['keyword'][:52]:54s} vol={r.get('region_queries_count')} "
                f"diff={r.get('difficulty')}"
            )
        if not rows:
            print("  (nothing above the volume floor — lower --min-vol or reseed)")
        print()

    if a.striking:
        site = c.get("gsc_property")
        if not site:
            print("-- striking distance: no gsc_property for this client, skipped\n")
        else:
            from datetime import date, timedelta

            end = a.end or (date.today() - timedelta(days=3)).isoformat()
            start = a.start or (date.today() - timedelta(days=93)).isoformat()
            hits = striking(site, start, end)
            print(f"-- striking distance (pos 8-25) {start} -> {end}")
            for r in hits[:25]:
                print(
                    f"  {r['keys'][0][:52]:54s} imp={r['impressions']:6.0f} "
                    f"clicks={r['clicks']:4.0f} pos={r['position']:.1f}"
                )
            if not hits:
                print("  (none in range — site may be too new or too strong)")
            print("\n  >> These are the highest-leverage article targets. One good")
            print("     page moves an existing position-8-25 query onto page 1.\n")

    print(f"== settled treg spend this run: ${spent/1_000_000:.4f}")


if __name__ == "__main__":
    main()
