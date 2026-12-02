"""Unit tests for credit limit check and exposure monitoring."""
import json
import pytest
from pathlib import Path


@pytest.fixture(autouse=True)
def add_app_to_path(add_agent_to_path):
    pass


def _mock_data():
    mock_path = Path(__file__).parent.parent / "mcp-mock.json"
    return json.loads(mock_path.read_text())


def test_credit_management_server_exists():
    """sap-s4-crdtmbusinesspartner-mcp-server is in mock data."""
    data = _mock_data()
    assert "sap-s4-crdtmbusinesspartner-mcp-server" in data["servers"]


def test_list_credit_partners_tool_exists():
    """list_creditmgmtbusinesspartner tool is available."""
    data = _mock_data()
    tools = data["servers"]["sap-s4-crdtmbusinesspartner-mcp-server"]["tools"]
    assert "list_creditmgmtbusinesspartner_for_cds_api_crdtmbusinesspartner" in tools


def test_credit_data_has_limit_and_exposure():
    """Credit partner mock has CreditLimit and CreditExposure fields."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-crdtmbusinesspartner-mcp-server"]["tools"][
        "get_creditmgmtbusinesspartner_for_cds_api_crdtmbusinesspartner"
    ]
    response = tool["mock_response"]
    assert "CreditLimit" in response
    assert "CreditExposure" in response
    assert "CreditLimitUtilizationPercentage" in response


def test_credit_data_has_block_indicator():
    """Credit partner mock includes CustomerIsBlocked for block status check."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-crdtmbusinesspartner-mcp-server"]["tools"][
        "get_creditmgmtbusinesspartner_for_cds_api_crdtmbusinesspartner"
    ]
    response = tool["mock_response"]
    assert "CustomerIsBlocked" in response


def test_list_credit_partners_includes_blocked_customer():
    """List mock includes a customer with CustomerIsBlocked=True for testing blocked flow."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-crdtmbusinesspartner-mcp-server"]["tools"][
        "list_creditmgmtbusinesspartner_for_cds_api_crdtmbusinesspartner"
    ]
    results = tool["mock_response"]["results"]
    blocked = [r for r in results if r.get("CustomerIsBlocked") is True]
    assert len(blocked) >= 1, "Need at least one blocked customer for testing"


def test_credit_simulation_server_exists():
    """sap-s4-sales-order-simulation-srv-mcp-server provides credit simulation."""
    data = _mock_data()
    assert "sap-s4-sales-order-simulation-srv-mcp-server" in data["servers"]


def test_credit_simulation_has_credit_check_status():
    """ATP simulation credit result includes CreditCheckStatus."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-sales-order-simulation-srv-mcp-server"]["tools"][
        "get_a_salesordercreditsimulation"
    ]
    response = tool["mock_response"]
    assert "CreditCheckStatus" in response
    assert "CreditLimit" in response
    assert "CreditExposure" in response
