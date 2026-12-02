Product Requirements Document (PRD)

**Title:** Business Insights Agent Extension — Rule Engine, KPI Monitoring & Analytics  
**Date:** 2026-12-02  
**Solution Category:** Agent Extension

## Product Purpose & Value Proposition

**Elevator Pitch:**  
Business analysts and finance controllers lose hours chasing performance deviations across SAP S/4HANA domains. This extension gives the Analytical Business Insights Agent the ability to validate data against configurable rules, surface KPI breaches instantly, detect anomalies, trace root causes, and recommend corrective actions — without manual report-diving.

**Business Need:**  
Organisations running SAP S/4HANA accumulate performance signals across finance, procurement, sales, inventory, and production that are rarely monitored in an integrated, automated way. Threshold breaches go unnoticed, anomalies are discovered late, and root cause analysis is manual and time-consuming. The base Analytical Business Insights Agent lacks rule-based validation, KPI alerting, and anomaly detection capabilities.

**Expected Value:**  
Automated, real-time KPI monitoring across all five S/4HANA domains; structured alerts when rules are violated; faster root cause identification; actionable corrective action recommendations delivered through conversational interaction.

**Product Objectives:**

1.  Automatically detect and surface all KPI threshold violations across finance, procurement, sales, inventory, and production.
    
2.  Identify anomalous patterns and inconsistencies across company codes, plants, and countries.
    
3.  Deliver root cause analysis and corrective action recommendations for every performance issue detected.

## Business Metrics

| Metric | Baseline | Target | Timeline | Process / Capability | Source |
| --- | --- | --- | --- | --- | --- |
| KPI threshold violations surfaced automatically | — | 100% coverage across all five S/4HANA domains | — | Cross-domain KPI Monitoring | agent-derived |
| Anomaly detection accuracy | — | High-confidence pattern detection across company codes, plants, countries | — | Anomaly Detection & Root Cause Analysis | agent-derived |
| Corrective action recommendations | — | Actionable recommendation for every alert generated | — | Business Rule Engine | agent-derived |

## Requirements

### Must-Have Requirements

**REQ-001**: Business Rule Engine for S/4HANA Data Validation

-   **Problem to Solve**: Business data in SAP S/4HANA is not automatically validated against configurable business rules, allowing policy breaches to go undetected.
    
-   **User Story**: As a Finance Controller, I need the agent to validate S/4HANA data against configurable business rules so that policy violations are detected and surfaced automatically.
    
-   **Acceptance Criteria**:
    
    -   Given a set of configurable rules, when S/4HANA data is retrieved, then the agent evaluates each rule and flags violations.
        
    -   Given a rule violation, when the evaluation completes, then an alert is generated with the rule reference, affected data, and severity.
        
-   **Priority Rank**: 1
    

**REQ-002**: KPI Threshold Monitoring & Automated Alerting

-   **Problem to Solve**: KPI deviations from defined targets are not monitored continuously, causing delayed responses to performance issues.
    
-   **User Story**: As a Business Intelligence Lead, I need the agent to monitor KPIs against defined thresholds so that deviations trigger automated alerts.
    
-   **Acceptance Criteria**:
    
    -   Given a KPI target and actual value, when the deviation exceeds the threshold, then an alert is generated with the KPI name, target, actual, and variance.
        
    -   Given multiple KPIs, when a summary is requested, then a dashboard with all KPI statuses (on-track / at-risk / breach) is returned.
        
-   **Priority Rank**: 2
    

**REQ-003**: Financial Variance Analysis

-   **Problem to Solve**: Variance between financial plan and actuals is not surfaced automatically, requiring manual reconciliation.
    
-   **User Story**: As a Finance Controller, I need the agent to analyse financial variances across journal entries, GL accounts, trial balance, cost centres, and profit centres so that I can identify and act on significant deviations.
    
-   **Acceptance Criteria**:
    
    -   Given financial planning and actual data from S/4HANA APIs, when variance analysis is requested, then the agent returns a structured variance report by company code, cost centre, and profit centre.
        
-   **Priority Rank**: 3
    

**REQ-004**: Procurement, Sales, Inventory & Production Performance Analysis

-   **Problem to Solve**: Performance monitoring across procurement, sales, inventory, and production is fragmented and manual.
    
-   **User Story**: As an Operations Analyst, I need the agent to analyse purchase orders, sales orders, material stock, supplier invoices, and production orders so that I can identify performance gaps quickly.
    
-   **Acceptance Criteria**:
    
    -   Given a domain selection (procurement / sales / inventory / production), when analysis is requested, then the agent retrieves relevant S/4HANA data and returns a structured performance summary with deviations highlighted.
        
-   **Priority Rank**: 4
    

**REQ-005**: Anomaly Detection Across Company Codes, Plants & Countries

-   **Problem to Solve**: Unusual patterns and inconsistencies in business data are not identified proactively, risking financial or operational exposure.
    
-   **User Story**: As a Finance Controller, I need the agent to detect unusual patterns across company codes, plants, and countries so that I am alerted before issues escalate.
    
-   **Acceptance Criteria**:
    
    -   Given historical and current S/4HANA data, when anomaly detection runs, then the agent identifies outliers and inconsistencies and presents them with supporting data.
        
-   **Priority Rank**: 5
    

**REQ-006**: Root Cause Analysis

-   **Problem to Solve**: When performance issues are detected, analysts spend significant time manually tracing root causes across systems.
    
-   **User Story**: As an Operations Analyst, I need the agent to identify root causes of business performance issues so that I can focus remediation efforts on the actual source.
    
-   **Acceptance Criteria**:
    
    -   Given a detected anomaly or KPI breach, when root cause analysis is requested, then the agent returns a structured reasoning chain with supporting data references.
        
-   **Priority Rank**: 6
    

**REQ-007**: Corrective Action Recommendations

-   **Problem to Solve**: Identified issues often lack structured guidance on resolution, slowing corrective action.
    
-   **User Story**: As a Business Intelligence Lead, I need the agent to recommend corrective actions based on analytical findings so that I can act quickly and confidently.
    
-   **Acceptance Criteria**:
    
    -   Given a detected issue (rule violation, KPI breach, anomaly, or root cause), when a recommendation is requested, then the agent returns specific corrective actions with rationale and data sources cited.
        
-   **Priority Rank**: 7
    

**REQ-008**: KPI Dashboard, Trend Summaries & Actionable Insights Presentation

-   **Problem to Solve**: Business performance data is not presented in a clear, structured way within the agent interface.
    
-   **User Story**: As a Finance Controller, I need the agent to present KPI dashboards, trend summaries, and actionable insights so that I can monitor performance at a glance.
    
-   **Acceptance Criteria**:
    
    -   Given a request for a KPI dashboard, when the agent responds, then it returns a structured summary with current KPI status, trend direction, top anomalies, and top recommendations.
        
-   **Priority Rank**: 8

## Solution Architecture

**Architecture Overview:**  
An agent extension deployed on top of the existing `sap.agtanbia:agent:analytical-business-insights-agent:v1`. The extension contributes new tools and instructions covering business rule evaluation, KPI monitoring, variance analysis, anomaly detection, root cause analysis, and recommendation generation. All data is retrieved read-only from SAP S/4HANA via OData APIs; no data modifications are permitted without explicit human approval.

**Key Components:**

-   Agent Extension (`extension.yaml` + `asset.yaml`) — contributes tools and instructions to the base agent
    
-   Business Rule Engine — instruction-driven rule evaluation logic within the agent
    
-   KPI Monitoring Tools — read KPI actuals from S/4HANA Finance, Procurement, Sales, Inventory, Production APIs
    
-   Anomaly Detection & Root Cause Analysis — reasoning chains within agent instructions
    
-   Alert & Recommendation Generator — structured output formatting tools
    

**SAP S/4HANA APIs Used (all read-only):**

-   Journal Entry Item — `API_JOURNALENTRYITEMBASIC_SRV:v1`
    
-   GL Account Line Items — `API_GLACCOUNTLINEITEM:v1`
    
-   Trial Balance — `C_TRIALBALANCE_CDS:v1`
    
-   Financial Planning Entry Item — `API_FINPLANNINGENTRYITEM_SRV:v1`
    
-   Accounting Document — `API_OPLACCTGDOCITEMCUBE_SRV:v1`
    
-   Cost Center — `API_COSTCENTER_SRV:v1`
    
-   Profit Center — `API_PROFITCENTER_SRV:v1`
    
-   Statistical Key Figure — `API_STATISTICALKEYFIGURE_SRV:v1`
    
-   Group Reporting Master Data — `API_GRMASTERDATA_SRV:v1`
    
-   Group Reporting Transaction Data — `API_GRTRANSACTIONDATA_SRV:v1`
    
-   Purchase Order — `API_PURCHASEORDER_PROCESS_SRV:v1`
    
-   Supplier Invoice — `API_SUPPLIERINVOICE_PROCESS_SRV:v1`
    
-   Sales Order — `API_SALES_ORDER_SRV:v1`
    
-   Material Stock — `API_MATERIAL_STOCK_SRV:v1`
    
-   Physical Inventory Document — `API_PHYSICAL_INVENTORY_DOC_SRV:v1`
    
-   Production Order V2 — `API_PRODUCTION_ORDER_2_SRV:v1`
    

### Agent Extensibility & Instrumentation

**Agent Extensibility:**

-   The extension is designed as a modular set of tools, each covering a distinct analytical domain (finance, procurement, sales, inventory, production).
    
-   Additional domain tools can be added to `extension.yaml` without modifying the base agent.
    
-   Business rules are expressed as configurable thresholds within the agent's instruction set, enabling future externalisation to a rules repository.
    

**Business Step Instrumentation:** All key reasoning steps emit structured log statements following the pattern `[MILESTONE_ID].[achieved|missed]: [description]`.

### Automation & Agent Behaviour

**Automation Level:** Hybrid (rule-based + AI-assisted reasoning)

**Actions the system performs without human approval:**

-   Retrieve S/4HANA data via read-only OData APIs
    
-   Evaluate business rules and KPI thresholds
    
-   Detect anomalies and generate root cause hypotheses
    
-   Format and present dashboards, alerts, and recommendations
    

**Actions that require human review or approval:**

-   Any suggested corrective action that would result in a change to SAP business data
    
-   Escalation of critical alerts to approvers or process owners
    

**Model or engine used:** SAP Generative AI Hub (base agent LLM); rule evaluation and anomaly detection implemented in agent instructions and tools.

**Knowledge & data sources accessed:**

-   SAP S/4HANA Cloud: 16 OData APIs across Finance, MM, SD, PP domains (read-only)
    
-   Configurable KPI thresholds and business rules (defined in agent instructions)
    

**Guardrails & fail-safes:**

-   The agent must never modify SAP business data without explicit human approval.
    
-   All data sources must be cited in every analytical output.
    
-   Role-based access is enforced by the base agent's existing security model.
    
-   If data retrieval fails, the agent must inform the user and not proceed with incomplete analysis.
    
-   Confidence below threshold routes to human review with explicit uncertainty disclosure.

## Milestones

### M1: Data Retrieval

-   **Description**: S/4HANA data for the requested domain and scope is successfully retrieved from the relevant OData API(s).
    
-   **Achieved when**: API call returns valid data for the requested company code, plant, or country scope.
    
-   **Log on achievement**: `M1.achieved: S/4HANA data retrieved successfully for domain=[domain], scope=[scope]`
    
-   **Log on miss**: `M1.missed: S/4HANA data retrieval failed for domain=[domain], error=[error]`
    

### M2: Business Rule Evaluation

-   **Description**: Retrieved data has been evaluated against all applicable business rules.
    
-   **Achieved when**: All rules are evaluated and results (pass / violation) are recorded.
    
-   **Log on achievement**: `M2.achieved: Business rule evaluation complete, violations=[count]`
    
-   **Log on miss**: `M2.missed: Business rule evaluation did not complete, reason=[reason]`
    

### M3: KPI Threshold Assessment

-   **Description**: KPI actuals have been compared against targets and threshold status determined.
    
-   **Achieved when**: All monitored KPIs return a status (on-track / at-risk / breach).
    
-   **Log on achievement**: `M3.achieved: KPI assessment complete, breaches=[count], at-risk=[count]`
    
-   **Log on miss**: `M3.missed: KPI assessment did not complete, reason=[reason]`
    

### M4: Anomaly Detection

-   **Description**: Data has been scanned for unusual patterns and inconsistencies.
    
-   **Achieved when**: Anomaly scan completes and detected anomalies are recorded with supporting data.
    
-   **Log on achievement**: `M4.achieved: Anomaly detection complete, anomalies=[count]`
    
-   **Log on miss**: `M4.missed: Anomaly detection did not complete, reason=[reason]`
    

### M5: Root Cause Analysis

-   **Description**: Root causes for detected issues have been identified and reasoned through.
    
-   **Achieved when**: Root cause reasoning chain is complete for each detected issue.
    
-   **Log on achievement**: `M5.achieved: Root cause analysis complete for issues=[count]`
    
-   **Log on miss**: `M5.missed: Root cause analysis did not complete, reason=[reason]`
    

### M6: Alert Generation

-   **Description**: Automated alerts have been generated for all rule violations and KPI breaches.
    
-   **Achieved when**: Each violation/breach has a structured alert with rule reference, affected data, severity, and timestamp.
    
-   **Log on achievement**: `M6.achieved: Alerts generated, total=[count]`
    
-   **Log on miss**: `M6.missed: Alert generation did not complete, reason=[reason]`
    

### M7: Corrective Action Recommendation Delivery

-   **Description**: Corrective action recommendations have been formulated and presented for all detected issues.
    
-   **Achieved when**: Each detected issue has at least one corrective action recommendation with rationale and data source citation.
    
-   **Log on achievement**: `M7.achieved: Corrective actions delivered for issues=[count]`
    
-   **Log on miss**: `M7.missed: Corrective action delivery did not complete, reason=[reason]`