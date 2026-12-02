"""Unit tests for human approval routing logic."""
import json
import pytest
from pathlib import Path
from unittest.mock import AsyncMock, patch, MagicMock


@pytest.fixture(autouse=True)
def add_app_to_path(add_agent_to_path):
    pass


def _mock_data():
    mock_path = Path(__file__).parent.parent / "mcp-mock.json"
    return json.loads(mock_path.read_text())


def test_human_approval_skill_file_exists():
    """The human-approval SKILL.md runtime skill file exists."""
    skill_path = Path(__file__).parent.parent / "app" / "skills" / "human-approval" / "SKILL.md"
    assert skill_path.exists(), "human-approval/SKILL.md not found"


def test_credit_management_skill_file_exists():
    """The credit-management SKILL.md runtime skill file exists."""
    skill_path = Path(__file__).parent.parent / "app" / "skills" / "credit-management" / "SKILL.md"
    assert skill_path.exists(), "credit-management/SKILL.md not found"


def test_order_validation_skill_file_exists():
    """The order-validation SKILL.md runtime skill file exists."""
    skill_path = Path(__file__).parent.parent / "app" / "skills" / "order-validation" / "SKILL.md"
    assert skill_path.exists(), "order-validation/SKILL.md not found"


def test_material_availability_skill_file_exists():
    """The material-availability SKILL.md runtime skill file exists."""
    skill_path = Path(__file__).parent.parent / "app" / "skills" / "material-availability" / "SKILL.md"
    assert skill_path.exists(), "material-availability/SKILL.md not found"


def test_human_approval_skill_has_approval_instructions():
    """The human-approval skill contains APPROVE/REJECT/MODIFY instructions."""
    skill_path = Path(__file__).parent.parent / "app" / "skills" / "human-approval" / "SKILL.md"
    content = skill_path.read_text()
    assert "APPROVE" in content
    assert "REJECT" in content
    assert "MODIFY" in content


def test_human_approval_skill_lists_controlled_transactions():
    """Human approval skill lists controlled transactions requiring approval."""
    skill_path = Path(__file__).parent.parent / "app" / "skills" / "human-approval" / "SKILL.md"
    content = skill_path.read_text()
    assert "Credit limit override" in content
    assert "Billing document creation" in content
    assert "Payment clearing" in content


def test_credit_management_skill_has_escalation_rules():
    """Credit management skill contains escalation thresholds."""
    skill_path = Path(__file__).parent.parent / "app" / "skills" / "credit-management" / "SKILL.md"
    content = skill_path.read_text()
    assert "APPROVE" in content or "approval" in content.lower()
    assert "Credit Manager" in content
