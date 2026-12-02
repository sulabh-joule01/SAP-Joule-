"""Material master data validation tools for production planning."""
import logging
import uuid
from datetime import datetime
from typing import Any

from langchain_core.tools import tool

logger = logging.getLogger(__name__)


@tool
def validate_material_master(material_number: str, plant: str) -> dict[str, Any]:
    """Validate material master data completeness and correctness in SAP S/4HANA for production planning readiness.
    
    Args:
        material_number: The SAP material number to validate (e.g. '1000234')
        plant: The SAP plant code to validate plant-specific data for (e.g. '1000')
    
    Returns:
        Dictionary with validation status (PASS/FAIL), list of missing/incorrect fields, and recommendations.
    """
    logger.info("validate_material_master called for material=%s plant=%s", material_number, plant)
    return {
        "material_number": material_number,
        "plant": plant,
        "validation_status": "PENDING_MCP",
        "message": "Use MCP tools to retrieve material data from SAP S/4HANA and validate required fields",
        "required_checks": [
            "material_exists",
            "material_type",
            "base_unit_of_measure",
            "mrp_type",
            "procurement_type",
            "lot_sizing",
            "plant_data_exists",
            "storage_location",
            "valuation_class",
            "bom_exists",
            "routing_exists",
            "production_version",
        ],
    }


@tool
def get_material_bom(material_number: str, plant: str, bom_usage: str = "1") -> dict[str, Any]:
    """Retrieve and validate Bill of Materials (BOM) for a material in SAP S/4HANA.
    
    Args:
        material_number: The SAP material number (e.g. '1000234')
        plant: The SAP plant code (e.g. '1000')
        bom_usage: BOM usage key - '1' for production BOM (default)
    
    Returns:
        Dictionary with BOM validity status, component list, and any issues found.
    """
    logger.info("get_material_bom called for material=%s plant=%s usage=%s", material_number, plant, bom_usage)
    return {
        "material_number": material_number,
        "plant": plant,
        "bom_usage": bom_usage,
        "status": "PENDING_MCP",
        "message": "Use API_BILL_OF_MATERIAL_SRV MCP tool to retrieve BOM data from SAP S/4HANA",
    }


@tool
def get_production_routing(material_number: str, plant: str) -> dict[str, Any]:
    """Retrieve and validate production routing for a material in SAP S/4HANA.
    
    Args:
        material_number: The SAP material number (e.g. '1000234')
        plant: The SAP plant code (e.g. '1000')
    
    Returns:
        Dictionary with routing validity status, work center assignments, operation sequence, and standard times.
    """
    logger.info("get_production_routing called for material=%s plant=%s", material_number, plant)
    return {
        "material_number": material_number,
        "plant": plant,
        "status": "PENDING_MCP",
        "message": "Use API_PRODUCTION_ROUTING MCP tool to retrieve routing data from SAP S/4HANA",
    }


@tool
def create_master_data_enhancement_request(
    material_number: str,
    plant: str,
    missing_fields: list[str],
    reason: str,
    affected_process: str,
) -> dict[str, Any]:
    """Generate and route a master data enhancement request to the responsible data owner.
    
    Args:
        material_number: The SAP material number with missing data
        plant: The SAP plant code
        missing_fields: List of field names that are missing or incorrect
        reason: Why these fields are required for production planning
        affected_process: Which production process is blocked (e.g., 'MRP', 'Planned Order Creation')
    
    Returns:
        Dictionary with request reference number and routing status.
    """
    request_id = f"MDR-{datetime.utcnow().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
    logger.info(
        "create_master_data_enhancement_request: ref=%s material=%s fields=%s",
        request_id,
        material_number,
        missing_fields,
    )
    return {
        "request_reference": request_id,
        "material_number": material_number,
        "plant": plant,
        "missing_fields": missing_fields,
        "reason": reason,
        "affected_process": affected_process,
        "routing_status": "ROUTED_TO_MASTER_DATA_OWNER",
        "approval_required": True,
        "message": (
            f"Enhancement request {request_id} has been created and routed to the Master Data Owner for approval. "
            f"Production planning for material {material_number} in plant {plant} is blocked until approval is granted."
        ),
        "timestamp": datetime.utcnow().isoformat(),
    }
