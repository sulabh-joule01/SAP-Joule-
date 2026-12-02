"""Unit tests for change_planned_order tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.planned_orders import change_planned_order


def test_change_quantity():
    result = change_planned_order.invoke({
        "planned_order_number": "0000012345",
        "new_quantity": 150,
    })
    assert result["planned_order_number"] == "0000012345"
    assert result["new_quantity"] == 150
    assert result["status"] == "PENDING_MCP"


def test_change_date():
    result = change_planned_order.invoke({
        "planned_order_number": "0000012345",
        "new_finish_date": "2027-02-28",
    })
    assert result["new_finish_date"] == "2027-02-28"


def test_message_references_api():
    result = change_planned_order.invoke({
        "planned_order_number": "0000012345",
        "new_quantity": 100,
    })
    assert "API_PLANNED_ORDERS" in result["message"]
