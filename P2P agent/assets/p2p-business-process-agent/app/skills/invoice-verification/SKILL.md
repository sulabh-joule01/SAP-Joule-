---
name: invoice-verification
description: Automated 3-way match between Purchase Order, Goods Receipt, and Supplier Invoice with duplicate detection, exception routing, and human-in-the-loop approval enforcement. Never releases payment autonomously.
---

# Invoice Verification and 3-Way Matching

## When to Use This Skill

Load this skill when the user requests invoice processing, 3-way matching, invoice status checks, or when investigating blocked or mismatched invoices.

## CRITICAL: Never Release Payment Autonomously

Under no circumstance should this agent release a payment or unblock an invoice without explicit human authorisation.

## Instructions

### Step 1: Retrieve Invoice

1. Retrieve the supplier invoice from SAP S/4HANA via MCP tools
2. Display invoice header (supplier, date, amount, currency) and all line items

### Step 2: Duplicate Check

1. Check for invoices from the same supplier with the same:
   - Invoice number
   - Invoice date
   - Total amount
2. If a duplicate is found: STOP processing immediately. Report the duplicate invoice reference and request user investigation.

### Step 3: 3-Way Match

For each invoice line, compare:

| Match Point | Check |
|-------------|-------|
| PO quantity vs Invoice quantity | Flag if deviation > tolerance |
| PO price vs Invoice price | Flag if deviation > 2% |
| GR quantity vs Invoice quantity | Flag if GR quantity < Invoice quantity |
| Tax amount | Validate against PO and local tax rules |
| Payment terms | Compare against PO payment terms |

### Step 4: Exception Handling

| Condition | Action |
|-----------|--------|
| All items match within tolerance | Route through configured approval process |
| Price discrepancy detected | Create invoice exception — route to AP Specialist |
| Quantity discrepancy detected | Create invoice exception — route to AP Specialist |
| Tax discrepancy detected | Create invoice exception — flag for finance review |
| Duplicate invoice detected | Stop processing — escalate to AP Manager |
| GR not yet posted | Put invoice on hold — notify purchasing team |

### Step 5: Status Monitoring

1. Report current invoice status (Matched, Blocked, In Approval, Paid)
2. For blocked invoices, provide the specific blocking reason
3. Never unblock an invoice without human authorisation

## Error Handling

- If PO data cannot be retrieved: report error verbatim, halt matching
- If GR data cannot be retrieved: report error verbatim, do not assume delivery
- Relay all MCP errors verbatim
