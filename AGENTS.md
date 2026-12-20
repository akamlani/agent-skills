# agent-skills

Skills and configuration for AI coding agents used in AI-assisted development.

## Project Overview
- **Package**: `agent-skills`
- **Component Dir**: `toolkit/ai` — currently just `hooks/` (agent/link automation); skills and commands ship as `packages/` plugins instead (see [Skills Inventory](#skills-inventory))
- **Dotfiles**: cloned into `_build/dotfiles/` (separate repository); `.vscode` and `.github` are symlinked from there
- **Stores**: `stores/{artifact-lib,context-lib}` are symlinked from an Obsidian vault (`~/Dropbox/dev-vault/workspace`)

## Setup
```shell
make install         # core setup: dotfiles, vaultspace, directory structure, symlinks
make install_agent   # coding agent setup: creates .claude/, links skills/commands, installs plugins
make link_agents     # re-link skills/commands into .claude/ after changes
make verify_agents   # compare toolkit/ai vs .claude trees
make clean           # remove build artifacts
```

## Key Structure
See README.md's [Directory Structure](README.md#directory-structure) section for the full, current repo tree — not duplicated here.

## Skills Inventory
All skills ship as `packages/` plugins, not under `toolkit/ai/skills/` (which currently holds no skills — see [Key Structure](#key-structure)).

| Package | Skill | Description |
|---------|-------|-------------|
| `ai/focus` | `extraction` | Extract structured information from transcripts, documents, codebases, or web content |
| `ai/focus` | `summarize` | Summarize and synthesize content across formats and sources |
| `ai/focus` | `synthesize` | Aggregate and cross-reference multiple sources — deltas, maturity, gaps, recommendations, code examples, and a unified composite flow diagram |
| `ai/datascience/analysis` | `profiling` | Profile and explore a dataset — schema, quality issues, distributions, relationships — infer the likely business objective and problems, and report ranked findings with next steps |
| `ai/datascience/analysis` | `schema` | Create a data dictionary from a dataset or improve an existing one — YAML with dataset name, description, source, size, and per-column definition, type, units, and allowed values, each tagged observed/inferred/user-provided |
| `ai/datascience/features` | `feature-ideation` | Propose new features from a raw or transformed dataset — ranked candidates with evidence, leakage/cost risks, and a test each; optionally reads supplied plots/tables or generates supporting ones via `scripts/feature_signal.py` |
| `dev/architect` | `architecture-spec` | Create a structured architecture spec / system design doc — scope, components, quality targets, risks, and ADR-style key decisions — with diagrams from `diagramming`, saved to `stores/artifact-lib/projects/{project}/` |
| `dev/architect` | `diagramming` | General-purpose diagrams as code (Mermaid by default) for any subject or surface — architecture views, sequence, flowchart/swimlane, state, ER, pipelines, agent workflows, mind maps, timelines/Gantt, 2x2 matrices, journeys; the shared diagramming skill used by `explain`, `synthesize`, `architecture-spec`, `marp`, and `prioritize` |
| `coach/storytelling` | `strategic-storytelling` | Find, craft, and tell real business stories (Value, Founder, Purpose, Customer) using the method published by Kindra Hall: four story elements, normal–explosion–new-normal arc, Find–Craft–Tell; never invents facts |
| `coach/storytelling` | `self-story` | Reflective coaching to catch a limiting inner story and choose a better one (Catch → Analyze → Choose → Install, from Kindra Hall's *Choose Your Story, Change Your Life*); not therapy |
| `product/design` | `brand-guidelines` | Apply personal brand guidelines to websites, decks, PDFs, and other artifacts |
| `product/design` | `marp` | Author and render Markdown-based slide decks via MARP (marp-cli) to HTML/PDF/PPTX/PNG |
| `ai/data/connectors` | `granola` | Export Granola meeting transcripts (or summary fallbacks) for a date range to local markdown files, organized by date and title |
| `ai/data/synthetic` | `synthetic-dataset` | Generate realistic seeded synthetic tabular datasets from a scenario spec (event logs, entity snapshots, time-series panels) with optional target, column relationships, and seeded data quality issues plus a ground-truth file |
| `dev/build` | `explain` | Explain a repository's architecture, structure, lifecycle phases, design patterns, conventions, and a glossary (definitions, abbreviations, terms) in detail, with Mermaid diagrams, pseudocode, and code excerpts |
| `dev/build` | `refactor` | Refactor code or documentation from various input sources; handles version upgrades, framework migrations, language ports, and design-pattern refactors |
| `dev/build` | `review` | Review uncommitted changes (or a branch, PR, or paths) and report prioritized ❌/⚠️/✅ action items with file:line references; read-only by default; offers a bounded fix-and-re-review loop and opt-in PR comment afterward |
| `dev/build` | `testing` | Choose, write, review, and fix tests — unit, integration, end-to-end, API, regression, and security — plus flaky-test triage, coverage gaps, and legacy-code characterization tests, following the project's own test conventions |
| `dev/docgen` | `write-agent` | Update/synchronize README.md, AGENTS.md, CLAUDE.md, GEMINI.md |
| `dev/docgen` | `write-docstring` | Guided workflow for writing docstrings for functions, classes, and modules |
| `employment` | `ats-keywords` | Extract and categorize ATS keywords from a job posting (URL, pasted text, image, or video), using exact JD phrasing and flagging required vs preferred |
| `ai/guardrails` | `detect` | Detect sensitive information (credentials, identity, contact, financial, organization, protected attributes, infra) by category and report masked violations with severity, location, and a fix; read-only; categories are editable in `categories.json` |
| `finance` | `write-invoice` | Generate a client invoice (XLSX template → PDF) |
| `product/workflows` | `identify` | Brainstorm 8-10 current-state team workflows as AI automation/redesign candidates, tied to a business priority and north star metric |
| `product/workflows` | `prioritize` | Score candidate workflows High/Medium/Low on the 3V framework (Value, Viability, Velocity) and flag assumptions to validate |
| `research` | `futurism` | Explore future trends, drivers, and signals in emerging technologies |
| `research` | `scout` | Search the web for open-source and enterprise projects, repos, models, and datasets on a topic and build a verified source catalog — quick-view table, detailed view, CSV/JSON |
| `writing` | `cheatsheet` | Convert any source (URL, Notion, Markdown, Word, PowerPoint, PDF, notebook, CSV/Excel, text or code) into a PDF cheatsheet: quadrant cards (4 per page, 2 per row, by category) by default, or 1-2 page compact / 1-page executive layouts, with no clipping, no lost text, and images at original resolution; oversize cards split into titled continuation cards; includes a PDF-vs-source verifier |

Keep skills harness-neutral — describe *what* to ask the user; don't name harness-specific tools (e.g. `AskUserQuestion`).

## Commands
| Package | Command | Description |
|---------|---------|-------------|
| `ai/focus` | `search` | Interactive search through codebase or documents |
| `dev/docgen` | `write-index` | Generate a structured INDEX.md with a file tree and one-line descriptors |
| `product` | `prompt-gen` | Generate a prompt from user criteria via meta-prompting |

## Development Best Practices
See README.md's [Development Best Practices](README.md#development-best-practices) section — not duplicated here.
