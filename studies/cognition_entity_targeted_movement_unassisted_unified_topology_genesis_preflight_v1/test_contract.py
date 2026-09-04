from __future__ import annotations

import json
from pathlib import Path

import preflight as P


def test_unassisted_profile_is_current_unified_and_nlgk_off() -> None:
    a = P.profile_audit()
    assert a["current_unified_input_width"] == 462
    assert a["trace_width"] == 24
    assert a["standing_full_config_diff_count"] == a["ecological_full_config_diff_count"] == 34
    assert a["outside_subject_vm_diff_count"] == 0
    assert a["node_expression_probability"] == a["node_input_probability"] == 0.65
    assert a["node_trace_probability"] == a["node_output_probability"] == 0.65
    assert a["edge_expression_probability"] == a["edge_routing_probability"] == 0.65
    assert a["node_period_probability"] == a["node_bias_probability"] == a["node_retention_probability"] == 0.0
    assert a["nglk_enabled"] is False
    assert a["feedback_ingress_evolution_enabled"] is False
    assert a["feedback_plasticity_evolution_enabled"] is False
    assert a["interaction_event_reception_enabled"] is False


def test_zero_control_stays_exact_empty() -> None:
    r = P.run_arm(P.MECHANICAL_SEEDS[0], mutate=False)
    assert r["founder_empty_exact"] is True
    assert r["arm_qualified"] is True
    assert r["final_metrics"]["subjects_with_nodes"] == 0
    assert r["final_metrics"]["subjects_with_edges"] == 0
    assert r["topology_accounting"]["mutated_births"] == 0


def test_variation_grows_current_unified_graph_without_scaffold() -> None:
    r = P.run_arm(P.MECHANICAL_SEEDS[0], mutate=True)
    assert r["founder_empty_exact"] is True
    assert r["arm_qualified"] is True
    assert r["final_metrics"]["subjects_with_nodes"] > 0
    assert r["final_metrics"]["subjects_with_generic_input"] > 0
    assert r["final_metrics"]["subjects_with_trace_projection"] > 0
    assert r["final_metrics"]["subjects_with_action_output"] > 0
    assert r["direct_structural_inheritance_exact"] is True
    assert r["clone_exact"] is True and r["checkpoint_exact"] is True


def test_frozen_report_is_self_consistent() -> None:
    path = Path(__file__).with_name("preflight.json")
    if not path.exists():
        return
    d = json.loads(path.read_text())
    unsigned = {k: v for k, v in d.items() if k != "canonical_sha256"}
    assert d["canonical_sha256"] == P.canonical_sha256(unsigned)
    assert d["all_seeds_qualified"] is True
    assert d["all_registered_genesis_mutation_families_exercised"] is True
    assert d["simulation_runs"] == d["simulation_step_calls"] == d["fresh_scientific_runs"] == 0
    assert d["future_seed_family_selected"] is False
    assert d["fixed_or_random_scaffold_used"] is False
    assert d["nglk_enabled"] is False
    assert d["descriptive_address_projection"]["used_for_qualification"] is False
