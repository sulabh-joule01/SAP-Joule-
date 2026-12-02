---
name: human-approval
description: Routes controlled SAP transactions to the responsible business manager for approval, presents structured approval requests, records decisions, and gates SAP write operations on confirmed approvals. Covers credit overrides, billing creation, payment clearing, pricing exceptions, and master data changes.
---

# Human Approval Skill

## When to Use This Skill

Load this skill when:
- A credit block override is needed
- Creating a billing document (requires confirmation)
- Executing payment clearing (requires approval)
- Creating a credit memo request (requires approval)
- Processing a pricing exception
- Changing controlled master data
- Any write operation on financial records

## Controlled Transaction List

The following transactions ALWAYS require human approval before execution:

| Transaction | Approval Level | Reason |
|-------------|---------------|--------|
| Credit limit override | Credit Manager | Financial risk control |
| Billing document creation | Sales/Billing Supervisor | Revenue recognition control |
| Payment clearing (above threshold) | AR Manager | Financial settlement control |
| Credit memo request | Sales Manager | Revenue adjustment control |
| Manual pricing exception | Sales Manager | Margin control |
| Controlled master data change | Data Owner / Master Data Manager | Data integrity control |

## Instructions

### Step 1: Identify the Transaction Type

Determine which controlled transaction is being requested. Match it to the table above to identify the required approval level.

### Step 2: Prepare the Approval Request

Format the approval request with full context:

```
APPROVAL REQUIRED — [TRANSACTION_TYPE]
─────────────────────────────────────
Transaction Details:
  Type: [TRANSACTION_TYPE]
  SAP Document Reference: [DOCUMENT_NUMBER]
  Customer: [CUSTOMER_NAME] ([CUSTOMER_NUMBER])
  Amount / Value: [AMOUNT] [CURRENCY]
  Reason: [WHY THIS APPROVAL IS NEEDED]

Supporting Data:
  [Relevant supporting details — e.g., credit utilization, order value, invoice amount]

Impact if Approved:
  [Brief description of what SAP action will be executed upon approval]

Impact if Rejected:
  [Brief description of what happens to the order/process if rejected]

Requested By: [REQUESTER / SYSTEM]
Date/Time: [CURRENT_TIMESTAMP]
─────────────────────────────────────
Please select a decision:
  APPROVE   — Proceed with the transaction
  REJECT    — Do not execute the transaction
  MODIFY    — Request a modification before proceeding (please specify)
```

### Step 3: Wait for Decision

Present the approval request to the user (who must be the responsible manager or authorized approver). Wait for a response.

Do NOT execute the SAP transaction until a decision is received.

### Step 4: Record the Decision

After receiving the decision, record:

```
Approval Record:
  Transaction: [TRANSACTION_TYPE]
  Document Reference: [SAP_DOCUMENT_NUMBER]
  Decision: [APPROVE / REJECT / MODIFY]
  Approver: [APPROVER_NAME or USER_PROVIDED_IDENTITY]
  Timestamp: [ISO_TIMESTAMP]
  Notes: [Any modification notes if MODIFY was selected]
```

Log this record as a structured entry with the format:
`APPROVAL.[DECISION]: [TRANSACTION_TYPE] for [DOCUMENT_REFERENCE] by [APPROVER]`

### Step 5: Execute or Halt Based on Decision

**If APPROVED:**
- Confirm the approval is recorded.
- Proceed with the SAP write operation using the appropriate MCP tool.
- After execution, report the SAP confirmation (document number, posting date).
- Log: `M[X].achieved: [description including approval and SAP document reference]`

**If REJECTED:**
- Do NOT execute the SAP transaction.
- Inform the requesting party of the rejection.
- Document the reason if provided.
- Log: `M[X].missed: [transaction type] rejected by [approver] — [reason if given]`

**If MODIFICATION REQUESTED:**
- Do NOT execute the SAP transaction.
- Relay the modification request to the appropriate team.
- Wait for the modified transaction to be resubmitted before restarting the approval flow.

## Guardrails

- NEVER execute a controlled transaction without a recorded approval decision.
- NEVER execute a transaction that was REJECTED.
- NEVER fabricate approval decisions — they must come from the user in the conversation.
- If the conversation context does not contain a clear approval decision, ask explicitly before proceeding.
- Always include the SAP document reference in the approval record.
