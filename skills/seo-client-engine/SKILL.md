---
name: seo-client-engine
description: Use when doing SEO or content work for a named client site. Gates keywords before drafting, caches the link map, enforces verification.
version: 1.1.0
license: MIT
metadata:
  tags: "seo, content, multi-client, treg, search-console, wordpress, astro"
  related_skills: "treg, wordpress-seo-agent, seo-content-writer"
  homepage: "https://github.com/lmoncany/hermes-seo-engine"
---

# SEO Client Engine

The client-agnostic spine for all SEO and content work. One registry, one
keyword gate, one link cache, one verification checklist — then a thin
per-client reference file for the things that really differ.

Works today for `acme-wp` (WordPress + Rank Math + Elementor, FR, B2B) and
`acme-static` (Astro static, EN+DE, B2C travel). Two more are registered but
**BLOCKED** on prerequisites: `acme-blocked` (site down) and `acme-spa`
(SPA catch-all, no GSC property). Adding a client is a JSON block plus a
reference file, not new code.

## The non-negotiable order

**qualify → gate → serp-shape → map → draft → verify → report**

Skipping the qualify step is how you deliver a content calendar for a site
that has no routable URLs. Skipping the gate is how you spend an hour
writing a very long article for a keyword with zero search volume.
Skipping the SERP-shape check is how you promise a ranking on a SERP where
all ten results are directories. Skipping the map is how you ship internal
links that 301.

---

## Qualify first: can this site rank at all?

Before keyword spend, confirm the site has an indexable surface:

- distinct URLs per page, not a SPA catch-all serving index.html everywhere
- a `sitemap.xml` that returns XML
- a real 404 for unknown paths
- a **verified** Search Console property (`siteOwner`; `siteUnverifiedUser`
  returns no data at all)
- homepage and key templates returning 200

```bash
treg --json call google-search-console.sites   # check permissionLevel first
curl -s -o /dev/null -w "%{http_code}\n" https://<domain>/this-path-does-not-exist-xyz/
```

A 200 on a nonsense path means SPA catch-all: there are no distinct URLs to
rank, and no amount of content fixes that. **The deliverable is then an
engineering ticket, not an article.**

Two traps when qualifying a Vercel/Netlify static deployment:

- **`cleanUrls` makes HTML-file GSC verification impossible.** With
  `cleanUrls: true` in `vercel.json`, `/googleXXXX.html` 308-redirects to the
  extensionless `/googleXXXX`, which then 404s, and Google scores a redirect as
  a failed check. Use the **HTML-tag** method instead, injected from a build env
  var into every prerendered route. Read `vercel.json` before telling anyone to
  drop a verification file in `public/`.
- **A WAF 403 is not a soft-404.** Vercel denies known-attack paths such as
  `/wp-admin` with `x-vercel-mitigated: deny` and a `text/plain` body. That is
  not indexable and not the client's code — do not report it as a defect. Only
  an HTML 200 on a junk path is the catch-all bug.

Both scripts fail closed on clients
whose registry entry carries a `BLOCKED` status; `--force` overrides, and
`sitemap.py` independently detects a sitemap URL that returns HTML.

**Throttle the audit and assert on body content, not just status.** A CDN
rate limiter answers a fast crawl with HTTP 403 and a challenge page (Vercel
serves one titled `Vercel Security Checkpoint`). Those are not findings.
Space requests 2-12s apart, re-fetch every non-2xx once before believing it,
and treat a 200 whose body is a challenge page as a failed fetch. An audit
that skips this reports fake site-down findings.

**Once a rate limiter has tripped it stays tripped for minutes — back off far
harder than the initial spacing.** On acme-spa.example, 3s, 14s and 30s spacing
were all still refused after a 21-URL burst; 75s cleared every URL. Budget one
slow pass rather than four fast failing ones. The limiter is UA-independent (a
Googlebot UA is challenged exactly like a browser UA), so a challenge is never
evidence of a crawlability problem — and `web_extract` goes out over different
egress, so it is a useful second opinion when curl is being challenged.

**Pick the verification method that needs the fewest human steps — check DNS
first.** If the zone is on Cloudflare and `CLOUDFLARE_API_KEY` is present, the
DNS-TXT method is strictly better than the meta tag: it needs no deploy, and it
yields a `sc-domain:` property covering every subdomain and protocol. Run
`scripts/gsc_dns_verify.py --domain <apex> "google-site-verification=<token>"`,
then the human only pastes a token and clicks Verify. `--show` lists the current
record, `--remove` cleans up. Trust `--show` (the Cloudflare API) over `dig`,
whose answer can be a stale resolver cache for minutes after a delete.

Cloudflare auth style depends on the credential kind: a **Global API Key** needs
`X-Auth-Email` + `X-Auth-Key`, a **scoped API token** needs
`Authorization: Bearer`. Error 6111 `Invalid format for Authorization header`
means the wrong style, NOT a bad key — switch headers before concluding the
credential is dead.

**HTML-file verification is impossible behind Vercel `cleanUrls`:** it
308-redirects `/googleXXXX.html` to the extensionless path, which then 404s, and
Google scores a redirect as a failed check. Do not offer it as an option there.

**If the meta tag is the only route, it belongs in the build env, not in
`index.html`.** A prerenderer that rewrites the per-route head block drops a
hand-added tag at build time. Read the token from an env var
(`SITE_VERIFICATION_GOOGLE`) and emit the meta on every route plus the 404
page, so verification holds whichever URL Google fetches. That route costs two
extra human steps (set the env var, redeploy).

Adding a property through the API needs the `webmasters` write scope: a
read-only connection returns 403 `ACCESS_TOKEN_SCOPE_INSUFFICIENT` on
`sites.add`, and
`treg connections connect --provider google-search-console --capability write`
waits on interactive human Google consent. Diagnose it once, hand over the
exact click path, stop — do not loop on it.

---

## 0. Registry

`/root/.hermes/seo-clients/clients.json` — every client, one block each.
Read it first; it tells you language, market, segment, SEO plugin, GSC
property, Serpstat database, publish default, and the client's own traps.

```bash
python3 -c "import json;print(json.dumps(json.load(open('/root/.hermes/seo-clients/clients.json')),indent=1))"
```

Required fields: `name`, `domain`, `platform`, `gsc_property`,
`serpstat_db`, `language`, `segment`, `default_status`, `notes`.
Never put a password or API key in the registry. WordPress clients point
at an existing Hermes MCP config block via `auth_from_config`; the script
reads the header at runtime and never prints it.

---

## 1. Gate the keyword BEFORE you write

```bash
S=~/.agents/skills/seo-client-engine/scripts
python3 $S/kwgate.py --client acme-wp --striking                 # free, always run this
python3 $S/kwgate.py --client acme-wp --keywords "kw a,kw b"     # ~$0.0005/keyword
python3 $S/kwgate.py --client acme-wp --ideas "seed keyword"     # ~$0.0135/seed
```

Read the verdict literally:

- `SEO TARGET` — volume >= 50, difficulty <= 20. Write it.
- `HARD` — real volume, high difficulty. Needs a pillar page and links, not one post.
- `THIN` — under 50/month. Only as a section inside a bigger page.
- `ZERO-VOLUME` — no recorded volume. **This is not an SEO article.** You may
  still write it as seasonal/brand/newsletter content, but say so to the
  client in plain words instead of implying it will rank.

Three SERP flags change the plan:

- `NEWS/ENTITY SERP` (`kn_graph_card`, `news`) — the query means something
  else than you assumed. French `casseurs` = rioters, not burglars: 720/mo
  of pure news intent, worthless for a security installer. Check the SERP
  before trusting volume.
- `AI Overview present` — a GEO/citation opportunity. Add a short
  definitional block and a stat with a named source near the top.
- `high commercial value` (CPC >= 2) — prioritise it; CPC is the market
  pricing the intent for you.

**Striking distance beats topic brainstorming.** Queries already sitting at
position 8-25 with real impressions are the cheapest wins on any site. Pull
them every month and let them drive the calendar. A brief from a human
("let's write about X") still goes through the gate — your job is to come
back with the data, not to comply silently.

### Cost discipline
Volume is per keyword found; ideas is per seed. A full monthly gate for one
client is about $0.02. Batch all candidates into ONE `--keywords` call
rather than looping. Report the settled spend (the script prints it).
Zero-volume keywords are free — a batch where nothing is found still costs
one unit, so a wide candidate list is cheap insurance.

---

## 1b. Check the SERP SHAPE before committing to content

Volume and difficulty do not tell you whether a *page* can win. Who already
ranks does.

```bash
python3 $S/compete.py --client acme-wp --diagnose "plumber london"
python3 $S/compete.py --client acme-wp --authority "competitor-a.fr,competitor-b.fr"
```

Costs ~$0.0004 per SERP, ~$0.0067 per domain for backlinks.

- **Directory-dominated SERP** (Pages Jaunes, Yelp, Mappy, TripAdvisor,
  Booking, marketplaces): a content page will not break through, however
  good it is. The real work is Google Business Profile, listings inside
  those directories, reviews, NAP consistency and local signals. Say this
  instead of writing an article that cannot rank. one client's
  `plumber london` is 10/10 directories — a genuine trap that
  looked like the site's best opportunity until the SERP was checked.
- **Real sites ranking:** content can win. Now compare authority.
- **Authority gap of 5x or more in referring domains:** the gap is links,
  not copy. Better writing will not close it; say so and propose link
  acquisition alongside publishing.

Never promise a ranking from content when the SERP shape or the authority
gap says content is not the lever.

---

## 2. Map the site once, reuse it all month

```bash
python3 $S/sitemap.py --client acme-wp --resolve   # build/refresh
python3 $S/sitemap.py --client acme-wp --find services   # query cache, no network
```

Cache lands in `/root/.hermes/seo-clients/cache/<slug>.json`: every public
URL with its **final resolved** location and status, plus WordPress category
ids and post dates.

Rules:

- **Never write an internal link from memory.** `--find` it. On the WordPress client,
  `/service-page/` 301s to
  `/category/service-page/`; four of six hand-written
  links were wrong on the first article.
- Link the resolved URL, not the redirecting one. Redirect chains leak
  authority and look sloppy in an audit.
- `--resolve` also surfaces broken published pages. Treat any 4xx/5xx in
  `redirect_warnings` as a finding worth reporting to the client even when
  nobody asked.
- **Read the cache for cannibalisation before proposing a new page.** Several
  slugs matching one intent means the site is splitting its own authority —
  on the static client, `/best-city-boat-tours/`,
  `/best-city-boat-trips/` and `/city-boat-rental/` all target
  the same query and the cluster earns zero clicks from 400+ impressions.
  Consolidate first; a new page would deepen the split.
- Refresh after publishing, and at least monthly.

---

## 3. Draft

Platform specifics live in `references/clients/<slug>.md`. Load the one
you need. Universal rules:

- One H1, one search intent per page. If the brief mixes two, split it.
- Primary keyword in title, H1, first 100 words, one H2 — naturally.
  If it reads stuffed, the keyword is wrong for the angle.
- Every statistic gets a named source and a year, in a Sources block.
  Never invent a figure, a study, a client, or a certification. If you
  cannot source it, cut the sentence or mark it `[needs source]`.
- Prefer the official primary source over an aggregator. Government
  statistics pages often serve cookie-banner HTML to extractors — go for
  the PDF or the press release, and expect two or three failed fetches.
- One FAQ block with real questions (pull them from the `also_asks` SERP
  feature the gate reports).
- Exactly one primary CTA, pointing at the registry's `cta`.

---

## 3b. A bilingual client needs BOTH languages, every time

For a client with two language routes, one article means two pages. Shipping
English only leaves the French route permanently empty while its
infrastructure sits there built and waiting — and nobody notices, because the
English page looks finished.

**Gate each language separately.** The two locales are different markets with
different demand. The obvious translation of a winning keyword often has no
volume: on one bilingual client, `estate agent software` is 480/mo in `g_uk` while every
AI-phrased French equivalent is zero. A slot therefore needs two gated
targets, not one target translated twice. If one language has no viable
keyword, ship the other and say why the twin was skipped.

**Localise, do not translate.** A literal translation describes a market the
reader is not in, cites a source they do not recognise, and will not rank.
Everything market-specific has to be swapped, not rendered:

| Swap | EN (UK) | FR |
|---|---|---|
| Portals | Rightmove, Zoopla, OnTheMarket | SeLoger, Leboncoin, Bien'ici |
| Vendors named | Alto, Street, Dezrez, Reapit | Hektor, Apimo, Netty, Adapt Immo |
| Compliance | right-to-rent, deposit schemes | dossiers locataires, dépôt de garantie |
| Public data | Land Registry | base DVF |
| Statistics | Propertymark | FNAIM, INSEE |

Each language needs a statistic from **its own market**, verified in its own
source. A UK figure in a French article is a tell that nobody localised it.

The two versions may legitimately differ in length and answer different
sub-questions, because the two SERPs ask different things. That is correct.

**Pair them explicitly.** Find the repo's twinning mechanism before writing —
on an Astro content-collection site it is usually a `translationKey` field,
and the directory convention is easy to get backwards (`blog/fr/` for content
versus `/fr/blog/` for the route). Then verify the rendered output: reciprocal
`hreflang` on both pages each pointing at the other, a self-referencing
canonical per page, correct `html lang`, and both URLs in the sitemap. A
`translationKey` typo yields two orphan pages that quietly compete.

**Check that internal link targets exist in that language.** French twins of
English pages frequently do not exist yet. Confirm the target file is in the
repo before linking; point at a real page in the same language or cut the
link. Never ship a link to a page that does not exist.

---

## 4. Verify before you claim anything

Read back from the live source, never from your own write call's response.

- [ ] Status matches what was asked (`draft` unless told otherwise)
- [ ] Title, slug, taxonomy/locale correct on authenticated read-back
- [ ] Featured image set; alt text, title, caption filled in the client's language
- [ ] Generated images passed vision inspection: no fake lettering, no
      invented logos, no malformed hardware, no fabricated product detail
- [ ] Every internal link returns 200 directly (not via redirect)
- [ ] SEO meta read back from the plugin's own endpoint, not assumed
- [ ] Every stat traceable to the Sources block
- [ ] Settled treg spend reported
- [ ] For a prerendered/static site: the indexability assertions run **in the
      build**, not once by hand. A one-off audit proves today; a `verify-dist`
      step wired into `build` is what stops the regression — the catch-all bug
      is invisible in a browser and only surfaces weeks later as missing
      Search Console coverage. Prove the gate by injecting a fault (clone the
      homepage over another route, give the 404 a canonical) and confirming it
      fails; a gate that only ever passes has demonstrated nothing.

A write that returned HTTP 200 is not a verified change. Read it back.

---

## 5. Report

State: what was created, where (link), status, SEO meta set, what you
verified and how, treg spend, and what still needs a human. If the keyword
gate said the topic has no search volume, say that in the report — a client
who thinks a brand piece is an SEO play will measure it wrong and blame
the channel.

---

## Recurring work (weekly article, monthly calendar, annual strategy)

For an annual plan or a full strategy, read
`references/annual-strategy.md` — it covers qualification, inventory,
capacity allocation, and quarterly re-cuts. Short version: a year is a
capacity plan against a ranked opportunity set, not twelve months of topic
guesses, and it gets re-cut quarterly against fresh GSC data.

For a standing engagement ("an article every Monday for X"), the loop is:

1. **Monthly:** `--striking` + one `--ideas` call -> rank candidates by
   impressions and difficulty -> write 4-5 briefs into a calendar file at
   `/root/.hermes/seo-clients/calendar-<slug>.md`, each with its target
   keyword, volume, difficulty, intent, angle, and internal-link targets.
2. **Weekly:** take the next brief, re-gate it (volume shifts), refresh the
   link cache, draft, verify, hand off per `default_status`.
3. **Quarterly:** re-audit — broken pages, cannibalisation, thin pages,
   queries that moved.

Do not improvise a topic each week. A calendar built from striking-distance
data compounds; a weekly brainstorm does not.

`templates/brief.md` is the brief format. `templates/calendar.md` is the
monthly plan format.

---

## Hard rules

- Never publish when the client asked for a draft.
- Never fabricate data to fill a gap; report the gap.
- Never hardcode a client's auth into a script or a skill file.
- Never report success on an external write you did not read back.
- Ship the indexability assertions as a build step, not a one-off script. A
  prerendered site silently regresses to one-template-for-every-route, and
  nobody notices until Search Console coverage drops weeks later. A
  `verify-dist` step wired into `build` that fails on canonical != loc,
  duplicate titles, wrong `html lang`, a thin page or an indexable 404 turns
  that into a red build. Prove such a gate by injecting the regressions it
  claims to catch — an assertion script that has never failed is untested.
- When volume data contradicts the human's keyword idea, say so with the
  numbers, propose the better target, and let them decide.

## Files

- `scripts/kwgate.py` — keyword + striking-distance gate (treg + GSC)
- `scripts/gsc_dns_verify.py` — write/show/remove the GSC DNS-TXT verification record via Cloudflare
- `scripts/compete.py` — SERP shape + backlink authority diagnosis
- `scripts/sitemap.py` — link map cache + redirect/broken-page resolver
- `references/annual-strategy.md` — yearly plans, capacity allocation, qualification
- `references/clients/acme-wp.md` — WordPress + Rank Math + Elementor, FR B2B
- `references/clients/acme-static.md` — Astro static, multi-language, travel B2C
- `references/adding-a-client.md` — onboarding a new client
- `templates/brief.md`, `templates/calendar.md`

## What this skill does NOT cover yet

Be honest about the gaps rather than improvising:

- **Rank tracking over time.** GSC gives position but no competitor set and
  no daily history. A scheduled snapshot would fix this.
- **Technical crawl at scale.** `sitemap.py --resolve` checks status codes,
  not Core Web Vitals, render-blocking, or structured-data validity.
- **Schema validation.** Rank Math reports what is set, not whether Google
  accepts it.
- **Local SEO execution.** `compete.py` detects when a SERP needs local
  signals instead of content, but Google Business Profile management and
  directory submissions are manual.
- **AI-citation / GEO measurement.** We flag AI Overviews on a SERP but do
  not track whether the client gets cited.
