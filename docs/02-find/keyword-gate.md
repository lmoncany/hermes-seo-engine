# The keyword gate — FIND, part 1

**What:** a pre-writing check that scores candidate keywords against real
volume, difficulty and SERP features, and returns a literal verdict.

**Why it matters:** the gate exists because of a specific failure. A client
team proposed a seasonal article in French about Christmas burglaries. It
was written — 12,000 characters, sourced, illustrated — before anyone
checked the keywords. The gate, run afterwards, showed:

- `cambriolage noël`, `cambriolage décembre`, `sécurité entreprise vacances`
  — **no recorded search volume at all**
- the keyword the team had been planning to target for months, `casseurs`
  — 720 searches/month, but the SERP returned a knowledge-graph card and
  news results, because in French *casseurs* means rioters, not burglars.
  Pure news intent, worthless for a security installer.

The article was still worth publishing as seasonal brand content. But it
was not an SEO play, and saying so changed how the client measured it.

## Running it

```bash
python3 skills/seo-client-engine/scripts/kwgate.py --client <slug> --striking            # free
python3 skills/seo-client-engine/scripts/kwgate.py --client <slug> --keywords "a,b,c"    # ~$0.0005/kw
python3 skills/seo-client-engine/scripts/kwgate.py --client <slug> --ideas "seed"         # ~$0.0135/seed
```

## Reading the verdict

| verdict | threshold | what to do |
|---|---|---|
| `SEO TARGET` | volume >= 50, difficulty <= 20 | write it |
| `HARD` | real volume, high difficulty | needs a pillar plus links, not one post |
| `THIN` | under 50/month | a section inside a bigger page, not its own page |
| `ZERO-VOLUME` | nothing recorded | **not an SEO article.** Brand/seasonal/newsletter — label it as such |

## SERP feature flags that change the plan

- **`NEWS/ENTITY SERP`** (`kn_graph_card`, `news`) — the query means
  something other than you assumed. Always check before trusting volume.
- **`AI Overview present`** — a citation opportunity. Put a short
  definitional block and one sourced statistic near the top.
- **`high commercial value`** (CPC >= 2) — prioritise. CPC is the
  advertising market pricing that intent for you, which is a stronger
  signal of commercial value than volume.

## Striking distance beats brainstorming

Queries already sitting at position 8-25 with real impressions are demand
Google *already* associates with the site. They are the cheapest wins
available and they require no guessing about what the audience wants.

Buckets:

- **position 8-12** — one focused improvement moves these to page one
- **position 13-25** — needs a real page, or a consolidation
- **high impressions, zero clicks** — intent mismatch or cannibalisation,
  not a volume problem. Diagnose before writing.

A brief from a human still goes through the gate. The job is to come back
with the data, not to comply silently.

## Two traps worth knowing

**Word order is not cosmetic.** On a live travel client:
`boat rental lake garda` = 590 searches/month.
`lake garda boat rental` = no recorded volume. Same words. Gate the exact
phrasing that will go in the H1.

**A zero from a keyword tool does not mean zero traffic.** The same client
shows no recorded volume for `lake garda motorboat tour`, yet Search
Console reports 119 impressions for it. For a site that already ranks, GSC
is the ground truth; the keyword tool is an estimate of a market.
Cross-check both.

## Gate every market in its own locale

Volume is meaningless without the locale it was measured in. The same phrase can
be a flagship keyword in one market and have no recorded demand in another.

A real case from a bilingual European SaaS client: `speed to lead` measures
880/month at difficulty 4 in the US database, and it described the product
precisely, so it was selected as the English flagship. Re-gated against the UK
database it returned **zero recorded volume**. The European equivalent,
`estate agent software`, measures 480/month at difficulty 4 — a keyword that
does not surface in US data at all.

Shipping the first plan would have meant a year of English content aimed at a
phrase nobody in the target market searches for.

The locale also decides whether the authority gap is survivable. For that same
client, US competitors held 87x to 746x its referring domains; UK competitors
held 14x to 29x. Same product, same intent, opposite verdict on whether content
is the right lever.

Rules:

- Never let a client's default database answer for a market it does not cover.
  Pass the locale explicitly, per market.
- A multi-market client needs one gate run per market, not one run reused.
- Check SERP shape in the target locale too. Competitor sets differ by country,
  so an authority comparison from the wrong locale is the wrong comparison.
- When a keyword passes in one locale and fails in another, record both results.
  The failing one is what stops the idea being revived next quarter.

## Cost discipline

Volume is priced per keyword found; ideas per seed. A full monthly gate
for one client is roughly $0.02. Batch every candidate into **one**
`--keywords` call rather than looping — and keep the candidate list wide,
because keywords with no recorded volume are free.

Report the settled spend. The script prints it.

## Sources

- Serpstat `SerpstatKeywordProcedure.getKeywordsInfo` / `getRelatedKeywords`
- Google Search Console API `searchAnalytics.query`
- Both routed through [treg](https://treg.to) so credentials stay server-side
