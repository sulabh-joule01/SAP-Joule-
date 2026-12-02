# Specification: business-insights-rule-engine-agent-extension

> **Guidelines**: Read [guidelines.md](../guidelines.md) and [guidelines-agent-extension.md](../guidelines-agent-extension.md) before executing ANY tasks below. Follow all constraints described there throughout execution.

## Basic Setup

- [x] Read the project input (`product-requirements-document.md`, `intent.md`)
- [x] Confirm the base agent to extend: `sap.agtanbia:agent:analytical-business-insights-agent:v1`

## Feature Flag Check

- [x] Run Step 0 from `execution.md` (agent-extension skill) to retrieve feature flags for the base agent:
  - `enable_agent_extension_mcp_server` — if `true`, include `tools` sections in `extension.yaml`
  - `enable_agent_extension_n8n_hooks` — this extension does not use n8n hooks; skip hook wiring
- [x] Record flag values before proceeding; treat any retrieval failure as `false`
  - `enable_agent_extension_mcp_server` = **false** → tools section omitted
  - `enable_agent_extension_n8n_hooks` = **false** → hooks section omitted

## MCP Server Generation — Finance Domain
> **SKIPPED**: `enable_agent_extension_mcp_server=false` — MCP server generation is disabled.
> API specs have been downloaded to `specification/business-insights-rule-engine-agent-extension/api-specs/`
> and can be used to generate MCP servers when the flag is enabled.

### Journal Entry Item MCP Server
- [x] ~~Invoke `mcp-translation-file` skill~~ — SKIPPED (mcp_server flag=false)
  - API spec: `specification/business-insights-rule-engine-agent-extension/api-specs/API_JOURNALENTRYITEMBASIC_SRV.edmx`
  - API ORD ID: `sap.s4:apiResource:API_JOURNALENTRYITEMBASIC_SRV:v1`
  - API type: `edmx`
- [x] MCP tool scope: `read-only`
- [x] Resources in scope: `A_JournalEntryItem`

### GL Account Line Items MCP Server
- [x] ~~Invoke `mcp-translation-file` skill~~ — SKIPPED (mcp_server flag=false)
- [x] MCP tool scope: `read-only`; Resources: `A_GLAccountLineItem`

### Trial Balance MCP Server
- [x] ~~Invoke `mcp-translation-file` skill~~ — SKIPPED (mcp_server flag=false)
- [x] MCP tool scope: `read-only`; Resources: `C_TrialBalance`

### Financial Planning Entry Item MCP Server
- [x] ~~Invoke `mcp-translation-file` skill~~ — SKIPPED (mcp_server flag=false)
- [x] MCP tool scope: `read-only`; Resources: `A_FinPlanningEntryItem`

### Accounting Document MCP Server
- [x] ~~Invoke `mcp-translation-file` skill~~ — SKIPPED (mcp_server flag=false)
- [x] MCP tool scope: `read-only`; Resources: `A_OplAcctgDocItemCube`

### Cost Center MCP Server
- [x] ~~Invoke `mcp-translation-file` skill~~ — SKIPPED (mcp_server flag=false)
- [x] MCP tool scope: `read-only`; Resources: `A_CostCenter, A_CostCenterText`

### Profit Center MCP Server
- [x] ~~Invoke `mcp-translation-file` skill~~ — SKIPPED (mcp_server flag=false)
- [x] MCP tool scope: `read-only`; Resources: `A_ProfitCenter, A_ProfitCenterText`

### Statistical Key Figure MCP Server
- [x] ~~Invoke `mcp-translation-file` skill~~ — SKIPPED (mcp_server flag=false)
- [x] MCP tool scope: `read-only`; Resources: `A_StatisticalKeyFigure`

### Group Reporting Transaction Data MCP Server
- [x] ~~Invoke `mcp-translation-file` skill~~ — SKIPPED (mcp_server flag=false)
- [x] MCP tool scope: `read-only`; Resources: `A_GRTransactionData`

## MCP Server Generation — Procurement Domain

### Purchase Order MCP Server
- [x] ~~Invoke `mcp-translation-file` skill~~ — SKIPPED (mcp_server flag=false)
- [x] MCP tool scope: `read-only`; Resources: `A_PurchaseOrder, A_PurchaseOrderItem`

### Supplier Invoice MCP Server
- [x] ~~Invoke `mcp-translation-file` skill~~ — SKIPPED (mcp_server flag=false)
- [x] MCP tool scope: `read-only`; Resources: `A_SupplierInvoice, A_SupplierInvoiceItem`

## MCP Server Generation — Sales Domain

### Sales Order MCP Server
- [x] ~~Invoke `mcp-translation-file` skill~~ — SKIPPED (mcp_server flag=false)
- [x] MCP tool scope: `read-only`; Resources: `A_SalesOrder, A_SalesOrderItem`

## MCP Server Generation — Inventory Domain

### Material Stock MCP Server
- [x] ~~Invoke `mcp-translation-file` skill~~ — SKIPPED (mcp_server flag=false)
- [x] MCP tool scope: `read-only`; Resources: `A_MatlStkInAcctMod`

### Physical Inventory Document MCP Server
- [x] ~~Invoke `mcp-translation-file` skill~~ — SKIPPED (mcp_server flag=false)
- [x] MCP tool scope: `read-only`; Resources: `A_PhysInventoryDocHeader, A_PhysInventoryDocItem`

## MCP Server Generation — Production Domain

### Production Order MCP Server
- [x] ~~Invoke `mcp-translation-file` skill~~ — SKIPPED (mcp_server flag=false)
- [x] MCP tool scope: `read-only`; Resources: `A_ProductionOrder, A_ProductionOrderItem, A_ProductionOrderOperation`

## Solution Setup

- [x] Invoke `setup-solution` skill — `solution.yaml` and `asset.yaml` created
- [x] `solution.yaml` lists `./assets/business-insights-rule-engine-agent-extension/asset.yaml`

## Agent Extension Creation

- [x] `extension.yaml` and `asset.yaml` generated in `assets/business-insights-rule-engine-agent-extension/`
- [x] The `extension.yaml` includes:

  - [x] Instructions: Business Rule Engine, KPI monitoring, variance analysis, anomaly detection, RCA, alert generation, corrective action recommendations, milestone logging, guardrails — all defined in `extension.yaml`
  - [x] Tools: SKIPPED (`enable_agent_extension_mcp_server=false`)
  - [x] Hooks: SKIPPED (`enable_agent_extension_n8n_hooks=false`)

- [x] `asset.yaml` includes:
  - `requires` entry for base agent: `ordId: sap.agtanbia:agent:analytical-business-insights-agent:v1`, `kind: agent`, `version: "1.0.0"`

## Final Validation

**MCP Servers**: SKIPPED — `enable_agent_extension_mcp_server=false`

**Agent Extension**:
- [x] `assets/business-insights-rule-engine-agent-extension/extension.yaml` — `instruction` populated with Business Rule Engine, KPI monitoring, variance analysis, anomaly detection, RCA, alert generation, corrective actions, milestone logging, and guardrails
- [x] `assets/business-insights-rule-engine-agent-extension/asset.yaml` — `requires` has base agent entry (`kind: agent`, `ordId: sap.agtanbia:agent:analytical-business-insights-agent:v1`, `version: "1.0.0"`)
- [x] `solution.yaml` lists `./assets/business-insights-rule-engine-agent-extension/asset.yaml`
- [x] All YAML files are well-formed (validated with PyYAML)
