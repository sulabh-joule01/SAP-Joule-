"""Unit tests for analyze_mrp_shortages tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.mrp import analyze_mrp_shortages, _classify_shortage_severity


def test_severity_classification_none():
    assert _classify_shortage_severity(100, 100) == "none"
    assert _classify_shortage_severity(100, 150) == "none"


def test_severity_classification_low():
    assert _classify_shortage_severity(100, 80) == "low"


def test_severity_classification_medium():
    assert _classify_shortage_severity(100, 50) == "medium"


def test_severity_classification_high():
    assert _classify_shortage_severity(100, 10) == "high"


def test_severity_classification_critical():
    assert _classify_shortage_severity(100, 0) == "critical"


def test_severity_classification_zero_required():
    assert _classify_shortage_severity(0, 50) == "none"


def test_analyze_mrp_shortages_returns_pending_mcp():
    result = analyze_mrp_shortages.invoke({
        "plant": "1000",
        "material_number": "FERT-001",
        "required_quantity": 100,
        "required_date": "2027-01-15",
    })
    assert result["status"] == "PENDING_MCP"
    assert "severity_thresholds" in result


def test_analyze_mrp_shortages_includes_all_inputs():
    result = analyze_mrp_shortages.invoke({
        "plant": "2000",
        "material_number": "ROH-500",
        "required_quantity": 500,
        "required_date": "2027-02-01",
    })
    assert result["plant"] == "2000"
    assert result["material_number"] == "ROH-500"
    assert result["required_quantity"] == 500
