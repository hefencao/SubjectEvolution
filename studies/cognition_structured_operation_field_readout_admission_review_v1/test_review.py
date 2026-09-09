import json
from pathlib import Path

from studies.cognition_structured_operation_field_readout_admission_review_v1.review import build_review, validate_review

HERE = Path(__file__).resolve().parent


def test_review_is_reproducible_and_closed() -> None:
    tracked = json.loads((HERE / "review.json").read_text(encoding="utf-8"))
    rebuilt = build_review()
    validate_review(rebuilt)
    assert tracked == rebuilt


def test_shared_implementation_is_default_off_full_width_not_low_rank() -> None:
    value = build_review()
    storage = value["storage_contract"]
    impl = value["implementation_contract"]
    assert impl["classification"] == "ADMIT_DEFAULT_OFF_SHARED_IMPLEMENTATION"
    assert storage["disabled_payload_bytes_per_entity"] == 0
    assert storage["enabled_payload_bytes_per_entity"] == 768
    assert storage["full_float32_expressivity_preserved"] is True
    assert storage["low_rank_in_first_shared_implementation"] is False
    assert storage["quantization_in_first_shared_implementation"] is False


def test_whole_node_owner_and_existing_credit_are_reused() -> None:
    value = build_review()
    owner = value["ownership_contract"]
    credit = value["credit_contract"]
    assert owner["second_policy_genome"] is False
    assert owner["second_persistent_learner"] is False
    assert credit["same_existing_node_edge_policy_eligibility_arrays"] is True
    assert credit["additive_not_overwrite"] is True
    assert credit["categorical_score_function_credit_admitted"] is True
    assert credit["direct_scalar_specific_decision_credit_admitted"] is False


def test_reference_identity_remains_structural_only() -> None:
    value = build_review()
    owner = value["ownership_contract"]
    rng = value["rng_contract"]
    assert owner["stable_id_in_semantic_score"] is False
    assert rng["stable_id_in_score"] is False
    assert "stable-ID canonical" in rng["reference_sampling"]
    assert rng["ordinary_action_stream_unchanged"] is True


def test_schema_and_version_boundary_is_explicit() -> None:
    impl = build_review()["implementation_contract"]
    assert impl["version_to"] == "0.292.0"
    assert impl["storage_schema_to"] == "se-subject-vm-storage-v16"
    assert impl["runtime_schema_to"] == "se-subject-vm-runtime-v32"
    assert impl["bounded_full_required"] is True


def test_next_is_shared_evolve_subject_implementation() -> None:
    value = build_review()
    assert value["next_p0"] == "IMPLEMENT_GENERIC_SUBJECT_VM_GRAPH_OWNED_STRUCTURED_OPERATION_FIELD_READOUT"
    assert value["implementation_contract"]["commit_type"] == "EVOLVE-SUBJECT"
    assert value["simulation_runs"] == 0
    assert value["fresh_scientific_runs"] == 0
    assert value["shared_runtime_change"] is False
