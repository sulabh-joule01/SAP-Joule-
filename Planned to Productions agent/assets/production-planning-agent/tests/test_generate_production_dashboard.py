"""Unit tests for generate_production_dashboard tool."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from tools.reporting import generate_production_dashboard


def test_valid_daily_dashboard():
    result = generate_production_dashboard.invoke({
        "plant": "1000",
        "date_from": "2027-01-01",
        "date_to": "2027-01-07",
        "report_type": "daily",
    })
    assert result["status"] == "PENDING_MCP"
    assert result["report_type"] == "daily"
    assert "dashboard_sections" in result


def test_weekly_dashboard():
    result = generate_production_dashboard.invoke({
        "plant": "1000",
        "date_from": "2027-01-01",
        "date_to": "2027-01-31",
        "report_type": "weekly",
    })
    assert result["report_type"] == "weekly"


def test_monthly_dashboard():
    result = generate_production_dashboard.invoke({
        "plant": "1000",
        "date_from": "2027-01-01",
        "date_to": "2027-01-31",
        "report_type": "monthly",
    })
    assert result["report_type"] == "monthly"


def test_invalid_report_type_returns_error():
    result = generate_production_dashboard.invoke({
        "plant": "1000",
        "date_from": "2027-01-01",
        "date_to": "2027-01-31",
        "report_type": "quarterly",
    })
    assert result["status"] == "ERROR"


def test_dashboard_includes_all_sections():
    result = generate_production_dashboard.invoke({
        "plant": "1000",
        "date_from": "2027-01-01",
        "date_to": "2027-01-31",
        "report_type": "weekly",
    })
    sections = result["dashboard_sections"]
    assert "production_overview" in sections
    assert "material_product_readiness" in sections
    assert "production_performance" in sections
    assert "financial_performance" in sections
    assert "workflow_governance" in sections


def test_severity_reference_included():
    result = generate_production_dashboard.invoke({
        "plant": "1000",
        "date_from": "2027-01-01",
        "date_to": "2027-01-31",
        "report_type": "daily",
    })
    assert "severity_reference" in result
    assert "critical" in result["severity_reference"]
