# <Client name> — client reference

Copy this to `skills/seo-client-engine/clients/<slug>.md` when you onboard a client. Keep it
to what actually **differs** from the engine defaults. Delete sections that
do not apply; do not leave them empty and plausible-looking.

Every table gets a date. Next quarter you need to know what moved, not
re-derive it.

---

## Platform

- Stack: WordPress / Astro / Next / Hugo / other
- SEO layer: Rank Math / Yoast / custom layout component
- Builder: Elementor / Gutenberg / none
- Repo (if applicable): `/path/to/clone`, deploy branch
- Locales: e.g. `en`, `de`

## Access

Where credentials live — **a pointer, never the value**. For WordPress,
name the MCP/config block the script reads at runtime. Note explicitly
that the secret must never be printed or pasted into chat.

Available surfaces:
- REST endpoints that work
- MCP abilities that work
- anything that is known to 500 or reject writes

## Write sequence

The exact call order that works, including anything that **must** be a
separate call. This is the section that saves the most time on a retry.

WordPress + Rank Math example shape:

1. POST content to `/wp/v2/posts` (no `rank_math_*` keys — they are
   rejected as custom-meta on many installs)
2. Upload media, then PATCH `alt_text` / `title` / `caption`
3. Set `featured_media` on the post
4. POST SEO meta to the plugin's own endpoint as form data
5. Read back with `context=edit` **and** the plugin's own getter

Static-site example shape:

1. Write the content file with the correct frontmatter
2. Write the translated twin and reciprocal hreflang
3. Run the build; it must pass
4. Commit to a branch; do not push to deploy without instruction

## Content contract

Frontmatter shape or taxonomy ids, with required fields. **Always read a
neighbouring file before writing a new one** — do not invent fields.

```yaml
# paste the real frontmatter of an existing page here
```

Taxonomy ids (these are stable; look them up once):

| name | id |
|---|---|

## URL structure traps

Nested paths, redirecting flat slugs, locale prefixes. List the ones that
bit you.

Always resolve a link through the cached map before writing it:

```bash
python3 skills/seo-client-engine/scripts/sitemap.py --client <slug> --find <term>
```

## Known site issues

Broken pages, bad redirects, cannibalisation, availability problems. Date
each finding. Report these to the client even when nobody asked.

| issue | urls | found | status |
|---|---|---|---|

## Search Console reality

Striking-distance queries with real numbers, and the window they came from.

Window: YYYY-MM-DD to YYYY-MM-DD, property `...`

| query | impressions | clicks | position | verdict |
|---|---|---|---|---|

The **verdict** column is the point: content-winnable, local-SEO,
cannibalised, or wrong-intent. A position without a verdict invites the
wrong action.

## Keyword data

Database and date: `g_xx`, YYYY-MM-DD

| keyword | vol/mo | difficulty | note |
|---|---|---|---|

Include **rejected** keywords and why. A rejection with a reason is worth
more next quarter than a maybe.

## Competitor and authority baseline

Date: YYYY-MM-DD

| domain | referring domains | backlinks |
|---|---|---|
| **client** | | |

State which positions are realistically contestable and which should be
conceded. Conceding a government portal or a national brand out loud is
better than quietly targeting it.

## Editorial stance

- Language, register, formality
- Segment (and whether segments must stay on separate pages)
- Tone constraints
- What must **never** be invented for this client specifically — prices,
  opening hours, certifications, product compatibility, case-study results

## Open recommendations

Ranked, so the next session starts with leverage rather than re-reading.

1.
2.
3.
