# Scenarios

## Pick the grain, then the nearest example
| Row is | Time | Start from |
|---|---|---|
| An event (alert, order, claim) | `time` block | `assets/security_alerts.yaml` |
| An entity (customer, loan, patient) | start date, snapshot date | `assets/saas_churn.yaml` |
| An entity × day (store-SKU, device) | `mode: grid` | `assets/retail_demand.yaml` |

## Categories
| Category | Outcome | Grain | Issues worth seeding |
|---|---|---|---|
| Churn / retention | `churned` | entity | outcome-derived reason (leakage), null survey scores, duplicates |
| Fraud / risk | rare `is_fraud` (0.5–3%) | event | sentinel amounts, label variants, conflicting keys |
| Credit / default | `defaulted` | entity | missing income for one channel, outlier incomes |
| Conversion / lead scoring | `converted` | entity or event | post-conversion fields, placeholders |
| Alert triage | true positive | event | see `security_alerts.yaml` |
| Demand forecasting | none or units | grid | missing days, outlier spikes |
| Operations / SLA | none (durations) | event | sentinels, resolved-before-created, future dates |
| IoT / telemetry | none or anomaly | grid or event | stuck sensors, drift outliers, gaps |
| Healthcare visits | readmission | event or entity | PII tags, placeholder codes |

## Realism rules
- Parents drive children (`by:`); independent random columns profile as noise.
- The outcome drives behaviour columns (`by: <target>`); causes go in `effects`/`slopes`.
- Compute totals and mappings with `derived`; chain durations with `plus` and `offset_from`.
- `lognormal` for durations and amounts, `poisson` for counts, `beta` for scores, `gamma` for tenure.
- Rates between groups should differ visibly, not perfectly (2% to 20%, not 0% to 100%).
- Rare outcomes need rows: positives ≈ rows × rate, aim for at least 100. Use 1,000+ rows to exercise a profiler.
- Seed one idea per issue. Structural nulls (`null_where`), random nulls, and a source that stops sending after a date (`nulls` with `where`) are different problems.
- Tag PII-shaped columns `tags: [pii]`; never mix synthetic rows into real data.
