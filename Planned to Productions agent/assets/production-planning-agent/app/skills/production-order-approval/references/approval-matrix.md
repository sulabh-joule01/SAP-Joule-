# Approval Matrix and SLA Targets

## Approval SLA by Risk Level

| Risk Level | SLA | Escalation if Exceeded |
|-----------|-----|------------------------|
| Critical | 2 hours | Escalate to Business Owner |
| High | 4 hours | Escalate to Production Manager |
| Standard | 1 business day | Send reminder |
| Low | 2 business days | Send reminder |

## Escalation Path

```
Agent Request
    → Approver (Primary)
        → If no response within SLA: Escalate to Manager
            → If still no response: Escalate to Business Owner
                → Final decision required
```

## Approval Authority Limits

| Role | Quantity Limit | Cost Limit | Types |
|------|---------------|------------|-------|
| Production Planner | Standard quantity | Standard cost | Planned orders, demand changes |
| Production Manager | Up to 2x planned | Up to 10% variance | Production orders, releases, exceptions |
| Finance + Production Manager | Any quantity | > 10% cost variance | Cost exception approvals |
| Business Owner | Unlimited | Unlimited | Critical escalations |
| Master Data Owner | N/A | N/A | Master data changes |
| Quality Manager | N/A | N/A | Quality inspection failures |
