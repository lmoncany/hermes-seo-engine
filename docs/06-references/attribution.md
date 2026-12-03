# Attribution

This project is original work. It was built after studying two repositories
by **Agrici Daniel**, and it borrows structural ideas from both. Neither
contains any of this project's code, and none of their code is vendored
here.

## FLOW — https://github.com/AgriciDaniel/flow

Licensed CC BY 4.0 (content) and MIT (code). 121 stars at time of writing.

**What was borrowed, conceptually:**

- **A named multi-stage loop whose stages are documentation pillars.**
  FLOW is Find · Leverage · Optimize · Win. This project is
  Qualify · Find · Leverage · Optimize · Win — the three middle stage names
  are FLOW's, and the debt is acknowledged.
- **A consistent per-document shape** (What / Why / How to apply / Sources)
  so a human reader, a search engine and an AI agent all extract from the
  same page.
- **An explicit evidence standard**: year anchors written into prose,
  inline citations with publisher, and unverifiable claims dropped rather
  than hedged.

**What is different here:**

- FLOW is a knowledge base. This is an executable engine: scripts that
  return exit code 2 and stop the work.
- The **QUALIFY** stage is this project's addition. It exists because the
  expensive failures encountered in practice were never "what should we
  write" but "can this site rank at all, and can a page win this SERP".
- Multi-client operation — a registry, per-client references, a cached link
  map — is this project's own design.

## claude-seo — https://github.com/AgriciDaniel/claude-seo

Licensed MIT. A Claude Code plugin: 29 sub-skills, 20 sub-agents, 37
releases.

**What was borrowed, conceptually:**

- **A machine-checkable honesty gate.** claude-seo requires numeric
  keyword metrics to carry a measured-source label and fails the run
  otherwise. That idea is the backbone of
  [docs/04-optimize/evidence-standard.md](../04-optimize/evidence-standard.md)
  and the CI check in this repo.
- **Fail-closed guards.** A failing precondition blocks rather than passing
  an exit code through. Mirrored in the `BLOCKED` client status.
- **A deterministic inventory stage before analysis** — crawl first, judge
  second.
- **Durable report artifacts** the client keeps, rather than a dashboard.

**What is different here:**

- claude-seo is a Claude Code plugin with slash commands and hooks. This is
  a portable skill plus plain Python scripts; it runs under Hermes Agent
  but the scripts have no agent dependency at all.
- **Data routing.** claude-seo wires per-provider credentials
  (DataForSEO, SE Ranking, Profound) that the operator holds. This project
  routes every data call through [treg](https://treg.to), which keeps
  credentials server-side and picks a provider per call. The practical
  effect is that onboarding a new client needs no new API keys.
- Scope is deliberately much smaller: five stages, three scripts, one
  registry. No sub-agent fan-out.

## Honest statement of novelty

The genuinely new contributions here are:

1. The **QUALIFY gate** — an indexable-surface check that refuses to plan
   content for a site with no routable URLs or no verified Search Console
   access.
2. The **SERP-shape check** — classifying a results page as
   directory-dominated versus contestable *before* writing, which in
   testing overturned the most attractive-looking keyword on a live client.
3. The **multi-client registry plus cached link map**, which makes
   cross-client work repeatable and stops internal links from silently
   redirecting.
4. **treg-routed data access**, so the whole engine works on a new client
   without provisioning any per-provider credential.

Everything else is an implementation of ideas that were already good.

## Other acknowledgements

- [treg](https://treg.to) — the tool-routing layer every data call goes
  through.
- [Hermes Agent](https://hermes-agent.nousresearch.com) by Nous Research —
  the agent runtime the skill plugs into.
- FLOW itself credits the influence of *Ski Slope Strategy 3.0* by Chris
  Von Wilpert (Content Mavericks); noted here for the chain of provenance.
