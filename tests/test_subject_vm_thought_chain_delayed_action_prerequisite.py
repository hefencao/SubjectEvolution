from __future__ import annotations

import json
from pathlib import Path

from se.experiments.subject_vm_short_paired_study import _canonical_sha256

ROOT = Path(__file__).resolve().parents[1]


def _load(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def test_p2_formal_fixture_qualifies_all_hidden_delays() -> None:
    value = _load("tests/fixtures/subject_vm_thought_chain_delayed_action_prerequisite_v1.json")
    assert value["passed"] is True
    assert value["status"] == (
        "qualified-multi-step-delayed-thought-chain-to-policy-action-prerequisite"
    )
    assert value["hidden_tick_panel"] == [4, 6, 8]
    assert value["subject_decisions_per_arm"] == 288
    action = value["action_mediation"]
    assert action["intact_cue_consistent_actions"] == 288
    assert action["shuffled_cue_consistent_actions"] == 88
    assert action["zero_cue_consistent_actions"] == 54
    assert action["multi_step_delayed_action_qualified"] is True
    continuity = value["continuity_contract"]
    assert all(continuity.values())
    controls = value["control_integrity"]
    assert controls["intact_shuffle_zero_cost_exact"] is True
    assert controls["cut_zero_no_thought_policy_distribution_exact"] is True
    assert controls["no_thought_zero_cost_exact"] is True
    assert controls["ordinary_memory_and_node_state_bypass_ablated"] is True
    assert value["long_horizon_effectiveness_authorized"] is False


def test_p2_decision_is_canonical_and_does_not_claim_environment() -> None:
    decision = _load(
        "protocols/decisions/subject_vm_thought_chain_delayed_action_prerequisite_v1.json"
    )
    unsigned = dict(decision)
    recorded = unsigned.pop("decision_sha256")
    assert recorded == _canonical_sha256(unsigned)
    assert decision["multi_step_delayed_action_qualified"] is True
    assert decision["temporal_contingency_environment_qualified"] is False
    assert decision["long_horizon_effectiveness_authorized"] is False
