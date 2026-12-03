# Worked example — one real gate run

A real session on a French security installer (WordPress + Rank Math),
2026-12-02. Client name withheld; all numbers are as measured.

## 1. QUALIFY

```
$ python3 skills/seo-client-engine/scripts/sitemap.py --client acme --resolve
== mapping acme (https://example.com) platform=wordpress
   auth: loaded from config
   resolving 127 urls...
   9 url(s) do not serve 200 directly — recorded
== wrote cache/acme.json: 43 pages, 84 posts, 9 categories
```

Nine problems nobody had asked about:

- **six published posts returning HTTP 500**, all live in the sitemap
- three posts 301-ing to unrelated destinations, suggesting content was
  redirected without mapping intent

The HTTP 500 pages return a ~50KB error body, so the fault is a
builder/template error rather than missing content. Google drops pages
like these from the index.

## 2. FIND — the keyword the client wanted

The client's team had been planning content around `casseurs` for months.

```
$ python3 skills/seo-client-engine/scripts/kwgate.py --client acme --keywords "casseurs,..."
  SEO TARGET   'casseurs' vol=720 diff=28 cpc=0.00
               ! NEWS/ENTITY SERP — likely wrong intent, check manually
```

720 searches/month looks good. The flag says otherwise, and the flag is
right: in French, *casseurs* means rioters, not burglars. The SERP returns
a knowledge-graph card and news coverage. Zero commercial intent for a
security installer.

Also checked, from the same batch:

```
  ZERO-VOLUME  'cambriolage noël' — no recorded volume
  ZERO-VOLUME  'cambriolage décembre' — no recorded volume
```

The seasonal article the team wanted was still worth publishing — but as
brand content, not an SEO play. Saying that changed how it was measured.

What the data actually supported, in 2026 (Serpstat, `g_fr`):

| keyword | vol/mo | difficulty | note |
|---|---|---|---|
| alarme entreprise | 260 | 4 | CPC €11.70 — best commercial intent |
| prévention cambriolage | 210 | 6 | pillar candidate |
| cambriolage que faire | 170 | 4 | |
| cambriolage alarme | 110 | 6 | |
| cambriolage entreprise | 90 | 3 | AI Overview — citation opportunity |

Spend for the whole batch: $0.0015.

## 3. FIND — the trap

Search Console showed an obvious winner, measured over the 90 days to
2026-11-30:

- `installateur alarme bordeaux` — 218 impressions, position 11.4, 2 clicks

Textbook striking distance. The recommendation, before checking the SERP,
was "push a page at it". Then:

```
$ python3 skills/seo-client-engine/scripts/compete.py --client acme \
    --diagnose "installateur alarme bordeaux"

   1 [directory] 118712.fr
   2 [directory] 118712.fr
   3 [directory] fr.mappy.com
   4 [directory] 123secu.fr
   5 [directory] instagram.com
   6 [directory] pagesjaunes.fr
   7 [directory] pagesjaunes.fr
   8 [directory] travaux.com
   9 [directory] pagesjaunes.fr
  10 [directory] yelp.com

  directories/marketplaces in top 10: 10
  real competitor sites: 0

  >> VERDICT: directory-dominated SERP.
```

Ten out of ten. No article wins that. Those 218 impressions were the site
appearing *below* a directory wall. The correct play is Google Business
Profile, listings inside the ranking directories, reviews and NAP
consistency — not content.

Cost of avoiding that mistake: **$0.0004**.

## 4. LEVERAGE — where content *can* win

```
$ python3 skills/seo-client-engine/scripts/compete.py --client acme \
    --diagnose "prevention cambriolage entreprise"

  directories/marketplaces in top 9: 1
  real competitor sites: 8
  >> VERDICT: real sites rank here. Content and authority can win.

  acme.fr                       ref_domains=    41 backlinks=     48  <== CLIENT
  competitor-a.com              ref_domains=   310 backlinks=    462
  generali.fr                   ref_domains=  8616 backlinks= 323201
  masecurite.interieur.gouv.fr  ref_domains= 70870 backlinks=25910799

  >> masecurite.interieur.gouv.fr has 70870 referring domains vs the
     client's 41. This is an authority gap, not a content gap.

  !! the backlink crawler last saw HTTP 503 on acme.fr (2026-10-10)
```

Same client, same market, opposite strategy from the previous keyword. The
only thing separating them was looking at the SERP.

Three conclusions from the authority table:

- vs competitor-a (7.5x) — closeable with real link acquisition
- vs generali.fr (210x) — a national insurer, not closeable by an SME
- vs the government portal (1,728x) — concede the position

And a bonus finding: the backlink crawler's last-seen **HTTP 503**, which
together with the six HTTP 500 posts pointed at a hosting problem nobody
had reported.

## 5. The deliverable

What went to the client:

1. Six HTTP 500 posts and a 503 availability issue — fix or redirect
2. Pillar page on `prévention cambriolage entreprise` (the winnable cluster)
3. `installateur alarme bordeaux` reclassified as **local SEO**, not content
4. A link-acquisition programme, because 41 referring domains caps
   everything else
5. The seasonal article shipped as labelled brand content

## Total cost

**$0.0349** in data spend for the full analysis across two client sites,
including the keyword batches, two SERP checks and four backlink profiles.

The most valuable single output was a verdict that said *do not write the
article*.
