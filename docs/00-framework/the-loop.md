# The QUALIFY loop

Five stages, in order. Each one can stop the work — that is the point.

```
QUALIFY -> FIND -> LEVERAGE -> OPTIMIZE -> WIN
   ^                                        |
   +-------------- re-cut quarterly --------+
```

| stage | question it answers | stops the work when |
|---|---|---|
| **QUALIFY** | Can this site rank at all? | no routable URLs, no verified Search Console, site down |
| **FIND** | Is there demand, and can a *page* capture it? | zero volume, wrong intent, directory-dominated SERP |
| **LEVERAGE** | Do we have the authority to compete? | authority gap too wide — the lever is links, not copy |
| **OPTIMIZE** | Is the page actually good and verifiable? | unsourced claims, broken links, cannibalisation |
| **WIN** | Did it move, and can we prove it? | nothing measured, so nothing learned |

## Why a loop with brakes

Most SEO automation is a content treadmill: take a topic, generate an
article, publish, repeat. That produces volume and no outcomes, because
three of the five questions above are never asked.

Every stage here is instrumented with a script or a checklist that can
return "stop". A run that stops at QUALIFY with "this site has no
indexable URLs" is a **successful** run — it saved a month of writing
into a void.

## QUALIFY — can this site rank at all?

Before any paid keyword lookup, confirm:

- distinct URLs per page, not a SPA catch-all serving index.html everywhere
- `sitemap.xml` returns XML, not HTML
- a real 404 for unknown paths
- a **verified** Search Console property (`siteOwner`, not `siteUnverifiedUser`)
- homepage and key templates return 200

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://<domain>/this-path-does-not-exist-xyz/
```

A 200 on a nonsense path means SPA catch-all. There are no distinct URLs to
rank and no amount of content fixes it. The deliverable becomes an
engineering ticket.

See [docs/01-qualify/](../01-qualify/indexable-surface.md).

## FIND — is there demand, and can a page capture it?

Two separate questions, and the second is the one usually skipped.

**Demand** comes from volume data plus the client's own Search Console
striking-distance queries (position 8-25 with impressions — demand Google
already associates with the site).

**Capturability** comes from the SERP shape. If the top ten are
directories and marketplaces, a content page will not break through
however good it is. That is a local-SEO and listings problem.

See [docs/02-find/](../02-find/keyword-gate.md).

## LEVERAGE — do we have the authority to compete?

Compare referring domains against the sites that actually rank. A gap of
5x or more is an authority problem, and better copy will not close it.
Say so, and propose link acquisition alongside publishing.

See [docs/03-leverage/](../03-leverage/authority-gap.md).

## OPTIMIZE — is the page good and verifiable?

One intent per page. Every statistic sourced with a year. Every internal
link resolving 200 directly, not via redirect. No new page that
cannibalises an existing one.

See [docs/04-optimize/](../04-optimize/evidence-standard.md).

## WIN — did it move?

Clicks, not rankings. Rankings are a proxy; clicks are the outcome. Record
the baseline before publishing so the comparison is possible later.

See [docs/05-win/](../05-win/measurement.md).

## Attribution

The five-stage loop structure is modelled on
[FLOW](https://github.com/AgriciDaniel/flow) by Agrici Daniel (CC BY 4.0) —
specifically its idea that each stage is a doc pillar with a consistent
What / Why / How / Sources shape so a human, a search engine and an agent
all extract from the same page. The QUALIFY stage and the fail-closed
scripts are this project's own addition, built because the gap that cost
us real time was never "what should we write" but "can this site rank, and
can a page win this SERP".

The honesty-gate and report-output ideas are influenced by
[claude-seo](https://github.com/AgriciDaniel/claude-seo) by the same
author (MIT).
