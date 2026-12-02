"""Unit tests for get_planned_orders tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.mrp import get_planned_orders


def test_basic_query_by_plant():
    result = get_planned_orders.invoke({"plant": "1000"})
    assert result["plant"] == "1000"
    assert result["status"] == "PENDING_MCP"


def test_query_with_all_filters():
    result = get_planned_orders.invoke({
        "plant": "1000",
        "material_number": "FERT-001",
        "order_status": "ND",
        "date_from": "2027-01-01",
        "date_to": "2027-01-31",
    })
    assert result["material_number"] == "FERT-001"
    assert result["order_status"] == "ND"


def test_message_references_correct_api():
    result = get_planned_orders.invoke({"plant": "1000"})
    assert "API_PLANNED_ORDERS" in result["message"]
