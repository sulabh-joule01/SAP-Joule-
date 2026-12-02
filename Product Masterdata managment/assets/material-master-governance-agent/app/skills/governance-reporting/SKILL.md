---
name: governance-reporting
description: Structured report generation workflow for material master data quality exception reports, governance gap analysis, cross-country comparison tables, quality scoring summaries and synchronisation status reports.
---

# Governance Reporting Workflow

## When to Use This Skill

Load this skill when the user asks for:
- A data quality report or score
- An exception report or list of data issues
- A governance gap analysis
- A cross-country or cross-plant comparison
- A pending approvals status report
- A synchronisation status report

## Report Types

### Report 1: Data Quality Exception Report

Use the exception report template from `references/report-templates.md`.

Structure:
1. **Summary header**: scope (materials/plants/countries assessed), assessment date, total issues found, risk distribution.
2. **Quality Score Summary**: composite score and per-dimension scores per material/plant/country.
3. **Exception Table**: one row per finding.
4. **Governance Gaps**: issues where no business rule exists.
5. **Recommended Actions**: top 5 prioritised corrective actions.

Exception table columns:
Material Number | Affected Field | Country/Plant | Issue Type | Business Impact | Applicable Rule | Priority | Recommended Correction | Responsible Data Owner

Issue classification:
- CONFIRMED_ERROR — definitive error
- POTENTIAL_ISSUE — suspicious but may have a reason
- RECOMMENDATION — improvement opportunity
- GOVERNANCE_GAP — missing business rule
- OWNERSHIP_GAP — missing data owner

### Report 2: Data Quality Score Summary

Columns: Material Number | Completeness | Accuracy | Consistency | Validity | Uniqueness | Timeliness | Composite Score | Risk Level

Scoring methodology (explain to user):
- Each dimension scored 0–100 based on the number of issues found vs total fields checked.
- Composite score = weighted average (equal weight per dimension by default: ~16.7% each).
- Risk: HIGH = composite < 60, MEDIUM = 60–79, LOW = 80–100.

### Report 3: Duplicate Candidates Report

Columns: Material 1 | Material 2 | Matching Criteria | Confidence | Recommended Action

Confidence levels:
- HIGH: EAN/UPC exact match OR >95% description similarity + same material group
- MEDIUM: 85–95% description similarity OR same weight/dimension profile + same UoM
- LOW: Partial description overlap — investigate manually

### Report 4: Cross-Country Inconsistency Matrix

For a given material number, show field values across countries:

Columns: Field | FI Value | SE Value | DE Value | FR Value | Expected Alignment | Inconsistency Type

Inconsistency types:
- LEGITIMATE_LOCAL — expected local variation (e.g. language descriptions)
- DATA_ERROR — unexpected difference (e.g. different base UoM)
- GOVERNANCE_GAP — no rule defines the expected alignment

### Report 5: Approval Audit Trail

Columns: Request ID | Material | Change Type | Prepared Date | Approver | Approval Date | Execution Status | SAP Confirmation | Notes

Statuses: PENDING_APPROVAL | APPROVED | REJECTED | EXECUTED | EXECUTION_FAILED | SYNC_FAILED

### Report 6: Synchronisation Status Report

Columns: Material Number | Change Type | Execution Date | System | Sync Status | Error Message | Timestamp

## Output Rules

1. Always use markdown tables for structured data.
2. Always include a summary header above each table.
3. Use bold for HIGH priority items in exception tables.
4. If a field is unknown or unconfirmed, use "—" rather than inventing a value.
5. If a data owner is not defined, state "OWNERSHIP_GAP — not defined".
6. If a business rule is not defined, state "GOVERNANCE_GAP — rule not documented".
7. At the end of each report, include a "Next Steps" section with prioritised recommendations.
