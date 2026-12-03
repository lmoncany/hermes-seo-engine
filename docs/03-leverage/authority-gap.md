# The authority gap — LEVERAGE

**What:** a comparison of the client's backlink profile against the sites
that actually rank for the target keyword.

**Why it matters:** it tells you whether the lever is **content** or
**links**. Those need different budgets, different timelines and different
promises, and conflating them is how SEO retainers lose clients.

## The measurement

```bash
python3 skills/seo-client-engine/scripts/compete.py --client <slug> --diagnose "<keyword>"
python3 skills/seo-client-engine/scripts/compete.py --client <slug> --authority "a.com,b.com"
```

`--diagnose` pulls the SERP, strips out directories, and automatically
profiles the top three real competitors plus the client. About $0.0067 per
domain.

## A real baseline

Measured 2026-12-02 for `prévention cambriolage entreprise`, a SERP where
content *can* win:

| domain | referring domains | backlinks |
|---|---|---|
| **client** | **41** | **48** |
| essentiel-securite.com | 310 | 462 |
| generali.fr | 8,616 | 323,201 |
| masecurite.interieur.gouv.fr | 70,870 | 25.9M |

Three different conclusions from one table:

- **vs essentiel-securite.com (7.5x):** closeable. Real link acquisition
  over a few quarters makes this a fair fight.
- **vs generali.fr (210x):** a national insurer. Not closeable by an SME.
- **vs masecurite.interieur.gouv.fr (1,728x):** a government portal.
  Concede the position; it is not a competitor, it is furniture.

The useful output is not a single verdict but a **ranked list of which
positions are realistically contestable**.

## The 5x rule of thumb

When the best real competitor has 5x or more the client's referring
domains, treat it as an authority gap:

- better copy will not close it
- say so explicitly, with the numbers
- propose link acquisition **alongside** publishing, not instead of it
- adjust the timeline promise: links compound over quarters, not weeks

Below 5x, content quality and intent match are usually the deciding
factors, and the fight is winnable with publishing alone.

## What 41 referring domains actually means

It means the site is close to invisible to Google as an authority, and
every content decision inherits a low ceiling. For a local B2B business
the realistic sources of links are unglamorous and effective:

- local and regional press
- chambers of commerce and trade bodies
- supplier and manufacturer partner pages
- client case studies, published with a link
- local sponsorships and community listings
- professional certification and accreditation directories

None of this is content marketing. It is why a content-only retainer
plateaus.

## A side benefit: availability checks

Backlink providers record the HTTP status they last saw. On the client
above the crawler reported **HTTP 503** at its last crawl — which,
combined with six published posts returning HTTP 500 found by the link
mapper, pointed at a hosting problem nobody had reported.

If the crawler cannot reach the site, neither can Googlebot.

## Honesty rules

- Never present an authority gap as a content problem to justify more
  articles. It is the most common way SEO work becomes busywork.
- Never promise a position when the gap is structural. Promise published
  output, verified fixes, and a ranked opportunity set.
- Concede unwinnable positions out loud. A plan that quietly targets a
  government portal is not a plan.

## Sources

- Backlink summaries routed via [treg](https://treg.to)
  (`treg.web.backlinks.summary`), 2026-12-02
- Referring-domain counts are provider estimates; use them for *ratios*
  between domains, not as absolute truth
