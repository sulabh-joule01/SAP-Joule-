"""Integration test: end-to-end agent flow with mocked LLM and MCP tools."""
import json
import pytest
import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.fixture(autouse=True)
def add_app_to_path(add_agent_to_path):
    pass


def _make_mock_tools():
    """Create mock LangChain tools from mcp-mock.json."""
    mock_path = Path(__file__).parent.parent / "mcp-mock.json"
    data = json.loads(mock_path.read_text())
    tools = []
    for server_slug, server in data["servers"].items():
        for tool_name, tool_def in server["tools"].items():
            mock_tool = MagicMock()
            mock_tool.name = tool_name
            mock_tool.description = tool_def["description"]
            mock_tool.args_schema = None
            tools.append(mock_tool)
    return tools


def test_agent_imports_successfully():
    """Agent module imports without errors."""
    from agent import SampleAgent, get_system_prompt
    agent = SampleAgent()
    assert agent is not None


def test_system_prompt_contains_key_instructions():
    """System prompt includes critical agent behavior rules."""
    from agent import get_system_prompt
    prompt = get_system_prompt()
    assert "order-to-cash" in prompt.lower() or "Order Management" in prompt
    assert "NEVER delete" in prompt or "never delete" in prompt.lower()
    assert "approval" in prompt.lower() or "APPROVAL" in prompt


def test_milestone_instrumentation_methods_exist():
    """Agent has all 5 milestone instrumentation methods."""
    from agent import SampleAgent
    agent = SampleAgent()
    assert hasattr(agent, "_instrument_m1")
    assert hasattr(agent, "_instrument_m2")
    assert hasattr(agent, "_instrument_m3")
    assert hasattr(agent, "_instrument_m4")
    assert hasattr(agent, "_instrument_m5")


@pytest.mark.asyncio
async def test_milestone_m1_logs_achievement():
    """M1 milestone logs correct achievement message."""
    import logging
    from agent import SampleAgent
    agent = SampleAgent()
    with patch("agent.logger") as mock_logger:
        await agent._instrument_m1("QT-2000005678", "SO-1000012347", success=True)
        mock_logger.info.assert_called_once()
        call_args = mock_logger.info.call_args
        assert "M1.achieved" in call_args[0][0]


@pytest.mark.asyncio
async def test_milestone_m1_logs_miss():
    """M1 milestone logs warning on miss."""
    from agent import SampleAgent
    agent = SampleAgent()
    with patch("agent.logger") as mock_logger:
        await agent._instrument_m1("QT-2000005678", "", success=False, reason="Customer data incomplete")
        mock_logger.warning.assert_called_once()
        call_args = mock_logger.warning.call_args
        assert "M1.missed" in call_args[0][0]


@pytest.mark.asyncio
async def test_milestone_m2_logs_achievement():
    """M2 milestone logs correct achievement."""
    from agent import SampleAgent
    agent = SampleAgent()
    with patch("agent.logger") as mock_logger:
        await agent._instrument_m2("SO-1000012345", success=True)
        mock_logger.info.assert_called_once()
        assert "M2.achieved" in mock_logger.info.call_args[0][0]


@pytest.mark.asyncio
async def test_milestone_m3_logs_backorder_miss():
    """M3 milestone logs warning with backorder details."""
    from agent import SampleAgent
    agent = SampleAgent()
    with patch("agent.logger") as mock_logger:
        await agent._instrument_m3("SO-1000012345", success=False, details="MAT-IND-001: 2 EA backordered")
        mock_logger.warning.assert_called_once()
        assert "M3.missed" in mock_logger.warning.call_args[0][0]


@pytest.mark.asyncio
async def test_milestone_m5_logs_billing_settlement():
    """M5 milestone logs billing and payment settlement."""
    from agent import SampleAgent
    agent = SampleAgent()
    with patch("agent.logger") as mock_logger:
        await agent._instrument_m5("BD-9000012345", "SO-1000012345", success=True)
        mock_logger.info.assert_called_once()
        assert "M5.achieved" in mock_logger.info.call_args[0][0]


@pytest.mark.asyncio
async def test_agent_stream_with_no_tools_returns_response():
    """Agent stream returns a response even when no tools are provided."""
    from agent import SampleAgent
    agent = SampleAgent()

    # Mock the LLM to avoid real AI Core calls
    mock_msg = MagicMock()
    mock_msg.content = "I can help you manage sales orders. How can I assist?"

    with patch.object(agent, "_invoke", new_callable=AsyncMock) as mock_invoke:
        mock_invoke.return_value = {"messages": [mock_msg]}

        results = []
        async for chunk in agent.stream("List open sales orders", "test-context-001", tools=[]):
            results.append(chunk)

        assert len(results) >= 1
        final = results[-1]
        assert final["is_task_complete"] is True
        assert len(final["content"]) > 0


@pytest.mark.asyncio
async def test_agent_invoke_returns_completed_status():
    """Agent invoke returns AgentResponse with completed status."""
    from agent import SampleAgent, AgentResponse
    agent = SampleAgent()

    mock_msg = MagicMock()
    mock_msg.content = "Sales order 1000012345 found. Status: In Process."

    with patch.object(agent, "_invoke", new_callable=AsyncMock) as mock_invoke:
        mock_invoke.return_value = {"messages": [mock_msg]}

        response = await agent.invoke("Get sales order 1000012345", "test-context-002", tools=[])

        assert isinstance(response, AgentResponse)
        assert response.status == "completed"
        assert len(response.message) > 0


@pytest.mark.asyncio
async def test_agent_stream_handles_exception_gracefully():
    """Agent stream handles exceptions and returns error response."""
    from agent import SampleAgent
    agent = SampleAgent()

    with patch.object(agent, "_invoke", new_callable=AsyncMock) as mock_invoke:
        mock_invoke.side_effect = Exception("Network error")

        results = []
        async for chunk in agent.stream("test query", "test-context-003", tools=[]):
            results.append(chunk)

        # Should have at least one result (the initial "Processing..." + final error)
        final = [r for r in results if r["is_task_complete"]]
        assert len(final) >= 1
