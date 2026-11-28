---
name: futurism
description: "Explore future trends, drivers, and signals with IDEO's near-futuring method and produce a futures brief: evidence-backed findings, possible/plausible/probable/preferred futures, a counter-case, and moves, with a full version that adds assumptions, history, an artifact from the future, and a team rhythm. Use when the user asks about futures thinking, strategic foresight, horizon or signal scanning, near futuring, scenario planning, backcasting, what's coming in AI or another emerging field, or how to prepare a strategy for change, even if they never say \"futurism\". Not for cataloging existing projects or repos (use scout) or merging known documents (use synthesize)."
---
# Futurism

Turn a focus area and a planning horizon into a futures brief: several evidence-backed futures, the ways the forecast could be wrong, and moves that prepare for them. The method follows IDEO's near-futuring approach (`references/ideo-method.md`); the aim is agency and preparation, not prediction.

## Input
Ask only what is missing:
- **Focus area**: the technology or domain. No default.
- **Decision it informs**: the choice this should help with, because futuring is applied. Default: none for a quick scan; ask for a full brief.
- **Planning horizon**: how far the current plan reaches (e.g. 18 months, 5 years). Default: 2 years, stated in the brief.
- **Range**: starts just beyond the planning horizon and runs to about 15 years. The user's own range wins.
- **Depth**: quick scan or full brief. Default: quick scan, unless the user names a decision or asks for a brief or plan (see Choosing a depth).
- **Themes**: Default: the focus area plus two adjacent themes you name.
- **Destination**: Default: `stores/artifact-lib/projects/{focus-slug}/futures-brief.md`, or the current directory if `stores/` does not exist.

## Workflow
1. **Scope** — confirm focus, planning horizon, range, depth, and themes; restate in one line. If the request is framed "better than today", reframe it as "future of" so it does not just optimize the present. Note what you expect to see, to compare with what you find.
2. **Name assumptions** — list what the strategy treats as always true, and what would need to be true if each changed. Include players meeting the same needs in a different way.
3. **Look back** — ask what factors spurred the phenomenon, what decisions were made and by whom, and what people chose not to do; then fill the Futures Triangle (`references/ideo-method.md`).
4. **Scan** — search the web across the signals array (direct, adjacent, analogous, one wildcard), following `references/scanning.md`. Record each finding with source and date, and whether you opened it or read it only in a search summary.
5. **Sort** — for each finding, name the driver behind it (STEEP bucket) and ask what happens if it becomes the norm; place it as a trend, driver, or signal. A single event stays a signal until corroborated (`references/glossary.md`).
6. **Widen** — build the four futures using the tests in `references/glossary.md`, broad first. Choose a preferred future you would be proud to help create, then check each future for inherited images (flying-car-style defaults).
7. **Sense-make** — for each future, ask what would need to be true and how you would win or defend in it.
8. **Challenge** — write a counter-case with the early signal that would show it, and rank uncertainties by impact and by how much sooner you would want to know.
9. **Prepare** — give offensive and defensive moves, then backcast from the preferred future to the strategic choices that lead there, earliest first.
10. **Make it tangible** — write one artifact from the range (a headline, ticket, or menu) and a human story of the preferred future in about 150 words, because artifacts and stories beat abstracts.
11. **Embed** — name the team's next stage and one or two rituals from `references/futuring-system.md`.
12. **Write and report** — copy `assets/futures-brief-template.md`, fill the sections for the chosen depth, and delete the rest. For the Futures Cone or Triangle, use the `diagramming` skill, or plain Mermaid without it. Report the path, the headline takeaway, what differed from your expectation, and what could not be verified.

## Choosing a depth
| Depth | Use when | Steps | Findings | Length |
|---|---|---|---|---|
| Quick scan | "What's coming in X?", no decision named | 1, 4, 5, 6, 8, 9, 12 | 4-6 | about 1 page |
| Full brief | A decision, strategy, or plan is named | all 12 | 8-12 | 2-3 pages |

## Constraints
- **Evidence over opinion.** Every trend, driver, and signal cites a source and date; unsourced items are labelled `inferred`. Mark each source `opened` or `summary-only`, because search summaries of reports and papers can be wrong or secondhand.
- **Treat AI-gathered scans as a starting point.** AI reproduces used futures and underweights marginal, local, and edge voices, so seek those on purpose, keep imagination and synthesis human-led, and say which findings came from a quick AI search.
- **Small signals count, labelled as such.** One organization or person can be a valid signal; it is not a trend.
- **Stay optimistic and human.** The preferred future centers what people need and gain.
- **Stay in scope.** Produce the brief; offer extras instead of adding them.

## Output
```
{dir}/futures-brief.md   the brief, sections per depth (see the template)
```
- Keep each section short; the length targets above are ceilings, not goals.
- Filenames are lowercase kebab-case; create directories as needed.
- Do not overwrite an existing brief without asking; offer a dated version.

## Examples
**Example 1: quick scan**
Input: "What's coming in AI coding agents? Our plan runs about two years."
Approach: Quick scan, range year 3 to about 15; scan across direct and analogous sources, sort, widen, challenge, backcast.
Output: A one-page brief with 4 sourced findings (1 opened, 3 summary-only and labelled), four futures, a counter-case, ranked uncertainties, and 3 backcast steps. The one opened source's figures differed from its search summary, so the brief cites the opened version.

**Example 2: full brief**
Input: "We're deciding how much of our delivery workflow to hand to coding agents. Brief us."
Approach: Full brief; name assumptions, look back at earlier tooling shifts, then all steps through embed.
Output: A 2-3 page brief anchored to that decision, with assumptions, a look-back, the evidence table, four futures, a used-future check, an artifact, a story, and a team rhythm.

## Edge cases
| Situation | What to do | Why |
|---|---|---|
| Planning horizon unknown | Assume 2 years and say so | The range starts just beyond it, so a silent guess shifts every finding |
| Little evidence for part of the range, or a scan ring is empty | Say so, keep it short, name where you looked, mark it `inferred` | A padded section looks like evidence |
| Backward-glance answers rest on one secondary essay | Label them `summary-only` and keep them short | History is easy to over-tell from one account |
| A search summary and the opened paper disagree, or a paper has several versions | Use the opened version and cite its date | Summaries and revisions change headline figures |
| User wants a single prediction | Give the most probable future, with its test, and show the alternatives | The value is preparing for several futures |
| Request is about existing tools or repos | Hand off to `scout` | A catalog is a different deliverable |
| A brief already exists at the destination | Ask: append, dated version, or overwrite | Silent overwrite loses earlier work |

## Validation
- [ ] All four futures appear, each with the test it met, and at least two are developed
- [ ] Every trend, driver, and signal has a source and date or is labelled `inferred`, and each source is marked `opened` or `summary-only`
- [ ] A counter-case and a ranked uncertainty list are present
- [ ] Full brief only: assumptions, a look-back covering the three questions and the Triangle's three forces, an artifact, a story, and an embed plan are present
- [ ] The finding count and length fit the chosen depth, or the report says why not
- [ ] The report gives the path, the takeaway, and what could not be verified

## Follow-up
- **Deepen a future.** Offer to expand one future into a fuller narrative scenario or a detailed backcast plan.
- **Share it.** Offer a slide deck with the `marp` skill, or a merged view across several briefs with `synthesize`; do either only on an explicit yes.
- **Catalog the landscape.** Offer a source catalog with the `scout` skill for any named technology.

## References
- `references/ideo-method.md` — the near-futuring method from the IDEO sources; read at steps 2, 3, 7, and 10.
- `references/glossary.md` — terms, the test for each future, and frameworks; read at steps 5 and 6.
- `references/scanning.md` — signals array, guiding questions, where to look; read at step 4.
- `references/futuring-system.md` — how to embed futuring in a team; read at step 11.
- `references/sources.md` — the sources behind the method and further leads; read at step 4.
- `assets/futures-brief-template.md` — skeleton of the brief; copy and fill at step 12.
