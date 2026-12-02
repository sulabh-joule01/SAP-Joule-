---
name: purchase-requisition-management
description: Multi-step workflow for creating, validating, and routing purchase requisitions in SAP S/4HANA with approval threshold enforcement and duplicate detection
---

# Purchase Requisition Management

## When to Use This Skill

Load this skill when the user requests to create, view, update, or validate a purchase requisition, or when processing PR-related tasks requiring approval routing.

## Prerequisites

Before starting:
- Confirm the user has the Purchasing Agent or Procurement Manager role
- Retrieve the relevant material, plant, and purchasing organisation data

## Instructions

### Step 1: Retrieve and Validate

1. Use available MCP tools to retrieve the purchase requisition(s) from SAP S/4HANA
2. Validate all mandatory fields:
   - Material number
   - Requested quantity and unit of measure
   - Plant
   - Purchasing organisation
   - Delivery date (must be in the future)
   - Cost centre or account assignment
3. If any mandatory field is missing: STOP processing. Report the missing fields and request the user to provide them. Do NOT proceed.

### Step 2: Duplicate Detection

1. Check for existing PRs with the same material, plant, quantity, and delivery date within the last 30 days
2. If a duplicate is found: flag it for review and present both records to the user. Ask whether to proceed or cancel.

### Step 3: Approval Routing

Apply the following value-based routing rules:

| PR Value | Action |
|----------|--------|
| Below configured threshold | Auto-route to standard approval queue |
| Above configured threshold | Require additional approval level before PO creation |
| Missing pricing information | Stop and request price confirmation |

### Step 4: Create or Update (After Approval Only)

1. Present the full PR details to the user including business justification
2. Obtain explicit user approval (do NOT proceed without it)
3. Submit the PR via MCP tool
4. Verify the resulting PR document number in S/4HANA
5. Report success with the PR document number and status

## Error Handling

- If the MCP tool returns an error, relay it verbatim without suggesting workarounds
- If S/4HANA confirmation is not received, report failure — do NOT assume success
- If duplicate detection tool call fails, proceed with a warning that duplicate check was skipped
