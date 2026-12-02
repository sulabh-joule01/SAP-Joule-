"""Unit tests for get_material_bom tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.material_master import get_material_bom


def test_get_material_bom_default_usage():
    result = get_material_bom.invoke({"material_number": "1000234", "plant": "1000"})
    assert result["material_number"] == "1000234"
    assert result["plant"] == "1000"
    assert result["bom_usage"] == "1"
    assert result["status"] == "PENDING_MCP"


def test_get_material_bom_custom_usage():
    result = get_material_bom.invoke({"material_number": "1000234", "plant": "1000", "bom_usage": "5"})
    assert result["bom_usage"] == "5"


def test_get_material_bom_message_references_api():
    result = get_material_bom.invoke({"material_number": "1000234", "plant": "1000"})
    assert "API_BILL_OF_MATERIAL_SRV" in result["message"]
