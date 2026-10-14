"""<One-line summary of what this script does.>

Usage:
    python example.py INPUT --out DIR [--seed S]

Writes DIR/<file> (<what>). <Determinism note: same input and seed give an identical result.>
Requires <deps>; <optional dep> is only needed for <case>.
"""
from __future__ import annotations
import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("--out", required=True)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    # Print the output path(s) and the key numbers the SKILL.md report needs, so the
    # skill can quote them instead of re-deriving them.
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
