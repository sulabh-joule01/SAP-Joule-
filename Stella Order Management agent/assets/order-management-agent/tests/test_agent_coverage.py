"""Additional coverage tests for agent.py configuration and decorators."""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.fixture(autouse=True)
def add_app_to_path(add_agent_to_path):
    pass


def test_get_model_name():
    """get_model_name returns the expected model string."""
    from agent import get_model_name
    model = get_model_name()
    assert isinstance(model, str)
    assert len(model) > 0


def test_get_temperature():
    """get_temperature returns a float between 0 and 1."""
    from agent import get_temperature
    temp = get_temperature()
    assert isinstance(temp, float)
    assert 0.0 <= temp <= 1.0


def test_thread_ttl_seconds():
    """thread_ttl_seconds returns a positive integer."""
    from agent import thread_ttl_seconds
    ttl = thread_ttl_seconds()
    assert isinstance(ttl, int)
    assert ttl > 0


def test_summarization_trigger_tokens():
    """summarization_trigger_tokens returns a large positive integer."""
    from agent import summarization_trigger_tokens
    tokens = summarization_trigger_tokens()
    assert isinstance(tokens, int)
    assert tokens > 1000


def test_get_summarization_model_name():
    """get_summarization_model_name returns a valid model string."""
    from agent import get_summarization_model_name
    model = get_summarization_model_name()
    assert isinstance(model, str)
    assert len(model) > 0


def test_get_injection_resistance():
    """get_injection_resistance returns a string (can be empty)."""
    from agent import get_injection_resistance
    resistance = get_injection_resistance()
    assert isinstance(resistance, str)


def test_system_prompt_contains_security_guidelines():
    """System prompt includes security guidelines for tool results."""
    from agent import get_system_prompt
    prompt = get_system_prompt()
    assert "Security" in prompt or "security" in prompt.lower()


def test_system_prompt_contains_pagination_instruction():
    """System prompt instructs agent on pagination limits."""
    from agent import get_system_prompt
    prompt = get_system_prompt()
    assert "100" in prompt
    assert "pagination" in prompt.lower() or "page size" in prompt.lower()


def test_agent_response_dataclass():
    """AgentResponse dataclass has correct fields."""
    from agent import AgentResponse
    resp = AgentResponse(status="completed", message="Done")
    assert resp.status == "completed"
    assert resp.message == "Done"


def test_agent_response_error_status():
    """AgentResponse can have error status."""
    from agent import AgentResponse
    resp = AgentResponse(status="error", message="Something failed")
    assert resp.status == "error"


def test_sample_agent_supported_content_types():
    """SampleAgent declares supported content types."""
    from agent import SampleAgent
    assert "text" in SampleAgent.SUPPORTED_CONTENT_TYPES
    assert "text/plain" in SampleAgent.SUPPORTED_CONTENT_TYPES


def test_sample_agent_has_llm():
    """SampleAgent initializes with an LLM."""
    from agent import SampleAgent
    agent = SampleAgent()
    assert agent.llm is not None


def test_all_milestone_methods_callable():
    """All 5 milestone instrumentation methods are callable."""
    from agent import SampleAgent
    agent = SampleAgent()
    for method_name in ["_instrument_m1", "_instrument_m2", "_instrument_m3", "_instrument_m4", "_instrument_m5"]:
        method = getattr(agent, method_name)
        assert callable(method), f"{method_name} is not callable"


@pytest.mark.asyncio
async def test_milestone_m4_delivery_achievement():
    """M4 delivery milestone logs achievement."""
    from agent import SampleAgent
    agent = SampleAgent()
    with patch("agent.logger") as mock_logger:
        await agent._instrument_m4("DEL-800012345", "SO-1000012345", success=True)
        mock_logger.info.assert_called_once()
        assert "M4.achieved" in mock_logger.info.call_args[0][0]


@pytest.mark.asyncio
async def test_milestone_m4_delivery_miss():
    """M4 delivery milestone logs warning on delay."""
    from agent import SampleAgent
    agent = SampleAgent()
    with patch("agent.logger") as mock_logger:
        await agent._instrument_m4("DEL-800012345", "SO-1000012345", success=False, reason="Carrier delay")
        mock_logger.warning.assert_called_once()
        assert "M4.missed" in mock_logger.warning.call_args[0][0]


@pytest.mark.asyncio
async def test_milestone_m2_logs_credit_block_miss():
    """M2 milestone logs warning on credit block with manager."""
    from agent import SampleAgent
    agent = SampleAgent()
    with patch("agent.logger") as mock_logger:
        await agent._instrument_m2("SO-1000012346", success=False, manager_id="MGR-001")
        mock_logger.warning.assert_called_once()
        assert "M2.missed" in mock_logger.warning.call_args[0][0]
        assert "MGR-001" in str(mock_logger.warning.call_args)


@pytest.mark.asyncio
async def test_milestone_m5_billing_failure():
    """M5 milestone logs warning on billing failure."""
    from agent import SampleAgent
    agent = SampleAgent()
    with patch("agent.logger") as mock_logger:
        await agent._instrument_m5("", "SO-1000012345", success=False, reason="Billing condition missing")
        mock_logger.warning.assert_called_once()
        assert "M5.missed" in mock_logger.warning.call_args[0][0]


@pytest.mark.asyncio
async def test_create_graph_returns_compiled_graph():
    """_create_graph returns a compiled graph instance."""
    from agent import SampleAgent
    from langchain_core.tools import BaseTool
    agent = SampleAgent()
    tools = []
    graph = agent._create_graph(agent.llm, tools, "test prompt")
    assert graph is not None


@pytest.mark.asyncio
async def test_invoke_calls_graph_ainvoke():
    """_invoke calls ainvoke on the compiled graph."""
    from agent import SampleAgent
    agent = SampleAgent()

    mock_msg = MagicMock()
    mock_msg.content = "Test response"
    mock_result = {"messages": [mock_msg]}

    mock_graph = AsyncMock()
    mock_graph.ainvoke.return_value = mock_result

    with patch.object(agent, "_create_graph", return_value=mock_graph):
        result = await agent._invoke([], "test prompt", "query", "ctx-001")
        assert result == mock_result
        mock_graph.ainvoke.assert_called_once()
