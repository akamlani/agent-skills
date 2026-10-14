---
name: skill-name
description: "[What it does in one sentence: what goes in, what comes out.] Use when the user asks to [trigger verbs and phrases], mentions [keywords or tools], or wants [outcome], even if they never say \"[the skill's own term]\". [Scope boundary: not for X or Y.]"
# Optional fields: uncomment what you need, delete the rest. See README.md.
# license: Apache-2.0
# compatibility: Requires Python 3.12+ and uv
# metadata:
#   author: example-org
#   version: "1.0"
# allowed-tools: Bash(uv:*) Read
---
# <Skill Title>
<One or two sentences: what this skill produces and the idea behind how. If it fits, state the shape: "Brief in, X out, then Y.">

<!--
TEMPLATE NOTES (delete every HTML comment block like this one before saving):
- Keep what the skill needs, delete the rest. Required: frontmatter, title + summary, Workflow.
  Everything else is included only when it earns its place. See README.md.
- Write imperatively and say WHY a rule exists; a bare MUST is a yellow flag.
- Stay harness-neutral: describe what to ask the user, not a tool name.
- Keep this file under ~500 lines; push detail into references/ and say when to read each file.
-->

## Boundaries
<!-- OPTIONAL. Use when the domain is sensitive (coaching, health, finance, legal) or when the skill must stay out of something. Put it first so it is read first. -->
- <What this skill is not, and when to stop and say so.>
- <Privacy: what is kept in the conversation and what is never written to a file unless asked.>

## Input
<!-- RECOMMENDED when the skill needs information from the user. Ask only what is missing; give a default for each so the user can say "go". -->
Ask only what is missing:
- **<Item>**: <what to ask>. Default: <default>.
- **<Item>**: <what to ask>. Default: <default>.
- **Destination**: where to save. Default: `stores/artifact-lib/projects/{project}/`, or the current directory if `stores/` does not exist.

## Workflow
<!-- REQUIRED. Numbered, ordered, one action per step with a bold lead-in. Point to a reference file at the step that needs it. For long or branching flows, give each step its own ### sub-section (see the second form below). -->
1. **Scope** — <confirm the target and anything ambiguous; ask only what is missing>.
2. **Start from the template** — copy `assets/output-template.md` to the output path and fill in every `[field]` (with several variants, pick the nearest; see `references/reference-template.md`).
3. **<Do the main work>** — how, per `references/reference-template.md`.
4. **Run** — `uv run --with <dep> python scripts/example.py <args>` (<requirements; what to say if a dependency is missing instead of installing it>).
5. **Verify and report** — <check the result against the Validation list>. Report <paths, key numbers, caveats>.

<!-- Long-form alternative: replace the numbered list above with sub-sections.
### 1. Scope
### 2. Draft
### 3. Review before saving
### 4. Save and summarize
-->

## Choosing a <type>
<!-- OPTIONAL. Use when the skill supports several variants and the first decision is which one. A table keeps the choice scannable. -->
| If the request is | Use | Notes |
|---|---|---|
| <situation> | <variant> | <why or caveat> |

## Guidelines
<!-- OPTIONAL. Judgment that applies across steps (call it Principles if that reads better). Group related bullets under ### sub-headings once there are more than ~6. Explain the reason with each rule. -->
- <Rule>, because <reason>.
- <Rule>, because <reason>.

## Constraints
<!-- RECOMMENDED. Hard rules, each with a one-line reason. Keep to what would actually go wrong without it. -->
- **<Rule>.** <Why it matters.>
- **<Rule>.** <Why it matters.>
- **Stay in scope.** Do what was asked; offer extras instead of adding them.

## Output
<!-- RECOMMENDED. Document where results land and what is in them, so nobody has to read the script to find out. -->
```
<dir>/<file>.<ext>      <what it is>
<dir>/<file>.<ext>      <what it is>
```
- Default path: `stores/artifact-lib/projects/{project}/{name}.<ext>`, relative to the repo root. A path the user gives wins.
- Filenames are short, lowercase, kebab-case slugs. Create directories as needed.
- Do not overwrite an existing file without asking; update it in place with the user's agreement or write a new version.

## Examples
<!-- RECOMMENDED. Two realistic input -> output pairs: a typical request, and one that exercises a default or an optional input. They teach the output shape faster than prose. Use real numbers from a real run, and vary the domain from other skills' examples. Larger examples go in assets/ or references/ (see README.md). -->
**Example 1: <typical request>**
Input: "<a realistic one-sentence user request>"
Approach: <what the skill does, in one line>
Output: <the report or output the user sees>

**Example 2: <request that uses a default or an optional input>**
Input: "<a shorter or messier request>"
Approach: <what is asked, what is defaulted>
Output: <the report or output the user sees>

## Edge cases
<!-- RECOMMENDED. Situations where the obvious path goes wrong. Each row says what to do and why, so the rule generalises. Draw them from real failed or surprising runs. -->
| Situation | What to do | Why |
|---|---|---|
| <Input is missing or ambiguous> | <Ask one focused question, or use the stated default> | <What goes wrong if guessed> |
| <A required tool or dependency is absent> | <Tell the user; do not install silently> | <Surprising side effects> |
| <The result is empty, partial, or fails a check> | <Say so plainly and report what was verified> | <Avoids a false "done"> |

## Validation
<!-- RECOMMENDED. Checkable items, each verifiable against a real artifact (a file, a count, a rendered output). Use "Validation" (singular) as the heading. -->
- [ ] <Output exists at the stated path and opens/parses>
- [ ] <A number in the report matches the artifact it came from>
- [ ] <Each constraint above was honoured>
- [ ] <The final report states <what the user needs to know>>

## Follow-up
<!-- OPTIONAL. End by suggesting a next step, then wait for the user to choose. Anything visible to others or hard to undo needs an explicit yes first. -->
- **<Next step>.** <When to offer it and what it does.>

## References
<!-- RECOMMENDED when bundled files or sources exist. Say WHEN to read each one so it loads on demand. Add a table of contents to any reference over ~300 lines. Entries below name the files this template ships; rename them (and the links above) to match your skill. -->
- `references/reference-template.md` — <what it holds; read it at step 2>.
- `assets/output-template.md` — the skeleton of the file the skill produces; copy and fill it in at step 2.
- `scripts/example.py` — <what it does; see its docstring for usage; run at step 4>.
- [Source title](https://example.com/source) — <what to take from it>.
