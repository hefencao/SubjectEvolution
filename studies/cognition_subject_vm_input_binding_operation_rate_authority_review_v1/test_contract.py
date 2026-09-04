from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
_SPEC = importlib.util.spec_from_file_location("v0562_review", ROOT / "review.py")
assert _SPEC is not None and _SPEC.loader is not None
_MOD = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = _MOD
_SPEC.loader.exec_module(_MOD)
build_review = _MOD.build_review


def test_review_is_deterministic_zero_simulation_and_no_fresh_family() -> None:
    a = build_review(); b = build_review()
    assert a == b
    assert a["simulation_runs"] == a["simulation_step_calls"] == a["fresh_scientific_runs"] == 0
    assert a["future_seed_family_selected"] is False


def test_generic_rate_authority_and_owner_incidence_are_exact() -> None:
    r = build_review()
    assert all(r["authority_facts"].values())
    assert r["decision"]["presence_field_probability_authorized_for_profile_preflight"] == 0.65
    assert r["decision"]["standing_owner_probability"] == 0.75
    assert r["decision"]["ecological_owner_probability"] == 0.01


def test_production_composition_changes_only_schema_and_presence_field() -> None:
    r = build_review()
    expected = {
        "topology_evolution.node_input_address_mutation_schema",
        "topology_evolution.node_input_presence_probability",
    }
    for profile in ("standing", "ecological"):
        p = r["production_profile_candidates"][profile]
        assert p["valid"] is True
        assert set(p["config_diff_from_current_production"]) == expected
        assert p["nglk"]["enabled"] is True
        assert p["legacy_disable_probability"] == 0.0


def test_combined_mass_boundary_is_explicit_not_hidden_as_old_intensity() -> None:
    r = build_review()["combined_operation_mass_boundary"]
    assert r["at_least_one_operation_gate_upper_bound"] == 0.8775000000000001
    assert r["preserves_historical_single_input_field_total_incidence"] is False
    assert r["realized_changes_per_host_birth_max"] == 1


def test_review_only_authorizes_nonfresh_profile_preflight() -> None:
    d = build_review()["decision"]
    assert d["production_rate_profile_authority_identified"] is True
    assert d["fresh_supply_authorized"] is False
    assert d["selection_qualification"] is False
    assert d["V7_authorized"] is False
    assert d["next_p0"] == "PREFLIGHT_GENERIC_SUBJECT_VM_INPUT_BINDING_PRESENCE_ADDRESS_PRODUCTION_PROFILE_COMPOSITION"
