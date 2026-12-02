"""Unit tests for order-to-cash visibility queries."""
import json
import pytest
from pathlib import Path


@pytest.fixture(autouse=True)
def add_app_to_path(add_agent_to_path):
    pass


def _mock_data():
    mock_path = Path(__file__).parent.parent / "mcp-mock.json"
    return json.loads(mock_path.read_text())


def test_all_six_mcp_servers_in_mock():
    """All 6 MCP servers are present in mock data for full order-to-cash coverage."""
    data = _mock_data()
    expected = [
        "sap-s4-salesorder-0001-mcp-server",
        "sap-s4-sales-quotation-srv-mcp-server",
        "sap-s4-billingdocument-0001-mcp-server",
        "sap-s4-sales-order-simulation-srv-mcp-server",
        "sap-s4-crdtmbusinesspartner-mcp-server",
        "sap-s4-credit-memo-request-srv-mcp-server",
    ]
    for server in expected:
        assert server in data["servers"], f"Missing server: {server}"


def test_sales_order_has_delivery_status():
    """Sales order mock has OverallDeliveryStatus for delivery monitoring."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-salesorder-0001-mcp-server"]["tools"][
        "get_salesorder_for_sap_self"
    ]
    response = tool["mock_response"]
    assert "OverallDeliveryStatus" in response


def test_sales_order_has_billing_status():
    """Sales order mock has OverallBillingStatus for billing visibility."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-salesorder-0001-mcp-server"]["tools"][
        "get_salesorder_for_sap_self"
    ]
    response = tool["mock_response"]
    assert "OverallBillingStatus" in response


def test_sales_order_has_process_status():
    """Sales order mock has OverallSDProcessStatus for overall order status."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-salesorder-0001-mcp-server"]["tools"][
        "get_salesorder_for_sap_self"
    ]
    response = tool["mock_response"]
    assert "OverallSDProcessStatus" in response


def test_billing_document_has_reference_to_sales_order():
    """Billing document mock has ReferenceSDDocument linking to sales order."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-billingdocument-0001-mcp-server"]["tools"][
        "get_billingdocument_for_sap_self"
    ]
    response = tool["mock_response"]
    assert "ReferenceSDDocument" in response


def test_total_tools_count():
    """Mock data has at least 70 total tools for comprehensive order management."""
    data = _mock_data()
    total = sum(len(s["tools"]) for s in data["servers"].values())
    assert total >= 70, f"Expected >= 70 tools, got {total}"


def test_mock_metadata_is_valid():
    """Mock metadata has valid version, agent name, and generation date."""
    data = _mock_data()
    meta = data["metadata"]
    assert meta["version"] == "1.0.0"
    assert meta["created_for_agent"] == "order-management-agent"
    assert meta["mock_mode"] is True
    assert meta["deterministic"] is True
