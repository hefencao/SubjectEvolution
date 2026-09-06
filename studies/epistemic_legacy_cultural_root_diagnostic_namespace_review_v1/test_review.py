from studies.epistemic_legacy_cultural_root_diagnostic_namespace_review_v1.review import (
    CLASSIFICATION,
    NEXT_COMPONENT,
    build_review,
)


def test_all_source_facts_pass():
    result = build_review()
    assert result["source_fact_passed"] == result["source_fact_total"] == 15


def test_all_review_contracts_pass():
    result = build_review()
    assert result["review_contract_passed"] == result["review_contract_total"] == 20


def test_review_selects_catalog_empty_not_applicable_guard():
    result = build_review()
    assert result["classification"] == CLASSIFICATION
    assert result["next_component"] == NEXT_COMPONENT
    assert result["engineering_repair_authorized"] is True
    assert result["runtime_request_panel_preregistration_authorized"] is False


def test_review_forbids_invented_epistemic_global_root():
    contracts = build_review()["review_contracts"]
    assert contracts["schema_specific_root_owner_forbidden"] is True
    assert contracts["local_payload_to_catalog_mapping_forbidden"] is True
    assert contracts["cross_holder_local_id_comparison_forbidden"] is True
