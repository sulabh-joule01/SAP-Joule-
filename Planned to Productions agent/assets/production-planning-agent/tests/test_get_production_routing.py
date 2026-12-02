"""Unit tests for get_production_routing tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.material_master import get_production_routing


def test_get_production_routing_basic():
    result = get_production_routing.invoke({"material_number": "1000234", "plant": "1000"})
    assert result["material_number"] == "1000234"
    assert result["plant"] == "1000"
    assert result["status"] == "PENDING_MCP"


def test_get_production_routing_message_references_api():
    result = get_production_routing.invoke({"material_number": "1000234", "plant": "1000"})
    assert "API_PRODUCTION_ROUTING" in result["message"]
