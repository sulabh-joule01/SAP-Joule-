# Specification: material-master-governance-agent

> **Guidelines**: Read all applicable guidelines before executing ANY tasks below:
> - [guidelines.md](../guidelines.md) — Universal execution rules
> - [guidelines-agent.md](../guidelines-agent.md) — Universal agent patterns
> - [guidelines-agent-python.md](../guidelines-agent-python.md) — Python implementation details
> - [guidelines-agent-skills.md](../guidelines-agent-skills.md) — Runtime skills patterns
> - [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) — MCP integration patterns

---

## API Integrations (Step 2b — OData, no MCP servers)

Five SAP S/4HANA OData APIs are integrated via MCP translation files (Path A — no existing MCP servers found).

API spec files are located at:
- `specification/material-master-governance-agent/api-specs/API_PRODUCT_SRV.edmx`
- `specification/material-master-governance-agent/api-specs/API_CLFN_PRODUCT_SRV.edmx`
- `specification/material-master-governance-agent/api-specs/API_QUALITYINFORECORD_SRV.edmx`
- `specification/material-master-governance-agent/api-specs/API_INFORECORD_PROCESS_SRV.edmx`
- `specification/material-master-governance-agent/api-specs/API_MATERIAL_STOCK_SRV.edmx`

```
MCP API: sap.s4:apiResource:API_PRODUCT_SRV:v1
MCP tool scope: read-only
Resources in scope: A_Product, A_ProductPlant, A_ProductStorageLocation, A_ProductPlantMRPArea, A_ProductValuation, A_ProductDescription, A_ProductBasicText, A_ProductSalesDelivery, A_ProductPurchase, A_ProductPlantQualityMgmt
```

```
MCP API: sap.s4:apiResource:API_CLFN_PRODUCT_SRV:v1
MCP tool scope: read-only
Resources in scope: A_ClfnProduct, A_ClfnProductClass, A_ClfnProductCharc, A_ClfnProductCharcValue
```

```
MCP API: sap.s4:apiResource:API_QUALITYINFORECORD_SRV:v1
MCP tool scope: read-only
Resources in scope: A_QualityInfoRecord
```

```
MCP API: sap.s4:apiResource:API_INFORECORD_PROCESS_SRV:v1
MCP tool scope: read-only
Resources in scope: A_PurchasingInfoRecord, A_PurchasingInfoRecordValidity
```

```
MCP API: sap.s4:apiResource:API_MATERIAL_STOCK_SRV:v1
MCP tool scope: read-only
Resources in scope: A_MatlStkInAcctMod
```

---

## Basic Setup

- [ ] Read the project input: `product-requirements-document.md` and `intent.md`
- [ ] Bootstrap agent code in `assets/material-master-governance-agent/` using instructions from the `sap-agent-bootstrap` skill (invoke from inside `assets/material-master-governance-agent/`, use copy commands — do NOT create files manually)
- [ ] Install dependencies, validate the agent starts and responds at `/.well-known/agent.json`

---

## Runtime Skills

The governance complexity of this agent requires three runtime skills to avoid bloating the system prompt:

- [ ] Create `assets/material-master-governance-agent/app/skills/data-validation/SKILL.md` — multi-step field validation workflow across 12 data domains (material number/description, material type/group, units of measure, product hierarchy, classification, weight/dimensions, purchasing data, plant/storage, MRP parameters, valuation/accounting, batch management, country-specific attributes). Include mandatory-vs-conditional field logic and country rules for FI, SE, DE, FR.
- [ ] Create `assets/material-master-governance-agent/app/skills/data-validation/references/field-rules.md` — global field validation rules table: field name, mandatory/conditional flag, valid formats, applicable countries/plants, responsible data owner role.
- [ ] Create `assets/material-master-governance-agent/app/skills/data-validation/references/country-rules.md` — country-specific attribute requirements for Finland, Sweden, Germany and France (VAT number formats, local description requirements, weight/dimension units, etc.).
- [ ] Create `assets/material-master-governance-agent/app/skills/change-request/SKILL.md` — multi-step workflow for material creation requests (collect mandatory fields → duplicate check → business rule validation → prepare proposal → present to approver → gate on explicit human approval before any execution) and update requests (retrieve existing → compare fields → impact assessment → prepare change request → gate on approval → re-gate if changes are modified post-approval).
- [ ] Create `assets/material-master-governance-agent/app/skills/change-request/references/approval-checklist.md` — checklist of mandatory information required before a creation or update request is submitted to an approver. Includes: material type mandatory fields, organisational scope fields, duplicate check criteria, impacted plants/countries list.
- [ ] Create `assets/material-master-governance-agent/app/skills/governance-reporting/SKILL.md` — structured report generation workflow for: data quality exception reports (table format: material number, affected field, country/plant, issue type, business impact, applicable rule, priority, recommended correction, responsible data owner), governance gap analysis, cross-country comparison tables, and synchronisation status reports.
- [ ] Create `assets/material-master-governance-agent/app/skills/governance-reporting/references/report-templates.md` — markdown table templates for each report type: exception report, quality score summary, duplicate candidates list, cross-country inconsistency matrix, approval audit trail.

---

## Project-Specific Tasks

### R01 — Material Master Data Retrieval

- [ ] Implement system prompt instruction: agent MUST use MCP tools to retrieve data — never fabricate or invent material records; relay tool errors verbatim; set page size `top` to maximum 100 on all list tool calls
- [ ] Wire MCP tool calls to retrieve full material master data: Product Master (general data, plant data, storage locations, MRP areas, valuation, descriptions, sales delivery, purchasing, quality management views)
- [ ] Wire MCP tool calls to retrieve product classification attributes and characteristics from Classification API
- [ ] Wire MCP tool calls to retrieve quality info records per material/plant from Quality Info Record API
- [ ] Wire MCP tool calls to retrieve purchasing info records per material/vendor from Purchasing Info Record API
- [ ] Wire MCP tool calls to retrieve material stock levels per plant/storage location from Material Stock API
- [ ] Implement scope filtering: agent accepts material number, plant code, company code, country code or wildcard scope as input parameters
- [ ] Implement graceful partial-failure handling: if one API call fails, agent continues with available data and explicitly reports which data domains could not be retrieved

### R02 — Field Validation Across 12 Data Domains

- [ ] Implement `validate_material_data` agent tool that loads the `data-validation` runtime skill and applies field-level checks across all 12 data domains: material number format, description length/language, material type assignment, material group assignment, base and alternative UoM validity, product hierarchy depth, classification completeness, weight/dimension/volume consistency, purchasing data completeness, plant/storage location data, MRP parameters (type, lot size, reorder point), valuation class and price control, batch management flag, country-specific attributes
- [ ] Implement conditional field logic: e.g. if batch management is active (`X`), validate batch classification exists; if MRP type is `PD`, validate planned delivery time is set
- [ ] Each validation finding must include: material number, affected field, country/plant, issue type (MISSING / INVALID / INCONSISTENT / FORMAT_ERROR), business impact description, applicable rule reference, priority (HIGH / MEDIUM / LOW), recommended correction, responsible data owner role
- [ ] Implement country-specific rules (loaded from `data-validation/references/country-rules.md`): FI VAT format, SE description language requirement, DE DIN standard weight units, FR legal description requirement

### R03 — Six-Dimension Data Quality Scoring

- [ ] Implement `score_data_quality` agent tool that calculates a composite data quality score (0–100) for a material or scope
- [ ] Implement scoring across six dimensions with equal default weight (each worth up to ~16.7 points, configurable):
  - **Completeness** (0–100): % of mandatory fields populated
  - **Accuracy** (0–100): % of fields with valid values matching domain rules
  - **Consistency** (0–100): % of fields consistent across plants/countries for the same material
  - **Validity** (0–100): % of fields conforming to format, range and reference data constraints
  - **Uniqueness** (0–100): inverse of duplicate likelihood score (0 = definite duplicate, 100 = unique)
  - **Timeliness** (0–100): based on last-change date vs. review frequency policy (flag if unchanged > 2 years)
- [ ] Implement risk classification: score ≥ 80 = LOW risk (green), 60–79 = MEDIUM risk (amber), < 60 = HIGH risk (red)
- [ ] Scoring output must include: per-dimension score, composite score, risk classification, methodology explanation, dimension-level finding summary
- [ ] Support scoring at: single material level, plant level, country level, business unit level, full scope

### R04 — Duplicate Detection and Cross-Country Inconsistency Analysis

- [ ] Implement `detect_duplicates` agent tool that compares material records for duplicate candidates using:
  - Exact match on EAN/UPC international article number
  - Fuzzy description match (flag if > 85% similar across different material numbers)
  - Same material group + same base unit of measure + same weight/dimension profile
- [ ] Each duplicate candidate must be reported with: material numbers compared, matching criteria hit, similarity confidence (HIGH / MEDIUM / LOW), recommended action
- [ ] Implement cross-country inconsistency detection: for the same material number, compare field values across all plants and countries; flag fields where values differ and the difference is not explained by a legitimate local rule
- [ ] Distinguish legitimate local variation (e.g. local description in Finnish vs. German) from actual errors (e.g. different base unit of measure for the same physical product across plants)
- [ ] Cross-country inconsistency output must include: material number, field name, country A value, country B value, expected alignment rule, inconsistency type (LEGITIMATE_LOCAL / DATA_ERROR / GOVERNANCE_GAP)

### R05 — Business Rules and Governance Policy Evaluation

- [ ] Implement business rule evaluation as part of `validate_material_data`: load rules from `data-validation/references/field-rules.md` skill resource
- [ ] Naming convention checks: material descriptions must follow approved format (e.g. `[TYPE] [NOUN] [MODIFIER] [SPEC]`); flag violations
- [ ] Unit of measure standard checks: validate that base UoM is from the approved list for the material type/group
- [ ] Classification completeness checks: validate that classification class and all mandatory characteristics are assigned for the material type
- [ ] Organisational assignment checks: validate that all required plant views are maintained for each plant the material is assigned to
- [ ] If a business rule reference is missing or the applicable rule is not defined: report as GOVERNANCE_GAP — do NOT invent a rule or assume a correct value
- [ ] If a data owner is not defined for a field or org unit: report as OWNERSHIP_GAP — do NOT assume ownership

### R06 — Material Creation Request Preparation

- [ ] Implement `prepare_creation_request` agent tool that loads the `change-request` runtime skill
- [ ] Step 1 — Business requirement gathering: agent asks clarifying questions to identify business objective, affected business process, countries/plants/departments, material type, mandatory and optional attributes, source of truth, data owners
- [ ] Step 2 — Mandatory field collection: agent collects all mandatory fields for the specified material type and organisational scope (use `change-request/references/approval-checklist.md` as reference)
- [ ] Step 3 — Duplicate check: agent invokes `detect_duplicates` before proceeding; if HIGH-confidence duplicates exist, present them to the user and halt until user confirms they are not duplicates
- [ ] Step 4 — Business rule validation: agent validates all proposed field values against `data-validation` rules before presenting the request
- [ ] Step 5 — Request assembly: agent produces a structured creation proposal in table format with all field values, validation results and duplicate check outcome
- [ ] Step 6 — Approval gate: agent presents the creation request to the user for review and explicitly states it will NOT create the material until the user provides explicit written approval ("I approve" or equivalent)
- [ ] Hard constraint: agent MUST NOT proceed to execution without reading back a clear explicit approval from the user in the current conversation turn

### R07 — Material Update Request Preparation

- [ ] Implement `prepare_update_request` agent tool that loads the `change-request` runtime skill
- [ ] Step 1 — Retrieve existing material: agent retrieves current field values for the material using MCP read tools
- [ ] Step 2 — Change identification: agent identifies which fields the user wants to change
- [ ] Step 3 — Side-by-side comparison: agent produces a comparison table showing current value vs. proposed value for each changed field
- [ ] Step 4 — Impact assessment: agent identifies all countries, plants and business functions affected by the proposed changes (e.g. changing base UoM impacts all plant MRP parameters, purchasing info records and open orders)
- [ ] Step 5 — Business rule validation: agent validates all proposed new values against governance rules
- [ ] Step 6 — Change request assembly: agent produces a complete structured change request with comparison table, impact assessment and validation results
- [ ] Step 7 — Approval gate: agent presents the change request and explicitly states it will NOT execute until explicit written approval is received
- [ ] Re-approval rule: if the user modifies any proposed value after a previous approval has been given, agent resets the approval gate and requires a new explicit approval before execution

### R08 — Approval Verification and Governed Execution

- [ ] Implement `execute_approved_change` agent tool — this is the ONLY tool that performs write operations
- [ ] Approval verification: before execution, agent re-reads the user's explicit approval statement from the conversation, verifies it matches the exact change request version presented (no modifications), and logs the approval reference
- [ ] Execution: agent submits the creation or update through the authorised SAP MDG workflow or API endpoint (MCP tool — no direct HTTP calls)
- [ ] Save confirmation: agent reads the system response and confirms SAP returned a success status with a material number or change document number; if not, agent reports failure and does NOT assume success
- [ ] Hard prohibition: agent MUST NEVER delete any material master record — no delete tool is provided and any user request to delete must be rejected with an explanation
- [ ] Hard prohibition: agent MUST NEVER execute a change that has not received explicit written approval in the current conversation
- [ ] Hard prohibition: agent MUST NEVER attempt to bypass SAP authorisations — if the MDG API returns an authorisation error, agent reports it verbatim
- [ ] Audit trail: agent logs: approval text received, timestamp, change request version, execution outcome, SAP confirmation reference

### R09 — Connected System Synchronisation and Verification

- [ ] Implement `verify_synchronisation` agent tool that triggers post-execution synchronisation to connected systems
- [ ] After a confirmed SAP save, agent invokes synchronisation for each registered connected system (list of target systems is configurable in a skill resource file)
- [ ] Agent reads synchronisation confirmation from each target system; if confirmation is not received, the system is flagged as SYNC_FAILED
- [ ] Synchronisation report must include: material number, target system name, sync status (SUCCESS / FAILED / PENDING), error message if applicable, timestamp
- [ ] Hard constraint: agent MUST NOT assume synchronisation succeeded without an explicit system confirmation response — silence or timeout = SYNC_FAILED
- [ ] Create `assets/material-master-governance-agent/app/skills/change-request/references/connected-systems.md` — placeholder list of connected systems to synchronise after approval; to be populated with actual system names during deployment configuration

### R10 — Exception Reporting and Governance Gap Analysis

- [ ] Implement exception report generation that loads the `governance-reporting` runtime skill
- [ ] Overall quality report structure: overall quality score, per-dimension scores, risk distribution (HIGH/MEDIUM/LOW record counts), top 10 issues by priority
- [ ] Exception table (per finding): material number | affected field | country/plant | issue type | business impact | applicable rule | priority | recommended correction | responsible data owner
- [ ] Issue classification: each finding must be tagged as CONFIRMED_ERROR, POTENTIAL_ISSUE or RECOMMENDATION
- [ ] Governance gap section: list all rules that are missing or undefined, fields with no assigned data owner, processes with no defined approval path
- [ ] Cross-country comparison table: material number | field | FI value | SE value | DE value | FR value | alignment status
- [ ] Pending approvals section: list all creation/update requests that have been prepared but not yet approved
- [ ] Synchronisation status section: list all recent sync operations with status per connected system
- [ ] All reports use the markdown table templates from `governance-reporting/references/report-templates.md`

---

## Business Instrumentation

- [ ] Implement business step instrumentation for all 9 milestones from the PRD using structured logging and OpenTelemetry spans. Extract all business logic from `stream()` into plain async helper methods to avoid `GeneratorExit` context errors with `tracer.start_as_current_span`. Use decorator form on regular async methods and context manager form inside non-generator async functions only.

  - `M1.achieved: material master data retrieved successfully for scope=[scope], record_count=[n]`
  - `M1.missed: data retrieval failed or returned no records for scope=[scope], reason=[error]`
  - `M2.achieved: field validation completed, issues_found=[n], domains_checked=[list]`
  - `M2.missed: validation did not complete, reason=[error]`
  - `M3.achieved: duplicate_candidates=[n], cross_country_inconsistencies=[n]`
  - `M3.missed: duplicate/inconsistency detection did not complete, reason=[error]`
  - `M4.achieved: quality scoring completed, composite_score=[n], high_risk_records=[n]`
  - `M4.missed: quality scoring did not complete, reason=[error]`
  - `M5.achieved: exception report generated, exceptions=[n], governance_gaps=[n]`
  - `M5.missed: exception report not generated, reason=[error]`
  - `M6.achieved: creation request prepared for material=[description], approver=[role], pending_approval=true`
  - `M6.missed: creation request preparation incomplete, missing_fields=[list], reason=[error]`
  - `M7.achieved: update request prepared for material=[number], changed_fields=[n], impacted_plants=[list], pending_approval=true`
  - `M7.missed: update request preparation incomplete, reason=[error]`
  - `M8.achieved: change executed and confirmed by SAP, material=[number], change_type=[create|update], approval_ref=[id]`
  - `M8.missed: execution failed or SAP did not confirm save, material=[number], reason=[error]`
  - `M9.achieved: synchronisation complete, systems_synced=[list], material=[number]`
  - `M9.missed: synchronisation incomplete, failed_systems=[list], material=[number], reason=[error]`

- [ ] Verify `bootstrap(app)` is called after `app = server.build()` in `main.py`

---

## MCP Tool Integration

> Read [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) — Path A applies: api-specs exist, no MCP servers.

- [ ] Verify `specification/material-master-governance-agent/api-specs/` contains all 5 EDMX files
- [ ] Invoke `mcp-translation-file` skill for each of the 5 API spec files:
  - `API_PRODUCT_SRV.edmx` → ORD ID `sap.s4:apiResource:API_PRODUCT_SRV:v1`
  - `API_CLFN_PRODUCT_SRV.edmx` → ORD ID `sap.s4:apiResource:API_CLFN_PRODUCT_SRV:v1`
  - `API_QUALITYINFORECORD_SRV.edmx` → ORD ID `sap.s4:apiResource:API_QUALITYINFORECORD_SRV:v1`
  - `API_INFORECORD_PROCESS_SRV.edmx` → ORD ID `sap.s4:apiResource:API_INFORECORD_PROCESS_SRV:v1`
  - `API_MATERIAL_STOCK_SRV.edmx` → ORD ID `sap.s4:apiResource:API_MATERIAL_STOCK_SRV:v1`
- [ ] Invoke `setup-solution` skill to create/register all 5 MCP server assets from the generated translation files
- [ ] Read each generated MCP server `asset.yaml` and extract the exact `ordId` value — use verbatim in the agent's `asset.yaml` `requires` entries (never invent or guess ORD IDs)
- [ ] Wire MCP tool loading in `agent.py` using `get_mcp_tools()` from the `mcp_tools` module — NEVER import directly from `sap_cloud_sdk.agentgateway`, NEVER create direct HTTP clients
- [ ] Add all 5 MCP server dependencies to the agent's `asset.yaml` under `requires` using exact ORD IDs from generated assets
- [ ] Generate `mcp-mock.json` using the `mcp-mock-config` skill (required before tests can run)

---

## Testing

> See [guidelines-agent-python.md](../guidelines-agent-python.md) for Python testing setup.

- [ ] `conftest.py` only sets `IBD_TESTING=true` — this causes the agent to use mock MCP tool results from `mcp-mock.json` during tests
- [ ] Write unit tests in `assets/material-master-governance-agent/tests/` — one per tool:
  - `test_retrieve_product_master.py` — mock MCP product master tool; assert structured material data returned
  - `test_retrieve_classification.py` — mock classification tool; assert characteristic values parsed
  - `test_retrieve_quality_info.py` — mock quality info record tool; assert QM data returned
  - `test_retrieve_purchasing_info.py` — mock purchasing info record tool; assert vendor/price data
  - `test_retrieve_material_stock.py` — mock stock tool; assert stock levels and storage location
  - `test_validate_material_data.py` — provide mock material with known missing/invalid fields; assert findings match expected issues with correct field, country/plant, priority and rule reference
  - `test_score_data_quality.py` — provide mock data with known quality issues; assert composite score and per-dimension scores are within expected range; assert risk classification correct
  - `test_detect_duplicates.py` — provide two mock materials with matching descriptions and EAN; assert HIGH-confidence duplicate candidate returned
  - `test_cross_country_inconsistency.py` — provide same material with different base UoM across two plants; assert INCONSISTENT finding with DATA_ERROR type
  - `test_prepare_creation_request.py` — simulate creation workflow; assert duplicate check invoked, approval gate present, no execution without approval keyword
  - `test_prepare_update_request.py` — simulate update workflow; assert comparison table produced, impact assessment present, re-approval required when changes modified
  - `test_execute_approved_change.py` — assert tool rejects execution without approval text; assert execution proceeds only when approval string is present; mock MDG API response
  - `test_verify_synchronisation.py` — mock connected system confirmation; assert SYNC_FAILED on timeout; assert report includes per-system status
- [ ] Write one integration test `test_full_governance_flow.py`: mock LLM responses and all MCP tools; simulate full flow: retrieve → validate → score → detect duplicates → exception report; assert all 5 M1–M5 milestone logs emitted
- [ ] Run `pytest` from `assets/material-master-governance-agent/` (no args) — if coverage < 70%, add targeted tests
- [ ] Run `pytest` again from `assets/material-master-governance-agent/` (no args) to generate final `test_report.json`
- [ ] Verify `test_report.json` exists in `assets/material-master-governance-agent/`
