"""Unit tests for generate_shortage_recommendations tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.mrp import generate_shortage_recommendations


def test_critical_shortage_sorted_first():
    shortages = [
        {"material_number": "MAT-002", "plant": "1000", "severity": "medium", "shortage_quantity": 50, "required_date": "2027-01-15"},
        {"material_number": "MAT-001", "plant": "1000", "severity": "critical", "shortage_quantity": 100, "required_date": "2027-01-15"},
    ]
    result = generate_shortage_recommendations.invoke({"shortage_list": shortages})
    assert result["recommendations"][0]["severity"] == "critical"
    assert result["critical_count"] == 1


def test_counts_match_input():
    shortages = [
        {"material_number": "MAT-001", "plant": "1000", "severity": "critical", "shortage_quantity": 100, "required_date": "2027-01-10"},
        {"material_number": "MAT-002", "plant": "1000", "severity": "high", "shortage_quantity": 50, "required_date": "2027-01-15"},
        {"material_number": "MAT-003", "plant": "1000", "severity": "medium", "shortage_quantity": 25, "required_date": "2027-01-20"},
    ]
    result = generate_shortage_recommendations.invoke({"shortage_list": shortages})
    assert result["total_shortages"] == 3
    assert result["critical_count"] == 1
    assert result["high_count"] == 1


def test_critical_requires_escalation():
    shortages = [
        {"material_number": "MAT-001", "plant": "1000", "severity": "critical", "shortage_quantity": 100, "required_date": "2027-01-10"},
    ]
    result = generate_shortage_recommendations.invoke({"shortage_list": shortages})
    assert result["recommendations"][0]["escalation_required"] is True


def test_low_severity_no_escalation():
    shortages = [
        {"material_number": "MAT-001", "plant": "1000", "severity": "low", "shortage_quantity": 5, "required_date": "2027-02-01"},
    ]
    result = generate_shortage_recommendations.invoke({"shortage_list": shortages})
    assert result["recommendations"][0]["escalation_required"] is False


def test_empty_shortage_list():
    result = generate_shortage_recommendations.invoke({"shortage_list": []})
    assert result["total_shortages"] == 0
    assert len(result["recommendations"]) == 0
