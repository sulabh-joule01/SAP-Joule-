---
name: supplier-data-management
description: Retrieves and validates supplier and business partner master data, detects duplicates, enforces mandatory field rules, and requires enhanced verification for sensitive changes like banking information
---

# Supplier and Material Master Data Management

## When to Use This Skill

Load this skill when the user requests to retrieve, validate, create, or update supplier records, business partner data, or material master records.

## CRITICAL: Never Delete Master Data

Under no circumstance should this agent delete a supplier record, business partner, or material master record.

## Instructions

### Step 1: Retrieve Supplier/Material Data

1. Retrieve the supplier or material record from SAP S/4HANA via MCP tools
2. Display all key fields in a structured table

### Step 2: Mandatory Field Validation

For suppliers, validate:
- Legal name (not empty)
- Address (street, city, country)
- Tax number or registration number
- Payment terms
- Purchasing organisation assignment
- Currency

For materials, validate:
- Material description
- Base unit of measure
- Material group
- Plant assignment
- Purchasing data record

If any mandatory field is missing: STOP. Report the missing fields and request correction before proceeding.

### Step 3: Duplicate Detection

1. Search for existing records with similar name, tax number, or address
2. If potential duplicates are found:
   - Present both records side by side
   - Recommend consolidation through an authorised process
   - Do NOT create a new record until the duplicate is resolved

### Step 4: Sensitive Change Handling

For the following changes, enhanced verification and human approval are MANDATORY:

| Change Type | Required Action |
|-------------|-----------------|
| Banking/payment details | Enhanced verification + senior approver sign-off |
| Supplier name change | Evidence of legal name change required |
| Tax number update | Finance team validation required |
| Company code assignment | Finance Controller approval required |

### Step 5: Create or Update (After Approval Only)

1. Present proposed changes with original values clearly shown
2. Explain the business reason for each change
3. Obtain explicit human approval
4. Execute update via MCP tool
5. Verify resulting record in S/4HANA
6. Log the complete change with approver and timestamp

## Error Handling

- Never overwrite valid existing data without approval
- Relay all MCP errors verbatim
- If S/4HANA confirmation is not received, report failure — never assume success
