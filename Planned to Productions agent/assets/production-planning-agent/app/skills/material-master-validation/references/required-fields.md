# Required Material Master Fields for Production Planning

## Mandatory Fields (All Material Types)

| Field | Description | Why Required |
|-------|-------------|--------------|
| Material Number | Unique identifier | Cannot plan without it |
| Description | Material description | Required for order documents |
| Material Type | FERT (finished), HALB (semi-finished), ROH (raw) | Determines procurement and valuation behavior |
| Base Unit of Measure | Unit for quantities | Required for all quantity calculations |
| Material Group | Purchasing/planning group | Required for grouping and reporting |

## MRP-Specific Fields

| Field | Description | Why Required |
|-------|-------------|--------------|
| MRP Type | PD (MRP), VB (reorder), ND (no MRP) | Controls how planned orders are generated |
| Procurement Type | E, F, or X | Determines if material is produced or purchased |
| Lot-Sizing Procedure | EX, MB, FX, etc. | Controls how order quantities are calculated |
| In-House Production Time | Days to produce | Required for scheduling backward/forward |
| MRP Controller | Responsible planner | Required for assignment and notifications |

## Production-Specific Fields

| Field | Description | Why Required |
|-------|-------------|--------------|
| BOM Usage 1 | Bill of Materials for production | Component requirements calculation |
| Routing | Work center operations | Capacity planning and scheduling |
| Production Version | Links BOM + Routing | Required for production order creation |
| Scheduling Margin Key | Float times for scheduling | Required for realistic scheduling |

## Valuation Fields

| Field | Description | Why Required |
|-------|-------------|--------------|
| Valuation Class | Links to G/L accounts | Required for goods receipt and cost posting |
| Price Control | S=standard, V=moving average | Required for cost calculation |
| Standard Price / Price | Current material value | Required for production cost calculation |
