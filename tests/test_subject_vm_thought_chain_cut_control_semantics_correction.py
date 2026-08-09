from __future__ import annotations

import hashlib
import json
from pathlib import Path

from se.cfg import load_config
from se.experiments.subject_vm_thought_chain_action_prerequisite import _arm_subject_vm

ROOT = Path(__file__).resolve().parents[1]
CONFIG = "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"


def test_cut_chain_source_uses_identity_recall_then_declared_gate_cut() -> None:
    base = load_config(CONFIG)
    svm = _arm_subject_vm(base, "cut-chain")
    assert svm.thought_event.recall.enabled is True
    assert svm.thought_event.recall.content_mode == "identity"


def test_cut_semantics_correction_is_frozen_and_canonical() -> None:
    decision_path = ROOT / "protocols/decisions/subject_vm_thought_chain_cut_control_semantics_correction_v1.json"
    decision = json.loads(decision_path.read_text(encoding="utf-8"))
    recorded = decision.pop("decision_sha256")
    encoded = json.dumps(decision, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    assert hashlib.sha256(encoded).hexdigest() == recorded
    corrected = json.loads((ROOT / "tests/fixtures/subject_vm_thought_chain_delayed_action_prerequisite_cut_semantics_corrected_v1.json").read_text(encoding="utf-8"))
    assert corrected["passed"] is True
    assert corrected["action_mediation"]["intact_cue_consistent_actions"] == 288
    assert corrected["action_mediation"]["shuffled_cue_consistent_actions"] == 88
    assert corrected["action_mediation"]["zero_cue_consistent_actions"] == 54
    assert corrected["continuity_contract"]["cut_break_exact"] is True
