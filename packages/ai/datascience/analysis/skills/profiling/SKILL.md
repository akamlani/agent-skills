---
name: profiling
description: "Profile, analyze, and explore a dataset (CSV, TSV, Parquet, JSON, Excel, SQL table, or in-memory DataFrame) and report what's in it and what's wrong with it. Make sure to use this skill whenever the user asks to profile data, run EDA or exploratory analysis, check data quality, understand a new dataset, find missing values, duplicates, outliers, skew, or correlations, or assess whether data is ready for modeling, cleaning, or a pipeline. Also use when the user asks what a dataset is for, what business problem it could solve, or what can be done with it — even if they never say 'profile'."
---
# Profile Dataset
Understand a dataset's structure, quality, and relationships, infer what business objective it represents, and report findings ranked by impact with suggested next steps.

## Workflow
1. **Identify the dataset and the goal** — confirm the path/table/DataFrame and what the analysis is for (modeling, cleaning, reporting, ingestion). Note any business context the user already gave (domain, the decision the data supports). Ask only what's missing: the target column (if any), known sensitive columns, and any definition of "valid" the user already has. If there is no dataset and the user wants a sample, demo, or dry run, use the `synthetic-dataset` skill to generate one (seed defects if the aim is to test the profiler), keep its `ground_truth.md`, and continue with its CSV.
2. **Size it before loading** — check file size and row count first. If it's large, profile a seeded random sample (say so in the report) and compute cheap exact stats (row count, nulls) on the full data. Use the project's existing library (check `pyproject.toml`; pandas or polars). Make the first read keep raw values (pandas `keep_default_na=False, dtype=str`; polars `null_values=[]`) so placeholders like `N/A` and `""` aren't silently turned into nulls; count them there, then convert deliberately. Never modify the source data.
3. **Structural profile** — shape, dtypes, memory, a schema table, and candidate keys/IDs (unique, non-null columns).
4. **Infer the business objective** — read `references/business-context.md`. Classify what the data represents (its grain and subject) and its domain, then rank 3–5 candidate business problems with supporting evidence, missing requirements, and a likelihood. If the top candidate isn't clearly High, state your inference and ask the user to confirm the business context. If a data dictionary exists, read it as evidence; if the user wants one, hand off to the `schema` skill.
5. **Quality scan** — read `references/gating-quality.md` and check each issue class, judging severity against the objective.
6. **Per-column profile** — read `references/criteria-profiling.md` and apply the checks for each column's type.
7. **Relationships** — correlations/associations between columns, each feature's relationship to the target (the user's, or the outcome column implied by the top candidate), and leakage suspects (features that near-perfectly predict the target or are only known after the outcome).
8. **Write the report** — follow `references/report-template.md`. Rank findings by impact on the objective, not by how easy they were to find. Keep sections separate: short tables, one fact per cell, and hypotheses, assumptions, evidence, and risks each in their own section.
9. **Disclose limits** — state sample vs. full data, library and versions used, and anything you could not run. When the data is synthetic, compare the findings with the ground truth and say what was missed. Offer next steps (cleaning, feature work) but don't perform them unasked.

## Principles
- **Observed vs. inferred.** Label what the data shows ("12% of `income` is null", evidence) separately from hypotheses ("likely not collected before 2021") and assumptions. Give each hypothesis a check.
- **Business inference is a hypothesis.** Cite the columns and values behind it, say what would change your mind, and mark the context "inferred" until the user confirms it.
- **Never silently drop, impute, or coerce.** Profiling reports problems; it doesn't fix them. Work on copies.
- **Numbers carry denominators.** Give counts and percentages, and say which rows they cover.
- **Flag sensitive data.** Columns that look like names, emails, phone numbers, government IDs, or health/financial data get called out, and raw values stay out of the report — show masked or aggregate examples.
- **Summaries can hide structure.** Mean and std mislead on skewed or multimodal columns; check quantiles and a histogram or value counts before characterizing a column.
- **Stay in scope.** Report adjacent issues you notice instead of expanding the analysis.
- **Clean up.** Remove scratch files and caches created while profiling unless the user asked for them (a saved report is the deliverable).
