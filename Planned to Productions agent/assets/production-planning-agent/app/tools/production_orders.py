"""Production order management tools."""
import logging
import uuid
from datetime import datetime
from typing import Any

from langchain_core.tools import tool

logger = logging.getLogger(__name__)

QUANTITY_CHANGE_APPROVAL_THRESHOLD = 0.20  # 20% change requires approval


@tool
def get_production_orders(
    plant: str,
    material_number: str = "",
    order_status: str = "",
    date_from: str = "",
    date_to: str = "",
) -> dict[str, Any]:
    """Retrieve production orders from SAP S/4HANA for monitoring and management.
    
    Args:
        plant: The SAP plant code (e.g. '1000')
        material_number: Optional material number to filter by
        order_status: Optional order status filter (e.g. 'REL', 'TECO', 'CRTD')
        date_from: Optional start date filter in YYYY-MM-DD format
        date_to: Optional end date filter in YYYY-MM-DD format
    
    Returns:
        Dictionary with list of production orders including status, material, quantity, dates, and components.
    """
    logger.info(
        "get_production_orders: plant=%s material=%s status=%s",
        plant, material_number, order_status,
    )
    return {
        "plant": plant,
        "material_number": material_number,
        "order_status": order_status,
        "date_from": date_from,
        "date_to": date_to,
        "status": "PENDING_MCP",
        "message": "Use API_PRODUCTION_ORDER_2_SRV MCP tool to retrieve production orders from SAP S/4HANA",
    }


@tool
def convert_planned_to_production_order(
    planned_order_number: str,
    production_quantity: float = 0,
) -> dict[str, Any]:
    """Convert an approved planned order into a production order in SAP S/4HANA.
    
    Args:
        planned_order_number: The planned order number to convert (e.g. '0000012345')
        production_quantity: Optional override quantity (0 uses the planned order quantity)
    
    Returns:
        Dictionary with production order number, approval request reference, and status.
    """
    approval_ref = f"APR-{datetime.utcnow().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
    logger.info(
        "convert_planned_to_production_order: planned_order=%s qty=%s approval_ref=%s",
        planned_order_number, production_quantity, approval_ref,
    )
    return {
        "planned_order_number": planned_order_number,
        "production_quantity": production_quantity,
        "approval_reference": approval_ref,
        "status": "PENDING_VALIDATION_AND_APPROVAL",
        "pre_conversion_checks": [
            "Retrieve planned order details",
            "Validate quantity and component availability",
            "Validate routing and work center capacity",
            "Verify costing and settlement parameters are configured",
        ],
        "message": (
            f"Pre-conversion validations must complete before creating the production order. "
            f"After creation, approval request {approval_ref} will be routed to the Production Manager for release. "
            f"Use API_PRODUCTION_ORDER_2_SRV MCP tool to create the production order."
        ),
    }


@tool
def release_production_order(
    production_order_number: str,
    approval_reference: str,
) -> dict[str, Any]:
    """Release an approved production order in SAP S/4HANA.
    
    Args:
        production_order_number: The production order number to release (e.g. '0001012345')
        approval_reference: The approval reference number confirming Production Manager approval
    
    Returns:
        Dictionary with release confirmation and updated order status.
    """
    logger.info(
        "release_production_order: order=%s approval_ref=%s",
        production_order_number, approval_reference,
    )
    if not approval_reference or not approval_reference.startswith("APR-"):
        return {
            "production_order_number": production_order_number,
            "status": "BLOCKED",
            "error": "MISSING_APPROVAL",
            "message": (
                "Production order release requires a valid approval reference from the Production Manager. "
                "Submit an approval request and wait for the approval confirmation before releasing."
            ),
        }
    return {
        "production_order_number": production_order_number,
        "approval_reference": approval_reference,
        "status": "PENDING_MCP",
        "message": "Approval validated. Use API_PRODUCTION_ORDER_2_SRV MCP tool to release the production order.",
    }


@tool
def change_production_order(
    production_order_number: str,
    new_quantity: float = 0,
    new_finish_date: str = "",
    change_reason: str = "",
) -> dict[str, Any]:
    """Change an existing production order in SAP S/4HANA (quantity or scheduling dates).
    
    Args:
        production_order_number: The production order number to change (e.g. '0001012345')
        new_quantity: New production quantity (0 means no change)
        new_finish_date: New finish date in YYYY-MM-DD format (empty means no change)
        change_reason: Reason for the change (required)
    
    Returns:
        Dictionary with change confirmation or approval request if threshold exceeded.
    """
    logger.info(
        "change_production_order: order=%s new_qty=%s new_date=%s reason=%s",
        production_order_number, new_quantity, new_finish_date, change_reason,
    )
    if not change_reason:
        return {
            "production_order_number": production_order_number,
            "status": "BLOCKED",
            "error": "MISSING_CHANGE_REASON",
            "message": "A change reason is required for all production order modifications.",
        }
    return {
        "production_order_number": production_order_number,
        "new_quantity": new_quantity,
        "new_finish_date": new_finish_date,
        "change_reason": change_reason,
        "status": "PENDING_MCP",
        "approval_required": new_quantity > 0,  # Agent should check threshold vs original
        "approval_note": (
            f"If new quantity represents > {int(QUANTITY_CHANGE_APPROVAL_THRESHOLD * 100)}% change "
            "from original, route to Production Manager for approval before applying change."
        ),
        "message": "Use API_PRODUCTION_ORDER_2_SRV MCP tool to apply the change after threshold check.",
    }
