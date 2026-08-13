from __future__ import annotations

import numpy as np

from se.cfg import load_config
from se.experiments.subject_vm_de_novo_static_value_selection_g3 import (
    FEEDBACK_NODE,
    HARVEST_NODE,
    Parameters,
    _configure_neutral_graph,
    _configured_world,
)
from se.runtime.sim import Simulation


def test_g3_founders_start_neutral_and_only_feedback_node_is_value_locus(tmp_path):
    p = Parameters(seeds=(19001,))
    cfg = _configured_world(load_config("configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"), seed=19001, p=p)
    sim = Simulation(cfg, tmp_path / "sim", backend="cpu")
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    _configure_neutral_graph(sim, rows)
    storage = sim.subject_vm.storage
    assert storage is not None
    assert np.all(storage.node_feedback_gate[rows, FEEDBACK_NODE] == 0.0)
    assert np.all(storage.node_feedback_port[rows, FEEDBACK_NODE] >= 0)
    assert np.all(storage.node_output_port[rows, HARVEST_NODE] >= 0)
    assert cfg.subject_vm.feedback_ingress.evolution.enabled
    assert cfg.subject_vm.feedback_ingress.evolution.port_mutation_probability == 0.0
    assert cfg.subject_vm.feedback_ingress.evolution.gate_mutation_probability == 1.0
    assert cfg.policy.mutation_probability == 0.0


def test_g3_assessment_requires_learning_specific_enrichment():
    from se.analysis.subject_vm_de_novo_static_value_selection_g3 import assess
    base_arm = {
        "founders_zero_exact": True,
        "resource_budget_exact_every_tick": True,
        "neutral_parent_mutation_supply": {"count": 20, "positive": 9, "negative": 11, "zero": 0, "positive_fraction_nonzero": 0.45, "mean": 0.0, "median": 0.0},
        "final_alive_gate_distribution": {"count": 20, "positive": 18, "negative": 2, "zero": 0, "positive_fraction_nonzero": 0.9, "mean": 1.0, "median": 1.0},
        "final_positive_alive": 18, "final_negative_alive": 2, "final_positive_mean_harvest_learned_bias": 1.0,
        "final_negative_mean_harvest_learned_bias": 0.0, "final_zero_mean_harvest_learned_bias": 0.0, "final_alive": 20, "total_births": 30,
    }
    cut = dict(base_arm)
    cut["final_alive_gate_distribution"] = {"count": 20, "positive": 10, "negative": 10, "zero": 0, "positive_fraction_nonzero": 0.5, "mean": 0.0, "median": 0.0}
    cut["final_positive_mean_harvest_learned_bias"] = 0.0
    record = {
        "seed": 1, "arms": {"mutation-intact": base_arm, "mutation-write-cut": cut},
        "subject_path_uses_scalar_reward": False, "subject_path_uses_attribution_selector": False,
        "subject_path_uses_a7_or_causal_resolver": False, "subject_path_uses_candidate_credit_field": False,
        "subject_path_uses_bespoke_write": False, "founder_value_gate_is_staged": False,
        "ordinary_birth_mutation_is_only_nonzero_value_source": True, "action_trajectory_fingerprint": "x",
    }
    target = {"qualification": {
        "minimum_neutral_parent_mutants": 16, "minimum_each_sign": 5, "minimum_final_positive_alive": 8,
        "maximum_final_negative_alive": 2, "minimum_final_positive_fraction_nonzero": 0.85,
        "minimum_positive_fraction_enrichment": 0.20, "minimum_enrichment_gap_over_write_cut": 0.20,
        "minimum_positive_mean_harvest_learned_bias": 0.5, "write_cut_learned_bias_abs_max": 1e-12,
        "required_qualified_sources": 1,
    }}
    out = assess({"records": [record]}, target)
    assert out["status"] == "QUALIFIED-DE-NOVO-STATIC-VALUE-SELECTION"
