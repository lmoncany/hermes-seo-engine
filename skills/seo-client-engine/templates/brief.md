# Article brief — <client> — <target keyword>

Fill this from gate output, not from intuition. If a field is unknown,
write "unknown", never a plausible guess.

## Target

- **Primary keyword:** `...`
- **Volume / difficulty:** 000 / 00  _(Serpstat <db>, YYYY-MM-DD)_
- **Current position:** 00.0, 000 impressions, 0 clicks _(GSC, 90d to YYYY-MM-DD)_
  — or "not ranking"
- **Secondary keywords:** `...`, `...`
- **SERP features:** AI Overview / also_asks / local_pack / video / none
- **Gate verdict:** SEO TARGET | HARD | THIN | ZERO-VOLUME
- **If ZERO-VOLUME:** state the real purpose (seasonal, newsletter, brand,
  sales-enablement) so nobody measures it as an SEO page.

## Intent

One sentence: what the searcher wants, and what they do next.
If you cannot write it in one sentence, the keyword covers two intents —
split the page.

## Angle

The specific take. Not the topic — the argument or the practical promise.

## Structure

- H1:
- H2s (3-7):
- FAQ questions (from `also_asks`):
- Snippet-targetable block: a definition, a table, or a numbered list that
  answers the primary query in under 60 words

## Evidence

| claim | source | year | link |
|---|---|---|---|

Every statistic needs a row. Prefer the primary source (government,
official statistics body, the company's own filing) over an aggregator.
No row means the claim gets cut, not softened.

## Internal links

Verified with `sitemap.py --find`, resolved URLs, all 200:

- `...` — anchor: `...`
- `...` — anchor: `...`

## Deliverable

- Platform target: WordPress post / Astro mdx + DE twin / other
- Taxonomy / frontmatter: category ids, `type`, `relatedPillars`, `hreflang`
- Image: brief for generation, plus intended alt text in the client's language
- Final status: draft / publish / commit-to-branch
- Word count target:

## Done when

- [ ] Gate verdict recorded above
- [ ] All internal links return 200 directly
- [ ] Every stat has an Evidence row
- [ ] Image vision-checked (no fake text, logos, malformed hardware)
- [ ] SEO meta read back from the plugin's own endpoint
- [ ] Status matches the brief
- [ ] treg spend reported
