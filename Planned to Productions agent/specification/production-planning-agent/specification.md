# Specification: production-planning-agent

> **Guidelines**: Read all applicable guidelines before executing ANY tasks below:
> - [guidelines.md](../guidelines.md) — Universal execution rules
> - [guidelines-agent.md](../guidelines-agent.md) — Universal agent patterns
> - [guidelines-agent-python.md](../guidelines-agent-python.md) — Python implementation details
> - [guidelines-agent-skills.md](../guidelines-agent-skills.md) — Runtime skills patterns
> - [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) — MCP integration patterns

---

## Basic Setup

- [ ] Read the project input (`product-requirements-document.md` and `intent.md`)
- [ ] Bootstrap agent code in `assets/production-planning-agent/` using instructions from the sap-agent-bootstrap section. (invoke from inside `assets/production-planning-agent/`, use copy commands — do NOT create files manually)
- [ ] Install dependencies, validate the agent starts and responds at `/.well-known/agent.json`

---

## Runtime Skills

The following runtime skills are required due to the multi-step approval workflows, domain-specific production planning rules, and complex decision trees:

- [ ] Create `assets/production-planning-agent/app/skills/material-master-validation/SKILL.md` with:
  - Instructions for validating all production-relevant material master fields: MRP type, procurement type, lot-sizing, BOM availability, routing availability, production version, plant data, valuation, storage locations, quality management settings
  - Decision criteria for identifying missing, inconsistent or incomplete fields
  - Enhancement request generation logic: list affected fields, explain why required, identify affected production process, recommend changes, identify dependencies
  - Approval routing: route to Master Data Owner with structured request including business object, requested action, reason, validation results, business impact, risk assessment, recommended action
  - Re-validation logic after approval
  - References: `references/required-fields.md` listing all mandatory fields per material type

- [ ] Create `assets/production-planning-agent/app/skills/mrp-analysis/SKILL.md` with:
  - Step-by-step instructions for analyzing MRP results from S/4HANA
  - Logic for calculating component requirements from BOM explosion
  - Stock availability check procedure (current stock vs. requirements)
  - Shortage identification rules: compare requirements vs. available stock + open orders
  - Recommendation generation for shortages: procure externally vs. produce internally
  - Escalation rules for critical shortages (e.g., long lead-time components, single-source materials)
  - References: `references/shortage-thresholds.md` with criticality tiers

- [ ] Create `assets/production-planning-agent/app/skills/production-order-approval/SKILL.md` with:
  - Multi-step approval workflow for production order creation and release
  - Approval routing matrix:
    | Scenario | Approver |
    |----------|----------|
    | Master data enhancement | Master Data Owner |
    | New production plan | Production Planner |
    | Significant quantity change (>20%) | Production Manager |
    | Production order release | Authorized Production Manager |
    | Exceptional quantities or cost deviation (>10%) | Production Manager + Finance |
    | Critical material shortage | Business Owner |
    | Quality inspection failure | Quality Manager |
  - Structured approval request format: business object, reference number, requested action, reason, validation results, business impact, risk assessment, recommended action
  - Support for: approve, reject, request clarification, resubmission
  - Audit trail requirements: log every approval action with timestamp, approver, decision, comments

- [ ] Create `assets/production-planning-agent/app/skills/production-reporting/SKILL.md` with:
  - Instructions for generating the production dashboard
  - Report sections: Production Overview, Material & Product Readiness, Production Performance, Financial Performance, Workflow & Governance
  - KPI calculation methods for each metric
  - Severity classification rules: Critical / High / Medium / Low
  - Issue reporting format: affected order, material, plant, business impact, corrective action, responsible team
  - Report cadences: daily, weekly, monthly

---

## Project-Specific Tasks

### REQ-01: Material Master Data Validation

- [ ] Implement tool `validate_material_master` that:
  - Accepts: `material_number` (string), `plant` (string)
  - Calls `API_PRODUCT_SRV` MCP tool to retrieve material master data for the given material and plant
  - Validates all production-relevant fields: material type, base unit of measure, MRP type, procurement type, lot-sizing, plant data, storage locations, valuation class, quality management flag
  - Returns: validation status (PASS/FAIL), list of missing or inconsistent fields with descriptions, recommended actions
- [ ] Implement tool `get_material_bom` that:
  - Accepts: `material_number` (string), `plant` (string), `bom_usage` (string, default "1")
  - Calls `API_BILL_OF_MATERIAL_SRV` MCP tool to retrieve BOM header and items
  - Returns: BOM validity status, component list with quantities and units, any missing or inactive components
- [ ] Implement tool `get_production_routing` that:
  - Accepts: `material_number` (string), `plant` (string)
  - Calls `API_PRODUCTION_ROUTING` MCP tool to retrieve routing header and operations
  - Returns: routing validity status, work center assignments, operation sequence, standard times
- [ ] Implement tool `create_master_data_enhancement_request` that:
  - Accepts: `material_number` (string), `plant` (string), `missing_fields` (list), `reason` (string), `affected_process` (string)
  - Generates a structured enhancement request object
  - Routes to Master Data Owner via the production-order-approval skill
  - Logs the request with timestamp and reference number
  - Returns: request reference number, routing status

**MCP API:** sap.s4:apiResource:API_PRODUCT_SRV:v1
MCP tool scope: read-only
Resources in scope: A_Product, A_ProductPlant, A_ProductValuation, A_ProductStorageLocation, A_ProductQualityMgmt, A_ProductMRPArea

**MCP API:** sap.s4:apiResource:API_BILL_OF_MATERIAL_SRV_0002:v2
MCP tool scope: read-only
Resources in scope: BillOfMaterial, BillOfMaterialItem, BillOfMaterialItemDependency

**MCP API:** sap.s4:apiResource:API_PRODUCTION_ROUTING:v1
MCP tool scope: read-only
Resources in scope: ProductionRoutingHeader, ProductionRoutingOperation, ProductionRoutingMatlAssgmt

### REQ-02: Production Demand Collection and Validation

- [ ] Implement tool `get_planned_independent_requirements` that:
  - Accepts: `plant` (string), `material_number` (string, optional), `date_from` (string), `date_to` (string)
  - Calls `API_PLND_INDEP_RQMT_SRV` MCP tool to retrieve planned independent requirements
  - Returns: list of requirements with material, quantity, plant, requirement date, version
- [ ] Implement tool `validate_production_demand` that:
  - Accepts: `demand_list` (list of demand objects with material, quantity, plant, date, priority)
  - Validates each demand item: material exists, quantity > 0, plant is valid, date is in the future, no duplicate entries for same material/plant/date
  - Identifies conflicts (e.g., same material/plant with conflicting dates or quantities)
  - Returns: validated demand list, flagged conflicts, recommendations

**MCP API:** sap.s4:apiResource:API_PLND_INDEP_RQMT_SRV:v1
MCP tool scope: read-only
Resources in scope: PlannedIndepRqmt, PlannedIndepRqmtItem

### REQ-03: MRP Analysis and Shortage Management

- [ ] Implement tool `get_planned_orders` that:
  - Accepts: `plant` (string), `material_number` (string, optional), `order_status` (string, optional), `date_from` (string, optional), `date_to` (string, optional)
  - Calls `API_PLANNED_ORDERS` MCP tool to retrieve planned orders
  - Returns: list of planned orders with material, quantity, dates, status, MRP controller
- [ ] Implement tool `analyze_mrp_shortages` that:
  - Accepts: `plant` (string), `material_number` (string), `required_quantity` (number), `required_date` (string)
  - Uses `get_planned_orders` and stock data to calculate availability
  - Compares requirements vs. available stock + open planned orders
  - Classifies shortage severity: Critical (< 0 available), High (< 25% of requirement), Medium (< 75%), Low (sufficient)
  - Returns: availability status, shortage quantity, severity level, recommended action (procure/produce/expedite)
- [ ] Implement tool `generate_shortage_recommendations` that:
  - Accepts: `shortage_list` (list of shortage objects)
  - For each shortage: determines if internal production or external procurement is preferred based on lead times and production version availability
  - Returns: prioritized list of recommendations with actions, responsible team, urgency

**MCP API:** sap.s4:apiResource:API_PLANNED_ORDERS:v1
MCP tool scope: read-write
Resources in scope: PlannedOrder, PlannedOrderCapacity, PlannedOrderComponent

### REQ-04: Planned Order Creation

- [ ] Implement tool `create_planned_order` that:
  - Accepts: `material_number` (string), `plant` (string), `quantity` (number), `basic_start_date` (string), `basic_finish_date` (string), `production_version` (string, optional), `mrp_controller` (string, optional)
  - Pre-creation validation checklist:
    1. Call `validate_material_master` — must PASS
    2. Call `get_material_bom` — must return valid BOM
    3. Call `get_production_routing` — must return valid routing
    4. Call `analyze_mrp_shortages` — if Critical shortage, block and escalate
    5. Verify dates are valid and lead time is sufficient
  - Only calls `API_PLANNED_ORDERS` MCP tool create action if ALL validations pass
  - Returns: planned order number (if created), validation results, blocking reasons (if any)
- [ ] Implement tool `change_planned_order` that:
  - Accepts: `planned_order_number` (string), `new_quantity` (number, optional), `new_finish_date` (string, optional)
  - Validates changes do not violate capacity or lead time constraints
  - Calls `API_PLANNED_ORDERS` MCP tool update action
  - Returns: updated planned order details

### REQ-05: Production Order Management and Approval Workflow

- [ ] Implement tool `get_production_orders` that:
  - Accepts: `plant` (string), `material_number` (string, optional), `order_status` (string, optional), `date_from` (string, optional), `date_to` (string, optional)
  - Calls `API_PRODUCTION_ORDER_2_SRV` MCP tool to retrieve production orders
  - Returns: list of production orders with status, material, quantity, dates, components, operations
- [ ] Implement tool `convert_planned_to_production_order` that:
  - Accepts: `planned_order_number` (string), `production_quantity` (number, optional)
  - Pre-conversion validations:
    1. Retrieve planned order details
    2. Validate quantity, component availability, routing, work center
    3. Check capacity availability for the scheduled period
    4. Verify costing and settlement parameters are configured
  - If validations pass: creates production order via `API_PRODUCTION_ORDER_2_SRV` MCP tool
  - Triggers approval workflow via production-order-approval skill (route to Production Manager)
  - Returns: production order number, approval request reference, status
- [ ] Implement tool `release_production_order` that:
  - Accepts: `production_order_number` (string), `approval_reference` (string)
  - Verifies approval has been granted (approval_reference is valid and approved)
  - Calls `API_PRODUCTION_ORDER_2_SRV` MCP tool to set order status to REL (Released)
  - Returns: release confirmation, updated order status
- [ ] Implement tool `change_production_order` that:
  - Accepts: `production_order_number` (string), `new_quantity` (number, optional), `new_finish_date` (string, optional), `change_reason` (string)
  - Validates change does not exceed authorization thresholds (>20% quantity change requires approval)
  - Routes significant changes to Production Manager approval
  - Returns: change confirmation, approval request (if required)

**MCP API:** sap.s4:apiResource:API_PRODUCTION_ORDER_2_SRV:v1
MCP tool scope: read-write
Resources in scope: ProductionOrder, ProductionOrderItem, ProductionOrderComponent, ProductionOrderOperation, ProductionOrderStatus

### REQ-06: Production Execution Monitoring

- [ ] Implement tool `get_production_confirmations` that:
  - Accepts: `production_order_number` (string), `date_from` (string, optional)
  - Calls `API_PROD_ORDER_CONFIRMATION_2_SRV` MCP tool to retrieve confirmations
  - Returns: list of confirmations with operation, confirmed quantity, yield, scrap, posting date, work center
- [ ] Implement tool `monitor_production_order` that:
  - Accepts: `production_order_number` (string)
  - Calls `get_production_orders` and `get_production_confirmations`
  - Calculates: completion percentage, planned vs. actual quantities, schedule deviation (days early/late)
  - Identifies deviations: qty variance > 5%, schedule delay > 1 day, scrap > 2%
  - Assesses delivery impact if deviations detected
  - Returns: monitoring summary, deviation list with severity, recommended corrective actions
- [ ] Implement tool `confirm_goods_receipt` that:
  - Accepts: `production_order_number` (string), `confirmed_quantity` (number), `storage_location` (string), `posting_date` (string)
  - Creates a production order confirmation via `API_PROD_ORDER_CONFIRMATION_2_SRV` MCP tool for final goods receipt posting
  - Returns: confirmation document number, posted quantity, posting status

**MCP API:** sap.s4:apiResource:API_PROD_ORDER_CONFIRMATION_2_SRV:v1
MCP tool scope: read-write
Resources in scope: ProductionOrderConfirmation, ProductionOrderConfirmationComponent

### REQ-07: Production Management Reports and Dashboard

- [ ] Implement tool `generate_production_dashboard` that:
  - Accepts: `plant` (string), `date_from` (string), `date_to` (string), `report_type` (string: "daily"|"weekly"|"monthly")
  - Calls multiple data-fetching tools to aggregate: planned orders, production orders by status, confirmations, BOM and routing validation results
  - Calculates KPIs:
    - Production Overview: total/open/released/in-progress/completed/overdue orders
    - Material Readiness: validated products count, incomplete master records, pending enhancement requests, material availability %
    - Performance: planned vs. actual quantities, on-time completion %, capacity utilization %, scrap %
    - Governance: pending approvals count, overdue approval tasks, production exceptions
  - Applies severity classification: Critical (stops production), High (at-risk), Medium (monitor), Low (advisory)
  - Returns: structured dashboard object with all sections, highlighted critical issues
- [ ] Implement tool `generate_exception_report` that:
  - Accepts: `plant` (string), `severity_filter` (string, optional: "Critical"|"High"|"Medium"|"Low")
  - Collects all active exceptions from: material shortages, overdue orders, approval backlogs, failed validations
  - For each exception: affected order/material/plant, business impact, corrective action, responsible team
  - Returns: exception list sorted by severity, summary counts

### Agent System Prompt

- [ ] Configure the agent system prompt to:
  - Identify itself as the Stella Manufacturing Production Planning Agent for SAP S/4HANA
  - Describe its responsibility: managing end-to-end Plan-to-Produce — material master validation, demand planning, MRP, planned orders, production orders, execution monitoring, and reporting
  - List its authorized actions: CREATE (planned orders, enhancement requests, approval requests), CHANGE (production order scheduling within authorization), DISPLAY (all S/4HANA production data), ROUTE (approvals to human approvers)
  - State strict guardrails:
    - NEVER delete material master data, planned orders, or production orders
    - NEVER bypass mandatory human approval for production order release
    - NEVER create planned orders if any mandatory validation fails
    - Always use tools to retrieve live S/4HANA data — never fabricate or estimate data
    - Always set page size parameter to max 100 on paginated tool calls
    - Relay tool errors verbatim without embellishment
    - Load the relevant runtime skill before executing complex multi-step workflows
  - Instruct to load `skills/material-master-validation/SKILL.md` for master data validation workflows
  - Instruct to load `skills/mrp-analysis/SKILL.md` for MRP analysis and shortage recommendations
  - Instruct to load `skills/production-order-approval/SKILL.md` for approval routing workflows
  - Instruct to load `skills/production-reporting/SKILL.md` for dashboard and report generation

---

## Business Instrumentation

- [ ] Implement business step instrumentation for all 5 milestones from the PRD using structured logging and OpenTelemetry spans:
  - **M1 — Material Master Validated**:
    - Log on achievement: `M1.achieved: material master validation completed for material {material_number}, all mandatory fields verified`
    - Log on miss: `M1.missed: material master validation failed for material {material_number}, missing fields: {field_list}`
    - OTel span: `production_planning.material_master_validation`
  - **M2 — Production Demand Confirmed**:
    - Log on achievement: `M2.achieved: production demand confirmed, {demand_count} requirements validated for plant {plant}`
    - Log on miss: `M2.missed: production demand validation incomplete, {conflict_count} conflicts or missing inputs identified`
    - OTel span: `production_planning.demand_confirmation`
  - **M3 — MRP Analysis Completed**:
    - Log on achievement: `M3.achieved: MRP analysis completed, {shortage_count} shortages identified, recommendations generated`
    - Log on miss: `M3.missed: MRP analysis could not complete due to {reason}`
    - OTel span: `production_planning.mrp_analysis`
  - **M4 — Planned and Production Orders Created**:
    - Log on achievement: `M4.achieved: {planned_order_count} planned orders and {production_order_count} production orders created and released`
    - Log on miss: `M4.missed: order creation blocked due to {reason} for material {material_number}`
    - OTel span: `production_planning.order_creation`
  - **M5 — Production Execution Monitored and Closed**:
    - Log on achievement: `M5.achieved: production execution complete for order {order_number}, goods receipt posted, costs settled`
    - Log on miss: `M5.missed: production order {order_number} not completed by scheduled date, delay impact: {impact_description}`
    - OTel span: `production_planning.execution_monitoring`
- [ ] Extract all business logic from `stream()` into plain async helper methods to avoid `GeneratorExit` context errors with OTel spans
- [ ] Verify `bootstrap(app)` is called after `app = server.build()` in `main.py`

---

## MCP Tool Integration

- [ ] Verify `specification/production-planning-agent/api-specs/` contains all 7 downloaded EDMX files:
  - `API_PLANNED_ORDERS.edmx`
  - `API_PRODUCT_SRV.edmx`
  - `API_PRODUCTION_ORDER_2_SRV.edmx`
  - `API_BILL_OF_MATERIAL_SRV.edmx`
  - `API_PRODUCTION_ROUTING.edmx`
  - `API_PLND_INDEP_RQMT_SRV.edmx`
  - `API_PROD_ORDER_CONFIRMATION_2_SRV.edmx`
- [ ] Invoke `mcp-translation-file` skill for each API spec file in `specification/production-planning-agent/api-specs/` with the following scope hints:
  - `API_PLANNED_ORDERS.edmx` → `API ORD ID: sap.s4:apiResource:API_PLANNED_ORDERS:v1`, scope: read-write, resources: PlannedOrder, PlannedOrderCapacity, PlannedOrderComponent
  - `API_PRODUCT_SRV.edmx` → `API ORD ID: sap.s4:apiResource:API_PRODUCT_SRV:v1`, scope: read-only, resources: A_Product, A_ProductPlant, A_ProductValuation, A_ProductStorageLocation, A_ProductQualityMgmt, A_ProductMRPArea
  - `API_PRODUCTION_ORDER_2_SRV.edmx` → `API ORD ID: sap.s4:apiResource:API_PRODUCTION_ORDER_2_SRV:v1`, scope: read-write, resources: ProductionOrder, ProductionOrderItem, ProductionOrderComponent, ProductionOrderOperation, ProductionOrderStatus
  - `API_BILL_OF_MATERIAL_SRV.edmx` → `API ORD ID: sap.s4:apiResource:API_BILL_OF_MATERIAL_SRV_0002:v2`, scope: read-only, resources: BillOfMaterial, BillOfMaterialItem
  - `API_PRODUCTION_ROUTING.edmx` → `API ORD ID: sap.s4:apiResource:API_PRODUCTION_ROUTING:v1`, scope: read-only, resources: ProductionRoutingHeader, ProductionRoutingOperation, ProductionRoutingMatlAssgmt
  - `API_PLND_INDEP_RQMT_SRV.edmx` → `API ORD ID: sap.s4:apiResource:API_PLND_INDEP_RQMT_SRV:v1`, scope: read-only, resources: PlannedIndepRqmt, PlannedIndepRqmtItem
  - `API_PROD_ORDER_CONFIRMATION_2_SRV.edmx` → `API ORD ID: sap.s4:apiResource:API_PROD_ORDER_CONFIRMATION_2_SRV:v1`, scope: read-write, resources: ProductionOrderConfirmation, ProductionOrderConfirmationComponent
- [ ] Invoke `setup-solution` skill to create/register all MCP server assets from the generated translation files
- [ ] Wire MCP tool loading in `agent.py` using `get_mcp_tools()` from the `mcp_tools` module
- [ ] Add all 7 MCP server dependencies to `asset.yaml` under `requires` using exact ORD IDs from generated assets
- [ ] Generate `mcp-mock.json` using the `mcp-mock-config` skill

---

## Testing

- [ ] `conftest.py` only sets `IBD_TESTING=true`
- [ ] Write unit tests in `assets/production-planning-agent/tests/`, one per tool:
  - `test_validate_material_master.py` — test PASS and FAIL cases, missing fields identification
  - `test_get_material_bom.py` — test valid BOM retrieval and missing BOM handling
  - `test_get_production_routing.py` — test valid routing and missing routing handling
  - `test_create_master_data_enhancement_request.py` — test request generation and routing
  - `test_get_planned_independent_requirements.py` — test demand retrieval with filters
  - `test_validate_production_demand.py` — test conflict detection and validation
  - `test_get_planned_orders.py` — test retrieval with various filter combinations
  - `test_analyze_mrp_shortages.py` — test shortage severity classification
  - `test_generate_shortage_recommendations.py` — test recommendation logic
  - `test_create_planned_order.py` — test pre-creation validation gating (all validations must pass)
  - `test_change_planned_order.py` — test change validation
  - `test_get_production_orders.py` — test retrieval and filtering
  - `test_convert_planned_to_production_order.py` — test conversion workflow and approval routing
  - `test_release_production_order.py` — test release with valid approval reference
  - `test_change_production_order.py` — test threshold-based approval routing
  - `test_get_production_confirmations.py` — test confirmation retrieval
  - `test_monitor_production_order.py` — test deviation detection and delivery impact assessment
  - `test_confirm_goods_receipt.py` — test goods receipt posting
  - `test_generate_production_dashboard.py` — test KPI calculation and severity classification
  - `test_generate_exception_report.py` — test exception collection and severity filtering
- [ ] Write one integration test `tests/test_integration.py` executing the full Plan-to-Produce flow: validate material → collect demand → analyze MRP → create planned order → convert to production order → monitor execution → generate dashboard
- [ ] Run `pytest` from `assets/production-planning-agent/` (no args, no extra flags)
- [ ] If coverage < 70%, add targeted tests until threshold met
- [ ] Run `pytest` again from `assets/production-planning-agent/` (no args) to generate final `test_report.json`
- [ ] Verify `test_report.json` exists in `assets/production-planning-agent/`
