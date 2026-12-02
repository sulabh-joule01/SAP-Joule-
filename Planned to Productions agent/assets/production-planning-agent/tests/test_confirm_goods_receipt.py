"""Unit tests for confirm_goods_receipt tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.execution_monitoring import confirm_goods_receipt


def test_valid_goods_receipt():
    result = confirm_goods_receipt.invoke({
        "production_order_number": "0001012345",
        "confirmed_quantity": 100,
        "storage_location": "0001",
        "posting_date": "2027-01-20",
    })
    assert result["status"] == "PENDING_MCP"
    assert result["confirmed_quantity"] == 100


def test_zero_quantity_blocked():
    result = confirm_goods_receipt.invoke({
        "production_order_number": "0001012345",
        "confirmed_quantity": 0,
        "storage_location": "0001",
        "posting_date": "2027-01-20",
    })
    assert result["status"] == "BLOCKED"
    assert result["error"] == "INVALID_QUANTITY"


def test_negative_quantity_blocked():
    result = confirm_goods_receipt.invoke({
        "production_order_number": "0001012345",
        "confirmed_quantity": -10,
        "storage_location": "0001",
        "posting_date": "2027-01-20",
    })
    assert result["status"] == "BLOCKED"


def test_message_references_correct_api():
    result = confirm_goods_receipt.invoke({
        "production_order_number": "0001012345",
        "confirmed_quantity": 50,
        "storage_location": "0001",
        "posting_date": "2027-01-20",
    })
    assert "API_PROD_ORDER_CONFIRMATION_2_SRV" in result["message"]
