"""Unit tests for sales quotation retrieval tool."""
import json
import pytest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.fixture(autouse=True)
def add_app_to_path(add_agent_to_path):
    pass


def _get_mock_tools():
    mock_path = Path(__file__).parent.parent / "mcp-mock.json"
    return json.loads(mock_path.read_text())


def test_mock_data_has_sales_quotation_server():
    """The mcp-mock.json has the sales quotation MCP server."""
    data = _get_mock_tools()
    assert "sap-s4-sales-quotation-srv-mcp-server" in data["servers"]


def test_list_quotations_tool_exists():
    """list_a_salesquotation_for_api_sales_quotation_srv tool is in the mock."""
    data = _get_mock_tools()
    tools = data["servers"]["sap-s4-sales-quotation-srv-mcp-server"]["tools"]
    assert "list_a_salesquotation_for_api_sales_quotation_srv" in tools


def test_list_quotations_mock_returns_results():
    """Mock response for list quotations contains results array."""
    data = _get_mock_tools()
    tool = data["servers"]["sap-s4-sales-quotation-srv-mcp-server"]["tools"][
        "list_a_salesquotation_for_api_sales_quotation_srv"
    ]
    response = tool["mock_response"]
    assert "results" in response
    assert len(response["results"]) >= 1
    # Verify key fields
    first = response["results"][0]
    assert "SalesQuotation" in first
    assert "SoldToParty" in first
    assert "TotalNetAmount" in first


def test_get_quotation_tool_exists():
    """get_a_salesquotation_for_api_sales_quotation_srv tool is in the mock."""
    data = _get_mock_tools()
    tools = data["servers"]["sap-s4-sales-quotation-srv-mcp-server"]["tools"]
    assert "get_a_salesquotation_for_api_sales_quotation_srv" in tools


def test_get_quotation_mock_has_required_fields():
    """Mock for get quotation has all mandatory fields."""
    data = _get_mock_tools()
    tool = data["servers"]["sap-s4-sales-quotation-srv-mcp-server"]["tools"][
        "get_a_salesquotation_for_api_sales_quotation_srv"
    ]
    response = tool["mock_response"]
    required = ["SalesQuotation", "SoldToParty", "SalesOrganization", "TotalNetAmount"]
    for field in required:
        assert field in response, f"Missing field: {field}"


def test_get_quotation_input_schema_requires_quotation_number():
    """get_quotation tool requires SalesQuotation as input."""
    data = _get_mock_tools()
    tool = data["servers"]["sap-s4-sales-quotation-srv-mcp-server"]["tools"][
        "get_a_salesquotation_for_api_sales_quotation_srv"
    ]
    assert "SalesQuotation" in tool["input_schema"]["properties"]
    assert "SalesQuotation" in tool["input_schema"]["required"]
