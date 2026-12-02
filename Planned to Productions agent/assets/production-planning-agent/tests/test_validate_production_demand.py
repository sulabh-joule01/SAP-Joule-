"""Unit tests for validate_production_demand tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.demand_planning import validate_production_demand


def test_valid_demand_passes():
    result = validate_production_demand.invoke({"demand_list": [
        {"material_number": "1000234", "plant": "1000", "quantity": 100, "required_date": "2027-01-15", "priority": "1"},
    ]})
    assert result["status"] == "PASS"
    assert result["validated_count"] == 1
    assert result["error_count"] == 0


def test_missing_material_number_fails():
    result = validate_production_demand.invoke({"demand_list": [
        {"plant": "1000", "quantity": 100, "required_date": "2027-01-15"},
    ]})
    assert result["status"] == "FAIL"
    assert result["error_count"] == 1


def test_zero_quantity_fails():
    result = validate_production_demand.invoke({"demand_list": [
        {"material_number": "1000234", "plant": "1000", "quantity": 0, "required_date": "2027-01-15"},
    ]})
    assert result["status"] == "FAIL"


def test_negative_quantity_fails():
    result = validate_production_demand.invoke({"demand_list": [
        {"material_number": "1000234", "plant": "1000", "quantity": -10, "required_date": "2027-01-15"},
    ]})
    assert result["status"] == "FAIL"


def test_duplicate_demand_flagged_as_conflict():
    result = validate_production_demand.invoke({"demand_list": [
        {"material_number": "MAT-001", "plant": "1000", "quantity": 50, "required_date": "2027-02-01"},
        {"material_number": "MAT-001", "plant": "1000", "quantity": 75, "required_date": "2027-02-01"},
    ]})
    assert result["conflict_count"] == 1
    assert result["status"] == "FAIL"


def test_multiple_valid_items():
    result = validate_production_demand.invoke({"demand_list": [
        {"material_number": "MAT-001", "plant": "1000", "quantity": 100, "required_date": "2027-01-10"},
        {"material_number": "MAT-002", "plant": "1000", "quantity": 200, "required_date": "2027-01-15"},
    ]})
    assert result["status"] == "PASS"
    assert result["validated_count"] == 2
