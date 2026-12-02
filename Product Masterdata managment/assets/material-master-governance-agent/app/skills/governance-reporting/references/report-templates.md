# Report Templates

## Template 1: Exception Report Header

```
MATERIAL MASTER DATA QUALITY EXCEPTION REPORT
==============================================
Scope:          [Materials/Plants/Countries assessed]
Assessment Date: [Date]
Total Materials Assessed: [n]
Total Issues Found: [n] (HIGH: [n] | MEDIUM: [n] | LOW: [n])
Governance Gaps: [n]
Ownership Gaps: [n]
Overall Quality Score: [0-100] — Risk Level: [HIGH/MEDIUM/LOW]
```

## Template 2: Quality Score Summary Table

```markdown
| Material Number | Completeness | Accuracy | Consistency | Validity | Uniqueness | Timeliness | Composite | Risk |
|-----------------|-------------|----------|-------------|----------|------------|------------|-----------|------|
| [MATNR] | [0-100] | [0-100] | [0-100] | [0-100] | [0-100] | [0-100] | [0-100] | HIGH/MED/LOW |
```

## Template 3: Exception Table

```markdown
| Material Number | Affected Field | Country/Plant | Issue Type | Business Impact | Applicable Rule | Priority | Recommended Correction | Responsible Data Owner |
|----------------|---------------|--------------|-----------|----------------|----------------|----------|----------------------|----------------------|
| [MATNR] | [Field] | [CC/Plant] | CONFIRMED_ERROR | [Impact] | [Rule] | HIGH | [Action] | [Owner Role] |
```

## Template 4: Duplicate Candidates Table

```markdown
| Material 1 | Material 2 | Matching Criteria | Confidence | Recommended Action |
|-----------|-----------|------------------|------------|-------------------|
| [MATNR1] | [MATNR2] | EAN/UPC exact match | HIGH | Investigate and merge if confirmed duplicate |
```

## Template 5: Cross-Country Inconsistency Matrix

```markdown
| Field | FI Value | SE Value | DE Value | FR Value | Expected Alignment | Inconsistency Type |
|-------|---------|---------|---------|---------|-------------------|-------------------|
| Base UoM (MEINS) | KG | KG | EA | KG | Same across all countries | DATA_ERROR |
| Short Description | [FI text] | [SE text] | [DE text] | [FR text] | Local language — legitimate | LEGITIMATE_LOCAL |
```

## Template 6: Approval Audit Trail

```markdown
| Request ID | Material | Change Type | Prepared | Approver | Approved | Status | SAP Ref | Notes |
|-----------|---------|------------|---------|---------|---------|--------|---------|-------|
| [ID] | [MATNR] | CREATE/UPDATE | [Date] | [Role] | [Date] | EXECUTED | [Doc No] | — |
```

## Template 7: Synchronisation Status Report

```markdown
| Material | Change Type | Executed | System | Status | Error | Timestamp |
|---------|------------|---------|--------|--------|-------|-----------|
| [MATNR] | CREATE | [Date] | SAP EWM | SYNC_SUCCESS | — | [Time] |
| [MATNR] | CREATE | [Date] | SAP TM | SYNC_FAILED | [Error msg] | [Time] |
```

## Template 8: Governance Gap Analysis

```markdown
GOVERNANCE GAP ANALYSIS
========================
| Gap Type | Description | Affected Field/Process | Priority | Recommended Action | Owner |
|----------|-------------|----------------------|----------|-------------------|-------|
| Missing Business Rule | No rule defines the naming convention for DIEN materials | MAKTX for DIEN | HIGH | Define and document naming convention | Master Data Governance Office |
| Missing Data Owner | No owner defined for Quality Info Records in Plant 1000 | Quality View | MEDIUM | Assign quality data owner for Plant 1000 | Quality Manager |
```
