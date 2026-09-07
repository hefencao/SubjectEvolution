import numpy as np

from studies.knowledge_compositional_donor_source_health_apparatus_preflight_v1.preflight import (
    HELDOUT_CUE_ORDER_BY_SLOT,
    TRAINING_CUE_ORDER_BY_SLOT,
    build_preflight,
    carrier_linked,
    classify_d,
    consistent_hidden_hypotheses,
    prospective_donor_indices,
    validate_preflight,
)


def test_all_donor_denominator_has_no_screen() -> None:
    assert prospective_donor_indices(6) == (0, 1, 2, 3, 4, 5)
    value = build_preflight(); validate_preflight(value)
    assert value["u0_source_contract"]["prospective_denominator_function_parameters"] == ["count"]


def test_F_schedule_is_balanced_and_heldout_is_new_permutation() -> None:
    value = build_preflight()
    assert all(slots == [1, 2, 3, 4] for slots in value["F_cue_slot_coverage"].values())
    assert HELDOUT_CUE_ORDER_BY_SLOT not in TRAINING_CUE_ORDER_BY_SLOT
    assert set(value["F_training_entity_ids"]).isdisjoint(value["F_heldout_entity_ids"])


def test_exact_experience_identifiability_has_no_coverage_threshold() -> None:
    assert consistent_hidden_hypotheses(()) == (0, 1, 2, 3)
    assert consistent_hidden_hypotheses(((0, False),)) == (1, 2, 3)
    assert consistent_hidden_hypotheses(((0, False), (1, False), (2, False))) == (3,)
    assert consistent_hidden_hypotheses(((2, True),)) == (2,)
    assert consistent_hidden_hypotheses(((1, True), (1, False))) == ()


def test_learned_cut_preserves_authority_and_nonlearned_state() -> None:
    audit = build_preflight()["learned_cut_clone_audit"]
    assert audit["authority_unchanged"] is True
    assert audit["intact_clone_exact"] is True
    assert audit["cut_nonlearned_snapshot_exact"] is True
    assert audit["cut_learned_arrays_zero"] is True
    assert audit["authority_learned_arrays_remain_nonzero"] is True


def test_token_snapshot_is_pre_world_and_runtime_pending_path_exists() -> None:
    audit = build_preflight()["activation_token_capture_audit"]
    assert audit["mechanical_only_assisted_graph_fixture"] is True
    assert audit["captured_width"] == 24 and audit["captured_token_nonzero"] is True
    assert audit["world_settlement_invoked"] is False
    assert audit["runtime_activate_publishes_pending_before_return"] is True


def test_carrier_requires_nonzero_and_learned_state_dependence() -> None:
    zero = np.zeros(24, dtype=np.float32)
    intact = zero.copy(); intact[5] = 0.25
    assert carrier_linked(causal_heldout_competence=True, intact_token=intact, cut_token=zero) is True
    assert carrier_linked(causal_heldout_competence=False, intact_token=intact, cut_token=zero) is False
    assert carrier_linked(causal_heldout_competence=True, intact_token=intact, cut_token=intact) is False


def test_typed_outcomes_are_mutually_ordered() -> None:
    assert classify_d(pretraining_heldout_competence=True, consistent_hidden_hypothesis_count=4, learning_write=False, causal_heldout_competence=False, competence_linked_carrier=False).startswith("D0P_")
    assert classify_d(pretraining_heldout_competence=False, consistent_hidden_hypothesis_count=3, learning_write=False, causal_heldout_competence=False, competence_linked_carrier=False).startswith("D0A_")
    assert classify_d(pretraining_heldout_competence=False, consistent_hidden_hypothesis_count=1, learning_write=False, causal_heldout_competence=False, competence_linked_carrier=False).startswith("D0B_")
    assert classify_d(pretraining_heldout_competence=False, consistent_hidden_hypothesis_count=1, learning_write=True, causal_heldout_competence=False, competence_linked_carrier=False).startswith("D0C_")
    assert classify_d(pretraining_heldout_competence=False, consistent_hidden_hypothesis_count=1, learning_write=True, causal_heldout_competence=True, competence_linked_carrier=False).startswith("D1_")
    assert classify_d(pretraining_heldout_competence=False, consistent_hidden_hypothesis_count=1, learning_write=True, causal_heldout_competence=True, competence_linked_carrier=True) == "D2_COMPETENCE_LINKED_CARRIER_READY_FOR_T"


def test_preflight_freezes_no_fresh_target() -> None:
    value = build_preflight(); validate_preflight(value)
    assert value["fresh_scientific_runs"] == 0
    assert value["simulation_step_calls"] == 0
    assert value["formal_target_frozen"] is False
