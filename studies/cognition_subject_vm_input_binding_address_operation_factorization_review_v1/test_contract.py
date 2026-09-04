from __future__ import annotations

import importlib.util
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location("v0558_review", Path(__file__).with_name("review.py"))
assert _SPEC is not None and _SPEC.loader is not None
_MOD = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MOD)
build_review = _MOD.build_review


def test_review_is_deterministic_and_zero_simulation() -> None:
    a = build_review(); b = build_review()
    assert a == b
    assert a["simulation_runs"] == 0
    assert a["simulation_step_calls"] == 0
    assert a["fresh_scientific_runs"] == 0


def test_source_contract_distinguishes_gate_amplitude_from_binding_liveness() -> None:
    facts = build_review()["source_facts"]
    assert facts["zero_gate_is_zero_forward_contribution"] is True
    assert facts["structural_binding_liveness_is_port_based_not_gate_based"] is True
    assert facts["node_input_port_gate_recombine_in_same_whole_node_locus"] is True
    assert facts["physical_cost_counts_nodes_edges_not_input_bindings"] is True


def test_flat_genotype_candidate_is_only_admitted_minimum() -> None:
    review = build_review()
    alternatives = review["alternatives"]
    assert alternatives["flat-port-state-aware-presence-plus-address-operations"]["verdict"] == "ADMIT_TO_MECHANICAL_PREFLIGHT"
    assert alternatives["global-disable-q"]["verdict"].startswith("REJECT")
    assert alternatives["gate-zero-means-binding-absent"]["verdict"].startswith("REJECT")
    assert alternatives["node-expression-is-only-input-presence-owner"]["verdict"].startswith("REJECT")
    assert alternatives["new-factorized-genotype-enable-bit"]["verdict"].startswith("DEFER")


def test_admitted_contract_does_not_select_new_probability_or_authorize_engineering() -> None:
    review = build_review()
    candidate = review["admitted_candidate"]
    assert candidate["parameter_authority"]["global_conditional_disable_q_required"] is False
    assert candidate["parameter_authority"]["new_numeric_presence_rate_selected_now"] is False
    assert candidate["parameter_authority"]["generic_field_gate_anchor_exists"] == 0.65
    assert candidate["new_genotype_bit_required_now"] is False
    assert review["decision"]["shared_engineering_authorized"] is False
    assert review["decision"]["fresh_supply_authorized"] is False
    assert review["decision"]["next_p0"] == "PREFLIGHT_GENERIC_SUBJECT_VM_INPUT_BINDING_STATE_ADDRESS_MUTATION_FACTORIZATION"
