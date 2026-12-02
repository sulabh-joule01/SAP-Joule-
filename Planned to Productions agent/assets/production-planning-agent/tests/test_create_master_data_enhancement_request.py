"""Unit tests for create_master_data_enhancement_request tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.material_master import create_master_data_enhancement_request


def test_creates_request_with_reference():
    result = create_master_data_enhancement_request.invoke({
        "material_number": "1000234",
        "plant": "1000",
        "missing_fields": ["mrp_type", "routing"],
        "reason": "MRP cannot generate planned orders without MRP type",
        "affected_process": "MRP",
    })
    assert result["request_reference"].startswith("MDR-")
    assert result["routing_status"] == "ROUTED_TO_MASTER_DATA_OWNER"
    assert result["approval_required"] is True


def test_includes_all_input_fields():
    result = create_master_data_enhancement_request.invoke({
        "material_number": "FERT-001",
        "plant": "2000",
        "missing_fields": ["valuation_class"],
        "reason": "Costing requires valuation class",
        "affected_process": "Costing",
    })
    assert result["material_number"] == "FERT-001"
    assert result["plant"] == "2000"
    assert "valuation_class" in result["missing_fields"]
    assert "timestamp" in result


def test_message_includes_material_and_plant():
    result = create_master_data_enhancement_request.invoke({
        "material_number": "ROH-500",
        "plant": "3000",
        "missing_fields": ["mrp_type"],
        "reason": "Required for planning",
        "affected_process": "Demand Planning",
    })
    assert "ROH-500" in result["message"]
    assert "3000" in result["message"]
