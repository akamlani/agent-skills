# Feature Catalog

Candidate feature types, grouped by what the source column looks like. Work down the section for each column type and the dataset's grain; keep a candidate only when you can state the signal it should capture. Prefer a few well-argued candidates over a long list.

## Contents
- [Numeric](#numeric)
- [Categorical](#categorical)
- [Datetime](#datetime)
- [Text](#text)
- [Across columns](#across-columns)
- [By grain](#by-grain)
- [Missingness](#missingness)
- [Model fit](#model-fit)

## Numeric
| Candidate | When it helps | Check |
|---|---|---|
| `log1p(x)` / sqrt | Right-skewed, non-negative (counts, money, durations); linear and distance-based models | `abs(skew) > 1`, `min >= 0` |
| Binning (quantile or domain cut-points) | Effect is non-monotonic or has a threshold (e.g. churn jumps after 3 tickets) | Target rate per bin is not a straight line |
| Clipping / winsorizing | A few extreme values dominate the scale | Compare p99 to max |
| Standardized / rank form | Mixed scales for linear, KNN, or neural models; unnecessary for trees | Model family |
| Rounded or "is zero" flag | A spike at 0 means "none" is a different state from "small" | Share of exact zeros |

## Categorical
| Candidate | When it helps | Check |
|---|---|---|
| Frequency / count encoding | High cardinality, and popularity itself carries signal | Distinct levels, level-size spread |
| Target / WoE encoding | High cardinality with a clear target relationship; **fit inside cross-validation folds only** | Leakage risk is high; see `evidence-and-risk.md` |
| Rare-level grouping | Many levels with a handful of rows each | Rows per level |
| One-hot / ordinal | Low cardinality / a true order (plan tiers) | Is the order real? |
| Hierarchy roll-up | Levels nest (city -> region -> country) | A parent column exists or can be derived |

Clean obvious label variants (`Team`, `team `) before encoding and report that as a data quality finding instead of a feature.

## Datetime
| Candidate | When it helps | Check |
|---|---|---|
| Parts: month, day of week, hour, is-weekend, is-month-end | Seasonality or schedule effects | Score of each part against the target |
| Elapsed time: age, tenure, time since last event, time to next | The event clock matters more than the calendar | Needs a reference date known at prediction time |
| Cyclical encoding (sin/cos) | Cyclic parts for linear or neural models | Model family |
| Holiday / business-day flags | Demand and activity data | Region and calendar source |
| Gaps and regularity | Event logs: spacing between events, burstiness | Data is ordered per entity |

## Text
Only for free-text columns, not codes. Length, word count, has-digit or has-URL flags, keyword or category extraction, domain of an email or URL (never the raw address), and embeddings when volume justifies them. Mask sensitive content in any example.

## Across columns
| Candidate | When it helps | Check |
|---|---|---|
| Ratio (`a / b`) | Rate or intensity matters more than volume (tickets per seat, revenue per user) | Denominator can be 0; handle explicitly |
| Difference / percent change | Two measurements of the same quantity at different times | Same units, same population |
| Product / interaction | An effect only appears when two things hold together | Score beats both parents |
| Group statistics | Compare a row to its peers (value minus group mean, rank within group) | Group is known at prediction time |
| Cross of two categoricals | Combined levels behave differently from either alone | Enough rows per combination |

## By grain
| Grain (what one row is) | Typical features |
|---|---|
| Event log | Per-entity aggregates over a window (count, sum, mean, distinct, recency, frequency), time since previous event, event-mix shares |
| Entity snapshot | Ratios between columns, tenure, tiers, engagement-vs-plan intensity |
| Entity-per-day panel | Lags (`t-1`, `t-7`), rolling mean/std, expanding totals, change vs. prior period, days since last change |
| Transaction / line item | Basket size, share of spend by category, price vs. entity average |

Time-based features need a **cutoff**: every input must be computable from data available at prediction time. Windows end at the cutoff, never after it.

## Missingness
Missing-value indicators (`isnull(x)`) help when absence is informative (an unfilled NPS survey, a skipped profile field). Add one only when the null rate is between a few percent and most of the column, and when the score is above the parent's. Imputation is a modelling decision; propose it as a candidate, never apply it.

## Model fit
| Model family | Leaning |
|---|---|
| Linear / logistic | Transforms, bins, interactions, scaling, one-hot |
| Tree ensembles | Ratios, aggregates, lags, group stats; skip monotone transforms and scaling (no effect) |
| Neural / KNN | Scaling, cyclical encodings, embeddings |
| Unknown | Propose model-agnostic features first (ratios, aggregates, flags) and note which are model-specific |
