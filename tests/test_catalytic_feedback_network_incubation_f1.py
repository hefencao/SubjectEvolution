from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from se.policy import Action
from se.runtime.sim import Simulation
from se.subject_vm import SUBJECT_VM_INTERACTION_EVENT_ROUTING_PERMUTATION_INVARIANT_SUM_SCHEMA
from se.subject_vm.storage import LOCAL_ELIGIBILITY_FLAG
from se.experiments.catalytic_feedback_network_incubation_f1 import (
    ARMS,
    Parameters,
    _action_map,
    _backend_for_founders,
    _feedback_structure_coordinate_audit,
    _finalize_temporal_eligibility_mixing_audit,
    _contest_slot,
    _formal_cfg,
    _object_position,
    _prime_learning_standing_variation,
    _neutralize_inherited_strategy_shortcut,
    _staging_geometry_audit,
    _staging_position,
    _strategy_shortcut_audit,
    _regime_high,
    _run_arm,
    _subject_vm_config,
    run_development,
)


def test_f1_subject_vm_uses_all_event_slots_and_selector_free_plasticity() -> None:
    p = Parameters()
    cfg = _subject_vm_config(p, plasticity_enabled=True, mutation_profile="none")
    assert cfg.feedback_ingress.interaction_event_slots == p.reception_capacity_per_subject
    assert cfg.feedback_ingress.interaction_event_routing_schema == SUBJECT_VM_INTERACTION_EVENT_ROUTING_PERMUTATION_INVARIANT_SUM_SCHEMA
    assert cfg.interaction_event_reception.capacity_per_subject == p.reception_capacity_per_subject
    assert cfg.feedback_plasticity.enabled is True
    assert cfg.feedback_plasticity.evolution.enabled is False
    assert cfg.association.schema == "disabled"
    assert cfg.target_binding.schema == "disabled"
    text = repr(cfg).lower()
    assert "reward" not in text
    assert "outcome_preference" not in text


def test_f1_inherited_static_policy_shortcut_is_neutralized_without_touching_morphology(tmp_path: Path) -> None:
    p = Parameters()
    sim = Simulation(_formal_cfg(seed=5201, p=p), tmp_path / "sim", backend="cpu")
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    morphology_before = sim.entities.genotype[rows, : sim.policy.STRATEGY_START].copy()
    assert np.any(
        sim.entities.genotype[rows, sim.policy.STRATEGY_START : sim.policy.STRATEGY_STOP]
        != 0.0
    )

    audit = _neutralize_inherited_strategy_shortcut(sim, rows)

    np.testing.assert_array_equal(
        sim.entities.genotype[rows, : sim.policy.STRATEGY_START], morphology_before
    )
    assert audit["nonzero_gene_count"] == 0
    assert audit["mean_abs_strategy_gene"] == 0.0
    assert audit["max_abs_strategy_gene"] == 0.0
    assert _strategy_shortcut_audit(sim, rows) == audit
    assert sim.cfg.policy.mutation_probability == 0.0


def test_f1_route_a_disables_legacy_knowledge_evaluator_and_keeps_eight_actions() -> None:
    p = Parameters()
    cfg = _formal_cfg(seed=5201, p=p)
    assert cfg.knowledge.enabled is False
    assert cfg.knowledge.policy_influence_enabled is False
    assert cfg.knowledge.sparse_selection_enabled is False
    assert cfg.policy.schema == "inherited-linear-policy-v1"
    assert cfg.policy.mutation_probability == 0.0
    assert cfg.subject_vm.topology_evolution.enabled is True
    assert cfg.subject_vm.topology_evolution.mutation_probability == p.ecological_topology_mutation_probability
    assert cfg.subject_vm.topology_evolution.node_expression_probability == 0.0
    assert cfg.subject_vm.topology_evolution.edge_expression_probability == 0.0
    assert cfg.subject_vm.topology_evolution.node_output_probability == 0.0
    assert cfg.subject_vm.topology_evolution.node_operator_probability == p.ecological_topology_field_mutation_probability
    assert cfg.subject_vm.topology_evolution.edge_routing_probability == p.ecological_topology_field_mutation_probability
    assert cfg.subject_vm.topology_evolution.edge_parameter_probability == p.ecological_topology_field_mutation_probability
    assert cfg.subject_vm.feedback_ingress.evolution.enabled is True
    assert cfg.subject_vm.feedback_ingress.evolution.mutation_probability == p.ecological_feedback_mutation_probability
    assert cfg.subject_vm.feedback_plasticity.enabled is True
    assert cfg.subject_vm.feedback_plasticity.evolution.enabled is True
    assert cfg.subject_vm.feedback_plasticity.evolution.mutation_probability == p.ecological_plasticity_mutation_probability
    assert len(_action_map()) == len(Action) == 8
    assert sum(value != 0 for value in _action_map()) == 2  # physical adapter only; policy still has all 8 actions



def test_f1_standing_variation_and_ecological_mutation_use_distinct_timescales() -> None:
    p = Parameters()
    standing = _subject_vm_config(p, plasticity_enabled=True, mutation_profile="standing")
    ecological = _subject_vm_config(p, plasticity_enabled=True, mutation_profile="ecological")
    assert standing.topology_evolution.mutation_probability == p.standing_topology_mutation_probability
    assert standing.feedback_ingress.evolution.mutation_probability == p.standing_feedback_mutation_probability
    assert standing.feedback_plasticity.evolution.mutation_probability == p.standing_plasticity_mutation_probability
    assert ecological.topology_evolution.mutation_probability == p.ecological_topology_mutation_probability
    assert ecological.feedback_ingress.evolution.mutation_probability == p.ecological_feedback_mutation_probability
    assert ecological.feedback_plasticity.evolution.mutation_probability == p.ecological_plasticity_mutation_probability
    assert ecological.topology_evolution.mutation_probability < standing.topology_evolution.mutation_probability
    assert ecological.feedback_ingress.evolution.mutation_probability < standing.feedback_ingress.evolution.mutation_probability
    assert ecological.feedback_plasticity.evolution.mutation_probability < standing.feedback_plasticity.evolution.mutation_probability
    assert p.ecological_topology_mutation_probability == 0.01
    assert p.ecological_feedback_mutation_probability == 0.01
    assert p.ecological_plasticity_mutation_probability == 0.01

def test_f1_contest_regime_and_slots_are_seed_schedule_only() -> None:
    p = Parameters()
    regimes = [_regime_high(5201, cycle, p) for cycle in range(64)]
    assert any(regimes) and not all(regimes)
    # Persistent within a block; the schedule is a pure seed/cycle function.
    for start in range(0, 64, p.contest_regime_block_cycles):
        assert len(set(regimes[start : start + p.contest_regime_block_cycles])) == 1
    slots = [_contest_slot(5201, cycle, index, p) for cycle in range(16) for index in range(16)]
    assert any(slots) and not all(slots)
    assert slots == [_contest_slot(5201, cycle, index, p) for cycle in range(16) for index in range(16)]


def test_f1_neutral_standing_variation_is_structural_and_leaves_dynamic_eligibility_fresh(tmp_path: Path) -> None:
    p = Parameters()
    sim = Simulation(_formal_cfg(seed=5201, p=p), tmp_path / "sim", backend="cpu")
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    pre_energy = sim.entities.energy.copy()
    pre_resources = sim.entities.resource_store.copy()
    result = _prime_learning_standing_variation(sim, rows, seed=5201, p=p)
    storage = sim.subject_vm.storage
    assert storage is not None
    assert result["uses_world_state"] is False
    assert result["uses_outcome"] is False
    assert result["uses_reward_or_value"] is False
    assert result["uses_attribution_selector"] is False
    assert result["all_action_outputs_once"] is True
    assert result["generation_records"][-1]["subjects_with_both"] > 0
    topology = result["topology_accounting"]
    assert topology["mutated_births"] > 0
    assert topology["node_operator_mutations"] + topology["node_phase_mutations"] > 0
    assert topology["edge_routing_mutations"] + topology["edge_parameter_mutations"] > 0
    assert topology["node_expression_mutations"] == 0
    assert topology["node_output_mutations"] == 0
    assert topology["edge_expression_mutations"] == 0
    np.testing.assert_array_equal(sim.entities.energy, pre_energy)
    np.testing.assert_array_equal(sim.entities.resource_store, pre_resources)
    assert not np.any(storage.node_eligibility_value[rows])
    assert not np.any(storage.eligibility_value[rows])
    assert not np.any(storage.node_learned_bias_delta[rows])
    assert not np.any(storage.edge_learned_forward_gate_delta[rows])
    assert np.any((storage.node_plasticity_flags[rows] & LOCAL_ELIGIBILITY_FLAG) != 0)
    assert np.any((storage.plasticity_flags[rows] & LOCAL_ELIGIBILITY_FLAG) != 0)


def test_f1_feedback_structure_coordinate_audit_partitions_all_paths(tmp_path: Path) -> None:
    p = Parameters()
    sim = Simulation(_formal_cfg(seed=5201, p=p), tmp_path / "sim", backend="cpu")
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    _neutralize_inherited_strategy_shortcut(sim, rows)
    _prime_learning_standing_variation(sim, rows, seed=5201, p=p)
    audit = _feedback_structure_coordinate_audit(sim)
    phenotype_paths = int(np.count_nonzero(
        sim.subject_vm.storage.node_expressed[rows]
        & (sim.subject_vm.storage.node_feedback_port[rows] >= 0)
    ))
    assert sum(audit["path_count_by_coordinate_class"].values()) == phenotype_paths
    assert audit["path_count_by_coordinate_class"]["previous_action"] > 0
    assert audit["path_count_by_coordinate_class"]["objective_fact"] > 0
    assert audit["path_count_by_coordinate_class"]["interaction_presence"] + audit["path_count_by_coordinate_class"]["interaction_signed_delta"] > 0
    assert sum(audit["output_node_local_plasticity_count_by_action"]) > 0


def test_f1_short_development_has_ordinary_access_and_real_feedback_updates(tmp_path: Path) -> None:
    p = replace(Parameters(), cycles=8)
    row = _run_arm(seed=5201, arm=ARMS[0], output_root=tmp_path, p=p)
    assert row["a7_attribution_binder_used"] is False
    assert row["stage3b_association_enabled"] is False
    assert row["stage3c_target_binding_enabled"] is False
    assert row["scalar_reward_or_value_input"] is False
    assert row["knowledge_policy_influence_enabled"] is False
    assert row["knowledge_sparse_selection_enabled"] is False
    assert row["scheduled_contest_slots"] > 0
    assert row["quiet_slots"] > 0
    assert row["study_helper"]["resource_access_after_contest_uses_ordinary_oi1_only"] is True
    assert row["study_helper"]["access_phase_stages_current_carrier_only"] is True
    assert row["study_helper"]["quiet_contest_slots_preserve_carrier_object_geometry"] is True
    phase = row["phase_physical_delta_audit"]
    assert phase["response"]["custody_contested_transition_losses"] == 0
    assert phase["access"]["custody_contested_transition_losses"] == 0
    assert phase["access"]["interaction_contested_access_losses"] == 0
    assert phase["access"]["custody_loss_actor_was_not_staged_carrier"] == 0
    assert row["study_helper"]["fixed_material_budget_is_population_independent"] is True
    assert row["study_helper"]["material_flux_matches_scaled_cat_r0_per_world_tick"] is True
    assert row["study_helper"]["material_flux_per_founder_matches_cat_r0"] is True
    assert row["study_helper"]["ecological_learning_structure_mutation_enabled"] is True
    assert row["study_helper"]["feedback_network_dynamics_evolution_enabled"] is True
    assert row["study_helper"]["topology_node_expression_mutation_enabled"] is False
    assert row["study_helper"]["topology_edge_expression_mutation_enabled"] is False
    assert row["study_helper"]["topology_action_output_identity_mutation_enabled"] is False
    assert row["topology_evolution_accounting"]["maintenance_rows"] > 0
    assert row["study_helper"]["lifetime_acquired_parameter_delta_inherited"] is False
    assert row["final_lifetime_acquired_delta_l1"] > 0.0
    assert row["material_reset_events"] == row["world_ticks"] * p.objects_per_cycle
    assert abs(row["observed_material_budget"] - row["expected_material_budget"]) <= 1e-9
    assert row["interaction_audit"]["endogenous_subject_settlements"] > 0
    assert row["feedback_plasticity_accounting"]["updated_nodes"] + row["feedback_plasticity_accounting"]["updated_edges"] > 0
    assert row["actions_observed"] >= 6
    assert row["initial_inherited_policy_shortcut_audit"]["nonzero_gene_count"] == 0
    assert row["final_inherited_policy_shortcut_audit"]["nonzero_gene_count"] == 0
    assert row["study_helper"]["inherited_linear_policy_strategy_shortcut_neutralized"] is True
    assert row["study_helper"]["inherited_linear_policy_strategy_mutation_enabled"] is False
    assert row["study_helper"]["systematic_action_preference_must_come_from_subject_vm_potentials"] is True
    structure = row["final_feedback_structure_coordinate_audit"]
    assert structure["subject_visible"] is False
    assert structure["policy_consumer"] is False
    assert sum(structure["path_count_by_coordinate_class"].values()) == row["final_phenotype"]["feedback_path_count"]
    assert len(structure["direct_feedback_to_action_output_abs_mass"]["interaction_presence"]) == len(Action)
    assert len(structure["output_node_local_plasticity_count_by_action"]) == len(Action)
    assert row["initial_lineage_health"]["living_lineages"] == p.founders
    assert 0 < row["minimum_living_lineages_observed"] <= p.founders
    assert row["final_lineage_health"]["living_lineages"] <= row["final_alive"]
    leverage = row["response_physical_leverage_audit"]
    assert leverage["schema"] == "observer-response-physical-leverage-v1"
    assert leverage["subject_visible"] is False
    assert leverage["policy_consumer"] is False
    assert leverage["subject_graph_consumer"] is False
    assert leverage["random_stream_consumer"] is False
    assert leverage["reward_or_value_semantics"] is False
    assert sum(int(bucket["response_slots"]) for bucket in leverage["buckets"].values()) > 0
    for regime in ("high", "low"):
        observed = sum(
            int(leverage["buckets"][f"{regime}:{mode}"]["response_slots"])
            for mode in ("free", "contained", "exposed")
        )
        expected = sum(
            row[f"response_custody_modes_{regime}_regime"]
        )
        assert observed == expected
        for mode in ("contained", "exposed"):
            bucket = leverage["buckets"][f"{regime}:{mode}"]
            fraction = bucket["retention_fraction_given_realized_requester_and_attached"]
            if fraction is not None:
                assert 0.0 <= float(fraction) <= 1.0
    assert row["study_helper"]["response_physical_leverage_audit_subject_visible"] is False
    assert row["study_helper"]["response_physical_leverage_audit_policy_consumer"] is False
    assert row["study_helper"]["response_physical_leverage_audit_subject_graph_consumer"] is False
    readout = row["response_policy_output_differential_audit"]
    assert readout["response_rows"] > 0
    assert readout["diagnostic_rows"] > 0
    assert readout["genetic_logit_max_abs"] == 0.0
    assert readout["mean_total_logit_span"] is not None
    assert readout["mean_top2_logit_margin"] is not None
    assert len(readout["response_action_fingerprint"]) == 64
    assert readout["subject_visible"] is False
    assert readout["policy_consumer"] is False
    modulation = row["feedback_modulation_audit"]
    assert modulation["subject_visible"] is False
    assert modulation["policy_consumer"] is False
    assert modulation["phases"]["response"]["routed_rows"] > 0
    cause = row["response_cause_persistence_audit"]
    assert cause["schema"] == "observer-response-cause-persistence-v1"
    assert cause["contest_interaction_resolutions"] > 0
    assert cause["subject_visible"] is False
    assert cause["policy_consumer"] is False
    if cause["resolutions_with_response_custody_provenance"] > 0:
        assert cause["exact_response_conditioning_fraction"] is not None
        assert 0.0 <= float(cause["exact_response_conditioning_fraction"]) <= 1.0

    decision_eligibility = row["sampled_policy_causal_eligibility_audit"]
    assert decision_eligibility["schema"] == "observer-sampled-policy-causal-eligibility-v2"
    assert decision_eligibility["decision_eligibility_schema"] == "sampled-categorical-causal-ancestry-score-v1"
    assert decision_eligibility["commit_batches"] == row["world_ticks"]
    assert decision_eligibility["rows"] > 0
    assert decision_eligibility["eligible_output_nodes"] > 0
    assert decision_eligibility["marked_output_nodes"] > 0
    assert decision_eligibility["eligible_causal_nodes"] > 0
    assert decision_eligibility["marked_causal_nodes"] > 0
    assert decision_eligibility["eligible_causal_edges"] > 0
    assert decision_eligibility["marked_causal_edges"] > 0
    assert 0.0 < float(decision_eligibility["marked_fraction_of_eligible_output_nodes"]) <= 1.0
    assert 0.0 < float(decision_eligibility["marked_fraction_of_eligible_causal_nodes"]) <= 1.0
    assert 0.0 < float(decision_eligibility["marked_fraction_of_eligible_causal_edges"]) <= 1.0
    assert decision_eligibility["commit_after_categorical_sample"] is True
    assert decision_eligibility["sampled_action_fact_consumer"] is True
    assert decision_eligibility["current_policy_reentry_consumer"] is False
    assert decision_eligibility["world_outcome_consumer"] is False
    assert decision_eligibility["feedback_consumer"] is False
    assert decision_eligibility["phase_or_event_identity"] is False
    assert decision_eligibility["reward_or_value_semantics"] is False
    assert row["study_helper"]["sampled_policy_decision_eligibility_enabled"] is True
    assert row["study_helper"]["feedback_plasticity_eligibility_source_schema"] == "sampled-policy-decision-v1"
    assert row["feedback_plasticity_accounting"]["updated_edges"] > 0

    temporal = row["temporal_eligibility_mixing_audit"]
    assert temporal["schema"] == "observer-temporal-eligibility-mixing-v4"
    assert temporal["eligibility_source_schema"] == "sampled-policy-decision-v1"
    assert temporal["paired_responder_phase_observations"] > 0
    assert temporal["response_mark_carriers"] > 0
    assert temporal["contest_mark_carriers"] > 0
    assert temporal["subject_visible"] is False
    assert temporal["policy_consumer"] is False
    assert temporal["changes_eligibility_state"] is False
    assert temporal["response_carrier_remixed_fraction"] is not None
    assert 0.0 <= float(temporal["response_carrier_remixed_fraction"]) <= 1.0

    temporal_structure = row["initial_temporal_basis_structure_audit"]
    assert temporal_structure["schema"] == "f1-role-neutral-temporal-basis-structure-audit-v1"
    assert temporal_structure["eligibility_temporal_basis_schema"] == "dual-exponential-role-neutral-basis-v1"
    assert temporal_structure["slow_decay"] == pytest.approx(0.75)
    assert temporal_structure["fast_decay"] == pytest.approx(0.75**2)
    assert temporal_structure["adjacent_age_basis_abs_determinant"] == pytest.approx(0.75**4 * 0.25)
    assert temporal_structure["adjacent_age_basis_linearly_independent"] is True
    assert temporal_structure["nonzero_temporal_mix_carriers"] > 0
    assert temporal_structure["positive_temporal_mix_carriers"] > 0
    assert temporal_structure["negative_temporal_mix_carriers"] > 0
    assert temporal_structure["subject_visible"] is False
    assert temporal_structure["policy_consumer"] is False
    assert temporal_structure["reward_or_value_semantics"] is False
    assert temporal_structure["phase_or_event_identity"] is False
    specificity = row["feedback_modulation_specificity_audit"]
    assert specificity["schema"] == "observer-interaction-conditioned-modulation-specificity-v3"
    assert specificity["subject_visible"] is False
    assert specificity["policy_consumer"] is False
    assert specificity["subject_graph_consumer"] is False
    assert specificity["random_stream_consumer"] is False
    assert specificity["reward_or_value_semantics"] is False
    assert specificity["changes_runtime_state"] is False
    if specificity["interaction_reception_rows"] > 0:
        assert specificity["captured_activation_rows"] == specificity["interaction_reception_rows"]
        assert specificity["full_shadow_action_exact_rows"] == specificity["interaction_reception_rows"]
        assert specificity["full_shadow_modulation_exact_rows"] == specificity["interaction_reception_rows"]
        assert specificity["full_shadow_action_exact_fraction"] == 1.0
        assert specificity["full_shadow_modulation_exact_fraction"] == 1.0
        assert 0 <= specificity["interaction_direct_route_rows"] <= specificity["interaction_exchangeable_coordinate_route_rows"] <= specificity["interaction_structural_route_rows"] <= specificity["interaction_reception_rows"]
        assert specificity["interaction_slot_mismatch_rows"] == specificity["interaction_exchangeable_coordinate_route_rows"] - specificity["interaction_direct_route_rows"]
        assert specificity["interaction_reception_rows_with_one_occupied_slot"] + specificity["interaction_reception_rows_with_multiple_occupied_slots"] == specificity["interaction_reception_rows"]
        assert specificity["interaction_mean_occupied_slots_per_reception_row"] >= 1.0
        assert 0.0 <= float(specificity["interaction_structural_path_fraction_of_active_feedback_paths_on_reception_rows"]) <= 1.0
    assert row["study_helper"]["feedback_modulation_specificity_audit_subject_visible"] is False
    assert row["study_helper"]["feedback_modulation_specificity_audit_policy_consumer"] is False
    assert row["study_helper"]["feedback_modulation_specificity_audit_changes_runtime_state"] is False
    mediation = row["acquired_parameter_mediation_audit"]
    assert mediation["subject_visible"] is False
    assert mediation["policy_consumer"] is False
    assert mediation["response_observations"] > 0


def test_f1_temporal_eligibility_mixing_finalizer_is_observer_only() -> None:
    audit = {
        "schema": "observer-temporal-eligibility-mixing-v4",
        "paired_responder_phase_observations": 2,
        "response_mark_carriers": 4,
        "contest_mark_carriers": 3,
        "response_contest_mixed_carriers": 2,
        "response_contest_opposite_sign_carriers": 1,
        "response_mark_abs_sum": 8.0,
        "contest_mark_abs_sum": 6.0,
        "mixed_response_mark_abs_sum": 3.0,
        "mixed_contest_mark_abs_sum": 2.0,
        "counterfactual_access_response_mark_abs_sum": 4.5,
        "counterfactual_access_contest_mark_abs_sum": 4.5,
        "response_phase_clip_boundary_carriers": 0,
        "contest_phase_clip_boundary_carriers": 0,
        "access_interaction_reception_rows": 3,
        "access_feedback_routed_reception_rows": 2,
        "access_nonzero_modulation_reception_rows": 2,
        "raw_response_update_abs_sum": 2.0,
        "raw_contest_update_abs_sum": 6.0,
        "raw_older_update_abs_sum": 2.0,
        "raw_actual_update_abs_sum": 8.0,
        "raw_output_response_update_abs_sum": 1.0,
        "raw_output_contest_update_abs_sum": 3.0,
        "raw_output_older_update_abs_sum": 1.0,
        "raw_output_actual_update_abs_sum": 4.0,
        "response_active_targets": 4,
        "response_contest_coactive_targets": 3,
        "response_actual_sign_disagreement_targets": 1,
        "response_contest_opposite_sign_targets": 1,
        "per_target_clip_candidate_targets": 0,
        "global_l1_envelope_candidate_rows": 0,
        "subject_visible": False,
        "policy_consumer": False,
        "subject_graph_consumer": False,
        "random_stream_consumer": False,
        "reward_or_value_semantics": False,
        "changes_eligibility_state": False,
    }
    result = _finalize_temporal_eligibility_mixing_audit(audit)
    assert result["response_carrier_remixed_fraction"] == 0.5
    assert result["response_abs_mass_remixed_fraction"] == 0.375
    assert result["counterfactual_access_response_share_of_response_plus_contest"] == 0.5
    assert result["raw_response_share_of_response_plus_contest_update_abs"] == 0.25
    assert result["raw_response_share_of_all_component_update_abs"] == 0.2
    assert result["raw_output_response_share_of_all_component_update_abs"] == 0.2
    assert result["response_actual_sign_disagreement_fraction"] == 0.25
    assert result["response_contest_coactive_fraction"] == 0.75
    assert result["response_contest_opposite_sign_fraction_given_coactive"] == 1.0 / 3.0
    assert result["raw_actual_to_component_abs_ratio"] == 0.8
    assert result["subject_visible"] is False
    assert result["changes_eligibility_state"] is False


def test_f1_development_reports_paired_response_action_divergence_without_serializing_words(tmp_path: Path) -> None:
    result = run_development(
        seeds=(5201,),
        output=tmp_path / "development.json",
        cycles=8,
        max_workers=1,
        population_scale=1,
    )
    pair = result["paired_summary"]["5201"]
    assert pair["paired_response_shared_slots"] > 0
    assert 0 <= pair["paired_response_action_divergences"] <= pair["paired_response_shared_slots"]
    fraction = pair["paired_response_action_divergence_fraction"]
    assert fraction is not None and 0.0 <= float(fraction) <= 1.0
    assert all("_response_action_words" not in row for row in result["records"])
    assert "_response_action_words" not in (tmp_path / "development.json").read_text()


def test_f1_scale_panel_preserves_opportunity_ratio() -> None:
    p = replace(Parameters(), founders=128, max_entities=384, objects_per_cycle=32)
    p.validate()
    assert p.objects_per_cycle * 4 == p.founders
    assert p.max_entities == p.founders * 3
    assert p.material_budget_per_world_tick == 3.2
    p4 = replace(Parameters(), founders=256, max_entities=768, objects_per_cycle=64)
    p4.validate()
    assert p4.objects_per_cycle * 4 == p4.founders
    assert p4.material_budget_per_world_tick == 6.4
    positions = [_object_position(index, 64) for index in range(64)]
    assert len(set(positions)) == 64
    assert all(0.0 <= x < 128.0 and 0.0 <= y < 128.0 for x, y in positions)
    p8 = replace(Parameters(), founders=512, max_entities=1536, objects_per_cycle=128)
    p8.validate()
    assert p8.objects_per_cycle * 4 == p8.founders
    assert p8.material_budget_per_world_tick == 12.8
    positions8 = [_object_position(index, 128) for index in range(128)]
    assert len(set(positions8)) == 128
    assert all(0.0 <= x < 128.0 and 0.0 <= y < 128.0 for x, y in positions8)
    assert _backend_for_founders(64) == "cpu"
    assert _backend_for_founders(256) == "cpu"
    assert _backend_for_founders(499) == "cpu"
    assert _backend_for_founders(500) == "auto"
    assert _backend_for_founders(512) == "auto"


def test_f1_write_cut_keeps_learning_substrate_and_reverts_only_acquired_delta(tmp_path: Path) -> None:
    p = replace(Parameters(), cycles=8)
    intact_cfg = _formal_cfg(seed=5201, p=p)
    cut_cfg = _formal_cfg(seed=5201, p=p)
    assert intact_cfg.subject_vm == cut_cfg.subject_vm
    row = _run_arm(seed=5201, arm=ARMS[1], output_root=tmp_path, p=p)
    accounting = row["feedback_plasticity_accounting"]
    assert accounting["activation_rows"] > 0
    assert accounting["routed_feedback_rows"] > 0
    assert accounting["updated_nodes"] + accounting["updated_edges"] > 0
    assert row["plasticity_write_cut_reverted_l1"] > 0.0
    assert row["final_lifetime_acquired_delta_l1"] == 0.0
    assert row["study_helper"]["plasticity_write_cut_reverts_after_each_world_step"] is True
    assert row["study_helper"]["plasticity_write_cut_preserves_update_cost"] is True
    assert row["study_helper"]["ecological_learning_structure_mutation_enabled"] is True
    assert len(row["trajectory"]) >= 2
    assert row["trajectory"][-1]["learning_structure_diversity"]["distinct_learning_structure_signatures"] > 0
    assert "topology_mutation_accounting" in row["trajectory"][-1]


def test_f1_double_experience_density_preserves_total_material_flux() -> None:
    base = Parameters()
    dense = replace(
        Parameters(),
        objects_per_cycle=32,
        material_per_channel_per_object=0.0125,
        experience_density_multiplier=2,
    )
    dense.validate()
    assert dense.objects_per_cycle == base.objects_per_cycle * 2
    assert dense.material_budget_per_world_tick == base.material_budget_per_world_tick
    assert dense.material_budget_per_cycle == base.material_budget_per_cycle
    positions = [_object_position(index, 256) for index in range(256)]
    assert len(set(positions)) == 256
    assert all(0.0 <= x < 128.0 and 0.0 <= y < 128.0 for x, y in positions)
    assert _staging_position(16) == (4.0, 4.0)
    assert _staging_position(32) == (4.0, 4.0)
    assert _staging_position(64) == (4.0, 4.0)
    assert _staging_position(128) == (4.0, 4.0)
    assert _staging_position(256) == (0.0, 0.0)
    assert _staging_position(256) not in set(positions)


def test_f1_scale8_density2_staging_is_outside_object_contact_geometry(tmp_path: Path) -> None:
    dense = replace(
        Parameters(),
        founders=512,
        max_entities=1536,
        objects_per_cycle=256,
        material_per_channel_per_object=0.0125,
        experience_density_multiplier=2,
        cycles=8,
    )
    dense.validate()
    sim = Simulation(_formal_cfg(seed=5201, p=dense), tmp_path / "dense-scale8", backend="cpu")
    audit = _staging_geometry_audit(sim)
    assert audit["schema"] == "f1-helper-staging-geometry-audit-v1"
    assert audit["object_count"] == 256
    assert audit["staging_position"] == [0.0, 0.0]
    assert audit["nearest_object_index"] == 0
    assert audit["minimum_periodic_object_distance"] > audit["contact_radius"]
    assert audit["contact_clear"] is True
    assert audit["subject_visible"] is False
    assert audit["policy_consumer"] is False
    assert audit["subject_graph_consumer"] is False
    assert audit["reward_or_value_semantics"] is False


def test_f1_development_accepts_double_experience_density(tmp_path: Path) -> None:
    result = run_development(
        seeds=(5201,),
        output=tmp_path / "dense.json",
        cycles=8,
        max_workers=1,
        population_scale=1,
        experience_density_multiplier=2,
    )
    assert result["parameters"]["experience_density_multiplier"] == 2
    assert result["parameters"]["objects_per_cycle"] == 32
    assert result["parameters"]["material_per_channel_per_object"] == 0.0125
    assert result["records"][0]["study_helper"]["experience_density_multiplier"] == 2
    assert result["records"][0]["study_helper"]["experience_density_preserves_total_material_flux"] is True
    assert result["records"][0]["study_helper"]["material_flux_matches_scaled_cat_r0_per_world_tick"] is True
    specificity = result["records"][0]["feedback_modulation_specificity_audit"]
    assert specificity["interaction_reception_rows"] > 0
    assert specificity["captured_activation_rows"] == specificity["interaction_reception_rows"]
    assert specificity["full_shadow_action_exact_fraction"] == 1.0
    assert specificity["full_shadow_modulation_exact_fraction"] == 1.0
