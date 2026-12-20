# Formats and Surfaces
Choose the format from where the diagram will be seen, then deliver it the way that surface needs.

## Which tool
| Tool | Use when |
|---|---|
| **Mermaid** (default) | The diagram lives in markdown, should diff cleanly, and the surface renders it (GitHub, GitLab, many docs sites, Artifacts). Covers most diagram types in this skill. |
| **PlantUML** | The team already uses it, or you need rich UML (detailed class, component, or deployment notation) that Mermaid handles poorly. |
| **D2** | Larger architecture diagrams where automatic layout and styling matter more than markdown-native rendering. |
| **Graphviz (DOT)** | Big, dense graphs (dependency graphs, call graphs) where you need a layout engine to place hundreds of nodes. |
| **ASCII / plain text** | Terminals, code comments, commit messages, or any place nothing renders. Fine for small trees and simple flows. |
Stick with Mermaid unless the surface or the size of the diagram gives a concrete reason not to. If you use another tool, say which and give the user the command or viewer to render it.

## Per surface
- **Markdown (README, specs, PRs, ADRs):** a fenced ` ```mermaid ` block inline, right next to the text it explains, with a one-line caption. Emit the fence as-is even in conversation; most surfaces render it, and if the current one may not, say so in a line.
- **Docs sites:** confirm the site's markdown renderer supports Mermaid (many need a plugin); if not, export an image.
- **Slides (Marp, PowerPoint, Keynote):** Mermaid fences don't render on slides. Export to SVG (sharp when scaled) or PNG and embed the image, e.g. in Marp `![w:700](diagrams/flow.svg)`. Keep a slide diagram to about eight nodes or fewer, labels large enough to read when projected, and split a bigger flow across slides.
  - Export with the Mermaid CLI through `npx`: `npx -p @mermaid-js/mermaid-cli mmdc -i diagram.mmd -o diagram.svg`. Its first run downloads a headless browser, so tell the user and get a yes before running it; if Node isn't available, say so instead of installing anything. Remove files produced only to test the export.
- **Artifacts / HTML pages:** use a Mermaid script on the page, or inline SVG when you need full control over the look.
- **Terminal and code comments:** ASCII, kept under ~80 columns.
```
repo/
├── packages/
│   ├── core/
│   └── data/
└── tests/
```

## Accessibility and styling
- Always add a caption or alt text that states what the diagram shows in a sentence, so a reader (or screen reader) gets the point without parsing the picture.
- Never rely on color alone to distinguish things; pair color with shape or a label.
- Keep colors minimal and legible on both light and dark backgrounds. Use a brand palette only when the user supplies one or a brand skill applies, and use it sparingly.
- Prefer left-to-right for flows read as sentences, top-down for hierarchies, and keep reading order consistent within a document.
