"""Unit tests for credit memo request creation."""
import json
import pytest
from pathlib import Path


@pytest.fixture(autouse=True)
def add_app_to_path(add_agent_to_path):
    pass


def _mock_data():
    mock_path = Path(__file__).parent.parent / "mcp-mock.json"
    return json.loads(mock_path.read_text())


def test_credit_memo_server_exists():
    """sap-s4-credit-memo-request-srv-mcp-server is in mock data."""
    data = _mock_data()
    assert "sap-s4-credit-memo-request-srv-mcp-server" in data["servers"]


def test_create_credit_memo_request_tool_exists():
    """create_a_creditmemorequest tool exists."""
    data = _mock_data()
    tools = data["servers"]["sap-s4-credit-memo-request-srv-mcp-server"]["tools"]
    assert "create_a_creditmemorequest_for_api_credit_memo_request_srv" in tools


def test_create_credit_memo_mock_returns_document_number():
    """create_credit_memo mock returns CreditMemoRequest document number."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-credit-memo-request-srv-mcp-server"]["tools"][
        "create_a_creditmemorequest_for_api_credit_memo_request_srv"
    ]
    response = tool["mock_response"]
    assert "CreditMemoRequest" in response
    assert len(response["CreditMemoRequest"]) > 0


def test_create_credit_memo_requires_mandatory_fields():
    """create_credit_memo requires CreditMemoRequestType, SoldToParty, SalesOrganization."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-credit-memo-request-srv-mcp-server"]["tools"][
        "create_a_creditmemorequest_for_api_credit_memo_request_srv"
    ]
    required = tool["input_schema"]["required"]
    assert "CreditMemoRequestType" in required
    assert "SoldToParty" in required
    assert "SalesOrganization" in required


def test_list_credit_memo_requests_mock():
    """list_credit_memo_requests mock returns results."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-credit-memo-request-srv-mcp-server"]["tools"][
        "list_a_creditmemorequest_for_api_credit_memo_request_srv"
    ]
    results = tool["mock_response"]["results"]
    assert len(results) >= 1
    assert "CreditMemoRequest" in results[0]


def test_get_credit_memo_request_has_reference_document():
    """get_credit_memo mock includes ReferenceSDDocument for traceability."""
    data = _mock_data()
    tool = data["servers"]["sap-s4-credit-memo-request-srv-mcp-server"]["tools"][
        "get_a_creditmemorequest_for_api_credit_memo_request_srv"
    ]
    response = tool["mock_response"]
    assert "ReferenceSDDocument" in response
