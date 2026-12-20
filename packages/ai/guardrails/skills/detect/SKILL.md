---
name: detect
description: "Detect sensitive or personal information in text, documents, resumes, transcripts, logs, prompts, or code and report each violation in a readable summary with severity, location, and a suggested fix. Use when the user asks to check, audit, scan, or review content for PII, privacy leaks, secrets, credentials, confidential company details, or anything unsafe to share or publish, or asks whether something is safe to post, send, or commit, even if they never say \"sensitive\". Read-only: it reports, it does not change the content."
---

# Detect Sensitive Information

Find what should not be exposed, judged by category rather than by a fixed list, and report it so a person can act on it in a minute.

## Input

Ask only for what is missing:
- **Content**: pasted text, file paths, a folder, a URL, or an image/PDF (transcribe the text first).
- **Audience** (default `public`): public, employer or client, an LLM or vendor, or internal team. Audience changes severity (see [references/judgment.md](references/judgment.md)).
- **Exceptions**: anything the user intends to share (their own email on a resume, their company name). List these as accepted rather than violations.

## Process

1. **Pattern pass.** Run `python3 -I scripts/scan.py <file>` (save pasted text to a scratch file first). It returns masked candidates with line numbers, grouped by the categories in [assets/categories.json](assets/categories.json).
2. **Judgment pass.** Read the content end to end against every category in `categories.json`, including the judgment-only ones (Organization, Protected Attributes) and the four tests in [references/judgment.md](references/judgment.md). Add findings the patterns missed; drop false positives (placeholders, public company sites, the user's accepted exceptions).
3. **Combination check.** Flag details that are harmless alone but identify someone together (role + employer + dates, a rare project, small-team metrics).
4. **Report** using [assets/report-template.md](assets/report-template.md).

## Report Rules

- Lead with the verdict: whether it is safe to share for the stated audience, plus counts by severity.
- One row per distinct value; repeated occurrences go in the Where column (e.g. `L1, L14`).
- Mask every value in the report (`ja***om`). The report must be safe to share itself.
- Each finding gets one concrete fix: remove, generalize (e.g. "a Fortune 500 retailer"), replace with a placeholder, or move to a secret store.
- Over 25 findings: show all Critical and High rows, then roll up the rest as counts per category.

## Extending

New kind of sensitive information: if it fits an existing category, add a pattern to that category in `categories.json`; otherwise add a category (with an empty `patterns` list if it is judgment-only). No script change is needed. Pass `--categories <file>` to use a project-specific copy.

## Rules

- Read-only: never edit the content.
- Local only: do not paste the content into web searches or other external services.
- Delete scratch copies of the content when done.
- Patterns are not exhaustive; say which categories were checked by judgment only.
