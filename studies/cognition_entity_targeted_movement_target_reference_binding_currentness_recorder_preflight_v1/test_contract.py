from __future__ import annotations
import json
from pathlib import Path

STUDY = Path(__file__).resolve().parent


def report():
    return json.loads((STUDY / "preflight.json").read_text())


def test_pass_and_no_fresh_science():
    x = report()
    assert x["status"] == "PASS"
    assert x["mechanical_seed"] == 5430001
    assert x["mechanical_seed_is_421_panel_seed"] is False
    assert x["fresh_scientific_runs"] == x["fresh_scientific_world_steps"] == 0
    assert x["frozen_421_source_rerun"] is False
    assert x["shared_runtime_or_config_change"] is False
    assert x["future_seed_family_selected"] is False


def test_synthetic_reference_categories_are_separate():
    x = report()["synthetic_contract"]
    assert x["current_external"]["selected_reference_current"] is True
    assert x["retained_external"]["selected_reference_retained_only"] is True
    assert x["retained_external"]["selected_reference_age"] == 2
    assert x["empty_selected"]["entity_token_single"] is True
    assert x["empty_selected"]["selected_slot_present"] is False
    assert x["self_selected"]["selected_slot_self"] is True
    assert x["zero"]["entity_token_zero"] is True
    assert x["multi"]["entity_token_multi"] is True


def test_real_wrapper_is_exact_neutral():
    x = report()["integration"]
    assert x["checkpoint_prestate_exact"] and x["two_step_state_exact"]
    assert x["same_frozen_bearing_cut_both_branches"]
    assert x["mechanical_simulation_instances"] == 3
    assert x["mechanical_world_step_calls"] == 4
    assert len(x["step_reports"]) == 2
    assert all(
        r["intent_exact"] and r["resolution_exact"] and r["candidate_exact"]
        and r["operation_exact"] and r["bearing_cut_audit_exact"]
        for r in x["step_reports"]
    )


def test_real_identity_alignment_has_no_gaps():
    p = report()["integration"]["recorder_payload"]
    assert p["record_count"] > 0
    assert p["bind_calls"] > 0 and p["derive_calls"] > 0 and p["movement_calls"] > 0
    assert p["duplicate_bind_keys"] == 0
    assert p["derive_without_bind"] == 0
    assert p["movement_without_candidate"] == 0


def test_claim_boundary():
    c = report()["claim_boundary"]
    assert "does not measure fresh natural supply" in c
    assert "rerun 421" in c
    assert "Selection/V7" in c
