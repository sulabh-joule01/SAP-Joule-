"""Unit tests for sales order creation tool."""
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


def test_sales_order_server_exists():
    """The sap-s4-salesorder-0001-mcp-server is in mock data."""
    data = _mock_data()
    assert "sap-s4-salesorder-0001-mcp-server" in data["servers"]


def test_create_sales_order_tool_exists():
    """create_salesorder_for_sap_self tool exists."""
    data = _mock_data()
    tools = data["servers"]["sap-s4-salesorder-0001-mcp-server"]["tools"]
    assert "create_salesorder_for_sap_self" in tools


def test_create_sales_order_mock_returns_document_number():
    """create_salesorder mock returns a valid SalesOrder document number."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-salesorder-0001-mcp-server"]["tools"][
        "create_salesorder_for_sap_self"
    ]
    response = tool["mock_response"]
    assert "SalesOrder" in response
    assert len(response["SalesOrder"]) > 0


def test_create_sales_order_requires_mandatory_fields():
    """create_salesorder input schema requires SalesOrderType, SoldToParty, SalesOrganization."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-salesorder-0001-mcp-server"]["tools"][
        "create_salesorder_for_sap_self"
    ]
    required = tool["input_schema"]["required"]
    assert "SalesOrderType" in required
    assert "SoldToParty" in required
    assert "SalesOrganization" in required


def test_list_sales_orders_mock_returns_results():
    """list_salesorder mock returns results array with key fields."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-salesorder-0001-mcp-server"]["tools"][
        "list_salesorder_for_sap_self"
    ]
    response = tool["mock_response"]
    assert "results" in response
    assert len(response["results"]) >= 1
    first = response["results"][0]
    assert "SalesOrder" in first
    assert "SoldToParty" in first
    assert "TotalNetAmount" in first


def test_get_sales_order_mock_has_credit_status():
    """get_salesorder mock includes CreditStatus field for credit check."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-salesorder-0001-mcp-server"]["tools"][
        "get_salesorder_for_sap_self"
    ]
    response = tool["mock_response"]
    assert "SalesOrder" in response
    assert "CreditStatus" in response
