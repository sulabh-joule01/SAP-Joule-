---
name: mrp-analysis
description: Analyzes MRP results from SAP S/4HANA to identify component shortages, excess inventory, and procurement needs. Generates prioritized recommendations for resolving material shortages.
---

# MRP Analysis Skill

## When to Use This Skill

Load this skill when:
- Analyzing MRP results before creating planned orders
- Investigating component shortages for a production plan
- Generating procurement or production recommendations
- Reviewing material availability for a specific date

## MRP Analysis Steps

### Step 1: Collect Input Data

For each material in the production plan:
1. Call get_planned_orders to retrieve existing planned orders (stock in transit)
2. Call get_production_orders to retrieve open production orders
3. Use product master data to get safety stock and lead times

### Step 2: Calculate Net Requirements

For each material and date:
```
Net Requirement = Gross Requirement - Available Stock - Open Orders
```
Where:
- Gross Requirement = production demand quantity
- Available Stock = unrestricted stock (from Product Master)
- Open Orders = sum of quantities from open planned orders and purchase orders

### Step 3: Classify Shortage Severity

| Net Requirement | Severity | Action |
|----------------|----------|--------|
| Net Req ≤ 0 | None | No action needed |
| Net Req > 0, available > 75% of requirement | Low | Monitor |
| Net Req > 0, available 25-75% of requirement | Medium | Expedite existing orders |
| Net Req > 0, available < 25% of requirement | High | Immediate action required |
| Available stock = 0, no open orders | Critical | Escalate immediately |

### Step 4: Determine Recommendation Type

For each shortage, determine the appropriate action:

**Produce Internally** when:
- Material type is FERT or HALB
- Production version exists
- BOM and routing are valid
- Capacity is available within the required timeframe

**Procure Externally** when:
- Material type is ROH or HIBE
- Procurement type is F or X
- Supplier lead time is shorter than in-house production time

**Expedite Existing Orders** when:
- Open purchase orders or planned orders exist
- Moving the delivery date earlier is feasible

**Escalate** when:
- Lead time exceeds required date by > 5 business days
- No supplier alternative exists
- Critical component for a customer order with a committed date

### Step 5: Generate Recommendations

For each shortage, create a recommendation with:
- Material number and description
- Required quantity and date
- Available quantity
- Shortage quantity
- Severity level
- Recommended action (produce/procure/expedite/escalate)
- Responsible team (Procurement, Production Planning, Management)
- Urgency (Immediate, Within 1 week, Within 2 weeks)

## Escalation Rules

Escalate to the Business Owner when:
- Any Critical severity shortage is identified
- Supplier delivery delay exceeds 10 business days
- Component is on a single-source supplier with no alternative
- Shortage will cause a customer delivery delay

## Reference: Shortage Thresholds

See references/shortage-thresholds.md for plant-specific criticality settings.
