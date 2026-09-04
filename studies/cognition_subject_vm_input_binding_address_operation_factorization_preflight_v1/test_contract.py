from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location("v0559_preflight", Path(__file__).with_name("preflight.py"))
assert _SPEC is not None and _SPEC.loader is not None
_MOD = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = _MOD
_SPEC.loader.exec_module(_MOD)
build_preflight = _MOD.build_preflight


def test_preflight_is_deterministic_zero_simulation_and_shared_neutral() -> None:
    a = build_preflight(); b = build_preflight()
    assert a == b
    assert a["simulation_runs"] == a["simulation_step_calls"] == a["fresh_scientific_runs"] == 0
    assert a["shared_runtime_or_config_change"] is False
    assert a["configured_input_width"] == 462


def test_presence_priority_freezes_both_hit_semantics() -> None:
    c = build_preflight()["cases"]
    assert c["absent_both"]["reason"] == "presence-toggle"
    assert c["absent_both"]["final"]["port"] >= 0
    assert c["absent_both"]["address_suppressed_by_presence"] is True
    assert c["present_both"]["reason"] == "presence-toggle"
    assert c["present_both"]["final"] == {"port": -1, "gate": 0.0}
    assert c["present_both"]["address_suppressed_by_presence"] is True
    assert c["absent_both"]["changed_fields"] == c["present_both"]["changed_fields"] == 1


def test_address_retarget_is_active_only_and_preserves_gate() -> None:
    p = build_preflight(); c = p["cases"]
    assert c["absent_address"]["reason"] == "address-unbound-noop"
    assert c["absent_address"]["changed_fields"] == 0
    assert c["present_address"]["reason"] == "address-retarget"
    assert c["present_address"]["address_realized"] is True
    assert c["present_address"]["final"]["gate"] == c["present_none"]["final"]["gate"]
    assert c["present_address_same"]["reason"] == "address-same-noop"
    assert c["present_address_same"]["changed_fields"] == 0


def test_invalid_states_fail_closed_without_realized_change() -> None:
    c = build_preflight()["cases"]
    for name in ("invalid_absent_gate", "invalid_port"):
        assert c[name]["valid_prestate"] is False
        assert c[name]["changed_fields"] == 0
        assert c[name]["presence_realized"] is False
        assert c[name]["address_realized"] is False


def test_nglk_linked_host_overrides_unlinked_host_without_cross_node_change() -> None:
    f = build_preflight()["nglk_host_fixture"]
    before = f["before"]
    linked = f["linked_after"]
    unlinked = f["unlinked_after"]
    assert f["linked_host"] == 1 and f["unlinked_selected_host"] == 0
    assert linked[0] == before[0] and linked[2] == before[2] and linked[1] != before[1]
    assert unlinked[1] == before[1] and unlinked[2] == before[2] and unlinked[0] != before[0]


def test_preflight_does_not_smuggle_rate_or_genotype_admission() -> None:
    p = build_preflight()
    assert p["legacy_boundary"] == {
        "shared_source_modified": False,
        "legacy_streams_or_schema_executed": False,
        "new_genotype_bit_required": False,
        "production_rate_selected": False,
    }
    assert p["atomic_contract"]["realized_changed_fields_max_per_host"] == 1
    assert p["decision"]["shared_engineering_authorized_now"] is False
    assert p["decision"]["production_rate_selected"] is False
    assert p["decision"]["next_p0"] == "REVIEW_GENERIC_SUBJECT_VM_INPUT_BINDING_STATE_ADDRESS_MUTATION_FACTORIZATION_ENGINEERING_ADMISSION"
