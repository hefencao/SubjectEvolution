from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path

import numpy as np
import pytest

from se.experiments import subject_vm_thought_event_sg11r1_historical_eligibility as experiment
from se.subject_vm import SubjectVMHistoricalEligibilityLedger

ROOT = Path(__file__).resolve().parents[1]


def test_runtime_history_not_event_id_parity_selects_stable_target() -> None:
    even = experiment._capture(target_id=101, event_id=9100)
    odd = experiment._capture(target_id=101, event_id=9101)
    assert even["target"]["target_id"] == odd["target"]["target_id"] == 101
    assert even["target"]["stable_signature"] == odd["target"]["stable_signature"]
    other = experiment._capture(target_id=102, event_id=9300)
    assert other["target"]["target_id"] == 102


def test_node_slot_permutation_changes_index_not_stable_target_identity() -> None:
    canonical = experiment._capture(target_id=101, event_id=9200, node_order=(101, 102))
    permuted = experiment._capture(target_id=101, event_id=9201, node_order=(102, 101))
    assert canonical["target"]["target_id"] == permuted["target"]["target_id"] == 101
    assert canonical["target"]["target_index"] == 0
    assert permuted["target"]["target_index"] == 1
    assert canonical["target"]["eligibility_value"] == pytest.approx(0.5)
    assert permuted["target"]["eligibility_value"] == pytest.approx(0.5)
    assert canonical["target"]["eligibility_age"] == permuted["target"]["eligibility_age"] == 1


def test_prior_eligibility_cut_returns_none_without_fallback() -> None:
    cut = experiment._capture(target_id=101, event_id=9401, prime=False)
    assert cut["target"] is None
    assert all(int(v) == 0 for v in cut["snapshot_target_ids"])


def test_ledger_rejects_event_id_rebinding() -> None:
    runtime = experiment._runtime((101, 102))
    inputs = np.zeros((1, 16), dtype=np.float32)
    inputs[0, 0] = 1.0
    runtime.activate(rows=np.asarray([0], dtype=np.int32), input_values=inputs, tick=0, output_width=8)
    runtime.discard_pending_thought_tokens()
    result = runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=1,
        output_width=8,
    )
    ledger = SubjectVMHistoricalEligibilityLedger()
    ledger.capture(event_id=9500, activation=result)
    with pytest.raises(ValueError, match="already bound"):
        ledger.capture(event_id=9500, activation=result)


def test_experiment_cannot_inject_eligibility_or_bypass_runtime_snapshot() -> None:
    source = inspect.getsource(experiment)
    assert "node_eligibility_value" not in source
    assert "node_eligibility_age" not in source
    assert "snapshot_pre_activation_target_candidates" not in source
    audit = experiment.audit_payload()["candidate_space_task_difficulty_shortcut_audit"]
    assert audit["storage_eligibility_injected_by_experiment"] is False
    assert audit["direct_snapshot_helper_called_by_experiment"] is False
    assert audit["family_proposal_supplied"] is False


def test_sg11r1_smoke_and_claim_boundary(tmp_path: Path) -> None:
    report = experiment.run_smoke(output=tmp_path / "r1")
    assert report["event_id_recoding"]["preserved"] is True
    assert report["node_slot_permutation"]["stable_target_preserved"] is True
    assert report["prior_eligibility_cut"]["resolved_none"] is True
    assert report["prior_eligibility_cut"]["fallback_used"] is False
    auth = report["authorization"]
    assert auth["runtime_derived_historical_eligibility_provenance"] is True
    assert auth["historical_family_proposal_provenance"] is False
    assert auth["selected_credit_binding"] is False
    assert auth["behavioral_learning"] is False


def test_sg11r1_decision_identity_is_canonical() -> None:
    path = ROOT / "protocols/decisions/subject_vm_thought_event_sg11r1_historical_eligibility_provenance_v1.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    recorded = payload.pop("decision_sha256")
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    assert hashlib.sha256(encoded).hexdigest() == recorded
