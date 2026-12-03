# Evidence standard — OPTIMIZE

**What:** the rule that every factual claim in published content is
traceable to a named source with a year, and that unverifiable claims get
cut rather than softened.

**Why it matters:** an agent that writes content will produce a
plausible-sounding statistic on demand. Plausible and wrong is worse than
absent, because it gets quoted, indexed, and eventually corrected in
public.

## The rule

Every statistic, quote, date or named entity in published content must
have a row in the brief's Evidence table:

| claim | source | year | link |
|---|---|---|---|

No row means the claim is **cut**, not hedged. "Studies suggest" and
"industry data shows" are banned — they are fabrication with a
disclaimer. <!-- no-cite: quoting the banned phrases, not using them -->

If a claim is needed and cannot be sourced, mark it `[needs source]`
inline so a human sees it before publication. Never ship an unmarked
guess.

## Prefer the primary source

Aggregators rewrite numbers and lose the year. Go to the publisher.

A worked example: a French security article needed burglary statistics.
The route that worked:

1. A search returned five aggregator blogs quoting different numbers
2. The government statistics portal listing page returned
   cookie-banner HTML to the extractor — useless
3. The ministry press-release URL returned a 404
4. The **PDF of the statistical bulletin** had the real figures, the
   methodology note, and the year

Three failed fetches before the usable source. Expect this; budget for it.
Government and institutional statistics pages are consistently hostile to
extraction while their PDFs are clean.

Final article cited: 211,600 residential burglaries, 61,300 commercial
premises, 41,500 other locations, 2025, SSMSI / ministère de l'Intérieur,
*Insécurité et délinquance en 2025*, 2026 edition. Each number traceable
to one named publication with a year.

## Year anchors in prose

Write the year into the sentence, not just the footnote: "In 2025,
61,300 commercial premises were burgled" rather than "61,300 commercial
premises are burgled". Content gets read years later, quoted by AI
answers, and screenshotted. An undated statistic becomes a wrong
statistic.

## Never fabricate these

Beyond statistics, the categories that cause real damage:

- client names, testimonials, case-study results
- certifications, accreditations, memberships
- awards, rankings, "number one" claims
- prices, opening hours, availability
- product capabilities and compatibility

For a travel client this is existential: a wrong price or opening month
gets the site distrusted and eventually delisted. For a B2B client a
fabricated certification is a legal problem, not an SEO one.

## Internal links are claims too

A link that 301s or 404s is a broken claim about your own site. Resolve
every internal link against the cached link map before publishing:

```bash
python3 skills/seo-client-engine/scripts/sitemap.py --client <slug> --find <term>
```

On the first article written with this engine, **four of six**
hand-written internal links redirected, because service pages were nested
one level deeper than their flat slug suggested. Writing links from memory
fails silently.

## One intent per page

If a draft answers two different search intents, split it. Mixed-intent
pages rank for neither and cannibalise whichever page was already covering
one of them.

Check for cannibalisation before adding a page, not after. On a live
travel client three pages competed for the same boat-tour intent and the
cluster earned **zero clicks from 400+ impressions**. The correct action
was consolidation; publishing a fourth page would have deepened the split.

## The verification checklist

Read back from the live source, never from your own write call's response.
A write that returned HTTP 200 is not a verified change.

- [ ] status matches what was requested (draft unless told otherwise)
- [ ] title, slug, taxonomy, locale correct on authenticated read-back
- [ ] featured image set; alt text, title and caption in the client's language
- [ ] generated images visually inspected: no fake lettering, no invented
      logos, no malformed hardware, no fabricated product detail
- [ ] every internal link returns 200 directly, not via redirect
- [ ] SEO meta read back from the plugin's own endpoint, not assumed
- [ ] every statistic traceable to the Evidence table
- [ ] data spend reported

## Attribution

The idea of a machine-checkable honesty gate — numeric metrics must carry
a measured-source label or the run fails — is taken from
[claude-seo](https://github.com/AgriciDaniel/claude-seo) (MIT), which
enforces it in CI. Worth copying.
