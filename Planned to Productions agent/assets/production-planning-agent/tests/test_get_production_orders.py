"""Unit tests for get_production_orders tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.production_orders import get_production_orders


def test_basic_query_by_plant():
    result = get_production_orders.invoke({"plant": "1000"})
    assert result["plant"] == "1000"
    assert result["status"] == "PENDING_MCP"


def test_query_with_status_filter():
    result = get_production_orders.invoke({"plant": "1000", "order_status": "REL"})
    assert result["order_status"] == "REL"


def test_message_references_correct_api():
    result = get_production_orders.invoke({"plant": "1000"})
    assert "API_PRODUCTION_ORDER_2_SRV" in result["message"]
