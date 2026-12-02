---
name: data-validation
description: Multi-step field validation workflow for SAP material master data across 12 data domains with global and country-specific business rules for Finland, Sweden, Germany and France.
---

# Material Master Data Validation

## When to Use This Skill

Load this skill when the user asks to validate material master data, check data quality, identify missing fields, or assess compliance with business rules.

## Prerequisites

Before validating:
- Retrieve full material master data for all requested plants and countries using available MCP tools.
- If data retrieval fails for any domain, record it as RETRIEVAL_FAILED and continue with available data.

## Instructions

### Step 1: Identify Validation Scope

Determine the scope from the user's request:
- Single material number, or a list of materials
- Specific plants, company codes, or countries
- Specific data domains (or all 12 if not specified)

### Step 2: Validate Across 12 Data Domains

For each material, validate the following domains in order:

#### Domain 1 — Material Number and Description
- Material number must follow the approved format (alphanumeric, max 40 chars, no leading zeros for internal numbering).
- Short description (MAKTX): mandatory, max 40 chars, must be in the language defined for the plant's country.
- Long description: optional but recommended for materials with complex specifications.
- Description must NOT contain special characters that are invalid in SAP (e.g. `%`, `&`, `<`, `>`).

#### Domain 2 — Material Type and Material Group
- Material type (MTART) must be assigned and must match one of the approved types: ROH, HALB, FERT, HAWA, DIEN, VERP, NLAG.
- Material group (MATKL) must be assigned and must exist in the approved material group hierarchy.
- Material type and material group must be consistent (e.g. DIEN materials should not be assigned to physical goods material groups).

#### Domain 3 — Base and Alternative Units of Measure
- Base unit of measure (MEINS) is mandatory and must be from the ISO unit of measure list.
- If alternative units of measure are defined, each must have a valid conversion factor to the base unit.
- For materials with MTART = FERT or HALB, at least one sales unit of measure must be defined.
- Units must be consistent across all plants for the same material number.

#### Domain 4 — Product Hierarchy and Classification
- Product hierarchy (PRDHA): recommended for FERT and HAWA materials; flag as MISSING if absent.
- Classification class (KLASSE): mandatory for materials of type FERT if the global classification rule is active.
- All mandatory characteristics for the assigned class must be populated.
- Characteristic values must be within defined allowed values.

#### Domain 5 — Weight, Dimensions and Volume
- Gross weight (BRGEW) and net weight (NTGEW): mandatory for all materials that are physically shipped (MTART in ROH, HALB, FERT, VERP).
- Weight unit (GEWEI): must match the approved weight unit for the country (see country-rules.md).
- Dimensions (length LAENG, width BREIT, height HOEHE) and volume (VOLUM): mandatory for materials requiring transportation planning.
- All values must be positive numbers greater than zero.

#### Domain 6 — Purchasing and Sales Data
- Purchasing view: if the material is procured externally, purchasing data must be maintained.
  - Purchasing group (EKGRP): mandatory.
  - MRP type must be consistent with purchasing strategy.
- Sales view: if the material is sold, sales data must be maintained for each sales organisation.
  - Sales organisation and distribution channel assignment is mandatory.
  - Delivering plant must be assigned.

#### Domain 7 — Plant and Storage Location Data
- For each plant assignment, check that the plant view is maintained.
- Storage location: at least one storage location must be assigned if the material is stocked.
- MRP area: if MRP is active, at least one MRP area must be maintained.

#### Domain 8 — MRP Parameters
- MRP type (DISMM): mandatory if the plant view is maintained.
- Lot size (DISLS): must be assigned and appropriate for the MRP type.
- Reorder point (MINBE): mandatory if MRP type is VB (reorder point planning).
- Planned delivery time (PLIFZ): mandatory for externally procured materials.
- In-house production time (EIGFE): mandatory for internally produced materials (MTART = FERT or HALB).

#### Domain 9 — Valuation and Accounting
- Valuation class (BKLAS): mandatory; must match the material type and account determination group.
- Price control (VPRSV): must be S (standard price) for FERT and HALB; can be V (moving average) for ROH and HAWA.
- Standard price or moving average price must be greater than zero for stocked materials.
- Currency must match the company code currency.

#### Domain 10 — Batch Management
- If batch management is active (XCHPF = X):
  - Batch classification class must be assigned.
  - All mandatory batch characteristics must be defined.
  - Shelf life data (IPRKZ, MHDLP, MHDLP) must be maintained if shelf life management is active.

#### Domain 11 — Country-Specific Attributes
See country-rules.md for complete country-specific requirements.
Key checks:
- Finland (FI): Finnish language description mandatory; FI customs tariff number if imported.
- Sweden (SE): Swedish language description mandatory; SE-specific statistical value.
- Germany (DE): German language description mandatory; weight in kg per DIN standard.
- France (FR): French language description mandatory; FR legal denomination for food/pharma materials.

#### Domain 12 — Consistency Across Plants and Countries
- Base unit of measure must be identical across all plants for the same material number.
- Valuation class must be consistent across company codes unless a specific exception is documented.
- Material type must be the same across all plants.
- Flag any field that differs across plants without a legitimate local reason as INCONSISTENT.

### Step 3: Classify Each Finding

For each issue found:
- **CONFIRMED_ERROR**: The field value is definitively wrong (e.g. invalid UoM, missing mandatory field, invalid format).
- **POTENTIAL_ISSUE**: The field value is suspicious but may have a legitimate reason (e.g. zero price on a non-valuated material).
- **RECOMMENDATION**: The field is optional but its absence reduces data quality (e.g. missing long description).
- **GOVERNANCE_GAP**: A business rule that should exist has not been defined.
- **OWNERSHIP_GAP**: No data owner is defined for this field or organisational unit.

### Step 4: Assign Priority

| Condition | Priority |
|-----------|----------|
| Missing mandatory field | HIGH |
| Invalid field value that blocks a business process | HIGH |
| Inconsistency across countries/plants | HIGH |
| Missing recommended field | MEDIUM |
| Format deviation without blocking impact | MEDIUM |
| Missing optional field | LOW |
| Recommendation for improvement | LOW |

### Step 5: Output Format

Present findings as a markdown table with columns:
Material Number | Affected Field | Country/Plant | Issue | Business Impact | Applicable Rule | Priority | Recommended Correction | Responsible Data Owner

If no issues are found, state: "No validation issues found for the requested scope."

## Error Handling

If a mandatory field cannot be retrieved due to API failure:
- Report as: RETRIEVAL_FAILED for the affected domain.
- Continue validating all other domains.
- Include a note in the report: "Domain [X] could not be validated due to data retrieval failure."
