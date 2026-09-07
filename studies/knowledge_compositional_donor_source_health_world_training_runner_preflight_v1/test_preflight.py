from __future__ import annotations

import pytest

from studies.knowledge_compositional_donor_source_health_world_training_runner_preflight_v1.preflight import (
    build_preflight,
    compose_v11_u0_config,
    four_target_one_action_exposure_bound,
    v11_capacity_migration_audit,
    validate_preflight,
)


@pytest.fixture(scope="module")
def preflight_value():
    value = build_preflight()
    validate_preflight(value)
    return value


def test_preflight_halts_before_full_training_runner(preflight_value) -> None:
    value = preflight_value
    assert value["source_fact_passed"] == value["source_fact_total"] == 25
    assert value["full_training_runner_implemented"] is False
    assert value["training_loop_executed"] is False


def test_exact_layout_bound_is_exposure_dominated() -> None:
    bound = four_target_one_action_exposure_bound()
    assert bound["enumerated_layouts"] == 9**4
    assert bound["best_layout_places_targets_in_four_distinct_non_donor_cells"] is True
    assert abs(bound["complete_surface_probability_upper_bound_before_detection"] - (24.0 / 9.0**4)) < 1.0e-15
    assert bound["minimum_D0R_percent_from_sampling_alone"] > 99.5


def test_current_resource_v11_fixture_migrates_without_budget_change() -> None:
    audit = v11_capacity_migration_audit()
    assert audit["source_physiology_schema"] == "transport-metabolism-messenger-tissue-resource-v11"
    assert audit["fixed_budget_resource_storage_enabled"] is True
    assert audit["total_storage_budget_exact"] is True
    assert audit["store_below_neutral_reserve"] is True
    assert audit["store_above_hidden_reserve"] is True


def test_composed_runner_keeps_legacy_knowledge_off_and_u0_86d() -> None:
    cfg = compose_v11_u0_config()
    assert cfg.knowledge.enabled is False
    assert cfg.knowledge.learning_enabled is False
    assert cfg.knowledge.policy_influence_enabled is False
    assert cfg.differentiation.enabled is False
    assert cfg.policy.schema == "inherited-linear-policy-v1"


def test_real_development_step_is_bounded_and_non_oracular(preflight_value) -> None:
    value = preflight_value
    step = value["development_world_step"]
    assert value["development_Simulation_step_calls"] == 1
    assert step["tick_after_step"] == 1
    assert step["forced_action_or_candidate_used"] is False
    assert step["fixture"]["only_storage_allocation_loci_changed"] is True


def test_single_development_draw_is_not_used_as_rate_evidence(preflight_value) -> None:
    value = preflight_value
    assert "not used as the exposure-rate estimate" in value["development_world_step"]["interpretation"]
    assert value["one_action_exposure_bound"]["enumerated_layouts"] == 6561


def test_stop_does_not_consume_fresh_or_become_learning_negative(preflight_value) -> None:
    value = preflight_value
    assert value["fresh_scientific_runs"] == 0
    assert value["formal_target_frozen"] is False
    assert value["formal_seed_family_selected"] is False
    assert value["not_a_learning_negative"] is True


def test_next_review_cannot_rescue_with_samples_capacity_or_oracle(preflight_value) -> None:
    value = preflight_value
    rescues = " ".join(value["forbidden_rescues"])
    assert "partner_samples" in rescues
    assert "entity-reference capacity" in rescues
    assert "observation oracle" in rescues
    assert value["next_review_contract"]["must_preserve_ordinary86D_representation"] is True
    assert value["next_review_contract"]["must_retain_D0R_for_true_observation_absence"] is True
