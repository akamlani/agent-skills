# Discovery Question Bank
Use in step 1. Ask in **one batched round**, only for what the user's materials and the codebase haven't already answered, and attach a proposed default so the user can reply "yes" or correct it. Ten answered questions beat thirty open ones.

## How to ask
- Group by theme, numbered, one line each: "Scale: I'm assuming ~5k daily users, <50 req/s peak — right?"
- Offer defaults grounded in what you already know (the stack in the repo, the audience implied by the request).
- If the user says "you decide" or "not sure", record it as an assumption and move on.
- Stop when you can discuss trade-offs without having the basics explained.

## Questions
- **Purpose and users** — What does the system do, who uses it, and what happens if it's down or wrong?
- **Audience for the spec** — Builders, reviewers/stakeholders, or newcomers? This sets depth and jargon.
- **Mode** — New design, document what exists, or propose a change to an existing system?
- **Scale** — Users, requests per second (average and peak), data volume and growth, geographic spread, rate limits.
- **Quality priorities** — Rank the top three: latency, availability, consistency, security/compliance, cost, time to market, maintainability.
- **Constraints** — Budget, deadline, team size and skills, mandated vendors, regulatory or data-residency rules.
- **Tech stack** — Languages, frameworks, cloud/infra, build-vs-buy leanings, things to avoid.
- **Scope and non-goals** — What's in this spec? What is explicitly not being solved now?
- **Integrations** — External systems, APIs, identity providers, payment or messaging services; who owns each and how reliable they are.
- **Data** — What's stored, sensitivity (PII, financial), retention, who can access it.
- **Existing material** — Prior architecture docs, ADRs, diagrams, RFCs, repos, or tickets to build from.
- **Decisions already made** — Choices that are fixed, and choices still open.

## Existing-system shortcuts
Before asking, look for: `README.md`, `AGENTS.md`/`CLAUDE.md`, `docs/`, `adr/` or `docs/adr/`, infrastructure files (Dockerfile, Terraform, Helm, CI config), dependency manifests, and the top-level directory layout. Most "tech stack", "integrations", and "deployment" answers are sitting there. Summarize what you found and ask only the user to confirm it and fill the gaps (intent, scale, priorities — things code can't tell you).
