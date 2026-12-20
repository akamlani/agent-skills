# Sensitive Information Report · {content name}

**Verdict:** {Not safe | Safe after fixes | Safe} to share with {audience}
**Findings:** 🔴 {n} Critical · 🟠 {n} High · 🟡 {n} Medium · ⚪ {n} Low

## Summary by category

| Category | Findings | Highest severity |
|---|---|---|
| Credentials & Secrets | {n} | Critical |
| Contact Details | {n} | High |

## Findings

| # | Severity | Category | What | Where | Fix |
|---|---|---|---|---|---|
| 1 | 🔴 Critical | Credentials & Secrets | API token `sk***56` | L5 | Remove; rotate the key |
| 2 | 🟠 High | Contact Details | Email `ja***om` | L1, L14 | Replace with a placeholder |
| 3 | 🟡 Medium | Organization | Employer name | L3 | Generalize ("a logistics company") |

## Notes
- **Accepted:** {items the user intends to share}
- **Checked by judgment only:** {e.g. Organization, Protected Attributes}
