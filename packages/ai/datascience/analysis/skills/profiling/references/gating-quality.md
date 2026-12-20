# Data Quality Issue Catalog

For each class: how to detect it, and what is typically done about it. Report the issue and a recommendation; apply fixes only when the user asks.

| Issue | Detect | Typical remedy |
|---|---|---|
| **Missing values** | Null % per column; also placeholders (`""`, `"N/A"`, `-1`, `9999`) — count them on the raw read, see `criteria-profiling.md` | Drop column if mostly empty; impute (median/mode/model); add a missing-indicator; fix upstream |
| **Missingness pattern** | Nulls co-occurring across columns; nulls concentrated in a time range or segment | Determine MCAR / MAR / MNAR before choosing imputation; blind imputation can bias results |
| **Exact duplicate rows** | Count of fully duplicated rows | Deduplicate after confirming they aren't legitimate repeat events |
| **Key duplicates** | Duplicates on the supposed unique key; check whether other fields conflict | Define a survivorship rule (latest, most complete); fix upstream |
| **Constant / near-constant columns** | Distinct count of 1, or top value >99% | Drop for modeling; check if the column is broken |
| **Mixed types** | Values in one column parse as different types (numbers and text) | Coerce with explicit rules; quarantine unparseable values |
| **Invalid values** | Out-of-range, impossible, or violating constraints (negative age, `end < start`) | Correct from source, null out, or filter with a documented rule |
| **Outliers** | IQR fences, robust z-score, quantile tails — then judge: error or real extreme? | Keep if real; cap/winsorize or transform for sensitive models; fix if error |
| **Skew / heavy tails** | absolute skew > 1; mean far from median | Log or power transform; use rank-based or robust methods |
| **High cardinality** | Distinct count near row count in a categorical column | Group rare levels, hash, target/frequency encode; or treat as an identifier |
| **Rare categories** | Levels under ~1% of rows | Group into `other`; verify they aren't typos of larger levels |
| **Inconsistent labels** | Variants differing by case, whitespace, punctuation, synonyms | Normalize with a mapping table |
| **Class imbalance** | Target class shares | Stratified splits, class weights, resampling, appropriate metrics |
| **Leakage suspects** | Feature near-perfectly predicts target; field only available after the outcome; ID or timestamp correlating with target | Remove or move behind the prediction point; split by time |
| **Redundant columns** | absolute r > ~0.95 or deterministic derivation | Drop one; keep the more interpretable |
| **Time problems** | Gaps, duplicates per period, timezone mix, future dates, epoch defaults | Reindex and flag gaps; normalize timezone; investigate epoch defaults |
| **Encoding / text artifacts** | Mojibake, stray whitespace, HTML, control characters | Re-decode from source; strip and normalize |
| **Sensitive data** | Patterns resembling emails, phones, government IDs, names, health/financial fields | Mask, hash, or drop before sharing or storing; follow the user's policy |
| **Knock-on defects** | Two findings share rows: a bad date also breaks an ordering or duration check; deduping changes key-conflict counts; sentinels distort mean and std | Report the root cause once, attribute dependent counts to it, and re-run dependent checks after any fix |
| **Train/serve skew risk** | Distribution differs across splits, sources, or time | Compare distributions by segment; plan monitoring |

## Severity guide
- **Critical** — invalidates the stated goal (target leakage, key duplicates breaking joins, a target that's mostly null).
- **High** — likely to bias results or break downstream steps (non-random missingness, invalid values, mixed types).
- **Medium** — degrades quality but is routinely handled (skew, rare categories, inconsistent labels).
- **Low** — cosmetic or informational (redundant columns, naming).

Judge severity against the user's stated goal, or the inferred business objective when none was given: the same issue can be critical for modeling and irrelevant for a one-off report.
