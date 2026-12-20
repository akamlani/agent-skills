"""Supporting analyses for feature ideation: how much signal do columns and simple derived features carry about a target?

Usage:
    python feature_signal.py DATA --target COL --out DIR [--sample N] [--seed S] [--top K] [--no-plots]

DATA is a CSV, TSV, Parquet, JSON, or Excel file. The target must be numeric or binary.
Writes DIR/feature_association.csv (every column vs the target), DIR/candidate_features.csv
(simple derived features ranked by lift over their parent columns), and DIR/plots/*.png
(skipped with --no-plots, or when matplotlib is not installed). Never modifies DATA.
Requires numpy and pandas; matplotlib is only needed for plots.

Scores are in [0, 1] and comparable across rows: absolute Pearson correlation for numeric
columns, adjusted correlation ratio (eta) for categorical ones. They rank where to look;
they do not prove a feature will help a model.
"""
from __future__ import annotations
import argparse
import logging
import warnings
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

logger = logging.getLogger("feature_signal")

MIN_ROWS = 30             # below this a score is noise
ID_LIKE_RATIO = 0.5       # distinct/rows above this: an identifier, not a feature
LEAKAGE_SCORE = 0.95      # a score this high is more likely leakage than signal
NONLINEAR_GAP = 0.10      # binned score beating the linear score by this much hints at a nonlinear effect
READERS: Dict[str, Callable[[Path], pd.DataFrame]] = {
    ".csv":     lambda p: pd.read_csv(p),
    ".tsv":     lambda p: pd.read_csv(p, sep="\t"),
    ".parquet": lambda p: pd.read_parquet(p),
    ".json":    lambda p: pd.read_json(p),
    ".xlsx":    lambda p: pd.read_excel(p),
}


def load(path: Path, sample: int, seed: int) -> Tuple[pd.DataFrame, int]:
    """Read the dataset and take a seeded sample when it is larger than `sample` rows.

    Args:
        path (Path): Dataset file; the extension picks the reader.
        sample (int): Maximum rows to analyze.
        seed (int): Sampling seed, so reruns match.

    Returns:
        Tuple[pd.DataFrame, int]: The (possibly sampled) data and the full row count.
    """
    df_raw = READERS[path.suffix.lower()](path)
    n_rows = len(df_raw)
    return (df_raw.sample(sample, random_state=seed) if n_rows > sample else df_raw), n_rows


def encode_target(target: pd.Series) -> pd.Series:
    """Return the target as floats: numeric as-is, a two-class column as 0/1.

    Raises:
        ValueError: If the target is neither numeric nor binary.
    """
    if pd.api.types.is_bool_dtype(target):
        return target.astype(float)
    if pd.api.types.is_numeric_dtype(target):
        return target.astype(float)
    levels = sorted(target.dropna().unique(), key=str)
    if len(levels) != 2:
        raise ValueError(f"target must be numeric or binary; found {len(levels)} classes")
    return target.map({levels[0]: 0.0, levels[1]: 1.0})


def numeric_score(x: pd.Series, y: pd.Series) -> float:
    """Absolute Pearson correlation of `x` with `y` over rows where both are present."""
    mask = x.notna() & y.notna()
    xs, ys = x.loc[mask], y.loc[mask]
    if len(xs) < MIN_ROWS or xs.nunique() < 2 or ys.nunique() < 2:
        return float("nan")
    return float(abs(np.corrcoef(xs.astype(float), ys)[0, 1]))


def categorical_score(x: pd.Series, y: pd.Series) -> float:
    """Adjusted correlation ratio of categorical `x` with `y`; a missing value counts as its own level."""
    mask = y.notna()
    xs, values = x.loc[mask], y.loc[mask]
    labels = xs.astype(object).where(xs.notna(), "__missing__")
    n, k = len(values), labels.nunique()
    sst = float(((values - values.mean()) ** 2).sum())
    if n < MIN_ROWS or k < 2 or sst == 0 or k / n > ID_LIKE_RATIO:
        return float("nan")
    groups = values.groupby(labels)
    ssb = float((groups.size() * (groups.mean() - values.mean()) ** 2).sum())
    eta2 = 1 - (1 - ssb / sst) * (n - 1) / (n - k)      # adjusted for the number of levels
    return float(np.sqrt(max(eta2, 0.0)))


def score(x: pd.Series, y: pd.Series) -> float:
    """Score one column against the target, choosing the measure by dtype."""
    numeric = pd.api.types.is_numeric_dtype(x) and not pd.api.types.is_bool_dtype(x)
    return numeric_score(x, y) if numeric else categorical_score(x, y)


def as_datetime(x: pd.Series) -> Optional[pd.Series]:
    """Return `x` parsed as datetimes when at least 90% of its values parse, else None."""
    if pd.api.types.is_datetime64_any_dtype(x):
        return x
    if not (pd.api.types.is_string_dtype(x) or x.dtype == object):
        return None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        parsed = pd.to_datetime(x, errors="coerce")
    return parsed if x.notna().sum() and parsed.notna().sum() >= 0.9 * x.notna().sum() else None


def associations(df: pd.DataFrame, y: pd.Series) -> pd.DataFrame:
    """Profile every column and score it against the target."""
    rows: List[Dict[str, Any]] = []
    for col in df.columns:
        parsed = as_datetime(df.loc[:, col])
        n_distinct = int(df[col].nunique())
        id_like = n_distinct / max(len(df), 1) > ID_LIKE_RATIO and parsed is None
        kind = "datetime" if parsed is not None else ("numeric" if pd.api.types.is_numeric_dtype(df[col]) else "categorical")
        rows.append({
            "column":   col,
            "kind":     kind,
            "null_pct": round(100 * df[col].isna().mean(), 2),
            "distinct": n_distinct,
            "score":    float("nan") if kind == "datetime" or id_like else round(score(df[col], y), 4),
            "note":     "datetime: see date-part candidates" if kind == "datetime" else ("id-like: not scored" if id_like else ""),
        })
    df_assoc = pd.DataFrame(rows)
    return (
        df_assoc
        .assign(note=lambda d: d["note"].mask(d["score"] >= LEAKAGE_SCORE, "leakage suspect"))
        .sort_values("score", ascending=False, na_position="last")
        .reset_index(drop=True)
    )


def candidates(df: pd.DataFrame, y: pd.Series, df_assoc: pd.DataFrame, top: int) -> pd.DataFrame:
    """Score simple derived features and rank them by lift over their best parent column."""
    base: Dict[str, float] = {r.column: (0.0 if np.isnan(r.score) else r.score) for r in df_assoc.itertuples()}
    kinds: Dict[str, str] = dict(zip(df_assoc["column"], df_assoc["kind"]))
    usable = [c for c in df.columns if base.get(c, 0.0) < LEAKAGE_SCORE]      # leakage suspects are reported, not built on
    numeric_cols = [c for c in usable if kinds[c] == "numeric" and df[c].nunique() > 2]
    out: List[Dict[str, Any]] = []

    def add(name: str, kind: str, parents: List[str], series: pd.Series, note: str = "") -> None:
        s = score(series, y)
        if np.isnan(s):
            return
        parent_best = max((base.get(p, 0.0) for p in parents), default=0.0)
        flag = "leakage suspect" if s >= LEAKAGE_SCORE else note
        out.append({"candidate": name, "kind": kind, "parents": ", ".join(parents), "score": round(s, 4),
                    "parent_score": round(parent_best, 4), "lift": round(s - parent_best, 4), "note": flag})

    for col in numeric_cols:
        x = df[col]
        if x.min() >= 0 and abs(x.skew()) > 1:
            add(f"log1p({col})", "transform", [col], np.log1p(x))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            binned = pd.qcut(x, 5, duplicates="drop").astype(object)
        s_bin = categorical_score(binned, y)
        if not np.isnan(s_bin) and s_bin - base.get(col, 0.0) > NONLINEAR_GAP:
            add(f"bin5({col})", "bin", [col], binned, "nonlinear effect: bins beat the linear score")
    for col in usable:
        if 1 <= 100 * df[col].isna().mean() <= 99:
            add(f"isnull({col})", "missing_indicator", [col], df[col].isna().astype(float))
        parsed = as_datetime(df[col])
        if parsed is not None:
            for part in ("month", "dayofweek", "hour"):
                values = getattr(parsed.dt, part)
                if values.nunique() > 1:
                    add(f"{col}.{part}", "date_part", [col], values.astype(object))
        elif kinds[col] == "categorical" and 5 <= df[col].nunique() <= ID_LIKE_RATIO * len(df):
            add(f"freq({col})", "frequency", [col], df[col].map(df[col].value_counts()).astype(float))
    ranked = sorted(numeric_cols, key=lambda c: base.get(c, 0.0), reverse=True)[:top]
    for i, a in enumerate(ranked):
        for b in ranked[i + 1:]:
            add(f"{a} * {b}", "interaction", [a, b], df[a] * df[b])
            add(f"{a} / {b}", "ratio", [a, b], (df[a] / df[b].replace(0, np.nan)).replace([np.inf, -np.inf], np.nan))
            add(f"{b} / {a}", "ratio", [a, b], (df[b] / df[a].replace(0, np.nan)).replace([np.inf, -np.inf], np.nan))
    if not out:
        return pd.DataFrame(columns=["candidate", "kind", "parents", "score", "parent_score", "lift", "note"])
    return pd.DataFrame(out).sort_values("lift", ascending=False).reset_index(drop=True)


def plot_signal(df: pd.DataFrame, y: pd.Series, df_assoc: pd.DataFrame, out_dir: Path, top: int) -> int:
    """Save a target-by-level plot for each of the top scored columns; returns how many were written."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        logger.info("matplotlib not installed; skipped plots (install it or pass --no-plots)")
        return 0
    plot_dir = out_dir / "plots"
    plot_dir.mkdir(parents=True, exist_ok=True)
    written = 0
    for r in df_assoc.dropna(subset=["score"]).head(top).itertuples():
        x = df[r.column]
        if r.kind == "numeric":
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                levels = pd.qcut(x, 10, duplicates="drop")
        else:
            levels = x.astype(object).where(x.notna(), "__missing__")
            levels = levels.where(levels.isin(levels.value_counts().head(10).index), "__other__")
        means = y.groupby(levels, observed=True).mean()
        counts = y.groupby(levels, observed=True).size()
        fig, ax = plt.subplots(figsize=(7, 3.5))
        ax.bar(range(len(means)), means.values, color="#4C78A8")
        ax.set_xticks(range(len(means)))
        ax.set_xticklabels([str(i) for i in means.index], rotation=45, ha="right", fontsize=7)
        ax.set_ylabel(f"mean {y.name}")
        ax.set_title(f"{r.column}  (score {r.score:.3f}, n={int(counts.sum())})")
        fig.tight_layout()
        fig.savefig(plot_dir / f"{r.column}.png".replace("/", "_"), dpi=110)
        plt.close(fig)
        written += 1
    return written


def main() -> None:
    """Parse arguments, run the analyses, write the outputs, and log the top rows of each table."""
    p = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    p.add_argument("data", type=Path)
    p.add_argument("--target", required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--sample", type=int, default=50_000, help="max rows to analyze (seeded sample above this)")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--top", type=int, default=6, help="columns used for interactions, and plots written")
    p.add_argument("--no-plots", action="store_true")
    args = p.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    df, n_rows = load(args.data, args.sample, args.seed)
    if args.target not in df.columns:
        raise SystemExit(f"target {args.target!r} not in columns: {list(df.columns)}")
    try:
        y = encode_target(df[args.target]).rename(args.target)
    except ValueError as exc:
        raise SystemExit(str(exc))
    df = df.drop(columns=[args.target])
    logger.info(f"rows analyzed: {len(df):,} of {n_rows:,} (seed {args.seed}); columns: {df.shape[1]}; target: {args.target}")

    df_assoc = associations(df, y)
    df_cand = candidates(df, y, df_assoc, args.top)
    args.out.mkdir(parents=True, exist_ok=True)
    df_assoc.to_csv(args.out / "feature_association.csv", index=False)
    df_cand.to_csv(args.out / "candidate_features.csv", index=False)
    plots = 0 if args.no_plots else plot_signal(df, y, df_assoc, args.out, args.top)

    logger.info(f"\nColumns vs target (top 10):\n{df_assoc.head(10).to_string(index=False)}")
    logger.info(f"\nCandidate features by lift (top 10):\n{df_cand.head(10).to_string(index=False)}")
    logger.info(f"\nwrote {args.out}/feature_association.csv, candidate_features.csv, {plots} plot(s)")


if __name__ == "__main__":
    main()
