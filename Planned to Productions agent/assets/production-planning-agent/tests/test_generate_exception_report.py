"""Unit tests for generate_exception_report tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.reporting import generate_exception_report


def test_basic_exception_report():
    result = generate_exception_report.invoke({"plant": "1000"})
    assert result["plant"] == "1000"
    assert result["status"] == "PENDING_MCP"
    assert "exception_categories" in result


def test_with_critical_filter():
    result = generate_exception_report.invoke({"plant": "1000", "severity_filter": "Critical"})
    assert result["severity_filter"] == "Critical"


def test_invalid_severity_returns_error():
    result = generate_exception_report.invoke({"plant": "1000", "severity_filter": "Extreme"})
    assert result["status"] == "ERROR"


def test_exception_categories_complete():
    result = generate_exception_report.invoke({"plant": "1000"})
    categories = result["exception_categories"]
    assert "material_shortages" in categories
    assert "overdue_production_orders" in categories
    assert "pending_approval_tasks" in categories
