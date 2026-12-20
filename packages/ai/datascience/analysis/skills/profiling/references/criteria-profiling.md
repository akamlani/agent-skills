# Per-Column Profiling Checklist

Apply the common checks to every column, then the checks for its type. Infer the *semantic* type, not just the dtype (a numeric `zip_code` is an identifier; a string `date` is a datetime).

## Every column
- dtype, non-null count, null count and %, distinct count and % of rows
- most frequent value and its share (a share near 100% means near-constant)
- whether it looks like an identifier (unique per row), a constant, or a candidate key

## Numeric
- min, max, mean, median, std; quantiles (1%, 5%, 25%, 75%, 95%, 99%)
- skew and kurtosis; compare mean to median
- zeros, negatives where impossible (age, price, count), and sentinel values (-1, 999, 9999)
- outliers: IQR fences (1.5×IQR) and robust z-score; report count and example values
- integers stored as floats; unit or scale mismatches (cents vs. dollars)
- histogram shape: unimodal, bimodal, heavy-tailed, spike at a single value

## Categorical / Boolean
- distinct count (cardinality) and the top-N value counts
- rare levels (<1% of rows) and the long tail
- inconsistent spellings: case, whitespace, punctuation, synonyms (`NY`, `ny`, `New York`)
- placeholder values: `"N/A"`, `"unknown"`, `""`, `"null"`, `"-"` standing in for missing; check on the raw read, since default loaders turn `"N/A"` and `""` into NaN and hide them
- booleans encoded as mixed forms (`Y/N`, `1/0`, `true/false`)
- class balance if this is the target

## Datetime
- min, max, and range; gaps and irregular spacing; timezone presence
- future dates or dates before plausible start (1970-01-01, 1900-01-01 epoch defaults)
- mixed formats within one column; day/month ambiguity
- ordering constraints between columns (`end >= start`)
- row counts per period to expose missing days or load failures

## Text / Free-form
- length distribution (min, median, max), empty and whitespace-only values
- share of non-ASCII characters, encoding artifacts (`Ã©`), HTML or markup
- duplicate strings; language mix if relevant
- patterns that look like PII (emails, phone numbers, IDs) — count only, don't print values

## Identifiers / Keys
- uniqueness; nulls; format consistency (length, prefix, check digits)
- duplicates of a supposedly unique key, and whether duplicate rows are identical or conflicting
- referential integrity against other tables when provided

## Between columns
- numeric–numeric: Pearson and Spearman correlation; list pairs with |r| above ~0.9 as redundant
- categorical–categorical: Cramér's V or a contingency table
- numeric–categorical: group means/medians, or correlation ratio
- with the target: each feature's relationship, plus leakage suspects (near-perfect predictors, post-outcome fields)
- logical constraints: derived columns that disagree with their inputs (`total != price * qty`)
