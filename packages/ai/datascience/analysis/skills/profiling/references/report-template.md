# Report Template

Write the report in this order. Each section holds one kind of information; point to other sections by ID (`F1`, `H1`, `A1`, `E1`, `R1`) instead of repeating them. Save to a file only if the user asks; otherwise present it in the reply.

Keep these four apart, always:
- **Hypothesis** — an unverified explanation, plus the check that would confirm or refute it.
- **Assumption** — something treated as true so the work can proceed, without verification.
- **Evidence** — an observed fact from the data, with its count and denominator.
- **Risk** — what goes wrong if a hypothesis or assumption is false, or a finding is left unresolved.

```markdown
# Dataset Profile: <name>

## 1. Overview
- **Dataset:** <path / table / DataFrame>
  - Shape: <n rows × m columns>, <memory>
  - Period or scope: <date range, entities covered>
- **Scope of analysis:**
  - Goal: <stated purpose, or "none stated; inferred">
  - Coverage: <full data | sample of N rows, seed S>
- **Verdict:** <1-2 sentences: fit for the goal or not>
  - Fit for: <top candidate problem>
  - Top blockers: <F-IDs, one line each>

## 2. Business context
### 2.1 Classification
- **Data type:** <e.g. event log> (confidence)
- **Domain:** <e.g. subscription SaaS> (confidence)
- **Context:** <confirmed by user | inferred>

### 2.2 Candidate problems
| Rank | Problem | Type | Likelihood |
|---|---|---|---|

### 2.3 Candidate details
- **<Problem 1>**
  - Supporting evidence: <columns and values>
  - Blockers: <missing requirements>

## 3. Schema
<One small table per semantic type that exists. Omit empty types.>

### 3.1 Identifiers & keys
| Column | Dtype | Null % | Distinct | Note |
|---|---|---|---|---|

### 3.2 Categorical
### 3.3 Numeric & duration
### 3.4 Datetime
### 3.5 Text & sensitive
- **No issues:** <healthy columns, listed on one line>

## 4. Findings
### 4.1 Summary
| Severity | Count |
|---|---|

### 4.2 Critical
| ID | Issue | Columns | Evidence |
|---|---|---|---|
| F1 | <issue> | <columns> | <count of denominator (pct)> |

**Recommendations**
- F1: <action>

<Repeat for 4.3 High, 4.4 Medium, 4.5 Low, 4.6 Info. Omit severities with no findings. Critical → Info.>

## 5. Column details
<Only columns worth discussing.>

### <column>
- <distribution or notable value>
- <outlier or pattern>

## 6. Relationships
### 6.1 Redundant pairs
| Column A | Column B | Relationship |
|---|---|---|

### 6.2 Target relationships
| Feature | Relationship to target | Strength |
|---|---|---|

### 6.3 Leakage & post-outcome fields
- <column>: <why it is unavailable at prediction time>

### 6.4 Constraint violations
- <rule> — <count of denominator>

## 7. Hypotheses
- **H1:** <claim, with no data in it>
  - Check: <what would confirm or refute it>

## 8. Assumptions
- **A1:** <taken as true>
  - Basis: <why it is reasonable>
  - If wrong: <what changes>

## 9. Evidence
- **E1:** <observed fact with count and denominator>
  - Bears on: H1 | A1
  - Direction: supports | contradicts
  - Strength: strong | moderate | weak

## 10. Risks
- **R1:** <what could go wrong>
  - Tied to: <H/A/F IDs>
  - Impact: <effect on the objective>
  - Mitigation: <action>

## 11. Recommended next steps
### Fix now
1. <action> (F-IDs)

### Verify
1. <check> (H-IDs)

### Build
1. <downstream work>

## 12. Limits
- **Coverage:** <sampling>
- **Tooling:** <library and versions>
- **Not run:** <checks skipped>
- **Sensitive columns:** <names only; values withheld>
```

## Style notes
- One idea per bullet. Use sub-bullets for detail instead of semicolons or "and".
- Tables have at most 5 columns and one fact per cell. Once a table passes about 8 rows, or mixes kinds of rows, split it by type or severity. Explanations go in bullets under the table, not in cells.
- Counts carry denominators: "1,204 of 48,310 rows (2.5%)".
- If findings overlap, say so: "F4: 23 rows, 8 of them also counted in F3".
- Quote example values only for non-sensitive columns; mask the rest.
- Charts are optional. Use one only when a shape (bimodal, long tail, gap in time) is hard to convey in numbers; follow the user's existing plotting library.
- Short is better: if no issue was found in an area, say so in one line.
