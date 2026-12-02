---
name: production-reporting
description: Generates production dashboards and monitoring reports for Stella Manufacturing. Covers production overview, material readiness, production performance, financial performance, and governance metrics.
---

# Production Reporting Skill

## When to Use This Skill

Load this skill when:
- Generating a daily, weekly, or monthly production dashboard
- Creating an exception report for the Production Manager
- Producing a material readiness summary
- Generating a governance and workflow status report

## Dashboard Sections

### Section 1: Production Overview

Collect from production orders (all statuses):
- Total planned production orders (status: CRTD)
- Open production orders (status: CRTD + REL, not yet TECO)
- Released production orders (status: REL)
- Orders in progress (status: REL with at least one confirmation)
- Completed production orders (status: TECO or DLV)
- Overdue production orders (scheduled finish date < today, status not TECO)

### Section 2: Material and Product Readiness

Aggregate from validation results:
- Validated products: count of materials with all checks passed
- Incomplete master records: count of materials with missing mandatory fields
- Pending enhancement requests: count of open enhancement approval requests
- BOM and routing validation failures: count of materials with invalid BOM or routing
- Material availability percentage: (materials with sufficient stock / total materials in plan) × 100
- Critical component shortages: count of materials with Critical severity shortage

### Section 3: Production Performance

Calculate from production orders and confirmations:
- Planned vs. actual production: total planned quantity vs. total confirmed quantity
- Production schedule adherence: (orders completed on time / total completed orders) × 100
- On-time production completion percentage
- Work center capacity utilization: (actual hours confirmed / available capacity hours) × 100
- Production cycle time: average actual duration vs. planned duration in days
- Scrap percentage: (total scrap quantity / total confirmed quantity) × 100
- Rework percentage: (rework confirmations / total confirmations) × 100

### Section 4: Financial Performance

From production order cost data:
- Planned vs. actual production costs (variance amount and %)
- Work in process (WIP): sum of costs for orders in REL/PCNF status
- Goods receipt values: total value of finished goods received in period
- Settlement status: count of orders pending cost settlement vs. settled

### Section 5: Workflow and Governance

From approval request log:
- Pending approvals: count and list by type
- Approved requests: count in period
- Rejected requests: count in period
- Overdue approval tasks: requests past their SLA
- Production exceptions: active exceptions by severity
- Failed validations: count and breakdown by failure type
- Agent execution history: count of agent-initiated actions in period
- Human intervention history: count of approvals and manual overrides

## Severity Classification

Apply the following severity levels to each identified issue:

| Severity | Criteria |
|----------|----------|
| Critical | Stops production, blocks customer delivery, requires immediate action today |
| High | At risk of stopping production within 2 days, significant cost impact |
| Medium | Monitor closely, action required within 5 days |
| Low | Advisory, no immediate business impact |

## Issue Report Format

For each identified issue, report:
```
Severity: [Critical | High | Medium | Low]
Type: [Shortage | Delay | Validation Failure | Approval Overdue | Cost Deviation]
Affected Order/Material: [Order number or Material number]
Plant: [Plant code]
Business Impact: [Specific impact on production or delivery]
Recommended Action: [Specific corrective action]
Responsible Team: [Procurement | Production | Quality | Finance | Master Data]
Due Date: [Date by which action must be taken]
```

## Report Cadences

- **Daily Report**: Production overview + Critical and High issues + overdue approvals
- **Weekly Report**: All sections + performance trends vs. prior week
- **Monthly Report**: All sections + month-over-month KPI trends + cost settlement status
