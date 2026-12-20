# Spec Format

YAML or JSON. Column order is free; the generator resolves dependencies and keeps your declared order.

## Top level
| Key | Meaning |
|---|---|
| `name`, `seed`, `rows` | Dataset name (also the CSV name), integer seed, row count (`--seed`/`--rows` override; ignored in grid mode) |
| `time` | Optional time block |
| `target` | Optional binary outcome |
| `columns` | Column list |
| `issues` | Optional issue list |

## `time`
- **Events:** `column`, `start`, `end`, optional `weekday_weights` (7, Mon..Sun), `hour_weights` (24), `spikes: {count, multiplier}`, `sorted` (default true).
- **Grid** (`mode: grid`): one row per day × entities. Adds `entities: [{column, count, prefix, width}]`.
- The time column is added first; declare `{name, kind: time|grid}` to place it.

## `target`
```yaml
target: {column: churned, kind: binary, rate: 0.14,
         effects: {plan: {starter: 0.6, enterprise: -0.9}},   # logit shift by category
         slopes: {tenure_months: -0.7}}                        # per standard deviation
```
Declare `{name: churned, kind: target}` in `columns`. Make other columns follow the outcome with `by: churned`. Other outcome types are ordinary `category`/`numeric` columns.

## Columns
Any column: `name`, `kind`, `tags` (e.g. `[pii]`), `null_where` (pandas expr), `null_rate`, `needs`. `by: <col>` keys lookups by the parent value as a string (`"0"`, `"True"`, `starter`).

| Kind | Keys |
|---|---|
| `id` | `prefix`, `start`, `width` |
| `category` | `values`, `weights`; with `by`: `values_by`, `weights_by` |
| `numeric` | `dist`, `params`; with `by`: `params_by`; `plus` (add another column), `clip`, `round`, `seasonality: {column, weekday[7], trend_per_day}` |
| `boolean` | `p`; with `by`: `p_by` |
| `datetime` | `start`/`end`, or `offset_from` + `offset_minutes`, or `anchor` + `minus_days` + `unit_days`; `floor` |
| `email` | `users`, `domains` |
| `ip` | `cidr` (default `10.0.0.0/8`) |
| `formatted` | `fmt: "AST-{:04d}"`, `max` |
| `text` | `templates`, `fill_rate` |
| `derived` | `expr` (pandas eval) or `source` + `map` |
| `time`, `grid`, `target` | placement of the time block and outcome |

Dists: `normal` (mean, sd), `lognormal` (mean, sigma), `beta` (a, b), `uniform` (low, high), `exponential` (scale), `gamma` (shape, scale), `poisson` (lam), `integer` (low, high). Poisson, integer, and `round: 0` give integer columns.

## `issues`
Row choice: `count` or `rate`, optional `where` (pandas expr). Order: column-adding, then cell issues as listed, then row-adding.

| Type | Keys |
|---|---|
| `nulls` | `column`, `also` |
| `placeholders` | `column`, `values` |
| `sentinels` | `column`, `values`, `count` (per value) |
| `outliers` | `column`, `factor: [lo, hi]` |
| `label_variants` | `column`, `transforms` (spelling only; value kept) |
| `future_dates` | `column`, `after`, `span_days` |
| `order_violation` | `later`, `earlier`, `count` |
| `leakage_column` | `name`, `source`, `choices` |
| `constant_column` | `name`, `value` |
| `conflicting_keys` | `key`, `change_columns`, `count` |
| `duplicates` | none |

## Minimal spec
```yaml
name: orders
seed: 1
rows: 2000
columns:
  - {name: order_id, kind: id, prefix: "ORD-", start: 1000}
  - {name: channel, kind: category, values: [web, store, phone], weights: [0.6, 0.3, 0.1]}
  - {name: amount, kind: numeric, dist: lognormal, params: {mean: 3.5, sigma: 0.6}, round: 2}
```
