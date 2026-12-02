"""Unit tests for get_production_confirmations tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.execution_monitoring import get_production_confirmations


def test_basic_query():
    result = get_production_confirmations.invoke({
        "production_order_number": "0001012345",
    })
    assert result["production_order_number"] == "0001012345"
    assert result["status"] == "PENDING_MCP"


def test_with_date_filter():
    result = get_production_confirmations.invoke({
        "production_order_number": "0001012345",
        "date_from": "2027-01-01",
    })
    assert result["date_from"] == "2027-01-01"


def test_message_references_correct_api():
    result = get_production_confirmations.invoke({
        "production_order_number": "0001012345",
    })
    assert "API_PROD_ORDER_CONFIRMATION_2_SRV" in result["message"]
