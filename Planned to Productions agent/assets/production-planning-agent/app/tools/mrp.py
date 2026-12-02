"""MRP analysis and shortage management tools."""
import logging
from typing import Any

from langchain_core.tools import tool

logger = logging.getLogger(__name__)

SEVERITY_THRESHOLDS = {
    "none": 100,     # >= 100% available
    "low": 75,       # 75-99%
    "medium": 25,    # 25-74%
    "high": 1,       # 1-24%
    "critical": 0,   # 0%
}


def _classify_shortage_severity(required_qty: float, available_qty: float) -> str:
    """Classify shortage severity based on availability percentage."""
    if required_qty <= 0:
        return "none"
    if available_qty <= 0:
        return "critical"
    pct = (available_qty / required_qty) * 100
    if pct >= 100:
        return "none"
    if pct >= 75:
        return "low"
    if pct >= 25:
        return "medium"
    return "high"


@tool
def get_planned_orders(
    plant: str,
    material_number: str = "",
    order_status: str = "",
    date_from: str = "",
    date_to: str = "",
) -> dict[str, Any]:
    """Retrieve planned orders from SAP S/4HANA for MRP analysis.
    
    Args:
        plant: The SAP plant code (e.g. '1000')
        material_number: Optional material number to filter by
        order_status: Optional order status filter (e.g. 'ND' for not dispatched)
        date_from: Optional start date filter in YYYY-MM-DD format
        date_to: Optional end date filter in YYYY-MM-DD format
    
    Returns:
        Dictionary with list of planned orders including material, quantity, dates, status, and MRP controller.
    """
    logger.info(
        "get_planned_orders: plant=%s material=%s status=%s",
        plant, material_number, order_status,
    )
    return {
        "plant": plant,
        "material_number": material_number,
        "order_status": order_status,
        "date_from": date_from,
        "date_to": date_to,
        "status": "PENDING_MCP",
        "message": "Use API_PLANNED_ORDERS MCP tool to retrieve planned orders from SAP S/4HANA",
    }


@tool
def analyze_mrp_shortages(
    plant: str,
    material_number: str,
    required_quantity: float,
    required_date: str,
) -> dict[str, Any]:
    """Analyze MRP data to identify material shortages for a specific requirement.
    
    Args:
        plant: The SAP plant code (e.g. '1000')
        material_number: The SAP material number to check
        required_quantity: The quantity needed for production
        required_date: The date by which material is needed in YYYY-MM-DD format
    
    Returns:
        Dictionary with availability status, shortage quantity, severity level, and recommended action.
    """
    logger.info(
        "analyze_mrp_shortages: plant=%s material=%s qty=%s date=%s",
        plant, material_number, required_quantity, required_date,
    )
    return {
        "plant": plant,
        "material_number": material_number,
        "required_quantity": required_quantity,
        "required_date": required_date,
        "status": "PENDING_MCP",
        "message": (
            "Use API_PLANNED_ORDERS and API_PRODUCT_SRV MCP tools to retrieve stock and open orders, "
            "then calculate net requirement and classify shortage severity"
        ),
        "severity_thresholds": SEVERITY_THRESHOLDS,
    }


@tool
def generate_shortage_recommendations(shortage_list: list[dict[str, Any]]) -> dict[str, Any]:
    """Generate prioritized recommendations for resolving material shortages.
    
    Args:
        shortage_list: List of shortage objects from analyze_mrp_shortages with material, plant, severity, qty
    
    Returns:
        Dictionary with prioritized list of recommendations with actions, responsible teams, and urgency.
    """
    logger.info("generate_shortage_recommendations: processing %d shortages", len(shortage_list))
    
    recommendations = []
    for shortage in shortage_list:
        severity = shortage.get("severity", "medium").lower()
        material = shortage.get("material_number", "")
        plant = shortage.get("plant", "")
        
        urgency_map = {
            "critical": "Immediate - escalate within 1 hour",
            "high": "Within 2 business days",
            "medium": "Within 5 business days",
            "low": "Monitor - action within 2 weeks",
            "none": "No action required",
        }
        
        team_map = {
            "critical": "Business Owner + Procurement + Production Planning",
            "high": "Procurement + Production Planning",
            "medium": "Procurement",
            "low": "Production Planning",
            "none": "None",
        }
        
        action_map = {
            "critical": "Emergency procurement or production acceleration - escalate to management immediately",
            "high": "Create emergency purchase order or accelerate existing planned order",
            "medium": "Expedite open purchase orders or create new planned order",
            "low": "Monitor existing orders; create planned order if needed",
            "none": "No action required - sufficient stock available",
        }
        
        recommendations.append({
            "material_number": material,
            "plant": plant,
            "severity": severity,
            "shortage_quantity": shortage.get("shortage_quantity", 0),
            "required_date": shortage.get("required_date", ""),
            "recommended_action": action_map.get(severity, "Review manually"),
            "responsible_team": team_map.get(severity, "Production Planning"),
            "urgency": urgency_map.get(severity, "Review manually"),
            "escalation_required": severity in ("critical",),
        })
    
    # Sort by severity priority
    severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "none": 4}
    recommendations.sort(key=lambda x: severity_order.get(x["severity"], 5))
    
    return {
        "total_shortages": len(shortage_list),
        "critical_count": sum(1 for r in recommendations if r["severity"] == "critical"),
        "high_count": sum(1 for r in recommendations if r["severity"] == "high"),
        "medium_count": sum(1 for r in recommendations if r["severity"] == "medium"),
        "recommendations": recommendations,
    }
