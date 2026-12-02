# Specification: order-management-agent

> **Guidelines**: Read all applicable guidelines before executing ANY tasks below:
> - [guidelines.md](../guidelines.md) — Universal execution rules
> - [guidelines-agent.md](../guidelines-agent.md) — Universal agent patterns
> - [guidelines-agent-python.md](../guidelines-agent-python.md) — Python implementation details
> - [guidelines-agent-skills.md](../guidelines-agent-skills.md) — Runtime skills patterns
> - [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) — MCP integration patterns

---

## Basic Setup

- [x] Read the project input (`product-requirements-document.md` and `intent.md` at solution root)
- [x] Bootstrap agent code in `assets/order-management-agent/` using instructions from the `sap-agent-bootstrap` skill (invoke from inside `assets/order-management-agent/`, use copy commands — do NOT create files manually)
- [x] Install dependencies, validate the agent starts and responds at `/.well-known/agent.json`

---

## Runtime Skills

The agent manages a complex multi-step workflow with approval processes, escalation paths, and domain-specific order management rules. The following runtime skill domains are required:

- [ ] Create `assets/order-management-agent/app/skills/order-validation/SKILL.md`:
  - Instructions for validating customer master data, material master data, tax classification, and payment terms
  - Decision tree for identifying and reporting incomplete order fields
  - Escalation rules for missing mandatory data

- [ ] Create `assets/order-management-agent/app/skills/credit-management/SKILL.md`:
  - Credit limit check workflow: retrieve credit exposure, compare to limit, determine block status
  - Rules for routing credit overrides to the responsible Credit Manager for approval
  - Instructions for handling creditworthiness check results

- [ ] Create `assets/order-management-agent/app/skills/material-availability/SKILL.md`:
  - ATP (Available-to-Promise) check workflow: retrieve available quantities and confirmed delivery dates
  - Backorder identification rules and coordination steps with production/procurement
  - Rules for recommending alternative delivery dates and partial deliveries

- [ ] Create `assets/order-management-agent/app/skills/human-approval/SKILL.md`:
  - Controlled transaction list: credit limit overrides, pricing exceptions, master data changes, payment clearing above threshold
  - Approval routing instructions: present transaction summary to responsible manager with Approve / Reject / Request Modification options
  - Rules for executing controlled actions only after approval is recorded
  - Instructions for logging approval decisions with SAP document references

---

## Project-Specific Tasks

### Quotation Retrieval and Conversion (R01)

- [ ] Implement tool call for retrieving sales quotations from SAP S/4HANA using the Sales Quotation API (MCP tool generated from `API_SALES_QUOTATION_SRV.edmx`)
- [ ] Implement logic to filter quotations by approval status and retrieve full header + item data
- [ ] Implement sales order creation from approved quotation data using the Sales Order API (MCP tool generated from `CE_SALESORDER_0001.edmx`)
- [ ] Validate that the created sales order has a valid SAP document number before reporting success
- [ ] Add system prompt instruction: never report successful quotation conversion without a confirmed SAP sales order document number

### Order Validation and Completeness (R02)

- [ ] Implement order completeness check using the Sales Order API — retrieve order and inspect mandatory fields: sold-to party, ship-to party, material number, quantity, delivery date, pricing conditions, payment terms, tax classification
- [ ] Implement cross-validation of customer master data (payment terms, credit control area, tax classification) using the Sales Order API
- [ ] Implement material master data validation (plant assignment, MRP type, unit of measure) using the Sales Order API
- [ ] Report missing or invalid fields with specific field names and correction guidance
- [ ] For international orders: validate currency, Incoterms, and export control data

### Credit Limit Check and Exposure Monitoring (R03)

- [ ] Implement credit master data retrieval using the Credit Management Master Data API (MCP tool generated from `API_CRDTMBUSINESSPARTNER.edmx`)
- [ ] Implement creditworthiness check using the Credit Worthiness SOAP API — note: this is a SOAP API with OpenAPI JSON spec (`CREDITWORTHINESSQUERY_IN`); include in MCP tool scope
- [ ] Compare current credit exposure to credit limit and determine block status
- [ ] If credit blocked: route to Credit Manager for approval via the human approval skill
- [ ] Only proceed with order processing after approval is recorded
- [ ] Add system prompt: never override a credit block without recorded manager approval

### Material Availability and Backorder Management (R04)

- [ ] Implement ATP check using the Sales Order Simulation API (MCP tool generated from `API_SALES_ORDER_SIMULATION_SRV.edmx`)
- [ ] Parse simulation results: confirmed quantities, confirmed delivery dates, backorder quantities per line
- [ ] For backorder lines: generate coordination messages for production planning and procurement
- [ ] Recommend alternative delivery dates and partial delivery options based on simulation results
- [ ] Report complete ATP summary per order line including confirmed/backorder split

### Delivery and Shipment Monitoring (R05)

- [ ] Implement delivery status retrieval for open sales orders using the Sales Order API (delivery sub-entity)
- [ ] Implement shipment status tracking and exception detection
- [ ] Flag deliveries that are delayed beyond confirmed delivery date
- [ ] Provide order-to-cash visibility summary: order status, delivery status, billing status, payment status per sales order

### Billing Document and Accounting Document Creation (R06)

- [ ] Implement billing document creation using the Billing Document API (MCP tool generated from `CE_BILLINGDOCUMENT_0001.edmx`)
- [ ] Present billing creation request to user/manager for confirmation before executing (write operation)
- [ ] After creation: retrieve and report billing document number, accounting document number, and posting date
- [ ] Validate that SAP confirms the billing document creation before reporting success
- [ ] Implement credit memo request creation using the Credit Memo Request API (MCP tool generated from `API_CREDIT_MEMO_REQUEST_SRV.edmx`) for dispute resolution scenarios — requires manager approval

### Payment Monitoring and Clearing (R07)

- [ ] Implement open item monitoring for sales order-related receivables using the Sales Order API (billing status)
- [ ] Implement authorized payment clearing — present clearing request with open item details for manager approval before executing
- [ ] Report cleared document reference, payment amount, and clearing date after settlement
- [ ] Only execute clearing after recorded approval

### Human Approval Routing (R08)

- [ ] Implement approval request handler in the human approval skill: format transaction summary (type, SAP document reference, amounts, reason for approval), present options (Approve / Reject / Request Modification)
- [ ] Log all approval decisions with: approver ID, decision, timestamp, SAP document reference
- [ ] Gate all controlled write operations (credit override, payment clearing, billing creation, credit memo) on recorded approval before executing the SAP action
- [ ] Add guardrail in system prompt: never execute a controlled transaction without a recorded approval decision

### Order-to-Cash Visibility

- [ ] Implement comprehensive order status query: given a sales order ID, return full lifecycle status — order header, credit status, delivery status, billing status, payment/clearing status
- [ ] Format the status as a readable summary with SAP document references at each stage
- [ ] Support querying by customer, date range, and order status filters

---

## API Integrations and MCP Tool Scope

```text
MCP API: sap.s4:apiResource:CE_SALESORDER_0001:v1
MCP tool scope: read-write
Resources in scope: A_SalesOrder, A_SalesOrderItem, A_SalesOrderPartner, A_SalesOrderScheduleLine
```

```text
MCP API: sap.s4:apiResource:API_SALES_QUOTATION_SRV:v1
MCP tool scope: read-only
Resources in scope: A_SalesQuotation, A_SalesQuotationItem
```

```text
MCP API: sap.s4:apiResource:CE_BILLINGDOCUMENT_0001:v1
MCP tool scope: read-write
Resources in scope: BillingDocument, BillingDocumentItem
```

```text
MCP API: sap.s4:apiResource:API_SALES_ORDER_SIMULATION_SRV:v1
MCP tool scope: read-only
Resources in scope: SimulationResult, A_SimulationResultItem
```

```text
MCP API: sap.s4:apiResource:API_CRDTMBUSINESSPARTNER:v1
MCP tool scope: read-only
Resources in scope: A_BusinessPartnerCreditProfile, A_CreditAccountDetails
```

```text
MCP API: sap.s4:apiResource:API_CREDIT_MEMO_REQUEST_SRV:v1
MCP tool scope: read-write
Resources in scope: A_CreditMemoRequest, A_CreditMemoRequestItem
```

---

## Business Instrumentation

- [ ] Implement business step instrumentation for each milestone from the PRD using structured logging and OpenTelemetry spans:
  - **M1 – Quotation Validated and Converted**
    - `M1.achieved: Quotation {quotation_id} converted to Sales Order {sales_order_id} — all validations passed`
    - `M1.missed: Quotation {quotation_id} conversion failed — {reason}`
  - **M2 – Order Completeness and Credit Confirmed**
    - `M2.achieved: Sales Order {sales_order_id} completeness and credit check passed`
    - `M2.missed: Sales Order {sales_order_id} incomplete or credit blocked — escalated to {manager_id}`
  - **M3 – Material Availability Confirmed**
    - `M3.achieved: ATP check complete for Sales Order {sales_order_id} — all lines confirmed`
    - `M3.missed: Sales Order {sales_order_id} has unresolved backorder lines — {details}`
  - **M4 – Delivery and Shipment Monitored**
    - `M4.achieved: Delivery {delivery_id} for Sales Order {sales_order_id} shipped and on track`
    - `M4.missed: Delivery {delivery_id} delayed or exception detected — {reason}`
  - **M5 – Billing and Payment Settled**
    - `M5.achieved: Billing Document {billing_id} posted and payment cleared for Sales Order {sales_order_id}`
    - `M5.missed: Billing or payment settlement failed for Sales Order {sales_order_id} — {reason}`
- [ ] Extract business logic from `stream()` into plain async helper methods to avoid `GeneratorExit` context manager errors with OpenTelemetry
- [ ] Verify `bootstrap(app)` is called after `app = server.build()` in `main.py`

---

## MCP Tool Integration

> Read [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) for complete MCP integration patterns.

- [ ] Verify `api-specs/` directory contains all 6 EDMX files:
  - `CE_SALESORDER_0001.edmx`
  - `API_SALES_QUOTATION_SRV.edmx`
  - `CE_BILLINGDOCUMENT_0001.edmx`
  - `API_SALES_ORDER_SIMULATION_SRV.edmx`
  - `API_CRDTMBUSINESSPARTNER.edmx`
  - `API_CREDIT_MEMO_REQUEST_SRV.edmx`
- [ ] Invoke `mcp-translation-file` skill for each EDMX file in `specification/order-management-agent/api-specs/` to generate MCP translation files in `specification/order-management-agent/mcps/<api-spec-stem>/`
- [ ] Invoke `setup-solution` skill to create/register MCP server assets for all generated translation files
- [ ] Wire MCP tool loading in `agent.py` using `get_mcp_tools()` from the `mcp_tools` module (never import directly from `sap_cloud_sdk.agentgateway`)
- [ ] Add all MCP server dependencies to `asset.yaml` under `requires` — one entry per generated MCP server, using exact ORD IDs from generated `asset.yaml` files
- [ ] Generate `mcp-mock.json` using the `mcp-mock-config` skill (required before tests can run)

---

## Testing

> See [guidelines-agent-python.md](../guidelines-agent-python.md) for Python testing setup and patterns.

- [ ] `conftest.py` only sets `IBD_TESTING=true`
- [ ] Write unit tests in `assets/order-management-agent/tests/` — one per tool, run each immediately after writing:
  - `test_get_sales_quotation.py` — retrieve and parse quotation data
  - `test_create_sales_order.py` — create sales order from quotation (mocked SAP write)
  - `test_validate_order.py` — completeness and master data validation
  - `test_credit_check.py` — credit limit and exposure check
  - `test_atp_check.py` — material availability simulation
  - `test_billing_document.py` — billing document creation (mocked SAP write)
  - `test_credit_memo.py` — credit memo request creation (mocked SAP write)
  - `test_approval_routing.py` — human approval gate logic
  - `test_order_visibility.py` — order-to-cash status query
- [ ] Write one integration test: end-to-end flow from quotation retrieval through billing document creation with mocked LLM and mocked MCP responses
- [ ] Run `pytest` from `assets/order-management-agent/` (no args) — if coverage < 70%, add tests until threshold met
- [ ] Run `pytest` again from `assets/order-management-agent/` (no args) to generate final `test_report.json`
- [ ] Verify `test_report.json` exists in `assets/order-management-agent/`
