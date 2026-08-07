from __future__ import annotations

import json
from pathlib import Path

from se.experiments.subject_vm_short_paired_study import _canonical_sha256
from se.subject_vm.config import SUBJECT_VM_THOUGHT_EVENT_RECALL_CONTENT_MODES

ROOT = Path(__file__).resolve().parents[1]


def _load(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def test_cross_subject_shuffle_is_an_approved_control_mode() -> None:
    assert "deterministic-cross-subject-shuffle-control" in (
        SUBJECT_VM_THOUGHT_EVENT_RECALL_CONTENT_MODES
    )


def test_action_prerequisite_formal_fixture() -> None:
    value = _load("tests/fixtures/subject_vm_thought_chain_action_prerequisite_v1.json")
    assert value["passed"] is True
    assert value["status"] == (
        "qualified-thought-chain-content-to-policy-action-prerequisite"
    )
    mediation = value["action_mediation"]
    assert mediation["intact_cue_consistent_actions"] == 96
    assert mediation["shuffled_cue_consistent_actions"] == 0
    assert mediation["intact_content_reaches_real_policy_logits"] is True
    assert mediation["cross_subject_shuffle_breaks_own_cue_mapping"] is True
    controls = value["control_integrity"]
    assert controls["intact_shuffle_zero_recall_cost_exact"] is True
    assert controls["cut_zero_no_thought_policy_distribution_exact"] is True
    assert controls["cut_retains_thought_emission_but_removes_recall"] is True
    assert controls["no_thought_has_zero_thought_and_recall_cost"] is True
    assert value["long_horizon_experiment_authorized"] is False


def test_action_prerequisite_decision_is_canonical_and_bounded() -> None:
    decision = _load(
        "protocols/decisions/subject_vm_thought_chain_action_prerequisite_v1.json"
    )
    unsigned = dict(decision)
    recorded = unsigned.pop("decision_sha256")
    assert recorded == _canonical_sha256(unsigned)
    assert decision["action_mediation_qualified"] is True
    assert decision["multi_step_delayed_action_qualified"] is False
    assert decision["temporal_contingency_environment_qualified"] is False
    assert decision["communication_interface_qualified"] is False
    assert decision["long_horizon_effectiveness_authorized"] is False


def test_long_horizon_design_requires_all_five_chain_arms() -> None:
    registry = _load(
        "protocols/targets/subject_vm_thought_chain_long_horizon_effectiveness_v1.json"
    )
    unsigned = dict(registry)
    recorded = unsigned.pop("registry_sha256")
    assert recorded == _canonical_sha256(unsigned)
    assert registry["status"] == "blocked-on-ecological-source-health"
    assert [arm["name"] for arm in registry["chain_arms"]] == [
        "intact-chain",
        "cut-chain",
        "shuffled-chain-equal-cost",
        "zero-content-equal-cost",
        "no-thought-no-cost",
    ]
    gates = registry["prerequisite_gates"]
    assert gates["P1_chain_content_to_policy_action"]["status"] == "qualified"
    assert gates["P2_multi_step_delayed_chain_to_action"]["status"] == "qualified"
    assert gates["P3_temporal_contingency_environment"]["status"] == "qualified-controlled-not-ecologically-integrated"
    assert registry["staged_horizon"]["formal_run_authorized"] is False
    assert registry["temporal_environment_contract"]["single_resource_feedback_forbidden"] is True
    assert registry["communication_extension"]["stage"] == "after-C1-and-primary-ecological-pilot"


def test_epoch_does_not_promote_prerequisite_to_effectiveness() -> None:
    epoch = _load("protocols/epochs/subject_graph_vm_v1.json")
    assert epoch["status"] == (
        "communication-c5r-replicated-c7-target-selection-qualified-c8-preregistration-next"
    )
    contract = epoch["subject_vm_thought_chain_action_prerequisite_contract"]
    assert contract["action_mediation_qualified"] is True
    assert contract["multi_step_delayed_action_qualified"] is False
    assert contract["temporal_contingency_environment_qualified"] is False
    assert contract["communication_interface_qualified"] is False
    assert contract["long_horizon_effectiveness_authorized"] is False
