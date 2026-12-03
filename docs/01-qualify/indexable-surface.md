# Indexable surface — the QUALIFY gate

**What:** the set of technical preconditions a site must meet before SEO
work can produce a measurable result.

**Why it matters:** two of the four clients this engine was built against
failed this gate. One was serving HTTP 404 on its own homepage; the other
returned HTTP 200 for every path including `/sitemap.xml` and
`/this-page-does-not-exist-xyz123/`. Neither could have ranked a single
article. Both looked fine in a browser.

## The checks

### 1. Distinct URLs (the SPA catch-all test)

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://<domain>/this-path-does-not-exist-xyz/
```

- `404` — correct, the site distinguishes real routes from fake ones
- `200` — **fail.** The server returns the same `index.html` for every
  path. Google sees one page wearing many URLs, cannot tell real routes
  from typos, and there is nowhere to put a content page.

Client-side-only SPAs also fail a subtler version of this: the route
exists, but the HTML delivered to a crawler has no content until JS runs.
Check what the server actually sends:

```bash
curl -s https://<domain>/some/real/route/ | grep -c "<h1"
```

Fix: prerendering or SSR, so each route returns its own complete HTML.

### 2. A sitemap that returns XML

```bash
curl -s https://<domain>/sitemap.xml | head -c 100
```

Must start with `<?xml` or contain `<urlset` / `<sitemapindex>`. If it
returns `<!DOCTYPE html`, there is no sitemap — the catch-all is answering.

`skills/seo-client-engine/scripts/sitemap.py` fails closed on this automatically rather than
building a map full of duplicate homepages.

### 3. Real 404s

Soft 404s (a 200 status on a "not found" page) teach Google that every URL
is valid. Combined with a catch-all this produces unbounded index bloat.

### 4. A verified Search Console property

```bash
treg --json call google-search-console.sites
```

Read `permissionLevel`:

- `siteOwner` — full data access
- `siteUnverifiedUser` — **returns no data at all.** The property is
  listed, which fools you into thinking access exists. It does not.

Without verified GSC there is no striking-distance data, no baseline, and
no way to prove anything moved. Get it verified before planning.

### 5. Key templates return 200

Crawl the sitemap and check status codes. Published pages returning 5xx
are invisible to users and get dropped from the index.

```bash
python3 skills/seo-client-engine/scripts/sitemap.py --client <slug> --resolve
```

This records every URL's final resolved location and status in the cache,
and reports a `redirect_warnings` list. On the WordPress client it found
**six published posts returning HTTP 500** plus three posts redirecting to
unrelated destinations — none of which anyone had asked about.

## What to do when the gate fails

Say it plainly and early. A blocked client gets a one-paragraph
engineering brief, not a content calendar:

> This site cannot rank yet. Every path returns HTTP 200 with the same
> index.html, so there are no distinct URLs for Google to index, and the
> property is not verified in Search Console. Before content work:
> (1) prerender or server-render real routes, (2) emit a genuine
> sitemap.xml, (3) return real 404s, (4) verify the GSC property.

Record the blocker in the client registry with a `status` field starting
`BLOCKED`. Both scripts then exit 2 unless `--force` is passed, so the
blocker cannot be forgotten in a later session by a different operator.

## Sources

- Google Search Central, "Sitemaps" and "Soft 404 errors" documentation
- Google Search Console API `sites.list` `permissionLevel` field
- Direct observation, 2026-12-02: two live client sites failing checks 1-4
