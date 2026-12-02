"""Unit tests for billing document creation."""
import json
import pytest
from pathlib import Path


@pytest.fixture(autouse=True)
def add_app_to_path(add_agent_to_path):
    pass


def _mock_data():
    mock_path = Path(__file__).parent.parent / "mcp-mock.json"
    return json.loads(mock_path.read_text())


def test_billing_server_exists():
    """sap-s4-billingdocument-0001-mcp-server is in mock data."""
    data = _mock_data()
    assert "sap-s4-billingdocument-0001-mcp-server" in data["servers"]


def test_create_billing_from_sd_document_tool_exists():
    """action_createfromsddocument tool exists for billing document creation."""
    data = _mock_data()
    tools = data["servers"]["sap-s4-billingdocument-0001-mcp-server"]["tools"]
    assert "action_createfromsddocument_on_sap_self_billingdocument_type" in tools


def test_post_to_accounting_tool_exists():
    """action_posttoaccounting tool exists for accounting document creation."""
    data = _mock_data()
    tools = data["servers"]["sap-s4-billingdocument-0001-mcp-server"]["tools"]
    assert "action_posttoaccounting_on_sap_self_billingdocument_type" in tools


def test_create_billing_mock_returns_document_number():
    """create_billing mock returns BillingDocument number."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-billingdocument-0001-mcp-server"]["tools"][
        "action_createfromsddocument_on_sap_self_billingdocument_type"
    ]
    response = tool["mock_response"]
    assert "BillingDocument" in response
    assert len(response["BillingDocument"]) > 0


def test_post_to_accounting_returns_accounting_document():
    """post_to_accounting mock returns AccountingDocument reference."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-billingdocument-0001-mcp-server"]["tools"][
        "action_posttoaccounting_on_sap_self_billingdocument_type"
    ]
    response = tool["mock_response"]
    assert "AccountingDocument" in response
    assert "BillingDocument" in response


def test_post_to_accounting_requires_billing_document():
    """post_to_accounting requires BillingDocument as input."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-billingdocument-0001-mcp-server"]["tools"][
        "action_posttoaccounting_on_sap_self_billingdocument_type"
    ]
    required = tool["input_schema"].get("required", [])
    assert "BillingDocument" in required


def test_list_billing_documents_mock():
    """list_billingdocument mock returns results with key billing fields."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-billingdocument-0001-mcp-server"]["tools"][
        "list_billingdocument_for_sap_self"
    ]
    results = tool["mock_response"]["results"]
    assert len(results) >= 1
    for doc in results:
        assert "BillingDocument" in doc
        assert "TotalGrossAmount" in doc
