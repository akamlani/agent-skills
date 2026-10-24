# Dictionary Format

Return YAML in this shape. Use `null` for unknown values; never omit a key.

## Dataset block
| Key | Meaning |
|---|---|
| `name` | Short identifier (file or table name) |
| `description` | 1–2 sentences: what each row is and what the data is for |
| `source` | Where it came from; `null` if unknown |
| `size` | `rows`, `columns`, optional `bytes` — measured from the data |
| `grain` | What one row represents |
| `primary_key` | Column(s) that are unique and non-null, else `null` |
| `domain` | Business area, e.g. `security operations` |

## Feature block (one per column)
| Key | Meaning |
|---|---|
| `name` | Exact column name in the data |
| `readable_name` | Human label; add only if the name is cryptic or abbreviated |
| `definition` | What it measures, grain, derivation, when null |
| `data_type` | Logical: `string`, `integer`, `float`, `boolean`, `date`, `datetime`, `category` |
| `storage_type` | Observed dtype in the file |
| `unit` | Measurement unit, `null` if none or unknown |
| `allowed_values` | List, or `null`; see the rule in SKILL.md |
| `nullable` / `null_pct` | Whether nulls occur, and the share of rows |
| `placeholder_pct` | Share of placeholders/sentinels (`N/A`, `-1`); `null` if none |
| `example_values` | 2–3 examples, masked if sensitive |
| `role` | `id`, `target`, `label`, `feature`, `timestamp`, or `other`; add `leakage` to `notes` for post-outcome fields |
| `sensitivity` | `pii`, `confidential`, or `none` |
| `confidence` | `observed`, `inferred`, or `user-provided` |
| `notes` | Caveats such as placeholders, sentinels, mixed formats |

## Example
```yaml
dataset:
  name: security_alerts
  description: One row per alert raised by a detection tool; used to triage and prioritise alerts.
  source: null
  size: {rows: 6192, columns: 22}
  grain: one alert
  primary_key: alert_id
  domain: security operations
features:
  - name: dwell_min
    readable_name: Dwell time (minutes)
    definition: Minutes between alert creation and first analyst action; null if never actioned.
    data_type: float
    storage_type: float64
    unit: minutes
    allowed_values: null
    nullable: true
    null_pct: 4.1
    example_values: [12.5, 340.0]
    role: feature
    sensitivity: none
    confidence: inferred
    notes: Unit inferred from the name suffix; confirm.
open_questions:
  - Is `dwell_min` measured to first action or to closure?
```

## Change log (improve mode only)
Add after `features`:
```yaml
changes:
  - field: severity
    change: allowed_values corrected from [low, high] to [low, medium, high, critical]
    reason: medium and critical appear in 31% of rows
```
