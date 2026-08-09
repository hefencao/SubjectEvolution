from __future__ import annotations

import copy
import hashlib
import inspect
import json
from pathlib import Path

import numpy as np

from se.experiments import subject_vm_thought_event_sg11r4_runtime_history_credit as experiment
from se.subject_vm.attribution_scoring import (
    RUNTIME_HISTORY_CREDIT_SCORER_SCHEMA,
    score_runtime_historical_attribution_candidates,
)

ROOT = Path(__file__).resolve().parents[1]


def test_r4_label_free_runtime_history_scorer_passes_frozen_invariance_controls() -> None:
    report = experiment.run_smoke()
    checks = report["checks"]
    assert checks["evaluation_episode_count"] == 5
    assert checks["all_intact_select_ground_truth_causal"] is True
    assert checks["causal_position_covers_all_five_slots"] is True
    assert checks["all_candidates_nonempty"] is True
    assert checks["all_evaluation_candidate_sets_have_real_chain_links"] is True
    assert checks["candidate_permutation_invariant"] is True
    assert checks["token_orthogonal_recoding_invariant"] is True
    assert checks["fact_orthogonal_recoding_invariant"] is True
    assert checks["event_id_affine_recoding_invariant"] is True
    assert checks["causal_cut_returns_none"] is True
    assert checks["noncausal_cut_preserves_causal_selection"] is True
    assert checks["minimum_pairwise_token_cosine"] > 0.85
    assert checks["training_role_consequence_correlations"] == [1.0, 0.75, 0.5, 0.25, 0.0]
    assert report["authorization"]["runtime_history_label_free_scoring_substrate"] is True
    assert report["authorization"]["difficult_nonlinear_attribution"] is False
    assert report["authorization"]["general_causal_attribution"] is False
    assert report["authorization"]["automatic_runtime_credit_owner"] is False
    assert report["authorization"]["sg11c_live_write_requalification"] is False


def test_r4_scorer_surface_has_no_candidate_role_or_position_argument() -> None:
    signature = inspect.signature(score_runtime_historical_attribution_candidates)
    assert "candidate_names" not in signature.parameters
    assert "candidate_roles" not in signature.parameters
    assert "causal_index" not in signature.parameters
    assert "candidate_order" not in signature.parameters
    audit = experiment.audit_payload()
    assert audit["experiment_supplied_candidate_names_to_scorer"] is False
    assert audit["experiment_supplied_candidate_roles_to_scorer"] is False
    assert audit["candidate_position_rotates_across_episodes"] is True
    scorer_audit = experiment.scorer_audit_payload()
    assert scorer_audit["candidate_membership_revalidated_against_committed_trace"] is True
    assert scorer_audit["candidate_token_revalidated_against_committed_trace"] is True
    assert audit["parent_dag_used_by_scorer"] is False
    assert audit["linear_classifier_family_can_solve_task"] is True
    assert audit["task_difficulty_claim_authorized"] is False


def test_r4_training_uses_prior_committed_history_not_current_outcome_self_evidence() -> None:
    directions = experiment._role_directions()
    runtime = experiment._configure_runtime()
    first_evaluation = None
    for episode in range(experiment.TRAINING_EPISODES + 1):
        batch, outcome_id, event_role = experiment._run_episode(
            runtime, episode=episode, directions=directions
        )
        if episode == experiment.TRAINING_EPISODES:
            first_evaluation = (batch, outcome_id, event_role)
    assert first_evaluation is not None
    batch, outcome_id, event_role = first_evaluation
    result = experiment._score(
        runtime.trace_storage,
        batch,
        outcome_id,
        training_before_tick=experiment.TRAINING_EPISODES * 6 + 1,
    )
    causal_id = next(event_id for event_id, role in event_role.items() if role == 0)
    assert result.schema == RUNTIME_HISTORY_CREDIT_SCORER_SCHEMA
    assert result.training_outcome_count == 16
    assert result.training_candidate_pair_count == 80
    assert result.selected_event_id == causal_id
    assert result.live_write_authorized is False
    assert result.candidate_event_ids.flags.writeable is False
    assert result.candidate_scores.flags.writeable is False


def test_r4_zero_query_consequence_and_insufficient_training_reject_without_fallback() -> None:
    directions = experiment._role_directions()
    runtime = experiment._configure_runtime()
    batch, outcome_id, _ = experiment._run_episode(runtime, episode=0, directions=directions)
    insufficient = score_runtime_historical_attribution_candidates(
        runtime.trace_storage,
        batch,
        consequence_event_id=outcome_id,
        min_delay_ticks=1,
        max_delay_ticks=5,
        min_training_outcomes=2,
    )
    assert insufficient.selected is False
    assert insufficient.reason == "insufficient-training-outcomes"

    # Recode the query fact to exact zero in a copied trace. The scorer must
    # reject the request rather than infer a candidate from event identity.
    trace = copy.deepcopy(runtime.trace_storage)
    slot = int(np.flatnonzero(trace.event_valid[0] & (trace.event_id[0] == np.uint64(outcome_id)))[0])
    trace.objective_delta[0, slot] = 0.0
    zero = score_runtime_historical_attribution_candidates(
        trace,
        batch,
        consequence_event_id=outcome_id,
        min_delay_ticks=1,
        max_delay_ticks=5,
        min_training_outcomes=2,
    )
    assert zero.requested is False
    assert zero.selected is False
    assert zero.reason == "zero-query-consequence"


def test_r4_rejects_helper_fabricated_candidate_identity_or_content() -> None:
    directions = experiment._role_directions()
    runtime = experiment._configure_runtime()
    for episode in range(experiment.TRAINING_EPISODES + 1):
        batch, outcome_id, _ = experiment._run_episode(
            runtime, episode=episode, directions=directions
        )
    fabricated_id = experiment._reindex_batch(
        batch, np.arange(batch.candidate_count)
    )
    fabricated_id.event_ids[0] += np.uint64(99_000_000)
    with np.testing.assert_raises_regex(ValueError, "identity must resolve exactly once"):
        experiment._score(
            runtime.trace_storage,
            fabricated_id,
            outcome_id,
            training_before_tick=experiment.TRAINING_EPISODES * 6 + 1,
        )

    fabricated_token = experiment._reindex_batch(
        batch, np.arange(batch.candidate_count)
    )
    fabricated_token.tokens[0, 0] += np.float32(0.5)
    with np.testing.assert_raises_regex(ValueError, "token must match committed trace"):
        experiment._score(
            runtime.trace_storage,
            fabricated_token,
            outcome_id,
            training_before_tick=experiment.TRAINING_EPISODES * 6 + 1,
        )


def test_r4_decision_identity_is_canonical() -> None:
    path = ROOT / "protocols/decisions/subject_vm_thought_event_sg11r4_runtime_history_credit_v1.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    recorded = payload.pop("decision_sha256")
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    assert hashlib.sha256(encoded).hexdigest() == recorded
