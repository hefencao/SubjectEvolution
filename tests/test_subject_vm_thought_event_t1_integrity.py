from __future__ import annotations

import hashlib
import json
from pathlib import Path

from se.analysis.subject_vm_thought_event_t1_integrity import verify


def test_thought_event_t1_integrity_and_protocol_checksum(tmp_path: Path) -> None:
    output = tmp_path / "integrity.json"
    report = verify(output)
    assert report["passed"] is True
    assert report["action_potential_identity"] is True
    assert report["authoritative_graph_state_identity"] is True
    assert report["legacy_trace_state_identity"] is True
    assert report["forward_recall_enabled"] is False
    assert report["parent_count_for_runtime_t1"] == 0
    protocol = json.loads(
        Path("protocols/decisions/subject_vm_thought_event_t1_v1.json").read_text(
            encoding="utf-8"
        )
    )
    assert (
        protocol["integrity_gate"]["integrity_assessment_sha256"]
        == report["assessment_sha256"]
    )


def test_epoch_contract_marks_t1_through_sg03_natural_reencounter_boundary() -> None:
    epoch = json.loads(
        Path("protocols/epochs/subject_graph_vm_v1.json").read_text(encoding="utf-8")
    )
    assert epoch["project_version"] == "0.193.0"
    assert epoch["current_stage"] == (
        "sg04-extra-fact-read-physical-debit-qualified-normalization-placement-unresolved-turnover-not-qualified"
    )
    assert epoch["thought_event_t1_contract"]["forward_recall"] is False
    design = epoch["thought_event_language_design_contract"]
    assert design["t1_unified_arena_implemented"] is True
    assert design["t2_read_only_audit_completed"] is True
    assert design["t3_mechanism_smoke_completed"] is True
    assert design["t4_delayed_recovery_completed"] is True
    assert design["t5_graph_transformation_completed"] is True
    assert design["t6_cross_coordinate_composition_completed"] is True
    assert design["t6_historical_current_source_composition"] is True
    assert design["t7_multigeneration_recomposition_completed"] is True
    assert design["t7_composed_child_as_next_parent"] is True
    assert design["t8_chain_dynamics_completed"] is True
    assert design["t9_evolvable_recall_structure_completed"] is True
    assert design["t9_birth_mutation_deterministic_from_stable_identity"] is True
    assert design["t9_invalid_structure_neutralization"] is True
    assert design["t10_source_health_audit_authorized"] is True
    assert design["t10_source_health_audit_completed"] is True
    assert design["t10_natural_selection_claim_authorized"] is False
    assert design["t11_selection_separation_audit_authorized"] is True
    assert design["t11_selection_separation_audit_completed"] is True
    assert design["t11_downstream_expression_selection_response_observed"] is True
    assert design["t11_cost_support_source_balanced"] is False
    assert design["t11_natural_selection_claim_authorized"] is False
    assert design["t12_phenotype_sensitive_cost_substrate_authorized"] is True
    assert design["t12_phenotype_sensitive_cost_substrate_completed"] is True
    assert design["t12_energy_debited"] is False
    assert design["t13_physical_cost_coupling_audit_authorized"] is True
    assert design["t13_physical_cost_coupling_completed"] is True
    assert design["t13_turnover_qualified"] is False
    assert design["t14_turnover_qualification_authorized"] is True
    assert design["t14_turnover_qualification_completed"] is True
    assert design["t14_turnover_qualified"] is False
    assert design["t15_cost_scale_qualification_authorized"] is True
    assert design["t15_cost_scale_qualification_completed"] is True
    assert design["t15_positive_scale_qualified"] is False
    assert design["t15_highest_tested_safe_scale"] == 0.0
    assert design["t15_first_failed_positive_scale"] == 0.00003125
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
    assert design["t18_highest_tested_safe_scale"] == 0.0000078125
    assert design["t18_first_higher_failed_scale"] == 0.000015625
    assert design["t18_cross_panel_replication_supported"] is True
    assert design["t18_natural_selection_claim_authorized"] is False
    assert design["t19_lineage_frequency_audit_authorized"] is True
    assert design["t19_lineage_frequency_audit_completed"] is True
    assert design["t19_all_arms_turnover_ready"] is True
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
    assert design["t22_independent_demographic_replication_completed"] is True
    assert design["t22_birth_driven_class_replicated"] is True
    assert design["t22_survival_driven_class_replicated"] is False
    assert design["t22_full_independent_mechanism_replication_qualified"] is False
    assert design["t23_exposure_normalized_hazard_decomposition_authorized"] is True
    assert design["t23_exposure_normalized_hazard_decomposition_completed"] is True
    assert design["t23_t21_survival_class_remaining_hazard_dominant_count"] == 0
    assert design["t23_t22_birth_class_remaining_hazard_dominant_count"] == 3
    assert design["t23_birth_hazard_localized_to_intent_per_eligible_opportunity"] is True
    assert design["t24_intent_propensity_mediation_audit_authorized"] is True
    assert design["t24_intent_propensity_mediation_audit_completed"] is True
    assert design["t24_common_support_ready"] is True
    assert design["t24_dominant_within_registered_state_propensity_group_count"] == 0
    assert design["t25_exact_matched_state_audit_authorized"] is True
    assert design["t22_independent_demographic_replication_authorized"] is True
    assert design["t25_exact_matched_state_audit_completed"] is True
    assert design["t25_minimum_matched_exposure_count_per_seed_group"] == 0
    assert design["t25_matched_replay_qualified"] is False
    assert design["t26_exclusive_support_state_intervention_authorized"] is True
    assert design["t26_exclusive_support_state_intervention_completed"] is True
    assert design["t26_target_pair_count"] == 96
    assert design["t26_cross_lineage_strategy_dominant_group_count"] == 12
    assert design["t26_world_state_or_action_changed"] is False
    assert design["t27_world_trajectory_bridge_authorized"] is True
    assert design["t27_world_trajectory_bridge_completed"] is True
    assert design["t27_same_state_action_change_seed_count"] == 0
    assert design["t27_world_trajectory_divergence_seed_count"] == 0
    assert design["t28_bounded_dose_panel_authorized"] is True
    assert design["t28_bounded_dose_panel_completed"] is True
    assert design["t28_dose_panel_l2"] == [0.08, 0.16, 0.24, 0.32, 0.40]
    assert design["t28_qualified_bridge_dose_l2"] is None
    assert design["t28_maximum_action_crossing_seed_count"] == 2
    assert design["t28_direction_specificity_qualified"] is False
    assert design["t29_draw_margin_audit_authorized"] is True
    assert design["t29_draw_margin_audit_completed"] is True
    assert design["t29_plain_traced_world_exact_seed_count"] == 6
    assert design["t29_t28_crossing_reproduced_seed_count"] == 6
    assert design["t29_donor_gene_bound_feasible_seed_count"] == 5
    assert design["t29_orthogonal_gene_bound_feasible_seed_count"] == 2
    assert design["t29_donor_preferred_seed_count"] == 3
    assert design["t29_required_donor_preferred_seed_count"] == 4
    assert design["t29_donor_direction_specificity_qualified"] is False
    assert design["t29_current_donor_direction_route_closed"] is True
    assert design["sg09_proposal_formation_audit_completed"] is True
    assert design["sg09_target_capture_count"] == 160
    assert design["sg09_linked_source_event_count"] == 29
    assert design["sg09_active_write_source_identity_exact"] is True
    assert design["sg09_proposal_chain_reconstruction_exact"] is True
    assert design["sg09_fixed_bootstrap_chain_resolved"] is True
    assert design["sg09_evolved_addressing_generalization_authorized"] is False
    assert design["sg09_retention_authorized"] is False
    assert design["sg03_value_free_retention_contract_completed"] is True
    assert design["sg03_panel_outcome"] == "UNRESOLVED"
    assert design["sg03_source_count"] == 4
    assert design["sg03_keep_eligible_source_count"] == 0
    assert design["sg03_unresolved_source_count"] == 4
    assert design["sg03_revert_required_source_count"] == 0
    assert design["sg03_matched_context_reencounter_registered"] is False
    assert design["sg03_post_rollback_reencounter_registered"] is False
    assert design["sg03_disjoint_context_control_registered"] is False
    assert design["sg03_bounded_retention_evidence_qualification_authorized"] is True
    assert design["sg03_bounded_temporary_retention_qualification_completed"] is True
    assert design["sg03_bounded_temporary_source_count"] == 3
    assert design["sg03_bounded_temporary_observer_final_state_exact"] is True
    assert design["sg03_bounded_temporary_matched_reencounter_source_count"] == 0
    assert design["sg03_bounded_temporary_post_rollback_reencounter_source_count"] == 0
    assert design["sg03_bounded_temporary_disjoint_control_source_count"] == 3
    assert design["sg03_bounded_temporary_keep_eligible_source_count"] == 0
    assert design["sg03_bounded_temporary_panel_outcome"] == "UNRESOLVED"
    assert design["sg03_natural_24_tick_reencounter_route_closed"] is True
    assert design["sg03_result_adaptive_horizon_authorized"] is False
    assert design["sg03_future_encounter_schedule_requires_independent_preregistration"] is True
    assert design["sg03_automatic_keep_or_revert_authorized"] is False
    assert design["sg03_permanent_retention_authorized"] is False
    assert design["t30_automatic_intervention_authorized"] is False
    assert design["next_implementation_stage"] == (
        "RETHINK-SG04-normalization-placement-and-turnover-cost-health-or-SG03-cross-source-support"
    )


def test_thought_event_documentation_keeps_language_blocked_and_t14_failure_narrow() -> None:
    text = Path("docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md").read_text(
        encoding="utf-8"
    )
    assert "T4：延迟信息恢复与 lineage echo 审计" in text
    assert "T5：图中介 parent-child 变换审计" in text
    assert "T6：跨 coordinate 历史—当前图组合审计" in text
    assert "T7：多代重组合审计" in text
    assert "T8：有界链动力学审计" in text
    assert "T9：可演化 recall 结构底物" in text
    assert "T10：source-health 与遗传变异审计" in text
    assert "T11：共享 source 选择分离审计" in text
    assert "T12：表型敏感、价值中立的结构成本" in text
    assert "T13：价值中立的物理成本耦合" in text
    assert "不能自动升级为完整思维链" in text
    assert "communication interface" in text
