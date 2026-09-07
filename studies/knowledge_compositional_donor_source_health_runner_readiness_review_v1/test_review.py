from studies.knowledge_compositional_donor_source_health_runner_readiness_review_v1.review import (
    build_review,
    validate_review,
)


def test_source_facts_and_route() -> None:
    value = build_review()
    validate_review(value)
    assert value["source_fact_passed"] == value["source_fact_total"]
    assert value["selected_route"] == "NONFRESH_WORLD_TRAINING_RUNNER_PIPELINE_PREFLIGHT"


def test_retention_is_not_the_blocker_under_identity_remap() -> None:
    audit = build_review()["working_set_remap_audit"]
    assert audit["reference_retention_ticks"] == 24
    assert audit["old_external_ids_absent_immediately"] is True
    assert audit["new_external_ids_all_present"] is True
    assert audit["tick1_slots_after_world_identity_remap"] == [100, 201, 202, 203, 204]


def test_ordinary_partner_sampling_has_one_action_coverage_counterexample() -> None:
    audit = build_review()["partner_sampling_counterexample"]
    assert audit["mechanical_run_seed"] == 1
    assert audit["draw_entity_ids"] == [101, 101, 102, 101]
    assert audit["distinct_external_entities"] == 2
    assert audit["all_four_external_entities_observed"] is False


def test_future_taxonomy_adds_readout_opportunity_without_renaming_old_types() -> None:
    value = build_review()
    assert value["prior_D_outcome_count"] == 6
    assert len(value["future_D_top_level_outcomes"]) == 7
    assert value["future_D_top_level_outcomes"][0] == "D0R_HELDOUT_READOUT_NOT_EVALUABLE"
    assert value["future_D_top_level_outcomes"][-1] == "D2_COMPETENCE_LINKED_CARRIER_READY_FOR_T"


def test_v0304_is_reference_not_u0_authority() -> None:
    value = build_review()
    assert value["source_facts"]["v0304_uses_real_Simulation_step"] is True
    assert value["source_facts"]["v0304_injects_randomized_graph_structure"] is True
    assert value["route_review"]["REUSE_V0304_RUNNER_AS_D_AUTHORITY"]["decision"] == "REJECT_AS_PRIMARY"


def test_runner_contract_keeps_ordinary_action_and_world_outcome_authority() -> None:
    contract = build_review()["next_contract"]
    assert contract["training"]["no_forced_Action_or_candidate"] is True
    assert contract["training"]["experience_history_uses_only_executed_candidate_route_SHARE_settlements"] is True
    assert contract["heldout"]["competence_requires_correct_one_shot_ordinary_world_outcome"] is True
    assert contract["heldout"]["correct_internal_candidate_without_world_manifestation_is_not_D_competence"] is True


def test_actual_visible_cue_surface_must_be_serialized() -> None:
    fixture = build_review()["next_contract"]["F_fixture"]
    assert fixture["working_set_must_be_populated_only_by_ordinary_partner_observation"] is True
    assert fixture["serialize_actual_visible_partner_ids_masks_and_noisy_energy_ratios"] is True
    assert fixture["do_not_treat_design_cue_values_as_observed_values"] is True


def test_no_fresh_formal_or_runtime_change() -> None:
    value = build_review()
    assert value["simulation_objects_constructed"] == 0
    assert value["simulation_runs"] == 0
    assert value["simulation_step_calls"] == 0
    assert value["fresh_scientific_runs"] == 0
    assert value["shared_runtime_change"] is False
    assert value["formal_target_frozen"] is False
