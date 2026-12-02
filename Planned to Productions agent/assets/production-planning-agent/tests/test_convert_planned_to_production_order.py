"""Unit tests for convert_planned_to_production_order tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.production_orders import convert_planned_to_production_order


def test_generates_approval_reference():
    result = convert_planned_to_production_order.invoke({
        "planned_order_number": "0000012345",
    })
    assert result["approval_reference"].startswith("APR-")
    assert result["status"] == "PENDING_VALIDATION_AND_APPROVAL"


def test_includes_pre_conversion_checks():
    result = convert_planned_to_production_order.invoke({
        "planned_order_number": "0000012345",
    })
    assert len(result["pre_conversion_checks"]) > 0
    assert any("capacity" in check.lower() for check in result["pre_conversion_checks"])


def test_message_references_api():
    result = convert_planned_to_production_order.invoke({
        "planned_order_number": "0000012345",
    })
    assert "API_PRODUCTION_ORDER_2_SRV" in result["message"]
