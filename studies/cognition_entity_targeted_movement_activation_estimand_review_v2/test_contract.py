from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]


def _run() -> dict:
    subprocess.run([sys.executable, str(STUDY / "run_review.py")], cwd=PROJECT, check=True, capture_output=True, text=True)
    return json.loads((STUDY / "review.json").read_text())


def test_review_is_zero_simulation_and_no_science():
    r = _run(); b = r["execution_boundary"]
    assert b["simulation_runs"] == b["simulation_step_calls"] == b["fresh_scientific_runs"] == 0
    assert b["shared_runtime_changes"] == b["parameter_changes"] == 0


def test_activation_is_natural_and_non_oracular():
    r = _run(); s = r["natural_activation_supply"]
    assert s["candidate_action_must_equal_ordinary_sampled_action"] is True
    assert s["hidden_structure_genotype_lineage_fitness_used"] is False
    assert s["known_correct_mate_or_heterotypic_target_used"] is False
    assert s["supply_frequency_known"] is False


def test_existing_observer_surface_is_sufficient_without_shared_runtime_change():
    r = _run(); o = r["observer_surface"]
    assert o["shared_runtime_observer_change_required"] is False
    assert "last_birth_allocation" in o["joint_realization"]


def test_only_bearing_expression_cut_is_admitted():
    r = _run(); decisions = {x["id"]: x["decision"] for x in r["design_matrix"]}
    assert decisions["C_SAME_ENABLED_CONFIG_BEARING_EXPRESSION_CUT"] == "ADMIT_MECHANICAL_PREFLIGHT_ONLY"
    assert decisions["A_TICK0_ENABLED_VS_DISABLED_MEDIATOR"] == "REJECT"
    assert decisions["D_STRUCTURAL_CLASS_OR_MATE_DIRECTED_TARGET_FIXTURE_AS_SCIENCE"] == "REJECT_ORACLE"


def test_cut_preserves_validation_and_only_removes_physical_bearing_expression():
    r = _run(); c = r["bearing_expression_cut_contract"]
    assert c["delegate_to_production_mediator_first"] is True
    assert c["preserve_invalid_target_resolution"] is True
    assert c["target_selection_changed"] is c["action_sampling_changed"] is c["current_detection_changed"] is False
    assert c["rng_calls_added"] == 0
    assert "direction_x/y" in c["cut_only"]


def test_anchor_is_prospective_mechanism_exposure_not_outcome():
    r = _run(); c = r["selected_common_prehistory_contract"]
    assert c["same_enabled_config"] is True
    assert c["anchor_uses_structural_class_or_future_outcome"] is False
    assert "direction differs" in c["anchor"]


def test_next_is_mechanical_preflight_and_selection_stays_hold():
    r = _run()
    assert r["next_p0"] == "PREFLIGHT_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_BEARING_EXPRESSION_CUT_COMMON_PREHISTORY"
    assert r["execution_boundary"]["selection_qualification"] is False
    assert r["execution_boundary"]["V7_authorized"] is False
