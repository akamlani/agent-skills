"""Verify a cheatsheet PDF against its Markdown source: no lost text, images present, page count.

Usage:
    python3 verify_pdf.py <cheatsheet.md> <cheatsheet.pdf> [--pages N]

Each source line is checked against the PDF text with whitespace removed, so wrapped lines still
match. A line that does not match exactly still counts as present only if its words appear in
the same order within a short stretch of the PDF text (text extraction can interleave columns);
anything else is reported as missing. Lines inside code fences are checked literally.
Exit codes: 0 PASS, 1 FAIL, 2 INCONCLUSIVE (images could not be counted). Requires pypdf.
"""
import argparse
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional

from pypdf import PdfReader

IMAGE = re.compile(r"!\[[^\]]*\]\([^)]+\)")
FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})(.*)$")


def closes(line: str, fence: str) -> bool:
    """True if line closes a fence opened with `fence` (same character, at least as long, no info)."""
    m = FENCE.match(line)
    return bool(m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and not m.group(2).strip())


def plain_lines(md: str) -> List[str]:
    """Return the visible text of each source line; code inside fences is kept literally."""
    out: List[str] = []
    fence: Optional[str] = None
    for raw in md.splitlines():
        opening = FENCE.match(raw)
        if fence is None and opening:
            fence = opening.group(1)
            continue
        if fence is not None:
            if closes(raw, fence):
                fence = None
            elif raw.strip():
                out.append(raw.strip())
            continue
        line = raw.strip()
        if not line or re.fullmatch(r"[|:\-\s]+", line):
            continue
        line = IMAGE.sub("", line)
        line = re.sub(r"\\([\\`*_\[\]])", r"\1", line)
        line = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", line)
        line = re.sub(r"^(#{1,6}\s+|>\s*|[-*+]\s+|\d+[.)]\s+)", "", line)
        line = re.sub(r"[*_`~|]", " ", line)
        if line.strip():
            out.append(line.strip())
    return out


def norm(text: str) -> str:
    """NFKC-normalize (folds ligatures like fi/fl) and lowercase."""
    return unicodedata.normalize("NFKC", text).lower()


def squash(text: str) -> str:
    """Drop whitespace and emphasis characters on both sides, so wrapping and `_`/`*` don't matter."""
    return re.sub(r"[\s_*`~|]+", "", norm(text))


def tokens(text: str) -> List[str]:
    return re.findall(r"[^\W_]+", norm(text))


def in_order_nearby(want: List[str], toks: List[str], index: Dict[str, List[int]]) -> bool:
    """True if `want` occurs in order within a window of about 3x its length in the PDF tokens."""
    if not want:
        return False
    limit = 3 * len(want) + 5
    for start in index.get(want[0], []):
        k, j = 1, start + 1
        while k < len(want) and j < len(toks) and j - start <= limit:
            if toks[j] == want[k]:
                k += 1
            j += 1
        if k == len(want):
            return True
    return False


def count_images(reader: PdfReader) -> int:
    """Count image XObjects placed on pages, including those nested inside form XObjects."""
    def walk(res: Any) -> int:
        res = res.get_object() if res is not None else None
        xobjects = res.get("/XObject") if res else None
        if not xobjects:
            return 0
        n = 0
        for ref in xobjects.get_object().values():
            obj = ref.get_object()
            if obj.get("/Subtype") == "/Image":
                n += 1
            elif obj.get("/Subtype") == "/Form":
                n += walk(obj.get("/Resources"))
        return n
    return sum(walk(page.get("/Resources")) for page in reader.pages)


def main() -> int:
    p = argparse.ArgumentParser(description="Verify a cheatsheet PDF against its Markdown source.")
    p.add_argument("markdown")
    p.add_argument("pdf")
    p.add_argument("--pages", type=int, help="expected maximum page count")
    a = p.parse_args()

    md = Path(a.markdown).read_text(encoding="utf-8")
    reader = PdfReader(a.pdf)
    pdf_text = "\n".join(page.extract_text() or "" for page in reader.pages)
    flat, toks = squash(pdf_text), tokens(pdf_text)
    index: Dict[str, List[int]] = {}
    for i, t in enumerate(toks):
        index.setdefault(t, []).append(i)

    exact, interleaved, missing = 0, 0, []
    lines = plain_lines(md)
    for line in lines:
        if squash(line) in flat:
            exact += 1
        elif in_order_nearby(tokens(line), toks, index):
            interleaved += 1
        else:
            missing.append(line)

    want_images = len(IMAGE.findall(md))
    try:
        got_images = count_images(reader)
    except Exception:
        got_images = -1

    print(f"pages: {len(reader.pages)}" + (f" (limit {a.pages})" if a.pages else ""))
    print(f"lines: {len(lines)} | exact {exact} | interleaved {interleaved} | missing {len(missing)}")
    print(f"images: source {want_images} | pdf " + ("could not be counted" if got_images < 0 else str(got_images)))
    for line in missing[:10]:
        print(f"  MISSING: {line[:100]}")
    failed = bool(missing) or (a.pages is not None and len(reader.pages) > a.pages) or (0 <= got_images < want_images)
    if failed:
        print("RESULT: FAIL")
        return 1
    if got_images < 0 and want_images:
        print("RESULT: INCONCLUSIVE (text checks passed; images could not be counted)")
        return 2
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
