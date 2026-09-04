from __future__ import annotations

import importlib.util
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location("v0560_review", Path(__file__).with_name("review.py"))
assert _SPEC is not None and _SPEC.loader is not None
_MOD = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MOD)
build_review = _MOD.build_review


def test_review_is_deterministic_zero_simulation() -> None:
    a = build_review(); b = build_review()
    assert a == b
    assert a["simulation_runs"] == a["simulation_step_calls"] == a["fresh_scientific_runs"] == 0


def test_new_schema_preserves_both_existing_modes() -> None:
    c = build_review()["compatibility_contract"]
    assert c["legacy-flat-v1"]["verdict"] == "PRESERVE_EXACT"
    assert c["legacy-flat-v1"]["streams"] == [90, 91, 92, 93]
    assert c["schema-factorized-tree-v1"]["verdict"] == "PRESERVE_V0556_EXPLICIT_Q_COMPATIBILITY"
    assert c["schema-factorized-operations-v1"]["verdict"] == "ADMIT_NEW_DEFAULT_OFF_SCHEMA"
    assert c["schema-factorized-operations-v1"]["disable_probability_must_equal"] == 0.0


def test_random_namespace_is_isolated_without_moving_legacy_or_tree_address_streams() -> None:
    r = build_review()["random_stream_contract"]
    assert r["address_field_gate_stream"] == 90
    assert r["shared_input_host_stream"] == 91
    assert r["legacy_flat_coordinate_stream"] == 92
    assert r["presence_on_gate_initialization_stream"] == 93
    assert r["schema_tree_address_stream_base"] == 700
    assert r["presence_field_gate_stream"] == 800
    assert build_review()["source_facts"]["presence_stream_800_currently_free"] is True


def test_accounting_is_additive_and_costs_only_realized_changes() -> None:
    a = build_review()["accounting_contract"]
    assert a["preserve_aggregate_counter"] == "node_input_mutations"
    assert "node_input_presence_mutations" in a["additive_counters"]
    assert "node_input_address_mutations" in a["additive_counters"]
    assert a["changed_fields_increments_only_on_realized_change"] is True
    assert a["suppressed_or_noop_proposals_do_not_add_mutation_cost"] is True


def test_engineering_is_default_off_and_does_not_select_rates_or_genotype() -> None:
    e = build_review()["engineering_contract"]
    assert e["shared_engineering_authorized"] is True
    assert e["engineering_version"] == "0.283.0"
    assert e["new_fields_default_off"] is True
    assert e["new_genotype_bit"] is False
    assert e["production_rate_selected"] is False
    assert e["shared_implementation_requires_full_validation"] is True
    assert build_review()["decision"]["next_p0"] == "ENGINEER_GENERIC_SUBJECT_VM_INPUT_BINDING_STATE_ADDRESS_MUTATION_FACTORIZATION_DEFAULT_OFF"
