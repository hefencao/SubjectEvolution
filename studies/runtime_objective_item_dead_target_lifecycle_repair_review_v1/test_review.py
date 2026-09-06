from studies.runtime_objective_item_dead_target_lifecycle_repair_review_v1.review import (
    CLASSIFICATION,
    NEXT_COMPONENT,
    build_review,
)


def test_source_facts_all_pass():
    result = build_review()
    assert result["source_fact_passed"] == result["source_fact_total"] == 14


def test_review_contracts_all_pass():
    result = build_review()
    assert result["review_contract_passed"] == result["review_contract_total"] == 25


def test_review_selects_owner_local_event_driven_repair():
    result = build_review()
    assert result["classification"] == CLASSIFICATION
    assert result["next_component"] == NEXT_COMPONENT
    assert result["engineering_implementation_authorized"] is True
    assert result["runtime_request_panel_preregistration_authorized"] is False


def test_repair_preserves_checkpoint_and_scientific_thresholds():
    c = build_review()["review_contracts"]
    assert c["checkpoint_schema_change_required"] is False
    assert c["storage_schema_change_required"] is False
    assert c["no_readback_threshold_or_mutation_change"] is True
    assert c["accepted_shared_runtime_requires_bounded_full"] is True
