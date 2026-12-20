<!--
Skeleton of the feature proposal report. Copy it to the output path, replace every [field], and delete sections that do not apply (for example 5 when nothing was generated, 6 when no leakage was found). Delete this comment in the copy.
-->
# Feature Proposals: [dataset name]

## 1. Overview
- **Dataset:** [path / table / DataFrame], [n rows x m columns], [raw | transformed]
- **Coverage:** [full data | sample of N rows, seed S]
- **Goal and target:** [task type, target column, prediction time / cutoff, or "none stated; inferred"]
- **Evidence used:** [dataset only | plus supplied plots/tables/profiling report | plus generated analyses]
- **Verdict:** [1-2 sentences: the strongest opportunities, and the main caution]

## 2. Proposed features
Ranked by impact x feasibility x (1 - risk). Detail for each is in section 3.

| Rank | ID | Feature | Type | Impact | Cost | Leakage risk |
|---|---|---|---|---|---|---|
| 1 | P1 | [expression, e.g. `tickets_90d / seats`] | [ratio] | [High] | [Low] | [Low] |

## 3. Feature details
### P1: [name]
- **Definition:** [exact expression or steps, with grouping key and window if any]
- **Source columns:** [columns]
- **Why it should help:** [the signal it captures]
- **Evidence:** [observed fact with count and denominator, or "hypothesis" with the check]
- **Risk:** [leakage / skew / cost / sensitivity, or "none identified"]
- **How to test:** [the comparison that would confirm the lift, e.g. baseline vs. baseline + P1 on a time-based split]

## 4. Leakage and exclusions
| ID | Column or feature | Why excluded or flagged | Evidence |
|---|---|---|---|
| L1 | [column] | [only known after the outcome; score 1.00] | [count / score] |

## 5. Supporting analyses
- **Supplied:** [each plot or table, and what was read from it]
- **Generated:** [command run, files written, sample used]
- **Key results:** [short table or the two or three numbers that drove the ranking]

## 6. Assumptions and limits
- **Assumptions:** [treated as true, and what breaks if false]
- **Limits:** [sample vs. full data, library versions, anything not run, scores are rankings not proof of lift]

## 7. Next steps
- [Test P1-P3 on a time-based split]
- [Offer to implement the top N as code, on request]
