"""Unit tests for release_production_order tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.production_orders import release_production_order


def test_release_blocked_without_approval():
    result = release_production_order.invoke({
        "production_order_number": "0001012345",
        "approval_reference": "",
    })
    assert result["status"] == "BLOCKED"
    assert result["error"] == "MISSING_APPROVAL"


def test_release_blocked_with_invalid_reference():
    result = release_production_order.invoke({
        "production_order_number": "0001012345",
        "approval_reference": "INVALID-REF",
    })
    assert result["status"] == "BLOCKED"
    assert result["error"] == "MISSING_APPROVAL"


def test_release_proceeds_with_valid_approval():
    result = release_production_order.invoke({
        "production_order_number": "0001012345",
        "approval_reference": "APR-20270101-ABCD1234",
    })
    assert result["status"] == "PENDING_MCP"
    assert "API_PRODUCTION_ORDER_2_SRV" in result["message"]


def test_release_error_message_explains_requirement():
    result = release_production_order.invoke({
        "production_order_number": "0001012345",
        "approval_reference": "",
    })
    assert "Production Manager" in result["message"] or "approval" in result["message"].lower()
