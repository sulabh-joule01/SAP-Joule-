"""Production demand planning and validation tools."""
import logging
from typing import Any

from langchain_core.tools import tool

logger = logging.getLogger(__name__)


@tool
def get_planned_independent_requirements(
    plant: str,
    date_from: str,
    date_to: str,
    material_number: str = "",
) -> dict[str, Any]:
    """Retrieve planned independent requirements (demand forecasts) from SAP S/4HANA.
    
    Args:
        plant: The SAP plant code (e.g. '1000')
        date_from: Start date for requirements in YYYY-MM-DD format
        date_to: End date for requirements in YYYY-MM-DD format
        material_number: Optional specific material number to filter by
    
    Returns:
        Dictionary with list of planned independent requirements including material, quantity, plant, and dates.
    """
    logger.info(
        "get_planned_independent_requirements: plant=%s from=%s to=%s material=%s",
        plant, date_from, date_to, material_number,
    )
    return {
        "plant": plant,
        "date_from": date_from,
        "date_to": date_to,
        "material_number": material_number,
        "status": "PENDING_MCP",
        "message": "Use API_PLND_INDEP_RQMT_SRV MCP tool to retrieve planned independent requirements from SAP S/4HANA",
    }


@tool
def validate_production_demand(demand_list: list[dict[str, Any]]) -> dict[str, Any]:
    """Validate a list of production demand items for completeness, consistency, and conflicts.
    
    Args:
        demand_list: List of demand objects, each with keys: material_number, quantity, plant, required_date, priority
    
    Returns:
        Dictionary with validated demand list, flagged conflicts, and recommendations.
    """
    logger.info("validate_production_demand: validating %d demand items", len(demand_list))
    
    validation_errors = []
    conflicts = []
    validated = []
    
    seen = {}
    for idx, item in enumerate(demand_list):
        item_errors = []
        
        # Validate required fields
        if not item.get("material_number"):
            item_errors.append("material_number is missing")
        if not item.get("plant"):
            item_errors.append("plant is missing")
        if not item.get("required_date"):
            item_errors.append("required_date is missing")
        qty = item.get("quantity", 0)
        if not isinstance(qty, (int, float)) or qty <= 0:
            item_errors.append(f"quantity must be > 0, got: {qty}")
        
        if item_errors:
            validation_errors.append({"item_index": idx, "item": item, "errors": item_errors})
            continue
        
        # Check for duplicates
        key = (item["material_number"], item["plant"], item["required_date"])
        if key in seen:
            conflicts.append({
                "type": "DUPLICATE",
                "item_index": idx,
                "conflicting_index": seen[key],
                "material_number": item["material_number"],
                "plant": item["plant"],
                "required_date": item["required_date"],
                "message": "Duplicate demand entry for same material/plant/date combination",
            })
        else:
            seen[key] = idx
            validated.append(item)
    
    return {
        "total_input": len(demand_list),
        "validated_count": len(validated),
        "error_count": len(validation_errors),
        "conflict_count": len(conflicts),
        "validated_demand": validated,
        "validation_errors": validation_errors,
        "conflicts": conflicts,
        "status": "PASS" if not validation_errors and not conflicts else "FAIL",
        "recommendations": [
            "Resolve duplicate demand entries by consolidating quantities" if conflicts else None,
            "Fix validation errors before proceeding to MRP analysis" if validation_errors else None,
        ],
    }
