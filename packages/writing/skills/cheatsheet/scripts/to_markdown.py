"""Convert a local source file to Markdown, extracting images at original quality.

Usage:
    python3 to_markdown.py <input-file-or-notion-url> [--out FILE.md]

Supported: public Notion URLs (notion.site / notion.so), .md .txt, code/config files, .csv .tsv .xlsx .xls, .ipynb, .docx, .pptx, .pdf, .html.
Images go to <out-stem>_assets/ and are referenced relatively. Stats and warnings go to stderr;
read the Markdown yourself afterwards, since conversion cannot judge what matters.
Optional libraries per format: pandas+openpyxl (tables), nbformat (.ipynb), python-docx (.docx),
python-pptx (.pptx), pypdf (.pdf), beautifulsoup4 (.html).
"""
import argparse
import base64
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

CODE_LANGS = {
    ".py": "python", ".js": "javascript", ".ts": "typescript", ".tsx": "tsx", ".jsx": "jsx",
    ".sh": "bash", ".sql": "sql", ".json": "json", ".yaml": "yaml", ".yml": "yaml",
    ".toml": "toml", ".go": "go", ".rs": "rust", ".java": "java", ".c": "c", ".cpp": "cpp",
    ".rb": "ruby", ".r": "r", ".css": "css", ".xml": "xml", ".ini": "ini", ".env": "bash",
}


def fence(text: str, lang: str = "") -> str:
    """Wrap text in a code fence long enough to contain any backtick runs inside it."""
    longest = max((len(m) for m in re.findall(r"`+", text)), default=0)
    ticks = "`" * max(3, longest + 1)
    return f"{ticks}{lang}\n{text.rstrip()}\n{ticks}"


def table(rows: List[List[str]]) -> str:
    """Render rows (first row = header) as a Markdown table; keeps every cell."""
    if not rows:
        return ""
    width = max(len(r) for r in rows)
    clean = [[str(c).replace("|", "\\|").replace("\n", "<br>").strip() for c in r] + [""] * (width - len(r)) for r in rows]
    lines = ["| " + " | ".join(clean[0]) + " |", "|" + "---|" * width]
    lines += ["| " + " | ".join(r) + " |" for r in clean[1:]]
    return "\n".join(lines)


LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+\.)\s")


def join_blocks(blocks: List[str]) -> str:
    """Join blocks with blank lines, but keep consecutive list items together as one tight list."""
    out = ""
    for prev, cur in zip([""] + blocks, blocks):
        tight = prev != "" and "\n" not in prev and "\n" not in cur and LIST_ITEM.match(prev) and LIST_ITEM.match(cur)
        out += ("\n" if tight else "\n\n" if prev else "") + cur
    return out


class Assets:
    """Saves extracted images next to the output and returns their relative Markdown paths."""

    def __init__(self, directory: Path) -> None:
        self.dir = directory
        self.count = 0

    def save(self, blob: bytes, ext: str) -> str:
        self.dir.mkdir(parents=True, exist_ok=True)
        self.count += 1
        name = f"img{self.count:03d}.{ext.lstrip('.') or 'png'}"
        (self.dir / name).write_bytes(blob)
        return f"![]({self.dir.name}/{name})"


def from_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def from_code(path: Path) -> str:
    return f"# {path.name}\n\n## Source\n\n" + fence(path.read_text(encoding="utf-8", errors="replace"), CODE_LANGS.get(path.suffix, ""))


def from_table(path: Path) -> str:
    import pandas as pd
    if path.suffix in {".csv", ".tsv"}:
        sheets = {path.stem: pd.read_csv(path, sep="\t" if path.suffix == ".tsv" else ",", dtype=str, keep_default_na=False)}
    else:
        sheets = {k: v.astype(str).replace("nan", "") for k, v in pd.read_excel(path, sheet_name=None, dtype=str).items()}
    out = [f"# {path.name}"]
    for name, df in sheets.items():
        out.append(f"## {name}\n\n{len(df)} rows x {len(df.columns)} columns\n\n" + table([list(map(str, df.columns))] + df.values.tolist()))
        if len(df) > 200:
            print(f"warning: sheet '{name}' has {len(df)} rows; a cheatsheet should summarize it", file=sys.stderr)
    return "\n\n".join(out)


def from_ipynb(path: Path, assets: Assets) -> str:
    import nbformat
    nb = nbformat.read(str(path), as_version=4)
    lang = nb.metadata.get("language_info", {}).get("name", "python")
    out = [f"# {path.name}"]
    for cell in nb.cells:
        if cell.cell_type == "markdown":
            out.append(cell.source)
        elif cell.cell_type == "code":
            out.append(fence(cell.source, lang))
            for o in cell.get("outputs", []):
                if o.output_type == "stream":
                    out.append(fence(o.text, "text"))
                elif o.output_type in {"execute_result", "display_data"}:
                    data = o.get("data", {})
                    if "image/png" in data:
                        out.append(assets.save(base64.b64decode(data["image/png"]), "png"))
                    elif "text/plain" in data:
                        out.append(fence(data["text/plain"], "text"))
    return "\n\n".join(x for x in out if x.strip())


def from_docx(path: Path, assets: Assets) -> str:
    from docx import Document  # pyright: ignore[reportMissingImports]  # optional dependency
    from docx.table import Table  # pyright: ignore[reportMissingImports]  # optional dependency
    doc = Document(str(path))
    out = [f"# {path.stem}"]
    for block in doc.iter_inner_content():
        if isinstance(block, Table):
            out.append(table([[c.text for c in r.cells] for r in block.rows]))
            for rid in block._tbl.xpath(".//a:blip/@r:embed"):  # figures arranged in table cells
                part = doc.part.related_parts[rid]
                out.append(assets.save(part.blob, Path(str(part.partname)).suffix))
            continue
        for rid in block._p.xpath(".//a:blip/@r:embed"):
            part = doc.part.related_parts[rid]
            out.append(assets.save(part.blob, Path(str(part.partname)).suffix))
        text, style = block.text.strip(), block.style.name if block.style is not None else ""
        level = re.match(r"Heading (\d)", style)
        if not text:
            continue
        if style == "Title":
            out[0] = f"# {text}"
        elif level:
            out.append("#" * min(int(level.group(1)) + 1, 6) + " " + text)
        elif "List Number" in style:
            out.append(f"1. {text}")
        elif "List" in style:
            out.append(f"- {text}")
        else:
            out.append(text)
    return join_blocks(out)


def from_pptx(path: Path, assets: Assets) -> str:
    from pptx import Presentation  # pyright: ignore[reportMissingImports]  # optional dependency
    prs = Presentation(str(path))

    def walk(shapes: Any, skip_id: int) -> List[str]:
        lines: List[str] = []
        for sh in shapes:
            if sh.shape_id == skip_id:
                continue
            if sh.shape_type == 6:
                lines += walk(sh.shapes, skip_id)
            elif sh.shape_type == 13:
                lines.append(assets.save(sh.image.blob, sh.image.ext))
            elif sh.has_table:
                lines.append(table([[c.text for c in r.cells] for r in sh.table.rows]))
            elif sh.has_text_frame:
                for para in sh.text_frame.paragraphs:
                    t = "".join(r.text for r in para.runs).strip()
                    if t:
                        lines.append("  " * para.level + "- " + t)
        return lines

    out = [f"# {path.stem}", "## Slides"]
    for i, slide in enumerate(prs.slides, 1):
        title = slide.shapes.title
        out.append(f"### {i}. {title.text.strip() if title is not None and title.text.strip() else 'Slide'}")
        out += walk(slide.shapes, title.shape_id if title is not None else -1)
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame.text.strip():
            out.append("> Notes: " + slide.notes_slide.notes_text_frame.text.strip())
    return join_blocks(out)


def from_pdf(path: Path, assets: Assets) -> str:
    from pypdf import PdfReader
    reader = PdfReader(str(path))
    out = [f"# {path.stem}"]
    for i, page in enumerate(reader.pages, 1):
        out.append(f"## Page {i}\n\n{(page.extract_text() or '').strip()}")
        for img in page.images:
            out.append(assets.save(img.data, Path(img.name).suffix))
    print("warning: PDF text is extracted without layout; verify tables/figures visually", file=sys.stderr)
    return "\n\n".join(out)


INLINE_TAGS = {"a", "abbr", "b", "br", "code", "del", "em", "i", "img", "kbd", "mark", "s", "small", "span", "strong", "sub", "sup", "u"}


def from_html(path: Path) -> str:
    from bs4 import BeautifulSoup, Tag
    soup = BeautifulSoup(path.read_text(encoding="utf-8", errors="replace"), "html.parser")
    for t in soup(["script", "style", "nav", "footer", "noscript"]):
        t.decompose()

    def inline_nodes(nodes: Any) -> str:
        parts = []
        for c in nodes:
            name = getattr(c, "name", "") if isinstance(c, Tag) else ""
            parts.append(
                f"`{c.get_text()}`" if name == "code" else
                f"**{c.get_text()}**" if name in {"b", "strong"} else
                f"![{c.get('alt', '')}]({c.get('src', '')})" if name == "img" and c.get("src") else
                f"[{inline(c)}]({c.get('href', '')})" if name == "a" else
                inline(c) if isinstance(c, Tag) else str(c))
        return re.sub(r"\s+", " ", "".join(parts)).strip()

    def inline(node: Any) -> str:
        return inline_nodes(node.children)

    def block(node: Any) -> List[str]:
        out: List[str] = []
        loose: List[Any] = []  # text and inline tags sitting directly in a block container

        def flush() -> None:
            text = inline_nodes(loose)
            if text:
                out.append(text)
            loose.clear()

        for c in node.children:
            if not isinstance(c, Tag) or c.name in INLINE_TAGS:
                loose.append(c)
                continue
            flush()
            n = c.name
            if re.fullmatch(r"h[1-6]", n):
                out.append("#" * int(n[1]) + " " + inline(c))
            elif n == "pre":
                out.append(fence(c.get_text()))
            elif n in {"ul", "ol"}:
                out += [("1. " if n == "ol" else "- ") + inline(li) for li in c.find_all("li", recursive=False)]
            elif n == "table":
                out.append(table([[cell.get_text(" ", strip=True) for cell in tr.find_all(["th", "td"])] for tr in c.find_all("tr")]))
            elif n in {"p", "blockquote", "li"}:
                out.append(inline(c))
            else:
                out += block(c)
        flush()
        return [x for x in out if x]

    return join_blocks(block(soup.body or soup))


NOTION_TYPES = {"header": "##", "sub_header": "###", "sub_sub_header": "####"}
IMAGE_EXT = {"image/png": "png", "image/jpeg": "jpg", "image/gif": "gif", "image/webp": "webp", "image/svg+xml": "svg"}


def notion_rich(parts: Any) -> str:
    """Convert Notion rich text ([[text, [[mark, ...], ...]], ...]) to inline Markdown."""
    merged: List[Any] = []
    for piece in parts or []:
        marks = piece[1] if len(piece) > 1 else []
        if merged and merged[-1][1] == marks and not any(m[0] in {"lm", "e", "d"} for m in marks):
            merged[-1][0] += piece[0]
        else:
            merged.append([piece[0], marks])
    out = []
    for text, marks in merged:
        lead, core, trail = re.match(r"(\s*)(.*?)(\s*)$", text, re.S).groups()  # type: ignore[union-attr]
        if not core:
            out.append(text)
            continue
        if not any(m[0] == "c" for m in marks):
            core = re.sub(r"([\\`*_\[\]])", r"\\\1", core)  # literal characters must not become Markdown syntax
        for mark in marks:
            kind = mark[0]
            core = (f"`{core}`" if kind == "c" else f"**{core}**" if kind == "b" else f"*{core}*" if kind == "i"
                    else f"~~{core}~~" if kind == "s" else f"[{core}]({mark[1]})" if kind == "a"
                    else f"${mark[1]}$" if kind == "e"
                    else f"[{mark[1].get('title') or mark[1]['href']}]({mark[1]['href']})" if kind == "lm"
                    else mark[1].get("start_date", core) if kind == "d" else core)
        out.append(lead + core + trail)
    return "".join(out)


def notion_post(host: str, endpoint: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    req = urllib.request.Request(f"https://{host}/api/v3/{endpoint}", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def from_notion(url: str, assets: Assets) -> str:
    """Fetch a public Notion page (notion.site / notion.so) via its page-chunk endpoint."""
    parsed = urllib.parse.urlparse(url)
    found = re.search(r"([0-9a-f]{32})(?:[?#].*)?$", url.replace("-", ""))
    if not found:
        sys.exit("Could not find a 32-character Notion page id in the URL.")
    h = found.group(1)
    page_id = f"{h[:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:]}"
    blocks: Dict[str, Any] = {}
    cursor: Dict[str, Any] = {"stack": []}
    for chunk in range(50):
        data = notion_post(parsed.netloc, "loadPageChunk", {
            "page": {"id": page_id}, "limit": 100, "cursor": cursor, "chunkNumber": chunk, "verticalColumns": False})
        for bid, rec in data["recordMap"].get("block", {}).items():
            val = rec.get("value", {})
            val = val.get("value", val)
            if val and val.get("alive", True):
                blocks[bid] = val
        cursor = data.get("cursor", {"stack": []})
        if not cursor.get("stack"):
            break
    missing = sum(1 for b in blocks.values() for k in b.get("content", []) if k not in blocks)
    if missing:
        print(f"warning: {missing} child blocks were not returned (private or lazily loaded); content may be incomplete", file=sys.stderr)

    def image(bid: str, src: str, alt: str) -> str:
        hosted = src.startswith("attachment:") or "notion" in src or "amazonaws.com" in src
        fetch = (f"https://{parsed.netloc}/image/{urllib.parse.quote(src, safe='')}?table=block&id={bid}&cache=v2"
                 if hosted else src)
        try:
            req = urllib.request.Request(fetch, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                ext = IMAGE_EXT.get(resp.headers.get_content_type(), "png")
                return assets.save(resp.read(), ext).replace("![]", f"![{alt}]")
        except Exception:
            print(f"warning: could not download image {src[:80]}; left as a link", file=sys.stderr)
            return f"![{alt}]({src})"

    def render(bid: str) -> List[str]:
        b = blocks.get(bid)
        if not b:
            return []
        t, props = b.get("type", ""), b.get("properties", {})
        text = notion_rich(props.get("title"))
        kids = [c for k in b.get("content", []) for c in render(k)]
        pad = " " * (3 if t == "numbered_list" else 2)  # children must align with the parent's content column
        nested = ["\n".join(pad + ln for ln in c.splitlines()) for c in kids]
        if t in NOTION_TYPES:
            return [f"{NOTION_TYPES[t]} {text}"] + kids
        if t in {"bulleted_list", "numbered_list", "toggle", "to_do"}:
            mark = {"numbered_list": "1. ", "to_do": "- [x] " if props.get("checked") == [["Yes"]] else "- [ ] "}.get(t, "- ")
            return [mark + text] + nested
        if t in {"quote", "callout"}:
            icon = b.get("format", {}).get("page_icon", "") if t == "callout" else ""
            return [("> " + f"{icon} {text}".strip())] + kids
        if t == "code":
            lang = (notion_rich(props.get("language")) or "").lower().replace("plain text", "")
            caption = notion_rich(props.get("caption"))
            plain = "".join(piece[0] for piece in props.get("title", []))
            return [fence(plain, lang)] + ([f"*{caption}*"] if caption else []) + kids
        if t == "image":
            src = (props.get("source") or [[b.get("format", {}).get("display_source", "")]])[0][0]
            return [image(bid, src, notion_rich(props.get("caption")))] + kids if src else kids
        if t == "divider":
            return ["---"] + kids
        if t == "table":
            cols = b.get("format", {}).get("table_block_column_order", [])
            rows = [[notion_rich(blocks[r].get("properties", {}).get(c)) for c in cols] for r in b.get("content", []) if r in blocks]
            return [table(rows)]
        if t == "equation":
            return [f"$${notion_rich(props.get('title'))}$$"]
        if t in {"page", "column_list", "column", "text", "sub_page", "synced_container"} or text:
            return ([text] if text and t != "page" else []) + kids
        return kids

    root = blocks.get(page_id, {})
    title = notion_rich(root.get("properties", {}).get("title")) or "Notion Page"
    return join_blocks([f"# {title}"] + [c for k in root.get("content", []) for c in render(k)])


MD_IMAGE = re.compile(r"!\[([^\]]*)\]\(\s*(<[^>]+>|[^)\s]+)(\s+\"[^\"]*\")?\s*\)")
FENCE_LINE = re.compile(r"^\s{0,3}(`{3,}|~{3,})(.*)$")


def localize_images(text: str, src_dir: Path, assets: Assets) -> str:
    """Copy images referenced by relative or absolute local path into the assets folder and relink them.

    Needed because the output Markdown usually lives in another directory than the source.
    Remote URLs, data: URIs, and anything inside code fences are left untouched.
    """
    def relink(m: Any) -> str:
        target = m.group(2).strip("<>")
        if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
            return m.group(0)
        path = (src_dir / urllib.parse.unquote(target)).resolve()
        if not path.is_file():
            print(f"warning: image not found, left as is: {target}", file=sys.stderr)
            return m.group(0)
        return assets.save(path.read_bytes(), path.suffix).replace("![]", f"![{m.group(1)}]", 1)

    out: List[str] = []
    fence: Optional[str] = None
    for line in text.split("\n"):
        f = FENCE_LINE.match(line)
        if fence is None and f:
            fence = f.group(1)
        elif fence is not None:
            if f and f.group(1)[0] == fence[0] and len(f.group(1)) >= len(fence) and not f.group(2).strip():
                fence = None
        else:
            line = MD_IMAGE.sub(relink, line)
        out.append(line)
    return "\n".join(out)


HANDLERS: Dict[str, Callable[..., str]] = {
    ".md": from_text, ".markdown": from_text, ".txt": from_text, ".csv": from_table, ".tsv": from_table,
    ".xlsx": from_table, ".xls": from_table, ".ipynb": from_ipynb, ".docx": from_docx, ".pptx": from_pptx,
    ".pdf": from_pdf, ".html": from_html, ".htm": from_html, **{ext: from_code for ext in CODE_LANGS},
}

NEEDS_ASSETS = {from_ipynb, from_docx, from_pptx, from_pdf}


def main() -> int:
    p = argparse.ArgumentParser(description="Convert a local file to Markdown.")
    p.add_argument("source")
    p.add_argument("--out", help="output Markdown path (default: ./<stem>.source.md)")
    a = p.parse_args()
    if a.source.startswith(("http://", "https://")):
        if not re.search(r"notion\.(site|so)", a.source):
            sys.exit("Only Notion URLs are fetched here; fetch other pages with a web tool or browser, "
                     "save the HTML or Markdown, and pass that file.")
        out = Path(a.out) if a.out else Path.cwd() / "notion.source.md"
        assets = Assets(out.with_name(out.stem + "_assets"))
        text = from_notion(a.source, assets)
    else:
        src = Path(a.source).resolve()
        handler = HANDLERS.get(src.suffix.lower())
        if handler is None:
            sys.exit(f"Unsupported type {src.suffix!r}; supported: {', '.join(sorted(HANDLERS))}")
        out = Path(a.out) if a.out else Path.cwd() / f"{src.stem}.source.md"
        assets = Assets(out.with_name(out.stem + "_assets"))
        text = handler(src, assets) if handler in NEEDS_ASSETS else handler(src)
        if handler in (from_text, from_html):
            text = localize_images(text, src.parent, assets)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text.rstrip() + "\n", encoding="utf-8")
    words = len(re.findall(r"\w+", text))
    print(f"wrote {out} | {words} words | {assets.count} images", file=sys.stderr)
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
