from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path

import numpy as np

from se.experiments import subject_vm_thought_event_sg11r7_correspondence_permutation_null as experiment

ROOT = Path(__file__).resolve().parents[1]


def test_r7_preregister_identity_and_holdout_derivation_are_frozen() -> None:
    path = ROOT / "protocols/decisions/subject_vm_thought_event_sg11r7_correspondence_permutation_null_preregister_v1.json"
    prereg = json.loads(path.read_text(encoding="utf-8"))
    assert prereg["schema"] == experiment.PREREG_SCHEMA
    assert prereg["baseline_main"] == experiment.BASELINE_MAIN
    assert prereg["holdout_seeds"] == list(experiment.HOLDOUT_SEEDS)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == experiment.PREREGISTER_SHA256


def test_r7_null_family_is_exactly_31_unique_derangements() -> None:
    permutations = experiment.NULL_PERMUTATIONS
    identity = np.arange(experiment.TRAINING_EPISODES, dtype=np.int64)
    assert len(permutations) == 31
    assert len({tuple(item.tolist()) for item in permutations}) == 31
    assert all(np.array_equal(np.sort(item), identity) for item in permutations)
    assert all(np.all(item != identity) for item in permutations)


def test_r7_selection_surface_has_no_candidate_role_or_value_input() -> None:
    signature = inspect.signature(experiment._correspondence_null_selection)
    for forbidden in ("roles", "candidate_roles", "causal_index", "reward", "value"):
        assert forbidden not in signature.parameters
    audit = experiment.audit_payload()
    assert audit["candidate_roles_used_to_construct_or_score_null"] is False
    assert audit["query_fact_permuted"] is False
    assert audit["candidate_dag_or_tokens_permuted"] is False
    assert audit["automatic_runtime_owner_built"] is False


def test_r7_frozen_result_remains_negative_without_rescue() -> None:
    report = experiment.run_smoke()
    assert report["preregister_sha256"] == experiment.PREREGISTER_SHA256
    assert report["development"]["intact_top1_correct"] == 0
    assert report["development"]["causal_cut_none"] == 5
    assert report["checks"]["holdout_seed_pass_count"] == 0
    assert report["checks"]["holdout_seed_count"] == 8
    assert report["checks"]["canonical_holdout_invariance_pass"] is True
    assert report["checks"]["all_holdouts_pass"] is False
    assert report["authorization"]["experiment_only_correspondence_null_substrate_qualified"] is False


def test_r7_decision_identity_is_canonical() -> None:
    path = ROOT / "protocols/decisions/subject_vm_thought_event_sg11r7_correspondence_permutation_null_v1.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    recorded = payload.pop("decision_sha256")
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    assert hashlib.sha256(encoded).hexdigest() == recorded
    assert payload["status"] == "BLOCKED-AFTER-R7-CORRESPONDENCE-NULL-OVERCONSERVATIVE"
    assert payload["frozen_results"]["holdout_seed_pass_count"] == "0/8"
