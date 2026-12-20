---
name: architecture-spec
description: "Create a structured architecture specification (system design doc) for any software system, any tech stack, any scale — new designs, documentation of an existing system, or a proposed change. Captures goals and scope, components and diagrams, data and interfaces, quality targets, risks, and the key decisions with their trade-offs in ADR style. Make sure to use this skill whenever the user wants to design, document, formalize, align on, or review how a system is structured, even if they say 'design doc', 'tech spec', 'RFC', 'system design', 'architecture for [project]', 'help me spec out [system]', 'document my architecture', or 'write down why we chose X'. Not for explaining an existing codebase's architecture on demand (use explain) or for refactoring code."
---
# Architecture Spec
Produce a clear architecture specification that lets an engineer who wasn't in the room build the system, and lets a reviewer challenge its decisions. The decisions and their reasons are the most valuable part, so favor those over exhaustive description of obvious things.

## Workflow
1. **Discover** the context
2. **Shape the outline**
3. **Draft iteratively**
4. **Review** before saving
5. **Save and summarize**

### 1. Discover
- Work out the mode: a *new design*, *documenting an existing system*, or a *proposed change* to one. For an existing system, survey what's there first (README, `AGENTS.md`, directory structure, config, prior ADRs and diagrams, or the `explain` skill if available) so you don't ask the user what the code already answers. If the user supplies a document, link, or notes, build from that.
- Ask only for what's still missing, in a single batched round, and offer a sensible default for each question so the user can simply confirm. Cover purpose and users, audience for the spec, scale, constraints, tech stack, scope and non-goals, integrations, existing docs, and — most useful for trade-offs — which qualities matter most (latency, cost, availability, security, speed to ship). `references/discovery.md` has a question bank.
- Move on once you can discuss trade-offs without needing the basics explained. Whatever stays unknown becomes a labeled assumption or open question; never invent facts to fill a gap.

### 2. Shape the outline
Pick the depth the situation deserves: a lightweight spec (context, components, key decisions, risks) or a full one. Start from `references/spec-template.md`, drop sections that don't apply, and add ones that do. Show the outline — section titles with a one-line intent each — and get a nod before drafting.

### 3. Draft iteratively
Write a section or a small group at a time and confirm before expanding the next; a correction at the outline stage costs far less than one after ten pages.
- **Record decisions with their reasons.** For each significant choice, capture the context, the options considered, the pick, and the consequences, in ADR style (`references/adr.md`). A decision with no rejected alternative is usually an unexamined default.
- **Diagram with the `diagramming` skill.** Ask it for at least a system context view and a container view, plus a sequence for each key flow (and data or deployment views when they matter), handing it the component names, protocols, and flows you've settled so far — it handles type choice, Mermaid syntax, and validation. If that skill isn't available, draw a simple Mermaid `flowchart` for context and one for containers, with every box named and every arrow labeled. Label each diagram as proposed (to-be) or as-is, and keep its names identical to the prose — they must agree.
- **Quantify.** Give quality attributes numbers (p95 latency, availability, throughput, data volume, RPO/RTO) or mark them "TBD — needs an owner". Do a back-of-envelope capacity check where scale matters.
- **Keep facts, assumptions, and open questions visibly separate**, so a reader knows what is settled.
- **State failure modes and security** for anything with external dependencies or user data — these are where designs quietly fail.
- **State what's out of scope.** It prevents the spec from silently growing.
- Prefer clarity over completeness; cut sections that restate the obvious.

### 4. Review before saving
Read the draft as a skeptical reviewer would: can each goal be traced to a component? Does every integration say what happens when it fails? Does each quality target have a design answer? Do the diagrams render and match the text? Does each decision list alternatives? Does each open question have an owner? Fix what you can, and tell the user about the gaps you can't.

### 5. Save and summarize
- Default path: `stores/artifact-lib/projects/{project}/{system-name}-arch-spec.md`, relative to the current repo root, with `{project}` and `{system-name}` as lowercase kebab-case slugs. Create directories as needed; a path the user gives wins. Don't overwrite an existing spec without asking — update it in place with their agreement or write a new version.
- Give a 2-3 sentence summary of the most important architectural decisions captured, plus the biggest open question.
- Offer next steps: split decisions into standalone ADR files (`adr/NNNN-title.md`), or export the spec to another format.

## References
- [adr.github.io](https://adr.github.io) — Architectural Decision Records: what they are, templates (Nygard, MADR, Y-statements), and decision logs.
- [MADR](https://adr.github.io/madr/) — Markdown ADR template: context, drivers, options, outcome, consequences, confirmation.
