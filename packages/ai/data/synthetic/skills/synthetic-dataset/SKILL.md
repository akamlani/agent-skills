---
name: synthetic-dataset
description: "Generate seeded synthetic tabular datasets from a scenario brief, with an optional outcome, realistic column relationships, and optional seeded data quality issues plus a ground-truth file. Use when the user asks to create, fake, mock, or simulate a sample, demo, dummy, fixture, or test dataset (a sample CSV, seed data, data to demo or test something), needs realistic data for a domain, or wants messy data with known data quality issues to test an analysis, profiler, pipeline, or model, even if they never say \"synthetic\". Tabular data only: not for anonymising real data or generating free text or documents."
compatibility: Requires Python with numpy and pandas (PyYAML for .yaml specs); uv recommended.
---
# Synthetic Dataset
Brief in, seeded spec out, then a CSV plus a `ground_truth.md` of what was built in.

A *data quality issue* (issue, for short) is a deliberate problem planted in the data (missing values, duplicates, a leaky column, and so on) so you can test a profiler, pipeline or model against a known answer. Every one is recorded in the ground truth. Issues are off by default.

## Input
Ask only what is missing:
- **Domain and grain**: the subject and what one row is (an event, an entity, or an entity per day).
- **Size**: number of rows. Default: 5,000.
- **Outcome**: a target column and its base rate, if the data is for modelling. Default: none.
- **Time span**: start and end dates, if rows are time-based.
- **Data quality issues**: which to plant: damage to existing values (nulls, outliers, placeholders), extra columns (a leaky column), or extra rows (duplicates). Default: none. Full list of types: `references/spec-format.md`, under `issues`.
- **Destination**: where to save. Default: `stores/artifact-lib/projects/synthetic/<name>/`, or the current directory if `stores/` does not exist.

## Workflow
1. **Scope** — settle the Input items above.
2. **Copy the nearest starter** — pick by what one row is, using the table in `references/scenarios.md`, and copy that `assets/*.yaml` to a working file. The generator saves its own copy of the spec beside the output.
3. **Edit the spec** — change the copy for the request, per `references/spec-format.md`, following the Realism rules in `references/scenarios.md`. Then set its `issues:` block to match the request: keep, trim, or delete what the starter ships with. A request that names no issues gets none.
4. **Generate** — `uv run --with numpy --with pandas --with pyyaml python scripts/generate.py <spec> --out <dir>` (plain `python` works if those are installed). If a dependency is missing, say so instead of installing it.
5. **Verify and report** — check rows, outcome rate, and issues against the realised counts in `ground_truth.md` (they can differ slightly from targets), then work through the Validation list. Report paths, seed, issues, and that the data is synthetic.

## Constraints
- **Always seeded.** Record the seed in the spec, so any result can be reproduced and an issue re-checked.
- **Invented entities only.** No real people, companies, or data; `example.com` emails, private IP ranges. Real-looking values could be mistaken for, or leak, real records.
- **Issues are opt-in.** Plant only the ones requested, and list each in the ground truth. An unrequested issue would silently skew the user's analysis.
- **Never hand-edit output.** Change the spec and regenerate, otherwise `ground_truth.md` stops describing the file.
- **Never present the data as real,** or mix it into real datasets.
- **Stay in scope.** Generate what was asked; offer extras instead of adding them.

## Output
```
<dir>/data/<name>.csv    the dataset, named after the spec's `name`
<dir>/spec.yaml          copy of the spec used (rerun it to reproduce the CSV)
<dir>/ground_truth.md    seed, every planted issue, realised counts, column tags (e.g. pii)
```
- Default path: `stores/artifact-lib/projects/synthetic/<name>/`, relative to the repo root. A path the user gives wins.
- `<dir>` is a short lowercase slug of the dataset (e.g. `saas-churn`).
- The generator overwrites an existing output directory without asking, so ask before reusing one.

## Examples
**Example 1: seeded data quality issues**
Input: "Give me a SaaS churn dataset with a leaky column to test my profiler."
Approach: copy `assets/saas_churn.yaml`, which already seeds the leakage issue, and generate it unchanged.
Output:
```
5,100 rows (5,000 + 100 duplicates), seed 7, churn rate 13.7%.
Data quality issues planted:
- leaky column: cancellation_reason (reveals churn)
- 1,793 null nps values
- 10 outliers in seats
- 257 plan spelling variants
- 62 placeholders in region
- 100 duplicate rows
All data is synthetic.
```

**Example 2: clean data, no planted issues**
Input: "I need a clean daily demand dataset for 5 stores and 8 products, Jan to June, for a forecasting demo."
Approach: copy `assets/retail_demand.yaml` and delete its `issues` block. The starter plants nulls, outliers and duplicates, and this request asks for clean data.
Output: `7,240 rows (5 stores × 8 SKUs × 181 days), seed 42, no planted issues. All data is synthetic.`

## Edge cases
| Situation | What to do | Why |
|---|---|---|
| A rare outcome with few rows (1,000 rows at a 0.5% rate gave 7 positives, with no warning) | Raise the row count until positives reach 100 or more (rows ≈ 100 ÷ rate), or tell the user there are too few to model | The generator hits the rate only on average; the data is useless for training or evaluation below about 100 positives |
| `--rows` on a grid spec | Leave it off and set the entities and dates in the spec instead (`--rows 500` still gave 7,240 rows) | Grid size is entities × days; the flag is ignored without a message |
| Issues that add rows (duplicates, conflicting keys) | Report the final count and the realised counts from `ground_truth.md`, not the targets (5,000 base rows became 5,100) | The added rows are copies of rows earlier issues already changed |
| PyYAML is missing for a `.yaml` spec | Say so and rerun with `uv run --with pyyaml ...`; the script also accepts a `.json` spec. Do not install globally | The script exits with "PyYAML is not installed" and writes nothing |
| The spec has an error (unknown kind, distribution, or issue type; cyclic column dependencies) | Read the message, fix the spec, rerun. Never patch the CSV | The script exits naming the problem (e.g. `column 'customer_id': unknown kind 'bogus'`) and writes nothing |
| The output directory already exists | Pick a new directory, or confirm with the user before reusing it | The files are overwritten silently |
| The user wants real data anonymised, reproduced, or free text generated | Say it is out of scope, and offer a synthetic stand-in with the same columns and grain | This skill only invents tabular data |

## Validation
- [ ] The spec records an integer `seed`, and rerunning `generate.py` with it reproduces the same CSV
- [ ] Base row count matches the request (default 5,000), and the final count equals base plus any row-adding issues (e.g. duplicates); in grid mode, base = entities × days
- [ ] Outcome rate in `ground_truth.md` is close to the target, and rare outcomes have at least 100 positives
- [ ] Every planted issue is listed in `ground_truth.md` with its realised count, and no unrequested issues exist (issues are opt-in)
- [ ] Related columns show the intended relationships (parent → child via `by:`, outcome → behaviour), not independent noise
- [ ] Entities are invented only: `example.com` emails, private IP ranges, PII-shaped columns tagged `pii`
- [ ] Output was produced by editing the spec and regenerating, never by hand-editing the CSV
- [ ] The report gives the CSV and `ground_truth.md` paths, the seed, the issues, and states the data is synthetic

## Follow-up
- **Profile it.** Offer to run the `profiling` skill on the CSV and compare its findings to `ground_truth.md`: what it caught, what it missed.
- **Vary it.** Offer a different seed, size, or issue set; the same spec regenerates quickly.

## References
- `references/scenarios.md` — which starter to use for which kind of data, and the Realism rules; read at steps 2 and 3.
- `references/spec-format.md` — every spec field, column kind, and issue type; read at step 3.
- `assets/*.yaml` — three starter specs (`saas_churn`: entity with an outcome; `security_alerts`: event log; `retail_demand`: entity × day grid); copy one at step 2.
- `scripts/generate.py` — the generator; run it at step 4 (usage is in its docstring).
