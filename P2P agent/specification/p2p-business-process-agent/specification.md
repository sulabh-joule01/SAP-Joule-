# Specification: p2p-business-process-agent

> **Guidelines**: Read all applicable guidelines before executing ANY tasks below:
> - [guidelines.md](../guidelines.md) — Universal execution rules
> - [guidelines-agent.md](../guidelines-agent.md) — Universal agent patterns
> - [guidelines-agent-python.md](../guidelines-agent-python.md) — Python implementation details
> - [guidelines-agent-skills.md](../guidelines-agent-skills.md) — Runtime skills patterns
> - [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) — MCP integration patterns

---

## Basic Setup

- [ ] Read `product-requirements-document.md` and `intent.md` at the solution root
- [ ] Bootstrap agent code in `assets/p2p-business-process-agent/` using the `sap-agent-bootstrap` skill (invoke from inside `assets/p2p-business-process-agent/`, use copy commands)
- [ ] Install dependencies, validate the agent starts and responds at `/.well-known/agent.json`

---

## Runtime Skills

The P2P agent requires runtime skills for complex multi-step workflows with approval routing and domain-specific business rules. Create the following skills:

- [ ] Create `assets/p2p-business-process-agent/app/skills/purchase-requisition-management/SKILL.md` — step-by-step instructions for PR validation, duplicate detection, budget check, and approval routing by value threshold
- [ ] Create `assets/p2p-business-process-agent/app/skills/purchase-order-management/SKILL.md` — PO creation workflow, price/quantity comparison vs approved quotation, supplier validation, delivery monitoring
- [ ] Create `assets/p2p-business-process-agent/app/skills/invoice-verification/SKILL.md` — 3-way match logic (PO + GR + Invoice), duplicate invoice detection rules, exception routing, blocked invoice handling; never release payment autonomously
- [ ] Create `assets/p2p-business-process-agent/app/skills/goods-receipt-management/SKILL.md` — GR comparison vs PO, partial/over/under delivery detection, exception workflow creation, overdue delivery notification rules
- [ ] Create `assets/p2p-business-process-agent/app/skills/supplier-data-management/SKILL.md` — supplier record retrieval, mandatory field validation, duplicate detection, banking detail change rules (enhanced verification required), cross-system consistency checks
- [ ] Create `assets/p2p-business-process-agent/app/skills/cross-system-governance/SKILL.md` — data inconsistency detection across systems, authoritative source determination, correction recommendation, approval-gated synchronisation, audit log structure

---

## Project-Specific Tasks

### A. Agent System Prompt and Persona

- [ ] Configure the agent system prompt in `assets/p2p-business-process-agent/app/agent.py` with the P2P agent role, governance model (7 levels: Read → Validate → Recommend → Approve → Execute → Verify → Audit), and the following guardrails:
  - Never delete business or master data
  - Never bypass approval workflows
  - Never release payments autonomously
  - Never modify financial transactions without authorisation
  - Never overwrite valid information without approval
  - Never assume missing business information
  - Never report success without confirming the target system result
  - Always set page size parameter to max 100 on paginated tool calls
  - Relay tool errors verbatim without embellishment
- [ ] Include instructions to load the appropriate runtime skill for each user request type (PR management, PO management, invoice verification, GR management, supplier data, cross-system governance)

### B. Purchase Requisition Management

- [ ] Implement tool-based retrieval of purchase requisitions from S/4HANA using CE_PURCHASEREQUISITION_0001 MCP tools
- [ ] Implement PR validation logic: mandatory fields (material, quantity, plant, purchasing organisation, delivery date), duplicate detection, budget availability check
- [ ] Implement approval routing: if PR value exceeds configured threshold, route for additional approval before allowing PO creation
- [ ] Implement PR create and update operations (via MCP tools only, after human approval)
- [ ] Confirm successful PR creation/update in S/4HANA before reporting success to user

### C. Purchase Order Management

- [ ] Implement PO retrieval and status monitoring using CE_PURCHASEORDER_0001 and API_PURCHASEORDER_PROCESS_SRV MCP tools
- [ ] Implement PO creation from approved requisition with validation: supplier, material, pricing, quantities, currency, payment terms
- [ ] Implement price comparison vs approved quotation — flag discrepancies as pricing exceptions
- [ ] Implement quantity validation — if quantities exceed approved limits, route for approval
- [ ] Monitor delivery dates and order confirmations; notify purchasing team for overdue orders
- [ ] Confirm successful PO creation in S/4HANA before reporting success

### D. Goods Receipt Monitoring

- [ ] Implement GR retrieval from S/4HANA using SSPOPENITMGOODSRECEIPT_0001 MCP tools
- [ ] Implement GR vs PO quantity comparison: detect partial deliveries, overdeliveries, underdeliveries
- [ ] Create exception workflow for discrepancies: route to responsible purchasing team with details
- [ ] Detect overdue deliveries and generate automated notifications
- [ ] Update delivery completion status when GR is fully matched

### E. Invoice Verification and 3-Way Matching

- [ ] Implement supplier invoice retrieval from S/4HANA using API_SUPPLIERINVOICE_PROCESS_SRV MCP tools
- [ ] Implement 3-way match logic: compare PO quantities/prices, GR quantities, and invoice quantities/prices/taxes
- [ ] Detect duplicate invoices (same supplier, same amount, same reference) — stop processing immediately when duplicate found
- [ ] Route blocked or mismatched invoices to AP Specialist for review — never release payment autonomously
- [ ] Monitor invoice approval and payment status — provide status updates on request

### F. Supplier and Material Master Data Management

- [ ] Implement supplier/business partner data retrieval from S/4HANA
- [ ] Validate mandatory supplier information: name, address, tax number, payment terms, purchasing organisation assignment
- [ ] Detect duplicate supplier records — recommend consolidation through authorised process
- [ ] Flag banking information changes for enhanced verification and mandatory human approval
- [ ] Implement material master retrieval and validation: description, unit of measure, material group, plant, purchasing data
- [ ] Detect duplicate or incomplete material records; recommend corrective actions

### G. Cross-System Data Consistency Governance

- [ ] Implement cross-system inconsistency detection for supplier, material, PO, and invoice data across S/4HANA and external systems (Ariba, Salesforce, Coupa via Integration Suite integration points)
- [ ] For each detected inconsistency: identify affected business object, source and target systems, nature of inconsistency, authoritative source, and recommended correction
- [ ] Present inconsistency report to user and await explicit approval before executing any synchronisation
- [ ] Never automatically overwrite conflicting records

### H. Approval Workflow and Audit Logging

- [ ] Implement structured audit log for every business operation capturing: workflow ID, transaction ID, source/target systems, business object, document reference, operation type, original values, proposed values, validation results, business rules applied, approval status, approver, execution status, integration status, error messages, corrective actions, timestamp
- [ ] Distinguish between proposed, approved, executed, failed, and verified operation states in all log entries
- [ ] Implement approval routing mechanism: present proposed changes with business justification, await human confirmation before executing

---

## MCP API Integration

```
MCP API: sap.s4:apiResource:CE_PURCHASEREQUISITION_0001:v1
MCP tool scope: read-write
Resources in scope: PurchaseRequisition, PurchaseRequisitionItem, PurchaseRequisitionItemDeliveryAddress
```

```
MCP API: sap.s4:apiResource:CE_PURCHASEORDER_0001:v1
MCP tool scope: read-write
Resources in scope: PurchaseOrder, PurchaseOrderItem, PurchaseOrderScheduleLine
```

```
MCP API: sap.s4:apiResource:API_PURCHASEREQ_PROCESS_SRV:v1
MCP tool scope: read-write
Resources in scope: A_PurchaseRequisitionHeader, A_PurchaseRequisitionItem
```

```
MCP API: sap.s4:apiResource:API_PURCHASEORDER_PROCESS_SRV:v1
MCP tool scope: read-write
Resources in scope: A_PurchaseOrder, A_PurchaseOrderItem, A_PurchaseOrderScheduleLine
```

```
MCP API: sap.s4:apiResource:API_SUPPLIERINVOICE_PROCESS_SRV:v1
MCP tool scope: read-write
Resources in scope: A_SupplierInvoice, A_SupplierInvoiceItem, A_SupplierInvoiceTax
```

```
MCP API: sap.s4:apiResource:SSPOPENITMGOODSRECEIPT_0001:v1
MCP tool scope: read-only
Resources in scope: GoodsReceiptConfirmation, GoodsReceiptItem
```

---

## Business Instrumentation

- [ ] Implement business step instrumentation for all 5 milestones from the PRD using structured logging and OpenTelemetry spans:
  - `M1`: Requisition and PO Management — `M1.achieved: purchase order management operational` / `M1.missed: purchase order management step did not complete`
  - `M2`: Supplier and Material Data — `M2.achieved: supplier and material data management operational` / `M2.missed: supplier/material data management step did not complete`
  - `M3`: Goods Receipt Monitoring — `M3.achieved: goods receipt monitoring operational` / `M3.missed: goods receipt monitoring did not complete`
  - `M4`: Invoice Verification — `M4.achieved: invoice verification operational` / `M4.missed: invoice verification did not complete`
  - `M5`: Cross-System Consistency Governance — `M5.achieved: cross-system consistency governance operational` / `M5.missed: cross-system consistency step did not complete`
- [ ] Extract business logic from `stream()` into plain async helper methods to avoid `GeneratorExit` context errors with OpenTelemetry spans
- [ ] Verify `bootstrap(app)` is called after `app = server.build()` in `main.py`

---

## MCP Tool Integration

- [ ] Verify `api-specs/` exists at `specification/p2p-business-process-agent/api-specs/` with all 6 downloaded EDMX files:
  - `CE_PURCHASEREQUISITION_0001.edmx`
  - `CE_PURCHASEORDER_0001.edmx`
  - `API_PURCHASEREQ_PROCESS_SRV.edmx`
  - `API_PURCHASEORDER_PROCESS_SRV.edmx`
  - `API_SUPPLIERINVOICE_PROCESS_SRV.edmx`
  - `SSPOPENITMGOODSRECEIPT_0001.edmx`
- [ ] Invoke `mcp-translation-file` skill for each EDMX file to generate MCP translation files in `specification/p2p-business-process-agent/mcps/<api-spec-stem>/`
- [ ] Invoke `setup-solution` skill to create solution.yaml, asset.yaml, and register MCP server assets for all translation files
- [ ] Wire MCP tool loading in `agent.py` using `get_mcp_tools()` from the `mcp_tools` module
- [ ] Add all MCP server dependencies to `asset.yaml` under `requires` using exact ORD IDs from generated assets
- [ ] Generate `mcp-mock.json` using the `mcp-mock-config` skill (required before tests)

---

## Testing

- [ ] `conftest.py` sets `IBD_TESTING=true` only
- [ ] Write unit tests in `assets/p2p-business-process-agent/tests/` — one per MCP tool integration (PR retrieval, PO creation, invoice matching, GR comparison, supplier validation, audit logging)
- [ ] Write one integration test for end-to-end 3-way match flow with mocked LLM and mocked MCP responses
- [ ] Write one integration test for approval gating — verify agent waits for human approval before executing write operations
- [ ] Run `pytest` from `assets/p2p-business-process-agent/` (no args) — coverage ≥ 70%
- [ ] Run `pytest` again from `assets/p2p-business-process-agent/` to generate final `test_report.json`
- [ ] Verify `test_report.json` exists in `assets/p2p-business-process-agent/`
