from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path

import numpy as np

from se.experiments import subject_vm_thought_event_sg11r6_null_rejection as experiment

ROOT = Path(__file__).resolve().parents[1]


def test_r6_holdout_seed_derivation_matches_frozen_preregister() -> None:
    prereg = json.loads(
        (ROOT / "protocols/decisions/subject_vm_thought_event_sg11r6_null_rejection_preregister_v1.json").read_text(encoding="utf-8")
    )
    assert prereg["schema"] == experiment.PREREG_SCHEMA
    assert prereg["holdout_seeds"] == list(experiment.HOLDOUT_SEEDS)
    raw = (ROOT / "protocols/decisions/subject_vm_thought_event_sg11r6_null_rejection_preregister_v1.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == experiment.PREREGISTER_SHA256


def test_r6_calibration_surface_has_no_ground_truth_role_input() -> None:
    signature = inspect.signature(experiment._calibrated_selection)
    for forbidden in ("roles", "candidate_roles", "causal_index", "reward", "value"):
        assert forbidden not in signature.parameters
    audit = experiment.audit_payload()
    assert audit["candidate_roles_used_to_fit_or_calibrate"] is False
    assert audit["automatic_runtime_owner_built"] is False
    assert audit["single-dominant-candidate_assumption_remains"] is True


def test_r6_frozen_holdout_result_is_not_rewritten() -> None:
    report = experiment.run_smoke()
    assert report["preregister_sha256"] == experiment.PREREGISTER_SHA256
    assert report["checks"]["holdout_seed_count"] == 8
    # Frozen negative result from the first preregistered execution.
    assert report["checks"]["holdout_seed_pass_count"] == 4
    assert report["checks"]["all_holdouts_pass"] is False
    assert report["authorization"]["experiment_only_null_rejection_substrate_qualified"] is False


def test_r6_decision_identity_is_canonical() -> None:
    path = ROOT / "protocols/decisions/subject_vm_thought_event_sg11r6_null_rejection_v1.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    recorded = payload.pop("decision_sha256")
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    assert hashlib.sha256(encoded).hexdigest() == recorded
    assert payload["status"] == "BLOCKED-AFTER-R6-CALIBRATION-NOT-GENERAL"
    assert payload["frozen_results"]["holdout_seed_pass_count"] == "4/8"
