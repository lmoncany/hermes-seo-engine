# Measurement — WIN

**What:** recording a baseline before publishing, so a later comparison is
possible at all.

**Why it matters:** most SEO reporting measures the wrong thing because
nobody wrote down the starting point. Without a baseline, every result is
unfalsifiable, which is comfortable and useless.

## Measure clicks, not rankings

Rankings are a proxy. Clicks are the outcome. A page can move from
position 14 to position 9 and gain nothing if the SERP above it is
directories and an AI Overview.

Report in this order:

1. **clicks** — the outcome
2. **impressions** — whether Google is showing the page at all
3. **position** — diagnostic only, for explaining the first two
4. **CTR** — diagnostic, catches title and description problems

## Capture the baseline before publishing

```bash
python3 skills/seo-client-engine/scripts/kwgate.py --client <slug> --striking > \
  baselines/<slug>-$(date +%F).txt
```

Store it. Date it. Search Console retains 16 months of data, but it will
not tell you what you intended to change or why, and next quarter you will
not remember.

Minimum baseline per target:

| field | why |
|---|---|
| target keyword | what was intended |
| volume / difficulty + date | the market at decision time |
| current position, impressions, clicks | the starting point |
| SERP shape verdict | whether content was even the right lever |
| authority gap | the realistic ceiling |

The last two matter most at review time. A page that failed to rank on a
directory-dominated SERP did not fail — it was the wrong play, and the
baseline proves that was known or not known in advance.

## The two-day lag, and the window

Search Console data lags about two days, so "today" is always empty. Use
`endDate` of today minus three. Compare equal-length windows, and prefer
90 days for a site with low traffic — a 7-day window on a site with 20
clicks a week is noise.

## What to report to a client

- what was published, where, with links
- what was verified and how
- the baseline for each target
- what moved since the last report, with the window stated
- what was deliberately not done, and why
- data spend

And the honest caveats:

- if a target was on a directory-dominated SERP, say the lever was never
  content
- if the authority gap is structural, say the ceiling is links
- if a piece was zero-volume seasonal content, say it was brand work, so
  nobody measures it as a ranking play and concludes the channel failed

## What this engine does not measure yet

Stated plainly rather than implied:

- **rank tracking over time** — Search Console gives position but no
  competitor set and no daily history
- **AI citation tracking** — AI Overviews are flagged on a SERP, but
  whether the client gets cited is not tracked
- **Core Web Vitals and render performance** — status codes only
- **schema validity** — plugins report what is set, not what Google accepts
- **local pack position** — detected as a *need*, not measured

Each of these is a real gap. Do not improvise around them; say the data
does not exist.

## Sources

- Google Search Console API `searchAnalytics.query`, `dataState` and the
  documented ~2-day processing lag
- Google Search Central guidance on Search Console data retention (16 months)
