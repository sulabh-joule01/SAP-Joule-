---
name: material-availability
description: Performs ATP (Available-to-Promise) checks using sales order simulation, identifies backorder lines, coordinates with production and procurement for unavailable items, and recommends alternative delivery dates and partial deliveries.
---

# Material Availability Skill

## When to Use This Skill

Load this skill when:
- Checking material availability before confirming an order
- Identifying backorder lines on a sales order
- Recommending alternative delivery dates
- Coordinating with production or procurement for unavailable materials
- Proposing partial delivery options for mixed availability orders

## Prerequisites

- Sales order must exist in SAP with header and line items populated
- Material numbers and plant assignments must be valid (run order-validation skill first)

## Instructions

### Step 1: Run Sales Order Simulation (ATP Check)

1. Use the Sales Order Simulation MCP tool to simulate the sales order.
2. The simulation returns confirmed quantities, confirmed delivery dates, and unconfirmed (backorder) quantities per line.
3. Record the simulation results for each line item.

### Step 2: Analyze ATP Results per Line

For each order line, classify the result:

| ATP Status | Condition | Action |
|-----------|-----------|--------|
| FULLY CONFIRMED | Confirmed Qty = Ordered Qty | No action needed; note confirmed delivery date |
| PARTIALLY CONFIRMED | 0 < Confirmed Qty < Ordered Qty | Flag as partial backorder; recommend partial delivery |
| NOT CONFIRMED | Confirmed Qty = 0 | Flag as full backorder; initiate coordination |
| LATE CONFIRMATION | Confirmed Date > Requested Delivery Date | Flag as late; propose alternative date |

### Step 3: Handle Backorder Lines

For each backorder line (partially or fully unconfirmed):

1. Record: material number, ordered quantity, confirmed quantity, backorder quantity, earliest possible delivery date.
2. Determine the material type:
   - **Stock material (Sell from Stock)**: Check if replenishment can cover the gap. Recommend purchase requisition.
   - **Make-to-Order material**: Coordinate with Production Planning — recommend creating a production order.
   - **Spare Part**: Check if the item can be sourced from an alternative plant or vendor.

3. Generate a coordination message:

```
BACKORDER COORDINATION — [MATERIAL_NUMBER] [MATERIAL_DESCRIPTION]
Sales Order: [ORDER_NUMBER] | Line: [ITEM_NUMBER]
Ordered: [QTY] [UOM] | Confirmed: [QTY] [UOM] | Backorder: [QTY] [UOM]
Requested Delivery: [DATE] | Earliest Possible: [DATE]
Material Type: [STOCK / MTO / SPARE PART]
Recommended Action: [PURCHASE REQUISITION / PRODUCTION ORDER / ALTERNATIVE SOURCING]
```

### Step 4: Recommend Delivery Options

Based on ATP results, present delivery options to the user:

**Option A — Full Delivery (if feasible):**
- Wait until all lines are confirmed
- Estimated delivery date: [LATEST_CONFIRMED_DATE]

**Option B — Partial Delivery (if any lines are confirmed):**
- Ship confirmed items immediately on [EARLIEST_CONFIRMED_DATE]
- Backorder remaining items; estimated ship date: [BACKORDER_DATE]
- Note: Partial delivery must be allowed in the sales order

**Option C — Alternative Delivery Date:**
- Adjust the requested delivery date to [EARLIEST_FULLY_CONFIRMED_DATE]
- All lines can be confirmed for this date

Present these options clearly and wait for the user/sales team to decide before updating the order.

### Step 5: Report ATP Summary

Format the ATP check result as:

```
ATP Check Summary — Sales Order [ORDER_NUMBER]
Overall Status: FULLY AVAILABLE / PARTIALLY AVAILABLE / NOT AVAILABLE

Line-by-Line Results:
Item | Material | Ordered | Confirmed | Backorder | Confirmed Date | Status
[01] | [MAT001] | [100 EA] | [100 EA]  | [0 EA]    | [DATE]         | CONFIRMED
[02] | [MAT002] | [50 EA]  | [30 EA]   | [20 EA]   | [DATE]         | PARTIAL BACKORDER

Recommended Action: [PARTIAL DELIVERY / WAIT / ALTERNATIVE DATE]
Coordination Required: [YES — Production Planning / NO]
```

## Error Handling

- If the simulation tool fails, report the error and do NOT confirm delivery dates manually.
- Never invent or estimate ATP results — always use simulation tool data.
- If a material has no plant assignment, run order-validation first to correct it.
