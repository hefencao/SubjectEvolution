from __future__ import annotations
import json
from pathlib import Path
from preflight import STUDY, build_preflight

REPORT = build_preflight()
PERSISTED = json.loads((STUDY / "preflight.json").read_text()) if (STUDY / "preflight.json").exists() else None


def test_config_surface_is_current_and_isolated():
    c = REPORT["config_contract"]
    assert c["input_width"] == 462 and c["trace_width"] == 24
    assert c["full_config_diff_count"] == 35 and c["outside_subject_vm_diff_count"] == 0
    assert c["standing_owner_probability"] == 0.75 and c["ecological_owner_probability"] == 0.01
    assert c["topology_physical_cost_enabled"] and c["nglk_enabled"]


def test_bearing_observer_compatibility_is_study_local():
    o = REPORT["observer_contract"]
    assert o["present_target_exact_old_cut_parity"]
    assert o["historical_none_target_failure_reproduced"]
    assert o["repaired_none_target_succeeds"] and o["repaired_none_target_changed_record_target_zero"]
    assert not o["production_mediator_modified"]


def test_standing_to_world_pipeline_is_exact_and_observer_neutral():
    w = REPORT["world_pipeline"]
    assert w["standing"]["generations"] == 3 and w["standing"]["dynamic_state_zero_after_copy"]
    assert w["paired_prestate_exact"] and w["paired_world_state_exact_every_step"]
    assert all(int(v) == 0 for v in w["recorder_alignment"].values())


def test_result_blind_snapshot_roundtrip_and_sidecar_are_neutral():
    w = REPORT["world_pipeline"]
    assert 0 < w["selected_endpoint_count"] <= 24
    assert w["snapshot_byte_exact_repeat"] and w["snapshot_roundtrip_exact"]
    assert w["basis_invariant_carrier_shape"] == [4, 192]
    assert w["offline_sidecar_world_state_exact"]


def test_mechanical_sidecar_result_is_not_a_gate_or_fresh_evidence():
    assert REPORT["fresh_scientific_runs"] == 0 and REPORT["fresh_scientific_world_steps"] == 0
    assert REPORT["functional_result_used_as_gate"] is False
    assert REPORT["future_fresh_family_selected"] is False
    assert REPORT["selection_qualification"] is False and REPORT["V7_authorized"] is False


def test_preflight_identity_rebuild_matches_persisted_report():
    assert PERSISTED is not None
    assert REPORT["canonical_sha256"] == PERSISTED["canonical_sha256"]
