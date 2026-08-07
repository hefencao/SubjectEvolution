from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(relative: str) -> dict:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def test_subject_graph_vm_contract_freezes_partitioned_unified_graph() -> None:
    contract = _load("protocols/epochs/subject_graph_vm_v1.json")
    assert contract["status"] == (
        "communication-c6b-role-neutral-runtime-qualified-c5r-and-target-selection-pending"
    )
    assert contract["graph_model"]["identity"] == "one-unified-node-edge-identity-space"
    assert contract["graph_model"]["initial_regions"] == [
        "fast-sensorimotor",
        "persistent-state",
        "delayed-association",
        "integrative-drive",
    ]
    assert contract["routing"]["shared_graph"] is True
    assert contract["routing"]["same_tick_self_confirmation_forbidden"] is True
    assert contract["routing"]["unassigned_credit_allowed"] is True
    assert contract["implementation_stages"][1]["name"] == "inert-schema-storage"
    assert contract["current_stage"] == (
        "communication-c6b-role-neutral-runtime-qualified-c5r-and-target-selection-pending"
    )
    design = contract["thought_event_language_design_contract"]
    assert design["sg04_addressing_sensitivity_completed"] is True
    assert design["sg04_tie_break_robust_source_count"] == 4
    assert design["sg04_primary_history_identity_robust_source_count"] == 4
    assert design["sg04_top1_top2_structurally_robust_source_count"] == 0
    assert design["sg04_runtime_addressing_change_authorized"] is False
    assert design["status"] == (
        "communication-c6b-role-neutral-runtime-qualified-c5r-and-target-selection-pending"
    )
    assert design["thought_chain_action_prerequisite_completed"] is True
    assert design["thought_chain_action_prerequisite_qualified"] is True
    assert design["long_horizon_thought_chain_effectiveness_authorized"] is True
    assert design["next_implementation_stage"] == (
        "EVOLVE-SUBJECT-C7-subject-owned-receiver-target-selection-plus-MAIN-EXP-C5R-user-local"
    )
    assert design["thought_chain_p4c_ecological_causal_validity_qualified"] is True
    assert design["long_horizon_ecological_integration_qualified"] is True
    assert design["long_horizon_1920_local_sharded_runner_available"] is True
    assert design["long_horizon_1920_formal_shard_count"] == 60
    assert design["long_horizon_1920_formal_result_available"] is True
    assert design["long_horizon_1920_effectiveness_qualified"] is True
    assert design["communication_interface_implemented"] is True
    assert design["communication_causal_chain_qualified"] is True
    assert design["communication_ecological_benefit_qualified"] is False
    assert design["language_claim_authorized"] is False
    execution = contract["subject_vm_thought_chain_long_horizon_execution_contract"]
    assert execution["p4c_qualified"] is True
    assert execution["formal_run_authorized"] is True
    assert execution["formal_result_available"] is True
    assert execution["effectiveness_qualified"] is False
    assert execution["communication_panel_authorized"] is False
    assert design["t1_unified_arena_implemented"] is True
    assert design["t1_runtime_parent_count"] == 0
    assert design["t2_read_only_audit_completed"] is True
    assert design["t3_mechanism_smoke_authorized"] is True
    assert design["thought_chain_claim_authorized"] is False
    assert design["single_thought_representation"] is True
    assert design["rethink_action_authorized"] is False
    assert design["confidence_halt_gate_authorized"] is False
    assert design["forward_recall_implemented"] is True
    assert design["t8_chain_dynamics_completed"] is True
    assert design["t9_evolvable_recall_structure_authorized"] is True
    assert design["t9_evolvable_recall_structure_completed"] is True
    assert design["t10_source_health_audit_authorized"] is True
    assert design["t10_source_health_audit_completed"] is True
    assert design["t10_natural_selection_claim_authorized"] is False
    assert design["t11_selection_separation_audit_authorized"] is True
    assert design["t11_selection_separation_audit_completed"] is True
    assert design["t11_downstream_expression_response_seed_count"] == 9
    assert design["t11_cost_variant_seed_count"] == 1
    assert design["t11_cost_support_source_balanced"] is False
    assert design["t11_natural_selection_claim_authorized"] is False
    assert design["t12_phenotype_sensitive_cost_substrate_authorized"] is True
    assert design["t13_physical_cost_coupling_completed"] is True
    assert design["t13_turnover_qualified"] is False
    assert design["t14_turnover_qualification_authorized"] is True
    assert design["t14_turnover_qualification_completed"] is True
    assert design["t14_accounting_ready_seed_count"] == 3
    assert design["t14_physical_ready_seed_count"] == 0
    assert design["t14_equal_cost_controls_exact"] is True
    assert design["t14_turnover_qualified"] is False
    assert design["t15_cost_scale_qualification_authorized"] is True
    assert design["t15_cost_scale_qualification_completed"] is True
    assert design["t15_positive_scale_qualified"] is False
    assert design["t16_lower_scale_qualification_authorized"] is True
    assert design["t16_lower_scale_qualification_completed"] is True
    assert design["t16_positive_scale_qualified"] is True
    assert design["t16_highest_tested_safe_scale"] == 0.000015625
    assert design["t16_first_failed_positive_scale"] == 0.00003125
    assert design["t17_independent_source_replication_authorized"] is True
    assert design["t17_independent_source_replication_completed"] is True
    assert design["t17_safe_scale_replicated"] is False
    assert design["t17_t16_safe_scale_ready_seed_count"] == 2
    assert design["t17_higher_failure_replicated"] is True
    assert design["t18_lower_independent_source_panel_authorized"] is True
    assert design["t18_lower_independent_source_panel_completed"] is True
    assert design["t18_formal_seed_count"] == 3
    assert design["t18_accounting_ready_seed_count"] == 3
    assert design["t18_highest_tested_safe_scale"] == 0.0000078125
    assert design["t18_first_higher_failed_scale"] == 0.000015625
    assert design["t18_cross_panel_replication_supported"] is True
    assert design["t18_equal_cost_controls_exact"] is True
    assert design["t19_lineage_frequency_audit_authorized"] is True
    assert design["t19_lineage_frequency_audit_completed"] is True
    assert design["t19_formal_seed_count"] == 3
    assert design["t19_all_arms_turnover_ready"] is True
    assert design["t19_content_and_no_recall_controls_exact"] is True
    assert design["t19_equal_total_cost_control_exact"] is True
    assert design["t19_final_direction_complete_seed_count"] == 3
    assert design["t19_repeated_checkpoint_support_in_every_seed"] is False
    assert design["t19_lineage_frequency_response_qualified"] is False
    assert design["t19_natural_selection_claim_authorized"] is False
    assert design["t20_temporal_trajectory_audit_authorized"] is True
    assert design["t20_temporal_trajectory_audit_completed"] is True
    assert design["t20_dense_observation_interval_ticks"] == 40
    assert design["t20_final_direction_complete_seed_count"] == 3
    assert design["t20_terminal_stability_seed_count"] == 1
    assert design["t20_temporal_stability_qualified"] is False
    assert design["t20_natural_selection_claim_authorized"] is False
    assert design["t21_birth_death_survival_decomposition_authorized"] is True
    assert design["t21_birth_death_survival_decomposition_completed"] is True
    assert design["t21_population_reconstruction_exact"] is True
    assert design["t21_all_direction_transitions_have_measured_flow_differences"] is True
    assert design["t21_one_universal_demographic_mechanism_observed"] is False
    assert design["t22_independent_demographic_replication_authorized"] is True
    assert design["t22_independent_demographic_replication_completed"] is True
    assert design["t22_formal_seed_count"] == 3
    assert design["t22_birth_driven_class_replicated"] is True
    assert design["t22_survival_driven_class_replicated"] is False
    assert design["t22_source_specific_heterogeneity_replicated"] is True
    assert design["t22_full_independent_mechanism_replication_qualified"] is False
    assert design["t23_exposure_normalized_hazard_decomposition_authorized"] is True
    assert design["t23_exposure_normalized_hazard_decomposition_completed"] is True
    assert design["t23_formal_seed_count"] == 6
    assert design["t23_exposure_accounting_exact"] is True
    assert design["t23_prior_raw_classes_reproduced"] is True
    assert design["t23_t21_survival_raw_seed_count"] == 2
    assert design["t23_t21_survival_class_remaining_hazard_dominant_count"] == 0
    assert design["t23_t22_birth_class_remaining_hazard_dominant_count"] == 3
    assert design["t23_raw_hazard_class_agreement_vs_equalized_count"] == 4
    assert design["t23_raw_hazard_class_and_direction_agreement_vs_equalized_count"] == 2
    assert design["t23_same_class_direction_reversal_vs_equalized_count"] == 2
    assert design["t23_birth_hazard_localized_to_intent_per_eligible_opportunity"] is True
    assert design["t23_capacity_or_commit_conversion_explains_birth_hazard_difference"] is False
    assert design["t23_natural_selection_claim_authorized"] is False
    assert design["t24_intent_propensity_mediation_audit_authorized"] is True
    assert design["t24_intent_propensity_mediation_audit_completed"] is True
    assert design["t24_formal_seed_count"] == 6
    assert design["t24_common_support_ready"] is True
    assert design["t24_dominant_common_composition_group_count"] == 6
    assert design["t24_dominant_exclusive_support_group_count"] == 3
    assert design["t24_dominant_sampling_residual_group_count"] == 3
    assert design["t24_dominant_within_registered_state_propensity_group_count"] == 0
    assert design["t24_probability_direction_matches_sampled_intent_count"] == 11
    assert design["t24_subject_vm_action_logit_nonzero_count"] == 0
    assert design["t24_knowledge_action_logit_nonzero_count"] == 0
    assert design["t25_exact_matched_state_audit_authorized"] is True
    assert design["t25_exact_matched_state_audit_completed"] is True
    assert design["t25_formal_seed_count"] == 6
    assert design["t25_all_arms_turnover_ready"] is True
    assert design["t25_exact_observer_ready"] is True
    assert design["t25_exact_policy_state_overlap_observed"] is False
    assert design["t25_exact_lineage_state_overlap_observed"] is False
    assert design["t25_minimum_matched_exposure_count_per_seed_group"] == 0
    assert design["t25_dominant_exclusive_exact_support_group_count"] == 12
    assert design["t25_exclusive_support_extrapolation_authorized"] is False
    assert design["t25_matched_replay_qualified"] is False
    assert design["t26_exclusive_support_state_intervention_authorized"] is True
    assert design["t26_exclusive_support_state_intervention_completed"] is True
    assert design["t26_formal_seed_count"] == 6
    assert design["t26_target_pair_count"] == 96
    assert design["t26_all_pre_registered_targets_reached"] is True
    assert design["t26_same_lineage_state_response_nonzero_group_count"] == 12
    assert design["t26_cross_lineage_strategy_response_nonzero_group_count"] == 12
    assert design["t26_cross_lineage_strategy_dominant_group_count"] == 12
    assert design["t26_world_state_or_action_changed"] is False
    assert design["t27_world_trajectory_bridge_authorized"] is True
    assert design["t28_bounded_dose_panel_authorized"] is True
    assert design["t28_bounded_dose_panel_completed"] is True
    assert design["t28_formal_seed_count"] == 6
    assert design["t28_baseline_control_exact"] is True
    assert design["t28_dose_panel_l2"] == [0.08, 0.16, 0.24, 0.32, 0.40]
    assert design["t28_qualified_bridge_dose_l2"] is None
    assert design["t28_maximum_action_crossing_seed_count"] == 2
    assert design["t28_maximum_world_divergence_seed_count"] == 2
    assert design["t28_direction_specificity_qualified"] is False
    assert design["t29_draw_margin_audit_authorized"] is True
    t28 = contract["thought_event_t28_contract"]
    assert t28["seed_count"] == 6
    assert t28["dose_panel_l2"] == [0.08, 0.16, 0.24, 0.32, 0.40]
    assert t28["global_feasible_l2_lower_bound"] == 0.43695935280443726
    assert t28["baseline_control_exact_seed_count"] == 6
    assert t28["targeted_action_crossing_seed_count_by_dose"] == [0, 1, 1, 1, 2]
    assert t28["equal_dose_action_crossing_seed_count_by_dose"] == [0, 0, 0, 0, 2]
    assert t28["targeted_world_divergence_seed_count_by_dose"] == [0, 1, 1, 1, 2]
    assert t28["qualified_bridge_dose_l2"] is None
    assert t28["direction_specificity_qualified"] is False
    assert t28["natural_selection_claim_authorized"] is False
    assert t28["t29_draw_margin_audit_authorized"] is True
    chain = contract["subject_vm_thought_chain_action_prerequisite_contract"]
    assert chain["seed_count"] == 6
    assert chain["subject_decisions_per_arm"] == 96
    assert chain["action_mediation_qualified"] is True
    assert chain["equal_cost_shuffle_and_zero_controls"] is True
    assert chain["no_thought_no_cost_control"] is True
    assert chain["multi_step_delayed_action_qualified"] is False
    assert chain["temporal_contingency_environment_qualified"] is False
    assert chain["communication_interface_qualified"] is False
    assert chain["long_horizon_effectiveness_authorized"] is False
    p2 = contract["subject_vm_thought_chain_delayed_action_prerequisite_contract"]
    assert p2["hidden_tick_panel"] == [4, 6, 8]
    assert p2["subject_decisions_per_arm"] == 288
    assert p2["multi_step_delayed_action_qualified"] is True
    assert p2["ordinary_memory_and_retained_node_state_ablated"] is True
    assert p2["long_horizon_effectiveness_authorized"] is False
    p3 = contract["subject_vm_thought_chain_temporal_contingency_prerequisite_contract"]
    assert p3["conditions"] == ["reactive-current-visible", "delayed-single-cue"]
    assert p3["controlled_environment_qualified"] is True
    assert p3["reactive_all_arms_correct_fraction"] == 1.0
    assert p3["delayed_intact_correct_fraction"] == 1.0
    assert p3["four_resource_supply_matched"] is True
    assert p3["single_resource_feedback_used"] is False
    assert p3["two_cue_policy_panel_qualified"] is False
    assert p3["long_horizon_ecological_integration_qualified"] is False
    assert p3["long_horizon_effectiveness_authorized"] is False
    assert design["communication_interface_implemented"] is True
    assert design["language_region_owns_semantics"] is False
    assert design["cross_seed_alignment_requires_functional_relational_evidence"] is True
    assert design["huffman_like_encoding_is_hypothesis_not_contract"] is True
    t19 = contract["thought_event_t19_contract"]
    assert t19["seed_count"] == 3
    assert t19["replicated_safe_scale"] == 0.0000078125
    assert t19["all_arms_turnover_ready"] is True
    assert t19["content_and_no_recall_controls_exact"] is True
    assert t19["equal_total_cost_control_exact"] is True
    assert t19["final_direction_complete_seed_count"] == 3
    assert t19["repeated_checkpoint_support_in_every_seed"] is False
    assert t19["lineage_frequency_response_qualified"] is False
    assert t19["natural_selection_claim_authorized"] is False
    assert t19["t20_temporal_trajectory_audit_authorized"] is True
    t20 = contract["thought_event_t20_contract"]
    assert t20["seed_count"] == 3
    assert t20["replicated_safe_scale"] == 0.0000078125
    assert t20["observation_ticks"] == list(range(40, 481, 40))
    assert t20["all_arms_turnover_ready"] is True
    assert t20["content_and_no_recall_controls_exact"] is True
    assert t20["equal_total_cost_control_exact"] is True
    assert t20["final_direction_complete_seed_count"] == 3
    assert t20["terminal_stability_seed_count"] == 1
    assert t20["temporal_stability_qualified"] is False
    assert t20["natural_selection_claim_authorized"] is False
    assert t20["t21_birth_death_survival_decomposition_authorized"] is True
    t21 = contract["thought_event_t21_contract"]
    assert t21["seed_count"] == 3
    assert t21["replicated_safe_scale"] == 0.0000078125
    assert t21["population_reconstruction_exact"] is True
    assert t21["all_direction_transitions_have_measured_flow_differences"] is True
    assert t21["transition_count_per_seed"] == [5, 5, 5]
    assert t21["one_universal_demographic_mechanism_observed"] is False
    assert t21["natural_selection_claim_authorized"] is False
    assert t21["t22_independent_demographic_replication_authorized"] is True
    t22 = contract["thought_event_t22_contract"]
    assert t22["seed_count"] == 3
    assert t22["independent_sources"] == [13901, 13902, 13903]
    assert t22["all_arms_turnover_ready"] is True
    assert t22["population_reconstruction_exact"] is True
    assert t22["transition_count_per_seed"] == [7, 3, 4]
    assert t22["birth_driven_class_replicated"] is True
    assert t22["survival_driven_class_replicated"] is False
    assert t22["full_independent_mechanism_replication_qualified"] is False
    assert t22["t23_exposure_normalized_hazard_decomposition_authorized"] is True
    t23 = contract["thought_event_t23_contract"]
    assert t23["seed_count"] == 6
    assert t23["source_panels"] == {
        "t21-reference": [13801, 13802, 13803],
        "t22-independent": [13901, 13902, 13903],
    }
    assert t23["all_arms_turnover_ready"] is True
    assert t23["content_and_no_recall_controls_exact"] is True
    assert t23["equal_total_cost_control_exact"] is True
    assert t23["exposure_accounting_exact"] is True
    assert t23["prior_raw_demographic_classes_reproduced"] is True
    assert t23["old_survival_raw_seed_count"] == 2
    assert t23["old_survival_class_remaining_hazard_dominant_count"] == 0
    assert t23["new_birth_raw_seed_count"] == 3
    assert t23["new_birth_class_remaining_hazard_dominant_count"] == 3
    assert t23["raw_hazard_agreement_vs_equalized_count"] == 4
    assert t23["raw_hazard_class_and_direction_agreement_vs_equalized_count"] == 2
    assert t23["same_class_direction_reversal_vs_equalized_count"] == 2
    assert t23["resource_qualification_and_birth_conversion_equal"] is True
    assert t23["birth_hazard_difference_localized_to_intent_per_eligible_opportunity"] is True
    assert t23["natural_selection_claim_authorized"] is False
    assert t23["t24_intent_propensity_mediation_audit_authorized"] is True
    t24 = contract["thought_event_t24_contract"]
    assert t24["seed_count"] == 6
    assert t24["all_arms_turnover_ready"] is True
    assert t24["policy_probability_observer_exact"] is True
    assert t24["dedicated_reproduction_cooldown_state_available"] is False
    assert t24["subject_vm_action_logit_nonzero_count"] == 0
    assert t24["knowledge_action_logit_nonzero_count"] == 0
    assert t24["minimum_physical_common_support_observed"] > 0.25
    assert t24["minimum_equalized_common_support_observed"] > 0.25
    assert t24["dominant_component_counts"] == {
        "categorical_sampling_residual": 3,
        "common_state_lineage_composition": 6,
        "exclusive_state_support": 3,
    }
    assert t24["within_registered_lineage_state_propensity_dominant_group_count"] == 0
    assert t24["t25_exact_matched_state_audit_authorized"] is True
    t25 = contract["thought_event_t25_contract"]
    assert t25["seed_count"] == 6
    assert t25["all_arms_turnover_ready"] is True
    assert t25["minimum_matched_exposure_count_per_seed_group"] == 0
    assert t25["minimum_physical_matched_support_fraction"] == 0.0
    assert t25["minimum_equalized_matched_support_fraction"] == 0.0
    assert t25["dominant_component_counts"] == {"exclusive_exact_support": 12}
    assert t25["within_exact_propensity_nonzero_group_count"] == 0
    assert t25["exclusive_support_extrapolation_authorized"] is False
    assert t25["matched_replay_qualified"] is False
    assert t25["t26_exclusive_support_state_intervention_authorized"] is True
    t26 = contract["thought_event_t26_contract"]
    assert t26["seed_count"] == 6
    assert t26["pair_count"] == 96
    assert t26["all_pre_registered_targets_reached"] is True
    assert t26["maximum_physical_capture_ticks"] == 266
    assert t26["maximum_equalized_capture_ticks"] == 266
    assert t26["same_lineage_state_response_nonzero_group_count"] == 12
    assert t26["cross_lineage_strategy_response_nonzero_group_count"] == 12
    assert t26["dominant_intervention_family_counts"] == {"cross_lineage_strategy": 12}
    assert t26["top_state_features"][:2] == ["energy", "mean_partner_need"]
    assert t26["top_strategy_action_rows"][:3] == ["reproduce", "harvest", "move_resource"]
    assert t26["world_state_or_action_changed"] is False
    assert t26["strategy_response_sign_consistent_across_groups"] is False
    assert t26["t27_world_trajectory_bridge_authorized"] is True
    t1 = contract["thought_event_t1_contract"]
    assert t1["default_enabled"] is False
    assert t1["same_graph_token_as_stage3_trace"] is True
    assert t1["action_and_objective_fact_excluded"] is True
    assert t1["enabled_configuration_checkpoint_clone_branch_identity_member"] is True
    assert t1["forward_recall"] is False
    t2 = contract["thought_event_t2_contract"]
    assert t2["seed_count"] == 9
    assert t2["duplicate_coordinate_control_centered_rank"] == 1
    assert t2["rank_two_candidate_centered_rank"] == 2
    assert t2["t3_mechanism_smoke_authorized"] is True
    assert t2["thought_chain_claim_authorized"] is False
    t3 = contract["thought_event_t3_contract"]
    assert t3["seed_count"] == 9
    assert t3["single_latest_prior_selector"] is True
    assert t3["parent_links_per_enabled_arm_per_seed"] == 144
    assert t3["zero_content_equal_cost_control_exact"] is True
    assert t3["action_event_semantics_unchanged"] is True
    assert t3["delayed_information_utility_demonstrated"] is False
    assert t3["thought_chain_claim_authorized"] is False
    assert t3["t4_audit_authorized"] is True
    t4 = contract["thought_event_t4_contract"]
    assert t4["status"] == "frozen-content-specific-delayed-recovery-with-mechanical-lineage-echo"
    assert t4["single_latest_prior_path_unchanged"] is True
    assert t4["identity_hidden_cue_sign_accuracy"] == 1.0
    assert t4["rotate_control_hidden_cue_sign_accuracy"] == 0.5
    assert t4["single_root_lineage_fraction"] == 1.0
    assert t4["maximum_lineage_depth"] == 9
    assert t4["opposite_cue_suppressed"] is False
    assert t4["ecological_utility_claim_authorized"] is False
    assert t4["thought_chain_claim_authorized"] is False
    assert t4["multi_head_or_retention_authorized"] is False
    t5 = contract["thought_event_t5_contract"]
    assert t5["seed_count"] == 9
    assert t5["single_latest_prior_selector_unchanged"] is True
    assert t5["graph_path_reconstructed"] is True
    assert t5["fixed_scalar_recurrence_exactly_rejected"] is True
    assert t5["routing_shuffle_redirects_effect_to_coordinate_30"] is True
    assert t5["same_coordinate_recursive_state"] is True
    assert t5["cross_coordinate_composition_observed"] is False
    assert t5["multiple_parent_composition_observed"] is False
    assert t5["thought_chain_claim_authorized"] is False
    assert t5["multi_head_or_retention_authorized"] is False
    assert t5["t6_composition_audit_authorized"] is True
    t6 = contract["thought_event_t6_contract"]
    assert t6["seed_count"] == 9
    assert t6["single_latest_prior_selector_unchanged"] is True
    assert t6["cross_coordinate_composition_observed"] is True
    assert t6["historical_and_current_source_composition_observed"] is True
    assert t6["routing_shuffle_redirects_history_to_coordinate_28"] is True
    assert t6["multiple_historical_parent_composition_observed"] is False
    assert t6["thought_chain_claim_authorized"] is False
    assert t6["multi_head_or_retention_authorized"] is False
    assert t6["t7_multigeneration_recomposition_audit_authorized"] is True
    t7 = contract["thought_event_t7_contract"]
    assert t7["seed_count"] == 9
    assert t7["single_latest_prior_selector_unchanged"] is True
    assert t7["maximum_simultaneous_recall_paths"] == 1
    assert t7["two_generation_event_identity_exact"] is True
    assert t7["maximum_lineage_depth"] == 2
    assert t7["multiple_historical_parent_composition_observed"] is False
    assert t7["thought_chain_claim_authorized"] is False
    assert t7["multi_head_or_retention_authorized"] is False
    assert t7["t8_open_chain_dynamics_audit_authorized"] is True
    t8 = contract["thought_event_t8_contract"]
    assert t8["seed_count"] == 9
    assert t8["generation_count_after_root"] == 8
    assert t8["contractive_hidden_tail_final_to_start_ratio"] < 0.1
    assert t8["amplifying_fixed_point_residual_final"] < t8["amplifying_fixed_point_residual_start"]
    assert t8["single_root_lineage_fraction"] == 1.0
    assert t8["multiple_historical_parent_composition_observed"] is False
    assert t8["open_ended_chain_of_thought_claim_authorized"] is False
    assert t8["t9_evolvable_recall_structure_authorized"] is True
    t9 = contract["thought_event_t9_contract"]
    assert t9["seed_count"] == 9
    assert t9["disabled_structure_evolution_exact_inheritance"] is True
    assert t9["enabled_zero_mutation_exact_inheritance"] is True
    assert t9["bounded_mutation_changes_structure"] is True
    assert t9["port_gate_routing_all_mutate"] is True
    assert t9["mutated_structure_is_expressed_by_activation"] is True
    assert t9["clone_and_checkpoint_exact"] is True
    assert t9["invalid_structure_deterministically_neutralized"] is True
    assert t9["structure_maintenance_costed"] is True
    assert t9["simulation_random_stream_consumed"] is False
    assert t9["maximum_simultaneous_recall_paths"] == 1
    assert t9["selection_claim_authorized"] is False
    assert t9["thought_chain_claim_authorized"] is False
    assert t9["multi_head_or_retention_authorized"] is False
    assert t9["t10_source_health_audit_authorized"] is True
    t10 = contract["thought_event_t10_contract"]
    assert t10["seed_count"] == 9
    assert t10["stable_population_through_four_replacements"] is True
    assert t10["disabled_and_zero_mutation_exact_inheritance"] is True
    assert t10["inherited_variants_persist_without_remutation"] is True
    assert t10["active_recall_path_fraction_preserved"] is True
    assert t10["selection_enabled"] is False
    assert t10["natural_selection_claim_authorized"] is False
    assert t10["t11_selection_separation_audit_authorized"] is True
    t11 = contract["thought_event_t11_contract"]
    assert t11["seed_count"] == 9
    assert t11["all_arms_restore_exact_same_checkpoint"] is True
    assert t11["downstream_expression_response_seed_count"] == 9
    assert t11["cost_variant_seed_count"] == 1
    assert t11["constant_cost_seed_count"] == 8
    assert t11["source_balanced_cost_support"] is False
    assert t11["cost_mediated_selection_test_informative"] is False
    assert t11["natural_selection_claim_authorized"] is False
    assert t11["t12_phenotype_sensitive_cost_substrate_authorized"] is True
    t12 = contract["thought_event_t12_contract"]
    assert t12["seed_count"] == 9
    assert t12["exact_pre_registered_static_costs"] is True
    assert t12["active_path_search_read_ingress_exact"] is True
    assert t12["disabled_or_zero_gate_avoids_search_and_read"] is True
    assert t12["equal_width_port_identity_equal_cost"] is True
    assert t12["content_mode_does_not_change_structure_cost"] is True
    assert t12["energy_debited"] is False
    assert t12["natural_selection_claim_authorized"] is False
    assert t12["t13_physical_cost_coupling_audit_authorized"] is True
    t13 = contract["thought_event_t13_contract"]
    assert t13["seed_count"] == 9
    assert t13["ordinary_entity_energy_settlement"] is True
    assert t13["structure_plus_operation_additivity_exact"] is True
    assert t13["zero_content_equal_structure_cost_exact"] is True
    assert t13["no_recall_external_cost_match_study_only"] is True
    assert t13["objective_fact_or_value_used"] is False
    assert t13["births_observed"] == 0
    assert t13["deaths_observed"] == 0
    assert t13["turnover_qualified"] is False
    assert t13["natural_selection_claim_authorized"] is False
    assert t13["t14_turnover_qualification_authorized"] is True
    t14 = contract["thought_event_t14_contract"]
    assert t14["seed_count"] == 3
    assert t14["real_birth_death_turnover"] is True
    assert t14["shared_source_checkpoint_per_seed"] is True
    assert t14["d1n_derived_substrate_requalified"] is True
    assert t14["accounting_only_ready_seed_count"] == 3
    assert t14["physical_ready_seed_count"] == 0
    assert t14["equal_cost_controls_exact"] is True
    assert t14["equal_cost_world_state_exact"] is True
    assert t14["identity_parent_links_present"] is True
    assert t14["no_recall_parent_links_absent"] is True
    assert t14["turnover_qualified"] is False
    assert t14["natural_selection_claim_authorized"] is False
    assert t14["t15_cost_scale_qualification_authorized"] is True
    assert contract["stage_3c36_contract"]["candidate_support_identity_required"] is True
    assert contract["stage_3c36_contract"]["frozen_result"]["exact_tie_origin_resolved"] is False
    assert contract["stage_3c36_contract"]["gate_relaxation_authorized"] is False
    trace = contract["categorical_sampling_trace_contract"]
    assert trace["task_type"] == "ENGINEERING"
    assert trace["runtime_semantics_changed"] is False
    assert trace["checkpoint_state_changed"] is False
    assert trace["branch_identity_changed"] is False
    assert trace["stage3c40_read_only_boundary_unlocked"] is True
    assert trace["scientific_conclusion_authorized"] is False
    activation_trace = contract["activation_contribution_trace_contract"]
    assert activation_trace["task_type"] == "ENGINEERING"
    assert activation_trace["runtime_semantics_changed"] is False
    assert activation_trace["checkpoint_state_changed"] is False
    assert activation_trace["branch_identity_changed"] is False
    assert activation_trace["random_stream_consumed_by_trace"] is False
    assert activation_trace["node_edge_output_reconstruction_required"] is True
    assert activation_trace["temporary_write_lineage_required"] is True
    assert activation_trace["stage3c42_read_only_boundary_unlocked"] is True
    assert activation_trace["scientific_conclusion_authorized"] is False
    assert activation_trace["no_action_authorized"] is False
    assert contract["stage_2_contract"]["plasticity"] is False
    assert contract["stage_3a_contract"]["persistent_node_edge_path"] is False
    assert contract["stage_3a_contract"]["plasticity"] is False
    assert contract["stage_3b1_contract"]["persistent_node_edge_path"] is False
    assert contract["stage_3b1_contract"]["objective_event_effect"] is False
    assert contract["stage_3b1_contract"]["plasticity"] is False
    assert contract["stage_3b2_contract"]["same_tick_candidate"] is False
    assert contract["stage_3b2_contract"]["mandatory_assignment"] is False
    assert contract["stage_3b2_contract"]["eligibility_modulation"] is False
    assert contract["stage_3b2_contract"]["plasticity"] is False
    assert contract["stage_3b3_contract"]["association_required"] is True
    assert contract["stage_3b3_contract"]["association_similarity_as_strength"] is False
    assert contract["stage_3b3_contract"]["specific_parameter_binding"] is False
    assert contract["stage_3b3_contract"]["eligibility_modulation"] is False
    assert contract["stage_3b3_contract"]["plasticity"] is False
    assert contract["stage_3c1_contract"]["universal_attention_claim"] is False
    assert contract["stage_3c1_contract"]["snapshot_before_current_activation_marks"] is True
    assert contract["stage_3c1_contract"]["same_tick_new_activity_target"] is False
    assert contract["stage_3c1_contract"]["parameter_update"] is False
    assert contract["stage_3c2_contract"]["stable_target_revalidation"] is True
    assert contract["stage_3c2_contract"]["per_subject_event_l1_budget"] is True
    assert contract["stage_3c2_contract"]["actual_parameter_write"] is False
    assert contract["stage_3c2_contract"]["applied_long_window_budget_ledger"] is False
    assert contract["stage_3c3_contract"]["exact_float32_compare_and_swap"] is True
    assert contract["stage_3c3_contract"]["all_or_none_per_event"] is True
    assert contract["stage_3c3_contract"]["rollback_verified"] is True
    assert contract["stage_3c3_contract"]["actual_parameter_write"] is False
    assert contract["stage_3c4_contract"]["default_enabled"] is False
    assert contract["stage_3c4_contract"]["explicit_opt_in"] is True
    assert contract["stage_3c4_contract"]["actual_parameter_write"] is True
    assert contract["stage_3c4_contract"]["write_permanent_after_commit"] is False
    assert contract["stage_3c4_contract"]["rollback_failure_locks_subject_writes"] is True
    assert contract["stage_3c5_contract"]["automatic_runtime_counterfactual"] is False
    assert contract["stage_3c5_contract"]["objective_scalar_score"] is False
    assert contract["stage_3c5_contract"]["automatic_keep_or_revert_decision"] is False
    assert contract["stage_3c5_contract"]["live_completion_requires_verified_rollback"] is True
    assert contract["stage_3c5_contract"]["new_parameter_write"] is False
    assert contract["stage_3c6_contract"]["source_checkpoint_must_be_quiescent"] is True
    assert contract["stage_3c6_contract"]["only_authorized_config_difference"] == "subject_vm.live_write.enabled"
    assert contract["stage_3c6_contract"]["componentwise_fact_differences"] is True
    assert contract["stage_3c6_contract"]["objective_scalar_score"] is False
    assert contract["stage_3c6_contract"]["automatic_keep_or_revert_decision"] is False
    assert contract["stage_3c6_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c7_contract"]["runtime_state_change"] is False
    assert contract["stage_3c7_contract"]["pairing_coverage_and_unpaired_reasons_reported"] is True
    assert contract["stage_3c7_contract"]["branch_divergence_componentwise"] is True
    assert contract["stage_3c7_contract"]["objective_scalar_score"] is False
    assert contract["stage_3c7_contract"]["automatic_keep_or_revert_decision"] is False
    assert contract["stage_3c7_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c8_contract"]["runtime_state_change"] is False
    assert contract["stage_3c8_contract"]["independent_replicate"] == "source-checkpoint-state"
    assert contract["stage_3c8_contract"]["within_source_subject_balancing"] is True
    assert contract["stage_3c8_contract"]["window_pseudoreplication"] is False
    assert contract["stage_3c8_contract"]["universal_scalar_objective"] is False
    assert contract["stage_3c8_contract"]["automatic_keep_or_revert_decision"] is False
    assert contract["stage_3c8_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c9_contract"]["control_admission_parity"] is True
    assert contract["stage_3c9_contract"]["fixed_bootstrap_graph_is_evolved_result"] is False
    assert contract["stage_3c9_contract"]["export_boundary_transient_finalization"] is True
    assert contract["stage_3c9_contract"]["incomplete_windows_are_evidence"] is False
    assert contract["stage_3c9_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c10_contract"]["trace_retention_coverage_reported"] is True
    assert (
        contract["stage_3c10_contract"][
            "paired_admission_contract_distinguished_from_post-divergence-transaction-path"
        ]
        is True
    )
    assert contract["stage_3c10_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c11_contract"]["runtime_state_change"] is False
    assert contract["stage_3c11_contract"]["single_changed_factor"] == "independent-source-count-3-to-9"
    assert contract["stage_3c11_contract"]["within_source_windows_are_independent_replicates"] is False
    assert contract["stage_3c11_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c12_contract"]["runtime_state_change"] is False
    assert contract["stage_3c12_contract"]["single_changed_factor"] == "branch-horizon-ticks-5-to-8"
    assert contract["stage_3c12_contract"]["identical_source_state_panel_required"] is True
    assert contract["stage_3c12_contract"]["exact_semantic_prefix_identity_required"] is True
    assert contract["stage_3c12_contract"]["complete_bounded_trace_coverage_required"] is True
    assert contract["stage_3c12_contract"]["within_source_windows_are_independent_replicates"] is False
    assert contract["stage_3c12_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c13_contract"]["runtime_state_change"] is False
    assert contract["stage_3c13_contract"]["single_changed_factor"] == (
        "rollback-after-ticks-2-to-3-with-control-horizon-synchronized"
    )
    assert contract["stage_3c13_contract"][
        "identical_source_state_and_config_required"
    ] is True
    assert contract["stage_3c13_contract"][
        "read_only_control_behavior_identity_required"
    ] is True
    assert contract["stage_3c13_contract"][
        "within_source_windows_are_independent_replicates"
    ] is False
    assert contract["stage_3c13_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c14_contract"]["runtime_state_change"] is False
    assert contract["stage_3c14_contract"]["association_similarity_control_ports_excluded"] is True
    assert contract["stage_3c14_contract"][
        "identical_pre_bootstrap_source_state_and_config_required"
    ] is True
    assert contract["stage_3c14_contract"][
        "within_source_windows_are_independent_replicates"
    ] is False
    assert contract["stage_3c14_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c15_contract"]["runtime_state_change"] is False
    assert contract["stage_3c15_contract"]["source_checkpoint_mutated"] is False
    assert contract["stage_3c15_contract"]["probe_branch_persisted"] is False
    assert contract["stage_3c15_contract"][
        "local_sensitivity_and_eligibility_reachability_separated"
    ] is True
    assert contract["stage_3c15_contract"]["delayed_edge_context_required"] is True
    assert contract["stage_3c15_contract"]["bandwidth_clamp_state_reported"] is True
    assert contract["stage_3c15_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c16_contract"]["runtime_state_change"] is False
    assert contract["stage_3c16_contract"]["single_changed_factor"] == (
        "bootstrap-edge-0-local-eligibility-carrier-disabled-to-enabled"
    )
    assert contract["stage_3c16_contract"]["target_family_fixed"] == "edge_forward_gate"
    assert contract["stage_3c16_contract"][
        "read_only_control_behavior_identity_required"
    ] is True
    assert contract["stage_3c16_contract"][
        "carrier_off_unreachable_baseline_is_stage3c8_replicate"
    ] is False
    assert contract["stage_3c16_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c17_contract"]["runtime_persistent_state_change"] is False
    assert contract["stage_3c17_contract"]["single_changed_factor"] == "equal-similarity-temporal-tie-break-latest-to-oldest"
    assert contract["stage_3c17_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c18_contract"]["single_changed_factor"] == "association-candidate-limit-one-to-two"
    assert contract["stage_3c18_contract"]["same_event_delta_budget"] is True
    assert contract["stage_3c18_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c19_contract"]["runtime_state_change"] is False
    assert contract["stage_3c19_contract"]["checkpoint_schema_change"] is False
    assert contract["stage_3c19_contract"]["association_visible_coordinates_only"] is True
    assert contract["stage_3c19_contract"]["tokens_or_pairs_are_independent_replicates"] is False
    assert contract["stage_3c19_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c20_contract"]["runtime_persistent_state_change"] is False
    assert contract["stage_3c20_contract"]["checkpoint_schema_change"] is False
    assert contract["stage_3c20_contract"]["single_changed_factor"] == (
        "fixed-bootstrap-node0-state-to-visible-token-port29"
    )
    assert contract["stage_3c20_contract"]["association_visible_port"] == 29
    assert contract["stage_3c20_contract"][
        "read_only_objective_behavior_identity_required"
    ] is True
    assert contract["stage_3c20_contract"][
        "within_source_tokens_subjects_or_windows_are_independent_replicates"
    ] is False
    assert contract["stage_3c20_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c21_contract"]["runtime_persistent_state_change"] is False
    assert contract["stage_3c21_contract"]["checkpoint_schema_change"] is False
    assert contract["stage_3c21_contract"]["single_changed_factor"] == (
        "readout-only-node8-input-port-constant-one-0-to-uncertainty-mean-11"
    )
    assert contract["stage_3c22_contract"]["runtime_state_change"] is False
    assert contract["stage_3c22_contract"]["checkpoint_schema_change"] is False
    assert contract["stage_3c22_contract"][
        "stored_selection_exact_reconstruction_required"
    ] is True
    assert contract["stage_3c22_contract"][
        "within_source_events_subjects_or_windows_are_independent_replicates"
    ] is False
    assert contract["stage_3c22_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c23_contract"]["runtime_or_checkpoint_schema_change"] is False
    assert contract["stage_3c23_contract"]["single_changed_factor"] == (
        "readout-only-node9-input-port-uncertainty-11-to-local-resource-ratio-3-7"
    )
    assert contract["stage_3c23_contract"]["common_primary_readout_port"] == 29
    assert contract["stage_3c23_contract"]["second_readout_port"] == 30
    assert contract["stage_3c23_contract"]["readout_changes_action_output"] is False
    assert contract["stage_3c23_contract"][
        "read_only_objective_behavior_identity_required"
    ] is True
    assert contract["stage_3c23_contract"][
        "within_source_tokens_subjects_or_windows_are_independent_replicates"
    ] is False
    assert contract["stage_3c23_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c24_contract"]["runtime_or_checkpoint_schema_change"] is False
    assert contract["stage_3c24_contract"]["stored_selection_and_score_reconstruction_required"] is True
    assert contract["stage_3c24_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c25_contract"]["runtime_or_checkpoint_schema_change"] is False
    assert contract["stage_3c25_contract"]["margin_scale_separation_required"] is True
    assert contract["stage_3c25_contract"]["exact_query_vector_reuse_check_required"] is True
    assert contract["stage_3c25_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c28_contract"]["runtime_or_checkpoint_schema_change"] is False
    assert contract["stage_3c28_contract"]["rank_two_readout_fixed"] is True
    assert contract["stage_3c28_contract"]["stored_selection_and_score_reconstruction_required"] is True
    assert contract["stage_3c28_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c29_contract"]["runtime_or_checkpoint_schema_change"] is False
    assert contract["stage_3c29_contract"]["rank_two_readout_fixed"] is True
    assert contract["stage_3c29_contract"]["stage3c28_checksum_and_lineage_required"] is True
    assert contract["stage_3c29_contract"]["forced_single_candidate_queries_excluded"] is True
    assert contract["stage_3c29_contract"][
        "within_source_queries_candidates_events_subjects_or_windows_are_independent_replicates"
    ] is False
    assert contract["stage_3c29_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c30_contract"]["runtime_or_checkpoint_schema_change"] is False
    assert contract["stage_3c30_contract"]["rank_two_readout_fixed"] is True
    assert contract["stage_3c30_contract"][
        "authoritative_raw_candidate_opportunity_fixed"
    ] is True
    assert contract["stage_3c30_contract"][
        "stage3c29_checksum_and_lineage_required"
    ] is True
    assert contract["stage_3c30_contract"][
        "candidate_evaluation_count_matched_per_weight_arm"
    ] is True
    assert contract["stage_3c30_contract"]["coordinate_weight_has_value_semantics"] is False
    assert contract["stage_3c30_contract"]["learned_weight_authorized"] is False
    assert contract["stage_3c30_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c31_contract"]["runtime_or_checkpoint_schema_change"] is False
    assert contract["stage_3c31_contract"]["rank_two_readout_fixed"] is True
    assert contract["stage_3c31_contract"]["within_first_state_competitions_only"] is True
    assert contract["stage_3c31_contract"]["stage3c30_checksum_and_lineage_required"] is True
    assert contract["stage_3c31_contract"]["per_tick_second_coordinate_marginal_preserved"] is True
    assert contract["stage_3c31_contract"]["candidate_evaluation_count_matched"] is True
    assert contract["stage_3c31_contract"]["objective_fact_vectors_unchanged_and_reported_componentwise"] is True
    assert contract["stage_3c31_contract"]["learned_weight_authorized"] is False
    assert contract["stage_3c31_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c32_contract"]["runtime_or_checkpoint_schema_change"] is True
    assert contract["stage_3c32_contract"]["rank_two_source_checkpoint_fixed"] is True
    assert contract["stage_3c32_contract"]["stage3c31_checksum_and_lineage_required"] is True
    assert contract["stage_3c32_contract"]["four_arm_shared_checkpoint_design"] is True
    assert contract["stage_3c32_contract"]["same_alignment_sort_copy_code_path"] is True
    assert contract["stage_3c32_contract"]["per_tick_second_coordinate_marginal_preserved"] is True
    assert contract["stage_3c32_contract"]["cyclic_self_donor_forbidden"] is True
    assert contract["stage_3c32_contract"]["candidate_evaluation_count_matched"] is True
    assert contract["stage_3c32_contract"]["runtime_storage_bytes_matched"] is True
    assert contract["stage_3c32_contract"]["forced_rollback_required"] is True
    assert contract["stage_3c32_contract"]["objective_fact_evaluation_componentwise_difference_in_differences"] is True
    assert contract["stage_3c32_contract"]["learned_weight_authorized"] is False
    assert contract["stage_3c32_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c33_contract"]["runtime_or_checkpoint_schema_change"] is False
    assert contract["stage_3c33_contract"]["frozen_stage3c32_baseline_reproduced"] is True
    assert contract["stage_3c33_contract"]["horizon_only_control_required"] is True
    assert contract["stage_3c33_contract"]["common_horizon_read_only_control_behavior_identity_required"] is True
    assert contract["stage_3c33_contract"]["same_rank_two_source_checkpoint_panel_required"] is True
    assert contract["stage_3c33_contract"]["same_four_arm_alignment_intervention_required"] is True
    assert contract["stage_3c33_contract"]["forced_rollback_required"] is True
    assert contract["stage_3c33_contract"]["exposure_dose_ledger_integrity_required"] is True
    assert contract["stage_3c33_contract"]["frozen_result"]["dose_ratio"] == 2.0
    assert contract["stage_3c33_contract"][
        "fixed_common_horizon_event_identity_support_required"
    ] is True
    assert contract["stage_3c33_contract"][
        "evaluation_observation_coverage_audit_required"
    ] is True
    assert contract["stage_3c33_contract"]["frozen_result"][
        "paired_window_completion_support_matches"
    ] is False
    assert contract["stage_3c33_contract"]["frozen_result"][
        "fixed_horizon_trajectory_support_matches"
    ] is True
    assert contract["stage_3c33_contract"]["frozen_result"][
        "extended_exposure_adds_new_nonzero_sources"
    ] == 1
    assert contract["stage_3c33_contract"]["frozen_result"][
        "exposure_only_nonzero_source_seeds"
    ] == [12305, 12308]
    assert contract["stage_3c33_contract"]["frozen_result"]["source_replicated_propagation_supported"] is False
    assert contract["stage_3c33_contract"]["adaptive_exposure_extension_authorized"] is False
    assert contract["stage_3c33_contract"]["automatic_keep_or_revert_authorized"] is False
    assert contract["stage_3c33_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c34_contract"]["runtime_or_checkpoint_schema_change"] is False
    assert contract["stage_3c34_contract"]["stage3c33_checksum_and_lineage_required"] is True
    assert contract["stage_3c34_contract"]["same_eight_arm_event_identity_support_required"] is True
    assert contract["stage_3c34_contract"]["runtime_rerun_authorized"] is False
    assert contract["stage_3c34_contract"]["selected_seed_rerun_authorized"] is False
    assert contract["stage_3c34_contract"]["sampled_action_crossing_separated_into_alignment_common_and_differential"] is True
    assert contract["stage_3c34_contract"]["objective_fact_crossing_reported_componentwise"] is True
    assert contract["stage_3c34_contract"]["stage3c33_subject_balanced_fact_sum_reproduction_required"] is True
    assert contract["stage_3c34_contract"]["full_numeric_action_threshold_margin_observable"] is False
    assert contract["stage_3c34_contract"]["frozen_result"]["potential_divergence_source_count"] == 9
    assert contract["stage_3c34_contract"]["frozen_result"]["any_action_crossing_source_seeds"] == [12305, 12307, 12308]
    assert contract["stage_3c34_contract"]["frozen_result"]["alignment_differential_action_crossing_source_seeds"] == [12305, 12308]
    assert contract["stage_3c34_contract"]["frozen_result"]["alignment_common_action_crossing_source_seeds"] == [12307]
    assert contract["stage_3c34_contract"]["frozen_result"]["alignment_differential_objective_crossing_source_seeds"] == [12305, 12308]
    assert contract["stage_3c34_contract"]["frozen_result"]["differential_action_crossing_event_count"] == 4
    assert contract["stage_3c34_contract"]["frozen_result"]["differential_objective_crossing_event_count"] == 12
    assert contract["stage_3c34_contract"]["frozen_result"]["delayed_objective_crossing_event_count"] == 8
    assert contract["stage_3c34_contract"]["frozen_result"]["later_aggregation_cancellation_source_count"] == 0
    assert contract["stage_3c34_contract"]["frozen_result"]["stage3c33_nonzero_source_identity_reproduced"] is True
    assert contract["stage_3c34_contract"]["automatic_keep_or_revert_authorized"] is False
    assert contract["stage_3c34_contract"]["learned_weight_authorized"] is False
    assert contract["stage_3c34_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c35_contract"]["source_panels_disjoint"] is True
    assert contract["stage_3c35_contract"]["stage3c27_prerequisite_must_pass_before_stage3c28_or_later"] is True
    assert contract["stage_3c35_contract"]["frozen_result"]["reference_stage3c28_gate_passed"] is True
    assert contract["stage_3c35_contract"]["frozen_result"]["replication_stage3c28_gate_passed"] is False
    assert contract["stage_3c35_contract"]["frozen_result"]["complete_source_screen_seeds"] == [12402, 12408]
    assert contract["stage_3c35_contract"]["frozen_result"]["crossing_prediction_tested"] is False
    assert contract["stage_3c35_contract"]["selected_seed_replacement_authorized"] is False
    assert contract["stage_3c35_contract"]["gate_relaxation_authorized"] is False
    assert contract["stage_3c35_contract"]["permanent_write_authorized"] is False
    assert contract["stage_3c21_contract"]["common_readout_only_node_index"] == 8
    assert contract["stage_3c21_contract"]["readout_changes_action_output"] is False
    assert contract["stage_3c21_contract"][
        "read_only_objective_behavior_identity_required"
    ] is True
    assert contract["stage_3c21_contract"][
        "within_source_tokens_subjects_or_windows_are_independent_replicates"
    ] is False
    assert contract["stage_3c21_contract"]["uncertainty_value_semantics"] is False
    assert contract["stage_3c21_contract"]["permanent_write_authorized"] is False

    reproducibility = _load(
        "protocols/decisions/subject_graph_vm_component_reproducibility_v1.json"
    )
    assert reproducibility["replicate_hierarchy"]["highest_level_replicate"] == "independent-source-checkpoint"
    assert reproducibility["replicate_hierarchy"]["windows_are_independent_replicates"] is False
    assert reproducibility["componentwise_statistics"]["sign_counts_and_fractions"] is True
    assert reproducibility["output"]["universal_scalar_objective"] is False
    assert reproducibility["output"]["automatic_keep_or_revert_decision"] is False
    assert reproducibility["scientific_boundary"]["scientific_reproducibility_conclusion_automatic"] is False

    paired_integrity = _load(
        "protocols/decisions/subject_graph_vm_paired_evidence_integrity_v1.json"
    )
    assert paired_integrity["inputs"]["multiple_independent_source_checkpoints_supported"] is True
    assert paired_integrity["pairing_adequacy"]["unpaired_windows_preserved"] is True
    assert paired_integrity["integrity"]["rollback_failure_count_reported"] is True
    assert paired_integrity["integrity"]["branch_divergence_is_automatic_invalidity"] is False
    assert paired_integrity["output"]["scalar_score"] is False
    assert paired_integrity["output"]["automatic_keep_or_revert_decision"] is False
    assert paired_integrity["scientific_boundary"]["scientific_sufficiency_automatic"] is False

    evaluation = _load(
        "protocols/decisions/subject_graph_vm_objective_evaluation_window_v1.json"
    )
    assert evaluation["comparison_arms"]["automatic_within_runtime_counterfactual"] is False
    assert evaluation["objective_evidence"]["objective_scalar_score"] is False
    assert evaluation["objective_evidence"]["keep_or_revert_decision"] is False
    assert evaluation["window"]["live_completion_requires_verified_rollback"] is True
    assert evaluation["write_authority"]["new_parameter_write"] is False
    assert evaluation["scientific_boundary"]["causal_effect_claim"] is False

    guarded_write = _load(
        "protocols/decisions/subject_graph_vm_guarded_live_write_v1.json"
    )
    assert guarded_write["opt_in"]["default_enabled"] is False
    assert guarded_write["preconditions"]["shadow_rollback_verified"] is True
    assert guarded_write["budgets"]["overlapping_pending_target_forbidden"] is True
    assert guarded_write["rollback"]["rollback_failure_locks_future_writes_for_subject"] is True
    assert guarded_write["cost"]["entity_energy_debit"] is False
    assert guarded_write["scientific_boundary"]["learning_claim"] is False

    shadow_transaction = _load(
        "protocols/decisions/subject_graph_vm_shadow_transaction_v1.json"
    )
    assert shadow_transaction["compare_and_swap"]["comparison"] == "bit-identical expected and observed values"
    assert shadow_transaction["atomicity"]["partial_shadow_commit"] is False
    assert shadow_transaction["shadow_and_rollback"]["permanent_write_authorized"] is False
    assert shadow_transaction["cost"]["entity_energy_debit"] is False

    update_safety = _load(
        "protocols/decisions/subject_graph_vm_update_safety_v1.json"
    )
    assert update_safety["bootstrap_formula"]["objective_event_value"] is False
    assert update_safety["bootstrap_formula"]["universal_learning_rule_claim"] is False
    assert update_safety["target_revalidation"]["stable_target_id_required"] is True
    assert update_safety["write_authority"]["parameter_write"] is False
    assert update_safety["cumulative_budget"]["unexecuted_proposals_consume_long_window_budget"] is False

    target_binding = _load(
        "protocols/decisions/subject_graph_vm_target_binding_v1.json"
    )
    assert target_binding["bootstrap_bias"]["universal_attention_claim"] is False
    assert target_binding["candidate_timing"]["snapshot_before_current_activation_marks"] is True
    assert target_binding["write_authority"]["parameter_write"] is False

    modulation = _load(
        "protocols/decisions/subject_graph_vm_modulation_proposal_v1.json"
    )
    assert modulation["token_controls"]["cryptographic_hash"] is False
    assert modulation["proposal_math"]["association_similarity_as_strength"] is False
    assert modulation["causal_order"]["parameter_binding"] is False
    assert modulation["causal_order"]["parameter_update"] is False

    delayed_association = _load(
        "protocols/decisions/subject_graph_vm_delayed_association_v1.json"
    )
    assert delayed_association["representation"]["cryptographic_hash"] is False
    assert delayed_association["representation"]["request_coordinate_in_similarity"] is False
    assert delayed_association["candidate_selection"]["mandatory_assignment"] is False
    assert delayed_association["causal_order"]["parameter_update"] is False
    assert delayed_association["architecture_role"] == "bootstrap-fixed-content-address-baseline"
    assert delayed_association["universal_attention_claim"] is False

    local_eligibility = _load(
        "protocols/decisions/subject_graph_vm_local_eligibility_v1.json"
    )
    assert local_eligibility["representation"]["persistent_full_path"] is False
    assert local_eligibility["event_semantics"]["mandatory_assignment"] is False
    assert local_eligibility["causal_order"]["parameter_update"] is False

    token_trace = _load("protocols/decisions/subject_graph_vm_token_trace_v1.json")
    assert token_trace["representation"]["primary"] == "continuous-fixed-width-token"
    assert "executed node IDs" in token_trace["explicitly_not_persisted"]

    activation = _load("protocols/decisions/subject_graph_vm_activation_v1.json")
    assert activation["status"] == "accepted-engineering-stage-only"
    assert activation["accounting"]["physical_energy_debit"] is False
    assert activation["causal_order"]["same_phase_order_dependence"] is False
    assert contract["legacy_status"]["d1x_d1y"].startswith("rejected-as-primary")


def test_epoch_one_uses_functional_v2_contract_not_semantic_ledgers() -> None:
    registry = _load("protocols/epochs/subject_epochs_v1.json")
    epoch = next(
        item for item in registry["epochs"]
        if item["epoch_id"] == "epoch-1-entity-subject-prototype"
    )
    assert epoch["entry_contract"]["contract_id"] == "entity-subject-functional-qualification-v2"
    assert epoch["entry_contract"]["contract_file"] == "protocols/epochs/entity_subject_functional_qualification_v2.json"

    contract = _load(epoch["entry_contract"]["contract_file"])
    stages = {item["stage"] for item in contract["required_stages"]}
    assert {
        "delayed-history-use",
        "behavioral-control",
        "baseline-exceedance",
        "cost-compensation",
        "long-horizon-replication",
    } <= stages
    assert any("designer-defined material or knowledge" in item for item in contract["forbidden_shortcuts"])


def test_old_interest_contract_is_retained_only_as_superseded_baseline() -> None:
    old = _load("protocols/epochs/interest_feedback_network_qualification_v1.json")
    assert old["status"] == "superseded-as-primary-contract"
    assert old["superseded_by"] == "entity-subject-functional-qualification-v2"
    assert "fixed-cognition comparison baseline" in old["retained_use"]


def test_stage3c40_contract_is_frozen_and_nonretaining() -> None:
    contract = _load("protocols/epochs/subject_graph_vm_v1.json")
    stage = contract["stage_3c40_contract"]
    assert stage["trace_instrumentation_semantics_changed"] is False
    assert stage["frozen_result"]["replication_all_pressure_ratios_below_one"] is True
    assert stage["permanent_write_authorized"] is False


def test_stage3c41_contract_is_frozen_read_only_and_nonretaining() -> None:
    contract = _load("protocols/epochs/subject_graph_vm_v1.json")
    stage = contract["stage_3c41_contract"]
    assert stage["runtime_rerun_authorized"] is False
    assert stage["frozen_result"]["all_nonzero_masked_logit_changes_are_rest_only"] is True
    assert stage["frozen_result"]["rest_logit_magnitude_alone_separates_crossing"] is False
    assert stage["rest_action_port_has_value_semantics"] is False
    assert stage["permanent_write_authorized"] is False


def test_stage3c42_contract_is_frozen_read_only_and_nonretaining() -> None:
    contract = _load("protocols/epochs/subject_graph_vm_v1.json")
    stage = contract["stage_3c42_contract"]
    assert stage["runtime_or_checkpoint_schema_change"] is False
    assert stage["runtime_rerun_only_for_observation_trace"] is True
    assert stage["frozen_result"]["all_exposure_did_structural_contribution_is_current_edge_gate"] is True
    assert stage["frozen_result"]["maximum_abs_inherited_node_state_component"] == 0.0
    assert stage["frozen_result"]["current_gate_component_magnitude_alone_separates_crossing"] is False
    assert stage["frozen_result"]["source_history_proposal_origin_is_fully_resolved"] is False
    assert stage["rest_action_port_has_value_semantics"] is False
    assert stage["permanent_write_authorized"] is False
    assert stage["next_project_boundary"] == "evolve-subject-unified-thought-event-chain-substrate"


def test_epoch_freezes_t15_and_t16_scale_qualification_boundaries() -> None:
    epoch = json.loads(Path("protocols/epochs/subject_graph_vm_v1.json").read_text())
    t15 = epoch["thought_event_t15_contract"]
    assert t15["accounting_ready_seed_count"] == 3
    assert t15["lowest_positive_ready_seed_count"] == 2
    assert t15["highest_tested_safe_scale"] == 0.0
    assert t15["first_failed_positive_scale"] == 0.00003125
    assert t15["positive_turnover_safe_scale_qualified"] is False
    assert t15["equal_cost_controls_exact"] is True
    assert t15["t16_lower_scale_qualification_authorized"] is True
    t16 = epoch["thought_event_t16_contract"]
    assert t16["seed_count"] == 3
    assert t16["highest_tested_safe_scale"] == 0.000015625
    assert t16["first_failed_positive_scale"] == 0.00003125
    assert t16["positive_turnover_safe_scale_qualified"] is True
    assert t16["equal_cost_controls_exact"] is True
    assert t16["natural_selection_claim_authorized"] is False
    assert t16["t17_independent_source_replication_authorized"] is True
