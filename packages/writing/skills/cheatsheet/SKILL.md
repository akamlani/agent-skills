---
name: cheatsheet
description: "Convert any source into a downloadable PDF cheatsheet: a web URL, Notion page, Markdown, Word, PowerPoint, PDF, Jupyter notebook, CSV/Excel, or a text or code file. Default layout is numbered quadrant cards, 4 per page (2 per row, landscape; also portrait), one page set per category; also a 1-2 page compact sheet or a 1-page executive summary. Use when the user asks for a cheatsheet, cheat sheet, quick reference, one-pager, study sheet, or printable summary of a page, document, notebook, deck, or codebase file, even if they never say \"PDF\". Nothing is clipped or dropped and images keep their original resolution."
---

# Cheatsheet

Turn a source into a structured Markdown sheet, then render it to PDF without cutoffs or data loss.

## Input

Ask only for what is missing:
- **Source**: URL, file path, or pasted text. Several sources become one sheet with one category per source.
- **Layout** (default `slides`, 4 cards per page unless the user asks otherwise):

| Layout | Result | Use when |
|---|---|---|
| `slides` (default) | Numbered quadrant cards, **4 per page, 2 per row**, landscape by default (`--portrait` also gives 2 per row); each category starts its own pages; a diagram sits beside its text; long code runs in two columns on wide cards. `--per-page 6` gives 3 per row in landscape, 2x3 in portrait | the default for any source |
| `compact` | 1-2 dense multi-column pages | the user asks for a condensed 1-2 page sheet |
| `executive` | 1 page of essentials | the user asks for a one-page summary (content is selected, see below) |

- **Extras**: paper (`letter` default, `a4`), orientation (`--portrait` or `--landscape`), font (`--font`, default 8.5 pt), output path (default next to the source).

## Setup

Needs Google Chrome or Chromium (`CHROME_BIN` overrides detection). Run scripts with:
`uv run --no-project --with markdown-it-py --with pypdf python3 scripts/<script>.py ...`
Add `--with` for the source format: `pandas --with openpyxl` (CSV/Excel), `nbformat` (notebook), `python-docx`, `python-pptx`, `beautifulsoup4` (HTML).

## Process

1. **Ingest** to Markdown (details: [references/sources.md](references/sources.md)):
   - File or Notion URL: `scripts/to_markdown.py <source> --out <work>/source.md`. Images land in `<work>/source_assets/` at original quality.
   - Other URL: fetch it with a web tool; if the body is empty (JavaScript page), use a browser tool, else ask for an export.
   - Pasted text: use as is.
2. **Read all of the converted Markdown.** Note word, image, code-block and table counts so you can check them later.
3. **Structure** it as `cheatsheet.md` using [references/structure.md](references/structure.md) and [assets/cheatsheet-template.md](assets/cheatsheet-template.md): `# Title`, `## Category`, `### Card`. One card per idea or section; group cards into categories by theme.
   - `slides` and `compact`: reorganize only. Keep every sentence, code block, table, and image.
   - `executive`: select the essentials (definitions, decision rules, key numbers); omit examples and detail. List the omitted topics in your reply and offer the full version.
4. **Render**: `scripts/render_pdf.py cheatsheet.md [--layout compact|executive] [--per-page 4|6] [--portrait] [--paper a4] [--pages N]`.
   - In `slides`, Chrome measures every block and a card too tall for its quadrant is split at block or code-blank-line boundaries into continuation cards with a `2/3` counter in the header. A direct overflow check tightens the packing automatically. Read the final line: `ok`, `flowed`, or `over-target` all keep every item.
   - In `compact` and `executive`, the font shrinks until the page target is met.
5. **Verify**: `scripts/verify_pdf.py cheatsheet.md cheatsheet.pdf [--pages <limit>]`. Require `RESULT: PASS`; `INCONCLUSIVE` means the text passed but images could not be counted, so check them by eye. Then view the pages yourself for layout problems (cards split mid-thought, large empty quadrants).
6. **Deliver** the PDF path with one short report: layout, pages, cards per page, font size, verification result, and anything omitted (executive) or flowed past the target.

## Rules

- Never clip: wrap long code and URLs, never set fixed heights or `overflow: hidden` in a theme.
- Never re-encode, shrink, or crop source images; the renderer embeds them at original pixels.
- If a layout cannot fit at a legible size, keep everything, report the page count it needs, and offer another layout.
- Do not invent content. Credit the source (title and URL or filename) in the intro line.
- Remove scratch files (converted Markdown, assets, HTML) when done unless the user wants them.
