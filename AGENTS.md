# agent-skills

Skills and configuration for AI coding agents used in AI-assisted development.

## Project Overview
- **Package**: `agent-skills`
- **Component Dir**: `toolkit/ai` — currently just `hooks/` (legacy link scripts for the old `toolkit/ai/{commands,skills}` layout); skills and commands ship as `packages/` plugins (see [Skills and Commands](#skills-and-commands))
- **Dotfiles**: cloned into `_build/dotfiles/` (separate repository); `.vscode` and `.github` are symlinked from there
- **Stores**: `stores/{artifact-lib,context-lib}` are symlinked from an Obsidian vault (`~/Dropbox/dev-vault/workspace`)

## Setup
```shell
make install                     # core setup: dotfiles, vaultspace, directory structure, symlinks
make install_agent               # coding agent setup: creates .claude/, installs marketplace plugins
make install_plugin_local        # validate packages/ and install the LOCAL_PLUGINS from runtime.env
make validate_plugin_local       # validate the packages/ marketplace and plugin manifests
make list_skills                 # list every skill name and path, including the template
make validate_skill SKILL=<dir>  # validate one skill against the Agent Skills spec
make clean                       # remove build artifacts
```

## Key Structure
See README.md's [Directory Structure](README.md#directory-structure) for the repo layout and plugin anatomy, and [INDEX.md](INDEX.md) for every file — not duplicated here.

## Skills and Commands
- Skills and commands ship as plugins under `packages/<group>/<plugin>/`, registered in `packages/.claude-plugin/marketplace.json`; nothing lives under `toolkit/ai/skills/`.
- [INDEX.md](INDEX.md) lists every skill, command, and supporting file with a one-line descriptor; regenerate it with the `write-index` command after adding, moving, or removing files.
- Each skill's `SKILL.md` frontmatter `description` is the source of truth for what it does and when it triggers — don't restate it elsewhere.
- `dev/architect/diagramming` is the shared diagramming skill; other skills (`explain`, `synthesize`, `architecture-spec`, `marp`, `prioritize`) call it instead of defining their own diagram rules.
- Follow [`templates/skill-name/`](templates/skill-name/README.md) when creating or critiquing a skill: copy the directory to start one, and use its README (anatomy, frontmatter, section catalog, writing rules, finish checklist) as the standard a skill is reviewed against.
- Keep skills harness-neutral — describe *what* to ask the user; don't name harness-specific tools (e.g. `AskUserQuestion`).

## Development Best Practices
See README.md's [Development Best Practices](README.md#development-best-practices) section — not duplicated here.
