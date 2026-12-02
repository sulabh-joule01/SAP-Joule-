"""Unit tests for validate_material_master tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.material_master import validate_material_master


def test_validate_material_master_returns_pending_mcp():
    result = validate_material_master.invoke({"material_number": "1000234", "plant": "1000"})
    assert result["material_number"] == "1000234"
    assert result["plant"] == "1000"
    assert result["validation_status"] == "PENDING_MCP"
    assert "required_checks" in result
    assert "mrp_type" in result["required_checks"]
    assert "bom_exists" in result["required_checks"]


def test_validate_material_master_includes_all_required_checks():
    result = validate_material_master.invoke({"material_number": "FERT-001", "plant": "2000"})
    checks = result["required_checks"]
    for expected in ["material_exists", "material_type", "mrp_type", "valuation_class", "routing_exists"]:
        assert expected in checks, f"Missing required check: {expected}"


def test_validate_material_master_different_plants():
    for plant in ["1000", "2000", "3000"]:
        result = validate_material_master.invoke({"material_number": "MAT-001", "plant": plant})
        assert result["plant"] == plant
