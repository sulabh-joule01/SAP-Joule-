"""Unit tests for order validation and completeness checking."""
import json
import pytest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.fixture(autouse=True)
def add_app_to_path(add_agent_to_path):
    pass


def _mock_data():
    mock_path = Path(__file__).parent.parent / "mcp-mock.json"
    return json.loads(mock_path.read_text())


def test_get_sales_order_has_partner_function_fields():
    """get_salesorder includes SoldToParty and ShipToParty needed for validation."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-salesorder-0001-mcp-server"]["tools"][
        "get_salesorder_for_sap_self"
    ]
    response = tool["mock_response"]
    assert "SoldToParty" in response
    assert "ShipToParty" in response


def test_get_sales_order_has_payment_terms():
    """get_salesorder includes PaymentTerms for financial validation."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-salesorder-0001-mcp-server"]["tools"][
        "get_salesorder_for_sap_self"
    ]
    response = tool["mock_response"]
    assert "PaymentTerms" in response


def test_get_sales_order_has_delivery_date():
    """get_salesorder includes RequestedDeliveryDate for completeness check."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-salesorder-0001-mcp-server"]["tools"][
        "get_salesorder_for_sap_self"
    ]
    response = tool["mock_response"]
    assert "RequestedDeliveryDate" in response


def test_sales_order_items_have_plant():
    """Sales order item mock includes Plant for material validation."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-salesorder-0001-mcp-server"]["tools"][
        "list_salesorderitem_for_sap_self"
    ]
    items = tool["mock_response"]["results"]
    for item in items:
        assert "Plant" in item
        assert "Material" in item


def test_sales_order_items_have_pricing():
    """Sales order items include NetAmount for pricing completeness check."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-salesorder-0001-mcp-server"]["tools"][
        "list_salesorderitem_for_sap_self"
    ]
    items = tool["mock_response"]["results"]
    for item in items:
        assert "NetAmount" in item


def test_sales_order_has_incoterms_for_international():
    """get_salesorder includes IncotermsClassification for international validation."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-salesorder-0001-mcp-server"]["tools"][
        "get_salesorder_for_sap_self"
    ]
    response = tool["mock_response"]
    assert "IncotermsClassification" in response
