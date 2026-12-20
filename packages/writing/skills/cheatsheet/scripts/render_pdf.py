"""Render a structured Markdown cheatsheet to PDF with headless Chrome, never clipping content.

Markdown structure: `# Title`, optional intro text, `## Category` sections, `### Card` blocks.

Usage:
    python3 render_pdf.py <cheatsheet.md> [--layout slides|compact|executive]
        [--per-page 4] [--portrait|--landscape] [--font 8.5] [--pages 2] [--paper letter|a4]
        [--page-per-category] [--theme FILE.css] [--out FILE.pdf] [--min-font 6.5]

Layouts:
  slides (default): quadrant cards, N per page (default 4 = 2 per row x 2 rows in portrait), one
      page set per category. Chrome measures every block; a card too tall for its quadrant is
      split at block boundaries (code at line boundaries) into continuation cards "Title (2/3)".
  compact / executive: dense multi-column pages; the font shrinks until the page target is met.
Nothing is ever clipped: overflow is detected by page count and answered with tighter packing,
then by letting content flow onto extra pages.
Requires markdown-it-py, pypdf and Google Chrome/Chromium (CHROME_BIN overrides the lookup).
"""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from markdown_it import MarkdownIt
from pypdf import PdfReader

PALETTE = ["#2563eb", "#059669", "#d97706", "#7c3aed", "#dc2626", "#0891b2", "#be185d", "#4d7c0f"]
PAPER_MM = {"letter": (215.9, 279.4), "a4": (210.0, 297.0)}
MARGIN_MM = 10.0
SLIDE_MARGIN_MM = 7.0
TWO_COL_LINES = 12  # code fragments with at least this many lines use two columns...
TWO_COL_MIN_MM = 120.0  # ...but only when a card is at least this wide (landscape quadrants)
GAP_EM = 0.5
MEDIA_TEXT_CHARS = 900
IMG_ONLY = re.compile(r"^\s*<p>\s*<img[^>]*>\s*</p>\s*$")
PX_PER_MM = 96 / 25.4
FONT_STEPS = [14.0, 13.0, 12.0, 11.0, 10.0, 9.5, 9.0, 8.5, 8.0, 7.5, 7.0, 6.5, 6.0]
SAFETY_STEPS = [0.97, 0.92, 0.85, 0.78, 0.7]
FLOW_FONT = 10.0
LONG_CARD_CHARS = 600
HEADING = re.compile(r"^(#{1,3})\s+(.+?)\s*#*\s*$")
FENCE_LINE = re.compile(r"^\s{0,3}(`{3,}|~{3,})(.*)$")
CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome",
]
MEASURE_JS = """
window.addEventListener('load', function () {
  var px = function (el) { var s = getComputedStyle(el);
    return el.getBoundingClientRect().height + parseFloat(s.marginTop) + parseFloat(s.marginBottom); };
  var out = {fs: parseFloat(getComputedStyle(document.documentElement).fontSize), units: {}};
  document.querySelectorAll('.u').forEach(function (u) {
    out.units[u.dataset.uid] = {h: u.getBoundingClientRect().height,
      atoms: Array.prototype.map.call(u.querySelectorAll('[data-a]'), px)};
  });
  out.chrome = document.getElementById('empty-card').getBoundingClientRect().height;
  out.head = px(document.getElementById('page-head'));
  document.documentElement.setAttribute('data-m', JSON.stringify(out));
});
"""
OVERFLOW_JS = """
window.addEventListener('load', function () {
  var bad = 0;
  document.querySelectorAll('.page').forEach(function (p) { if (p.scrollHeight > p.clientHeight + 2) bad++; });
  document.documentElement.setAttribute('data-over', String(bad));
});
"""


@dataclass
class Card:
    title: str
    body: List[str]

    def is_empty(self) -> bool:
        return not self.title and not "".join(self.body).strip()


@dataclass
class Category:
    title: str
    cards: List[Card]


@dataclass
class Doc:
    title: str
    intro: str
    categories: List[Category]


@dataclass
class Unit:
    """One top-level block of a card: a plain block, a list (atoms = items) or code (atoms = lines)."""
    kind: str
    html: str = ""
    items: List[str] = field(default_factory=list)
    ordered: bool = False
    start: int = 1
    lang: str = ""
    height: float = 0.0
    atoms: List[float] = field(default_factory=list)
    atoms_half: List[float] = field(default_factory=list)  # code lines measured at half width (two columns)
    two_col: bool = False

    @property
    def count(self) -> int:
        return 1 if self.kind == "block" else len(self.items)

    @property
    def overhead(self) -> float:
        return max(self.height - sum(self.atoms), 0.0)

    def frag_height(self, lo: int, hi: int) -> float:
        """Height of atoms lo..hi; long code is laid out in two balanced columns."""
        if self.kind == "block":
            return self.height
        if self.kind == "code" and self.two_col and hi - lo >= TWO_COL_LINES:
            half = self.atoms_half[lo:hi]
            return self.overhead + sum(half) / 2 + max(half, default=0.0)
        return self.overhead + sum(self.atoms[lo:hi])


def parse(text: str) -> Doc:
    """Split Markdown into title, intro, categories (##) and cards (###); fenced code is opaque."""
    title: Optional[str] = None
    intro: List[str] = []
    cats: List[Category] = []
    buf = intro
    fence: Optional[str] = None
    for line in text.splitlines():
        f = FENCE_LINE.match(line)
        if fence is None and f:
            fence = f.group(1)
        elif fence is not None and f and f.group(1)[0] == fence[0] and len(f.group(1)) >= len(fence) and not f.group(2).strip():
            fence = None  # only a matching fence closes the block, so shorter inner fences stay code
            buf.append(line)
            continue
        m = None if fence is not None else HEADING.match(line)
        level = len(m.group(1)) if m else 0
        if m and level == 1 and title is None:
            title = m.group(2)
        elif m and level <= 2:
            buf = []
            cats.append(Category(m.group(2), [Card("", buf)]))
        elif m and level == 3:
            if not cats:
                cats.append(Category("", []))
            buf = []
            cats[-1].cards.append(Card(m.group(2), buf))
        else:
            buf.append(line)
    for cat in cats:
        cat.cards = [c for c in cat.cards if not c.is_empty()]
    return Doc(title or "Cheatsheet", "\n".join(intro).strip(), [c for c in cats if c.cards])


def find_chrome() -> str:
    """Locate Chrome/Chromium: CHROME_BIN first, then common install paths and PATH names."""
    for cand in [os.environ.get("CHROME_BIN", "")] + CHROME_CANDIDATES:
        if cand and (Path(cand).exists() or shutil.which(cand)):
            return cand
    sys.exit("Chrome/Chromium not found; set CHROME_BIN to its executable path.")


def close_index(tokens: List[Any], i: int) -> int:
    """Index of the token closing tokens[i] (itself for self-contained tokens)."""
    t = tokens[i]
    if t.nesting != 1:
        return i
    return next(k for k in range(i + 1, len(tokens)) if tokens[k].level == t.level and tokens[k].nesting == -1)


def split_units(body: str, md: MarkdownIt) -> List[Unit]:
    """Break a card body into top-level units; lists and code keep their items/lines as atoms."""
    tokens = md.parse(body)
    units: List[Unit] = []
    i = 0
    while i < len(tokens):
        t = tokens[i]
        end = close_index(tokens, i)
        if t.type == "fence":
            units.append(Unit("code", items=t.content.rstrip("\n").split("\n"), lang=(t.info.split() or [""])[0]))
        elif t.type in ("bullet_list_open", "ordered_list_open"):
            items: List[str] = []
            j = i + 1
            while j < end:
                if tokens[j].type == "list_item_open" and tokens[j].level == t.level + 1:
                    c = close_index(tokens, j)
                    items.append(md.renderer.render(tokens[j:c + 1], md.options, {}))
                    j = c
                j += 1
            units.append(Unit("list", items=items, ordered=t.type == "ordered_list_open", start=int(t.attrGet("start") or 1)))
        else:
            units.append(Unit("block", html=md.renderer.render(tokens[i:end + 1], md.options, {})))
        i = end + 1
    return merge_media(units)


def fragment_html(u: Unit, lo: int, hi: int) -> str:
    """HTML for atoms lo..hi of a unit (a whole unit for plain blocks)."""
    if u.kind == "block":
        return u.html
    if u.kind == "list":
        tag = "ol" if u.ordered else "ul"
        start = f' start="{u.start + lo}"' if u.ordered and lo else ""
        return f"<{tag}{start}>{''.join(u.items[lo:hi])}</{tag}>"
    cls = f' class="language-{html.escape(u.lang)}"' if u.lang else ""
    pre = ' class="code2"' if u.two_col and hi - lo >= TWO_COL_LINES else ""
    return f"<pre{pre}><code{cls}>{html.escape(chr(10).join(u.items[lo:hi]))}</code></pre>"


def merge_media(units: List[Unit]) -> List[Unit]:
    """Place an image-only paragraph beside the short text units that follow it."""
    out: List[Unit] = []
    i = 0
    while i < len(units):
        u = units[i]
        if u.kind == "block" and IMG_ONLY.match(u.html):
            j, text, size = i + 1, [], 0
            while j < len(units) and units[j].kind in ("block", "list") and not (units[j].kind == "block" and IMG_ONLY.match(units[j].html)):
                frag = fragment_html(units[j], 0, units[j].count)
                if size + len(frag) > MEDIA_TEXT_CHARS and text:
                    break
                text.append(frag)
                size += len(frag)
                j += 1
            if text:
                out.append(Unit("block", html=f'<div class="media"><div class="media-img">{u.html}</div><div class="media-txt">{"".join(text)}</div></div>'))
                i = j
                continue
        out.append(u)
        i += 1
    return out


def margin_for(a: argparse.Namespace) -> float:
    return SLIDE_MARGIN_MM if a.layout == "slides" else MARGIN_MM


def page_geometry(paper: str, landscape: bool, margin: float) -> Tuple[float, float]:
    """Return printable (width, height) in mm after margins."""
    w, h = PAPER_MM[paper]
    w, h = (h, w) if landscape else (w, h)
    return w - 2 * margin, h - 2 * margin


def slide_cols(a: argparse.Namespace, per_page: int) -> int:
    """Cards per row: 2 in portrait (and for 4 or fewer in landscape), 3 for 5+ in landscape."""
    return 1 if per_page == 1 else 3 if (a.landscape and per_page >= 5) else 2


def root_css(a: argparse.Namespace, fs: float, per_page: int, cols: int) -> str:
    margin = margin_for(a)
    cw, ch = page_geometry(a.paper, a.landscape, margin)
    rows = -(-per_page // cols)
    img_max = ch / rows * 0.45 if a.layout == "slides" else ch * 0.55
    return (f":root{{--fs:{fs}pt;--content-h:{ch}mm;--content-w:{cw}mm;--cols:{cols};--rows:{rows};--img-max:{img_max:.1f}mm}}"
            f"@page{{size:{a.paper} {'landscape' if a.landscape else 'portrait'};margin:{margin}mm}}")


def wrap_page(doc: Doc, root: str, css: str, classes: str, body: str, base_dir: Path, script: str = "") -> str:
    return (f'<!doctype html><html><head><meta charset="utf-8"><base href="{base_dir.as_uri()}/">'
            f'<title>{html.escape(doc.title)}</title><style>{root}\n{css}</style></head>'
            f'<body class="{classes}">{body}<script>{script}</script></body></html>')


def card_html(card: Card, md: MarkdownIt) -> str:
    head = f"<h3>{html.escape(card.title)}</h3>" if card.title else ""
    body = chr(10).join(card.body)
    size = "long" if len(body) > LONG_CARD_CHARS or "```" in body else ""  # long cards may split across columns
    return f'<div class="card {size}">{head}{md.render(body)}</div>'


def build_html(doc: Doc, md: MarkdownIt, a: argparse.Namespace, fs: float, base_dir: Path, css: str, flow_slides: bool = False) -> str:
    """HTML for compact/executive pages, or for slides in flow mode (cards run across pages by category)."""
    per_page = a.per_page if a.layout == "slides" else 1
    cols = slide_cols(a, per_page) if a.layout == "slides" else a.cols
    root = root_css(a, fs, per_page, cols)
    intro = f'<div class="sub">{md.render(doc.intro)}</div>' if doc.intro else ""
    classes = f"layout-{a.layout}" + (" flow" if flow_slides else "") + (" page-per-category" if a.page_per_category else "")
    body: List[str] = []
    if a.layout == "slides":
        for n, cat in enumerate(doc.categories):
            body.append(
                f'<section class="page" style="--accent:{PALETTE[n % len(PALETTE)]}">'
                f'<div class="page-head"><span class="cat">{html.escape(cat.title or doc.title)}</span>'
                f'<span class="doc">{html.escape(doc.title)}</span></div>{intro if n == 0 else ""}'
                f'<div class="grid">{"".join(card_html(c, md) for c in cat.cards)}</div></section>')
    else:
        body.append(f'<header class="doc-head"><h1>{html.escape(doc.title)}</h1>{intro}</header>')
        for n, cat in enumerate(doc.categories):
            head = f"<h2>{html.escape(cat.title)}</h2>" if cat.title else ""
            body.append(f'<section class="cat" style="--accent:{PALETTE[n % len(PALETTE)]}">{head}'
                        f'{"".join(card_html(c, md) for c in cat.cards)}</section>')
        body = [f'<main class="sheet">{"".join(body)}</main>']
    return wrap_page(doc, root, css, classes, "".join(body), base_dir)


def dump_dom(chrome: str, page: str) -> str:
    """Load HTML in headless Chrome, let scripts run, and return the resulting DOM."""
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "page.html"
        src.write_text(page, encoding="utf-8")
        res = subprocess.run([chrome, "--headless=new", "--disable-gpu", "--dump-dom", "--virtual-time-budget=10000", src.as_uri()],
                             check=True, capture_output=True, text=True, timeout=240)
    return res.stdout


def measure_units(chrome: str, doc: Doc, a: argparse.Namespace, fs: float, base_dir: Path, css: str,
                  card_units: List[List[Unit]]) -> Dict[str, Any]:
    """Lay out every unit in a hidden card of the real quadrant width and read its height back."""
    cols = slide_cols(a, a.per_page)
    wide = page_geometry(a.paper, a.landscape, margin_for(a))[0] / cols >= TWO_COL_MIN_MM
    head = '<div class="card-head"><span class="num">1</span><span class="title">Title</span><span class="frac">1/2</span></div>'
    uid = 0
    cells: List[str] = []
    for units in card_units:
        parts: List[str] = []
        for u in units:
            if u.kind == "block":
                parts.append(f'<div class="u" data-uid="{uid}">{u.html}</div>')
            elif u.kind == "list":
                tag = "ol" if u.ordered else "ul"
                inner = f"<{tag}>" + "".join(i.replace("<li", "<li data-a", 1) for i in u.items) + f"</{tag}>"
                parts.append(f'<div class="u" data-uid="{uid}">{inner}</div>')
            else:
                lines = "".join(f'<span class="cl" data-a>{html.escape(l) or "&#8203;"}</span>' for l in u.items)
                inner = f"<pre><code>{lines}</code></pre>"
                parts.append(f'<div class="u" data-uid="{uid}">{inner}</div>')
                if wide:
                    parts.append(f'<div class="u half" data-uid="{uid}h">{inner}</div>')
            uid += 1
        cells.append(f'<div class="card cell">{head}{"".join(parts)}</div>')
    body = (f'<div class="measure">{"".join(cells)}<div id="empty-card" class="card cell">{head}</div>'
            f'<div id="page-head" class="page-head"><span class="cat">Category</span><span class="doc">Title</span></div></div>')
    extra = ".cl{display:block}.measure{position:absolute;left:0;top:0;width:100%}.u.half pre{width:calc((100% - 1.4em) / 2)}"
    page = wrap_page(doc, root_css(a, fs, a.per_page, cols), css + extra, "layout-slides", body, base_dir, MEASURE_JS)
    found = re.search(r'data-m="([^"]*)"', dump_dom(chrome, page))
    if not found:
        sys.exit("Could not measure card content in Chrome.")
    measured: Dict[str, Any] = json.loads(html.unescape(found.group(1)))
    uid = 0
    for units in card_units:
        for u in units:
            entry = measured["units"][str(uid)]
            u.height, u.atoms = entry["h"], entry["atoms"]
            if u.kind == "code" and wide:
                u.atoms_half = measured["units"][f"{uid}h"]["atoms"]
                u.two_col = True
            uid += 1
    return measured


Fragment = Tuple[Unit, int, int]


def pack_card(units: List[Unit], cap: float) -> List[List[Fragment]]:
    """Group a card's units into pieces no taller than cap, splitting only oversized lists/code."""
    if not units:
        return [[]]  # a heading-only card still gets its own (empty) card
    pieces: List[List[Fragment]] = []
    cur: List[Fragment] = []
    used = 0.0
    for u in units:
        whole: Fragment = (u, 0, u.count)
        whole_h = u.frag_height(0, u.count)
        if whole_h <= cap - used:
            cur.append(whole)
            used += whole_h
        elif u.kind == "block" or (whole_h <= cap and cap - used < 0.4 * cap):  # else split to fill the card
            if cur:
                pieces.append(cur)
            cur = [whole]
            used = whole_h
        else:
            i, n = 0, u.count
            while i < n:
                j = i
                for k in range(i + 1, n + 1):
                    if used + u.frag_height(i, k) <= cap:
                        j = k
                    elif k - i > TWO_COL_LINES:
                        break
                if u.kind == "code" and i < j < n:  # prefer a break at a blank line over mid-statement
                    k = j
                    while k > i and u.items[k - 1].strip():
                        k -= 1
                    if k - i >= 0.5 * (j - i):
                        j = k
                if j == i and cur:
                    pieces.append(cur)
                    cur, used = [], 0.0
                    continue
                j = max(j, i + 1)
                cur.append((u, i, j))
                used += u.frag_height(i, j)
                i = j
                if i < n:
                    pieces.append(cur)
                    cur, used = [], 0.0
    if cur:
        pieces.append(cur)
    return pieces


def quadrant_html(doc: Doc, a: argparse.Namespace, fs: float, base_dir: Path, css: str,
                  cats: List[Tuple[Category, List[List[Unit]]]], m: Dict[str, Any], safety: float,
                  verify: bool = False) -> Tuple[str, int]:
    """Pack measured cards into quadrant pages; return (html, page count)."""
    cols = slide_cols(a, a.per_page)
    rows = -(-a.per_page // cols)
    _, ch = page_geometry(a.paper, a.landscape, margin_for(a))
    slot = ((ch - 1.0) * PX_PER_MM - m["head"] - (rows - 1) * GAP_EM * m["fs"]) / rows
    cap = (slot - m["chrome"]) * safety
    per_cat: List[Tuple[int, Category, List[str]]] = []
    number = 0
    for n, (cat, card_units) in enumerate(cats):
        cards: List[str] = []
        for card, units in zip(cat.cards, card_units):
            pieces = pack_card(units, cap)
            for k, piece in enumerate(pieces, 1):
                number += 1
                frac = f'<span class="frac">{k}/{len(pieces)}</span>' if len(pieces) > 1 else ""
                head = (f'<div class="card-head"><span class="num">{number}</span>'
                        f'<span class="title">{html.escape(card.title)}</span>{frac}</div>')
                body = "".join(fragment_html(u, lo, hi) for u, lo, hi in piece)
                cards.append(f'<div class="card">{head}{body}</div>')
        per_cat.append((n, cat, cards))
    total = sum(-(-len(cards) // a.per_page) for _, _, cards in per_cat)
    pages: List[str] = []
    for n, cat, cards in per_cat:
        for k in range(0, len(cards), a.per_page):
            pages.append(
                f'<section class="page" style="--accent:{PALETTE[n % len(PALETTE)]}">'
                f'<div class="page-head"><span class="cat">{html.escape(cat.title or doc.title)}</span>'
                f'<span class="doc">{html.escape(doc.title)} · {len(pages) + 1}/{total}</span></div>'
                f'<div class="grid">{"".join(cards[k:k + a.per_page])}</div></section>')
    classes = "layout-slides" + (" verify" if verify else "")
    return wrap_page(doc, root_css(a, fs, a.per_page, cols), css, classes, "".join(pages), base_dir, OVERFLOW_JS if verify else ""), total


def print_pdf(chrome: str, page: str, out: Path) -> int:
    """Print HTML to PDF with headless Chrome and return the page count."""
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "sheet.html"
        src.write_text(page, encoding="utf-8")
        subprocess.run(
            [chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf-no-header",
             f"--print-to-pdf={out}", src.as_uri()],
            check=True, capture_output=True, timeout=180)
    return len(PdfReader(out).pages)


def render_quadrants(chrome: str, doc: Doc, md: MarkdownIt, a: argparse.Namespace, base: Path, css: str, out: Path) -> Optional[str]:
    """Measure, split and pack cards into quadrants; return a status note, or None if nothing fit."""
    cats = [Category(c.title, list(c.cards)) for c in doc.categories]
    if doc.intro:
        cats[0].cards.insert(0, Card("Overview", doc.intro.splitlines()))
    unit_lists = [[split_units("\n".join(card.body), md) for card in cat.cards] for cat in cats]
    measured = measure_units(chrome, doc, a, a.font, base, css, [u for per_cat in unit_lists for u in per_cat])
    packed = list(zip(cats, unit_lists))
    for safety in SAFETY_STEPS:
        probe, expected = quadrant_html(doc, a, a.font, base, css, packed, measured, safety, verify=True)
        over = re.search(r'data-over="(\d+)"', dump_dom(chrome, probe))
        if over is None or int(over.group(1)) > 0:
            continue
        page, _ = quadrant_html(doc, a, a.font, base, css, packed, measured, safety)
        if print_pdf(chrome, page, out) == expected:
            tightened = "" if safety == SAFETY_STEPS[0] else f" (packing tightened to {safety:.0%} to avoid overflow)"
            return f"{a.per_page} cards/page at {a.font}pt{tightened}"
    return None


def main() -> int:
    here = Path(__file__).resolve().parent.parent
    p = argparse.ArgumentParser(description="Render a Markdown cheatsheet to PDF without clipping.")
    p.add_argument("source", help="structured Markdown file")
    p.add_argument("--layout", choices=["slides", "compact", "executive"], default="slides")
    p.add_argument("--per-page", type=int, default=4, help="slides: cards per page (default 4 = 2x2 quadrants)")
    p.add_argument("--font", type=float, default=8.5, help="slides: body font in pt")
    p.add_argument("--pages", type=int, help="compact/executive: page target (default 2 / 1)")
    p.add_argument("--cols", type=int, help="compact/executive columns (default 3 / 2)")
    p.add_argument("--paper", choices=list(PAPER_MM), default="letter")
    orient = p.add_mutually_exclusive_group()
    orient.add_argument("--landscape", action="store_true", help="landscape pages (default for slides; 3 cards per row at 5+ per page)")
    orient.add_argument("--portrait", action="store_true", help="portrait pages (default for compact/executive); slides use 2 cards per row")
    p.add_argument("--page-per-category", action="store_true", help="compact/executive: start each category on a new page")
    p.add_argument("--theme", help="extra CSS file layered over assets/base.css")
    p.add_argument("--out", help="output PDF (default: next to the source)")
    p.add_argument("--min-font", type=float, default=6.5, help="compact/executive: smallest body font in pt")
    a = p.parse_args()

    src = Path(a.source).resolve()
    a.landscape = a.landscape or (a.layout == "slides" and not a.portrait)
    a.cols = a.cols or (2 if a.layout == "executive" else 3)
    a.pages = a.pages or (1 if a.layout == "executive" else 2)
    out = Path(a.out).resolve() if a.out else src.with_suffix(".pdf")
    css = (here / "assets" / "base.css").read_text(encoding="utf-8")
    css += Path(a.theme).read_text(encoding="utf-8") if a.theme else ""
    doc = parse(src.read_text(encoding="utf-8"))
    if not doc.categories:
        sys.exit("No '## Category' sections with content found; see references/structure.md.")
    md = MarkdownIt("commonmark", {"html": False}).enable("table").enable("strikethrough")
    chrome = find_chrome()
    base = src.parent
    status, fs_used, pages_out, note = "ok", a.font, 0, ""

    if a.layout == "slides":
        packed_note = render_quadrants(chrome, doc, md, a, base, css, out)
        if packed_note is not None:
            pages_out, note = len(PdfReader(out).pages), packed_note
        else:
            pages_out = print_pdf(chrome, build_html(doc, md, a, FLOW_FONT, base, css, flow_slides=True), out)
            fs_used, status = FLOW_FONT, "flowed"
            note = "quadrant packing could not fit; cards flow across pages by category (consider --layout compact)"
    else:
        steps = [f for f in FONT_STEPS if f >= a.min_font] or [a.min_font]
        for fs in steps:
            pages_out = print_pdf(chrome, build_html(doc, md, a, fs, base, css), out)
            fs_used = fs
            if pages_out <= a.pages:
                break
        note = f"target {a.pages} page(s)"
        if pages_out > a.pages:
            status = "over-target"
            note += f"; content needs {pages_out} pages at {fs_used}pt, kept all content rather than cutting"
    print(f"{status}: {out} | layout={a.layout} pages={pages_out} font={fs_used}pt | {note}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
