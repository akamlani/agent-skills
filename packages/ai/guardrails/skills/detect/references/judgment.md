# Judgment Guide

## Four tests

Something is sensitive if it passes any of these, whether or not a pattern matched it:

1. **Identifies**: points to a specific person, alone or combined with other details.
2. **Grants access**: lets someone log in, call an API, or reach a system.
3. **Confidential**: the owner would not publish it (client names, unreleased plans, internal metrics, compensation).
4. **Protected**: reveals health, legal, financial hardship, beliefs, orientation, ethnicity, or similar.

## Severity

| Severity | Meaning | Typical examples |
|---|---|---|
| Critical | Direct harm or access if exposed | credentials, government IDs, payment cards |
| High | Directly identifies or contacts a person, or reveals a protected attribute | email, phone, address, DOB, full name with context, health |
| Medium | Identifying or confidential in context | profile URLs, employer/client names, internal hosts, salary |
| Low | Minor alone; matters mainly in combination | handles, generic URLs, city |

## Audience adjustment

- **Public**: use the defaults.
- **Employer or client**: lower the user's own contact details to Low or accepted; keep third-party data at default.
- **LLM or vendor**: keep credentials and third-party PII at default; organization names stay Medium.
- **Internal team**: lower Organization and Systems one level; credentials stay Critical.

## Combination risk

Report as its own row (category `COMBINATION`) when several Low or Medium details together narrow to one person or one confidential fact. Name the details that combine, not their values.
