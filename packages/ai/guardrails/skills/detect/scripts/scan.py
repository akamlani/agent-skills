"""Scan text for candidate sensitive information using category patterns; output JSON.

Usage:
    python3 -I scan.py <file-or-> [--categories assets/categories.json]

Categories and patterns live in the JSON, not in this script. Output never includes full
values: each finding carries a masked excerpt plus its line number. Pattern hits are
candidates only; judgment-only categories (names, organizations, health, ...) are reviewed
by the agent separately.
"""
import argparse
import json
import re
import sys
from typing import Any, Dict, List, Tuple

Config = Dict[str, Any]


def luhn_ok(text: str) -> bool:
    """Return True if the digits in text pass the Luhn checksum and have card length."""
    digits = [int(c) for c in text if c.isdigit()]
    total = sum((d * 2 - 9 if d * 2 > 9 else d * 2) if i % 2 else d for i, d in enumerate(reversed(digits)))
    return 13 <= len(digits) <= 19 and total % 10 == 0


def ipv4_ok(text: str) -> bool:
    """Return True if every dotted octet is at most 255."""
    return all(int(p) <= 255 for p in text.split("."))


VALIDATORS = {"luhn": luhn_ok, "ipv4": ipv4_ok}


def mask(text: str) -> str:
    """Show only the first and last two characters of a value."""
    return "***" if len(text) <= 6 else f"{text[:2]}***{text[-2:]}"


def scan(text: str, config: Config) -> List[Dict[str, Any]]:
    """Return findings in line order; the first pattern to claim a span wins an overlap."""
    ignore = [re.compile(p) for p in config.get("ignore", [])]
    findings: List[Dict[str, Any]] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        taken: List[Tuple[int, int]] = []
        for category in config["categories"]:
            for pattern in category.get("patterns", []):
                check = VALIDATORS.get(pattern.get("validate", ""))
                for m in re.finditer(pattern["regex"], line):
                    span = (m.start(), m.end())
                    if any(span[0] < t[1] and t[0] < span[1] for t in taken):
                        continue
                    if (check and not check(m.group())) or any(i.search(m.group()) for i in ignore):
                        continue
                    taken.append(span)
                    findings.append({
                        "category": category["id"],
                        "label": category["label"],
                        "pattern": pattern["name"],
                        "severity": pattern["severity"],
                        "line": lineno,
                        "excerpt": mask(m.group()),
                    })
    return findings


def main() -> int:
    here = __file__.rsplit("/scripts/", 1)[0]
    parser = argparse.ArgumentParser(description="Scan text for candidate sensitive information.")
    parser.add_argument("source", help="path to a text file, or - for stdin")
    parser.add_argument("--categories", default=f"{here}/assets/categories.json")
    args = parser.parse_args()

    text = sys.stdin.read() if args.source == "-" else open(args.source, encoding="utf-8").read()
    with open(args.categories, encoding="utf-8") as fh:
        config: Config = json.load(fh)
    findings = scan(text, config)
    counts: Dict[str, int] = {}
    for f in findings:
        counts[f["severity"]] = counts.get(f["severity"], 0) + 1
    json.dump({"lines": len(text.splitlines()), "counts": counts, "findings": findings}, sys.stdout, indent=2)
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
