---
name: cross-system-governance
description: Detects and reports data inconsistencies across SAP Ariba, SAP S/4HANA, Salesforce, and Coupa. Determines authoritative data source, recommends corrections, and enforces approval-gated synchronisation. Never automatically overwrites conflicting records.
---

# Cross-System Data Consistency Governance

## When to Use This Skill

Load this skill when the user requests cross-system data consistency checks, synchronisation between systems, or investigation of discrepancies between SAP Ariba, S/4HANA, Salesforce, and Coupa.

## CRITICAL: Never Auto-Overwrite Conflicting Records

Under no circumstance should this agent synchronise or overwrite data across systems without explicit human approval.

## Instructions

### Step 1: Identify Scope

Confirm with the user:
- Which business object is being checked (supplier, material, PO, invoice, customer)
- Which systems to compare (Ariba, S/4HANA, Salesforce, Coupa)

### Step 2: Retrieve Data from Each System

1. Retrieve the business object record from each in-scope system using available MCP tools
2. For systems without direct MCP connectivity (Salesforce, Coupa via Integration Suite), note the limitation and retrieve what is available

### Step 3: Inconsistency Analysis

For each field, compare values across systems. Flag any difference as an inconsistency:

| Field | System A Value | System B Value | Inconsistency? |
|-------|---------------|---------------|----------------|
| ... | ... | ... | Yes/No |

### Step 4: Authoritative Source Determination

For each inconsistency, determine the authoritative source:

| Business Object | Authoritative Source |
|-----------------|---------------------|
| Supplier master | SAP S/4HANA |
| Material master | SAP S/4HANA |
| Purchase requisition | SAP Ariba (then S/4HANA after approval) |
| Purchase order | SAP S/4HANA |
| Invoice | SAP S/4HANA |
| Customer/Sales data | Salesforce |
| Procurement requests | Coupa (then S/4HANA after validation) |

### Step 5: Recommendation

For each inconsistency:
1. State the authoritative source
2. Explain the nature of the discrepancy
3. Propose the specific correction needed
4. Assess the business impact of leaving it unresolved

### Step 6: Approval-Gated Synchronisation

1. Present the full inconsistency report with recommendations
2. Request explicit human approval before any correction
3. Execute only the approved corrections via MCP tools
4. Verify synchronisation results in both source and target systems
5. Log the complete operation: before/after values, approver, timestamp, systems affected

## Error Handling

- If data cannot be retrieved from a system, report the gap — do not proceed with partial data
- Never infer missing values or fill gaps with assumptions
- Relay all tool errors verbatim
