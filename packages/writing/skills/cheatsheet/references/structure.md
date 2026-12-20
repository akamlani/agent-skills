# Structuring the Cheatsheet Markdown

The renderer reads exactly three heading levels. Everything else is card content.

```
# Title                       one per sheet
Intro line: what it is and the source.   (shown as an "Overview" card)
## Category                   a group; in slides it gets its own pages and color
### Card                      one self-contained quadrant: text, lists, tables, code, images
```

## Choosing categories

- Group by theme (patterns, tools, commands, principles), not by position in the source.
- Use 3-8 categories. With only one natural group, use a single category.
- Each card stands alone: a reader should not need the card above it.
- Order by use: definitions first, then how-to, then reference.

## Sizing cards for quadrants

- One idea per card; aim for a diagram or a short explanation plus one code block or table that fits a quarter page.
- Do not shorten a card to make it fit. The renderer splits oversize cards into titled continuation cards (`Routing (2/3)`) at block boundaries, and code at blank lines.
- If a card is mostly long code, split it yourself into meaningful sub-cards ("Routing: schema", "Routing: graph") instead; that reads better than automatic splits.
- Put the diagram first in a card: it renders at original resolution within the quadrant.

## Preserve everything (slides, compact)

- Keep every sentence, list item, table row, code block, and image from the source. Move and group; do not delete or paraphrase.
- Keep code blocks in fenced blocks with their language. Keep image links as `![alt](path)`.

## Executive selection

- 5-8 cards: definitions, decision rules, the one diagram or table that explains the rest, key numbers.
- Drop worked examples, long code, and background.
- Tell the user what was omitted.

## By source type

| Source | Cards |
|---|---|
| Docs, articles | one per section |
| Slides | one per slide, grouped by deck section |
| Notebook | one per analysis step: markdown intro, code, output |
| Code file | one per function or class, with its signature and purpose |
| CSV/Excel | schema card, key stats card, a sample or full table card |
| Multiple sources | one category per source |
