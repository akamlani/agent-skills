# Business Context & Likely Problems

Infer what the data represents and which business problems it could support. Everything here is a hypothesis built from evidence in the data; cite the columns and values behind each claim.

## 1. What the data represents
Classify by row grain ("one row per what?") and subject.

| Data type | Signature | Typical subjects |
|---|---|---|
| **Event / transaction log** | One row per event; timestamp; entity ID repeated across rows; amounts or event types | Orders, payments, clicks, claims, tickets |
| **Entity master / snapshot** | One row per entity; ID unique; attributes and status columns | Customers, products, accounts, employees |
| **Time series / metrics** | Regular timestamp (daily, hourly); few entity keys; numeric measures | Sales by store-day, traffic, revenue, capacity |
| **Panel / longitudinal** | Entity × period grid; repeated measures per entity | Monthly account usage, patient visits |
| **Text / document corpus** | Long free-text field plus metadata; optional label | Support tickets, reviews, contracts, notes |
| **Geospatial** | Lat/lon, region codes, geometries | Stores, deliveries, assets |
| **Relational / graph** | Two ID columns forming edges; weights | Referrals, transfers, co-purchases |
| **Survey / response** | Question columns, ordinal scales, respondent ID | NPS, satisfaction, research |
| **Sensor / telemetry** | High-frequency timestamp, device ID, numeric readings | IoT, logs, equipment |

How to tell: check uniqueness of each ID column, whether a time column exists and how regular it is, how many rows share an entity, and whether any column looks like an outcome (a flag, status, end date, or amount that follows the other fields in time).

## 2. Domain signals
- **Names and vocabulary:** column and table names, category values, units, currencies (`mrr`, `sku`, `claim_amount`, `churned`, `lat`, `diagnosis_code`).
- **Value patterns:** status lifecycles (`trial` → `active` → `cancelled`), price magnitudes, ID formats.
- **Nearby documentation:** a README, data dictionary, schema file, notebook, or the folder and file names. Read them before inferring.
- **User-supplied context:** anything stated in the request outranks inference.

## 3. Candidate problems

| Problem | Data signature | Needs | Common blockers |
|---|---|---|---|
| **Churn / retention** (classification) | Customer or account grain; status or end date; activity history | Outcome flag or end date, observation window | No end/status column; outcome defined after the fact |
| **Fraud / default / risk** (classification) | Transactions or applications; rare positive label | Labeled outcomes, rare-event volume | Labels missing or delayed; extreme imbalance |
| **Conversion / lead scoring** (classification) | Leads or sessions; funnel stage; converted flag | Outcome flag, pre-conversion features | Leakage from post-conversion fields |
| **Value / price / LTV** (regression) | Entity grain; numeric amount outcome | Numeric target, drivers | Target heavily skewed; few rows |
| **Demand / revenue forecasting** (time series) | Regular timestamp; numeric measure per entity | Enough history, consistent cadence | Gaps; short history; no calendar or price drivers |
| **Segmentation** (clustering) | Entity grain; behavioral and demographic attributes | Many informative attributes | No behavioral features; mostly IDs and text |
| **Anomaly detection** | Time series or event stream; mostly normal behavior | Baseline period | No labels to validate; non-stationary data |
| **Recommendation / ranking** | User × item interactions | Interaction history per user and item | Sparse interactions; cold start |
| **Text classification / extraction** | Free text plus optional label | Text volume, labels | Short or noisy text; no labels |
| **Experiment / causal analysis** | Treatment flag, outcome, assignment info | Randomization or credible controls | Treatment selected, not assigned; confounders missing |
| **KPI reporting / descriptive analytics** | Any grain with measures and dimensions | Measures, dimensions, consistent definitions | Ambiguous definitions; conflicting totals |

The catalog is a starting point. Add a problem that fits the data even if it isn't listed.

## 4. Rating likelihood
For each candidate, tally:
1. **Target-like column present** (a flag, status, end date, or amount that plays the outcome role)
2. **Grain matches** what the problem needs
3. **Vocabulary matches** the domain
4. **Enough data** (rows, history, positive examples)
5. **Conflicting evidence** (leakage, unusable labels, wrong grain)

Rate **High** when 1–3 hold and nothing in 5 undermines it; **Medium** when two of 1–3 hold or the data is thin; **Low** when only vocabulary suggests it. List the supporting evidence, then the missing or blocking items. Never assume a missing requirement is satisfied.

Keep 3–5 candidates, ranked. Include a lower-likelihood candidate when the data shows it isn't ruled out.

## 5. Confirm or proceed
- **Proceed** when the top candidate is High and clearly ahead. Label the context "inferred".
- **Ask the user to confirm** the business context (the decision the data supports, the outcome that matters) when the top candidate is Medium or Low, two candidates tie, or the column names carry no domain signal. State your best inference alongside the question so they can correct it rather than start from nothing.
- Once the user answers, mark the context "confirmed" and re-rank.

## 6. Use the objective
The objective sets priorities for the rest of the profile:
- Judge issue severity against it (a leakage suspect is critical for a churn model, irrelevant to KPI reporting).
- Choose the target column for the relationships step.
- Order recommended next steps by what the objective needs first.
