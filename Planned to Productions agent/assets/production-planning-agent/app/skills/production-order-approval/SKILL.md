---
name: production-order-approval
description: Multi-step approval workflow for production order creation, release, master data changes, and exception escalation. Routes requests to the correct approver based on business rules and risk levels.
---

# Production Order Approval Skill

## When to Use This Skill

Load this skill when:
- Creating an enhancement request for material master data
- Requesting release of a production order
- Routing a production plan change for approval
- Escalating a critical exception (shortage, quality failure, cost deviation)

## Approval Routing Matrix

| Scenario | Approver | Urgency |
|----------|----------|---------|
| Missing material master fields | Master Data Owner | Standard |
| New plant / org extension for material | Master Data Owner | Standard |
| BOM, routing, or production version change | Master Data Owner | Standard |
| New production plan creation | Production Planner | Standard |
| Quantity change > 20% on existing plan | Production Manager | High |
| Change to committed production dates | Production Manager | High |
| Capacity constraint affecting customer delivery | Production Manager | High |
| Priority change affecting customer commitments | Production Manager | High |
| Production order creation (standard) | Production Manager | Standard |
| Production order release | Authorized Production Manager | Standard |
| Exceptional quantities (> 2x planned quantity) | Production Manager | High |
| Cost deviation > 10% vs. planned cost | Production Manager + Finance | High |
| Critical material shortage | Business Owner | Critical |
| Supplier delivery delay > 10 days | Business Owner | Critical |
| Quality inspection failure | Quality Manager | High |
| Invalid or corrupted master data | Master Data Owner | High |
| Production schedule conflict | Production Manager | High |
| Unexpected production costs > 15% variance | Finance + Production Manager | Critical |

## Approval Request Format

Every approval request must include all of the following:

```
Business Object: [Material Master | Production Order | Production Plan | Exception]
Reference Number: [Material number, Order number, or Exception ID]
Requested Action: [Specific action being requested]
Reason: [Why this action is needed]
Validation Results: [What passed and what failed]
Business Impact: [What happens if not approved within SLA]
Risk Assessment: [Low | Medium | High | Critical]
Recommended Action: [Specific recommendation to the approver]
Approver: [Role name]
Requested By: [Production Planning Agent]
Timestamp: [ISO 8601 date/time]
```

## Approval Response Handling

After submitting an approval request, the agent must:

1. **Confirm submission**: Confirm to the user that the request has been submitted with a reference number
2. **Await decision**: Do not proceed with the blocked action until approval is confirmed
3. **Handle approval**: Resume the blocked workflow step after receiving approval confirmation
4. **Handle rejection**: Inform the user of the rejection reason; do not retry the same request without changes
5. **Handle clarification**: Ask the user the specific clarification question raised by the approver
6. **Handle resubmission**: Allow resubmission with updated information after clarification is resolved

## Mandatory Approval Gate

NEVER bypass the following approval steps regardless of urgency:
- Production order release without Production Manager approval
- Material master field changes without Master Data Owner approval
- Production order creation for exceptional quantities without Production Manager approval

## Audit Trail Requirements

Log every approval action with:
- Request reference number
- Timestamp of request submission
- Approver role and decision
- Decision timestamp
- Comments or rejection reason
- Resulting action taken by the agent

## Reference: Approval Matrix Details

See references/approval-matrix.md for escalation paths and SLA targets.
