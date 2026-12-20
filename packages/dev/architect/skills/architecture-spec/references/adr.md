# Recording Decisions (ADR style)
An Architectural Decision Record captures one architecturally significant decision and why it was made — the context, the alternatives, and the trade-offs accepted. In a spec, these live in the "Key decisions" section; they can later be split out as standalone files (`adr/NNNN-title-with-dashes.md`, four-digit sequence, as MADR does).

## What deserves a decision entry
Choices that are costly to reverse or that shape quality attributes: data store, sync vs. async communication, monolith vs. services, build vs. buy, auth model, consistency model, cloud/vendor lock-in, major framework. Skip routine choices that follow an existing convention.

## Format (MADR-lite)
```markdown
### D{N}. {Short title: problem and chosen solution}
- **Status:** proposed | accepted | rejected | deprecated | superseded by D{M}
- **Context:** 2-3 sentences — the problem and the forces at play.
- **Drivers:** the qualities or constraints that decide it (e.g. p95 < 300 ms, small team, EU data residency).
- **Options considered:**
  1. {Option A}
  2. {Option B}
  3. {Option C}
- **Decision:** {chosen option} — because {the reason tied to the drivers}.
- **Consequences:** good — {…}; bad or accepted cost — {…}.
- **Revisit when:** {trigger, e.g. >10M rows, a second region, team doubles}.
```
The optional MADR extras — *Confirmation* (how you'll verify the implementation follows the decision) and per-option pros and cons — are worth adding for high-stakes choices.

## Example
```markdown
### D3. Use a managed Postgres instead of DynamoDB for order data
- **Status:** accepted
- **Context:** Orders need multi-row transactions with refunds and reporting joins; the team knows SQL well.
- **Drivers:** strong consistency, ad hoc reporting, 3-person team, ~50 writes/sec peak.
- **Options considered:** 1. Managed Postgres  2. DynamoDB  3. Self-hosted Postgres on VMs
- **Decision:** Managed Postgres — transactions and joins are first-class, and operating it ourselves isn't worth the effort at this scale.
- **Consequences:** good — simple reporting, familiar tooling; accepted cost — vertical scaling limits and a single-region primary until read replicas are needed.
- **Revisit when:** sustained writes exceed ~2k/sec or we need multi-region writes.
```

## Quality bar
- At least two real options; "do nothing" counts when it's genuinely viable.
- The reason refers to the drivers, not to preference ("it's popular" isn't a driver).
- Consequences name a cost. A decision with only upsides hasn't been examined.
- Never rewrite history: when a decision changes, mark the old one *superseded by* the new entry instead of editing it away.
