from studies.knowledge_post_86d_epistemic_addressability_implementation_admission_v1.review import (
    CLASSIFICATION,
    NEXT,
    build_review,
)


def test_source_facts_and_contracts_all_pass() -> None:
    review = build_review()
    assert review["classification"] == CLASSIFICATION
    assert review["next_p0"] == NEXT
    assert review["source_fact_passed"] == review["source_fact_total"] == 9
    assert review["contract_passed"] == review["contract_total"] == 10
    assert review["simulation_runs"] == 0
    assert review["fresh_scientific_runs"] == 0
    assert review["shared_runtime_change"] is False
    assert review["new_mechanism"] is False


def test_implementation_scope_is_descriptor_only() -> None:
    c = build_review()["implementation_contract"]
    assert c["shared_scientific_source_paths"] == ["src/se/subject_vm/input_address_mutation.py"]
    assert c["new_config_fields"] == []
    assert c["new_checkpoint_fields"] == []
    assert c["production_fact_width"] == 86
    assert c["enabled_epistemic_total_width"] == 111


def test_version_advances_but_runtime_schema_does_not() -> None:
    c = build_review()["implementation_contract"]
    assert c["engineering_version_from"] == "0.286.0"
    assert c["engineering_version_to"] == "0.287.0"
    assert c["runtime_schema_before"] == c["runtime_schema_after"] == "se-subject-vm-runtime-v29"


def test_acceptance_requires_full_and_preserves_disabled_identity() -> None:
    c = build_review()["implementation_contract"]
    assert c["disabled_identity_exact_required"] is True
    assert c["bounded_full_required"] is True


def test_review_does_not_expand_to_reservoir_or_selection() -> None:
    c = build_review()["implementation_contract"]
    assert c["reservoir_readback_in_scope"] is False
    assert c["selection_qualification"] is False
    assert c["V7_authorized"] is False
