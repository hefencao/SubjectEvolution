from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
_SPEC = importlib.util.spec_from_file_location("v0563_preflight", ROOT / "preflight.py")
assert _SPEC is not None and _SPEC.loader is not None
_MOD = importlib.util.module_from_spec(_SPEC); sys.modules[_SPEC.name] = _MOD; _SPEC.loader.exec_module(_MOD)
build_preflight = _MOD.build_preflight
REPORT = build_preflight()


def test_preflight_matches_recorded_report_and_is_zero_simulation() -> None:
    import json
    recorded = json.loads((ROOT / "preflight.json").read_text())
    assert REPORT == recorded
    assert REPORT["simulation_runs"] == REPORT["simulation_step_calls"] == REPORT["fresh_scientific_runs"] == 0
    assert REPORT["future_seed_family_selected"] is False
    assert REPORT["mechanical_identity"]["count"] == 4096
    assert REPORT["mechanical_identity"]["run_until_positive"] is False


def test_profile_anchors_and_config_scope_are_exact() -> None:
    r = REPORT
    for name, owner in (("standing", 0.75), ("ecological", 0.01)):
        p = r[name]
        assert p["owner_probability"] == owner
        assert p["address_field_probability"] == p["presence_field_probability"] == 0.65
        assert p["nglk_enabled"] is True
        assert set(p["config_diff_from_current_production"]) == {
            "topology_evolution.node_input_address_mutation_schema",
            "topology_evolution.node_input_presence_probability",
        }


def test_ecological_owner_hits_are_exact_subset_of_standing() -> None:
    p = REPORT["paired_identity"]
    assert p["ecological_owner_hits"] > 0
    assert p["ecological_hits_subset_of_standing"] is True
    assert p["topology_identity_exact_on_ecological_owner_hit_subset"] is True
    assert p["accounting_identity_exact_on_ecological_owner_hit_subset"] is True
    assert p["subset_violations"] == p["topology_mismatches"] == p["accounting_mismatches"] == 0


def test_atomic_accounting_and_cost_contract_hold_for_both_profiles() -> None:
    r = REPORT
    for name in ("standing", "ecological"):
        a = r[name]["aggregate"]
        assert a["max_realized_input_changes_per_birth"] <= 1
        assert a["node_input_mutations"] == a["node_input_presence_mutations"] + a["node_input_address_mutations"]
        assert a["nglk_host_violations"] == 0
        assert a["birth_mutation_cost_units"] >= a["node_input_mutations"]


def test_legacy_and_tree_q_compatibility_surfaces_remain() -> None:
    c = REPORT["compatibility"]
    assert c["legacy_production_base_schema"] == "legacy-flat-v1"
    assert c["legacy_presence_probability"] == 0.0
    assert c["tree_q_mode_still_valid"] is True


def test_preflight_does_not_authorize_fresh_supply_or_selection() -> None:
    r = REPORT
    assert r["fresh_supply_authorized"] is False
    assert r["selection_qualification"] is False
    assert r["V7_authorized"] is False
    assert r["next_p0"] == "REVIEW_GENERIC_SUBJECT_VM_INPUT_BINDING_OPERATION_SOURCE_HEALTH_ESTIMAND_BUDGET"
