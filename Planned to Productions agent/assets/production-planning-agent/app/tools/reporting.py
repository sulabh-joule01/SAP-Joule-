"""Production management reporting and dashboard tools."""
import logging
from datetime import datetime
from typing import Any

from langchain_core.tools import tool

logger = logging.getLogger(__name__)

SEVERITY_RULES = {
    "critical": "Stops production, blocks customer delivery, requires immediate action today",
    "high": "At risk of stopping production within 2 days, significant cost impact",
    "medium": "Monitor closely, action required within 5 days",
    "low": "Advisory, no immediate business impact",
}


@tool
def generate_production_dashboard(
    plant: str,
    date_from: str,
    date_to: str,
    report_type: str = "daily",
) -> dict[str, Any]:
    """Generate a comprehensive production dashboard for the specified plant and period.
    
    Args:
        plant: The SAP plant code (e.g. '1000')
        date_from: Report period start date in YYYY-MM-DD format
        date_to: Report period end date in YYYY-MM-DD format
        report_type: Report cadence - 'daily', 'weekly', or 'monthly'
    
    Returns:
        Dictionary with all dashboard sections: production overview, material readiness,
        performance metrics, financial performance, and governance metrics.
    """
    logger.info(
        "generate_production_dashboard: plant=%s from=%s to=%s type=%s",
        plant, date_from, date_to, report_type,
    )
    
    valid_types = ("daily", "weekly", "monthly")
    if report_type not in valid_types:
        return {
            "status": "ERROR",
            "error": f"Invalid report_type. Must be one of: {valid_types}",
        }
    
    return {
        "plant": plant,
        "period": {"from": date_from, "to": date_to},
        "report_type": report_type,
        "generated_at": datetime.utcnow().isoformat(),
        "status": "PENDING_MCP",
        "data_sources_required": [
            "API_PRODUCTION_ORDER_2_SRV: production orders by status",
            "API_PROD_ORDER_CONFIRMATION_2_SRV: execution confirmations",
            "API_PLANNED_ORDERS: planned orders",
            "API_PRODUCT_SRV: material master for readiness check",
            "API_BILL_OF_MATERIAL_SRV: BOM validation status",
        ],
        "dashboard_sections": [
            "production_overview",
            "material_product_readiness",
            "production_performance",
            "financial_performance",
            "workflow_governance",
        ],
        "severity_reference": SEVERITY_RULES,
        "message": (
            "Retrieve data from all required MCP tools, then calculate KPIs for each section. "
            "Apply severity classification to each identified issue. "
            "Load skills/production-reporting/SKILL.md for detailed calculation instructions."
        ),
    }


@tool
def generate_exception_report(
    plant: str,
    severity_filter: str = "",
) -> dict[str, Any]:
    """Generate a production exception report highlighting issues requiring immediate attention.
    
    Args:
        plant: The SAP plant code (e.g. '1000')
        severity_filter: Optional severity level to filter - 'Critical', 'High', 'Medium', or 'Low'
    
    Returns:
        Dictionary with exception list sorted by severity, summary counts, and recommended actions.
    """
    logger.info("generate_exception_report: plant=%s severity=%s", plant, severity_filter)
    
    valid_severities = ("", "Critical", "High", "Medium", "Low")
    if severity_filter and severity_filter not in valid_severities:
        return {
            "status": "ERROR",
            "error": f"Invalid severity_filter. Must be one of: {valid_severities}",
        }
    
    return {
        "plant": plant,
        "severity_filter": severity_filter,
        "generated_at": datetime.utcnow().isoformat(),
        "status": "PENDING_MCP",
        "exception_categories": [
            "material_shortages",
            "overdue_production_orders",
            "pending_approval_tasks",
            "failed_material_validations",
            "schedule_deviations",
            "cost_variances",
        ],
        "severity_reference": SEVERITY_RULES,
        "message": (
            "Collect active exceptions from all categories using the available MCP tools. "
            "For each exception, provide: severity, type, affected order/material, plant, "
            "business impact, corrective action, and responsible team. "
            "Sort results by severity (Critical first)."
        ),
    }
