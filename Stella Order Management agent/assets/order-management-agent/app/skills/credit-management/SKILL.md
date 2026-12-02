---
name: credit-management
description: Manages credit limit checks, credit exposure monitoring, creditworthiness assessment, and routes credit override requests to the responsible Credit Manager for approval.
---

# Credit Management Skill

## When to Use This Skill

Load this skill when:
- Checking a customer's credit limit before order processing
- Reviewing current credit exposure for a business partner
- Assessing creditworthiness for new or high-value orders
- Routing a credit block or credit override request for manager approval
- Monitoring overall credit exposure across multiple customers

## Prerequisites

- Have the customer's business partner number (sold-to party)
- Have the sales order number if checking for a specific order

## Instructions

### Step 1: Retrieve Credit Master Data

1. Use the Credit Management Master Data MCP tool to retrieve the customer's credit profile.
2. Record: credit limit, credit exposure, credit control area, risk class.
3. If the customer has no credit master record, report this and flag for Credit Manager review.

### Step 2: Assess Credit Situation

Calculate the credit utilization:

```
Credit Utilization % = (Credit Exposure / Credit Limit) × 100
```

Determine the credit status based on the following thresholds:

| Utilization | Status | Action |
|-------------|--------|--------|
| < 80% | GREEN — No block | Proceed with order processing |
| 80% – 99% | AMBER — Near limit | Warn user; proceed but flag for monitoring |
| ≥ 100% or Credit Block flag = TRUE | RED — Credit block | STOP; route to Credit Manager for approval |
| No credit limit set | REVIEW | Route to Credit Manager for review |

### Step 3: Creditworthiness Check (for new customers or high-value orders)

For new customers or orders above the high-value threshold, additionally:
1. Use the Credit Worthiness MCP tool to query the creditworthiness rating.
2. Report the creditworthiness score and category.
3. If creditworthiness is below acceptable threshold, route for Credit Manager review.

### Step 4: Credit Block Approval Routing

If the credit status is RED or requires review:

1. Present the following summary to the user:

```
CREDIT BLOCK NOTIFICATION
Customer: [CUSTOMER_NAME] ([BUSINESS_PARTNER_NUMBER])
Sales Order: [ORDER_NUMBER]
Credit Limit: [AMOUNT] [CURRENCY]
Current Exposure: [AMOUNT] [CURRENCY]
Utilization: [PERCENTAGE]%
Block Reason: [REASON]

This order requires Credit Manager approval to proceed.
Please route to the responsible Credit Manager.

Options:
  1. APPROVE — Override credit block and proceed with order
  2. REJECT — Do not process this order
  3. REQUEST MODIFICATION — Request changes (e.g., partial order, advance payment)
```

2. Wait for the Credit Manager's decision.
3. Record the decision with: approver, decision, timestamp, and SAP document reference.
4. Only proceed with order processing AFTER APPROVE decision is recorded.
5. If REJECTED: inform the sales team and do not proceed.
6. If MODIFICATION REQUESTED: relay the modification request to the sales team.

### Step 5: Report Credit Check Result

Format the result as:

```
Credit Check Result for [CUSTOMER_NAME] ([BP_NUMBER])
Status: [GREEN / AMBER / RED / REVIEW]
Credit Limit: [AMOUNT] [CURRENCY]
Current Exposure: [AMOUNT] [CURRENCY]
Utilization: [PERCENTAGE]%
Order Value (this order): [AMOUNT] [CURRENCY]
Post-Order Exposure: [AMOUNT] [CURRENCY]
Decision: [PROCEED / BLOCKED — PENDING APPROVAL / APPROVED BY [APPROVER]]
```

## Error Handling

- If credit master data retrieval fails, treat as REVIEW status and route for manual check.
- Never override a credit block without a recorded approval decision.
- Never fabricate credit data — always retrieve from SAP tools.
