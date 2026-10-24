---
name: schema
description: "Create a data dictionary from a dataset, or improve an existing one, and return it as YAML: dataset name, description, source and size, plus per-column readable name, definition, data type, units and allowed values. Make sure to use this skill whenever the user asks for a data dictionary, schema documentation, column or field definitions, a codebook, or to document, describe, annotate, fix, complete or review the columns of a CSV, Parquet, JSON, Excel, SQL table or DataFrame — even if they never say 'dictionary'. Also use when a dataset's columns are cryptic and need explaining before analysis."
---
# Schema (Data Dictionary)
Build or improve a data dictionary that is accurate to the data, with every claim labelled by how it is known.

## Modes
- **Create**: a dataset, no dictionary.
- **Improve**: a dataset and a dictionary. Check the dictionary against the data.
- **Improve, dictionary only**: no dataset. Edit for clarity and completeness, and say nothing was checked against data.

## Workflow
1. **Identify the inputs.** Confirm the dataset and any existing dictionary. Ask only what is missing: source, domain, known units, sensitive columns.
2. **Read the data raw.** Load a sample with the first read kept as text (pandas `dtype=str, keep_default_na=False`). Per column, compute dtype, null %, distinct count, min/max or length range, and top values. Never modify the source.
3. **Draft** per `references/dictionary-format.md`.
4. **Improve mode:** run `references/improve-checklist.md`. Keep the user's wording where it is correct; change only what the data contradicts or what is missing. Record each change in the change log with a reason.
5. **Deliver** the YAML, then a short list of open questions for anything you could not establish.

## Principles
- **Label how each fact is known.** Every column carries `confidence`: `observed` (from the data), `inferred` (from names/context), or `user-provided`. Inference is fine; unlabelled inference is not.
- **Allowed values only when sure.** List them when the column's full set is observed in complete data or the user stated it. A sample's distinct values are not a closed set.
- **Units only when stated or unmistakable.** Otherwise `null` plus an open question. A wrong unit does more harm than a blank.
- **Messy data.** List normalised `allowed_values` and put raw variants (case, whitespace) in `notes`. Count placeholders (`N/A`, `unknown`) and sentinels (`-1`, `99999`) as `placeholder_pct`, apart from `null_pct`. If the supposed key has duplicates, set `primary_key: null` and say why in `grain`.
- **Mixed confidence.** Observed values with inferred meaning get `inferred`; the weaker tag wins.
- **Never invent source or size.** Take size from the data; leave source `null` if unknown.
- **Sensitive data.** Flag likely personal data (emails, IPs, user and device IDs) and mask examples as first and last character with `***` between.
- **Definitions say something.** What it measures, at what grain, how derived, when it is null. "The value of X" is not a definition.
- **Stay in scope.** Report data problems you notice (suggest `profiling`); don't fix them.
