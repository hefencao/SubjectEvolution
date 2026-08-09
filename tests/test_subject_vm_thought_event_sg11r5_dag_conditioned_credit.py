from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path

import numpy as np

from se.experiments import subject_vm_thought_event_sg11r5_dag_conditioned_credit as experiment
from se.subject_vm.attribution_dag_scoring import (
    RUNTIME_DAG_CREDIT_SCORER_SCHEMA,
    score_runtime_dag_historical_attribution_candidates,
)

ROOT = Path(__file__).resolve().parents[1]


def test_r5_dag_signal_beats_frozen_token_linear_baselines_but_cut_gate_fails() -> None:
    report = experiment.run_smoke()
    checks = report["checks"]
    assert checks["evaluation_episode_count"] == 5
    assert checks["dag_top1_correct_count"] == 5
    assert checks["r4_token_linear_top1_correct_count"] == 2
    assert checks["oracle_conditioned_token_linear_top1_correct_count"] == 1
    assert checks["causal_candidate_position_covers_all_five_slots"] is True
    assert checks["all_five_candidates_parent_linked"] is True
    assert checks["candidate_permutation_invariant"] is True
    assert checks["token_orthogonal_recoding_invariant"] is True
    assert checks["fact_orthogonal_recoding_invariant"] is True
    assert checks["event_id_affine_recoding_invariant"] is True
    assert checks["minimum_pairwise_token_cosine"] > 0.90
    assert checks["training_relation_consequence_correlations"] == [1.0, 0.0, 0.0, 0.0, 0.0]
    # Frozen negative result. Do not rescue by changing seed/task/threshold.
    assert checks["causal_candidate_cut_none_count"] == 4
    auth = report["authorization"]
    assert auth["dag_conditioned_read_only_scoring_substrate"] is True
    assert auth["token_only_linear_baseline_insufficient_on_frozen_holdout"] is True
    assert auth["causal_cut_no_fallback_qualified"] is False
    assert auth["r5_gate_qualified"] is False
    assert auth["sg11c_live_write_requalification"] is False


def test_r5_scorer_surface_has_no_role_position_or_reward_argument() -> None:
    signature = inspect.signature(score_runtime_dag_historical_attribution_candidates)
    for forbidden in (
        "candidate_names",
        "candidate_roles",
        "causal_index",
        "candidate_order",
        "reward",
        "value",
    ):
        assert forbidden not in signature.parameters
    audit = experiment.audit_payload()
    assert audit["candidate_role_or_name_supplied_to_scorer"] is False
    assert audit["parent_dag_used_by_r5_scorer"] is True
    assert audit["strong_diagnostic_baseline_gets_ground_truth_training_labels"] is True
    assert audit["nonlinear_token_only_shortcut_ruled_out"] is False


def test_r5_rejects_fabricated_parent_metadata() -> None:
    runtime = experiment._configure_runtime()
    batch = outcome_id = None
    for episode in range(experiment.TRAINING_EPISODES + 1):
        batch, outcome_id, _ = experiment._run_episode(runtime, episode=episode)
    assert batch is not None and outcome_id is not None
    fabricated = experiment._reindex_batch(batch, np.arange(batch.candidate_count))
    fabricated.parent_event_ids[0, 0] += np.uint64(999_999)
    with np.testing.assert_raises_regex(ValueError, "parent IDs must match runtime arena provenance"):
        experiment._dag_score(
            runtime.trace_storage,
            runtime.thought_event_arena,
            fabricated,
            outcome_id,
            training_before_tick=experiment.TRAINING_EPISODES * 7 + 1,
        )


def test_r5_selection_is_read_only_and_live_write_forbidden() -> None:
    runtime = experiment._configure_runtime()
    batch = outcome_id = None
    for episode in range(experiment.TRAINING_EPISODES + 1):
        batch, outcome_id, _ = experiment._run_episode(runtime, episode=episode)
    assert batch is not None and outcome_id is not None
    selection = experiment._dag_score(
        runtime.trace_storage,
        runtime.thought_event_arena,
        batch,
        outcome_id,
        training_before_tick=experiment.TRAINING_EPISODES * 7 + 1,
    )
    assert selection.schema == RUNTIME_DAG_CREDIT_SCORER_SCHEMA
    assert selection.live_write_authorized is False
    assert selection.candidate_event_ids.flags.writeable is False
    assert selection.candidate_scores.flags.writeable is False
    assert selection.candidate_edge_valid.flags.writeable is False


def test_r5_decision_identity_is_canonical() -> None:
    path = ROOT / "protocols/decisions/subject_vm_thought_event_sg11r5_dag_conditioned_credit_v1.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    recorded = payload.pop("decision_sha256")
    encoded = json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode()
    assert hashlib.sha256(encoded).hexdigest() == recorded
