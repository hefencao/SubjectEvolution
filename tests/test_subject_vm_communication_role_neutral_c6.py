from __future__ import annotations

import json
from pathlib import Path

from se.analysis.subject_vm_communication_role_neutral_c6 import assess
from se.experiments.subject_vm_communication_role_neutral_c6 import _load_target
from se.experiments.subject_vm_short_paired_study import _canonical_sha256

ROOT = Path(__file__).resolve().parents[1]
C6A_TARGET = ROOT / "protocols/targets/subject_vm_communication_role_neutral_c6_v1.json"
C6B_TARGET = ROOT / "protocols/targets/subject_vm_communication_role_neutral_c6b_v1.json"
C6A_STUDY = ROOT / "tests/fixtures/subject_vm_communication_role_neutral_c6_study_v1.json"
C6B_STUDY = ROOT / "tests/fixtures/subject_vm_communication_role_neutral_c6b_study_v1.json"
C6A_ASSESSMENT = ROOT / "tests/fixtures/subject_vm_communication_role_neutral_c6_v1.json"
C6B_ASSESSMENT = ROOT / "tests/fixtures/subject_vm_communication_role_neutral_c6b_v1.json"


def _decision(name: str):
    path = ROOT / "protocols/decisions" / name
    payload = json.loads(path.read_text())
    unsigned = dict(payload)
    recorded = unsigned.pop("decision_sha256")
    assert recorded == _canonical_sha256(unsigned)
    return payload


def test_c6a_failed_result_is_frozen_and_reassesses_exactly() -> None:
    fixture = json.loads(C6A_ASSESSMENT.read_text())
    replay = assess(C6A_STUDY, C6A_TARGET)
    assert replay == fixture
    assert fixture["passed"] is False
    assert fixture["passed_seed_count"] == 0
    decision = _decision("subject_vm_communication_role_neutral_c6_v1.json")
    assert decision["assessment_sha256"] == fixture["assessment_sha256"]
    assert decision["repair_authorized"]["use_prequalified_c3_carrier_value"] == 2.0
    assert decision["repair_authorized"]["change_receiver_physics"] is False
    assert decision["repair_authorized"]["change_qualification_gates"] is False


def test_c6b_target_is_disjoint_repair_and_keeps_c5r_frozen() -> None:
    c6a = _load_target(C6A_TARGET)
    c6b = _load_target(C6B_TARGET)
    assert c6b["seed_panel"] == [15311, 15312, 15313, 15314, 15315, 15316]
    assert set(c6a["seed_panel"]).isdisjoint(c6b["seed_panel"])
    assert c6b["runtime_contract"]["controlled_carrier_value"] == 2.0
    assert c6b["repair_contract"]["carrier_value_source"] == "already-qualified C3 bounded carrier magnitude"
    assert c6b["repair_contract"]["receiver_physics_changed"] is False
    assert c6b["repair_contract"]["qualification_gates_changed"] is False
    assert c6b["repair_contract"]["failed_c6a_observations_used_for_c6b_pass_fail"] is False
    assert c6b["dependencies"]["c5r_result_required_before_evolved_communication_claim"] is True
    c5r = json.loads((ROOT / "protocols/targets/subject_vm_communication_ecological_c5_replication_v1.json").read_text())
    assert c5r["registry_sha256"] == "75ff4767e493e6b2b2d7eac723ec91bfb0892ae6b8353786b98f07c1b2d5225f"
    assert c5r["formal_result_available"] is False


def test_c6b_assessment_is_frozen_and_target_selection_remains_blocked() -> None:
    fixture = json.loads(C6B_ASSESSMENT.read_text())
    replay = assess(C6B_STUDY, C6B_TARGET)
    assert replay == fixture
    assert fixture["passed"] is True
    assert fixture["passed_seed_count"] == 6
    assert fixture["status"] == "qualified-c6b-role-neutral-direct-runtime-target-selection-blocked"
    ownership = fixture["runtime_ownership_contract"]
    assert ownership["public_designer_semantic_signal_side_effect_removed_in_opt_in_mode"] is True
    assert ownership["direct_carrier_hidden_from_legacy_semantic_policy_summary"] is True
    assert ownership["direct_carrier_available_on_existing_subject_vm_signal_ports"] is True
    assert ownership["target_selection_schema"] == "fixed-first-sampled-partner-v1"
    assert ownership["target_selection_subject_owned"] is False
    assert fixture["evolved_communication_experiment_authorized"] is False
    assert fixture["c5r_still_required"] is True
    decision = _decision("subject_vm_communication_role_neutral_c6b_v1.json")
    assert decision["assessment_sha256"] == fixture["assessment_sha256"]
    assert decision["remaining_blockers"]["receiver_target_selection_subject_owned"] is False


def test_epoch_freezes_c6b_boundary_without_advancing_st0_or_evolved_communication() -> None:
    epoch = json.loads((ROOT / "protocols/epochs/subject_graph_vm_v1.json").read_text())
    status = "communication-c5r-replicated-c7-target-selection-qualified-c8-preregistration-next"
    assert epoch["status"] == status
    assert epoch["current_stage"] == status
    contract = epoch["subject_vm_communication_c6_contract"]
    assert contract["c6b_role_neutral_direct_runtime_qualified"] is True
    assert contract["receiver_target_selection_subject_owned"] is False
    assert contract["c5r_result_available"] is True
    assert contract["c5r_independent_replication_qualified"] is True
    assert contract["c7_target_selection_result_available"] is True
    assert contract["c7_target_selection_subject_owned"] is True
    assert contract["evolved_communication_experiment_authorized"] is False
    assert contract["structured_sensory_ingress_authorized"] is False
    assert contract["gpu_subject_vm_action_path_qualified"] is False
