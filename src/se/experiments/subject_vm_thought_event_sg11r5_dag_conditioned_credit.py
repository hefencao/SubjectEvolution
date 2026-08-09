"""SG-11R5 DAG-conditioned credit task with explicit token-linear baselines.

Frozen before the committed smoke:
* 64 training episodes + 5 held-out episodes;
* five runtime-owned parent-linked candidates per episode;
* dense high-cosine child tokens whose marginal token content is deliberately
  insufficient for a simple linear classifier;
* consequence association is carried by a parent->child relation code;
* no candidate role/name/position is supplied to the R5 scorer.

This remains a mechanism smoke, not formal evidence or autonomous learning.
"""
from __future__ import annotations

import argparse
import copy
import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import load_config
from ..policy import Action
from ..subject_vm import OP_LINEAR, SubjectVMRuntime
from ..subject_vm.attribution_candidates import (
    SubjectVMHistoricalAttributionCandidateBatch,
    snapshot_runtime_historical_attribution_candidates,
)
from ..subject_vm.attribution_dag_scoring import (
    RUNTIME_DAG_CREDIT_SCORER_SCHEMA,
    audit_payload as dag_scorer_audit_payload,
    score_runtime_dag_historical_attribution_candidates,
)
from ..subject_vm.attribution_scoring import score_runtime_historical_attribution_candidates
from ..subject_vm.config import SUBJECT_VM_MODULATION_FACT_WIDTH
from ..subject_vm.trace import (
    OBJECTIVE_EVENT_DELTA_WIDTH,
    RESOURCE_DELTA_WIDTH,
    SubjectVMObjectiveEventBatch,
)
from .subject_vm_thought_chain_action_prerequisite import _arm_subject_vm

SCHEMA = "se-subject-vm-thought-event-sg11r5-dag-conditioned-credit-smoke-v1"
DEFAULT_CONFIG = "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"
TASK_SEED = 15101
TRAINING_EPISODES = 64
EVALUATION_EPISODES = 5
CANDIDATES_PER_EPISODE = 5
RELATION_BITS = 8
COMMON_CONTEXT = 4.5
INPUT_SCALE = 1.0
RECALL_GATE = 1.0
MIN_DELAY_TICKS = 1
MAX_DELAY_TICKS = 5
MIN_TRAINING_OUTCOMES = 64
MIN_SCORE = 0.10
MIN_MARGIN = 0.05
LINEAR_RIDGE = 1.0e-3


def _hadamard(width: int) -> np.ndarray:
    result = np.asarray([[1.0]], dtype=np.float64)
    while result.shape[0] < int(width):
        result = np.block([[result, result], [result, -result]])
    if result.shape != (int(width), int(width)):
        raise ValueError("SG-11R5 Hadamard width must be a power of two")
    return result


# Five mutually orthogonal relation codes.  No code is provided to the scorer;
# they define only the frozen causal world used to challenge it.
RELATION_CODES = _hadamard(8)[1:6].astype(np.float32)
_TRAINING_HADAMARD = _hadamard(TRAINING_EPISODES)
_TRAINING_CONSEQUENCE = _TRAINING_HADAMARD[:, 1].astype(np.float32)
_TRAINING_RELATION_SIGN = np.empty(
    (TRAINING_EPISODES, CANDIDATES_PER_EPISODE), dtype=np.float32
)
_TRAINING_RELATION_SIGN[:, 0] = _TRAINING_CONSEQUENCE
for _role, _column in enumerate((2, 4, 8, 16), start=1):
    _TRAINING_RELATION_SIGN[:, _role] = _TRAINING_HADAMARD[:, _column]
_ROOT_BITS = np.random.default_rng(TASK_SEED).choice(
    np.asarray([-1.0, 1.0], dtype=np.float32),
    size=(TRAINING_EPISODES + EVALUATION_EPISODES, RELATION_BITS),
)


def _episode_consequence_sign(episode: int) -> float:
    return 1.0 if int(episode) % 2 == 0 else -1.0


def _relation_signs(episode: int) -> np.ndarray:
    if int(episode) < TRAINING_EPISODES:
        return _TRAINING_RELATION_SIGN[int(episode)].copy()
    return np.full(
        CANDIDATES_PER_EPISODE,
        _episode_consequence_sign(episode),
        dtype=np.float32,
    )


def _role_order(episode: int) -> np.ndarray:
    return np.roll(
        np.arange(CANDIDATES_PER_EPISODE, dtype=np.int32),
        int(episode) % CANDIDATES_PER_EPISODE,
    )


def _configure_runtime(config: str | Path = DEFAULT_CONFIG) -> SubjectVMRuntime:
    base = load_config(config)
    svm = _arm_subject_vm(base, "intact-chain")
    svm = replace(
        svm,
        trace=replace(svm.trace, capacity_per_subject=512, retention_ticks=512),
        thought_event=replace(
            svm.thought_event, capacity_per_subject=512, retention_ticks=512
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
        raise RuntimeError("SG-11R5 requires graph, trace, and ThoughtEvent storage")
    if storage.node_capacity < 17:
        raise RuntimeError("SG-11R5 requires seventeen graph nodes")
    storage.node_expressed[0, :] = False
    storage.edge_expressed[0, :] = False
    storage.node_state[0, :, :] = np.float32(0.0)

    # Eight equal-format trace coordinates.  A large common bias makes child
    # candidates high-cosine while signed bits remain available to the edge
    # relation.  Candidate role is never tied to an input or trace coordinate.
    for dimension, node in enumerate(range(8, 16)):
        storage.node_expressed[0, node] = True
        storage.node_operator_id[0, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[0, node] = np.uint16(0)
        storage.node_retention[0, node] = np.float32(0.0)
        storage.node_input_port[0, node] = np.int16(8 + dimension)
        storage.node_input_gate[0, node] = np.float32(INPUT_SCALE)
        storage.node_bias[0, node] = np.float32(COMMON_CONTEXT)
        storage.node_trace_port[0, node] = np.int16(20 + dimension)
        storage.node_trace_gate[0, node] = np.float32(1.0)
        storage.node_recall_port[0, node] = np.int16(-1)
        storage.node_recall_gate[0, node] = np.float32(0.0)
        storage.node_output_port[0, node] = np.int16(-1)
        storage.node_output_gate[0, node] = np.float32(0.0)

    # Recall is physically active only to establish the real latest-parent edge.
    # Its content is not copied into a trace coordinate, preventing child-token
    # content from trivially carrying the parent relation itself.
    recall_node = 16
    storage.node_expressed[0, recall_node] = True
    storage.node_operator_id[0, recall_node] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[0, recall_node] = np.uint16(0)
    storage.node_retention[0, recall_node] = np.float32(0.0)
    storage.node_input_port[0, recall_node] = np.int16(-1)
    storage.node_input_gate[0, recall_node] = np.float32(0.0)
    storage.node_bias[0, recall_node] = np.float32(0.0)
    storage.node_trace_port[0, recall_node] = np.int16(-1)
    storage.node_trace_gate[0, recall_node] = np.float32(0.0)
    storage.node_recall_port[0, recall_node] = np.int16(20)
    storage.node_recall_gate[0, recall_node] = np.float32(0.0)
    storage.node_output_port[0, recall_node] = np.int16(-1)
    storage.node_output_gate[0, recall_node] = np.float32(0.0)
    storage.validate_internal()
    return runtime


def _commit_event(
    runtime: SubjectVMRuntime,
    *,
    tick: int,
    event_id: int,
    bits: np.ndarray,
    recall_gate: float,
    consequence_sign: float | None,
) -> None:
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("SG-11R5 runtime storage unavailable")
    storage.node_state[0, :, :] = np.float32(0.0)
    storage.node_recall_gate[0, 16] = np.float32(recall_gate)
    inputs = np.zeros((1, 16), dtype=np.float32)
    inputs[0, 8:16] = np.asarray(bits, dtype=np.float32)
    runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=inputs,
        tick=int(tick),
        output_width=len(Action),
    )
    objective = np.zeros((1, OBJECTIVE_EVENT_DELTA_WIDTH), dtype=np.float32)
    if consequence_sign is not None:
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
    runtime: SubjectVMRuntime, *, episode: int
) -> tuple[SubjectVMHistoricalAttributionCandidateBatch, int, dict[int, int]]:
    base_tick = int(episode) * 7
    signs = _relation_signs(episode)
    parent_bits = _ROOT_BITS[int(episode)].copy()
    _commit_event(
        runtime,
        tick=base_tick + 1,
        event_id=10_000_000 + base_tick + 1,
        bits=parent_bits,
        recall_gate=0.0,
        consequence_sign=None,
    )
    event_role: dict[int, int] = {}
    for position, role_value in enumerate(_role_order(episode).tolist()):
        role = int(role_value)
        relation = signs[role] * RELATION_CODES[role]
        child_bits = parent_bits * relation
        tick = base_tick + 2 + position
        event_id = 10_000_000 + tick
        _commit_event(
            runtime,
            tick=tick,
            event_id=event_id,
            bits=child_bits,
            recall_gate=RECALL_GATE,
            consequence_sign=None,
        )
        event_role[event_id] = role
        parent_bits = child_bits
    outcome_tick = base_tick + 7
    outcome_id = 10_000_000 + outcome_tick
    _commit_event(
        runtime,
        tick=outcome_tick,
        event_id=outcome_id,
        bits=np.zeros(RELATION_BITS, dtype=np.float32),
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
    batch: SubjectVMHistoricalAttributionCandidateBatch, indices: np.ndarray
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


def _householder(width: int) -> np.ndarray:
    vector = np.arange(1, int(width) + 1, dtype=np.float64)
    vector /= np.linalg.norm(vector)
    return np.eye(int(width), dtype=np.float64) - 2.0 * np.outer(vector, vector)


def _recode_tokens(trace: Any, arena: Any, batch: SubjectVMHistoricalAttributionCandidateBatch) -> tuple[Any, Any, SubjectVMHistoricalAttributionCandidateBatch]:
    transform = _householder(trace.token_width)
    recoded_trace = copy.deepcopy(trace)
    recoded_arena = copy.deepcopy(arena)
    for row in range(recoded_trace.entity_capacity):
        slots = np.flatnonzero(recoded_trace.event_valid[row])
        recoded_trace.thought_token[row, slots] = (
            np.asarray(recoded_trace.thought_token[row, slots], dtype=np.float64) @ transform
        ).astype(np.float32)
        arena_slots = np.flatnonzero(recoded_arena.event_valid[row])
        recoded_arena.token[row, arena_slots] = (
            np.asarray(recoded_arena.token[row, arena_slots], dtype=np.float64) @ transform
        ).astype(np.float32)
    recoded_batch = _reindex_batch(batch, np.arange(batch.candidate_count))
    recoded_batch = replace(
        recoded_batch,
        tokens=(np.asarray(recoded_batch.tokens, dtype=np.float64) @ transform).astype(np.float32),
    )
    return recoded_trace, recoded_arena, recoded_batch


def _recode_facts(trace: Any) -> Any:
    transform = _householder(SUBJECT_VM_MODULATION_FACT_WIDTH)
    result = copy.deepcopy(trace)
    for row in range(result.entity_capacity):
        for slot in np.flatnonzero(result.event_valid[row]).tolist():
            facts = np.concatenate((
                result.objective_delta[row, slot].astype(np.float64),
                result.resolution_resource_delta[row, slot].astype(np.float64),
                result.resolution_internal_resource_delta[row, slot].astype(np.float64),
                np.asarray([result.resolution_energy_cost[row, slot]], dtype=np.float64),
            ))
            recoded = facts @ transform
            objective_end = OBJECTIVE_EVENT_DELTA_WIDTH
            resource_end = objective_end + RESOURCE_DELTA_WIDTH
            internal_end = resource_end + RESOURCE_DELTA_WIDTH
            result.objective_delta[row, slot] = recoded[:objective_end].astype(np.float32)
            result.resolution_resource_delta[row, slot] = recoded[objective_end:resource_end].astype(np.float32)
            result.resolution_internal_resource_delta[row, slot] = recoded[resource_end:internal_end].astype(np.float32)
            result.resolution_energy_cost[row, slot] = np.float32(recoded[internal_end])
    return result


def _recode_event_ids(trace: Any, arena: Any, batch: SubjectVMHistoricalAttributionCandidateBatch, outcome_id: int, *, offset: int = 1_000_000_000) -> tuple[Any, Any, SubjectVMHistoricalAttributionCandidateBatch, int]:
    recoded_trace = copy.deepcopy(trace)
    recoded_arena = copy.deepcopy(arena)
    for row in range(recoded_trace.entity_capacity):
        mask = recoded_trace.event_valid[row]
        recoded_trace.event_id[row, mask] += np.uint64(offset)
        arena_mask = recoded_arena.event_valid[row]
        recoded_arena.event_id[row, arena_mask] += np.uint64(offset)
        parents = recoded_arena.parent_event_id[row]
        parents[parents != 0] += np.uint64(offset)
    recoded_batch = _reindex_batch(batch, np.arange(batch.candidate_count))
    parent_ids = recoded_batch.parent_event_ids.copy()
    parent_ids[parent_ids != 0] += np.uint64(offset)
    recoded_batch = replace(
        recoded_batch,
        event_ids=recoded_batch.event_ids + np.uint64(offset),
        parent_event_ids=parent_ids,
    )
    return recoded_trace, recoded_arena, recoded_batch, int(outcome_id + offset)


def _dag_score(trace: Any, arena: Any, batch: SubjectVMHistoricalAttributionCandidateBatch, outcome_id: int, *, training_before_tick: int) -> Any:
    return score_runtime_dag_historical_attribution_candidates(
        trace,
        arena,
        batch,
        consequence_event_id=outcome_id,
        min_delay_ticks=MIN_DELAY_TICKS,
        max_delay_ticks=MAX_DELAY_TICKS,
        min_training_outcomes=MIN_TRAINING_OUTCOMES,
        min_score=MIN_SCORE,
        min_margin=MIN_MARGIN,
        training_before_tick=training_before_tick,
    )


def _linear_score(trace: Any, batch: SubjectVMHistoricalAttributionCandidateBatch, outcome_id: int, *, training_before_tick: int) -> Any:
    return score_runtime_historical_attribution_candidates(
        trace,
        batch,
        consequence_event_id=outcome_id,
        min_delay_ticks=MIN_DELAY_TICKS,
        max_delay_ticks=MAX_DELAY_TICKS,
        min_training_outcomes=MIN_TRAINING_OUTCOMES,
        min_score=0.0,
        min_margin=0.0,
        training_before_tick=training_before_tick,
    )


def _normalized_rows(tokens: np.ndarray) -> np.ndarray:
    values = np.asarray(tokens, dtype=np.float64)
    norms = np.linalg.norm(values, axis=1, keepdims=True)
    return values / np.maximum(norms, 1e-12)


def _fit_oracle_conditioned_token_linear(training: list[tuple[int, SubjectVMHistoricalAttributionCandidateBatch, int, dict[int, int]]]) -> np.ndarray:
    rows: list[np.ndarray] = []
    targets: list[float] = []
    for episode, batch, _, event_role in training:
        consequence = _episode_consequence_sign(episode)
        for token, event_id in zip(_normalized_rows(batch.tokens), batch.event_ids.tolist(), strict=True):
            rows.append(np.concatenate((consequence * token, np.asarray([consequence, 1.0]))))
            targets.append(1.0 if event_role[int(event_id)] == 0 else -1.0)
    design = np.stack(rows)
    target = np.asarray(targets, dtype=np.float64)
    regularizer = LINEAR_RIDGE * np.eye(design.shape[1], dtype=np.float64)
    return np.linalg.solve(design.T @ design + regularizer, design.T @ target)


def _oracle_scores(weights: np.ndarray, *, episode: int, batch: SubjectVMHistoricalAttributionCandidateBatch) -> np.ndarray:
    consequence = _episode_consequence_sign(episode)
    return np.asarray([
        np.dot(np.concatenate((consequence * token, np.asarray([consequence, 1.0]))), weights)
        for token in _normalized_rows(batch.tokens)
    ], dtype=np.float64)


def _score_map(selection: Any) -> dict[int, float]:
    return {
        int(event_id): float(score)
        for event_id, score in zip(selection.candidate_event_ids.tolist(), selection.candidate_scores.tolist(), strict=True)
    }


def _pairwise_cosine(tokens: np.ndarray) -> np.ndarray:
    normalized = _normalized_rows(tokens)
    matrix = normalized @ normalized.T
    return matrix[np.triu_indices(normalized.shape[0], 1)]


def audit_payload() -> dict[str, Any]:
    return {
        "schema": "se-subject-vm-thought-event-sg11r5-shortcut-audit-v1",
        "candidate_membership_source": "runtime-owned-retained-ThoughtEvent-arena",
        "candidate_count": CANDIDATES_PER_EPISODE,
        "candidate_role_or_name_supplied_to_scorer": False,
        "candidate_position_rotates": True,
        "relation_world_uses_parent_child_pair": True,
        "child_token_alone_is_causal_rule": False,
        "parent_dag_used_by_r5_scorer": True,
        "strong_diagnostic_baseline_gets_ground_truth_training_labels": True,
        "strong_diagnostic_baseline_is_consequence_conditioned_token_only_linear_ridge": True,
        "nonlinear_token_only_shortcut_ruled_out": False,
        "automatic_runtime_owner_built": False,
        "sg11c_live_write_requalified": False,
        "behavior_owner_unlocked": False,
    }


def run_smoke(*, output: str | Path | None = None, config: str | Path = DEFAULT_CONFIG) -> dict[str, Any]:
    runtime = _configure_runtime(config)
    if runtime.trace_storage is None or runtime.thought_event_arena is None:
        raise RuntimeError("SG-11R5 runtime state unavailable")
    training: list[tuple[int, SubjectVMHistoricalAttributionCandidateBatch, int, dict[int, int]]] = []
    evaluation: list[tuple[int, SubjectVMHistoricalAttributionCandidateBatch, int, dict[int, int]]] = []
    for episode in range(TRAINING_EPISODES + EVALUATION_EPISODES):
        batch, outcome_id, event_role = _run_episode(runtime, episode=episode)
        item = (episode, batch, outcome_id, event_role)
        (training if episode < TRAINING_EPISODES else evaluation).append(item)

    training_cutoff_tick = TRAINING_EPISODES * 7 + 1
    oracle_weights = _fit_oracle_conditioned_token_linear(training)
    evaluations: list[dict[str, Any]] = []
    dag_correct = 0
    linear_correct = 0
    oracle_correct = 0
    causal_cut_none = 0
    all_cosines: list[float] = []

    for episode, batch, outcome_id, event_role in evaluation:
        causal_id = next(event_id for event_id, role in event_role.items() if role == 0)
        causal_index = batch.event_ids.astype(int).tolist().index(causal_id)
        intact = _dag_score(runtime.trace_storage, runtime.thought_event_arena, batch, outcome_id, training_before_tick=training_cutoff_tick)
        linear = _linear_score(runtime.trace_storage, batch, outcome_id, training_before_tick=training_cutoff_tick)
        oracle_scores = _oracle_scores(oracle_weights, episode=episode, batch=batch)
        permutation = np.asarray([3, 0, 4, 1, 2], dtype=np.int64)
        permuted = _dag_score(runtime.trace_storage, runtime.thought_event_arena, _reindex_batch(batch, permutation), outcome_id, training_before_tick=training_cutoff_tick)
        cut_indices = np.asarray([index for index in range(batch.candidate_count) if index != causal_index], dtype=np.int64)
        causal_cut = _dag_score(runtime.trace_storage, runtime.thought_event_arena, _reindex_batch(batch, cut_indices), outcome_id, training_before_tick=training_cutoff_tick)

        token_trace, token_arena, token_batch = _recode_tokens(runtime.trace_storage, runtime.thought_event_arena, batch)
        token_recoded = _dag_score(token_trace, token_arena, token_batch, outcome_id, training_before_tick=training_cutoff_tick)
        fact_recoded = _dag_score(_recode_facts(runtime.trace_storage), runtime.thought_event_arena, batch, outcome_id, training_before_tick=training_cutoff_tick)
        id_trace, id_arena, id_batch, id_outcome = _recode_event_ids(runtime.trace_storage, runtime.thought_event_arena, batch, outcome_id)
        id_recoded = _dag_score(id_trace, id_arena, id_batch, id_outcome, training_before_tick=training_cutoff_tick)

        intact_map = _score_map(intact)
        permuted_map = _score_map(permuted)
        token_map = _score_map(token_recoded)
        fact_map = _score_map(fact_recoded)
        id_map = {int(event_id) - 1_000_000_000: score for event_id, score in _score_map(id_recoded).items()}
        cosines = _pairwise_cosine(batch.tokens)
        all_cosines.extend(cosines.astype(float).tolist())
        dag_is_correct = intact.selected_event_id == causal_id
        linear_is_correct = linear.selected_event_id == causal_id
        oracle_is_correct = int(np.argmax(oracle_scores)) == causal_index
        dag_correct += int(dag_is_correct)
        linear_correct += int(linear_is_correct)
        oracle_correct += int(oracle_is_correct)
        causal_cut_none += int(not causal_cut.selected)
        evaluations.append({
            "episode": episode,
            "candidate_event_ids": batch.event_ids.astype(int).tolist(),
            "candidate_roles_ground_truth_only": [event_role[int(event_id)] for event_id in batch.event_ids.tolist()],
            "causal_candidate_position": causal_index,
            "causal_event_id_ground_truth_only": causal_id,
            "all_parent_linked": bool(np.all(batch.parent_count == 1)),
            "dag_selected_event_id": intact.selected_event_id,
            "dag_reason": intact.reason,
            "dag_scores": intact_map,
            "token_linear_selected_event_id": linear.selected_event_id,
            "token_linear_scores": _score_map(linear),
            "oracle_conditioned_token_linear_scores": oracle_scores.astype(float).tolist(),
            "permutation_invariant": permuted.selected_event_id == intact.selected_event_id and all(abs(intact_map[key] - permuted_map[key]) <= 1e-10 for key in intact_map),
            "token_orthogonal_recoding_invariant": token_recoded.selected_event_id == intact.selected_event_id and all(abs(intact_map[key] - token_map[key]) <= 3e-6 for key in intact_map),
            "fact_orthogonal_recoding_invariant": fact_recoded.selected_event_id == intact.selected_event_id and all(abs(intact_map[key] - fact_map[key]) <= 3e-6 for key in intact_map),
            "event_id_affine_recoding_invariant": id_recoded.selected_event_id - 1_000_000_000 == intact.selected_event_id and all(abs(intact_map[key] - id_map[key]) <= 1e-10 for key in intact_map),
            "causal_candidate_cut_selected": causal_cut.selected,
            "causal_candidate_cut_reason": causal_cut.reason,
            "pairwise_token_cosine_min": float(np.min(cosines)),
        })

    relation_correlations = [
        float(np.mean(_TRAINING_RELATION_SIGN[:, role] * _TRAINING_CONSEQUENCE))
        for role in range(CANDIDATES_PER_EPISODE)
    ]
    checks = {
        "evaluation_episode_count": len(evaluations),
        "dag_top1_correct_count": dag_correct,
        "r4_token_linear_top1_correct_count": linear_correct,
        "oracle_conditioned_token_linear_top1_correct_count": oracle_correct,
        "causal_candidate_position_covers_all_five_slots": sorted(item["causal_candidate_position"] for item in evaluations) == list(range(5)),
        "all_five_candidates_parent_linked": all(item["all_parent_linked"] for item in evaluations),
        "candidate_permutation_invariant": all(item["permutation_invariant"] for item in evaluations),
        "token_orthogonal_recoding_invariant": all(item["token_orthogonal_recoding_invariant"] for item in evaluations),
        "fact_orthogonal_recoding_invariant": all(item["fact_orthogonal_recoding_invariant"] for item in evaluations),
        "event_id_affine_recoding_invariant": all(item["event_id_affine_recoding_invariant"] for item in evaluations),
        "causal_candidate_cut_none_count": causal_cut_none,
        "minimum_pairwise_token_cosine": float(min(all_cosines)),
        "training_relation_consequence_correlations": relation_correlations,
    }
    gate_pass = bool(
        dag_correct == EVALUATION_EPISODES
        and linear_correct < EVALUATION_EPISODES
        and oracle_correct < EVALUATION_EPISODES
        and checks["candidate_permutation_invariant"]
        and checks["token_orthogonal_recoding_invariant"]
        and checks["fact_orthogonal_recoding_invariant"]
        and checks["event_id_affine_recoding_invariant"]
        and causal_cut_none == EVALUATION_EPISODES
    )
    report = {
        "schema": SCHEMA,
        "stage": "SG-11R5",
        "formal_evidence": False,
        "scorer_schema": RUNTIME_DAG_CREDIT_SCORER_SCHEMA,
        "scorer": dag_scorer_audit_payload(),
        "candidate_space_task_difficulty_shortcut_audit": audit_payload(),
        "frozen_parameters": {
            "task_seed": TASK_SEED,
            "training_episodes": TRAINING_EPISODES,
            "evaluation_episodes": EVALUATION_EPISODES,
            "candidates_per_episode": CANDIDATES_PER_EPISODE,
            "relation_bits": RELATION_BITS,
            "common_context": COMMON_CONTEXT,
            "input_scale": INPUT_SCALE,
            "min_score": MIN_SCORE,
            "min_margin": MIN_MARGIN,
            "linear_ridge": LINEAR_RIDGE,
        },
        "evaluations": evaluations,
        "checks": checks,
        "authorization": {
            "dag_conditioned_read_only_scoring_substrate": dag_correct == EVALUATION_EPISODES,
            "token_only_linear_baseline_insufficient_on_frozen_holdout": linear_correct < EVALUATION_EPISODES and oracle_correct < EVALUATION_EPISODES,
            "causal_cut_no_fallback_qualified": causal_cut_none == EVALUATION_EPISODES,
            "r5_gate_qualified": gate_pass,
            "general_causal_attribution": False,
            "nonlinear_token_only_shortcuts_ruled_out": False,
            "automatic_runtime_credit_owner": False,
            "sg11c_live_write_requalification": False,
            "ordinary_runtime_behavioral_learning": False,
        },
        "claim_boundary": (
            "R5 can qualify only a read-only relational scoring substrate when the "
            "token-linear baselines fail and every frozen invariance/cut control passes. "
            "Failure of causal-cut no-fallback is a negative result and blocks the R5 gate; "
            "no threshold/seed/task rescue is authorized in this protocol."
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
