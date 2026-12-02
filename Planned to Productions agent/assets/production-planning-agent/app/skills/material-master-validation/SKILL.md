---
name: material-master-validation
description: Validates product and material master data completeness and correctness in SAP S/4HANA for production planning readiness. Handles enhancement requests and re-validation workflows.
---

# Material Master Validation Skill

## When to Use This Skill

Load this skill when:
- Validating a material or product before production planning
- Identifying missing or incorrect master data fields
- Generating a master data enhancement request
- Re-validating after an enhancement approval

## Validation Checklist

For each material, validate the following fields using the available tools:

### Basic Data
- Material number exists and is active (not flagged for deletion)
- Material description is not empty
- Material type is correct for the production process
- Base unit of measure is defined
- Material group is assigned

### MRP and Planning Data
- MRP type is set (e.g., MRP, Reorder Point, Consumption-based)
- Procurement type is set (E=in-house, F=external, X=both)
- Lot-sizing procedure is defined
- Safety stock level is configured if applicable
- Planned delivery time or in-house production time is set
- MRP controller is assigned

### Plant-Specific Data
- Plant data exists for the target plant
- Storage location is assigned
- Warehouse management settings are configured if WM is active

### Production Data
- BOM exists and is valid (call get_material_bom tool)
- Routing exists and is valid (call get_production_routing tool)
- Production version is defined and consistent with BOM and routing

### Valuation and Accounting
- Valuation class is assigned
- Price control is set (S=standard price or V=moving average)
- Standard price or moving average price is > 0

### Quality Management
- Quality management flag is set if QM inspection is required

## Enhancement Request Logic

When validation identifies missing or incorrect fields:

1. List all affected fields with their current values (or "missing")
2. For each field, explain why it is required:
   - MRP type: required for MRP to generate planned orders
   - BOM: required for component requirements calculation
   - Routing: required for capacity planning and work center scheduling
   - Valuation class: required for cost calculation and goods receipt posting
3. Identify the affected production process (demand planning, MRP, order creation, costing)
4. Recommend the specific field values to be set
5. Check dependencies: if routing is missing, also check if work centers are configured
6. Generate a structured enhancement request using the create_master_data_enhancement_request tool

## Approval Routing

Enhancement requests are routed to the Master Data Owner. The approval request must include:
- Business object: Material Master
- Reference: Material number + Plant
- Requested action: Update specific fields
- Reason: Production planning cannot proceed without these fields
- Validation results: List of failed checks
- Business impact: Which production orders or planning runs are blocked
- Risk assessment: Medium (planning delay) or High (production stoppage)
- Recommended action: Specific field values to set

## Re-Validation

After approval notification:
1. Wait for approval confirmation
2. Re-execute the full validation checklist for the material
3. If all checks pass: proceed to production planning
4. If checks still fail: generate a new enhancement request with updated findings

## Reference: Required Fields by Material Type

See references/required-fields.md for the complete field matrix.
