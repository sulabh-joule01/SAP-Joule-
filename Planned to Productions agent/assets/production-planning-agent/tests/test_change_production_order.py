"""Unit tests for change_production_order tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.production_orders import change_production_order


def test_blocked_without_change_reason():
    result = change_production_order.invoke({
        "production_order_number": "0001012345",
        "new_quantity": 150,
        "change_reason": "",
    })
    assert result["status"] == "BLOCKED"
    assert result["error"] == "MISSING_CHANGE_REASON"


def test_valid_change_with_reason():
    result = change_production_order.invoke({
        "production_order_number": "0001012345",
        "new_quantity": 150,
        "change_reason": "Customer requested additional quantity",
    })
    assert result["status"] == "PENDING_MCP"


def test_approval_flag_set_for_quantity_change():
    result = change_production_order.invoke({
        "production_order_number": "0001012345",
        "new_quantity": 200,
        "change_reason": "Increased demand",
    })
    assert result["approval_required"] is True


def test_change_date_with_reason():
    result = change_production_order.invoke({
        "production_order_number": "0001012345",
        "new_finish_date": "2027-02-28",
        "change_reason": "Material delay",
    })
    assert result["status"] == "PENDING_MCP"
    assert result["new_finish_date"] == "2027-02-28"
