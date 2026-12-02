"""Coverage tests for mcp_providers/agw.py."""
import os
import json
import pytest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.fixture(autouse=True)
def add_app_to_path(add_agent_to_path):
    pass


def test_get_user_token_returns_none_when_not_set():
    """get_user_token returns None when no token is set."""
    from mcp_providers.agw import get_user_token, reset_user_token, set_user_token
    # Ensure clean state
    ctx = set_user_token(None)
    try:
        token = get_user_token()
        assert token is None
    finally:
        reset_user_token(ctx)


def test_set_and_get_user_token():
    """set_user_token and get_user_token round-trip a token."""
    from mcp_providers.agw import set_user_token, get_user_token, reset_user_token
    ctx = set_user_token("test-jwt-token")
    try:
        token = get_user_token()
        assert token == "test-jwt-token"
    finally:
        reset_user_token(ctx)


def test_reset_user_token():
    """reset_user_token restores previous state."""
    from mcp_providers.agw import set_user_token, get_user_token, reset_user_token
    ctx1 = set_user_token("token-1")
    ctx2 = set_user_token("token-2")
    assert get_user_token() == "token-2"
    reset_user_token(ctx2)
    assert get_user_token() == "token-1"
    reset_user_token(ctx1)


def test_get_mcp_tools_returns_mock_tools_in_testing_mode():
    """In IBD_TESTING mode, get_mcp_tools returns tools from mcp-mock.json."""
    from mcp_providers.agw import _build_mock_tools
    tools = _build_mock_tools()
    # Should return a list of LangChain tools
    assert isinstance(tools, list)
    assert len(tools) > 0


def test_build_mock_tools_has_sales_order_tools():
    """Mock tools include tools from the sales order MCP server."""
    from mcp_providers.agw import _build_mock_tools
    tools = _build_mock_tools()
    tool_names = [t.name for t in tools]
    # At least one sales order tool should be present
    sales_order_tools = [n for n in tool_names if "salesorder" in n.lower()]
    assert len(sales_order_tools) > 0


def test_build_mock_tools_has_billing_tools():
    """Mock tools include tools from the billing document MCP server."""
    from mcp_providers.agw import _build_mock_tools
    tools = _build_mock_tools()
    tool_names = [t.name for t in tools]
    billing_tools = [n for n in tool_names if "billing" in n.lower() or "billingdocument" in n.lower()]
    assert len(billing_tools) > 0


def test_build_mock_tools_has_credit_tools():
    """Mock tools include tools from the credit management MCP server."""
    from mcp_providers.agw import _build_mock_tools
    tools = _build_mock_tools()
    tool_names = [t.name for t in tools]
    credit_tools = [n for n in tool_names if "credit" in n.lower() or "crdtm" in n.lower()]
    assert len(credit_tools) > 0


def test_build_mock_tools_all_callable():
    """All mock tools are callable LangChain tools."""
    from mcp_providers.agw import _build_mock_tools
    from langchain_core.tools import BaseTool
    tools = _build_mock_tools()
    for tool in tools:
        assert isinstance(tool, BaseTool), f"{tool.name} is not a BaseTool"


@pytest.mark.asyncio
async def test_get_mcp_tools_uses_mock_in_testing():
    """get_mcp_tools uses mock tools when IBD_TESTING is set."""
    from mcp_providers.agw import get_mcp_tools
    # IBD_TESTING is already set to '1' by conftest.py
    assert os.environ.get("IBD_TESTING") == "1"
    tools = await get_mcp_tools()
    assert isinstance(tools, list)
    assert len(tools) > 0


def test_get_user_sub_returns_string():
    """get_user_sub returns a string (user identifier or fallback)."""
    from mcp_providers.agw import get_user_sub, set_user_token, reset_user_token
    ctx = set_user_token(None)
    try:
        sub = get_user_sub()
        assert isinstance(sub, str)
    finally:
        reset_user_token(ctx)
