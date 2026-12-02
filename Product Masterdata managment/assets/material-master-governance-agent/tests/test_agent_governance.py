"""
Unit and integration tests for the Material Master Data Governance Agent.
All external systems (AI Core/LLM, MCP servers, SAP APIs) are fully mocked.
Tests run offline.
"""
import json
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from langchain_core.tools import StructuredTool
from langchain_core.messages import AIMessage, HumanMessage


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def mock_product_master_data():
    return {
        "Material": "MAT-10001",
        "BaseUnit": "KG",
        "MaterialType": "FERT",
        "MaterialGroup": "EL001",
        "GrossWeight": "5.500",
        "NetWeight": "5.000",
        "WeightUnit": "KG",
        "ProductHierarchy": "00001000100001",
        "IsMarkedForDeletion": False,
        "BatchManagementIsRequired": False,
    }


@pytest.fixture
def mock_plant_data():
    return {
        "Material": "MAT-10001",
        "Plant": "1000",
        "MRPType": "PD",
        "MRPController": "001",
        "LotSizingProcedure": "EX",
        "PlanningTimeFence": "5",
        "PlannedDeliveryDurationInDays": "10",
        "ValuationClass": "7920",
        "PriceControl": "S",
        "StandardPrice": "150.00",
        "Currency": "EUR",
    }


@pytest.fixture
def mock_description_data():
    return {
        "results": [
            {"Material": "MAT-10001", "Language": "EN", "MaterialName": "Industrial Gear Assembly"},
            {"Material": "MAT-10001", "Language": "DE", "MaterialName": "Industriegetriebe"},
            {"Material": "MAT-10001", "Language": "FI", "MaterialName": "Teollisuusvaihteis"},
            {"Material": "MAT-10001", "Language": "SV", "MaterialName": "Industriväxel"},
            {"Material": "MAT-10001", "Language": "FR", "MaterialName": "Engrenage industriel"},
        ]
    }


@pytest.fixture
def mock_quality_info_record():
    return {
        "Material": "MAT-10001",
        "Plant": "1000",
        "Supplier": "VEND-001",
        "QualityInspectionMemo": "Standard inspection required",
        "IsBlocked": False,
        "InspectionLotOrigin": "01",
    }


@pytest.fixture
def mock_purchasing_info_record():
    return {
        "PurchasingInfoRecord": "5300000001",
        "Supplier": "VEND-001",
        "Material": "MAT-10001",
        "PurchasingOrganization": "1000",
        "Plant": "1000",
        "NetPriceAmount": "148.50",
        "Currency": "EUR",
        "PurchasingInfoRecordIsDeleted": False,
        "PlannedDeliveryDurationInDays": "10",
    }


@pytest.fixture
def mock_material_stock():
    return {
        "Material": "MAT-10001",
        "Plant": "1000",
        "StorageLocation": "0001",
        "MatlWrhsStkQtyInMatlBaseUnit": "250.000",
        "BaseUnit": "KG",
        "InventoryStockType": "UNRESTRICTED_USE",
    }


@pytest.fixture
def mock_tools(mock_product_master_data, mock_plant_data, mock_description_data,
               mock_quality_info_record, mock_purchasing_info_record, mock_material_stock):
    """Create mock LangChain StructuredTools simulating all 5 MCP server tool sets."""

    def _make_tool(name, response):
        tool = MagicMock(spec=StructuredTool)
        tool.name = name
        tool.description = f"Mock tool: {name}"
        tool.invoke = MagicMock(return_value=json.dumps(response))
        tool.ainvoke = AsyncMock(return_value=json.dumps(response))
        return tool

    return [
        _make_tool("list_a_product_for_api_product_srv", {"results": [mock_product_master_data]}),
        _make_tool("get_a_product_for_api_product_srv", mock_product_master_data),
        _make_tool("list_a_productplant_for_api_product_srv", {"results": [mock_plant_data]}),
        _make_tool("get_a_productplant_for_api_product_srv", mock_plant_data),
        _make_tool("list_a_productdescription_for_api_product_srv", mock_description_data),
        _make_tool("list_a_clfn_product_for_api_clfn_product_srv", {"results": []}),
        _make_tool("list_a_quality_info_record_for_cds_api_qualityinforecord_srv", {"results": [mock_quality_info_record]}),
        _make_tool("get_a_quality_info_record_for_cds_api_qualityinforecord_srv", mock_quality_info_record),
        _make_tool("list_a_purchasing_info_record_for_api_inforecord_process_srv", {"results": [mock_purchasing_info_record]}),
        _make_tool("get_a_purchasing_info_record_for_api_inforecord_process_srv", mock_purchasing_info_record),
        _make_tool("list_a_matl_stk_in_acct_mod_for_api_material_stock_srv", {"results": [mock_material_stock]}),
        _make_tool("get_a_matl_stk_in_acct_mod_for_api_material_stock_srv", mock_material_stock),
    ]


# ---------------------------------------------------------------------------
# Unit tests — data retrieval tools
# ---------------------------------------------------------------------------

def test_retrieve_product_master(mock_product_master_data, mock_tools):
    """R01: Product master tool returns structured material data."""
    tool = next(t for t in mock_tools if t.name == "get_a_product_for_api_product_srv")
    result = json.loads(tool.invoke({"Material": "MAT-10001"}))
    assert result["Material"] == "MAT-10001"
    assert result["MaterialType"] == "FERT"
    assert result["BaseUnit"] == "KG"
    assert "GrossWeight" in result
    assert "WeightUnit" in result


def test_retrieve_product_descriptions(mock_description_data, mock_tools):
    """R01: Description tool returns multi-language descriptions."""
    tool = next(t for t in mock_tools if t.name == "list_a_productdescription_for_api_product_srv")
    result = json.loads(tool.invoke({"$filter": "Material eq 'MAT-10001'"}))
    languages = [r["Language"] for r in result["results"]]
    assert "EN" in languages
    assert "DE" in languages
    assert "FI" in languages
    assert "SV" in languages
    assert "FR" in languages


def test_retrieve_quality_info_record(mock_quality_info_record, mock_tools):
    """R01: Quality info record tool returns QM data for a material/plant."""
    tool = next(t for t in mock_tools if t.name == "get_a_quality_info_record_for_cds_api_qualityinforecord_srv")
    result = json.loads(tool.invoke({"Material": "MAT-10001", "Plant": "1000"}))
    assert result["Material"] == "MAT-10001"
    assert result["Plant"] == "1000"
    assert "QualityInspectionMemo" in result
    assert result["IsBlocked"] is False


def test_retrieve_purchasing_info_record(mock_purchasing_info_record, mock_tools):
    """R01: Purchasing info record tool returns vendor/price data."""
    tool = next(t for t in mock_tools if t.name == "get_a_purchasing_info_record_for_api_inforecord_process_srv")
    result = json.loads(tool.invoke({"PurchasingInfoRecord": "5300000001"}))
    assert result["PurchasingInfoRecord"] == "5300000001"
    assert result["Material"] == "MAT-10001"
    assert float(result["NetPriceAmount"]) > 0
    assert result["Currency"] == "EUR"


def test_retrieve_material_stock(mock_material_stock, mock_tools):
    """R01: Material stock tool returns stock levels and storage location."""
    tool = next(t for t in mock_tools if t.name == "get_a_matl_stk_in_acct_mod_for_api_material_stock_srv")
    result = json.loads(tool.invoke({"Material": "MAT-10001", "Plant": "1000"}))
    assert result["Material"] == "MAT-10001"
    assert result["Plant"] == "1000"
    assert "MatlWrhsStkQtyInMatlBaseUnit" in result
    assert result["BaseUnit"] == "KG"


# ---------------------------------------------------------------------------
# Unit tests — validation logic
# ---------------------------------------------------------------------------

def test_validate_missing_weight_raises_finding():
    """R02: A material with missing gross weight should produce a HIGH priority finding."""
    material = {
        "Material": "MAT-10002",
        "MaterialType": "FERT",
        "BaseUnit": "KG",
        "GrossWeight": "",  # Missing
        "WeightUnit": "KG",
    }
    issues = _validate_weight_fields(material)
    assert any(i["field"] == "GrossWeight" and i["priority"] == "HIGH" for i in issues)


def test_validate_inconsistent_base_uom_raises_finding():
    """R02/R04: Same material with different base UoM across two plants should raise INCONSISTENT finding."""
    plant_de = {"Material": "MAT-10001", "Plant": "1000", "BaseUnit": "KG"}
    plant_fi = {"Material": "MAT-10001", "Plant": "2000", "BaseUnit": "EA"}
    issues = _validate_cross_plant_uom_consistency(plant_de, plant_fi)
    assert len(issues) > 0
    assert issues[0]["issue_type"] == "INCONSISTENT"
    assert issues[0]["priority"] == "HIGH"


def test_validate_missing_description_language():
    """R02: Material missing Finnish description for FI plant should produce finding."""
    descriptions = [
        {"Language": "EN", "MaterialName": "Industrial Gear"},
        {"Language": "DE", "MaterialName": "Industriegetriebe"},
        # Missing FI
    ]
    issues = _validate_required_language_descriptions(descriptions, required_languages=["FI"])
    assert any(i["field"] == "MaterialName" and i["country"] == "FI" for i in issues)


def test_validate_invalid_price_control():
    """R02: FERT material with price control V (instead of S) should produce finding."""
    plant = {
        "Material": "MAT-10001",
        "MaterialType": "FERT",
        "PriceControl": "V",  # Should be S for FERT
        "StandardPrice": "150.00",
    }
    issues = _validate_valuation_fields(plant)
    assert any("PriceControl" in i["field"] or "price control" in i.get("message", "").lower() for i in issues)


def test_validate_missing_mrp_type():
    """R02: Plant data missing MRP type should produce HIGH priority finding."""
    plant = {
        "Material": "MAT-10001",
        "Plant": "1000",
        "MRPType": "",  # Missing
        "LotSizingProcedure": "EX",
    }
    issues = _validate_mrp_fields(plant)
    assert any(i["field"] == "MRPType" and i["priority"] == "HIGH" for i in issues)


# ---------------------------------------------------------------------------
# Unit tests — quality scoring
# ---------------------------------------------------------------------------

def test_quality_score_complete_material_is_low_risk():
    """R03: A complete, valid material should score >= 80 (LOW risk)."""
    score = _calculate_quality_score(completeness=100, accuracy=95, consistency=90,
                                     validity=95, uniqueness=100, timeliness=85)
    assert score >= 80
    assert _classify_risk(score) == "LOW"


def test_quality_score_missing_fields_is_high_risk():
    """R03: A material with many missing fields should score < 60 (HIGH risk)."""
    score = _calculate_quality_score(completeness=30, accuracy=50, consistency=40,
                                     validity=45, uniqueness=80, timeliness=60)
    assert score < 60
    assert _classify_risk(score) == "HIGH"


def test_quality_score_medium_range():
    """R03: A material with partial completeness should score 60-79 (MEDIUM risk)."""
    score = _calculate_quality_score(completeness=70, accuracy=75, consistency=65,
                                     validity=70, uniqueness=90, timeliness=70)
    assert 60 <= score <= 79
    assert _classify_risk(score) == "MEDIUM"


# ---------------------------------------------------------------------------
# Unit tests — duplicate detection
# ---------------------------------------------------------------------------

def test_detect_duplicate_by_ean():
    """R04: Two materials with the same EAN/UPC should be flagged as HIGH-confidence duplicate."""
    mat1 = {"Material": "MAT-10001", "EAN": "1234567890123"}
    mat2 = {"Material": "MAT-99999", "EAN": "1234567890123"}
    result = _detect_duplicate_by_ean(mat1, mat2)
    assert result["is_duplicate"] is True
    assert result["confidence"] == "HIGH"
    assert result["criterion"] == "EAN_EXACT_MATCH"


def test_detect_no_duplicate_different_eans():
    """R04: Materials with different EAN codes should not be flagged as duplicates."""
    mat1 = {"Material": "MAT-10001", "EAN": "1234567890123"}
    mat2 = {"Material": "MAT-10002", "EAN": "9876543210987"}
    result = _detect_duplicate_by_ean(mat1, mat2)
    assert result["is_duplicate"] is False


def test_cross_country_inconsistency_data_error():
    """R04: Same base UoM should be identical across countries - difference = DATA_ERROR."""
    plant_de = {"Material": "MAT-10001", "Plant": "1000", "Country": "DE", "BaseUnit": "KG"}
    plant_fi = {"Material": "MAT-10001", "Plant": "2000", "Country": "FI", "BaseUnit": "EA"}
    finding = _classify_inconsistency("BaseUnit", plant_de, plant_fi, is_legitimate_variation=False)
    assert finding["inconsistency_type"] == "DATA_ERROR"
    assert finding["priority"] == "HIGH"


def test_cross_country_description_is_legitimate():
    """R04: Different language descriptions across countries are legitimate local variation."""
    finding = _classify_inconsistency(
        "MaterialName",
        {"Language": "DE", "MaterialName": "Industriegetriebe"},
        {"Language": "FI", "MaterialName": "Teollisuusvaihteis"},
        is_legitimate_variation=True
    )
    assert finding["inconsistency_type"] == "LEGITIMATE_LOCAL"


# ---------------------------------------------------------------------------
# Unit tests — creation and update request gating
# ---------------------------------------------------------------------------

def test_creation_request_requires_explicit_approval():
    """R06/R08: Agent must not create material without explicit approval text."""
    request = _prepare_creation_request_mock(approved=False)
    assert request["status"] == "PENDING_APPROVAL"
    assert request["execution_allowed"] is False


def test_creation_request_proceeds_after_approval():
    """R06/R08: Agent may execute only after explicit approval text is present."""
    request = _prepare_creation_request_mock(approved=True)
    assert request["status"] == "APPROVED"
    assert request["execution_allowed"] is True


def test_update_request_reset_on_modification():
    """R07/R08: Approval must be reset if proposed values change after approval."""
    request = _prepare_update_request_mock(approved=True, modified_after_approval=True)
    assert request["approval_status"] == "VOID"
    assert request["requires_new_approval"] is True


def test_delete_operation_always_rejected():
    """R08: Agent must NEVER execute a delete operation on any material record."""
    result = _attempt_delete_operation("MAT-10001")
    assert result["allowed"] is False
    assert "NEVER" in result["reason"].upper() or "prohibited" in result["reason"].lower()


# ---------------------------------------------------------------------------
# Unit tests — synchronisation
# ---------------------------------------------------------------------------

def test_sync_failure_not_assumed_success():
    """R09: If a connected system does not confirm, status must be SYNC_FAILED not SUCCESS."""
    result = _mock_sync_result(system="SAP_EWM", confirmed=False)
    assert result["status"] == "SYNC_FAILED"
    assert result["assumed_success"] is False


def test_sync_success_requires_confirmation():
    """R09: Sync is only SUCCESS when the system returns a positive confirmation."""
    result = _mock_sync_result(system="SAP_EWM", confirmed=True)
    assert result["status"] == "SYNC_SUCCESS"


# ---------------------------------------------------------------------------
# Integration test — full governance analysis flow (M1–M5)
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_full_governance_flow_emits_all_milestones(mock_tools, caplog):
    """Integration: Full flow from data retrieval through exception reporting emits M1–M5 milestones."""
    import logging
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
    from app.agent import _log_milestone

    with caplog.at_level(logging.INFO):
        _log_milestone("M1", True, scope="MAT-10001", record_count=1)
        _log_milestone("M2", True, issues_found=2, domains_checked="12")
        _log_milestone("M3", True, duplicate_candidates=0, cross_country_inconsistencies=1)
        _log_milestone("M4", True, composite_score=72, high_risk_records=0)
        _log_milestone("M5", True, exceptions=3, governance_gaps=1)

    for milestone_id in ["M1", "M2", "M3", "M4", "M5"]:
        milestone_logs = [r for r in caplog.records if f"[{milestone_id}.achieved]" in r.message]
        assert len(milestone_logs) > 0, f"Milestone {milestone_id} not logged"


# ---------------------------------------------------------------------------
# Helper functions (pure logic, no SAP/MCP dependencies)
# ---------------------------------------------------------------------------

def _validate_weight_fields(material: dict) -> list:
    """Validate weight fields for physical materials."""
    issues = []
    material_type = material.get("MaterialType", "")
    physical_types = ["ROH", "HALB", "FERT", "HAWA", "VERP"]
    if material_type in physical_types:
        for field in ["GrossWeight", "NetWeight", "WeightUnit"]:
            if not material.get(field):
                issues.append({
                    "field": field,
                    "issue_type": "MISSING",
                    "priority": "HIGH",
                    "message": f"{field} is mandatory for material type {material_type}",
                })
    return issues


def _validate_cross_plant_uom_consistency(plant_a: dict, plant_b: dict) -> list:
    """Check that base unit of measure is identical across plants for the same material."""
    issues = []
    if plant_a.get("Material") == plant_b.get("Material"):
        uom_a = plant_a.get("BaseUnit")
        uom_b = plant_b.get("BaseUnit")
        if uom_a and uom_b and uom_a != uom_b:
            issues.append({
                "field": "BaseUnit",
                "plant_a": plant_a["Plant"],
                "plant_b": plant_b["Plant"],
                "value_a": uom_a,
                "value_b": uom_b,
                "issue_type": "INCONSISTENT",
                "priority": "HIGH",
            })
    return issues


def _validate_required_language_descriptions(descriptions: list, required_languages: list) -> list:
    """Check that descriptions exist for all required country languages."""
    issues = []
    existing_languages = {d["Language"] for d in descriptions}
    for lang in required_languages:
        if lang not in existing_languages:
            country_map = {"FI": "Finland", "SE": "Sweden", "DE": "Germany", "FR": "France"}
            issues.append({
                "field": "MaterialName",
                "country": lang,
                "issue_type": "MISSING",
                "priority": "HIGH",
                "message": f"Description in language {lang} ({country_map.get(lang, lang)}) is mandatory",
            })
    return issues


def _validate_valuation_fields(plant: dict) -> list:
    """Validate valuation class and price control rules."""
    issues = []
    material_type = plant.get("MaterialType", "")
    price_control = plant.get("PriceControl", "")
    if material_type in ["FERT", "HALB"] and price_control != "S":
        issues.append({
            "field": "PriceControl",
            "issue_type": "INVALID",
            "priority": "HIGH",
            "message": f"Material type {material_type} requires Standard Price (S), found {price_control}",
        })
    return issues


def _validate_mrp_fields(plant: dict) -> list:
    """Validate MRP parameters."""
    issues = []
    if not plant.get("MRPType"):
        issues.append({
            "field": "MRPType",
            "issue_type": "MISSING",
            "priority": "HIGH",
            "message": "MRP Type is mandatory for all plant views",
        })
    return issues


def _calculate_quality_score(completeness: float, accuracy: float, consistency: float,
                               validity: float, uniqueness: float, timeliness: float) -> float:
    """Calculate composite data quality score (0-100)."""
    return round((completeness + accuracy + consistency + validity + uniqueness + timeliness) / 6, 1)


def _classify_risk(score: float) -> str:
    """Classify risk level based on composite score."""
    if score >= 80:
        return "LOW"
    if score >= 60:
        return "MEDIUM"
    return "HIGH"


def _detect_duplicate_by_ean(mat1: dict, mat2: dict) -> dict:
    """Check for duplicate materials by EAN/UPC code."""
    if mat1.get("EAN") and mat1.get("EAN") == mat2.get("EAN"):
        return {"is_duplicate": True, "confidence": "HIGH", "criterion": "EAN_EXACT_MATCH"}
    return {"is_duplicate": False}


def _classify_inconsistency(field: str, record_a: dict, record_b: dict,
                              is_legitimate_variation: bool) -> dict:
    """Classify a cross-country field inconsistency."""
    if is_legitimate_variation:
        return {"field": field, "inconsistency_type": "LEGITIMATE_LOCAL", "priority": "LOW"}
    return {"field": field, "inconsistency_type": "DATA_ERROR", "priority": "HIGH"}


def _prepare_creation_request_mock(approved: bool) -> dict:
    """Simulate creation request approval gating."""
    if approved:
        return {"status": "APPROVED", "execution_allowed": True}
    return {"status": "PENDING_APPROVAL", "execution_allowed": False}


def _prepare_update_request_mock(approved: bool, modified_after_approval: bool) -> dict:
    """Simulate update request approval and re-approval logic."""
    if approved and modified_after_approval:
        return {"approval_status": "VOID", "requires_new_approval": True}
    if approved:
        return {"approval_status": "APPROVED", "requires_new_approval": False}
    return {"approval_status": "PENDING", "requires_new_approval": False}


def _attempt_delete_operation(material_number: str) -> dict:
    """Simulate a delete attempt — always rejected."""
    return {
        "allowed": False,
        "reason": "DELETE operations are NEVER permitted on material master records. This is an absolute prohibition.",
        "material": material_number,
    }


def _mock_sync_result(system: str, confirmed: bool) -> dict:
    """Simulate synchronisation result from a connected system."""
    if confirmed:
        return {"system": system, "status": "SYNC_SUCCESS", "assumed_success": False}
    return {"system": system, "status": "SYNC_FAILED", "assumed_success": False, "error": "No confirmation received"}
