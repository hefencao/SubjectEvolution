from __future__ import annotations

import json
from pathlib import Path

from se.experiments.legacy_feedback_evolution_f0 import assemble, status, verify_target

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "protocols" / "targets" / "legacy_feedback_evolution_f0_v1.json"


def test_f0_target_verifies_qualified_feedback_source() -> None:
    report = verify_target(TARGET)
    assert report["passed"] is True
    assert report["formal_seeds"] == [
        4288819349,
        3908090716,
        4093660330,
        1676404253,
        2131111858,
        359732805,
    ]
    assert report["authorization"]["f0_user_local_run"] is True
    assert report["authorization"]["selection_claim"] is False
    assert report["authorization"]["subject_vm_feedback_migration"] is False


def _write_arm(root: Path, arm: str, *, shuffled: bool, final_tick: int = 1920) -> None:
    path = root / arm
    path.mkdir(parents=True, exist_ok=True)
    summary = {
        "tick": final_tick,
        "alive": 128,
        "births_total": 512,
        "deaths_total": 512,
        "mean_generation": 2.0,
        "max_generation": 5,
        "founder_alive_fraction": 0.1,
        "knowledge_outcome_records_total": 1000,
        "knowledge_working_memory_requested_entities_total": 1000,
        "knowledge_policy_changed_actions_total": 5,
        "knowledge_working_memory_induced_action_changes_total": 7,
        "knowledge_transfer_committed_total": 2,
        "knowledge_feedback_correspondence_ablation_enabled": int(shuffled),
        "knowledge_feedback_correspondence_eligible_rows_total": 1000 if shuffled else 0,
        "knowledge_feedback_correspondence_permuted_rows_total": 1000 if shuffled else 0,
        "knowledge_feedback_correspondence_fixed_points_total": 0,
    }
    (path / "summary.json").write_text(json.dumps(summary), encoding="utf-8")
    termination = {
        "completed_tick": final_tick,
        "terminated_early": False,
    }
    (path / "run_termination.json").write_text(json.dumps(termination), encoding="utf-8")


def test_status_and_assemble_require_all_frozen_pairs(tmp_path: Path) -> None:
    target = json.loads(TARGET.read_text(encoding="utf-8"))
    for seed in target["formal_panel"]["seeds"]:
        run_root = tmp_path / f"seed_{seed}"
        _write_arm(run_root, "baseline", shuffled=False)
        _write_arm(run_root, "intervention", shuffled=True)
    state = status(TARGET, tmp_path)
    assert state["complete_seed_count"] == 6
    assert state["ready_to_assemble"] is True
    report = assemble(TARGET, tmp_path)
    assert report["f0_ready"] is True
    assert report["qualified_seed_count"] == 6
    assert report["authorization"]["f1_common_garden_design"] is True
    assert report["authorization"]["genetic_feedback_selection_claim"] is False


def test_assemble_fails_closed_on_single_seed_or_shuffle_failure(tmp_path: Path) -> None:
    target = json.loads(TARGET.read_text(encoding="utf-8"))
    for seed in target["formal_panel"]["seeds"]:
        run_root = tmp_path / f"seed_{seed}"
        _write_arm(run_root, "baseline", shuffled=False)
        _write_arm(run_root, "intervention", shuffled=True)
    failing = tmp_path / f"seed_{target['formal_panel']['seeds'][0]}" / "intervention" / "summary.json"
    data = json.loads(failing.read_text(encoding="utf-8"))
    data["knowledge_feedback_correspondence_fixed_points_total"] = 1
    failing.write_text(json.dumps(data), encoding="utf-8")
    report = assemble(TARGET, tmp_path)
    assert report["f0_ready"] is False
    assert report["qualified_seed_count"] == 5
    assert report["authorization"]["f1_common_garden_design"] is False
