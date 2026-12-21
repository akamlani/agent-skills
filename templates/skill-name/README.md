# Skill Template

A starting point for a new skill. This whole directory (`templates/skill-name/`) is the copyable skeleton, and this README explains the choices so you can decide what to keep. It is authoring guidance, not part of a skill, so delete it from your copy when you are done.

## Use it
```shell
cp -r templates/skill-name packages/<package>/skills/<skill-name>
```
Then, in the copy:
1. Fill in `SKILL.md`. Delete every section the skill doesn't need and every HTML comment block.
2. Delete the `references/`, `scripts/`, `assets/`, and `evals/` entries you don't use. An empty or placeholder file is worse than none.
3. Rename the directory to match `name:` in the frontmatter (lowercase kebab-case).
4. Run through [Finish checklist](#finish-checklist), then delete this `README.md` from the copy.

## Anatomy
```
<skill-name>/
├── SKILL.md            required: frontmatter + instructions
├── README.md           template only: this guide; delete from your copy
├── scripts/            executable code for deterministic or repetitive work: run, don't re-write
├── references/         docs read on demand (formats, rules, long tables)
├── assets/             files used in the output: templates, starter specs, fonts, icons
└── evals/evals.json    optional: test prompts for skill-creator's eval loop (development-only)
```
`scripts/`, `references/`, and `assets/` are the standard bundled-resource folders. The spec allows any extra files or directories; your repo's convention is to avoid other top-level folders so skills look alike. A file the skill copies, edits, or uses goes in `assets/`; one it only reads goes in `references/`. `evals/` is skill-creator's convention for test cases. It is optional and is never read when the skill runs; delete it before release if you don't want it in the packaged skill. See [Detailed examples](#detailed-examples) for where larger examples go.

Loading is layered: the frontmatter is always in context, the `SKILL.md` body loads when the skill triggers, and everything else loads only when the body points at it. That is why `SKILL.md` stays short (under ~500 lines) and says *when* to read each file.

## Using assets
`assets/` holds files the skill *uses to produce its output*. It does not hold instructions. Nothing in `assets/` is loaded automatically: a file is touched only when `SKILL.md` tells the agent to, so large or binary files cost nothing until used.

There are three ways to use one. `SKILL.md` should say which, in the Workflow step that needs it:

| Pattern | What the Workflow step says | Typical assets |
|---|---|---|
| **Fill-in template**: copy it, replace the fields | "Copy `assets/output-template.md` to `<dir>/report.md`. Replace every `[field]` and delete sections that don't apply." | report, invoice, or deck skeletons |
| **Starter input**: copy it, edit it, feed it to a script | "Copy the nearest `assets/<name>.yaml` to `<dir>/spec.yaml`, edit it for the request, then run `scripts/generate.py spec.yaml`." | the `synthetic-dataset` starter specs |
| **Static resource**: use as-is, never edited | "Put `assets/logo.png` in the header." / "Look up codes in `assets/codes.csv`." | logos, fonts, lookup tables, schemas |

How to write the reference in `SKILL.md`:
- **Name the file, the step, and the verb.** Use a path from the skill root and say copy, edit, or use as-is. "See `assets/`" gives the agent nothing to act on.
- **Copy before editing.** Never edit an asset in place; it is shared by every run. Write the edited copy to the output path.
- **Link it directly from `SKILL.md`.** Keep references one level deep, not asset → reference → asset.
- **Keep instructions out.** Rules and explanations go in `SKILL.md` or `references/`. An asset carries only a header comment saying what it is and when to copy it (`#` in YAML, `<!-- -->` in Markdown/HTML; see `assets/output-template.md`). Formats that can't hold a comment (JSON, images) are described in the selector table instead.
- **With two or more assets, add a selector table.** A "situation → use this file" table in a reference file (`references/reference-template.md` has one), linked from the Workflow step that picks. Without it the choice is guesswork.
- **One home per fact.** If the same content is in an asset and a reference, one will go stale. Keep it in one place.

## Detailed examples
Keep two short input/output examples in `SKILL.md`'s `## Examples`. Anything bigger goes in a bundled folder, chosen by what the skill does with it:

| The skill... | Put it in | Example |
|---|---|---|
| copies and edits it, or runs it | `assets/` (see [Using assets](#using-assets)) | an output template the skill fills in; a starter spec fed to a script |
| only reads it to learn what good output looks like | `references/examples.md`, or `references/examples/<name>.md` if there are many | a full sample report, a before/after pair |
| needs it only as test input | `evals/files/` | fixture data for an eval prompt (development-only, never shipped as an asset) |

Conventions:
- **Scale.** Up to 3 or 4 examples, list them in the selector table. Beyond that, group by category, and add a table of contents to any file over ~300 lines.
- **Real runs only.** Anything the skill executes or copies must have been run end to end before it ships. Sample outputs in `references/` come from a real run, not from imagination.

## Frontmatter
| Field | Rule |
|---|---|
| `name` | Lowercase letters, digits, and single hyphens only (max 64); must match the parent directory name. The template ships `skill-name/` containing `name: skill-name`, so it validates as-is. Avoid a name that is a prefix of another skill's (`synthetic-data` vs `synthetic-dataset`). |
| `description` | The only thing that decides whether the skill triggers. Say what it does (inputs → outputs), when to use it (verbs, keywords, tools), and a scope boundary. Be a little pushy: include phrasings that don't use the skill's own term. Max 1024 characters, and **no angle brackets** (`<` or `>`, so no `->` arrows either); the template uses `[square brackets]` for placeholders here. Wrap in double quotes and escape inner `"`. |
| `license` | Optional. A license name (`Apache-2.0`) or the name of a bundled license file. Keep it short. |
| `compatibility` | Optional, max 500 characters. Environment requirements (intended product, system packages, network access), only when they aren't obvious. Most skills don't need it. |
| `metadata` | Optional. A map of string keys to string values for anything the spec doesn't define (`author`, `version`). Make keys reasonably unique to avoid collisions. Quote numbers (`version: "1.0"`) so they stay strings. |
| `allowed-tools` | Optional, experimental. A space-separated string of pre-approved tools, e.g. `Bash(git:*) Bash(jq:*) Read`. Support varies by agent, so don't rely on it for behaviour the skill can't work without. Tool names are harness-specific, which cuts against the harness-neutral rule, so use it sparingly. |

The optional fields ship commented out in the template's frontmatter. Uncomment only what you use: `quick_validate` accepts exactly `name`, `description`, `license`, `allowed-tools`, `metadata`, and `compatibility`, and rejects anything else.

Keep all "when to use" information in `description`, not in the body: the body isn't read until after the skill has triggered.

## Section catalog
Order below is the recommended order. Heading names are the repo's most common ones; use them so skills read alike.

| Section | Status | Use it for | Seen in |
|---|---|---|---|
| `# Title` + summary | Required | One or two sentences: what it produces and the shape of the flow | all |
| `## Boundaries` | Optional | Sensitive domains; what the skill is not; privacy rules. Goes first so it's read first | `self-story`, `strategic-storytelling`, `identify` |
| `## Input` | Recommended | What to ask, with a default for each, "ask only what's missing" | `marp`, `prioritize`, `identify` |
| `## Workflow` | Required | Numbered steps with bold lead-ins; `###` sub-sections per step for long or branching flows | all |
| `## Choosing a <type>` | Optional | A decision table when the skill has variants | `testing`, `diagramming` |
| `## Guidelines` / `## Principles` | Optional | Judgment that spans steps; each rule with its reason | `testing`, `profiling`, `synthesize` |
| `## Constraints` | Recommended | Hard rules, each with a one-line reason | `synthetic-dataset` |
| `## Output` | Recommended | Layout tree, default path, naming, overwrite policy | `marp`, `explain`, `synthetic-dataset` |
| `## Examples` | Recommended | Two input → output pairs: a typical request, and one using a default or optional input | `synthetic-dataset` |
| `## Edge cases` | Recommended | Where the obvious path goes wrong: situation, what to do, why | none yet; the spec recommends it |
| `## Validation` | Recommended | `- [ ]` items checkable against a real artifact | `marp`, `synthesize`, `synthetic-dataset` |
| `## Follow-up` | Optional | Next step to offer; consent for anything outward-facing | `review` |
| `## References` | Recommended | Bundled files with *when* to read them; external sources | `architecture-spec`, `futurism`, `review` |

**Why this order.** The body is read once, top to bottom, after the skill triggers, so the order follows the run itself:
1. Stop conditions and what to gather: *Boundaries*, *Input*.
2. What to do: *Workflow*, then the lookup table it points at (*Choosing a type*).
3. How to judge it: *Guidelines* (soft judgment), then *Constraints* (hard rules). They are the same kind of content at different strength, so they sit together.
4. What comes out: *Output* defines it, *Examples* show it, *Edge cases* show where it goes wrong. Examples follow Output so they illustrate a layout the reader has already seen.
5. Checking and wrap-up: *Validation* directly after the things it checks, then *Follow-up*, then *References* last, since they are read only on demand.

Optional sections drop out without disturbing the order. Existing skills agree on the relative order of Workflow → Output → Validation → References.

**Validation vs. Constraints.** Constraints are rules the skill follows while working. Validation items are checks run at the end. A constraint usually has a matching validation item; don't write the same sentence in both, point the check at the evidence (the file, the count).

**Heading consistency.** Several skills use `Validations` or `Workflow Instructions`. Prefer `Validation` and `Workflow` for new skills.

## Writing rules
- **Imperative, with reasons.** "Record the seed, so a result can be reproduced" beats "ALWAYS record the seed". A rule without a reason gets applied rigidly or dropped.
- **Ask only what's missing, and give a default.** Every question costs the user a turn.
- **Harness-neutral.** Say what to ask the user, never a harness-specific tool name.
- **Generalise.** Write for the kind of request, not the one you tested on. Avoid fiddly rules that only fix one example.
- **Bundle repeated work.** If every run would write the same helper, put it in `scripts/` and call it; document usage in its docstring and have it print the numbers the report needs.
- **Don't install silently.** If a needed tool is missing, tell the user instead of installing it.
- **Confirm before outward-facing actions** (posting, publishing, deleting) and show the exact content first.
- **Examples are realistic and varied.** Use real numbers from a real run; don't reuse the same story across skills.

## Paths and naming
- Default output path: `stores/artifact-lib/projects/{project}/…`, relative to the repo root. A path the user gives wins.
- Filenames: short, lowercase, kebab-case. Create directories as needed. Ask before overwriting.

## Finish checklist
- [ ] `name` matches the directory and is unique among skills; `description` names triggers *and* a scope boundary
- [ ] Both validators pass: `python -m scripts.quick_validate <skill-dir>` from the skill-creator directory, and `skills-ref validate <skill-dir>` (the Agent Skills reference library, which also checks that `name` matches the directory)
- [ ] Edge cases come from real failed or surprising runs, not guesses
- [ ] No placeholder (`<…>`, `[…]`) or template comment left anywhere in the body or description
- [ ] `SKILL.md` has Workflow plus only the sections it needs, in the catalog's order
- [ ] Only the standard folders are used (`scripts/`, `references/`, `assets/`, plus optional `evals/`), and every file in them is pointed to from `SKILL.md` with when to use it
- [ ] Every script and runnable asset was run end to end, and every other asset was opened; the Example and Output sections match what they really produced
- [ ] Each asset is named in a Workflow step with its verb (copy, edit, or use as-is); with two or more, a selector table says which to pick, and each has a header comment where the format allows
- [ ] This `README.md` is deleted from the copy
- [ ] Validation items are each checkable against a real artifact
- [ ] Registered: the package's `.claude-plugin/plugin.json` `skills` path covers it (new package: also add it to `packages/.claude-plugin/marketplace.json`)
- [ ] `INDEX.md` regenerated with the `write-index` command so the new skill's files are listed
- [ ] Validated with `make validate_skill SKILL=<dir>`; a new plugin is added to `LOCAL_PLUGINS` in `config/runtime/runtime.env` and installed with `make install_plugin_local`
- [ ] Optional: `evals/evals.json` has 2–3 realistic prompts; run them with and without the skill before trusting it
