from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DECISIONS = ROOT / "protocols" / "decisions"


def _load(name: str) -> dict:
    return json.loads((DECISIONS / name).read_text(encoding="utf-8"))


def _assert_canonical(name: str) -> None:
    payload = _load(name)
    recorded = payload.pop("decision_sha256")
    encoded = json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode()
    assert hashlib.sha256(encoded).hexdigest() == recorded


def test_sg11r0_revokes_overstated_qualification_without_erasing_mechanism_smokes() -> None:
    b = _load("subject_vm_thought_event_sg11b_historical_credit_selector_v1.json")
    c = _load("subject_vm_thought_event_sg11c_selected_credit_guarded_live_write_v1.json")
    d = _load("subject_vm_thought_event_sg11d_next_episode_behavioral_rewrite_v1.json")
    e0 = _load("subject_vm_thought_event_sg11e0_attribution_action_diversity_v1.json")

    assert b["authorization"]["historical_credit_selection"] is False
    assert b["authorization"]["synthetic_panel_selector_mechanism"] is True
    assert c["authorization"]["selected_event_to_historical_target_binding"] is False
    assert c["authorization"]["guarded_live_write_provenance"] is False
    assert c["authorization"]["guarded_live_write_mechanism_given_supplied_target"] is True
    assert d["authorization"]["selected_credit_to_write_provenance"] is False
    assert d["authorization"]["experiment_actuator_transduction_smoke"] is True
    assert e0["authorization"]["multi_distractor_historical_attribution_substrate"] is False
    assert e0["authorization"]["five_candidate_interface_exercised"] is True
    assert e0["validity_reassessment"]["distractors_sufficiently_similar"] is False


def test_sg11r0_records_candidate_space_task_difficulty_and_shortcuts() -> None:
    review = _load("subject_vm_thought_event_sg11r0_scientific_validity_review_v1.json")
    assert review["result"] == "not supported by current evidence"
    assert review["candidate_space_breadth"]["sg11e0_historical_candidates"] == 5
    assert review["candidate_space_breadth"]["sg11d_behavior_actuators"] == 2
    assert review["candidate_space_breadth"]["breadth_symmetric"] is False
    assert review["distractor_realism"]["causal_score"] == 1.0
    assert review["distractor_realism"]["distractor_scores"] == [0.0, 0.0, 0.0]
    assert review["distractor_realism"]["sufficiently_similar"] is False
    assert "event_identity" in review["shortcut_channels"]
    assert "target_identity" in review["shortcut_channels"]
    assert review["negative_controls"]["true_parent_dag_shuffle"] == "not implemented by SG-11A ledger control"
    assert review["sg11c_provenance_finding"]["event_id_parity_target_mapping"] is True
    assert review["sg11d_owner_finding"]["ordinary_runtime_owner"] is False
    assert review["required_next_step"].startswith("SG-11R1")


def test_sg11r0_decision_identities_are_canonical() -> None:
    for name in (
        "subject_vm_thought_event_sg11r0_scientific_validity_review_v1.json",
        "subject_vm_thought_event_causal_attribution_behavioral_rewrite_design_v1.json",
        "subject_vm_thought_event_sg11a_attribution_episode_substrate_v1.json",
        "subject_vm_thought_event_sg11b_historical_credit_selector_v1.json",
        "subject_vm_thought_event_sg11c_selected_credit_guarded_live_write_v1.json",
        "subject_vm_thought_event_sg11d_next_episode_behavioral_rewrite_v1.json",
        "subject_vm_thought_event_sg11e0_attribution_action_diversity_v1.json",
    ):
        _assert_canonical(name)
