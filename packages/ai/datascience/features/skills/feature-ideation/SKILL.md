---
name: feature-ideation
description: "Propose new features for a dataset: analyze a raw or transformed table (CSV, TSV, Parquet, JSON, Excel, SQL table, or DataFrame), optionally with supplied plots, summary tables, or a profiling report, and report ranked candidate features with rationale, evidence, leakage and cost risks, and a way to test each. Can generate supporting plots and tables on request. Use when the user asks to suggest, propose, or brainstorm features, feature engineering ideas, new columns, derived variables, or transformations, asks what could improve a model's inputs or why a model underperforms on its features, or wants a dataset made model-ready, even if they never say \"feature engineering\". Not for data quality profiling (use profiling), training or tuning a model, or generating data (use synthetic-dataset)."
compatibility: The optional script needs Python with numpy and pandas (matplotlib for plots); uv recommended.
---
# Feature Ideation
Dataset in (plus any plots or tables), ranked feature proposals out, each with its evidence, risk, and a test.

## Boundaries
- Proposes features; does not add them to the data, build a pipeline, or train a model unless asked. Implementation is a follow-up.
- Does not clean or repair data. Quality problems are reported to the user (or to `profiling`), not fixed here.
- Raw values of sensitive columns (names, emails, IDs, health or financial data) stay out of the report; use masked or aggregate examples.

## Input
Ask only what is missing:
- **Dataset**: path, table, or DataFrame, and whether it is raw or already transformed. Default: infer from the columns.
- **Goal and target**: the prediction or analysis task, the target column, and the task type. Default: take them from a supplied profiling report, else ask once.
- **Prediction time**: when predictions are made, so inputs can be limited to what is known then. Default: assume row-level snapshot, no future data, and say so.
- **Extra evidence (optional)**: plots (images), summary tables, a profiling report, or model output. Default: none.
- **Supporting analyses (optional)**: whether to generate plots and tables. Default: no; offer it when the data has a target and the evidence is thin.
- **Destination**: where to save the report. Default: `stores/artifact-lib/projects/{project}/feature-ideation/`, or the current directory if `stores/` does not exist.

## Workflow
1. **Scope** — settle the Input items. If there is no dataset and the user wants a demo, generate one with the `synthetic-dataset` skill and continue with its CSV.
2. **Size and load safely** — check row count and file size first; for large data analyze a seeded sample (say so in the report) and compute cheap exact stats on the full data. Use the project's existing library (check `pyproject.toml`; pandas or polars). Keep raw values on the first read so placeholders like `N/A` are not silently turned into nulls. Never modify the source.
3. **Gather evidence** — dataset stats (schema, null rates, cardinality, skew), the target's shape, and any supplied artifacts. Read supplied plots, tables, and profiling reports per `references/evidence-and-risk.md`; reuse an existing profiling report instead of re-profiling.
4. **Generate candidates** — walk each column by type and the dataset's grain using `references/feature-catalog.md`. Keep a candidate only when you can name the signal it captures and the columns it comes from.
5. **Screen** — run every candidate through the leakage, cost, and redundancy checks in `references/evidence-and-risk.md`. Move leakage suspects to their own section instead of the ranked list.
6. **Supporting analyses (if requested)** — `uv run --with numpy --with pandas --with matplotlib python scripts/feature_signal.py <data> --target <col> --out <dir>` (add `--no-plots` to skip plots). If a dependency is missing, say so instead of installing it. Use the output to confirm or drop candidates, not as proof of lift.
7. **Rank and write** — copy `assets/feature-report-template.md` to the output path and fill in every `[field]`. Rank by impact x feasibility x (1 - risk) with the reason for each rating.
8. **Disclose and offer** — state sample vs. full data, library versions, what was not run, and that scores rank candidates rather than predict lift. Offer next steps (see Follow-up) and wait.

## Guidelines
- **Observed vs. inferred.** Label what the data shows (with count and denominator) separately from hypotheses, so the user can tell evidence from a guess. Give each hypothesis a check.
- **Fewer, argued candidates.** Ten features with a stated signal and test are worth more than fifty brainstormed columns the user must triage.
- **Fit the model family.** Tree models gain little from monotone transforms or scaling; linear models do. Say which proposals are model-specific.
- **Order by what is known at prediction time.** A feature that is perfect only after the outcome is a leak, not an insight.
- **Supplied plots are evidence, not ground truth.** Read what they show, mark approximate values as approximate, and ask for the table when a plot is unreadable.

## Constraints
- **Never modify the source data.** Work on copies; proposals are text, not edits.
- **Every proposal cites columns and values.** An uncited feature is labelled a hypothesis.
- **Fit encodings inside folds.** Target or frequency encodings computed on all rows leak; say how to fit them.
- **Mask sensitive values.** Raw personal or financial values never appear in the report.
- **Stay in scope.** Report data-quality issues or modelling ideas you notice, but do not expand the analysis; offer them.
- **Clean up.** Remove scratch files and caches created while analyzing unless the user asked for them; the saved report (and generated plots the user requested) are the deliverables.

## Output
```
<dir>/feature-proposals.md          the report, from assets/feature-report-template.md
<dir>/supporting/                   only if analyses were generated
    feature_association.csv         every column vs. the target
    candidate_features.csv          derived features ranked by lift over their parents
    plots/<column>.png              target by level for the top-scored columns
```
- Default path: `stores/artifact-lib/projects/{project}/feature-ideation/`, relative to the repo root. A path the user gives wins.
- Filenames are lowercase kebab-case, except the script's own file names. Create directories as needed.
- Do not overwrite an existing report without asking.

## Examples
**Example 1: churn dataset with a target**
Input: "Here's saas_churn.csv. What new features could help predict churned?"
Approach: Target is `churned` (binary, 13.7% positive). The user gave no plots, so it runs the supporting analyses. It puts a leaky column under Leakage and builds candidates from the rest.
Output: `cancellation_reason` is excluded (score 1.00; only known after the customer leaves). Scores on the 5,100-row sample: `logins_30d` 0.76, `nps` 0.53, `support_tickets_90d` 0.44. Derived features: `log1p(seats)` 0.12 vs. 0.05 raw (propose), `support_tickets_90d / nps` 0.55 vs. 0.53 (marginal), `signup_date.month` 0.10 from a zero baseline (weak, test before keeping), `isnull(nps)` adds nothing despite 35% nulls (churn 14.1% when null vs. 13.5% when present, so not proposed).

**Example 2: supplied table, no new analysis**
Input: "Suggest features for the churn model from this tenure table; don't generate anything. Tenure (months) -> churn rate (n): 0-3 24.1% (195), 3-6 24.9% (409), 6-12 18.6% (1,132), 12-24 14.1% (1,861), 24+ 5.1% (1,503)."
Approach: Uses the supplied table as evidence and skips the script as asked. Churn falls in steps rather than a line, and the 0-6 month bands (604 rows) behave alike.
Output: Top proposal is tenure bands at 6, 12, and 24 months plus a `tenure < 6` flag, with the test: baseline vs. baseline + bands on a time-based split. Each rate is quoted with its n; thresholds are marked "read from supplied table".

## Edge cases
| Situation | What to do | Why |
|---|---|---|
| No target column | Propose model-agnostic features (ratios, aggregates, date parts, flags) from structure alone; say impact cannot be scored | Without a target, any ranking by signal would be invented |
| Multiclass target | Ask for a binary or numeric framing, or score one class against the rest | The script accepts numeric or binary targets only |
| Very small data (under ~100 rows) | Propose few features and say any score is unstable | Scores on tiny samples are noise |
| A column near-perfectly predicts the target | Put it under Leakage, do not build on it | Features derived from a leak inherit the leak |
| Supplied image is unreadable | Say what is unreadable and ask for the underlying table | Guessing values from a blurry plot fabricates evidence |
| `matplotlib` or another dependency is missing | Tell the user; run with `--no-plots` or stop at the tables | Installing silently changes their environment |
| Dataset is large | Analyze a seeded sample and report it, with exact cheap stats on the full data | Pairwise search and plots do not scale |
| No time column but the goal is forecasting | Ask which column orders the rows before proposing lags | A lag without an ordering is meaningless |

## Validation
- [ ] The report exists at the stated path and every `[field]` is filled
- [ ] Every proposal cites columns, a count with its denominator, or is labelled a hypothesis
- [ ] No candidate fails the leakage screen; suspects sit under Leakage with their evidence
- [ ] Numbers in the report match `feature_association.csv` / `candidate_features.csv` when generated
- [ ] The report states sample vs. full data, the target, and the prediction-time assumption
- [ ] No raw sensitive values appear, and scratch files were removed

## Follow-up
- **Implement the top N.** Write the feature code (in the project's library) and a before/after check on a time-based split. Offer after the report; do it only on a yes.
- **Profile first.** If the report shows data-quality problems that block a candidate, offer the `profiling` skill.
- **Add plots or tables.** If evidence was thin, offer the supporting analyses.

## References
- `references/feature-catalog.md` — feature types by column type, grain, and model family; read at step 4.
- `references/evidence-and-risk.md` — how to read supplied and generated evidence, the leakage screen, cost levels, and ranking; read at steps 3, 5, and 7.
- `assets/feature-report-template.md` — the report skeleton; copy and fill in at step 7.
- `scripts/feature_signal.py` — optional supporting tables and plots; see its docstring for usage; run at step 6.
