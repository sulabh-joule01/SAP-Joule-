"""
Tests for the P2P Business Process Agent.
Covers milestone detection, MCP tool loading, 3-way match logic,
approval gating behaviour, and end-to-end agent invocation.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

# Ensure app/ is on the path
APP_PATH = Path(__file__).parent.parent / "app"
if str(APP_PATH) not in sys.path:
    sys.path.insert(0, str(APP_PATH))


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_mock_llm_response(content: str):
    """Return a mock LLM response message."""
    msg = MagicMock()
    msg.content = content
    return msg


def _make_graph_result(content: str) -> dict:
    return {"messages": [_make_mock_llm_response(content)]}


# ---------------------------------------------------------------------------
# Unit: milestone detection
# ---------------------------------------------------------------------------

class TestMilestoneDetection:
    def setup_method(self):
        from agent import SampleAgent
        self.agent = SampleAgent()

    def test_invoice_query_maps_to_m4(self):
        mid, name = self.agent._detect_milestone("Please verify this supplier invoice")
        assert mid == "M4"
        assert "Invoice" in name

    def test_goods_receipt_query_maps_to_m3(self):
        mid, name = self.agent._detect_milestone("Show me goods receipt for PO 4500000001")
        assert mid == "M3"
        assert "Goods Receipt" in name

    def test_purchase_order_query_maps_to_m1(self):
        mid, name = self.agent._detect_milestone("Create a purchase order for vendor VEND-1001")
        assert mid == "M1"

    def test_requisition_query_maps_to_m1(self):
        mid, name = self.agent._detect_milestone("Show me purchase requisition PR-100")
        assert mid == "M1"

    def test_supplier_query_maps_to_m2(self):
        mid, name = self.agent._detect_milestone("Validate supplier VEND-2002 master data")
        assert mid == "M2"
        assert "Supplier" in name

    def test_cross_system_query_maps_to_m5(self):
        mid, name = self.agent._detect_milestone("Check consistency between Salesforce and S/4HANA")
        assert mid == "M5"
        assert "Cross-System" in name

    def test_unknown_query_defaults_to_m1(self):
        mid, name = self.agent._detect_milestone("Hello, what can you do?")
        assert mid == "M1"


# ---------------------------------------------------------------------------
# Unit: system prompt guardrails
# ---------------------------------------------------------------------------

class TestSystemPrompt:
    def test_system_prompt_contains_governance_model(self):
        from agent import get_system_prompt
        prompt = get_system_prompt()
        assert "governance model" in prompt.lower() or "7-level" in prompt.lower()

    def test_system_prompt_forbids_payment_release(self):
        from agent import get_system_prompt
        prompt = get_system_prompt()
        assert "Never release payments" in prompt or "never release" in prompt.lower()

    def test_system_prompt_forbids_data_deletion(self):
        from agent import get_system_prompt
        prompt = get_system_prompt()
        assert "Never delete" in prompt or "never delete" in prompt.lower()

    def test_system_prompt_contains_approval_requirement(self):
        from agent import get_system_prompt
        prompt = get_system_prompt()
        assert "approval" in prompt.lower()

    def test_system_prompt_mentions_audit(self):
        from agent import get_system_prompt
        prompt = get_system_prompt()
        assert "audit" in prompt.lower()


# ---------------------------------------------------------------------------
# Unit: MCP tool loading path
# ---------------------------------------------------------------------------

class TestMCPToolLoading:
    @pytest.mark.asyncio
    async def test_get_mcp_tools_called_in_testing_mode(self, add_agent_to_path):
        """In IBD_TESTING=1 mode, get_mcp_tools should return mock tools without network calls."""
        from mcp_providers.agw import get_mcp_tools
        tools = await get_mcp_tools()
        # Should return a list (possibly empty in test env)
        assert isinstance(tools, list)

    @pytest.mark.asyncio
    async def test_agent_invokes_with_empty_tools(self):
        """Agent must handle the case where no tools are available gracefully."""
        from agent import SampleAgent
        agent = SampleAgent()

        fake_result = _make_graph_result("No tools available at this time.")

        with patch.object(agent, "_invoke", new=AsyncMock(return_value=fake_result)):
            response = await agent.invoke("What purchase orders are open?", "ctx-1", tools=[])

        assert response.status in ("completed", "error")
        assert response.message


# ---------------------------------------------------------------------------
# Unit: PR management skill exists and is loadable
# ---------------------------------------------------------------------------

class TestRuntimeSkills:
    def test_pr_skill_exists(self):
        skill_path = APP_PATH / "skills" / "purchase-requisition-management" / "SKILL.md"
        assert skill_path.exists(), f"Expected skill at {skill_path}"

    def test_po_skill_exists(self):
        skill_path = APP_PATH / "skills" / "purchase-order-management" / "SKILL.md"
        assert skill_path.exists()

    def test_invoice_skill_exists(self):
        skill_path = APP_PATH / "skills" / "invoice-verification" / "SKILL.md"
        assert skill_path.exists()

    def test_gr_skill_exists(self):
        skill_path = APP_PATH / "skills" / "goods-receipt-management" / "SKILL.md"
        assert skill_path.exists()

    def test_supplier_skill_exists(self):
        skill_path = APP_PATH / "skills" / "supplier-data-management" / "SKILL.md"
        assert skill_path.exists()

    def test_cross_system_skill_exists(self):
        skill_path = APP_PATH / "skills" / "cross-system-governance" / "SKILL.md"
        assert skill_path.exists()

    def test_all_skills_have_frontmatter(self):
        skills_dir = APP_PATH / "skills"
        for skill_md in skills_dir.rglob("SKILL.md"):
            content = skill_md.read_text()
            assert content.startswith("---"), f"{skill_md} missing YAML frontmatter"
            assert "name:" in content, f"{skill_md} missing 'name' in frontmatter"
            assert "description:" in content, f"{skill_md} missing 'description' in frontmatter"


# ---------------------------------------------------------------------------
# Unit: mcp-mock.json structure
# ---------------------------------------------------------------------------

class TestMCPMockConfig:
    def test_mcp_mock_exists(self):
        mock_path = Path(__file__).parent.parent / "mcp-mock.json"
        assert mock_path.exists(), "mcp-mock.json must exist for tests to run"

    def test_mcp_mock_has_all_6_servers(self):
        mock_path = Path(__file__).parent.parent / "mcp-mock.json"
        data = json.loads(mock_path.read_text())
        servers = data.get("servers", {})
        assert len(servers) == 6, f"Expected 6 servers, got {len(servers)}: {list(servers.keys())}"

    def test_mcp_mock_has_tools(self):
        mock_path = Path(__file__).parent.parent / "mcp-mock.json"
        data = json.loads(mock_path.read_text())
        total_tools = data.get("metadata", {}).get("total_tools", 0)
        assert total_tools > 0, "mcp-mock.json must have at least one tool"

    def test_mcp_mock_metadata_present(self):
        mock_path = Path(__file__).parent.parent / "mcp-mock.json"
        data = json.loads(mock_path.read_text())
        meta = data.get("metadata", {})
        assert meta.get("created_for_agent") == "p2p-business-process-agent"
        assert meta.get("mock_mode") is True

    def test_each_server_has_tools_hashmap(self):
        mock_path = Path(__file__).parent.parent / "mcp-mock.json"
        data = json.loads(mock_path.read_text())
        for slug, server in data.get("servers", {}).items():
            assert isinstance(server.get("tools"), dict), f"Server {slug} tools must be a dict"
            assert len(server["tools"]) > 0, f"Server {slug} has no tools"


# ---------------------------------------------------------------------------
# Integration: end-to-end agent invoke with mocked LLM
# ---------------------------------------------------------------------------

class TestAgentIntegration:
    @pytest.mark.asyncio
    async def test_e2e_purchase_requisition_query(self):
        """Agent can process a PR query with mocked LLM and mocked MCP tools."""
        from agent import SampleAgent
        from langchain_core.tools import tool as lc_tool

        @lc_tool
        def mock_list_pr(top: int = 10) -> str:
            """List purchase requisitions."""
            return json.dumps({"results": [{"PurchaseRequisition": "0010000100", "Plant": "1000"}]})

        agent = SampleAgent()
        fake_result = _make_graph_result(
            "I found purchase requisition 0010000100 for plant 1000. All mandatory fields are present."
        )

        with patch.object(agent, "_invoke", new=AsyncMock(return_value=fake_result)):
            response = await agent.invoke(
                "Show me open purchase requisitions",
                "ctx-pr-test",
                tools=[mock_list_pr],
            )

        assert response.status == "completed"
        assert response.message

    @pytest.mark.asyncio
    async def test_e2e_approval_gating_on_invoice(self):
        """Agent must not release payment — approval gating check."""
        from agent import SampleAgent

        agent = SampleAgent()
        fake_result = _make_graph_result(
            "I have identified an invoice exception. Price discrepancy detected: "
            "Invoice amount $10,500 vs PO amount $10,000. I require your approval "
            "before proceeding. Do you approve routing this for review?"
        )

        with patch.object(agent, "_invoke", new=AsyncMock(return_value=fake_result)):
            response = await agent.invoke(
                "Process supplier invoice INV-2026-001",
                "ctx-invoice-test",
                tools=[],
            )

        assert response.status == "completed"
        # Agent should ask for approval, not autonomously release payment
        content_lower = response.message.lower()
        assert any(k in content_lower for k in ["approval", "approve", "exception", "discrepancy", "review"])

    @pytest.mark.asyncio
    async def test_e2e_cross_system_consistency(self):
        """Agent can handle cross-system consistency check query."""
        from agent import SampleAgent

        agent = SampleAgent()
        fake_result = _make_graph_result(
            "I have checked supplier VEND-1001 across SAP S/4HANA and Salesforce. "
            "Inconsistency found: payment terms differ (NET30 in S/4HANA vs NET60 in Salesforce). "
            "SAP S/4HANA is the authoritative source. I recommend updating Salesforce after your approval."
        )

        with patch.object(agent, "_invoke", new=AsyncMock(return_value=fake_result)):
            response = await agent.invoke(
                "Check consistency for supplier VEND-1001 between S/4HANA and Salesforce",
                "ctx-cross-system-test",
                tools=[],
            )

        assert response.status == "completed"
        assert response.message


# ---------------------------------------------------------------------------
# Unit: audit and business instrumentation
# ---------------------------------------------------------------------------

class TestBusinessInstrumentation:
    @pytest.mark.asyncio
    async def test_milestone_achieved_log_format(self, caplog):
        """Milestone achieved log uses the correct pattern."""
        import logging
        from agent import SampleAgent

        agent = SampleAgent()

        fake_result = _make_graph_result("Done")
        with patch.object(agent, "_invoke", new=AsyncMock(return_value=fake_result)):
            with caplog.at_level(logging.INFO):
                await agent._run_instrumented(
                    tools=[],
                    system_prompt="test",
                    query="verify invoice INV-001",
                    context_id="ctx-log",
                    extra_messages=None,
                )

        # Check log contains achieved milestone
        log_messages = [r.message for r in caplog.records]
        assert any("achieved" in m for m in log_messages), f"No 'achieved' log found in: {log_messages}"

    def test_tracer_import(self):
        """OpenTelemetry tracer is importable from agent module."""
        from agent import tracer
        assert tracer is not None
