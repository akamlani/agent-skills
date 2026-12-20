# Spec Template
Starting skeleton for step 2. Keep only the sections that earn their place — a lightweight spec might be just 1, 3, 5, 9, and 10. Each section lists what belongs in it and when to drop it.

```markdown
---
title: {System name} — Architecture Spec
status: draft            # draft | in review | accepted | superseded
date: {YYYY-MM-DD}
owners: [{names or roles}]
audience: {builders | reviewers | newcomers}
---
```

## 1. Overview
Purpose, users, and the problem solved, in a short paragraph. Say what kind of document this is (new design, existing system, proposed change). Always include.

## 2. Goals, non-goals, and scope
What the system must achieve, what it explicitly will not do, and what is out of scope for this spec. Non-goals prevent scope creep; keep them concrete.

## 3. Requirements and quality attributes
The few functional requirements that shape the design, then quality attributes with numbers: latency, availability, throughput, durability, security/compliance, cost ceiling. Mark unknown targets "TBD — owner". Always include.

## 4. Constraints and assumptions
Budget, deadlines, team skills, mandated technology, regulatory limits — and the assumptions you're making where facts are missing. Label each assumption so it can be validated.

## 5. System context
Who and what interacts with the system (users, external systems). Context diagram (via the `diagramming` skill). Always include.

## 6. Architecture overview
Major containers/components, each with its single responsibility, its technology, and who owns it. Container diagram (via `diagramming`). Describe how they communicate (sync/async, protocols). Always include.

## 7. Data
Core entities, storage choices and why, data flow, consistency needs, retention, and migration. Drop for stateless systems.

## 8. Interfaces and integrations
Public APIs/contracts, events, and each external dependency with its failure behavior (timeouts, retries, fallbacks). Include the contract style and versioning approach.

## 9. Key flows
Sequence diagrams (via `diagramming`) for the two to four flows that matter most, including one unhappy path.

## 10. Key decisions
The decision log in ADR style: one entry per significant choice (see `adr.md`). The heart of the spec.

## 11. Cross-cutting concerns
Cover each briefly, or say why it's not applicable:
- **Security and privacy:** authN/authZ, secrets, data classification, threat highlights.
- **Reliability:** failure modes, redundancy, backup/recovery, RPO/RTO.
- **Observability:** logs, metrics, traces, alerts, SLOs.
- **Performance and scale:** capacity estimate, bottlenecks, scaling approach.
- **Deployment and operations:** environments, CI/CD, rollout, rollback, on-call.
- **Cost:** main cost drivers and levers.

## 12. Risks and open questions
Ranked risks with mitigations; open questions each with an owner and a decide-by point.

## 13. Phasing (optional)
How to get there incrementally: first slice, what comes later, what can be deferred. Drop if everything ships at once.

## 14. Glossary (optional)
Only for terms a newcomer would trip on.
