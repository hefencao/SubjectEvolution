from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import numpy as np

from se.policy import Action
from se.runtime.sim import Simulation
from se.subject_vm.storage import LOCAL_ELIGIBILITY_FLAG
from se.experiments.catalytic_feedback_network_incubation_f1 import (
    ARMS,
    Parameters,
    _action_map,
    _contest_slot,
    _formal_cfg,
    _object_position,
    _prime_learning_standing_variation,
    _regime_high,
    _run_arm,
    _subject_vm_config,
    run_development,
)


def test_f1_subject_vm_uses_all_event_slots_and_selector_free_plasticity() -> None:
    p = Parameters()
    cfg = _subject_vm_config(p, plasticity_enabled=True, mutation_enabled=False)
    assert cfg.feedback_ingress.interaction_event_slots == p.reception_capacity_per_subject
    assert cfg.interaction_event_reception.capacity_per_subject == p.reception_capacity_per_subject
    assert cfg.feedback_plasticity.enabled is True
    assert cfg.feedback_plasticity.evolution.enabled is False
    assert cfg.association.schema == "disabled"
    assert cfg.target_binding.schema == "disabled"
    text = repr(cfg).lower()
    assert "reward" not in text
    assert "outcome_preference" not in text


def test_f1_route_a_disables_legacy_knowledge_evaluator_and_keeps_eight_actions() -> None:
    p = Parameters()
    cfg = _formal_cfg(seed=5201, p=p, plasticity_enabled=True)
    assert cfg.knowledge.enabled is False
    assert cfg.knowledge.policy_influence_enabled is False
    assert cfg.knowledge.sparse_selection_enabled is False
    assert cfg.policy.schema == "inherited-linear-policy-v1"
    assert cfg.policy.mutation_probability == 0.0
    assert len(_action_map()) == len(Action) == 8
    assert sum(value != 0 for value in _action_map()) == 2  # physical adapter only; policy still has all 8 actions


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
    sim = Simulation(_formal_cfg(seed=5201, p=p, plasticity_enabled=True), tmp_path / "sim", backend="cpu")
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
    np.testing.assert_array_equal(sim.entities.energy, pre_energy)
    np.testing.assert_array_equal(sim.entities.resource_store, pre_resources)
    assert not np.any(storage.node_eligibility_value[rows])
    assert not np.any(storage.eligibility_value[rows])
    assert not np.any(storage.node_learned_bias_delta[rows])
    assert not np.any(storage.edge_learned_forward_gate_delta[rows])
    assert np.any((storage.node_plasticity_flags[rows] & LOCAL_ELIGIBILITY_FLAG) != 0)
    assert np.any((storage.plasticity_flags[rows] & LOCAL_ELIGIBILITY_FLAG) != 0)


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
    assert row["study_helper"]["fixed_material_budget_is_population_independent"] is True
    assert row["study_helper"]["material_flux_matches_cat_r0_per_world_tick"] is True
    assert row["study_helper"]["lifetime_acquired_parameter_delta_inherited"] is False
    assert row["final_lifetime_acquired_delta_l1"] > 0.0
    assert row["material_reset_events"] == row["world_ticks"] * p.objects_per_cycle
    assert abs(row["observed_material_budget"] - row["expected_material_budget"]) <= 1e-9
    assert row["interaction_audit"]["endogenous_subject_settlements"] > 0
    assert row["feedback_plasticity_accounting"]["updated_nodes"] + row["feedback_plasticity_accounting"]["updated_edges"] > 0
    assert row["actions_observed"] >= 6
    assert row["initial_lineage_health"]["living_lineages"] == p.founders
    assert 0 < row["minimum_living_lineages_observed"] <= p.founders
    assert row["final_lineage_health"]["living_lineages"] <= row["final_alive"]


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
    positions = [_object_position(index) for index in range(64)]
    assert len(set(positions)) == 64
    assert all(0.0 <= x < 128.0 and 0.0 <= y < 128.0 for x, y in positions)
