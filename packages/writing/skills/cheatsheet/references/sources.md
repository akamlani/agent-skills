# Source Handling

`scripts/to_markdown.py <source> --out <file.md>` converts the source and prints stats (words, images). Compare them with what you expect before structuring.

| Source | How | Notes |
|---|---|---|
| Notion page (`notion.site`, `notion.so`) | `to_markdown.py <url>` | Public pages only. Fetches via the page's public data endpoint; headings, lists, code, tables, callouts, link previews, and images (downloaded at original size). Warns if child blocks were not returned |
| Other web URL | web fetch tool, else browser tool | If the body is just a title or a loading shell, render it in a browser and copy the text, or ask the user to export or paste it |
| Markdown, text | used as is | |
| Code or config file | fenced block under a file heading | Split into one card per function, class, or section when structuring |
| CSV, Excel | one table per sheet, every row kept | Over 200 rows: structure as schema + notable rows + stats, and say the full table is not reproduced |
| Jupyter notebook | markdown cells, code, text outputs, plot outputs saved as images | |
| Word (`.docx`) | headings (Heading 1 becomes `##`), lists, tables, images | |
| PowerPoint (`.pptx`) | one `###` card per slide, with bullets, tables, images, speaker notes | |
| PDF | text per page; images extracted when present | Layout is not preserved. View the PDF and fix tables or figures by hand |
| HTML file | headings, lists, tables, code, images | Navigation, scripts, and footers are dropped |

## Private or blocked pages

Private Notion pages, paywalls, and logins cannot be fetched. Ask the user to export (Notion: Export as Markdown & CSV, or PDF) or paste the content. Do not guess missing sections.

## Limits to report

- Equations and diagrams drawn as vector graphics inside PDFs or slides may need a manual screenshot.
- Embedded videos and live widgets are not reproduced; note them as omitted.
