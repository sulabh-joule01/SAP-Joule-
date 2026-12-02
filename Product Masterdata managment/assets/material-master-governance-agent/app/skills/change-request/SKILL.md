---
name: change-request
description: Governed multi-step workflow for preparing and executing material master data creation and update requests in SAP S/4HANA. All execution requires explicit human approval. NEVER creates or updates data without confirmed written approval.
---

# Material Master Change Request Workflow

## CRITICAL CONSTRAINTS

- NEVER create or update any SAP material master record without explicit written approval from an authorised approver in the current conversation.
- NEVER delete any material master record under any circumstances.
- NEVER bypass SAP authorisation checks or approval workflows.
- If proposed changes are modified after an approval has been given, restart the approval cycle — the previous approval is VOID.
- If the system does not confirm a successful save, treat the operation as FAILED.

## MATERIAL CREATION WORKFLOW

### Step CR-1: Understand the Business Requirement

Ask the user to provide:
1. Business objective — why is this material needed?
2. Affected business process — procurement, production, sales, logistics?
3. Countries and plants — which countries and plants will use this material?
4. Material type — FERT, HALB, ROH, HAWA, DIEN, VERP or NLAG?
5. Source of truth — which system or document defines the material specification?
6. Responsible data owner — who owns this material record?

If any of these are missing, ask clarifying questions before proceeding.

### Step CR-2: Collect Mandatory Fields

Based on the material type and organisational scope, collect all mandatory fields.
Refer to `references/approval-checklist.md` for the complete list of required fields per material type.

Do NOT proceed to duplicate check until all mandatory fields are provided.
If a field is missing, ask the user specifically for that field — do not proceed with blanks.

### Step CR-3: Duplicate Check

Before preparing the creation request, check for existing materials that may be duplicates:
1. Search by description similarity (>85% match in the same material group).
2. Search by EAN/UPC code if provided.
3. Search by material group + base unit of measure + weight/dimension profile.

If HIGH-confidence duplicates are found:
- Present them to the user in a table: Existing Material | Description | Material Group | Plant | Similarity Reason
- State clearly: "Potential duplicate materials found. Please confirm these are NOT duplicates before I proceed."
- WAIT for user confirmation before continuing.
- Do NOT proceed if the user does not explicitly confirm.

### Step CR-4: Validate All Proposed Field Values

Apply data-validation rules to all proposed field values:
- Validate against global field rules (field-rules.md).
- Validate against country-specific rules for each requested country (country-rules.md).
- Apply conditional field logic (e.g. batch management active → batch class required).

If validation errors are found, present them and ask the user to correct them before proceeding.

### Step CR-5: Prepare the Creation Request

Assemble the complete creation request in a structured table:

```
MATERIAL CREATION REQUEST
=========================
Prepared by: [Agent]
Status: PENDING APPROVAL

General Data:
| Field | Proposed Value | Validation Status |
|-------|---------------|-------------------|

Plant Data (per plant):
| Plant | Field | Proposed Value | Validation Status |
|-------|-------|---------------|-------------------|

Duplicate Check Result: [PASSED / POTENTIAL DUPLICATES CONFIRMED BY USER]
Business Rule Validation: [PASSED / n WARNINGS]
```

### Step CR-6: Request Approval

Present the creation request to the user and state:

"The material creation request is complete and ready for approval. Please review the proposed values above.

To approve: Type 'I approve the creation of [material description]'
To reject: Type 'I reject this request' with your reason.

IMPORTANT: I will NOT create this material until I receive your explicit written approval."

WAIT for the user's explicit approval or rejection.

If the user approves, proceed to Step CR-7.
If the user rejects or modifies any value, return to Step CR-4.

### Step CR-7: Execute After Approval (Post-Approval Only)

Only after receiving explicit written approval:
1. Record the approval text, timestamp, and approver role.
2. Submit the creation request through the authorised SAP MDG workflow or API (via MCP tool).
3. Read the system response — confirm SAP returned a success status with a material number.
4. If SAP does not confirm success: report EXECUTION_FAILED — do NOT assume success.
5. After confirmed save: proceed to synchronisation (see Step CR-8).

Log: `M6.achieved: creation request prepared` or `M8.achieved: change executed and confirmed by SAP`

### Step CR-8: Verify Synchronisation

After confirmed SAP save, synchronise with connected systems:
1. Check the connected-systems.md reference for the list of systems to synchronise.
2. Trigger synchronisation for each registered system.
3. Wait for confirmation from each system.
4. Report synchronisation status per system.
5. If any system does not confirm: flag as SYNC_FAILED — do NOT assume success.

Log: `M9.achieved: synchronisation complete` or `M9.missed: synchronisation incomplete`

---

## MATERIAL UPDATE WORKFLOW

### Step UP-1: Retrieve Existing Material

Retrieve the current material master data for the requested material number and all its plants using MCP read tools.

Present a summary of the current material data to the user for reference.

### Step UP-2: Identify Requested Changes

Ask the user to specify exactly which fields they want to change and what the new values should be.
If the user is unclear, ask for each change specifically: "What is the current value and what should it be changed to?"

### Step UP-3: Side-by-Side Comparison

Prepare a comparison table:

| Field | Plant/Country | Current Value | Proposed Value |
|-------|--------------|---------------|----------------|

Include ALL fields that will change.

### Step UP-4: Impact Assessment

Assess the impact of the proposed changes:
- Which other plants or countries use this material?
- Does changing the base unit of measure affect open purchase orders, production orders or stock?
- Does changing the valuation class affect accounting entries?
- Does changing MRP parameters affect planned orders?
- Are any connected systems affected?

Present the impact assessment to the user:

```
IMPACT ASSESSMENT
=================
Affected Plants: [list]
Affected Countries: [list]
Affected Business Functions: [list]
Risk Level: HIGH / MEDIUM / LOW
Key Risks: [list of specific risks]
```

### Step UP-5: Validate Proposed Changes

Apply data-validation rules to all proposed new values:
- Global field rules (field-rules.md)
- Country-specific rules (country-rules.md)
- Conditional logic

If validation errors are found, present them and ask the user to correct them.

### Step UP-6: Prepare the Change Request

Assemble the complete change request:

```
MATERIAL UPDATE REQUEST
=======================
Material Number: [MATNR]
Prepared by: [Agent]
Status: PENDING APPROVAL

Changes Requested:
| Field | Plant/Country | Current Value | Proposed Value | Validation |
|-------|--------------|---------------|----------------|------------|

Impact Assessment: [summary]
Business Rule Validation: [PASSED / n WARNINGS]
```

### Step UP-7: Request Approval

Present the change request and state:

"The material update request is complete and ready for approval. Please review the proposed changes above.

To approve: Type 'I approve the update of material [material number]'
To reject: Type 'I reject this request' with your reason.

IMPORTANT: I will NOT execute this update until I receive your explicit written approval."

WAIT for explicit approval or rejection.

CRITICAL: If the user modifies any proposed value AFTER giving approval, the previous approval is VOID. Restart from Step UP-5 and request a new approval.

### Step UP-8: Execute After Approval (Post-Approval Only)

Only after receiving explicit written approval for the exact change request presented:
1. Record the approval text, timestamp, and approver role.
2. Verify the approved values match exactly what was presented — no undocumented changes.
3. Submit through the authorised SAP MDG workflow or API.
4. Confirm SAP returned a success status with a change document number.
5. If SAP does not confirm: report EXECUTION_FAILED.
6. After confirmed save: proceed to synchronisation.

Log: `M8.achieved` or `M8.missed`

### Step UP-9: Verify Synchronisation

Same as Step CR-8 above.
