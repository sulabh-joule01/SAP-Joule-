"""Integration test: full Plan-to-Produce workflow with mocked LLM and MCP tools."""
import os
import sys
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))


@pytest.fixture
def mock_tools():
    """Return a minimal list of mock LangChain tools."""
    tool1 = MagicMock()
    tool1.name = "validate_material_master"
    tool1.description = "Validate material master data"
    return [tool1]


@pytest.fixture
def mock_llm_response():
    """Mock LLM response for the agent."""
    mock_message = MagicMock()
    mock_message.content = (
        "I have completed the Plan-to-Produce workflow:\n"
        "1. Material master validated for FERT-001 in plant 1000 — all mandatory fields present.\n"
        "2. Production demand confirmed: 100 units required by 2027-01-20.\n"
        "3. MRP analysis completed: no critical shortages identified.\n"
        "4. Planned order created: order 0000012345.\n"
        "5. Production order converted and routed to Production Manager for release approval.\n"
        "6. Execution monitoring active. Dashboard available on request."
    )
    return {"messages": [mock_message]}


@pytest.mark.asyncio
async def test_full_plan_to_produce_workflow(mock_tools, mock_llm_response):
    """Test end-to-end Plan-to-Produce agent flow with mocked LLM and tools."""
    from agent import SampleAgent
    with patch.object(SampleAgent, "_invoke", new_callable=AsyncMock, return_value=mock_llm_response):
        agent = SampleAgent()
        result = await agent.invoke(
            query=(
                "Validate material FERT-001 in plant 1000, check MRP, "
                "create planned order for 100 units, convert to production order, "
                "and generate a production dashboard"
            ),
            context_id="test-integration-001",
            tools=mock_tools,
        )

    assert result.status == "completed"
    assert "workflow" in result.message.lower() or "material" in result.message.lower()


@pytest.mark.asyncio
async def test_material_validation_milestone_logged(mock_tools, caplog):
    """Test that M1 milestone is logged when material validation is requested."""
    import logging
    from agent import SampleAgent
    mock_response = {"messages": [MagicMock(content="Material master validated successfully.")]}
    
    with patch.object(SampleAgent, "_invoke", new_callable=AsyncMock, return_value=mock_response):
        with caplog.at_level(logging.INFO, logger="agent"):
            agent = SampleAgent()
            await agent.invoke(
                query="Validate material master for material 1000234 in plant 1000",
                context_id="test-milestone-001",
                tools=mock_tools,
            )
    
    assert any("M1.achieved" in record.message for record in caplog.records)


@pytest.mark.asyncio
async def test_mrp_milestone_logged(mock_tools, caplog):
    """Test that M3 milestone is logged when MRP analysis is requested."""
    import logging
    from agent import SampleAgent
    mock_response = {"messages": [MagicMock(content="MRP analysis complete, 2 shortages found.")]}
    
    with patch.object(SampleAgent, "_invoke", new_callable=AsyncMock, return_value=mock_response):
        with caplog.at_level(logging.INFO, logger="agent"):
            agent = SampleAgent()
            await agent.invoke(
                query="Run MRP analysis and check for material shortage",
                context_id="test-milestone-003",
                tools=mock_tools,
            )
    
    assert any("M3.achieved" in record.message for record in caplog.records)


@pytest.mark.asyncio
async def test_production_order_milestone_logged(mock_tools, caplog):
    """Test that M4 milestone is logged when production order creation is requested."""
    import logging
    from agent import SampleAgent
    mock_response = {"messages": [MagicMock(content="Production order 0001012345 created.")]}
    
    with patch.object(SampleAgent, "_invoke", new_callable=AsyncMock, return_value=mock_response):
        with caplog.at_level(logging.INFO, logger="agent"):
            agent = SampleAgent()
            await agent.invoke(
                query="Create a production order for FERT-001",
                context_id="test-milestone-004",
                tools=mock_tools,
            )
    
    assert any("M4.achieved" in record.message for record in caplog.records)
