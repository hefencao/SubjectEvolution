"""SG-11R4 runtime-history, label-free credit-scoring substrate smoke.

The panel deliberately remains a mechanism smoke rather than formal causal
qualification. Five simultaneously retained candidates are produced by the same
ordinary Subject Graph readout, their positions rotate across episodes, their
content is highly similar, and the scorer receives neither logical role names
nor candidate labels. Historical training pairs are reconstructed solely from
committed Subject VM trace state.

The task is intentionally audited as linearly solvable: success here qualifies
representation/permutation-resistant scoring mechanics, not difficult causal
attribution, autonomous learning, or live-write authority.
"""
from __future__ import annotations

import argparse
import copy
from dataclasses import replace
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import load_config
from ..policy import Action
from ..subject_vm import OP_LINEAR, SubjectVMObjectiveEventBatch, SubjectVMRuntime
from ..subject_vm.attribution_candidates import (
    SubjectVMHistoricalAttributionCandidateBatch,
    snapshot_runtime_historical_attribution_candidates,
)
from ..subject_vm.attribution_scoring import (
    RUNTIME_HISTORY_CREDIT_SCORER_SCHEMA,
    audit_payload as scorer_audit_payload,
    score_runtime_historical_attribution_candidates,
)
from ..subject_vm.config import SUBJECT_VM_MODULATION_FACT_WIDTH
from ..subject_vm.trace import OBJECTIVE_EVENT_DELTA_WIDTH, RESOURCE_DELTA_WIDTH
from .subject_vm_thought_chain_action_prerequisite import _arm_subject_vm

SCHEMA = "se-subject-vm-thought-event-sg11r4-runtime-history-credit-smoke-v1"
DEFAULT_CONFIG = "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"
TRAINING_EPISODES = 16
EVALUATION_EPISODES = 5
CANDIDATES_PER_EPISODE = 5
MIN_SCORE = 0.37
MIN_MARGIN = 0.015
MIN_TRAINING_OUTCOMES = 16
MIN_DELAY_TICKS = 1
MAX_DELAY_TICKS = 5
ROLE_DIRECTION_ALPHA = 4.0
COMMON_CONTEXT = 2.0
RECALL_GATE = 0.25

# Frozen before execution. Correlations over the 16 training episodes are
# exactly [1.0, 0.75, 0.5, 0.25, 0.0]. These logical roles exist only in the
# experimental ground-truth evaluator and are never passed to the scorer.
_TRAINING_FLIP_SETS = (
    frozenset(),
    frozenset({1, 9}),
    frozenset({2, 6, 10, 14}),
    frozenset({0, 3, 6, 9, 12, 15}),
    frozenset(range(8)),
)


def _householder(width: int) -> np.ndarray:
    vector = np.arange(1, int(width) + 1, dtype=np.float64)
    vector /= np.linalg.norm(vector)
    return np.eye(int(width), dtype=np.float64) - 2.0 * np.outer(vector, vector)


def _role_directions() -> np.ndarray:
    base = np.ones(CANDIDATES_PER_EPISODE, dtype=np.float64)
    rows: list[np.ndarray] = []
    for role in range(CANDIDATES_PER_EPISODE):
        value = base.copy()
        value[role] += ROLE_DIRECTION_ALPHA
        value /= np.linalg.norm(value)
        rows.append(value)
    return np.stack(rows).astype(np.float32)


def _episode_consequence_sign(episode: int) -> float:
    return 1.0 if int(episode) % 2 == 0 else -1.0


def _role_signs(episode: int) -> np.ndarray:
    consequence = _episode_consequence_sign(episode)
    if episode >= TRAINING_EPISODES:
        # Evaluation is deliberately locally ambiguous: every candidate carries
        # the same sign as the current consequence. Only cross-episode learned
        # role-content association can separate them.
        return np.full(CANDIDATES_PER_EPISODE, consequence, dtype=np.float32)
    result = np.empty(CANDIDATES_PER_EPISODE, dtype=np.float32)
    for role, flips in enumerate(_TRAINING_FLIP_SETS):
        result[role] = np.float32(consequence * (-1.0 if episode in flips else 1.0))
    return result


def _role_order(episode: int) -> np.ndarray:
    # Cyclic permutation makes every logical role occupy every temporal slot
    # over five consecutive episodes. Scoring never receives the role index.
    return np.roll(np.arange(CANDIDATES_PER_EPISODE, dtype=np.int32), int(episode) % CANDIDATES_PER_EPISODE)


def _configure_runtime(config: str | Path = DEFAULT_CONFIG) -> SubjectVMRuntime:
    base = load_config(config)
    svm = _arm_subject_vm(base, "intact-chain")
    svm = replace(
        svm,
        trace=replace(svm.trace, capacity_per_subject=256, retention_ticks=256),
        thought_event=replace(
            svm.thought_event,
            capacity_per_subject=64,
            retention_ticks=64,
        ),
    )
    runtime = SubjectVMRuntime.initialize(
        svm,
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([510001], dtype=np.uint64),
        subject_ids=np.asarray([710001], dtype=np.uint64),
    )
    storage = runtime.storage
    if storage is None or runtime.trace_storage is None or runtime.thought_event_arena is None:
        raise RuntimeError("SG-11R4 requires graph, trace, and ThoughtEvent storage")
    if storage.node_capacity < 15:
        raise RuntimeError("SG-11R4 requires at least fifteen graph nodes")

    row = 0
    storage.node_expressed[row, :] = False
    storage.edge_expressed[row, :] = False
    storage.node_state[row, :, :] = np.float32(0.0)

    # Five dense, equal-format content coordinates. Every candidate uses this
    # same graph and input-port set; no coordinate identifies a causal role.
    for offset, node in enumerate(range(8, 13)):
        storage.node_expressed[row, node] = True
        storage.node_operator_id[row, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[row, node] = np.uint16(0)
        storage.node_retention[row, node] = np.float32(0.0)
        storage.node_input_port[row, node] = np.int16(8 + offset)
        storage.node_input_gate[row, node] = np.float32(1.0)
        storage.node_bias[row, node] = np.float32(0.0)
        storage.node_trace_port[row, node] = np.int16(20 + offset)
        storage.node_trace_gate[row, node] = np.float32(1.0)
        storage.node_recall_port[row, node] = np.int16(-1)
        storage.node_recall_gate[row, node] = np.float32(0.0)
        storage.node_output_port[row, node] = np.int16(-1)
        storage.node_output_gate[row, node] = np.float32(0.0)

    # A small real parent-dependent coordinate keeps the ordinary latest-parent
    # DAG causal in token construction without making depth or delay a score
    # feature. The gate is disabled at episode roots and outcome commits.
    recall_node = 13
    storage.node_expressed[row, recall_node] = True
    storage.node_operator_id[row, recall_node] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[row, recall_node] = np.uint16(0)
    storage.node_retention[row, recall_node] = np.float32(0.0)
    storage.node_input_port[row, recall_node] = np.int16(-1)
    storage.node_input_gate[row, recall_node] = np.float32(0.0)
    storage.node_bias[row, recall_node] = np.float32(0.0)
    storage.node_trace_port[row, recall_node] = np.int16(25)
    storage.node_trace_gate[row, recall_node] = np.float32(1.0)
    storage.node_recall_port[row, recall_node] = np.int16(20)
    storage.node_recall_gate[row, recall_node] = np.float32(0.0)
    storage.node_output_port[row, recall_node] = np.int16(-1)
    storage.node_output_gate[row, recall_node] = np.float32(0.0)

    context_node = 14
    storage.node_expressed[row, context_node] = True
    storage.node_operator_id[row, context_node] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[row, context_node] = np.uint16(0)
    storage.node_retention[row, context_node] = np.float32(0.0)
    storage.node_input_port[row, context_node] = np.int16(-1)
    storage.node_input_gate[row, context_node] = np.float32(0.0)
    storage.node_bias[row, context_node] = np.float32(COMMON_CONTEXT)
    storage.node_trace_port[row, context_node] = np.int16(26)
    storage.node_trace_gate[row, context_node] = np.float32(1.0)
    storage.node_recall_port[row, context_node] = np.int16(-1)
    storage.node_recall_gate[row, context_node] = np.float32(0.0)
    storage.node_output_port[row, context_node] = np.int16(-1)
    storage.node_output_gate[row, context_node] = np.float32(0.0)
    storage.validate_internal()
    return runtime


def _commit_event(
    runtime: SubjectVMRuntime,
    *,
    tick: int,
    event_id: int,
    inputs: np.ndarray,
    recall_gate: float,
    consequence_sign: float | None,
) -> None:
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("SG-11R4 runtime storage is unavailable")
    storage.node_state[0, :, :] = np.float32(0.0)
    storage.node_recall_gate[0, 13] = np.float32(recall_gate)
    values = np.zeros((1, 16), dtype=np.float32)
    values[0, 8:13] = np.asarray(inputs, dtype=np.float32)
    runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=values,
        tick=int(tick),
        output_width=len(Action),
    )
    objective = np.zeros((1, OBJECTIVE_EVENT_DELTA_WIDTH), dtype=np.float32)
    if consequence_sign is not None:
        # Two objective displacement coordinates carry an arbitrary signed
        # physical fact direction. No scalar reward or positive-value meaning
        # is attached, and the scorer is later tested under dense orthogonal
        # recoding of the complete objective-fact vector.
        scale = np.float32(float(consequence_sign) / np.sqrt(2.0))
        objective[0, 3] = scale
        objective[0, 4] = -scale
    runtime.commit_objective_events(
        SubjectVMObjectiveEventBatch(
            tick=int(tick),
            rows=np.asarray([0], dtype=np.int32),
            event_ids=np.asarray([event_id], dtype=np.uint64),
            entity_ids=np.asarray([510001], dtype=np.uint64),
            subject_ids=np.asarray([710001], dtype=np.uint64),
            action_ids=np.asarray([int(Action.REST)], dtype=np.int16),
            target_subject_ids=np.zeros(1, dtype=np.uint64),
            success=np.ones(1, dtype=bool),
            failure_reason=np.zeros(1, dtype=np.uint8),
            sampled_probability=np.ones(1, dtype=np.float32),
            objective_delta=objective,
            resolution_resource_delta=np.zeros((1, 4), dtype=np.float32),
            resolution_internal_resource_delta=np.zeros((1, 4), dtype=np.float32),
            resolution_energy_cost=np.zeros(1, dtype=np.float32),
        )
    )


def _run_episode(
    runtime: SubjectVMRuntime,
    *,
    episode: int,
    directions: np.ndarray,
) -> tuple[SubjectVMHistoricalAttributionCandidateBatch, int, dict[int, int]]:
    base_tick = int(episode) * 6
    signs = _role_signs(episode)
    order = _role_order(episode)
    event_role: dict[int, int] = {}
    for position, role_value in enumerate(order.tolist()):
        tick = base_tick + position + 1
        event_id = 9_000_000 + tick
        role = int(role_value)
        _commit_event(
            runtime,
            tick=tick,
            event_id=event_id,
            inputs=signs[role] * directions[role],
            recall_gate=0.0 if position == 0 else RECALL_GATE,
            consequence_sign=None,
        )
        event_role[event_id] = role
    outcome_tick = base_tick + 6
    outcome_id = 9_000_000 + outcome_tick
    _commit_event(
        runtime,
        tick=outcome_tick,
        event_id=outcome_id,
        inputs=np.zeros(5, dtype=np.float32),
        recall_gate=0.0,
        consequence_sign=_episode_consequence_sign(episode),
    )
    batch = snapshot_runtime_historical_attribution_candidates(
        runtime.thought_event_arena,
        0,
        tick=outcome_tick,
        min_delay_ticks=MIN_DELAY_TICKS,
        max_delay_ticks=MAX_DELAY_TICKS,
    )
    return batch, outcome_id, event_role


def _reindex_batch(
    batch: SubjectVMHistoricalAttributionCandidateBatch,
    indices: np.ndarray,
) -> SubjectVMHistoricalAttributionCandidateBatch:
    index = np.asarray(indices, dtype=np.int64)
    return SubjectVMHistoricalAttributionCandidateBatch(
        schema=batch.schema,
        tick=batch.tick,
        row=batch.row,
        event_ids=batch.event_ids[index].copy(),
        event_ticks=batch.event_ticks[index].copy(),
        delay_ticks=batch.delay_ticks[index].copy(),
        tokens=batch.tokens[index].copy(),
        parent_count=batch.parent_count[index].copy(),
        parent_event_ids=batch.parent_event_ids[index].copy(),
        parent_weights=batch.parent_weights[index].copy(),
    )


def _recode_batch_tokens(
    batch: SubjectVMHistoricalAttributionCandidateBatch,
    transform: np.ndarray,
) -> SubjectVMHistoricalAttributionCandidateBatch:
    result = _reindex_batch(batch, np.arange(batch.candidate_count))
    return replace(result, tokens=np.asarray(result.tokens, dtype=np.float64) @ transform)


def _recode_trace_tokens(trace: Any, transform: np.ndarray) -> Any:
    result = copy.deepcopy(trace)
    for row in range(result.entity_capacity):
        slots = np.flatnonzero(result.event_valid[row])
        if slots.size:
            result.thought_token[row, slots] = (
                np.asarray(result.thought_token[row, slots], dtype=np.float64) @ transform
            ).astype(np.float32)
    return result


def _recode_trace_facts(trace: Any, transform: np.ndarray) -> Any:
    result = copy.deepcopy(trace)
    for row in range(result.entity_capacity):
        for slot in np.flatnonzero(result.event_valid[row]).tolist():
            facts = np.concatenate(
                (
                    result.objective_delta[row, slot].astype(np.float64),
                    result.resolution_resource_delta[row, slot].astype(np.float64),
                    result.resolution_internal_resource_delta[row, slot].astype(np.float64),
                    np.asarray([result.resolution_energy_cost[row, slot]], dtype=np.float64),
                )
            )
            if facts.size != SUBJECT_VM_MODULATION_FACT_WIDTH:
                raise AssertionError("SG-11R4 fact recoding width drifted from Subject VM")
            recoded = facts @ transform
            objective_end = OBJECTIVE_EVENT_DELTA_WIDTH
            resource_end = objective_end + RESOURCE_DELTA_WIDTH
            internal_end = resource_end + RESOURCE_DELTA_WIDTH
            result.objective_delta[row, slot] = recoded[:objective_end].astype(np.float32)
            result.resolution_resource_delta[row, slot] = recoded[objective_end:resource_end].astype(np.float32)
            result.resolution_internal_resource_delta[row, slot] = recoded[resource_end:internal_end].astype(np.float32)
            result.resolution_energy_cost[row, slot] = np.float32(recoded[internal_end])
    return result


def _recode_event_ids(
    trace: Any,
    batch: SubjectVMHistoricalAttributionCandidateBatch,
    outcome_id: int,
    *,
    offset: int = 1_000_000_000,
) -> tuple[Any, SubjectVMHistoricalAttributionCandidateBatch, int]:
    result = copy.deepcopy(trace)
    for row in range(result.entity_capacity):
        mask = result.event_valid[row]
        result.event_id[row, mask] += np.uint64(offset)
    recoded = _reindex_batch(batch, np.arange(batch.candidate_count))
    parent_ids = recoded.parent_event_ids.copy()
    parent_ids[parent_ids != 0] += np.uint64(offset)
    recoded = replace(
        recoded,
        event_ids=recoded.event_ids + np.uint64(offset),
        parent_event_ids=parent_ids,
    )
    return result, recoded, int(outcome_id + offset)


def _score(
    trace: Any,
    batch: SubjectVMHistoricalAttributionCandidateBatch,
    outcome_id: int,
    *,
    training_before_tick: int,
) -> Any:
    return score_runtime_historical_attribution_candidates(
        trace,
        batch,
        consequence_event_id=outcome_id,
        min_delay_ticks=MIN_DELAY_TICKS,
        max_delay_ticks=MAX_DELAY_TICKS,
        min_training_outcomes=MIN_TRAINING_OUTCOMES,
        min_score=MIN_SCORE,
        min_margin=MIN_MARGIN,
        training_before_tick=training_before_tick,
    )


def _score_by_id(selection: Any) -> dict[int, float]:
    return {
        int(event_id): float(score)
        for event_id, score in zip(
            selection.candidate_event_ids.tolist(),
            selection.candidate_scores.tolist(),
            strict=True,
        )
    }


def _pairwise_cosine(tokens: np.ndarray) -> np.ndarray:
    values = np.asarray(tokens, dtype=np.float64)
    norms = np.linalg.norm(values, axis=1, keepdims=True)
    normalized = values / np.maximum(norms, 1e-12)
    matrix = normalized @ normalized.T
    return matrix[np.triu_indices(values.shape[0], 1)]


def audit_payload() -> dict[str, Any]:
    return {
        "schema": "se-subject-vm-thought-event-sg11r4-shortcut-audit-v1",
        "candidate_count": CANDIDATES_PER_EPISODE,
        "candidate_membership_source": "runtime-owned-retained-ThoughtEvent-arena",
        "training_history_source": "runtime-owned-committed-SubjectVM-trace",
        "experiment_supplied_candidate_names_to_scorer": False,
        "experiment_supplied_candidate_roles_to_scorer": False,
        "candidate_position_rotates_across_episodes": True,
        "evaluation_candidate_signs_identical_within_episode": True,
        "candidate_token_norms_equal_by_construction_before_parent_echo": True,
        "dense_role_patterns_same_coordinate_support": True,
        "real_parent_dag": True,
        "parent_dag_used_by_scorer": False,
        "candidate_permutation_invariance_required": True,
        "event_id_affine_recoding_invariance_required": True,
        "dense_orthogonal_token_recoding_invariance_required": True,
        "dense_orthogonal_objective_fact_recoding_invariance_required": True,
        "causal_candidate_cut_must_return_none": True,
        "linear_classifier_family_can_solve_task": True,
        "task_difficulty_claim_authorized": False,
        "general_causal_attribution_claim_authorized": False,
        "automatic_runtime_credit_owner_built": False,
    }


def run_smoke(*, output: str | Path | None = None, config: str | Path = DEFAULT_CONFIG) -> dict[str, Any]:
    directions = _role_directions()
    runtime = _configure_runtime(config)
    evaluations: list[dict[str, Any]] = []
    training_cutoff_tick = TRAINING_EPISODES * 6 + 1
    causal_positions: list[int] = []
    all_cosines: list[float] = []

    for episode in range(TRAINING_EPISODES + EVALUATION_EPISODES):
        batch, outcome_id, event_role = _run_episode(runtime, episode=episode, directions=directions)
        if episode < TRAINING_EPISODES:
            continue
        causal_id = next(event_id for event_id, role in event_role.items() if role == 0)
        causal_index = int(np.flatnonzero(batch.event_ids == np.uint64(causal_id))[0])
        causal_positions.append(causal_index)
        cosines = _pairwise_cosine(batch.tokens)
        all_cosines.extend(float(value) for value in cosines.tolist())

        intact = _score(
            runtime.trace_storage,
            batch,
            outcome_id,
            training_before_tick=training_cutoff_tick,
        )
        permutation = np.asarray([3, 0, 4, 1, 2], dtype=np.int64)
        permuted_batch = _reindex_batch(batch, permutation)
        permuted = _score(
            runtime.trace_storage,
            permuted_batch,
            outcome_id,
            training_before_tick=training_cutoff_tick,
        )
        cut_indices = np.asarray([index for index in range(batch.candidate_count) if index != causal_index], dtype=np.int64)
        causal_cut = _score(
            runtime.trace_storage,
            _reindex_batch(batch, cut_indices),
            outcome_id,
            training_before_tick=training_cutoff_tick,
        )
        distractor_index = next(index for index, event_id in enumerate(batch.event_ids.tolist()) if event_role[int(event_id)] == 4)
        distractor_cut_indices = np.asarray([index for index in range(batch.candidate_count) if index != distractor_index], dtype=np.int64)
        distractor_cut = _score(
            runtime.trace_storage,
            _reindex_batch(batch, distractor_cut_indices),
            outcome_id,
            training_before_tick=training_cutoff_tick,
        )

        token_transform = _householder(runtime.trace_storage.token_width)
        token_trace = _recode_trace_tokens(runtime.trace_storage, token_transform)
        token_batch = _recode_batch_tokens(batch, token_transform)
        token_recoded = _score(
            token_trace,
            token_batch,
            outcome_id,
            training_before_tick=training_cutoff_tick,
        )

        fact_transform = _householder(SUBJECT_VM_MODULATION_FACT_WIDTH)
        fact_trace = _recode_trace_facts(runtime.trace_storage, fact_transform)
        fact_recoded = _score(
            fact_trace,
            batch,
            outcome_id,
            training_before_tick=training_cutoff_tick,
        )

        id_trace, id_batch, recoded_outcome_id = _recode_event_ids(
            runtime.trace_storage, batch, outcome_id
        )
        id_recoded = _score(
            id_trace,
            id_batch,
            recoded_outcome_id,
            training_before_tick=training_cutoff_tick,
        )

        intact_scores = _score_by_id(intact)
        permuted_scores = _score_by_id(permuted)
        token_scores = _score_by_id(token_recoded)
        fact_scores = _score_by_id(fact_recoded)
        id_scores = {
            int(event_id) - 1_000_000_000: float(score)
            for event_id, score in _score_by_id(id_recoded).items()
        }
        parent_chain_valid = bool(
            batch.candidate_count == CANDIDATES_PER_EPISODE
            and int(batch.parent_count[0]) == 0
            and np.all(batch.parent_count[1:] == 1)
            and np.all(batch.parent_event_ids[1:, 0] == batch.event_ids[:-1])
            and np.all(np.abs(batch.parent_weights[1:, 0]) > 1e-12)
        )
        candidate_token_norms = np.linalg.norm(batch.tokens, axis=1)
        evaluations.append(
            {
                "episode": episode,
                "outcome_tick": batch.tick,
                "candidate_event_ids": batch.event_ids.astype(int).tolist(),
                "candidate_parent_count": batch.parent_count.astype(int).tolist(),
                "candidate_token_norms": candidate_token_norms.astype(float).tolist(),
                "parent_chain_valid": parent_chain_valid,
                "causal_event_id_ground_truth_only": causal_id,
                "causal_candidate_position": causal_index,
                "intact_selected_event_id": intact.selected_event_id,
                "intact_reason": intact.reason,
                "intact_scores": intact_scores,
                "training_outcome_count": intact.training_outcome_count,
                "training_candidate_pair_count": intact.training_candidate_pair_count,
                "permutation_selected_same": permuted.selected_event_id == intact.selected_event_id,
                "permutation_scores_same": all(abs(intact_scores[key] - permuted_scores[key]) <= 1e-10 for key in intact_scores),
                "token_orthogonal_recoding_selected_same": token_recoded.selected_event_id == intact.selected_event_id,
                "token_orthogonal_recoding_scores_close": all(abs(intact_scores[key] - token_scores[key]) <= 2e-6 for key in intact_scores),
                "fact_orthogonal_recoding_selected_same": fact_recoded.selected_event_id == intact.selected_event_id,
                "fact_orthogonal_recoding_scores_close": all(abs(intact_scores[key] - fact_scores[key]) <= 2e-6 for key in intact_scores),
                "event_id_affine_recoding_selected_same": id_recoded.selected_event_id - 1_000_000_000 == intact.selected_event_id,
                "event_id_affine_recoding_scores_same": all(abs(intact_scores[key] - id_scores[key]) <= 1e-12 for key in intact_scores),
                "causal_cut_selected": causal_cut.selected,
                "causal_cut_reason": causal_cut.reason,
                "distractor_cut_selected_causal": distractor_cut.selected_event_id == causal_id,
                "pairwise_token_cosine_min": float(np.min(cosines)),
                "pairwise_token_cosine_median": float(np.median(cosines)),
            }
        )

    training_correlations = [
        float(np.mean([
            _role_signs(episode)[role] * _episode_consequence_sign(episode)
            for episode in range(TRAINING_EPISODES)
        ]))
        for role in range(CANDIDATES_PER_EPISODE)
    ]
    checks = {
        "evaluation_episode_count": len(evaluations),
        "all_intact_select_ground_truth_causal": all(
            item["intact_selected_event_id"] == item["causal_event_id_ground_truth_only"]
            for item in evaluations
        ),
        "causal_position_covers_all_five_slots": sorted(causal_positions) == list(range(5)),
        "all_candidates_nonempty": all(
            len(item["candidate_token_norms"]) == CANDIDATES_PER_EPISODE
            and all(float(value) > 0.0 for value in item["candidate_token_norms"])
            for item in evaluations
        ),
        "all_evaluation_candidate_sets_have_real_chain_links": all(
            bool(item["parent_chain_valid"]) for item in evaluations
        ),
        "candidate_permutation_invariant": all(item["permutation_selected_same"] and item["permutation_scores_same"] for item in evaluations),
        "token_orthogonal_recoding_invariant": all(item["token_orthogonal_recoding_selected_same"] and item["token_orthogonal_recoding_scores_close"] for item in evaluations),
        "fact_orthogonal_recoding_invariant": all(item["fact_orthogonal_recoding_selected_same"] and item["fact_orthogonal_recoding_scores_close"] for item in evaluations),
        "event_id_affine_recoding_invariant": all(item["event_id_affine_recoding_selected_same"] and item["event_id_affine_recoding_scores_same"] for item in evaluations),
        "causal_cut_returns_none": all(not item["causal_cut_selected"] for item in evaluations),
        "noncausal_cut_preserves_causal_selection": all(item["distractor_cut_selected_causal"] for item in evaluations),
        "minimum_pairwise_token_cosine": float(min(all_cosines)),
        "median_pairwise_token_cosine": float(np.median(np.asarray(all_cosines, dtype=np.float64))),
        "training_role_consequence_correlations": training_correlations,
    }
    report = {
        "schema": SCHEMA,
        "stage": "SG-11R4",
        "formal_evidence": False,
        "scorer_schema": RUNTIME_HISTORY_CREDIT_SCORER_SCHEMA,
        "scorer": scorer_audit_payload(),
        "candidate_space_task_difficulty_shortcut_audit": audit_payload(),
        "frozen_parameters": {
            "training_episodes": TRAINING_EPISODES,
            "evaluation_episodes": EVALUATION_EPISODES,
            "candidates_per_episode": CANDIDATES_PER_EPISODE,
            "min_score": MIN_SCORE,
            "min_margin": MIN_MARGIN,
            "min_training_outcomes": MIN_TRAINING_OUTCOMES,
            "role_direction_alpha": ROLE_DIRECTION_ALPHA,
            "common_context": COMMON_CONTEXT,
            "recall_gate": RECALL_GATE,
        },
        "evaluations": evaluations,
        "checks": checks,
        "authorization": {
            "runtime_history_label_free_scoring_substrate": bool(
                checks["all_intact_select_ground_truth_causal"]
                and checks["candidate_permutation_invariant"]
                and checks["token_orthogonal_recoding_invariant"]
                and checks["fact_orthogonal_recoding_invariant"]
                and checks["event_id_affine_recoding_invariant"]
                and checks["causal_cut_returns_none"]
            ),
            "five_simultaneous_runtime_owned_candidates_exercised": True,
            "real_parent_dag_exercised": True,
            "parent_dag_credit_use_qualified": False,
            "difficult_nonlinear_attribution": False,
            "general_causal_attribution": False,
            "automatic_runtime_credit_owner": False,
            "sg11c_live_write_requalification": False,
            "ordinary_runtime_behavioral_learning": False,
        },
        "claim_boundary": (
            "qualifies only a read-only label-free scorer over runtime-owned history "
            "when all frozen invariance/cut checks pass; the panel remains linearly "
            "solvable and the scorer does not use DAG structure or activate itself, "
            "so causal attribution, live-write, and learning remain blocked"
        ),
    }
    if output is not None:
        path = Path(output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    args = parser.parse_args()
    print(json.dumps(run_smoke(output=args.output, config=args.config), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
