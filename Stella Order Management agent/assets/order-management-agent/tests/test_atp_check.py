"""Unit tests for material availability (ATP) check and backorder management."""
import json
import pytest
from pathlib import Path


@pytest.fixture(autouse=True)
def add_app_to_path(add_agent_to_path):
    pass


def _mock_data():
    mock_path = Path(__file__).parent.parent / "mcp-mock.json"
    return json.loads(mock_path.read_text())


def test_simulation_server_exists():
    """Sales order simulation MCP server exists in mock data."""
    data = _mock_data()
    assert "sap-s4-sales-order-simulation-srv-mcp-server" in data["servers"]


def test_create_simulation_tool_exists():
    """create_a_salesordersimulation tool is available."""
    data = _mock_data()
    tools = data["servers"]["sap-s4-sales-order-simulation-srv-mcp-server"]["tools"]
    assert "create_a_salesordersimulation_for_api_sales_order_simulation_srv" in tools


def test_create_simulation_requires_key_fields():
    """Simulation creation requires SalesOrderType, SoldToParty, SalesOrganization."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-sales-order-simulation-srv-mcp-server"]["tools"][
        "create_a_salesordersimulation_for_api_sales_order_simulation_srv"
    ]
    required = tool["input_schema"]["required"]
    assert "SalesOrderType" in required
    assert "SoldToParty" in required
    assert "SalesOrganization" in required


def test_simulation_mock_indicates_pricing_completed():
    """Simulation mock includes PricingIsCompleted flag."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-sales-order-simulation-srv-mcp-server"]["tools"][
        "create_a_salesordersimulation_for_api_sales_order_simulation_srv"
    ]
    response = tool["mock_response"]
    assert "PricingIsCompleted" in response


def test_item_simulation_has_confirmed_quantity():
    """Item simulation mock includes ConfirmedQuantity and ConfirmedDeliveryDate."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-sales-order-simulation-srv-mcp-server"]["tools"][
        "get_a_salesorderitemsimulation"
    ]
    response = tool["mock_response"]
    assert "ConfirmedQuantity" in response
    assert "ConfirmedDeliveryDate" in response
    assert "RequestedQuantity" in response


def test_schedule_line_simulation_has_confirmed_data():
    """Schedule line simulation has ConfdOrderQtyByMatlAvailChk for ATP result."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-sales-order-simulation-srv-mcp-server"]["tools"][
        "get_a_salesorderschedulelinesimln"
    ]
    response = tool["mock_response"]
    assert "ConfdOrderQtyByMatlAvailChk" in response
    assert "ConfirmedDeliveryDate" in response


def test_sales_order_schedule_line_exists_for_delivery_monitoring():
    """Schedule lines tool exists for delivery monitoring."""
    data = _mock_data()
    tools = data["servers"]["sap-s4-salesorder-0001-mcp-server"]["tools"]
    assert "list_salesorderscheduleline_for_sap_self" in tools
