"""Verify a cheatsheet PDF against its Markdown source: no lost text, images present, page count.

Usage:
    python3 verify_pdf.py <cheatsheet.md> <cheatsheet.pdf> [--pages N]

Each source line is checked against the PDF text with whitespace removed, so wrapped lines still
match. Lines that only match word-by-word (reordered by columns) count as present; lines with
words absent from the PDF are reported as missing. Exit code 1 if anything is missing.
Requires pypdf.
"""
import argparse
import re
import sys
import unicodedata
from pathlib import Path
from typing import List, Set

from pypdf import PdfReader

IMAGE = re.compile(r"!\[[^\]]*\]\([^)]+\)")


def plain_lines(md: str) -> List[str]:
    """Strip Markdown syntax and return the visible text of each source line."""
    out: List[str] = []
    for raw in md.splitlines():
        line = raw.strip()
        if not line or line.startswith(("```", "~~~")) or re.fullmatch(r"[|:\-\s]+", line):
            continue
        line = IMAGE.sub("", line)
        line = re.sub(r"\\([\\`*_\[\]])", r"\1", line)
        line = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", line)
        line = re.sub(r"^(#{1,6}\s+|>\s*|[-*+]\s+|\d+[.)]\s+)", "", line)
        line = re.sub(r"[*_`~|]", " ", line)
        line = re.sub(r"<[^>]+>", " ", line)
        if line.strip():
            out.append(line.strip())
    return out


def norm(text: str) -> str:
    """NFKC-normalize (folds ligatures like fi/fl) and lowercase."""
    return unicodedata.normalize("NFKC", text).lower()


def squash(text: str) -> str:
    """Drop whitespace and emphasis characters on both sides, so wrapping and `_`/`*` don't matter."""
    return re.sub(r"[\s_*`~|]+", "", norm(text))


def words(text: str) -> Set[str]:
    return set(re.findall(r"[^\W_]+", norm(text)))


def main() -> int:
    p = argparse.ArgumentParser(description="Verify a cheatsheet PDF against its Markdown source.")
    p.add_argument("markdown")
    p.add_argument("pdf")
    p.add_argument("--pages", type=int, help="expected maximum page count")
    a = p.parse_args()

    md = Path(a.markdown).read_text(encoding="utf-8")
    reader = PdfReader(a.pdf)
    pdf_text = "\n".join(page.extract_text() or "" for page in reader.pages)
    flat, vocab = squash(pdf_text), words(pdf_text)

    exact, reordered, missing = 0, 0, []
    lines = plain_lines(md)
    for line in lines:
        if squash(line) in flat:
            exact += 1
        elif words(line) <= vocab:
            reordered += 1
        else:
            missing.append(line)

    want_images = len(IMAGE.findall(md))
    try:
        got_images = sum(len(page.images) for page in reader.pages)
    except Exception:
        got_images = -1

    print(f"pages: {len(reader.pages)}" + (f" (limit {a.pages})" if a.pages else ""))
    print(f"lines: {len(lines)} | exact {exact} | reordered {reordered} | missing {len(missing)}")
    print(f"images: source {want_images} | pdf " + ("unknown" if got_images < 0 else str(got_images)))
    for line in missing[:10]:
        print(f"  MISSING: {line[:100]}")
    bad = bool(missing) or (a.pages is not None and len(reader.pages) > a.pages) or (0 <= got_images < want_images)
    print("RESULT: " + ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
