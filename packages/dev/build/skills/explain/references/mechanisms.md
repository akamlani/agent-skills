# Mechanisms and Glossary Reference

Read at the Synthesize step, when naming lifecycle stages, design patterns, and glossary entries. Examples here are starting points, not a checklist: use only what the code actually shows.

## Lifecycle stage taxonomies
| Domain | Typical stages |
|---|---|
| Generic processing | pre-process, processing, post-process |
| RAG / retrieval | indexing, retrieval, (re-ranking), generation, (self-correction) |
| ML training | ingestion, feature engineering, training, evaluation, deployment/serving |
| Web request | request, middleware/auth, routing, handler, response |
| Build/CI | lint, build, test, package, deploy |
| Agent orchestration | planning, tool selection, execution, verification, response |

Rules of thumb:
- List only stages the code implements, because a padded canonical stage (e.g. "re-ranking" that never happens) is a false claim.
- Give distinct subsystems (e.g. ingestion vs. serving) their own stage list instead of forcing one lifecycle.

## Design pattern levels
Name the level next to each pattern.

| Level | Examples |
|---|---|
| Language idiom | Python context managers/decorators; Go implicit interfaces; JS/TS higher-order functions |
| Classic (GoF) | factory, strategy, observer, decorator, dependency injection, singleton, adapter |
| Framework-specific | middleware chains, DI containers, hooks/lifecycle methods, active-record vs. repository |
| Technology/domain | agentic: workflow, supervisor, swarm, router, reflection loop; distributed: pub/sub, event sourcing, CQRS, circuit breaker; web backend: repository, unit of work |

Explain the mechanism as implemented, not the textbook definition.

## Glossary entries
One table, no type column: every row is Term, Meaning, Where used. Entry kinds differ only in what the Meaning says.
| Kind | Meaning column holds | Example |
|---|---|---|
| Definition | domain concept or repo-specific name (class, config key, jargon) | `ModelRegistry`: maps provider names to adapters |
| Abbreviation | the expansion, then what it means here | `RAG`: Retrieval-Augmented Generation |
| Term | term of art, as used in this repo | "supervisor": a coordinating agent that delegates to sub-agents |

If the source does not expand an acronym, write "expansion not stated in source" instead of guessing.
