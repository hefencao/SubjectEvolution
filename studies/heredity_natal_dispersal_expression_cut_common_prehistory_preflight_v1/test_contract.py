from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

from run_preflight import PROJECT, STUDY, build_report

REPORT = STUDY / "report.json"


def _canonical(payload: dict) -> str:
    body = dict(payload)
    body.pop("canonical_sha256", None)
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def test_report_rebuild_is_exact_and_zero_science() -> None:
    stored = json.loads(REPORT.read_text(encoding="utf-8"))
    rebuilt = build_report()
    assert rebuilt == stored
    assert stored["canonical_sha256"] == _canonical(stored)
    assert stored["execution_boundary"]["fresh_scientific_runs"] == 0
    assert stored["execution_boundary"]["fresh_scientific_step_calls"] == 0
    assert stored["execution_boundary"]["simulation_world_steps"] == 0


def test_source_contract_is_current() -> None:
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    for item in report["source_contract"]:
        path = PROJECT / item["path"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"]


def test_cut_boundary_is_exact_and_rng_silent() -> None:
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    birth = report["birth_semantics"]
    heredity = report["heredity_semantics"]
    downstream = report["downstream_semantics"]
    assert birth["cut_calls"] == 1 and birth["cut_rows"] == 1
    assert birth["phase72_direction_rng_calls_under_cut"] == 0
    assert birth["control_base_phase70_x_byte_exact"] is True
    assert birth["control_base_phase70_y_byte_exact"] is True
    assert birth["control_newborn_endowment_byte_exact"] is True
    assert birth["production_settlement_x_byte_exact"] is True
    assert birth["production_settlement_y_byte_exact"] is True
    assert birth["production_settlement_energy_byte_exact"] is True
    assert birth["production_realized_distance"] > 0.0
    assert birth["production_energy_debit"] > 0.0
    assert heredity["genotype_all_rows_exact_between_arms"] is True
    assert heredity["tail_post_mutation_exact_between_arms"] is True
    assert heredity["noncut_entity_state_exact"] is True
    assert downstream["parent_energy_fertility_settlement_exact"] is True
    assert downstream["ancestry_event_exact"] is True
    assert downstream["genetic_parent_count"] == 2
    assert downstream["post_settlement_noncut_entity_state_exact"] is True


def test_checkpoint_and_anchor_are_hidden_state_free() -> None:
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    checkpoint = report["checkpoint"]
    anchor = report["prospective_anchor"]
    assert checkpoint["duplicate_state_sha256_exact"] is True
    assert checkpoint["duplicate_restore_semantic_exact"] is True
    assert checkpoint["entity_semantic_leaf_count"] == 46
    assert anchor["inputs"] == ["BirthAllocationPlan.size", "BirthRequestPlan.tick"]
    for key in ("tail_magnitude_used", "structural_class_used", "lineage_used", "ancestry_used", "fitness_or_future_outcome_used"):
        assert anchor[key] is False


def test_study_has_no_simulation_or_world_step_execution() -> None:
    for name in ("cut.py", "run_preflight.py"):
        tree = ast.parse((STUDY / name).read_text(encoding="utf-8"))
        calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
        assert all(not (isinstance(call.func, ast.Name) and call.func.id == "Simulation") for call in calls)
        assert all(not (isinstance(call.func, ast.Attribute) and call.func.attr == "step") for call in calls)
