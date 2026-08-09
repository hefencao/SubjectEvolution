"""SG-11R5 DAG-conditioned historical credit scoring over runtime-owned history.

The scorer remains read-only and outside automatic Subject VM activation.  Unlike
SG-11R4, candidate evidence is an ordered parent->child ThoughtEvent relation,
not the child token alone.  Parent identity and content are revalidated against
the runtime-owned ThoughtEvent arena and committed trace before use.

This is a relational mechanism substrate, not general causal identification.
A bilinear edge model can solve the frozen R5 panel; nonlinear token-only
shortcuts, automatic activation, write aggregation, and behavior remain separate
qualification gates.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .attribution_candidates import (
    HISTORICAL_ATTRIBUTION_CANDIDATE_SCHEMA,
    SubjectVMHistoricalAttributionCandidateBatch,
)
from .modulation import objective_fact_vector
from .thought_event import SubjectVMThoughtEventArena
from .trace import SubjectVMTraceStorage

RUNTIME_DAG_CREDIT_SCORER_SCHEMA = "se-subject-vm-runtime-dag-credit-scorer-sg11r5-v1"


@dataclass(frozen=True)
class SubjectVMRuntimeDAGCreditSelection:
    schema: str
    requested: bool
    selected: bool
    selected_event_id: int
    candidate_event_ids: np.ndarray
    candidate_scores: np.ndarray
    candidate_edge_valid: np.ndarray
    training_outcome_count: int
    training_edge_pair_count: int
    min_score: float
    min_margin: float
    reason: str
    live_write_authorized: bool = False


def _immutable_copy(value: np.ndarray) -> np.ndarray:
    result = np.asarray(value).copy()
    result.setflags(write=False)
    return result


def _normalized(value: np.ndarray) -> np.ndarray | None:
    vector = np.asarray(value, dtype=np.float64)
    if vector.ndim != 1 or np.any(~np.isfinite(vector)):
        raise ValueError("SG-11R5 vectors must be finite one-dimensional arrays")
    norm = float(np.linalg.norm(vector))
    if norm <= 1e-12:
        return None
    return vector / norm


def _trace_fact_vector(trace: SubjectVMTraceStorage, row: int, slot: int) -> np.ndarray:
    return objective_fact_vector(
        objective_delta=trace.objective_delta[row, slot],
        resource_delta=trace.resolution_resource_delta[row, slot],
        internal_resource_delta=trace.resolution_internal_resource_delta[row, slot],
        energy_cost=float(trace.resolution_energy_cost[row, slot]),
    )


def _unique_slot(valid: np.ndarray, ids: np.ndarray, event_id: int, *, owner: str) -> int:
    slots = np.flatnonzero(valid & (ids == np.uint64(event_id)))
    if slots.size != 1:
        raise ValueError(f"SG-11R5 {owner} event identity must resolve exactly once")
    return int(slots[0])


def _chronological_slots(trace: SubjectVMTraceStorage, row: int) -> np.ndarray:
    slots = np.flatnonzero(trace.event_valid[row])
    if slots.size == 0:
        return slots
    ticks = trace.event_tick[row, slots]
    if np.unique(ticks).size != ticks.size:
        raise ValueError("SG-11R5 requires unique committed event ticks per subject")
    return slots[np.argsort(ticks, kind="stable")]


def _arena_slot(arena: SubjectVMThoughtEventArena, row: int, event_id: int) -> int:
    return _unique_slot(
        arena.event_valid[row], arena.event_id[row], event_id, owner="ThoughtEvent"
    )


def _trace_slot(trace: SubjectVMTraceStorage, row: int, event_id: int) -> int:
    return _unique_slot(trace.event_valid[row], trace.event_id[row], event_id, owner="trace")


def _validate_runtime_pair(
    trace: SubjectVMTraceStorage,
    arena: SubjectVMThoughtEventArena,
    *,
    row: int,
    event_id: int,
) -> tuple[int, int]:
    trace_slot = _trace_slot(trace, row, event_id)
    arena_slot = _arena_slot(arena, row, event_id)
    if int(trace.event_tick[row, trace_slot]) != int(arena.event_tick[row, arena_slot]):
        raise ValueError("SG-11R5 trace/arena event tick provenance mismatch")
    if not np.allclose(
        trace.thought_token[row, trace_slot], arena.token[row, arena_slot], rtol=1e-5, atol=1e-6
    ):
        raise ValueError("SG-11R5 trace/arena ThoughtEvent token provenance mismatch")
    return trace_slot, arena_slot


def _validate_candidate_batch(
    trace: SubjectVMTraceStorage,
    arena: SubjectVMThoughtEventArena,
    candidates: SubjectVMHistoricalAttributionCandidateBatch,
    *,
    row: int,
    query_tick: int,
    min_delay_ticks: int,
    max_delay_ticks: int,
) -> None:
    if candidates.schema != HISTORICAL_ATTRIBUTION_CANDIDATE_SCHEMA:
        raise ValueError("SG-11R5 requires canonical runtime candidate schema")
    if int(candidates.row) != row:
        raise ValueError("SG-11R5 candidate row must match runtime subject row")
    count = int(candidates.candidate_count)
    arrays = (
        candidates.event_ticks,
        candidates.delay_ticks,
        candidates.tokens,
        candidates.parent_count,
        candidates.parent_event_ids,
        candidates.parent_weights,
    )
    if any(int(np.asarray(value).shape[0]) != count for value in arrays):
        raise ValueError("SG-11R5 candidate batch arrays must share candidate count")
    if np.unique(np.asarray(candidates.event_ids, dtype=np.uint64)).size != count:
        raise ValueError("SG-11R5 candidate event identities must be unique")

    for index, raw_event_id in enumerate(candidates.event_ids.tolist()):
        event_id = int(raw_event_id)
        trace_slot, arena_slot = _validate_runtime_pair(
            trace, arena, row=row, event_id=event_id
        )
        event_tick = int(trace.event_tick[row, trace_slot])
        delay = query_tick - event_tick
        if int(candidates.event_ticks[index]) != event_tick:
            raise ValueError("SG-11R5 candidate tick must match committed provenance")
        if int(candidates.delay_ticks[index]) != delay:
            raise ValueError("SG-11R5 candidate delay metadata must match committed provenance")
        if delay < min_delay_ticks or delay > max_delay_ticks:
            raise ValueError("SG-11R5 candidate lies outside frozen delay window")
        if not np.allclose(candidates.tokens[index], trace.thought_token[row, trace_slot], rtol=1e-5, atol=1e-6):
            raise ValueError("SG-11R5 candidate token must match committed trace provenance")
        if int(candidates.parent_count[index]) != int(arena.parent_count[row, arena_slot]):
            raise ValueError("SG-11R5 candidate parent count must match runtime arena provenance")
        if not np.array_equal(candidates.parent_event_ids[index], arena.parent_event_id[row, arena_slot]):
            raise ValueError("SG-11R5 candidate parent IDs must match runtime arena provenance")
        if not np.allclose(candidates.parent_weights[index], arena.parent_weight[row, arena_slot], rtol=1e-6, atol=1e-7):
            raise ValueError("SG-11R5 candidate parent weights must match runtime arena provenance")


def _training_token_center(
    trace: SubjectVMTraceStorage,
    *,
    row: int,
    cutoff_tick: int,
) -> np.ndarray:
    slots = np.flatnonzero(trace.event_valid[row] & (trace.event_tick[row] < int(cutoff_tick)))
    if slots.size == 0:
        return np.zeros(trace.token_width, dtype=np.float64)
    return np.mean(np.asarray(trace.thought_token[row, slots], dtype=np.float64), axis=0)


def _edge_feature(
    trace: SubjectVMTraceStorage,
    arena: SubjectVMThoughtEventArena,
    *,
    row: int,
    child_event_id: int,
    token_center: np.ndarray,
) -> np.ndarray | None:
    child_trace_slot, child_arena_slot = _validate_runtime_pair(
        trace, arena, row=row, event_id=child_event_id
    )
    if int(arena.parent_count[row, child_arena_slot]) != 1:
        return None
    parent_event_id = int(arena.parent_event_id[row, child_arena_slot, 0])
    if parent_event_id == 0 or float(arena.parent_weight[row, child_arena_slot, 0]) == 0.0:
        return None
    parent_trace_slot, _ = _validate_runtime_pair(
        trace, arena, row=row, event_id=parent_event_id
    )
    parent = _normalized(
        np.asarray(trace.thought_token[row, parent_trace_slot], dtype=np.float64) - token_center
    )
    child = _normalized(
        np.asarray(trace.thought_token[row, child_trace_slot], dtype=np.float64) - token_center
    )
    if parent is None or child is None:
        return None
    return np.outer(parent, child)


def score_runtime_dag_historical_attribution_candidates(
    trace: SubjectVMTraceStorage,
    arena: SubjectVMThoughtEventArena,
    candidates: SubjectVMHistoricalAttributionCandidateBatch,
    *,
    consequence_event_id: int,
    min_delay_ticks: int = 1,
    max_delay_ticks: int = 5,
    min_training_outcomes: int = 8,
    min_score: float = 0.10,
    min_margin: float = 0.05,
    training_before_tick: int | None = None,
) -> SubjectVMRuntimeDAGCreditSelection:
    """Score candidates by learned parent->child ThoughtEvent relation.

    Every non-zero historical objective outcome contributes equal total weight
    over all parent-linked candidates in the same delay window.  The learned
    association is a bilinear edge tensor crossed with the objective-fact
    direction.  Candidate order, event-ID magnitude, exact delay, role labels,
    and parent edge weight magnitude are not score features.
    """
    if not isinstance(trace, SubjectVMTraceStorage):
        raise TypeError("SG-11R5 requires SubjectVMTraceStorage")
    if not isinstance(arena, SubjectVMThoughtEventArena):
        raise TypeError("SG-11R5 requires SubjectVMThoughtEventArena")
    row = int(candidates.row)
    trace._rows(np.asarray([row], dtype=np.int32))
    arena._rows(np.asarray([row], dtype=np.int32))
    minimum = int(min_delay_ticks)
    maximum = int(max_delay_ticks)
    if minimum < 1 or maximum < minimum:
        raise ValueError("SG-11R5 delay window is invalid")
    if int(min_training_outcomes) < 2:
        raise ValueError("SG-11R5 requires at least two training outcomes")
    if not 0.0 <= float(min_score) <= 1.0 or not 0.0 <= float(min_margin) <= 1.0:
        raise ValueError("SG-11R5 score thresholds must be in [0, 1]")

    query_slot = _trace_slot(trace, row, int(consequence_event_id))
    query_tick = int(trace.event_tick[row, query_slot])
    if int(candidates.tick) != query_tick:
        raise ValueError("SG-11R5 candidate snapshot tick must equal query event tick")
    _validate_candidate_batch(
        trace,
        arena,
        candidates,
        row=row,
        query_tick=query_tick,
        min_delay_ticks=minimum,
        max_delay_ticks=maximum,
    )
    query_facts = _normalized(_trace_fact_vector(trace, row, query_slot))
    candidate_ids = _immutable_copy(candidates.event_ids)
    zero_scores = np.zeros(candidates.candidate_count, dtype=np.float64)
    zero_valid = np.zeros(candidates.candidate_count, dtype=bool)
    if query_facts is None:
        return SubjectVMRuntimeDAGCreditSelection(
            schema=RUNTIME_DAG_CREDIT_SCORER_SCHEMA,
            requested=False,
            selected=False,
            selected_event_id=0,
            candidate_event_ids=candidate_ids,
            candidate_scores=_immutable_copy(zero_scores),
            candidate_edge_valid=_immutable_copy(zero_valid),
            training_outcome_count=0,
            training_edge_pair_count=0,
            min_score=float(min_score),
            min_margin=float(min_margin),
            reason="zero-query-consequence",
        )

    cutoff = query_tick if training_before_tick is None else min(query_tick, int(training_before_tick))
    token_center = _training_token_center(trace, row=row, cutoff_tick=cutoff)
    chronological = _chronological_slots(trace, row)
    fact_width = int(query_facts.size)
    cross = np.zeros((trace.token_width, trace.token_width, fact_width), dtype=np.float64)
    training_outcomes = 0
    training_pairs = 0

    for outcome_slot in chronological.tolist():
        outcome_tick = int(trace.event_tick[row, outcome_slot])
        if outcome_tick >= cutoff:
            continue
        outcome_facts = _normalized(_trace_fact_vector(trace, row, outcome_slot))
        if outcome_facts is None:
            continue
        edges: list[np.ndarray] = []
        for candidate_slot in chronological.tolist():
            candidate_tick = int(trace.event_tick[row, candidate_slot])
            delay = outcome_tick - candidate_tick
            if minimum <= delay <= maximum:
                edge = _edge_feature(
                    trace,
                    arena,
                    row=row,
                    child_event_id=int(trace.event_id[row, candidate_slot]),
                    token_center=token_center,
                )
                if edge is not None:
                    edges.append(edge)
        if not edges:
            continue
        weight = 1.0 / float(len(edges))
        for edge in edges:
            cross += weight * edge[:, :, None] * outcome_facts
        training_outcomes += 1
        training_pairs += len(edges)

    scores = np.zeros(candidates.candidate_count, dtype=np.float64)
    valid = np.zeros(candidates.candidate_count, dtype=bool)
    if training_outcomes < int(min_training_outcomes):
        return SubjectVMRuntimeDAGCreditSelection(
            schema=RUNTIME_DAG_CREDIT_SCORER_SCHEMA,
            requested=True,
            selected=False,
            selected_event_id=0,
            candidate_event_ids=candidate_ids,
            candidate_scores=_immutable_copy(scores),
            candidate_edge_valid=_immutable_copy(valid),
            training_outcome_count=training_outcomes,
            training_edge_pair_count=training_pairs,
            min_score=float(min_score),
            min_margin=float(min_margin),
            reason="insufficient-training-outcomes",
        )

    cross /= float(training_outcomes)
    cross_norm = float(np.linalg.norm(cross))
    if cross_norm <= 1e-12:
        return SubjectVMRuntimeDAGCreditSelection(
            schema=RUNTIME_DAG_CREDIT_SCORER_SCHEMA,
            requested=True,
            selected=False,
            selected_event_id=0,
            candidate_event_ids=candidate_ids,
            candidate_scores=_immutable_copy(scores),
            candidate_edge_valid=_immutable_copy(valid),
            training_outcome_count=training_outcomes,
            training_edge_pair_count=training_pairs,
            min_score=float(min_score),
            min_margin=float(min_margin),
            reason="zero-training-association",
        )

    for index, raw_event_id in enumerate(candidates.event_ids.tolist()):
        edge = _edge_feature(
            trace,
            arena,
            row=row,
            child_event_id=int(raw_event_id),
            token_center=token_center,
        )
        if edge is None:
            continue
        predicted_facts = np.tensordot(edge, cross, axes=([0, 1], [0, 1]))
        scores[index] = float(
            np.clip(float(np.dot(predicted_facts, query_facts) / cross_norm), -1.0, 1.0)
        )
        valid[index] = True

    qualified = np.flatnonzero(valid)
    selected_index: int | None = None
    if qualified.size == 0:
        reason = "no-parent-linked-runtime-candidates"
    else:
        ranked = qualified[np.argsort(-scores[qualified], kind="stable")]
        best = int(ranked[0])
        best_score = float(scores[best])
        if best_score < float(min_score):
            reason = "no-qualified-candidate"
        else:
            runner = float(scores[int(ranked[1])]) if ranked.size > 1 else -1.0
            if best_score - runner < float(min_margin):
                reason = "ambiguous-margin"
            else:
                selected_index = best
                reason = "selected"

    return SubjectVMRuntimeDAGCreditSelection(
        schema=RUNTIME_DAG_CREDIT_SCORER_SCHEMA,
        requested=True,
        selected=selected_index is not None,
        selected_event_id=0 if selected_index is None else int(candidates.event_ids[selected_index]),
        candidate_event_ids=candidate_ids,
        candidate_scores=_immutable_copy(scores),
        candidate_edge_valid=_immutable_copy(valid),
        training_outcome_count=training_outcomes,
        training_edge_pair_count=training_pairs,
        min_score=float(min_score),
        min_margin=float(min_margin),
        reason=reason,
        live_write_authorized=False,
    )


def audit_payload() -> dict[str, object]:
    return {
        "schema": RUNTIME_DAG_CREDIT_SCORER_SCHEMA,
        "candidate_membership_source": "runtime-owned-ThoughtEvent-candidate-batch",
        "candidate_and_parent_provenance_revalidated_against_runtime": True,
        "training_history_source": "committed-SubjectVM-trace-plus-ThoughtEvent-parent-DAG",
        "candidate_names_or_roles_accepted": False,
        "candidate_array_position_scored": False,
        "event_id_numeric_value_scored": False,
        "exact_tick_or_delay_scored": False,
        "parent_edge_weight_magnitude_scored": False,
        "parent_child_relation_scored": True,
        "model_family": "centered-bilinear-parent-child-edge-x-objective-fact",
        "token_only_linear_model": False,
        "automatic_activation_owner": False,
        "live_write_authorized": False,
    }


__all__ = [
    "RUNTIME_DAG_CREDIT_SCORER_SCHEMA",
    "SubjectVMRuntimeDAGCreditSelection",
    "audit_payload",
    "score_runtime_dag_historical_attribution_candidates",
]
