---
name: diagramming
description: "Create clear diagrams as code (Mermaid by default) for any subject and any surface: software architecture (context, containers, components, deployment), sequence and request flows, flowcharts and swimlane processes, state machines, ER/data models, data and ML pipelines, agent/LLM workflows, mind maps and hierarchies, timelines and roadmaps, 2x2 prioritization matrices, user journeys, and git branching. Make sure to use this skill whenever the user asks to draw, sketch, diagram, visualize, map out, chart the flow of, or 'show how X works' for anything — a system, process, plan, schema, codebase, organization, or idea — even if they never say 'diagram', and whenever another document or skill (a spec, explanation, synthesis, README, PR description, slide deck, scoring table) needs a diagram. Not for charts of numeric data (use a data-visualization skill) or for generating or editing raster images."
---
# Diagramming
Turn any subject — a system, process, plan, dataset, organization, or idea — into a diagram that answers one question clearly. A diagram that tries to show everything shows nothing, so decide what it must answer before drawing a single box. Other skills (explanations, specs, syntheses, slide decks) call this one; when a caller supplies names, flows, or scope, treat those as the source of truth and return the diagram, a caption, and any assumptions.

## Workflow
1. **Clarify** the subject, the audience, the single question the diagram must answer (who talks to whom? in what order? what states? what depends on what? when? how do options compare?), and the **surface** where it will be shown (markdown, docs site, slides, terminal). If the user hasn't said, infer it and state the assumption. For an existing system or document, read the code, config, or text for the *real* names and relationships instead of inventing boxes.
2. **Pick the type** from the question (table below; each type in `references/diagram-types.md`, context-specific recipes in `references/domain-recipes.md`).
3. **Pick the format** from the surface (`references/formats-and-surfaces.md`). Mermaid is the default because it lives in markdown, diffs cleanly, and renders in most places; slides need an exported image, terminals need ASCII.
4. **Pick one level of detail.** One diagram, one concern, one level. Split anything over ~12 nodes; collapse deep or repetitive substructure into a single labeled node. For structure, zoom context → containers → components only as far as the reader needs (`references/architecture-views.md`).
5. **Draw it** following the rules below and `references/grounding.md`.
6. **Validate.** Check syntax against `references/mermaid-syntax.md`. If a renderer or validator is already available, render it; if not, say the diagram wasn't rendered rather than implying it was. Then check it against its source: every box and arrow traces to the code or prose, and nothing important is missing.
7. **Deliver** with a one-line caption saying what it shows (and its status: as-is, proposed, or hypothetical). Put it inline by default; save a `.mmd` file or image only when asked or when the surface needs one. List any assumptions you made.

## Choosing a type
| The question is... | Use |
|---|---|
| What is it, and who/what does it touch? | System context |
| What are the runnable pieces, and how is one built inside? | Container / component view |
| What happens, in what order? | Sequence (include one unhappy path) |
| What are the steps or decisions, and who does each? | Flowchart / swimlane |
| What lifecycle does it follow? | State diagram |
| How is the data shaped? | ER diagram |
| Where does it run, and where are the trust boundaries? | Deployment |
| How does data move and change? | Data flow / pipeline |
| How do ideas, topics, or people relate or break down? | Mind map / hierarchy / tree |
| What happens when, over time? | Timeline / Gantt |
| How do options compare on two axes? | 2x2 quadrant |
| What does a person experience, step by step? | User journey |
| How do branches and releases relate? | Git graph |

## Drawing rules
- **Ground every element.** Every box and arrow comes from the source; never invent components, edges, or steps to make a diagram look complete.
- **Label every arrow** with what flows and how ("order event: Kafka", "charge: REST"); an unlabeled arrow hides the most important information.
- **Let shape carry meaning**: one shape for stores, another for queues, another for external systems and people, kept consistent across a document.
- **State the diagram's status** — as-is (observed), to-be (proposed), or hypothetical (a composite) — so it can't be mistaken for something else.
- **Show trust boundaries** (as subgraphs) when security matters and the failure path when reliability matters.
- **Use the prose's names**, and never a Mermaid reserved word as a node ID; keep the real name in the label.
- **Keep styling minimal.** Custom colors often break in dark mode or print; use shape and grouping instead.
- **Split rather than shrink**; two readable diagrams beat one cramped one. If the subject doesn't support a meaningful diagram, say so instead of forcing one.

## References
- `references/diagram-types.md` — what belongs in each type, with a small verified example.
- `references/domain-recipes.md` — what to draw for a repo, agent workflow, pipeline, process, roadmap, API, prioritization matrix, or slide.
- `references/architecture-views.md` — context, container, component, and deployment views with the zoom-in rule.
- `references/grounding.md` — keeping a diagram faithful: provenance, status labels, alternatives, when to skip.
- `references/formats-and-surfaces.md` — Mermaid vs. other tools; per-surface delivery (markdown, slides, terminal); accessibility.
- `references/mermaid-syntax.md` — syntax cheat sheet and the pitfalls that break rendering. Read before writing anything non-trivial.
- [Mermaid docs](https://mermaid.js.org) and the [C4 model](https://c4model.com) — the underlying syntax and the layered way of showing architecture.
