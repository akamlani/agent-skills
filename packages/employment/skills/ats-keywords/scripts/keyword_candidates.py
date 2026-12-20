"""Rank candidate ATS phrases (1-3 word n-grams) from a job description by frequency.

Usage:
    python3 -I keyword_candidates.py <file-or-> [--top N]

Stdlib only. Output is a candidate list for the agent to curate; it does not
decide what is a keyword.
"""
import argparse
import re
import sys
from collections import Counter

STOPWORDS = set("""
a an and are as at be been but by can for from has have in into is it its of on
or our that the their they this to we will with you your who what when which
about across all also any both each more most other such than then there these
those through under using use used work working team role years year plus
experience ability strong excellent knowledge understanding responsibilities
requirements preferred required including etc new make help build need looking
join company candidate position job opportunity
""".split())

WORD = re.compile(r"[A-Za-z][A-Za-z0-9+#./-]*")
CLAUSE_BREAK = re.compile(r"[.;:,!?()\[\]\n•|]+")


def tokenize(text: str) -> list[str]:
    """Lowercase word tokens, keeping tech tokens like c++, ci/cd, node.js."""
    return [t.lower().rstrip(".") for t in WORD.findall(text)]


def candidates(text: str, max_n: int = 3) -> Counter:
    """Count n-grams that stay inside one clause and do not start or end with a stopword."""
    counts: Counter = Counter()
    for clause in CLAUSE_BREAK.split(text):
        tokens = tokenize(clause)
        for n in range(1, max_n + 1):
            for i in range(len(tokens) - n + 1):
                gram = tokens[i : i + n]
                if gram[0] in STOPWORDS or gram[-1] in STOPWORDS:
                    continue
                counts[" ".join(gram)] += 1
    return counts


def main() -> int:
    parser = argparse.ArgumentParser(description="Rank candidate ATS phrases from a job description by frequency.")
    parser.add_argument("source", help="path to a text file, or - for stdin")
    parser.add_argument("--top", type=int, default=40, help="rows to print")
    args = parser.parse_args()

    text = sys.stdin.read() if args.source == "-" else open(args.source, encoding="utf-8").read()
    ranked = [(p, c) for p, c in candidates(text).most_common() if c > 1 or len(p.split()) > 1]
    for phrase, count in ranked[: args.top]:
        print(f"{count:>3}  {phrase}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
