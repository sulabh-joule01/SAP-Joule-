---
name: purchase-order-management
description: Multi-step workflow for creating, updating, and monitoring purchase orders in SAP S/4HANA including price/quantity validation against quotations and delivery monitoring
---

# Purchase Order Management

## When to Use This Skill

Load this skill when the user requests to create, update, monitor, or validate a purchase order, or when checking delivery status and order confirmations.

## Prerequisites

- Confirm an approved purchase requisition exists (or the user is creating a direct PO)
- Identify the target supplier and material

## Instructions

### Step 1: Retrieve and Analyse

1. Retrieve PO data from SAP S/4HANA via MCP tools
2. Display PO status, line items, delivery dates, and confirmation status in a table

### Step 2: Validation

Validate the following for each PO line:
- Supplier exists and is active
- Material is valid for the plant
- Price is within tolerance of the approved quotation or contract (flag if deviation > 2%)
- Payment terms match the supplier agreement
- Quantity is within approved limits

### Step 3: Exception Routing

| Condition | Action |
|-----------|--------|
| Price differs from approved quotation | Create pricing exception — route for approval |
| Payment terms differ from agreement | Flag and request validation |
| Quantities exceed approved limits | Route for approval |
| Supplier is blocked or inactive | Stop processing — report to user |

### Step 4: Create or Update (After Approval Only)

1. Present proposed PO with all line items and prices
2. Obtain explicit user approval
3. Submit via MCP tool
4. Confirm resulting PO document number in S/4HANA
5. Report success with PO number

### Step 5: Delivery Monitoring

1. Check delivery dates for all open PO lines
2. Flag lines where expected delivery date has passed without goods receipt
3. Notify responsible purchasing team for overdue deliveries

## Error Handling

- Price discrepancies > 2% from quotation must always be escalated — never auto-approve
- Never create a PO for a blocked supplier
- Relay all MCP tool errors verbatim
