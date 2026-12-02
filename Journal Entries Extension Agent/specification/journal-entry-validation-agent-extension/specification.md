# Specification: journal-entry-validation-agent-extension

> **Guidelines**: Read [guidelines.md](../guidelines.md) and [guidelines-agent-extension.md](../guidelines-agent-extension.md) before executing ANY tasks below. Follow all constraints described there throughout execution.

## Basic Setup

- [x] Read `product-requirements-document.md` and `intent.md`
- [x] Confirm base agent: `sap.agtjea:agent:journal-entry-agent:v1`, version `1.0.1`

## Feature Flags

- [x] Check `enable_agent_extension_mcp_server` flag: `jl feature-flags get enable_agent_extension_mcp_server`
  - Expected: `false` — MCP tools section must be omitted from `extension.yaml`
- [x] Check `enable_agent_extension_n8n_hooks` flag: `jl feature-flags get enable_agent_extension_n8n_hooks`
  - Expected: `false` — hooks section must be omitted from `extension.yaml`

## MCP Translation Files (for future MCP readiness)

The following OData API specs have been downloaded for reference. Because `enable_agent_extension_mcp_server` is currently `false`, MCP server assets are NOT created now. When the flag is enabled, re-run the `mcp-translation-file` skill against these specs.

- `specification/journal-entry-validation-agent-extension/api-specs/API_JOURNALENTRYITEMBASIC_SRV.edmx`
  - ORD ID: `sap.s4:apiResource:API_JOURNALENTRYITEMBASIC_SRV:v1`
  - MCP tool scope: read-only
  - Resources in scope: `A_JournalEntryItemBasic`

- `specification/journal-entry-validation-agent-extension/api-specs/API_OPLACCTGDOCITEMCUBE_SRV.edmx`
  - ORD ID: `sap.s4:apiResource:API_OPLACCTGDOCITEMCUBE_SRV:v1`
  - MCP tool scope: read-only
  - Resources in scope: `A_OPLAcctgDocItemCube`

## Extension Instructions Authoring

- [x] Author the `instruction` block in `extension.yaml` covering all five behaviors below:

### R1 — €45 Threshold Approval Gate

- [x] Instruction: Before processing any line item, check whether its amount exceeds €45.
- [x] If ANY line item amount exceeds €45, pause the entire workflow and ask the user: "One or more line items exceed €45. Do you approve proceeding with this journal entry?" Wait for explicit "yes" or "approve" confirmation before continuing.
- [x] If the user does not confirm, halt processing and inform them that the journal entry has not been validated.
- [x] If no line item exceeds €45, continue automatically.
- [x] Log: `M1.achieved: threshold check complete, approval obtained where required` on success; `M1.missed: threshold check did not complete or approval was not received` on halt.

### R2 — Universal Journal Historical Pattern Query

- [x] Instruction: For each line item, query the SAP S/4HANA Universal Journal using the base agent's existing S/4HANA connectivity.
- [x] Query the `A_JournalEntryItemBasic` entity set (API: `API_JOURNALENTRYITEMBASIC_SRV`) filtered by: `CompanyCode`, `GLAccount`, `CostCenter`, `ProfitCenter`, and `Segment` matching the current line item's values.
- [x] Also query `A_OPLAcctgDocItemCube` (API: `API_OPLACCTGDOCITEMCUBE_SRV`) for the same combination to cross-reference accounting document history.
- [x] Collect the count of matching historical postings for each combination.
- [x] Log: `M2.achieved: historical posting data retrieved for all line items` on success; `M2.missed: Universal Journal query failed or returned incomplete data` on failure.

### R3 — Line Item Tagging

- [x] Instruction: Based on the historical query result for each line item, assign one of three tags:
  - **Commonly Used**: the accounting combination (Company Code + G/L Account + Cost Center + Profit Center + Segment) appears in 5 or more historical postings.
  - **Rare Pattern**: the combination appears in 1–4 historical postings, or exists but deviates from the most common pattern for that G/L Account.
  - **No Historical Match**: zero historical postings found for the combination.
- [x] Log: `M3.achieved: all line items tagged` on completion; `M3.missed: one or more line items could not be tagged` if any tagging fails.

### R4 — Automatic Acceptance and Suggestions

- [x] Instruction: Automatically accept all lines tagged "Commonly Used" — no further action needed for those lines.
- [x] For lines tagged "Rare Pattern": provide an explanation such as "This combination has been used only N time(s) historically. The most common combination for G/L Account [X] is [Cost Center Y / Profit Center Z / Segment W]." Suggest the most historically frequent alternative.
- [x] For lines tagged "No Historical Match": provide an explanation such as "No historical posting found for this combination. Consider using [historically common combination for the same G/L Account]." If no alternative exists for the G/L Account, state that clearly.
- [x] Do not block the user from proceeding even with Rare Pattern or No Historical Match lines — present the information and let the user decide.

### R5 — Color-Coded HTML Summary Report

- [x] Instruction: After completing validation of all line items, generate an HTML file named `journal-entry-validation-<timestamp>.html` in the current working directory.
- [x] The HTML file must contain:
  - A header showing: Document Number, Validation Timestamp, Total Lines, Lines Accepted, Lines Flagged.
  - A table with columns: Line #, Company Code, G/L Account, Cost Center, Profit Center, Segment, Amount, Tag, Explanation / Suggestion.
  - Row background colors: green (`#d4edda`) for Commonly Used, yellow (`#fff3cd`) for Rare Pattern, red (`#f8d7da`) for No Historical Match.
  - A legend at the bottom explaining the color codes.
- [x] After generating the file, tell the user: "The validation summary has been saved to `<filename>`. Please open it in your browser to review the results."
- [x] Log: `M4.achieved: HTML validation summary report generated`; `M4.missed: HTML report generation failed` if the file cannot be written.

## Extension YAML Generation

- [x] Run `setup-solution` from the solution root to create `solution.yaml` and register the extension asset
- [x] Invoke the `create-agent-extension` skill from `assets/journal-entry-validation-agent-extension/` to generate `extension.yaml` and `asset.yaml`
- [x] `extension.yaml` must:
  - Set `agent.ordId` to `sap.agtjea:agent:journal-entry-agent:v1`
  - Set `capabilityImplementations[0].capabilityId` to `default`
  - Include only the `instruction` section (no `tools`, no `hooks` — both flags are `false`)
  - Populate `instruction` with the full text derived from R1–R5 above
- [x] `asset.yaml` must include a `requires` entry: `kind: agent`, `ordId: sap.agtjea:agent:journal-entry-agent:v1`, `version: 1.0.1`

## Final Validation

- [x] `assets/journal-entry-validation-agent-extension/extension.yaml` exists and is well-formed YAML
- [x] `extension.yaml` contains NO `tools` or `hooks` sections
- [x] `extension.yaml` `instruction` text covers all five behaviors: threshold gate, historical query, tagging, acceptance/suggestions, HTML report
- [x] `assets/journal-entry-validation-agent-extension/asset.yaml` exists, is well-formed, and `requires` references `sap.agtjea:agent:journal-entry-agent:v1` version `1.0.1`
- [x] `solution.yaml` `assets:` list includes `./assets/journal-entry-validation-agent-extension/asset.yaml`
