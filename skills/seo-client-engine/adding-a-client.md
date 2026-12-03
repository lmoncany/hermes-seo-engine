# Adding a new client

Thirty minutes, no new code. Four steps.

## 1. Collect the facts

- Domain, platform (`wordpress` | `astro` | `nextjs` | `hugo` | other static)
- CMS/API access: for WordPress, an existing Hermes MCP config block;
  for a repo-based site, the local clone path and the deploy branch
- Search Console property — **verify you have access first**:
  `treg --json call google-search-console.sites`
  Look for `permissionLevel: siteOwner`. `siteUnverifiedUser` returns no data.
- Market language and country, so you can pick the Serpstat database
  (`g_fr`, `g_uk`, `g_us`, `g_de`, `g_it`...)
- Segment (B2B / B2C), audience, offer list, primary CTA URL
- Publish default: `draft`, `publish`, or `commit-to-branch`

## 2. Register it

Add a block to `/root/.hermes/seo-clients/clients.json`. Copy an existing
one of the same platform and edit. Required: `name`, `domain`, `platform`,
`gsc_property`, `serpstat_db`, `language`, `segment`, `default_status`,
`notes`.

Secrets rule: **no passwords, tokens, or application passwords in this file.**
WordPress clients use `auth_from_config` pointing at an MCP block that
already holds the header. A repo client needs no credential at all.

## 3. Build the map and the baseline

```bash
S=~/.agents/skills/seo-client-skills/seo-client-engine/scripts
python3 $S/sitemap.py --client <slug> --resolve   # link map + broken pages
python3 $S/kwgate.py  --client <slug> --striking  # free; the real opportunity list
```

Read `redirect_warnings` in the cache. Broken or oddly-redirected published
pages are a finding — report them even when nobody asked. On one client this
surfaced five live HTTP 500 posts on the first run.

## 4. Write the reference file

`references/clients/<slug>.md`. Keep it to what actually differs. The
sections that earn their place:

- **Access** — which surfaces exist, how auth is read, what never to print
- **Write sequence** — the exact call order that works, including anything
  that must be a separate call (Rank Math meta on WordPress; DE twin + build
  on Astro)
- **Content contract** — frontmatter shape, taxonomy ids, required fields.
  Always read a neighbouring file before writing a new one.
- **URL structure traps** — nested paths, redirecting flat slugs
- **Known site issues** — broken pages, bad redirects, cannibalisation
- **Search Console reality** — striking-distance table with real numbers
- **Keyword data** — volume/difficulty table, including rejected keywords
  and *why* they were rejected
- **Editorial stance** — language, tone, segment, what must never be invented
- **Open recommendations** — ranked, so the next session starts with leverage

Then sanity-check the whole loop on one real article before promising the
client a cadence.

## Platform notes

**WordPress:** `sitemap.py` reads the REST API with auth from config. Check
which SEO plugin is installed (`/wp-json/` route list, or the MCP ability
list) — Rank Math and Yoast store meta differently and neither reliably
accepts meta inside the post payload. Always save content first, meta second.

**Static/repo (Astro, Next, Hugo):** `sitemap.py` reads the XML sitemap, so
the site must be live. Find the SEO surface before touching anything — if a
custom layout already owns head tags, do not add a plugin. Frontmatter is
the contract; the build is the test; the build must pass before commit.

**A platform not yet supported** by `sitemap.py`: add a `*_collect()`
function alongside `wp_collect` and `sitemap_collect` and branch on
`platform`. Everything downstream — resolve, cache, `--find` — is shared
and needs no change.
