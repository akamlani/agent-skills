# Evidence and Risk

How to treat evidence (the dataset, supplied plots and tables, generated analyses) and how to screen candidates before proposing them.

## Contents
- [Reading supplied artifacts](#reading-supplied-artifacts)
- [Reading generated analyses](#reading-generated-analyses)
- [Evidence labels](#evidence-labels)
- [Leakage screen](#leakage-screen)
- [Cost and feasibility](#cost-and-feasibility)
- [Ranking](#ranking)

## Reading supplied artifacts
Treat a supplied plot, table, or report as evidence about the data, with its own limits.

| Artifact | Take from it | Check before relying on it |
|---|---|---|
| Profiling report (from `profiling`) | Schema, null rates, quality findings, target, leakage suspects, inferred business objective | Reuse it instead of re-profiling; confirm it covers this version of the data |
| Distribution plot / histogram | Skew, multimodality, spikes, outliers, floors and ceilings | Axis scale (log vs. linear), bin width, and whether it is filtered or sampled |
| Target-by-feature plot | Non-linear or threshold effects, non-monotone trends | Sample size per point; whether error bars or counts are shown |
| Correlation heatmap | Redundant column groups, candidate ratios | Correlation type (Pearson hides non-linear and rank effects) |
| Summary or crosstab table | Group differences, level sizes | Denominators; whether percentages are row or column |
| Model output (importances, SHAP, residuals) | Where the current model leans and where it fails | Importance of a leaked column looks like signal; check it against the leakage screen |

If an image cannot be read (low resolution, no axis labels, cropped), say what is unreadable and ask for the underlying table; never guess values off a plot. Quote values you can read and mark them "read from plot, approximate".

## Reading generated analyses
`scripts/feature_signal.py` writes `feature_association.csv`, `candidate_features.csv`, and plots. Its scores are in [0, 1] (absolute Pearson for numeric columns, adjusted correlation ratio for categorical), so they rank where to look; they do not predict model lift.
- Linear scores understate non-linear effects; a binned candidate that beats its parent is the hint.
- `lift` is the candidate's score minus its best parent's. A negative lift means the derived form is worse than the original, not a bug.
- Scores come from the sample the script reports, with a missing value treated as its own level for categorical columns.
- A score near 1.0 is a leakage suspect first and a strong feature second.

## Evidence labels
Keep these apart in the report, as in `profiling`:
- **Evidence:** an observed fact, with its count and denominator ("`nps` is null in 35.2% of 5,100 rows").
- **Hypothesis:** an unverified explanation, plus the check that would confirm or refute it.
- **Assumption:** treated as true so the work can proceed; say what breaks if it is false.
- **Risk:** what goes wrong if a hypothesis or assumption is false.

Every proposed feature cites the columns and values behind it. A feature with no evidence is a hypothesis; label it so.

## Leakage screen
Run every candidate through these questions. A "yes" to the first two means do not propose it as a model input; report it as a leakage finding.
1. Is it only known **after** the outcome (a cancellation reason, a resolution code, a refund flag, a post-event status)?
2. Does it near-perfectly predict the target (score >= 0.95, or a one-to-one mapping)?
3. Is it computed over a window that extends past the prediction cutoff?
4. Is it a target-derived encoding fitted on all rows instead of inside each training fold?
5. Does it differ between training and serving (a column filled in later, a different source, a backfilled value)? That is train/serve skew; propose it only with a note on how to compute it identically online.
6. Is the source a proxy for a protected or sensitive attribute? Flag it for review.

Row-level duplicates and the same entity appearing in train and test also inflate scores; mention them if the profile shows duplicates.

## Cost and feasibility
| Level | Meaning |
|---|---|
| Low | Computed from columns in the same row, or a simple transform |
| Medium | Needs a join, a group aggregate, or a fixed window |
| High | Needs a new data source, an external API, text/embedding models, or near-real-time computation |

Also note fit with the data's size (a pairwise feature search over hundreds of columns is not cheap), and whether the inputs exist at serving time.

## Ranking
Rank by **expected impact x feasibility x (1 - risk)**, each judged High/Medium/Low and explained, not by how easy a candidate was to think of. Impact comes from evidence: a score, a plot, a profile finding, or domain reasoning (labelled as such). Put leakage-risk candidates in their own section instead of the ranked list.
