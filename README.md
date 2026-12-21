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
make install_agent
# clean up any files
make clean
```

---
## Directory Structure
Where things live. For every file with a one-line description, see [INDEX.md](INDEX.md).
```
agent-skills/
├── packages/                          # every skill and command, shipped as Claude Code plugins
│   ├── .claude-plugin/marketplace.json  # registry of all plugins
│   └── <group>/<plugin>/                # e.g. ai/guardrails, dev, writing
│       ├── .claude-plugin/plugin.json   # manifest: which skills/commands the plugin exposes
│       ├── [<area>/]commands/<command>.md
│       └── [<area>/]skills/<skill>/     # SKILL.md + optional scripts/ references/ assets/ evals/
├── templates/skill-name/              # copy to start a skill; its README is the authoring standard
├── toolkit/ai/hooks/                  # legacy link/verify scripts for the old toolkit/ai/{commands,skills} layout
├── config/runtime/runtime.env         # project config, including LOCAL_PLUGINS
├── docs/faq/                          # glossary and curated resources
├── scripts/install.sh                 # environment installer
├── AGENTS.md                          # agent context; CLAUDE.md and GEMINI.md point here
└── INDEX.md                           # generated file index (write-index command)
```
Created locally and gitignored, not in the repo:
- `_build/dotfiles/` — cloned dotfiles repo; `.github/` and `.vscode/` are symlinked from it by `make install`
- `.claude/` — created by `make install_agent`; local plugins are installed into it with `make install_plugin_local`
- `stores/` — linked from an Obsidian vault by `make install`; skill outputs go to `stores/artifact-lib/`

---
## Development Best Practices
- [ ] Guideline Styling Guidelines: `stores/context-lib/guidelines/rules`
- [ ] Artifact Storage: `stores/artifact-lib/projects/`
- [ ] Typecheck when complete making a series of code changes
- [ ] Run Single Tests rather than entire Test Suite
---
