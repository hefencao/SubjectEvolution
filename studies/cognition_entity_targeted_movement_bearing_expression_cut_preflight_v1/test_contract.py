from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
REPORT = STUDY / "preflight.json"


def _run():
    subprocess.run([sys.executable, str(STUDY / "run_preflight.py")], cwd=PROJECT, check=True, capture_output=True, text=True)
    return json.loads(REPORT.read_text(encoding="utf-8"))


def test_preflight_is_mechanical_nonfresh_and_not_science():
    r = _run(); b = r["execution_boundary"]
    assert r["status"] == "PASS"
    assert r["mechanical_seed_is_future_panel_seed"] is False
    assert b["fresh_scientific_runs"] == 0 and b["fresh_scientific_world_steps"] == 0
    assert b["scientific_assessment_performed"] is False and b["fresh_panel_authorized"] is False
    assert b["shared_runtime_change"] is False and b["shared_config_change"] is False


def test_pure_cut_delegates_production_and_preserves_plan_resolution_invalid_target():
    p = _run()["pure_cut_contract"]
    assert p["valid_plan_exact"] and p["valid_resolution_exact"]
    assert p["production_direction"] == [1.0, 0.0]
    assert p["control_direction"] == [0.0, 1.0]
    assert p["valid_cut_audit"]["would_be_applied_rows"] == 1
    assert p["valid_cut_audit"]["restored_direction_rows"] == 1
    assert p["invalid_plan_exact"] and p["invalid_resolution_exact"]
    assert p["invalid_failure_reason"] == "INVALID_TARGET"
    assert p["invalid_cut_audit"]["restored_direction_rows"] == 0


def test_common_prehistory_is_same_enabled_and_semantically_exact():
    c = _run()["common_prehistory_contract"]
    assert c["same_enabled_config"] is True
    assert c["checkpoint_tick"] == 0
    assert c["branch_prestate_semantic_exact"] and c["restored_source_semantic_exact"]
    assert c["mechanical_simulation_instances"] == 3 and c["mechanical_world_step_calls"] == 2


def test_treatment_and_control_express_only_different_bearing():
    c = _run()["common_prehistory_contract"]
    assert c["ordinary_direction"] == [0.0, 1.0]
    assert c["target_bearing"] == [1.0, 0.0]
    assert c["treatment_last_intent_direction"] == [1.0, 0.0]
    assert c["control_last_intent_direction"] == [0.0, 1.0]
    assert c["treatment_world_displacement"][0] > 0 and abs(c["treatment_world_displacement"][1]) < 1e-6
    assert c["control_world_displacement"][1] > 0 and abs(c["control_world_displacement"][0]) < 1e-6
    assert c["control_cut_audit"]["steering_changed_rows"] == 1


def test_noncut_intent_resolution_entity_state_and_cost_are_exact():
    c = _run()["common_prehistory_contract"]
    assert c["resolutions_semantic_exact"]
    assert c["non_direction_intents_semantic_exact"]
    assert c["entity_noncut_state_exact"] and c["entity_noncut_failures"] == []
    assert c["energy_debit_exact"]
    assert c["ordinary_paid_movement_cost"] > 0
    assert c["treatment_would_be_accounting"] == c["control_would_be_accounting"] == {"requested": 1, "applied": 1, "invalid": 0}


def test_observer_identity_surface_is_non_oracular():
    r = _run(); o = r["observer_contract"]; s = r["common_prehistory_contract"]["observer_snapshot"]
    assert o["target_or_anchor_reads_structural_class"] is False
    assert o["target_or_anchor_reads_genotype_lineage_fitness"] is False
    assert o["candidate_route_action_target_current_detection_observable"]
    assert o["joint_parent_entity_ids_observable_from_last_birth_allocation"]
    assert s["candidate_route"] and s["same_tick_current_observed"] and s["resolution_success"]
    assert s["target_entity_id"] == r["common_prehistory_contract"]["target_entity_id"]


def test_next_is_preregistration_not_panel_execution():
    r = _run()
    assert r["next_p0"] == "PREREGISTER_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_COMMON_PREHISTORY_CAUSAL_PANEL"
    assert r["execution_boundary"]["selection_qualification"] is False
    assert r["execution_boundary"]["V7_authorized"] is False
