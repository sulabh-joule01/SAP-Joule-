---
name: order-validation
description: Validates customer and material master data on a sales order, checks completeness of mandatory fields, identifies incomplete orders, and provides specific guidance for corrections including international order requirements.
---

# Order Validation Skill

## When to Use This Skill

Load this skill when:
- Validating a new or existing sales order for completeness
- Checking customer master data (payment terms, credit control area, tax classification)
- Checking material master data (plant, MRP type, unit of measure)
- Validating cross-border orders for international data requirements
- Identifying and reporting incomplete sales orders

## Prerequisites

Before starting validation:
- Retrieve the full sales order header and all line items
- Confirm you have the sales order number or document reference

## Instructions

### Step 1: Retrieve Sales Order

1. Use the Sales Order MCP tool to retrieve the sales order by document number.
2. Retrieve both the header data and all item data.
3. If the order does not exist, report the error and stop.

### Step 2: Validate Header Mandatory Fields

Check the following header fields — flag any that are missing or invalid:

| Field | Validation Rule |
|-------|----------------|
| Sold-to Party | Must exist and be a valid customer number |
| Ship-to Party | Must exist; can equal sold-to party |
| Sales Organization | Must be populated |
| Distribution Channel | Must be populated |
| Division | Must be populated |
| Order Type | Must be a valid order type code |
| Requested Delivery Date | Must be present and in the future |
| Payment Terms | Must match customer master payment terms |
| Currency | Must be populated; for international orders must match customer's currency |
| Incoterms | Required for cross-border orders |

### Step 3: Validate Each Line Item

For each order line item, check:

| Field | Validation Rule |
|-------|----------------|
| Material Number | Must exist and be a valid material |
| Plant | Must be assigned and active |
| Order Quantity | Must be greater than zero |
| Unit of Measure | Must match material master sales unit |
| Item Category | Must be populated |
| Pricing Conditions | At least one pricing condition (e.g., PR00) must exist |

### Step 4: International Order Validation

If the sold-to party is in a different country than the delivering plant, additionally check:

| Field | Validation Rule |
|-------|----------------|
| Export Control Classification | Must be populated for restricted materials |
| Tax Classification Customer | Must match the customer's country tax rule |
| Tax Classification Material | Must be maintained for the material |
| Incoterms | Must be specified (e.g., CIF, DAP, EXW) |
| Incoterms Location | Must be specified if Incoterms require a location |

### Step 5: Report Validation Results

Format the validation result as follows:

```
Sales Order: [ORDER_NUMBER]
Validation Status: COMPLETE / INCOMPLETE

Missing or Invalid Fields:
- [Field Name]: [Specific issue and correction guidance]
- [Field Name]: [Specific issue and correction guidance]

International Requirements: [APPLICABLE / NOT APPLICABLE]
  - [Field]: [Status]
```

If all fields are valid, report:
```
Sales Order [ORDER_NUMBER] is COMPLETE — all mandatory fields are populated and valid.
```

## Error Handling

- If a tool call fails, report the exact error and stop validation.
- Do NOT guess or fill in missing field values — report them as missing.
- Do NOT proceed to order confirmation if any mandatory field is missing.
