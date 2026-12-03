# SERP shape — FIND, part 2

**What:** a check on *who already ranks* for a keyword, before committing
to write a page for it.

**Why it matters:** volume and difficulty tell you whether demand exists.
They do not tell you whether a **page** can capture it. This is the single
most expensive thing to get wrong, because the keyword looks perfect right
up until you look at the results.

## The case that proved it

A French security installer had this in Search Console:

- `installateur alarme bordeaux` — 218 impressions, average position 11.4,
  **2 clicks**

Textbook striking distance. High commercial intent, local, just off page
one. The obvious recommendation — and the one made before the SERP was
checked — was "push a page at it".

The actual top ten:

| # | result |
|---|---|
| 1 | 118712.fr (directory) |
| 2 | 118712.fr (directory) |
| 3 | mappy.com (maps) |
| 4 | 123secu.fr (lead marketplace) |
| 5 | instagram.com |
| 6 | pagesjaunes.fr (directory) |
| 7 | pagesjaunes.fr (directory) |
| 8 | travaux.com (lead marketplace) |
| 9 | pagesjaunes.fr (directory) |
| 10 | yelp.com (directory) |

**Ten out of ten directories. Zero real competitor websites.**

Those 218 impressions were the site appearing *below* a directory wall. No
article breaks through that, at any quality level. The winning moves are
entirely different:

1. Google Business Profile — complete, correctly categorised, with reviews
2. Listings inside the directories that already rank
3. Local signals: NAP consistency, local citations, review volume
4. Local pack optimisation

Had we written the article, we would have produced a good page, billed the
time, and moved nothing.

## Running it

```bash
python3 skills/seo-client-engine/scripts/compete.py --client <slug> --diagnose "<keyword>"
```

Costs about $0.0004 per SERP. There is no excuse for skipping it.

The script classifies each result against a list of directories,
marketplaces, social networks and map services, then returns a verdict.

## The three verdicts

**Directory-dominated** (>= 60% of results are aggregators): content will
not win. Say so, and redirect the effort to listings, Google Business
Profile and local signals. Do not write the article.

**Real sites ranking:** content can win. Proceed to the authority check.

**Mixed:** read the actual results. A SERP with two directories and eight
real sites is winnable; one with eight directories and two thin blogs is
usually not worth the fight.

## Contrast: the same client, a different keyword

`prévention cambriolage entreprise` — 8 of 9 results were real sites
(insurers, security vendors, trade blogs), 1 directory. Same client, same
market, completely different play. **That** is where the pillar page
belongs.

Two keywords from the same cluster, opposite correct strategies. The only
thing that separated them was looking at the SERP.

## Why this is not optional

Keyword tools sell volume and difficulty because those are easy to
quantify. Neither measures *what kind of page Google has decided to rank
for this query*. Google has already told you the answer; it is on the
results page, and it costs a fraction of a cent to read.

## Sources

- Live Google SERP data routed via [treg](https://treg.to)
  (`treg.google.serp.organic`), 2026-12-02
- Google Search Console API for the impressions and position baseline
