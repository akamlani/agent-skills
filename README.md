# agent-skills
[![License](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-orange)](https://creativecommons.org/licenses/by-nc-sa/4.0/)
[![X](https://img.shields.io/badge/X-@akamlani-blue?logo=x&logoColor=white)](https://x.com/akamlani)

Skills to be used via AI Agents in AI Coding Assistant IDEs.

---

*Quick links:* [Quick Start](#quick-start) · [Directory Structure](#directory-structure) · [Development Best Practices](#development-best-practices)

---
## Quick Start
### 1. Clone the Repository
```shell
git clone https://github.com/akamlani/agent-skills.git
cd agent-skills
```

### 2. Development Installation
```shell
# core setup for dotfiles, vaultspace, directory structure and symbolic links
make install
# coding agent specific setup and coding agent symbolic links
make install_agents
# clean up any files
make clean
```

---
## Directory Structure
```
agent-skills/
├── _build/
│   └── dotfiles/               # cloned dotfiles repo (separate repository)
├── .claude/
│   ├── commands/               # symlinked
│   └── skills/                 # symlinked
├── .github -> _build/dotfiles/.github
├── .vscode -> _build/dotfiles/.vscode
├── config/
│   └── runtime/
│       └── runtime.env         # environment variables and project configuration
├── docs/                       # project documentation
├── packages/                   # Claude Code plugin packages; per-skill files in INDEX.md
│   ├── .claude-plugin/
│   │   └── marketplace.json    # local plugin marketplace registry
│   ├── ai/
│   │   ├── data/               # connectors, synthetic datasets
│   │   ├── datascience/
│   │   │   ├── analysis/       # dataset profiling, data dictionaries
│   │   │   └── features/       # feature ideation
│   │   ├── focus/              # extraction, summarization, synthesis
│   │   └── guardrails/         # sensitive information detection
│   ├── coach/                  # storytelling coaching
│   ├── dev/                    # architect, build, docgen (single manifest)
│   ├── employment/             # ATS keyword extraction
│   ├── finance/                # invoicing
│   ├── product/                # workflows, design, prompt generation
│   ├── research/               # futurism, scouting
│   └── writing/                # PDF cheatsheets
├── scripts/
│   └── install.sh              # environment installer
├── stores/
│   ├── artifact-lib/            # symlinked from obsidian vault
│   ├── context-lib/             # symlinked from obsidian vault (rules, styles, etc...)
├── templates/
│   └── skill-name/             # starter layout for a new skill
├── toolkit/
│   └── ai/
│       └── hooks/
│           ├── link_agents.sh      # links skills/commands into .claude/
│           └── verify_agents.sh    # verifies agent links are correct
├── AGENTS.md                   # shared context for all AI coding agents
├── INDEX.md                    # generated index of every tracked file
├── CLAUDE.md                   # Claude agent context (references AGENTS.md)
├── GEMINI.md                   # Gemini agent context (references AGENTS.md)
└── Makefile                    # setup and install automation
```

---
## Development Best Practices
- [ ] Guideline Styling Guidelines: `stores/context-lib/guidelines/rules`
- [ ] Artifact Storage: `stores/artifact-lib/projects/`
- [ ] Typecheck when complete making a series of code changes
- [ ] Run Single Tests rather than entire Test Suite
---
