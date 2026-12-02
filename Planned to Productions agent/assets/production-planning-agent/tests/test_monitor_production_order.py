"""Unit tests for monitor_production_order tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.execution_monitoring import monitor_production_order, DEVIATION_THRESHOLDS


def test_basic_monitoring():
    result = monitor_production_order.invoke({
        "production_order_number": "0001012345",
    })
    assert result["production_order_number"] == "0001012345"
    assert result["status"] == "PENDING_MCP"


def test_includes_deviation_thresholds():
    result = monitor_production_order.invoke({
        "production_order_number": "0001012345",
    })
    assert "deviation_thresholds" in result
    assert "quantity_variance_pct" in result["deviation_thresholds"]


def test_monitoring_checks_list():
    result = monitor_production_order.invoke({
        "production_order_number": "0001012345",
    })
    assert "completion_percentage" in result["monitoring_checks"]
    assert "schedule_deviation_days" in result["monitoring_checks"]


def test_deviation_thresholds_values():
    assert DEVIATION_THRESHOLDS["quantity_variance_pct"] == 5.0
    assert DEVIATION_THRESHOLDS["schedule_delay_days"] == 1
    assert DEVIATION_THRESHOLDS["scrap_pct"] == 2.0
