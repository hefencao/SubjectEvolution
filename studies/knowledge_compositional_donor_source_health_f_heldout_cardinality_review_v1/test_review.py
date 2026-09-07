from __future__ import annotations

import pytest

from studies.knowledge_compositional_donor_source_health_f_heldout_cardinality_review_v1.review import (
    best_balanced_four_target_two_class_support,
    best_two_target_pair_support,
    build_review,
    single_target_support_upper_bound,
    validate_review,
)


@pytest.fixture(scope="module")
def review_value():
    value = build_review()
    validate_review(value)
    return value


def test_review_selects_balanced_two_by_two_swap(review_value) -> None:
    assert review_value["source_fact_passed"] == review_value["source_fact_total"] == 28
    assert review_value["selected_route"] == "FOUR_TARGET_BALANCED_2X2_CUE_CLASS_PAIRED_SWAP"


def test_balanced_two_by_two_support_is_exact_best_distinct_neighbor_solution() -> None:
    value = best_balanced_four_target_two_class_support()
    expected = 1.0 - 2.0 * (7.0 / 9.0) ** 4 + (5.0 / 9.0) ** 4
    assert abs(value["best_probability_before_detection"] - expected) < 1.0e-15
    assert value["best_layout_is_four_distinct_non_donor_cells"] is True
    assert value["enumerated_layouts"] == 9**4


def test_selected_support_is_close_to_single_target_without_trivializing_target_choice(review_value) -> None:
    selected = review_value["support_comparison"]["four_target_balanced_2x2"]["best_probability_before_detection"]
    single = single_target_support_upper_bound()["best_probability_before_detection"]
    assert selected / single > 0.96
    assert review_value["selected_contract"]["single_target_action_gating_not_sufficient"] is True


def test_two_target_swap_is_semantically_clean_but_lower_support(review_value) -> None:
    pair = best_two_target_pair_support()["best_probability_before_detection"]
    selected = review_value["support_comparison"]["four_target_balanced_2x2"]["best_probability_before_detection"]
    assert 0.117 < pair < 0.118
    assert selected > pair * 3.0


def test_swap_rejects_fixed_identity_or_slot_preference(review_value) -> None:
    contract = review_value["selected_contract"]
    assert contract["same_four_identities_and_positions_across_all_pair_and_swap_arms"] is True
    assert contract["pairwise_swap_requirement"].startswith("for each Z")
    assert contract["fixed_identity_or_slot_preference_cannot_pass_both_orientations"] is True


def test_all_non_y_cues_are_predeclared_not_selected_after_result(review_value) -> None:
    contract = review_value["selected_contract"]
    assert contract["pair_families_per_hidden_Y"] == 3
    assert "every Z" in contract["pair_family_rule"]
    assert contract["all_three_nonY_pair_families_required_for_F_competence"] is True


def test_design_does_not_rescue_with_samples_capacity_or_extra_actions(review_value) -> None:
    contract = review_value["selected_contract"]
    assert contract["heldout_identity_count"] == 4
    assert contract["max_world_actions_per_arm"] == 1
    assert review_value["source_facts"]["balanced_two_by_two_does_not_increase_partner_samples"] is True
    assert review_value["source_facts"]["balanced_two_by_two_does_not_increase_working_set_capacity"] is True


def test_future_g_can_still_require_same_action_xy_conjunction(review_value) -> None:
    text = review_value["selected_contract"]["future_G_compatibility"]
    assert "same single candidate/world action" in text
    assert "serial use" in text


def test_review_does_not_freeze_formal_or_claim_actual_support(review_value) -> None:
    assert review_value["fresh_scientific_runs"] == 0
    assert review_value["simulation_step_calls"] == 0
    assert review_value["formal_target_frozen"] is False
    assert review_value["training_horizon_selected"] is False
    assert review_value["formal_support_floor_selected"] is False
    assert review_value["not_yet_claiming_actual_detection_adjusted_support"] is True
