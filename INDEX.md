# Index

> Auto-generated reference index. Do not edit manually.

## /
- `.env.template` — environment variable template for local configuration
- `.gitignore` — git ignore rules for the repository
- `AGENTS.md` — project overview, structure, setup commands, and skills inventory
- `CLAUDE.md` — Claude agent entry point; delegates to AGENTS.md
- `GEMINI.md` — Gemini agent entry point; delegates to AGENTS.md
- `INDEX.md` — generated reference index of tracked repository files
- `LICENSE` — Apache-2.0 open source license
- `Makefile` — build targets for install, linking agents, and cleanup
- `README.md` — top-level project readme

## config/runtime/
- `runtime.env` — runtime environment variables: package names, plugin lists, dotfiles config

## docs/faq/
- `glossary.md` — definitions for Skill, SubAgent, and Hook concepts
- `resources.md` — curated links: skills standards, design patterns, plugins, tools

## packages/.claude-plugin/
- `marketplace.json` — local plugin marketplace registry listing all available packages

## packages/ai/data/.claude-plugin/
- `plugin.json` — plugin manifest for data connectors and synthetic dataset generation

## packages/ai/data/connectors/skills/granola/
- `SKILL.md` — skill: export Granola meeting transcripts or notes to local markdown by date

## packages/ai/data/synthetic/skills/synthetic-dataset/
- `SKILL.md` — skill: generate seeded synthetic tabular datasets with optional seeded quality issues
- `assets/retail_demand.yaml` — example scenario spec: retail demand dataset
- `assets/saas_churn.yaml` — example scenario spec: SaaS churn dataset
- `assets/security_alerts.yaml` — example scenario spec: security alerts dataset
- `evals/evals.json` — eval prompts for the skill
- `references/scenarios.md` — catalog of supported synthetic dataset scenarios
- `references/spec-format.md` — YAML/JSON scenario spec format reference
- `scripts/generate.py` — spec-driven generator for seeded tabular data with documented quality issues

## packages/ai/datascience/analysis/.claude-plugin/
- `plugin.json` — plugin manifest for dataset profiling and data dictionary tools

## packages/ai/datascience/analysis/skills/profiling/
- `SKILL.md` — skill: profile a dataset, infer its objective, and report ranked quality findings
- `references/business-context.md` — inferring business context and likely problems from data
- `references/criteria-profiling.md` — per-column profiling checklist
- `references/gating-quality.md` — catalog of data quality issues and their gating rules
- `references/report-template.md` — report template for dataset profiling results

## packages/ai/datascience/analysis/skills/schema/
- `SKILL.md` — skill: create or improve a YAML data dictionary for a dataset
- `references/dictionary-format.md` — YAML data dictionary format and field definitions
- `references/improve-checklist.md` — checklist for improving an existing data dictionary

## packages/ai/datascience/features/.claude-plugin/
- `plugin.json` — plugin manifest for feature ideation from datasets

## packages/ai/datascience/features/skills/feature-ideation/
- `SKILL.md` — skill: propose ranked new features with evidence, leakage risks, and tests
- `assets/feature-report-template.md` — template for the feature ideation report
- `evals/evals.json` — eval prompts for the skill
- `references/evidence-and-risk.md` — how to weigh evidence and risk for candidate features
- `references/feature-catalog.md` — catalog of common feature construction patterns
- `scripts/feature_signal.py` — measures column and derived-feature signal for feature ideation

## packages/ai/focus/.claude-plugin/
- `plugin.json` — plugin manifest for the focus AI tasks package

## packages/ai/focus/commands/
- `search.md` — slash command for interactive codebase and document search

## packages/ai/focus/skills/extraction/
- `SKILL.md` — skill: extract structured information from documents, transcripts, or code
- `references/extraction.md` — Python reference for structured output using pandas

## packages/ai/focus/skills/summarize/
- `SKILL.md` — skill: summarize and synthesize content from text, URLs, or media

## packages/ai/focus/skills/synthesize/
- `SKILL.md` — skill: aggregate and cross-reference multiple sources, with deltas, maturity, gaps, recommendations, code examples, and a unified composite flow diagram

## packages/ai/guardrails/.claude-plugin/
- `plugin.json` — plugin manifest for sensitive information detection guardrails

## packages/ai/guardrails/skills/detect/
- `SKILL.md` — skill: detect sensitive information by category and report violations
- `assets/categories.json` — editable sensitive-information category definitions
- `assets/report-template.md` — template for the sensitive information report
- `evals/evals.json` — eval prompts for the skill
- `references/judgment.md` — judgment guide for ambiguous sensitive-information matches
- `scripts/scan.py` — pattern scanner for candidate sensitive information; JSON output

## packages/coach/.claude-plugin/
- `plugin.json` — plugin manifest for coaching tools, starting with storytelling

## packages/coach/storytelling/skills/self-story/
- `SKILL.md` — skill: reflective coaching to replace a limiting inner story
- `references/worksheet.md` — self-story worksheet for catching and choosing a story

## packages/coach/storytelling/skills/strategic-storytelling/
- `SKILL.md` — skill: find, craft, and deliver strategic business stories
- `references/four-stories.md` — the four strategic story types
- `references/sources.md` — sources and attribution for the storytelling method
- `references/story-elements.md` — story elements and the normal-explosion-new-normal arc
- `references/story-finding.md` — how to find real stories in business material

## packages/dev/.claude-plugin/
- `plugin.json` — plugin manifest for development tools, build, and docgen skills

## packages/dev/architect/skills/architecture-spec/
- `SKILL.md` — skill: create a structured architecture specification with ADR-style decisions
- `references/adr.md` — recording architecture decisions in ADR style
- `references/discovery.md` — discovery question bank for architecture specs
- `references/spec-template.md` — architecture specification template

## packages/dev/architect/skills/diagramming/
- `SKILL.md` — skill: create diagrams as code (Mermaid default) for any subject or surface
- `references/architecture-views.md` — architecture view types and when to use each
- `references/diagram-types.md` — catalog of diagram types and their use cases
- `references/domain-recipes.md` — diagram recipes for common domains, including prioritization matrices
- `references/formats-and-surfaces.md` — output formats and rendering surfaces for diagrams
- `references/grounding.md` — provenance and composite labeling rules for diagrams
- `references/mermaid-syntax.md` — Mermaid syntax cheat sheet

## packages/dev/build/skills/explain/
- `SKILL.md` — skill: explain a repository's architecture, structure, lifecycle, and conventions with diagrams
- `assets/explained-template.md` — template for the explanation output
- `evals/evals.json` — eval prompts for the skill
- `references/mechanisms.md` — mechanisms and glossary reference for explanations

## packages/dev/build/skills/refactor/
- `SKILL.md` — skill: refactor code or documentation from various input sources (snippet/file/repo, doc pages/site/clipboard); handles version upgrades, framework migrations, language ports, and design-pattern refactors

## packages/dev/docgen/commands/
- `write-index.md` — slash command to generate a structured INDEX.md for the repo

## packages/dev/docgen/skills/write-agent/
- `SKILL.md` — skill: update and regenerate README.md, AGENTS.md, and CLAUDE.md

## packages/dev/docgen/skills/write-docstring/
- `SKILL.md` — skill: guided workflow for writing docstrings for functions and classes

## packages/employment/.claude-plugin/
- `plugin.json` — plugin manifest for job search tools and ATS keyword extraction

## packages/employment/skills/ats-keywords/
- `SKILL.md` — skill: extract and categorize ATS keywords from a job posting
- `assets/output-template.md` — output template for categorized ATS keywords
- `evals/evals.json` — eval prompts for the skill
- `references/categories.md` — default keyword categories for ATS extraction
- `references/input-sources.md` — handling for URL, text, image, and video job posting inputs
- `scripts/keyword_candidates.py` — ranks candidate ATS phrases from a job description by frequency

## packages/finance/.claude-plugin/
- `plugin.json` — plugin manifest for the finance tools package

## packages/finance/skills/write-invoice/
- `SKILL.md` — skill: generate a client invoice as XLSX then convert to PDF
- `references/{name}_{client}_{date}.xlsx` — invoice XLSX template with placeholder fields

## packages/product/.claude-plugin/
- `plugin.json` — plugin manifest for product workflows, prompt generation, and design tools

## packages/product/commands/
- `prompt-gen.md` — slash command for meta-prompting: generate structured AI prompts interactively

## packages/product/design/skills/brand-guidelines/
- `SKILL.md` — skill: apply personal brand system to websites, decks, PDFs, and artifacts

## packages/product/design/skills/marp/
- `SKILL.md` — skill: author and render Markdown slide decks via MARP to HTML, PDF, PPTX, or PNG
- `references/marp-syntax.md` — Marp syntax and CLI reference
- `references/starter-deck.md` — starter Marp deck template

## packages/product/workflows/skills/identify/
- `SKILL.md` — skill: brainstorm 8-10 current-state team workflows as AI candidates in a 7-column table

## packages/product/workflows/skills/prioritize/
- `SKILL.md` — skill: score candidate workflows High/Medium/Low on 3V (Value, Viability, Velocity), with optional visual

## packages/research/.claude-plugin/
- `plugin.json` — plugin manifest for the research tools package

## packages/research/skills/futurism/
- `SKILL.md` — skill: explore future trends and signals using the IDEO near-futuring method
- `assets/futures-brief-template.md` — skeleton for the futures brief
- `evals/evals.json` — eval prompts for the skill
- `references/futuring-system.md` — embedding futuring in a team
- `references/glossary.md` — futures terms, methods, and frameworks
- `references/ideo-method.md` — near-futuring method from the IDEO sources
- `references/scanning.md` — where and how to scan for trends, drivers, and signals
- `references/sources.md` — people, organizations, and further reading

## packages/research/skills/scout/
- `SKILL.md` — skill: scout open-source and enterprise projects into a verified source catalog
- `assets/catalog-template.md` — skeleton for the quick-view and detailed catalog files
- `evals/evals.json` — eval prompts for the skill
- `references/record-schema.md` — catalog record fields and CSV/JSON mapping
- `references/source-types.md` — where to look per category, query patterns, tag taxonomy

## packages/writing/.claude-plugin/
- `plugin.json` — plugin manifest for the writing package

## packages/writing/skills/cheatsheet/
- `SKILL.md` — skill: convert any source into a PDF cheatsheet with quadrant cards by default
- `assets/base.css` — stylesheet for cheatsheet PDF rendering
- `assets/cheatsheet-template.md` — Markdown skeleton for a cheatsheet
- `evals/evals.json` — eval prompts for the skill
- `references/sources.md` — handling for each supported source format
- `references/structure.md` — structuring cheatsheet Markdown into categories and cards
- `scripts/render_pdf.py` — renders cheatsheet Markdown to PDF via headless Chrome, measuring cards
- `scripts/to_markdown.py` — converts a local source file to Markdown, extracting images
- `scripts/verify_pdf.py` — verifies a cheatsheet PDF against its Markdown source

## scripts/
- `install.sh` — bash installer for the agent-skills environment

## templates/skill-name/
- `README.md` — template readme for a new skill
- `SKILL.md` — template SKILL.md with frontmatter placeholders
- `assets/output-template.md` — template output file for a new skill
- `evals/evals.json` — template eval prompts for a new skill
- `references/reference-template.md` — template reference document for a new skill
- `scripts/example.py` — example script for a new skill

## toolkit/ai/hooks/
- `link_agents.sh` — shell script to symlink skills and commands into .claude/
- `verify_agents.sh` — shell script to verify agent symlinks match the toolkit source
