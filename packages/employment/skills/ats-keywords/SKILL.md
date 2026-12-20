---
name: ats-keywords
description: "Extract and categorize ATS keywords from a job posting, given as a URL, pasted text, a screenshot or image, or a video of the posting. Use when the user shares a job link, pastes a job description, attaches a posting image or video, or asks for ATS keywords, keyword gaps, or what terms to put on a resume, even if they never say ATS."
---

# ATS Keywords

Turn a job posting into a categorized keyword set that matches how the ATS will literally read it.

## Input

Accept any of these; ask only for what is missing:
- **URL**: fetch the page. Several URLs in one message are separate roles, fetched in parallel.
- **Pasted text**: use as is.
- **Image or screenshot**: read it visually and transcribe the posting text.
- **Video**: see [references/input-sources.md](references/input-sources.md) for frame and transcript handling.

If a page is JavaScript-rendered or empty, try one web search for an aggregator copy. If the title or body still can't be confirmed, stop and ask for pasted text. Never score against an assumed title; state which URLs failed.

## Process

1. **Confirm the posting.** Note the title, company, and location from the source.
2. **Get candidates.** Run `python3 -I scripts/keyword_candidates.py <text-file> --top 60` on the posting text. Treat its output as a frequency-ranked candidate list, not the answer. Skip boilerplate it surfaces (benefits, EEO text, "equal opportunity").
3. **Curate.** Keep exact phrases as the JD writes them, since ATS matching is literal. Add a variant or acronym only when the JD uses just one form (e.g. "retrieval-augmented generation" and "RAG"). Flag each term as **required** or **preferred** when the JD distinguishes them.
4. **Categorize** using the default groups in [references/categories.md](references/categories.md). Adjust group names to the role family.
5. **Output** using [assets/output-template.md](assets/output-template.md), in this order:
   - Header line: location, type, source.
   - **Top 10**: the ten highest-priority phrases, ranked, one per line.
   - **Category table**: one row per category, with Required and Preferred columns; phrases in inline code, comma-separated. Put a term in Required when the JD doesn't distinguish.
   - **Notes**: at most 3 bullets (exact wording to copy, what the JD stresses).

With 2+ postings, give each role its own section, then a **Shared across roles** block (terms appearing in every role) with one line on which to front-load.

## Rules

- Exact JD wording first. Do not rewrite a phrase into a "better" one.
- Do not invent keywords the posting does not mention.
- Keep categories that have content only; drop empty ones.
- Max ~8 phrases per table cell; split a category if it needs more.
- Only list single-word terms when they are real skills or tools (e.g. `XGBoost`), not filler like "data" or "models".
- Only use the candidate script as a helper; judgment decides the final list.
