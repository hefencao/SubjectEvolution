from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path

import numpy as np
import pytest

from se.experiments import subject_vm_thought_event_sg11r2_committed_provenance as experiment
from se.subject_vm import resolve_committed_historical_write_target

ROOT = Path(__file__).resolve().parents[1]


def test_event_id_recoding_and_slot_permutation_preserve_stable_provenance() -> None:
    even = experiment._case(event_id=9100)
    odd = experiment._case(event_id=9101)
    assert even["target"] is not None and odd["target"] is not None
    assert even["target"]["stable_signature"] == odd["target"]["stable_signature"]

    canonical = experiment._case(event_id=9200, node_order=(101, 102))
    permuted = experiment._case(event_id=9201, node_order=(102, 101))
    assert canonical["target"] is not None and permuted["target"] is not None
    assert canonical["target"]["target_index"] == 0
    assert permuted["target"]["target_index"] == 1
    assert canonical["target"]["stable_signature"] == permuted["target"]["stable_signature"]


def test_proposal_is_runtime_derived_and_both_missing_inputs_fail_closed() -> None:
    positive = experiment._case(event_id=9300, energy_delta=3.0)
    negative = experiment._case(event_id=9301, energy_delta=-3.0)
    assert positive["target"] is not None and negative["target"] is not None
    assert positive["target"]["target_id"] == negative["target"]["target_id"] == 101
    assert positive["target"]["family_proposal"] == pytest.approx(1.0)
    assert negative["target"]["family_proposal"] == pytest.approx(-1.0)

    eligibility_cut = experiment._case(event_id=9400, prime_eligibility=False)
    assert eligibility_cut["target"] is None
    assert eligibility_cut["trace_accounting"]["modulation_proposals"] == 1
    assert eligibility_cut["trace_accounting"]["binding_bound_events"] == 0

    proposal_cut = experiment._case(event_id=9500, propose=False)
    assert proposal_cut["target"] is None
    assert proposal_cut["trace_accounting"]["modulation_proposals"] == 0


def test_lookup_is_event_bound_not_latest_slot_bound() -> None:
    case = experiment._case(event_id=9600, append_later_event=True)
    assert case["target"] is not None
    assert case["latest_event_after_append"] == 19600
    assert case["event_id"] == 9600
    assert case["resolved_trace_slot"] == case["target"]["trace_slot"]


def test_missing_event_is_not_replaced_by_latest_event() -> None:
    runtime = experiment._runtime((101, 102))
    assert runtime.trace_storage is not None
    experiment._activate(runtime, tick=0, inputs={0: 1.0})
    experiment._commit(runtime, tick=0, event_id=700, energy_delta=0.0)
    with pytest.raises(KeyError):
        resolve_committed_historical_write_target(
            runtime.trace_storage, event_id=999999, family=0
        )


def test_experiment_does_not_inject_eligibility_binding_or_family_proposal() -> None:
    source = inspect.getsource(experiment)
    assert "node_eligibility_value" not in source
    assert "node_eligibility_age" not in source
    assert "binding_family_proposal" not in source
    assert "binding_target_id" not in source
    assert "snapshot_pre_activation_target_candidates" not in source
    audit = experiment.audit_payload()["candidate_space_task_difficulty_shortcut_audit"]
    assert audit["experiment_direct_eligibility_write"] is False
    assert audit["experiment_direct_binding_metadata_write"] is False
    assert audit["experiment_supplied_family_proposal"] is False
    assert audit["structurally_eligible_target_nodes"] == 2
    assert audit["simultaneously_nonzero_historical_carriers"] == 1
    assert audit["breadth_claim_authorized"] is False


def test_sg11r2_smoke_and_claim_boundary(tmp_path: Path) -> None:
    report = experiment.run_smoke(output=tmp_path / "r2")
    assert report["event_id_recoding"]["preserved"] is True
    assert report["node_slot_permutation"]["preserved"] is True
    assert report["proposal_polarity"]["proposal_sign_flipped"] is True
    assert report["eligibility_cut"]["resolved_none"] is True
    assert report["proposal_cut"]["resolved_none"] is True
    assert report["nonlatest_event_lookup"]["requested_event_preserved"] is True
    auth = report["authorization"]
    assert auth["committed_event_proposal_eligibility_target_provenance"] is True
    assert auth["sg11c_panel_selected_consensus"] is False
    assert auth["historical_causal_attribution"] is False
    assert auth["behavioral_learning"] is False


def test_sg11r2_decision_identity_is_canonical() -> None:
    path = ROOT / "protocols/decisions/subject_vm_thought_event_sg11r2_committed_write_provenance_v1.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    recorded = payload.pop("decision_sha256")
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    assert hashlib.sha256(encoded).hexdigest() == recorded
