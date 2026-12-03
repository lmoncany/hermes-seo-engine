# Annual SEO strategy — how to build one that survives contact with reality

A yearly plan is not twelve months of topic guesses. It is a **capacity
plan against a ranked opportunity set**, re-cut quarterly. Build it in
this order; each step constrains the next.

## Step 0 — Can this site rank at all?

Before any keyword work, confirm the site has an indexable surface:

- distinct URLs per page (not a SPA catch-all serving index.html everywhere)
- a real `sitemap.xml` returning XML
- a genuine 404 for unknown paths
- a verified Search Console property (`siteOwner`, not `siteUnverifiedUser`)
- homepage and key templates returning 200

If any of these fail, **the deliverable is an engineering ticket, not a
content calendar.** Say so plainly. Writing articles for a site with no
routable URLs or no GSC data produces work nobody can measure.

Run `sitemap.py --client <slug> --resolve` — it fails closed on SPA
catch-alls and reports broken published pages.

## Step 1 — Inventory what already exists

From the link cache:

- total indexable pages
- pages per intent cluster
- **cannibalisation:** two or more slugs chasing one query. Count these;
  they are usually the fastest wins because the authority already exists
  and is being split.
- broken or oddly-redirecting published pages
- orphan pages (no internal links in)

On Ora del Garda this step alone found three pages splitting one boat-tour
cluster earning zero clicks from 400+ impressions. That beat every "new
article" idea on the list.

## Step 2 — Harvest the demand that already reaches the site

`kwgate.py --client <slug> --striking` — free, and the highest-signal
input you have. Queries at position 8-25 with real impressions are demand
Google already associates with the site.

Bucket them:

- **pos 8-12** — one focused improvement moves these to page 1. Do first.
- **pos 13-25** — need a real page or a consolidation.
- **high impressions, zero clicks** — intent mismatch or cannibalisation,
  not a volume problem. Diagnose before writing.

## Step 3 — Size the unserved demand

One or two `--ideas` seeds per cluster, then `--keywords` on the shortlist
in a single batched call. Record volume, difficulty, CPC, SERP features.

Reject explicitly and write down why. A rejected keyword with a reason is
worth more next quarter than a maybe. Rejection reasons that recur:

- wrong intent (news/entity SERP — the French `casseurs` case)
- no recorded volume (brand/seasonal content, not SEO)
- would cannibalise an existing page
- difficulty far above the site's current authority

## Step 4 — Decide the shape of the year

Allocate capacity, do not fill a calendar. For a weekly cadence
(~48 publishable slots):

- **~15% — pillar pages.** One per major cluster. Spokes without a hub do
  not compound. If a cluster has no pillar, the pillar comes first.
- **~45% — spokes against striking-distance and sized demand.** Ranked by
  impressions already earned x inverse difficulty.
- **~15% — consolidation and refresh.** Merging cannibals, fixing broken
  pages, updating decayed content. This is often the highest ROI and is
  always the first thing cut by people planning on vibes.
- **~15% — programmatic / repeatable patterns**, where a genuine pattern
  exists (`Lake Garda in <month>` — 12 slots, one template, real volume).
  Only when the pattern has verified volume per instance.
- **~10% — seasonal and brand.** Explicitly labelled as non-SEO so nobody
  measures it as a ranking play.

Multiply by locales. A bilingual site halves effective slots — every EN
page needs its DE twin, so 48 slots is 24 topics, not 48.

## Step 5 — Quarters, not months

Lock Q1 in detail, sketch Q2-Q4 as themes. Re-cut every quarter against
fresh GSC data. Anything planned twelve months out in topic-level detail
is fiction: positions move, the SERP changes, and the client's priorities
change.

Per quarter, state:
- the one cluster being pushed
- the measurable goal (clicks, not rankings — rankings are a proxy)
- what is deliberately not being done

## Step 6 — Write it down where it survives

`/root/.hermes/seo-clients/strategy-<slug>-<year>.md` plus a rolling
`calendar-<slug>.md`. Include the data baseline and date on every table,
so next quarter you can see what moved rather than re-deriving it.

## Honesty rules for strategy work

- Never present a keyword volume you did not pull, or a position you did
  not read from GSC. Date every table.
- Never promise traffic numbers. You can promise published output,
  verified technical fixes, and a ranked opportunity set.
- If the site cannot rank yet (Step 0), lead with that. Do not bury a
  blocker under a nice-looking calendar.
- When the client's requested topic fails the gate, bring the numbers and
  a better target. Then let them decide — it is their business.
- Cross-check Serpstat against GSC. Serpstat zero does not mean no traffic:
  on Ora del Garda, `lake garda motorboat tour` reports no volume yet earns
  119 impressions. GSC is ground truth for a site that already ranks.
