---
name: goods-receipt-management
description: Monitors goods receipts against purchase orders, detects partial/over/under deliveries, creates exception workflows, and tracks delivery completion status
---

# Goods Receipt Management

## When to Use This Skill

Load this skill when the user requests to check delivery status, compare received quantities to purchase orders, or investigate delivery exceptions.

## Instructions

### Step 1: Retrieve Goods Receipt Data

1. Retrieve GR documents from SAP S/4HANA via MCP tools using the PO reference
2. Display received quantities, posting dates, and delivery notes per PO line

### Step 2: Quantity Comparison

For each PO line, compare ordered vs received quantities:

| Condition | Classification | Action |
|-----------|---------------|--------|
| Received = Ordered | Fully delivered | Update status to complete |
| Received < Ordered | Partial delivery | Flag as open — notify purchasing team |
| Received > Ordered | Overdelivery | Create exception — flag for investigation |
| Received = 0 (past due) | No delivery | Create overdue exception — escalate |

### Step 3: Exception Workflow

For any discrepancy:
1. Create a structured exception record with:
   - PO number and line
   - Expected quantity
   - Received quantity
   - Variance (quantity and percentage)
   - Posting date
2. Route exception to the responsible purchasing team
3. For overdeliveries: request approval before accepting surplus goods

### Step 4: Overdue Delivery Monitoring

1. Identify PO lines where delivery date has passed without full GR
2. Generate notification to purchasing team with supplier contact and PO reference
3. Track and report on exception resolution

## Error Handling

- If GR data cannot be retrieved, report the error verbatim
- Never assume a delivery occurred without a posted GR document
