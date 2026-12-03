<div align="center">

<img src="assets/cover.png" alt="Five gated stages, four of which can refuse the work" width="100%">

# hermes-seo-engine

**SEO automation that knows when to stop.**

Five gated stages — Qualify, Find, Leverage, Optimize, Win — where each one
can refuse the work. Built for agencies and operators running SEO for
several clients at once, with every data call routed through
[treg](https://treg.to) so you never provision a per-provider API key.

[![License: MIT](https://img.shields.io/badge/code-MIT-yellow.svg)](LICENSE.md)
[![Docs: CC BY 4.0](https://img.shields.io/badge/docs-CC%20BY%204.0-lightgrey.svg)](LICENSE.md)
[![Hermes plugin](https://img.shields.io/badge/Hermes-plugin-2FD39B)](https://hermes-agent.nousresearch.com)
[![CI](https://github.com/lmoncany/hermes-seo-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/lmoncany/hermes-seo-engine/actions/workflows/ci.yml)

</div>

---

## The problem this solves

Most SEO automation is a content treadmill: take a topic, generate an
article, publish, repeat. It produces volume and no outcomes, because three
questions are never asked:

1. **Can this site rank at all?** Or does every URL return the same
   `index.html`?
2. **Can a *page* win this SERP?** Or are the top ten all directories?
3. **Do we have the authority?** Or is the gap 200x and the lever actually
   links?

This engine asks all three before a word is written, and **exits non-zero**
when the answer is no.

## Three things it caught in testing

Real findings from four live client sites, on the day the engine was built:

**A keyword that meant the wrong thing.** A French security client had been
planning content around `casseurs` — 720 searches/month. The SERP returned
a knowledge-graph card and news results, because *casseurs* means rioters,
not burglars. Pure news intent. Months of planned work, worthless.

**The best-looking opportunity was unwinnable.** `installateur alarme
bordeaux`: 218 impressions, position 11.4, high commercial intent. Textbook
striking distance. The actual top ten was **ten out of ten directories** —
Pages Jaunes ×3, 118712 ×2, Mappy, Yelp, Instagram, two lead marketplaces.
Zero real competitor sites. No article breaks through that. The correct
play was Google Business Profile and directory listings.

**Two live sites couldn't rank at all.** One returned HTTP 404 on its own
homepage while still serving its build. The other returned HTTP 200 for
every path including `/sitemap.xml` and `/this-page-does-not-exist-xyz123/`
— a SPA catch-all with no distinct URLs. Both looked fine in a browser.
Both are now `BLOCKED` in the registry and the scripts refuse to plan
content for them.

Total data spend for all of the above: **under $0.04**.

---

## Install

### As a Hermes plugin (recommended)

```bash
hermes plugins install lmoncany/hermes-seo-engine
hermes plugins enable seo-engine
```

That installs the `seo-client-engine` skill and its scripts, and the agent
loads them whenever you ask for SEO or content work on a registered client.

### Standalone (any shell, no agent)

```bash
git clone https://github.com/lmoncany/hermes-seo-engine.git
cd hermes-seo-engine
```

The scripts are plain Python 3.9+ with `curl`. They have no agent
dependency and run fine from cron.

### Connect the data layer

Keyword volume, SERP results and backlink profiles route through
[treg](https://treg.to/?ref=TREG_REF), which keeps provider credentials
server-side. One sign-in covers every provider, so onboarding a new client
needs no new API key.

```bash
# inspect the installer before running it (recommended)
curl -fsSL https://treg.to/install.sh -o treg-install.sh
less treg-install.sh
sh treg-install.sh --ref TREG_REF

treg login
```

treg also documents a one-line piped installer; the download-then-inspect
form above does the same thing and lets you read it first.

Already have treg? `treg login --ref TREG_REF` credits a **new** team to
the referral; an existing team is unaffected.

> **Maintainers:** `TREG_REF` is a placeholder. Set your own partner code
> once and it propagates everywhere:
> ```bash
> python3 skills/seo-client-engine/scripts/set_ref.py <your-code>
> ```

Search Console data is free but needs a Google account with `siteOwner`
access to the property. Check before you plan anything:

```bash
treg --json call google-search-console.sites
```

`siteUnverifiedUser` returns no data at all — the property is listed, which
is easy to mistake for access.

### Register a client

```bash
mkdir -p ~/.hermes/seo-clients/cache
cp skills/seo-client-engine/clients.example.json ~/.hermes/seo-clients/clients.json
$EDITOR ~/.hermes/seo-clients/clients.json
```

No secrets go in that file. WordPress clients point at an existing config
block; the script reads the auth header at runtime and never prints it.

## Use

```bash
S=skills/seo-client-engine/scripts

# QUALIFY — can this site rank? (free; fails closed on SPA catch-alls)
python3 $S/sitemap.py --client acme --resolve

# FIND — is there demand? (striking distance is free)
python3 $S/kwgate.py  --client acme --striking
python3 $S/kwgate.py  --client acme --keywords "kw one,kw two"

# FIND + LEVERAGE — can a page win, and do we have the authority?
python3 $S/compete.py --client acme --diagnose "kw one"

# OPTIMIZE — never hand-write an internal link
python3 $S/sitemap.py --client acme --find pricing
```

## Verdicts

The gate returns one of four, literally:

| verdict | meaning |
|---|---|
| `SEO TARGET` | volume >= 50, difficulty <= 20 — write it |
| `HARD` | real volume, high difficulty — needs a pillar plus links |
| `THIN` | under 50/month — a section, not a page |
| `ZERO-VOLUME` | **not an SEO article.** Brand or seasonal — label it |

And `compete.py` adds the one that matters most:

> **VERDICT: directory-dominated SERP.** A content page will struggle
> regardless of quality. The winning move is presence IN those directories
> plus Google Business Profile and local signals — not another blog post.

## What it costs

Observed settled prices, December 2026, via treg:

| operation | cost |
|---|---|
| Search Console striking distance | **free** |
| keyword volume | ~$0.0005 per keyword found |
| keyword ideas | ~$0.0135 per seed |
| SERP shape | ~$0.0004 per keyword |
| backlink profile | ~$0.0067 per domain |
| **full monthly gate, one client** | **~$0.02** |

Keywords with no recorded volume are free, so keep candidate lists wide.
Every script prints its settled spend.

## Repo layout

```
engine/
  SKILL.md                  the operating contract (Hermes skill entrypoint)
  clients.example.json      registry schema — NO SECRETS EVER
  adding-a-client.md        onboarding, ~30 min, no new code
  scripts/
    kwgate.py               keyword gate + GSC striking distance
    compete.py              SERP shape + backlink authority
    sitemap.py              link map cache + broken-page resolver
  templates/
    brief.md                article brief; unknowns stay "unknown"
    calendar.md             monthly plan, with a rejected-keywords table
docs/
  00-framework/             the loop, annual strategy
  01-qualify/               indexable surface
  02-find/                  keyword gate, SERP shape
  03-leverage/              authority gap
  04-optimize/              evidence standard
  05-win/                   measurement
  06-references/            attribution
```

## Supported platforms

| platform | how it maps | status |
|---|---|---|
| WordPress | REST API, auth read from config at runtime | tested, Rank Math + Elementor |
| Astro / static | XML sitemap | tested, EN+DE bilingual |
| Next / Hugo / other static | XML sitemap | should work, untested |
| SPA with no prerendering | — | **detected and refused** |

Adding a platform is one `*_collect()` function; resolve, cache and
`--find` are shared.

## Honesty rules

Non-negotiable, and the reason the engine exists:

- Never publish when a draft was requested.
- Never fabricate a statistic, client, certification, price or date.
  Report the gap instead.
- Never report success on an external write you did not read back. HTTP 200
  is not verification.
- Never put a credential in the registry, a script or a skill file.
- When volume or SERP data contradicts the human's keyword idea, bring the
  numbers and a better target — then let them decide.
- When the lever is links, not content, say so instead of selling articles.

## What this does NOT do yet

- rank tracking over time (GSC gives position, no competitor set, no history)
- AI-citation tracking (AI Overviews are flagged, citations are not measured)
- Core Web Vitals / render performance (status codes only)
- schema validation (plugins report what is set, not what Google accepts)
- local pack position (detected as a need, not measured)
- Google Business Profile and directory submission (manual)

Stated plainly so nobody improvises around a missing data source.

## Credits

Structural ideas borrowed, with thanks, from two repositories by
**Agrici Daniel**:

- **[FLOW](https://github.com/AgriciDaniel/flow)** (CC BY 4.0 / MIT) — the
  Find · Leverage · Optimize · Win stage names and the
  What / Why / How / Sources document shape.
- **[claude-seo](https://github.com/AgriciDaniel/claude-seo)** (MIT) — the
  machine-checkable honesty gate and the fail-closed guard pattern.

No code from either is vendored here. The QUALIFY stage, the SERP-shape
check, the multi-client registry and treg-routed data access are this
project's own. Full statement:
[docs/06-references/attribution.md](docs/06-references/attribution.md).

Built with [Hermes Agent](https://hermes-agent.nousresearch.com) by Nous
Research. Data routing by [treg](https://treg.to).

## License

Code MIT, documentation CC BY 4.0. See [LICENSE.md](LICENSE.md).
