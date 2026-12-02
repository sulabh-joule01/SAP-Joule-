"""Unit tests for get_planned_independent_requirements tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.demand_planning import get_planned_independent_requirements


def test_basic_request_without_material_filter():
    result = get_planned_independent_requirements.invoke({
        "plant": "1000",
        "date_from": "2027-01-01",
        "date_to": "2027-01-31",
    })
    assert result["plant"] == "1000"
    assert result["date_from"] == "2027-01-01"
    assert result["date_to"] == "2027-01-31"
    assert result["status"] == "PENDING_MCP"


def test_request_with_material_filter():
    result = get_planned_independent_requirements.invoke({
        "plant": "1000",
        "date_from": "2027-01-01",
        "date_to": "2027-03-31",
        "material_number": "FERT-001",
    })
    assert result["material_number"] == "FERT-001"


def test_message_references_correct_api():
    result = get_planned_independent_requirements.invoke({
        "plant": "1000",
        "date_from": "2027-01-01",
        "date_to": "2027-01-31",
    })
    assert "API_PLND_INDEP_RQMT_SRV" in result["message"]
