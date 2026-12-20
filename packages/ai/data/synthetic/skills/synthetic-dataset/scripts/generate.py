"""Spec-driven synthetic tabular data generator with seeded, documented data quality issues.

Usage:
    python generate.py SPEC.(yaml|json) --out DIR [--rows N] [--seed S]

Writes DIR/data/<name>.csv, DIR/spec.<ext> (a copy of the spec), and DIR/ground_truth.md
(what was injected, plus the counts that actually landed in the file). One seeded
numpy Generator drives all randomness, so the same spec and seed give an identical file.
Requires numpy and pandas; PyYAML is only needed for .yaml specs.
"""
from __future__ import annotations
import argparse
import ipaddress
import json
import re
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

Spec = Dict[str, Any]
ROW_ISSUES = ("conflicting_keys", "duplicates")
COLUMN_ISSUES = ("constant_column", "leakage_column")
LABEL_TRANSFORMS = {
    "upper":       lambda v: v.upper(),
    "title":       lambda v: v.title(),
    "lead_space":  lambda v: " " + v,
    "trail_space": lambda v: v + " ",
}


def load_spec(path: Path) -> Spec:
    text = path.read_text()
    if path.suffix == ".json":
        return json.loads(text)
    try:
        import yaml
    except ImportError:
        raise SystemExit("PyYAML is not installed: use a .json spec or `pip install pyyaml`")
    return yaml.safe_load(text)


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


def _probs(weights: Optional[List[float]], k: int) -> np.ndarray:
    w = np.ones(k) if weights is None else np.asarray(weights, dtype=float)
    return w / w.sum()


class Generator(object):
    """Builds one dataframe from a spec, then injects the spec's issues.

    Args:
        spec (Spec): Parsed scenario spec.
        rows (Optional[int]): Overrides `spec["rows"]`.
        seed (Optional[int]): Overrides `spec["seed"]`.
    """
    def __init__(self, spec: Spec, rows: Optional[int] = None, seed: Optional[int] = None) -> None:
        self.spec = spec
        self.name: str = spec["name"]
        self.n: int = int(rows or spec.get("rows", 5000))
        self.seed: int = int(seed if seed is not None else spec.get("seed", 0))
        self.rng = np.random.default_rng(self.seed)
        self.df = pd.DataFrame()
        self.columns: List[Spec] = [dict(c) for c in spec["columns"]]
        self.grid: Dict[str, pd.Series] = {}
        self.injected: List[str] = []
        self.issues: List[Spec] = list(spec.get("issues", []))
        self.base_rows = 0

    # ---- column construction -------------------------------------------------

    def build(self) -> pd.DataFrame:
        time_cfg = self.spec.get("time")
        declared = {c["name"] for c in self.columns}
        front: List[Spec] = []
        if time_cfg and time_cfg.get("mode") == "grid":
            self._make_grid(time_cfg)
            front = [{"name": name, "kind": "grid"} for name in self.grid if name not in declared]
        elif time_cfg and time_cfg["column"] not in declared:
            front = [{"name": time_cfg["column"], "kind": "time"}]
        self.columns = front + self.columns
        self.df = pd.DataFrame(index=range(self.n))
        names = [c["name"] for c in self.columns]
        todo = list(self.columns)
        while todo:
            ready = [c for c in todo if self._deps(c, names) <= set(self.df.columns)]
            if not ready:
                raise SystemExit(f"missing or cyclic column dependencies: {[c['name'] for c in todo]}")
            for c in ready:
                self.df[c["name"]] = self._make(c)
                self._structural_nulls(c)
                todo.remove(c)
        self.df = self.df[names]
        self.base_rows = len(self.df)
        return self.df

    def _deps(self, c: Spec, names: List[str]) -> set:
        deps = {c[k] for k in ("by", "offset_from", "offset_minutes", "minus_days", "plus", "source") if c.get(k)}
        deps |= set(c.get("needs", []))
        if c.get("seasonality"):
            deps.add(c["seasonality"]["column"])
        if c["kind"] == "target":
            t = self.spec["target"]
            deps |= set(t.get("effects", {})) | set(t.get("slopes", {}))
        text = " ".join(str(c.get(k, "")) for k in ("expr", "null_where"))
        deps |= {n for n in names if n != c["name"] and re.search(rf"\b{re.escape(n)}\b", text)}
        deps.discard(c["name"])
        return deps & set(names)

    def _make(self, c: Spec) -> Any:
        makers = {
            "id": self._id, "category": self._category, "numeric": self._numeric,
            "boolean": self._boolean, "datetime": self._datetime, "time": self._time,
            "grid": lambda col: self.grid[col["name"]].to_numpy(), "email": self._email,
            "ip": self._ip, "formatted": self._formatted, "text": self._text,
            "derived": self._derived, "target": self._target,
        }
        if c["kind"] not in makers:
            raise SystemExit(f"column {c['name']!r}: unknown kind {c['kind']!r}")
        return makers[c["kind"]](c)

    def _structural_nulls(self, c: Spec) -> None:
        name = c["name"]
        if c.get("null_where"):
            self.df.loc[self.df.eval(c["null_where"]), name] = np.nan
        if c.get("null_rate"):
            mask = self.rng.random(self.n) < c["null_rate"]
            self.df.loc[mask, name] = np.nan

    def _by_groups(self, c: Spec):
        parent = self.df[c["by"]].astype(str).to_numpy()
        for val in np.unique(parent):
            yield val, np.flatnonzero(parent == val)

    def _id(self, c: Spec) -> List[str]:
        start, width = int(c.get("start", 1)), int(c.get("width", 0))
        return [f"{c.get('prefix', '')}{start + i:0{width}d}" for i in range(self.n)]

    def _category(self, c: Spec) -> np.ndarray:
        out = np.empty(self.n, dtype=object)
        if "by" not in c:
            vals = c["values"]
            return self.rng.choice(vals, size=self.n, p=_probs(c.get("weights"), len(vals)))
        values_by = {str(k): v for k, v in c.get("values_by", {}).items()}
        weights_by = {str(k): v for k, v in c.get("weights_by", {}).items()}
        for val, pos in self._by_groups(c):
            vals = values_by.get(val, c.get("values", []))
            w = weights_by.get(val, c.get("weights"))
            out[pos] = self.rng.choice(vals, size=len(pos), p=_probs(w, len(vals)))
        return out

    def _season(self, c: Spec) -> np.ndarray:
        s = c.get("seasonality")
        if not s:
            return np.ones(self.n)
        ts = pd.to_datetime(self.df[s["column"]])
        mult = np.asarray(s.get("weekday", [1] * 7), dtype=float)[ts.dt.dayofweek.to_numpy()]
        days = (ts - ts.min()).dt.days.to_numpy()
        return mult * (1 + s.get("trend_per_day", 0.0) * days)

    def _draw(self, dist: str, p: Spec, size: int, mult: np.ndarray) -> np.ndarray:
        r = self.rng
        draws = {
            "normal":      lambda: r.normal(p["mean"], p["sd"], size) * mult,
            "lognormal":   lambda: r.lognormal(p["mean"], p["sigma"], size) * mult,
            "beta":        lambda: r.beta(p["a"], p["b"], size) * mult,
            "uniform":     lambda: r.uniform(p["low"], p["high"], size) * mult,
            "exponential": lambda: r.exponential(p["scale"], size) * mult,
            "gamma":       lambda: r.gamma(p["shape"], p["scale"], size) * mult,
            "poisson":     lambda: r.poisson(p["lam"] * mult).astype(float),
            "integer":     lambda: r.integers(p["low"], p["high"] + 1, size).astype(float),
        }
        if dist not in draws:
            raise SystemExit(f"unknown numeric dist {dist!r}")
        return draws[dist]()

    def _numeric(self, c: Spec) -> np.ndarray:
        base, mult = c.get("params", {}), self._season(c)
        if "by" in c:
            out = np.zeros(self.n)
            params_by = {str(k): v for k, v in c.get("params_by", {}).items()}
            for val, pos in self._by_groups(c):
                out[pos] = self._draw(c["dist"], {**base, **params_by.get(val, {})}, len(pos), mult[pos])
        else:
            out = self._draw(c["dist"], base, self.n, mult)
        if c.get("plus"):
            out = out + pd.to_numeric(self.df[c["plus"]]).astype(float).to_numpy()
        if "clip" in c:
            out = np.clip(out, c["clip"][0], c["clip"][1])
        if c["dist"] in ("poisson", "integer") or c.get("round") == 0:
            return pd.array(np.round(out), dtype="Int64")
        return np.round(out, c["round"]) if "round" in c else out

    def _boolean(self, c: Spec) -> np.ndarray:
        if "by" not in c:
            return self.rng.random(self.n) < c["p"]
        out = np.zeros(self.n, dtype=bool)
        p_by = {str(k): v for k, v in c.get("p_by", {}).items()}
        for val, pos in self._by_groups(c):
            out[pos] = self.rng.random(len(pos)) < p_by.get(val, c.get("p", 0.5))
        return out

    def _time(self, c: Spec) -> pd.DatetimeIndex:
        t = self.spec["time"]
        days = pd.date_range(t["start"], t["end"], freq="D")
        w = np.asarray(t.get("weekday_weights", [1] * 7), dtype=float)[days.dayofweek].copy()
        spikes = t.get("spikes")
        if spikes:
            w[self.rng.choice(len(days), size=spikes["count"], replace=False)] *= spikes.get("multiplier", 3)
        day_idx = self.rng.choice(len(days), size=self.n, p=w / w.sum())
        hw = np.asarray(t.get("hour_weights", [1] * 24), dtype=float)
        hours = self.rng.choice(24, size=self.n, p=hw / hw.sum())
        ts = days[day_idx] + pd.to_timedelta(hours, "h") + pd.to_timedelta(self.rng.integers(0, 3600, self.n), "s")
        return ts.sort_values() if t.get("sorted", True) else ts

    def _make_grid(self, t: Spec) -> None:
        days = pd.date_range(t["start"], t["end"], freq="D")
        axes = [days.to_numpy()]
        for e in t["entities"]:
            width = int(e.get("width", 0))
            axes.append(np.array([f"{e.get('prefix', '')}{i + 1:0{width}d}" for i in range(e["count"])]))
        mesh = np.meshgrid(*axes, indexing="ij")
        names = [t["column"]] + [e["column"] for e in t["entities"]]
        self.grid = {name: pd.Series(m.ravel()) for name, m in zip(names, mesh)}
        self.n = len(self.grid[names[0]])

    def _datetime(self, c: Spec) -> Any:
        if "offset_from" in c:
            minutes = pd.to_numeric(self.df[c["offset_minutes"]]).astype(float)
            out = pd.to_datetime(self.df[c["offset_from"]]) + pd.to_timedelta(minutes, "m")
        elif "anchor" in c:
            days = pd.to_numeric(self.df[c["minus_days"]]).astype(float) * c.get("unit_days", 1)
            out = pd.Timestamp(c["anchor"]) - pd.to_timedelta(days, "D")
        else:
            start, end = pd.Timestamp(c["start"]), pd.Timestamp(c["end"])
            secs = self.rng.integers(0, int((end - start).total_seconds()) + 1, self.n)
            out = start + pd.to_timedelta(secs, "s")
        return pd.Series(out).dt.floor(c["floor"]) if c.get("floor") else out

    def _email(self, c: Spec) -> List[str]:
        users, domains = int(c.get("users", 500)), int(c.get("domains", 10))
        u = self.rng.integers(0, users, self.n)
        return [f"user{i:03d}@client{i % domains:02d}.example.com" for i in u]

    def _ip(self, c: Spec) -> List[str]:
        net = ipaddress.ip_network(c.get("cidr", "10.0.0.0/8"))
        offs = self.rng.integers(1, net.num_addresses - 1, self.n)
        return [str(net.network_address + int(o)) for o in offs]

    def _formatted(self, c: Spec) -> List[str]:
        return [c["fmt"].format(i) for i in self.rng.integers(0, c["max"], self.n)]

    def _text(self, c: Spec) -> np.ndarray:
        vals = self.rng.choice(c["templates"], size=self.n).astype(object)
        vals[self.rng.random(self.n) >= c.get("fill_rate", 1.0)] = None
        return vals

    def _derived(self, c: Spec) -> Any:
        if "expr" in c:
            return self.df.eval(c["expr"])
        mapping = {str(k): v for k, v in c["map"].items()}
        return self.df[c["source"]].astype(str).map(mapping)

    def _target(self, c: Spec) -> np.ndarray:
        t = self.spec["target"]
        logit = np.zeros(self.n)
        for col, eff in t.get("effects", {}).items():
            logit += self.df[col].astype(str).map({str(k): v for k, v in eff.items()}).fillna(0).to_numpy(float)
        for col, coef in t.get("slopes", {}).items():
            x = pd.to_numeric(self.df[col]).astype(float).to_numpy()
            logit += coef * (x - np.nanmean(x)) / (np.nanstd(x) or 1.0)
        lo, hi = -20.0, 20.0
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if _sigmoid(mid + logit).mean() < t["rate"] else (lo, mid)
        return (self.rng.random(self.n) < _sigmoid((lo + hi) / 2 + logit)).astype(int)

    # ---- issue injection ----------------------------------------------------

    def inject(self) -> pd.DataFrame:
        order = {**{k: 1 for k in COLUMN_ISSUES}, **{k: 3 for k in ROW_ISSUES}}
        for d in sorted(self.issues, key=lambda d: order.get(d["type"], 2)):
            handler = getattr(self, f"_d_{d['type']}", None)
            if handler is None:
                raise SystemExit(f"unknown issue type {d['type']!r}")
            self.injected.append(handler(d))
        return self.df

    def _pick(self, d: Spec, size: Optional[int] = None) -> np.ndarray:
        cand = np.flatnonzero(self.df.eval(d["where"]).to_numpy()) if d.get("where") else np.arange(len(self.df))
        k = size if size is not None else int(d["count"]) if "count" in d else int(round(d.get("rate", 1.0) * len(cand)))
        return self.rng.choice(cand, size=min(k, len(cand)), replace=False)

    def _d_nulls(self, d: Spec) -> str:
        pos = self._pick(d)
        cols = [d["column"]] + list(d.get("also", []))
        self.df.loc[self.df.index[pos], cols] = np.nan
        return f"nulls: `{d['column']}` nulled on {len(pos)} rows" + (f" (where `{d['where']}`)" if d.get("where") else "")

    def _d_placeholders(self, d: Spec) -> str:
        pos = self._pick(d)
        self.df[d["column"]] = self.df[d["column"]].astype(object)
        self.df.loc[self.df.index[pos], d["column"]] = self.rng.choice(d["values"], size=len(pos))
        return f"placeholders: `{d['column']}` set to one of {d['values']} on {len(pos)} rows"

    def _d_sentinels(self, d: Spec) -> str:
        pos = self.rng.permutation(self._pick(d, size=int(d["count"]) * len(d["values"])))
        for i, v in enumerate(d["values"]):
            self.df.loc[self.df.index[pos[i * int(d["count"]):(i + 1) * int(d["count"])]], d["column"]] = v
        return f"sentinels: `{d['column']}` set to {d['values']}, {d['count']} rows each"

    def _d_outliers(self, d: Spec) -> str:
        pos = self._pick(d)
        lo, hi = d.get("factor", [10, 50])
        was_int = pd.api.types.is_integer_dtype(self.df[d["column"]])
        self.df[d["column"]] = self.df[d["column"]].astype(float)
        self.df.loc[self.df.index[pos], d["column"]] *= self.rng.uniform(lo, hi, len(pos))
        if was_int:
            self.df[d["column"]] = self.df[d["column"]].round().astype("Int64")
        return f"outliers: `{d['column']}` multiplied by {lo}-{hi}x on {len(pos)} rows"

    def _d_label_variants(self, d: Spec) -> str:
        pos = self._pick(d)
        names = d.get("transforms", list(LABEL_TRANSFORMS))
        col = d["column"]
        self.df[col] = self.df[col].astype(object)
        for p in pos:
            old = self.df.at[self.df.index[p], col]
            self.df.at[self.df.index[p], col] = LABEL_TRANSFORMS[self.rng.choice(names)](str(old))
        return f"label_variants: `{col}` rewritten with {names} on {len(pos)} rows (value kept, spelling changed)"

    def _d_future_dates(self, d: Spec) -> str:
        pos = self._pick(d)
        after, span = pd.Timestamp(d["after"]), int(d.get("span_days", 90))
        self.df.loc[self.df.index[pos], d["column"]] = after + pd.to_timedelta(self.rng.integers(0, span, len(pos)), "D")
        return f"future_dates: `{d['column']}` moved to {after.date()} + up to {span} days on {len(pos)} rows"

    def _d_order_violation(self, d: Spec) -> str:
        cand = self.df[d["later"]].notna() & self.df[d["earlier"]].notna()
        idx = np.flatnonzero(cand.to_numpy())
        pos = self.rng.choice(idx, size=min(int(d["count"]), len(idx)), replace=False)
        gap = pd.to_timedelta(self.rng.integers(5, 600, len(pos)), "m")
        self.df.loc[self.df.index[pos], d["later"]] = pd.to_datetime(self.df[d["earlier"]]).iloc[pos].to_numpy() - gap.to_numpy()
        return f"order_violation: `{d['later']}` set before `{d['earlier']}` on {len(pos)} rows"

    def _d_constant_column(self, d: Spec) -> str:
        self.df[d["name"]] = d["value"]
        return f"constant_column: `{d['name']}` always {d['value']!r}"

    def _d_leakage_column(self, d: Spec) -> str:
        choices = {str(k): v for k, v in d["choices"].items()}
        src = self.df[d["source"]].astype(str)
        out = np.empty(len(self.df), dtype=object)
        for val in src.unique():
            pos = np.flatnonzero(src.to_numpy() == val)
            out[pos] = self.rng.choice(choices[val], size=len(pos))
        self.df[d["name"]] = out
        return f"leakage_column: `{d['name']}` determines `{d['source']}` exactly (values per class: {choices})"

    def _expand(self, pos: np.ndarray, frame: pd.DataFrame) -> None:
        keyed = self.df.assign(__ord=np.arange(len(self.df), dtype=float))
        extra = frame.assign(__ord=keyed["__ord"].to_numpy()[pos] + 0.5)
        merged = pd.concat([keyed, extra]).sort_values("__ord", kind="stable")
        self.df = merged.drop(columns="__ord").reset_index(drop=True)

    def _d_conflicting_keys(self, d: Spec) -> str:
        pos = self._pick(d)
        copy = self.df.iloc[pos].copy()
        for col in d["change_columns"]:
            uniq = self.df[col].dropna().unique()
            copy[col] = [self.rng.choice([u for u in uniq if u != v] or [v]) for v in copy[col]]
        self._expand(pos, copy)
        return f"conflicting_keys: {len(pos)} rows repeated with a different value in {d['change_columns']}"

    def _d_duplicates(self, d: Spec) -> str:
        pos = self._pick(d)
        self._expand(pos, self.df.iloc[pos].copy())
        return f"duplicates: {len(pos)} rows repeated exactly, next to their originals"

    # ---- realised counts -----------------------------------------------------

    def realised(self) -> List[str]:
        df, out = self.df, []
        t = self.spec.get("target")
        if t:
            out.append(f"`{t['column']}` positive rate: {df[t['column']].mean():.1%}")
        for d in self.issues:
            col, kind = d.get("column"), d["type"]
            if kind == "nulls":
                out.append(f"`{col}` nulls: {int(df[col].isna().sum())} of {len(df)} (includes any column-level null_where/null_rate)")
            elif kind == "placeholders":
                out.append(f"`{col}` placeholders {d['values']}: {int(df[col].isin(d['values']).sum())}")
            elif kind == "sentinels":
                out.append(f"`{col}` sentinels: " + ", ".join(f"{v} x{int((df[col] == v).sum())}" for v in d["values"]))
            elif kind == "label_variants":
                s = df[col].astype(str)
                out.append(f"`{col}` non-canonical spellings: {int((s != s.str.strip().str.lower()).sum())}")
            elif kind == "future_dates":
                out.append(f"`{col}` after {d['after']}: {int((pd.to_datetime(df[col]) >= pd.Timestamp(d['after'])).sum())}")
            elif kind == "order_violation":
                bad = pd.to_datetime(df[d["later"]]) < pd.to_datetime(df[d["earlier"]])
                out.append(f"`{d['later']}` before `{d['earlier']}`: {int(bad.sum())} (includes rows broken by other issues)")
            elif kind == "duplicates":
                out.append(f"exact duplicate rows: {int(df.duplicated().sum())}")
            elif kind == "conflicting_keys":
                uniq = df.drop_duplicates()
                keys = uniq[uniq[d['key']].duplicated(keep=False)][d['key']].nunique()
                out.append(f"`{d['key']}` values with conflicting rows: {keys}")
            elif kind == "leakage_column":
                out.append(f"`{d['name']}` -> `{d['source']}` unique mapping: {bool((df.groupby(d['name'])[d['source']].nunique() == 1).all())}")
        return out

    def ground_truth(self) -> str:
        tags = {c["name"]: c["tags"] for c in self.columns if c.get("tags")}
        lines = [f"# Ground truth — {self.name}", "",
                 f"Seed: `{self.seed}`. Base rows: {self.base_rows}. Final rows: {len(self.df)}. All data is synthetic.", ""]
        lines += ["## Planted data quality issues", ""]
        lines += [f"{i}. {item}" for i, item in enumerate(self.injected, 1)] or ["None."]
        lines += ["", "## Realised counts in the final file",
                  "Targets above can differ slightly: row-adding issues copy rows that earlier issues already changed.", ""]
        lines += [f"- {item}" for item in self.realised()]
        if tags:
            lines += ["", "## Column tags", ""] + [f"- `{k}`: {', '.join(v)}" for k, v in tags.items()]
        return "\n".join(lines) + "\n"


def save_spec(src: Path, dest: Path, rows: Optional[int], seed: Optional[int]) -> None:
    """Save the spec that produced this output, with any --rows/--seed overrides applied.

    Without overrides the source is copied verbatim (comments kept); a rerun of the saved spec
    into the same directory leaves it in place instead of copying a file onto itself.
    """
    same = dest.exists() and dest.resolve() == src.resolve()
    overrides = {k: v for k, v in (("rows", rows), ("seed", seed)) if v is not None}
    if not overrides:
        if not same:
            shutil.copyfile(src, dest)
        return
    text = src.read_text()
    if src.suffix == ".json":
        dest.write_text(json.dumps({**json.loads(text), **overrides}, indent=2) + "\n")
        return
    for key, value in overrides.items():
        text, found = re.subn(rf"^{key}:.*$", f"{key}: {value}", text, count=1, flags=re.M)
        if not found:
            text = text.rstrip("\n") + f"\n{key}: {value}\n"
    dest.write_text(text)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--rows", type=int)
    ap.add_argument("--seed", type=int)
    args = ap.parse_args()

    gen = Generator(load_spec(args.spec), rows=args.rows, seed=args.seed)
    gen.build()
    gen.inject()
    (args.out / "data").mkdir(parents=True, exist_ok=True)
    csv = args.out / "data" / f"{gen.name}.csv"
    gen.df.to_csv(csv, index=False)
    save_spec(args.spec, args.out / f"spec{args.spec.suffix}", rows=args.rows, seed=args.seed)
    (args.out / "ground_truth.md").write_text(gen.ground_truth())
    print(f"wrote {csv} ({len(gen.df)} rows, {gen.df.shape[1]} cols, seed {gen.seed})")


if __name__ == "__main__":
    main()
