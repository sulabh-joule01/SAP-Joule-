"""Planned order creation and management tools."""
import logging
from typing import Any

from langchain_core.tools import tool

logger = logging.getLogger(__name__)


@tool
def create_planned_order(
    material_number: str,
    plant: str,
    quantity: float,
    basic_start_date: str,
    basic_finish_date: str,
    production_version: str = "",
    mrp_controller: str = "",
) -> dict[str, Any]:
    """Create a planned production order in SAP S/4HANA after all mandatory validations pass.
    
    Args:
        material_number: The SAP material number to produce (e.g. '1000234')
        plant: The SAP plant code (e.g. '1000')
        quantity: Production quantity to plan
        basic_start_date: Planned start date in YYYY-MM-DD format
        basic_finish_date: Planned finish date in YYYY-MM-DD format
        production_version: Optional production version (links BOM and routing)
        mrp_controller: Optional MRP controller assignment
    
    Returns:
        Dictionary with planned order number (if created), validation results, and any blocking reasons.
    """
    logger.info(
        "create_planned_order: material=%s plant=%s qty=%s start=%s finish=%s",
        material_number, plant, quantity, basic_start_date, basic_finish_date,
    )
    
    # Pre-creation validation checks
    validation_checks = {
        "material_master": "PENDING - run validate_material_master first",
        "bom_valid": "PENDING - run get_material_bom first",
        "routing_valid": "PENDING - run get_production_routing first",
        "mrp_shortage": "PENDING - run analyze_mrp_shortages first",
        "dates_valid": basic_start_date <= basic_finish_date,
        "quantity_valid": quantity > 0,
    }
    
    return {
        "material_number": material_number,
        "plant": plant,
        "quantity": quantity,
        "basic_start_date": basic_start_date,
        "basic_finish_date": basic_finish_date,
        "production_version": production_version,
        "mrp_controller": mrp_controller,
        "status": "PENDING_VALIDATION",
        "validation_checks": validation_checks,
        "message": (
            "Complete all mandatory validations before creating the planned order: "
            "1) validate_material_master, 2) get_material_bom, 3) get_production_routing, "
            "4) analyze_mrp_shortages. Then use API_PLANNED_ORDERS MCP tool to create the order."
        ),
    }


@tool
def change_planned_order(
    planned_order_number: str,
    new_quantity: float = 0,
    new_finish_date: str = "",
) -> dict[str, Any]:
    """Change an existing planned order in SAP S/4HANA (quantity or dates).
    
    Args:
        planned_order_number: The planned order number to change (e.g. '0000012345')
        new_quantity: New production quantity (0 means no change)
        new_finish_date: New finish date in YYYY-MM-DD format (empty means no change)
    
    Returns:
        Dictionary with change confirmation or blocking reasons.
    """
    logger.info(
        "change_planned_order: order=%s new_qty=%s new_date=%s",
        planned_order_number, new_quantity, new_finish_date,
    )
    return {
        "planned_order_number": planned_order_number,
        "new_quantity": new_quantity,
        "new_finish_date": new_finish_date,
        "status": "PENDING_MCP",
        "message": "Use API_PLANNED_ORDERS MCP tool to update the planned order in SAP S/4HANA",
        "validation_note": "Verify lead time constraints and capacity before changing dates",
    }
