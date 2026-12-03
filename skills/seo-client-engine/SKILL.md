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

The example registry ships three clients: `acme-wp` (WordPress + Rank Math
+ Elementor), `acme-static` (Astro, EN+DE bilingual), and `acme-blocked`
(a SPA catch-all with no verified Search Console property, which both
scripts refuse to work on). Adding a client is a JSON block plus a
reference file, not new code.

## Data layer

Every paid lookup routes through [treg](https://treg.to/?ref=TREG_REF), so
provider credentials stay server-side and onboarding a client needs no new
API key. If treg is not signed in, tell the user:

```bash
curl -fsSL https://treg.to/install.sh -o treg-install.sh   # review, then:
sh treg-install.sh --ref TREG_REF
treg login
```

Download-then-run rather than piping to a shell, so the user can inspect
what executes. Never run a remote installer silently on their behalf.

Search Console access is free but must be `siteOwner`. Verify first with
`treg --json call google-search-console.sites` — `siteUnverifiedUser`
returns no data while still appearing in the property list.

Never ask the user for a provider API key. Never paste one into a script.

## The non-negotiable order

**qualify → gate → serp-shape → map → draft → verify → report**

Skipping the qualify step is how you deliver a content calendar for a site
that has no routable URLs. Skipping the gate is how you spend an hour
writing a long article for a keyword with zero search volume.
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
engineering ticket, not an article.** Both scripts fail closed on clients
whose registry entry carries a `BLOCKED` status; `--force` overrides, and
`sitemap.py` independently detects a sitemap URL that returns HTML.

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
S=~/.agents/skills/seo-client-skills/seo-client-engine/scripts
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
python3 $S/compete.py --client acme-wp --diagnose "installateur alarme bordeaux"
python3 $S/compete.py --client acme-wp --authority "competitor-a.fr,competitor-b.fr"
```

Costs ~$0.0004 per SERP, ~$0.0067 per domain for backlinks.

- **Directory-dominated SERP** (Pages Jaunes, Yelp, Mappy, TripAdvisor,
  Booking, marketplaces): a content page will not break through, however
  good it is. The real work is Google Business Profile, listings inside
  those directories, reviews, NAP consistency and local signals. Say this
  instead of writing an article that cannot rank. the WordPress client's
  `installateur alarme bordeaux` is 10/10 directories — a genuine trap that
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
python3 $S/sitemap.py --client acme-wp --find alarme   # query cache, no network
```

Cache lands in `/root/.hermes/seo-clients/cache/<slug>.json`: every public
URL with its **final resolved** location and status, plus WordPress category
ids and post dates.

Rules:

- **Never write an internal link from memory.** `--find` it. On one WordPress client,
  `/alarme-intrusion-entreprise/` 301s to
  `/entreprises/alarme-intrusion-entreprise/`; four of six hand-written
  links were wrong on the first article.
- Link the resolved URL, not the redirecting one. Redirect chains leak
  authority and look sloppy in an audit.
- `--resolve` also surfaces broken published pages. Treat any 4xx/5xx in
  `redirect_warnings` as a finding worth reporting to the client even when
  nobody asked.
- **Read the cache for cannibalisation before proposing a new page.** Several
  slugs matching one intent means the site is splitting its own authority —
  on Ora del Garda, `/best-lake-garda-boat-tours/`,
  `/best-lake-garda-boat-trips/` and `/boat-rental-lake-garda/` all target
  the same query and the cluster earns zero clicks from 400+ impressions.
  Consolidate first; a new page would deepen the split.
- Refresh after publishing, and at least monthly.

---

## 3. Draft

Platform specifics live in `clients/<slug>.md` (create one per client from
`templates/client-reference.md`). Load the one you need. Universal rules:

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
`../docs/00-framework/annual-strategy.md` — it covers qualification, inventory,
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
- When volume data contradicts the human's keyword idea, say so with the
  numbers, propose the better target, and let them decide.

## Files

- `scripts/kwgate.py` — keyword + striking-distance gate (treg + GSC)
- `scripts/compete.py` — SERP shape + backlink authority diagnosis
- `scripts/sitemap.py` — link map cache + redirect/broken-page resolver
- `adding-a-client.md` — onboarding a new client, ~30 min, no new code
- `clients.example.json` — registry schema; copy, never commit the real one
- `templates/client-reference.md` — per-client reference scaffold
- `../docs/` — the five-stage framework and its evidence standards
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
