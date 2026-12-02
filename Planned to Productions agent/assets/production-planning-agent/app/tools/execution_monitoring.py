"""Production execution monitoring and goods receipt tools."""
import logging
from typing import Any

from langchain_core.tools import tool

logger = logging.getLogger(__name__)

DEVIATION_THRESHOLDS = {
    "quantity_variance_pct": 5.0,   # > 5% qty variance triggers alert
    "schedule_delay_days": 1,       # > 1 day delay triggers alert
    "scrap_pct": 2.0,               # > 2% scrap triggers alert
}


@tool
def get_production_confirmations(
    production_order_number: str,
    date_from: str = "",
) -> dict[str, Any]:
    """Retrieve production order confirmations from SAP S/4HANA for execution tracking.
    
    Args:
        production_order_number: The production order number (e.g. '0001012345')
        date_from: Optional start date filter in YYYY-MM-DD format
    
    Returns:
        Dictionary with list of confirmations including operation, confirmed quantity, yield, scrap, and work center.
    """
    logger.info(
        "get_production_confirmations: order=%s from=%s",
        production_order_number, date_from,
    )
    return {
        "production_order_number": production_order_number,
        "date_from": date_from,
        "status": "PENDING_MCP",
        "message": "Use API_PROD_ORDER_CONFIRMATION_2_SRV MCP tool to retrieve confirmations from SAP S/4HANA",
    }


@tool
def monitor_production_order(production_order_number: str) -> dict[str, Any]:
    """Monitor a production order for deviations, delays, and delivery impact.
    
    Args:
        production_order_number: The production order number to monitor (e.g. '0001012345')
    
    Returns:
        Dictionary with monitoring summary, deviation list with severity, and corrective actions.
    """
    logger.info("monitor_production_order: order=%s", production_order_number)
    return {
        "production_order_number": production_order_number,
        "status": "PENDING_MCP",
        "deviation_thresholds": DEVIATION_THRESHOLDS,
        "message": (
            "Use API_PRODUCTION_ORDER_2_SRV and API_PROD_ORDER_CONFIRMATION_2_SRV MCP tools to retrieve "
            "order details and confirmations. Calculate completion %, planned vs. actual quantities, "
            "and schedule deviation. Flag deviations exceeding thresholds and assess delivery impact."
        ),
        "monitoring_checks": [
            "completion_percentage",
            "planned_vs_actual_quantity",
            "schedule_deviation_days",
            "scrap_percentage",
            "component_consumption",
            "work_center_utilization",
        ],
    }


@tool
def confirm_goods_receipt(
    production_order_number: str,
    confirmed_quantity: float,
    storage_location: str,
    posting_date: str,
) -> dict[str, Any]:
    """Post a goods receipt for a completed production order in SAP S/4HANA.
    
    Args:
        production_order_number: The production order number for the goods receipt (e.g. '0001012345')
        confirmed_quantity: The quantity of finished goods to receive into inventory
        storage_location: The storage location code where goods are received (e.g. '0001')
        posting_date: The date for the goods receipt posting in YYYY-MM-DD format
    
    Returns:
        Dictionary with confirmation document number, posted quantity, and posting status.
    """
    logger.info(
        "confirm_goods_receipt: order=%s qty=%s sloc=%s date=%s",
        production_order_number, confirmed_quantity, storage_location, posting_date,
    )
    if confirmed_quantity <= 0:
        return {
            "production_order_number": production_order_number,
            "status": "BLOCKED",
            "error": "INVALID_QUANTITY",
            "message": "Goods receipt quantity must be greater than 0.",
        }
    return {
        "production_order_number": production_order_number,
        "confirmed_quantity": confirmed_quantity,
        "storage_location": storage_location,
        "posting_date": posting_date,
        "status": "PENDING_MCP",
        "message": (
            "Use API_PROD_ORDER_CONFIRMATION_2_SRV MCP tool to post the goods receipt confirmation "
            "in SAP S/4HANA. This will update inventory and trigger cost settlement."
        ),
    }
