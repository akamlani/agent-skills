# Improve Checklist

Check an existing dictionary against the data. Each failed check becomes a change-log entry with its reason.

| Check | How | Typical fix |
|---|---|---|
| Missing columns | In data, not in dictionary | Add with `confidence` set honestly |
| Extra columns | In dictionary, not in data | If a data column is a likely rename (`created_at` vs `detected_at`), map it and ask; otherwise flag, don't delete |
| Type mismatch | Declared type vs parse rate of raw values | Correct `data_type`; note mixed formats |
| Allowed values contradicted | Observed values outside the list, or listed values never seen | Correct if data is complete; otherwise flag |
| Guessed allowed values | List with no support in data or user | Set `null`, ask |
| Unit vs magnitude | Values implausible for the unit (e.g. "seconds" with values near 1e12) | Flag; don't swap units without evidence |
| Vague definition | "The value of X", restates the name | Rewrite: measures, grain, derivation, nulls |
| Duplicate or clashing names | Case/spacing variants of one column | Note; don't merge |
| Stale size | Row/column counts differ from the data | Update from the data |
| Role gaps | Key, target, or timestamp not marked | Mark with a confidence tag |

## Writing a definition
State, in one or two sentences: what it measures, its grain, how it is derived (if computed), and when it is null. Keep the user's wording when it already does this.

## Cheap checks (pandas)
- Parse rate: `pd.to_numeric(s, errors="coerce").notna().mean()` on the raw text column.
- Distinct values: `s.value_counts(dropna=False)`.
- Uniqueness for keys: `s.is_unique and s.notna().all()`.
