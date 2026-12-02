"""Unit tests for create_planned_order tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.planned_orders import create_planned_order


def test_valid_inputs_return_pending_validation():
    result = create_planned_order.invoke({
        "material_number": "FERT-001",
        "plant": "1000",
        "quantity": 100,
        "basic_start_date": "2027-01-10",
        "basic_finish_date": "2027-01-20",
    })
    assert result["status"] == "PENDING_VALIDATION"
    assert "validation_checks" in result


def test_dates_validation_check():
    result = create_planned_order.invoke({
        "material_number": "FERT-001",
        "plant": "1000",
        "quantity": 100,
        "basic_start_date": "2027-01-10",
        "basic_finish_date": "2027-01-20",
    })
    assert result["validation_checks"]["dates_valid"] is True


def test_invalid_date_order_flagged():
    result = create_planned_order.invoke({
        "material_number": "FERT-001",
        "plant": "1000",
        "quantity": 100,
        "basic_start_date": "2027-01-20",
        "basic_finish_date": "2027-01-10",
    })
    assert result["validation_checks"]["dates_valid"] is False


def test_quantity_validation():
    result = create_planned_order.invoke({
        "material_number": "FERT-001",
        "plant": "1000",
        "quantity": 50,
        "basic_start_date": "2027-01-10",
        "basic_finish_date": "2027-01-20",
    })
    assert result["validation_checks"]["quantity_valid"] is True


def test_message_includes_validation_steps():
    result = create_planned_order.invoke({
        "material_number": "FERT-001",
        "plant": "1000",
        "quantity": 100,
        "basic_start_date": "2027-01-10",
        "basic_finish_date": "2027-01-20",
    })
    assert "validate_material_master" in result["message"]
    assert "API_PLANNED_ORDERS" in result["message"]
