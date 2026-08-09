"""SG-11R4 label-free historical credit scoring from runtime-owned history.

The scorer is deliberately read-only and has no live-write or behavior authority.
It derives a bounded cross-episode association model from committed Subject VM
trace history and scores the complete runtime-owned ThoughtEvent candidate batch
for one later objective event.  Candidate names, semantic roles, array position,
exact delay, and event-ID magnitude are not scoring features.

This is a mechanism substrate, not causal identification.  A linear association
model can still solve some constructed panels, so task difficulty and endogenous
activation remain separate qualification gates.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np

from .attribution_candidates import (
    HISTORICAL_ATTRIBUTION_CANDIDATE_SCHEMA,
    SubjectVMHistoricalAttributionCandidateBatch,
)
from .modulation import objective_fact_vector
from .trace import SubjectVMTraceStorage

RUNTIME_HISTORY_CREDIT_SCORER_SCHEMA = (
    "se-subject-vm-runtime-history-credit-scorer-sg11r4-v1"
)


@dataclass(frozen=True)
class SubjectVMRuntimeHistoryCreditSelection:
    schema: str
    requested: bool
    selected: bool
    selected_event_id: int
    candidate_event_ids: np.ndarray
    candidate_scores: np.ndarray
    training_outcome_count: int
    training_candidate_pair_count: int
    min_score: float
    min_margin: float
    reason: str
    live_write_authorized: bool = False


def _immutable_copy(value: np.ndarray) -> np.ndarray:
    result = np.asarray(value).copy()
    result.setflags(write=False)
    return result


def _normalized_vector(
    value: np.ndarray,
    *,
    excluded_coordinates: frozenset[int] = frozenset(),
) -> np.ndarray | None:
    vector = np.asarray(value, dtype=np.float64).copy()
    if vector.ndim != 1 or np.any(~np.isfinite(vector)):
        raise ValueError("SG-11R4 vectors must be finite one-dimensional arrays")
    for coordinate in excluded_coordinates:
        if coordinate < 0 or coordinate >= vector.size:
            raise ValueError("SG-11R4 excluded token coordinate is outside token width")
        vector[coordinate] = 0.0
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


def _chronological_slots(trace: SubjectVMTraceStorage, row: int) -> np.ndarray:
    normalized = trace._rows(np.asarray([row], dtype=np.int32))
    subject_row = int(normalized[0])
    slots = np.flatnonzero(trace.event_valid[subject_row])
    if slots.size == 0:
        return slots
    ticks = trace.event_tick[subject_row, slots]
    if np.unique(ticks).size != ticks.size:
        # A single subject ordinarily commits at most one objective event per
        # tick. Reject duplicate ticks instead of introducing event-ID or ring-
        # slot tie breaking into the scorer surface.
        raise ValueError("SG-11R4 requires unique committed event ticks per subject")
    return slots[np.argsort(ticks, kind="stable")]


def _lookup_query_slot(
    trace: SubjectVMTraceStorage,
    *,
    row: int,
    event_id: int,
) -> int:
    slots = np.flatnonzero(
        trace.event_valid[row]
        & (trace.event_id[row] == np.uint64(event_id))
    )
    if slots.size != 1:
        raise ValueError("SG-11R4 query event identity must resolve exactly once")
    return int(slots[0])


def _validate_candidate_batch_against_trace(
    trace: SubjectVMTraceStorage,
    candidates: SubjectVMHistoricalAttributionCandidateBatch,
    *,
    row: int,
    query_tick: int,
    min_delay_ticks: int,
    max_delay_ticks: int,
) -> None:
    """Reject helper-fabricated candidate membership/content.

    SG-11R4 accepts the R3 candidate-batch type for composition, but type shape
    alone is not provenance. Every supplied member must still resolve exactly
    once in the committed trace at the same tick with the same ThoughtEvent
    token. Subsets and permutations therefore remain valid interventions, while
    invented IDs/tokens or mismatched delay metadata cannot enter the scorer.
    """
    if candidates.schema != HISTORICAL_ATTRIBUTION_CANDIDATE_SCHEMA:
        raise ValueError("SG-11R4 requires the canonical runtime candidate schema")
    if int(candidates.row) != int(row):
        raise ValueError("SG-11R4 candidate row must match the trace subject row")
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
        raise ValueError("SG-11R4 candidate batch arrays must share candidate count")
    if np.unique(np.asarray(candidates.event_ids, dtype=np.uint64)).size != count:
        raise ValueError("SG-11R4 candidate event identities must be unique")

    for index, raw_event_id in enumerate(np.asarray(candidates.event_ids).tolist()):
        event_id = int(raw_event_id)
        slots = np.flatnonzero(
            trace.event_valid[row]
            & (trace.event_id[row] == np.uint64(event_id))
        )
        if slots.size != 1:
            raise ValueError("SG-11R4 candidate identity must resolve exactly once in trace")
        slot = int(slots[0])
        event_tick = int(trace.event_tick[row, slot])
        if int(candidates.event_ticks[index]) != event_tick:
            raise ValueError("SG-11R4 candidate tick must match committed trace provenance")
        delay = int(query_tick) - event_tick
        if int(candidates.delay_ticks[index]) != delay:
            raise ValueError("SG-11R4 candidate delay metadata must match committed trace")
        if delay < int(min_delay_ticks) or delay > int(max_delay_ticks):
            raise ValueError("SG-11R4 candidate lies outside the frozen delay window")
        if not np.allclose(
            np.asarray(candidates.tokens[index], dtype=np.float64),
            np.asarray(trace.thought_token[row, slot], dtype=np.float64),
            rtol=1e-5,
            atol=1e-6,
        ):
            raise ValueError("SG-11R4 candidate token must match committed trace provenance")


def score_runtime_historical_attribution_candidates(
    trace: SubjectVMTraceStorage,
    candidates: SubjectVMHistoricalAttributionCandidateBatch,
    *,
    consequence_event_id: int,
    min_delay_ticks: int = 1,
    max_delay_ticks: int = 5,
    min_training_outcomes: int = 4,
    min_score: float = 0.25,
    min_margin: float = 0.05,
    training_before_tick: int | None = None,
    excluded_token_ports: Iterable[int] = (),
) -> SubjectVMRuntimeHistoryCreditSelection:
    """Score a runtime-owned historical candidate set without role labels.

    Training uses only committed objective events strictly before the query and,
    for each non-zero objective fact vector, all preceding trace tokens in the
    same frozen delay window.  Each outcome contributes equal total weight
    regardless of candidate count.  The cross-covariance is then queried by the
    current objective fact direction.  Exact candidate delay, event identity,
    candidate array position, DAG position, and experiment role are never score
    inputs.

    The construction is invariant to a common orthogonal recoding of token
    coordinates and to an orthogonal recoding of objective-fact coordinates.
    It remains a linear association model; passing this scorer cannot establish
    general causal attribution or learning.
    """
    if not isinstance(trace, SubjectVMTraceStorage):
        raise TypeError("SG-11R4 requires SubjectVMTraceStorage")
    row = int(candidates.row)
    trace._rows(np.asarray([row], dtype=np.int32))
    minimum = int(min_delay_ticks)
    maximum = int(max_delay_ticks)
    if minimum < 1 or maximum < minimum:
        raise ValueError("SG-11R4 delay window is invalid")
    if int(min_training_outcomes) < 2:
        raise ValueError("SG-11R4 requires at least two training outcomes")
    if not 0.0 <= float(min_score) <= 1.0 or not 0.0 <= float(min_margin) <= 1.0:
        raise ValueError("SG-11R4 score thresholds must be in [0, 1]")
    excluded = frozenset(int(value) for value in excluded_token_ports)

    query_slot = _lookup_query_slot(
        trace, row=row, event_id=int(consequence_event_id)
    )
    query_tick = int(trace.event_tick[row, query_slot])
    if int(candidates.tick) != query_tick:
        raise ValueError("SG-11R4 candidate snapshot tick must equal query event tick")
    _validate_candidate_batch_against_trace(
        trace,
        candidates,
        row=row,
        query_tick=query_tick,
        min_delay_ticks=minimum,
        max_delay_ticks=maximum,
    )
    query_facts = _normalized_vector(_trace_fact_vector(trace, row, query_slot))
    if query_facts is None:
        return SubjectVMRuntimeHistoryCreditSelection(
            schema=RUNTIME_HISTORY_CREDIT_SCORER_SCHEMA,
            requested=False,
            selected=False,
            selected_event_id=0,
            candidate_event_ids=_immutable_copy(candidates.event_ids),
            candidate_scores=_immutable_copy(np.zeros(candidates.candidate_count, dtype=np.float64)),
            training_outcome_count=0,
            training_candidate_pair_count=0,
            min_score=float(min_score),
            min_margin=float(min_margin),
            reason="zero-query-consequence",
        )

    cutoff = query_tick
    if training_before_tick is not None:
        cutoff = min(cutoff, int(training_before_tick))
    chronological = _chronological_slots(trace, row)
    token_width = int(trace.token_width)
    fact_width = int(query_facts.size)
    cross = np.zeros((token_width, fact_width), dtype=np.float64)
    training_outcomes = 0
    training_pairs = 0

    for outcome_slot in chronological.tolist():
        outcome_tick = int(trace.event_tick[row, outcome_slot])
        if outcome_tick >= cutoff:
            continue
        outcome_facts = _normalized_vector(_trace_fact_vector(trace, row, outcome_slot))
        if outcome_facts is None:
            continue
        prior_slots: list[int] = []
        for candidate_slot in chronological.tolist():
            candidate_tick = int(trace.event_tick[row, candidate_slot])
            delay = outcome_tick - candidate_tick
            if minimum <= delay <= maximum:
                prior_slots.append(int(candidate_slot))
        normalized_tokens: list[np.ndarray] = []
        for candidate_slot in prior_slots:
            token = _normalized_vector(
                trace.thought_token[row, candidate_slot],
                excluded_coordinates=excluded,
            )
            if token is not None:
                normalized_tokens.append(token)
        if not normalized_tokens:
            continue
        outcome_weight = 1.0 / float(len(normalized_tokens))
        for token in normalized_tokens:
            cross += outcome_weight * np.outer(token, outcome_facts)
        training_outcomes += 1
        training_pairs += len(normalized_tokens)

    candidate_ids = _immutable_copy(candidates.event_ids)
    scores = np.zeros(candidates.candidate_count, dtype=np.float64)
    if training_outcomes < int(min_training_outcomes):
        return SubjectVMRuntimeHistoryCreditSelection(
            schema=RUNTIME_HISTORY_CREDIT_SCORER_SCHEMA,
            requested=True,
            selected=False,
            selected_event_id=0,
            candidate_event_ids=candidate_ids,
            candidate_scores=_immutable_copy(scores),
            training_outcome_count=training_outcomes,
            training_candidate_pair_count=training_pairs,
            min_score=float(min_score),
            min_margin=float(min_margin),
            reason="insufficient-training-outcomes",
        )

    cross /= float(training_outcomes)
    cross_norm = float(np.linalg.norm(cross))
    if cross_norm <= 1e-12:
        return SubjectVMRuntimeHistoryCreditSelection(
            schema=RUNTIME_HISTORY_CREDIT_SCORER_SCHEMA,
            requested=True,
            selected=False,
            selected_event_id=0,
            candidate_event_ids=candidate_ids,
            candidate_scores=_immutable_copy(scores),
            training_outcome_count=training_outcomes,
            training_candidate_pair_count=training_pairs,
            min_score=float(min_score),
            min_margin=float(min_margin),
            reason="zero-training-association",
        )

    for index, raw_token in enumerate(np.asarray(candidates.tokens)):
        token = _normalized_vector(raw_token, excluded_coordinates=excluded)
        if token is None:
            scores[index] = 0.0
            continue
        # Predictive alignment, not value: positive means this historical token
        # points through the learned cross-covariance toward the *observed*
        # current fact direction.  No objective coordinate is assigned utility.
        score = float(np.dot(token @ cross, query_facts) / cross_norm)
        scores[index] = float(np.clip(score, -1.0, 1.0))

    if scores.size == 0:
        reason = "no-runtime-candidates"
        selected_index = None
    else:
        order = np.argsort(-scores, kind="stable")
        best_index = int(order[0])
        best_score = float(scores[best_index])
        if best_score < float(min_score):
            reason = "no-qualified-candidate"
            selected_index = None
        else:
            runner_score = float(scores[int(order[1])]) if order.size > 1 else -1.0
            if best_score - runner_score < float(min_margin):
                reason = "ambiguous-margin"
                selected_index = None
            else:
                reason = "selected"
                selected_index = best_index

    return SubjectVMRuntimeHistoryCreditSelection(
        schema=RUNTIME_HISTORY_CREDIT_SCORER_SCHEMA,
        requested=True,
        selected=selected_index is not None,
        selected_event_id=(0 if selected_index is None else int(candidates.event_ids[selected_index])),
        candidate_event_ids=candidate_ids,
        candidate_scores=_immutable_copy(scores),
        training_outcome_count=training_outcomes,
        training_candidate_pair_count=training_pairs,
        min_score=float(min_score),
        min_margin=float(min_margin),
        reason=reason,
        live_write_authorized=False,
    )


def audit_payload() -> dict[str, object]:
    return {
        "schema": RUNTIME_HISTORY_CREDIT_SCORER_SCHEMA,
        "candidate_membership_source": "runtime-owned-ThoughtEvent-candidate-batch",
        "candidate_membership_revalidated_against_committed_trace": True,
        "candidate_token_revalidated_against_committed_trace": True,
        "training_history_source": "runtime-owned-committed-SubjectVMTraceStorage",
        "candidate_names_or_roles_accepted": False,
        "candidate_array_position_scored": False,
        "event_id_numeric_value_scored": False,
        "exact_tick_or_delay_scored": False,
        "parent_dag_scored": False,
        "current_objective_fact_is_scalar_reward": False,
        "association_sign_is_value_semantics": False,
        "linear_cross_covariance_model": True,
        "orthogonal_token_recoding_invariant_by_construction": True,
        "orthogonal_fact_recoding_invariant_by_construction": True,
        "live_write_authorized": False,
        "automatic_runtime_activation_owner": False,
    }


__all__ = [
    "RUNTIME_HISTORY_CREDIT_SCORER_SCHEMA",
    "SubjectVMRuntimeHistoryCreditSelection",
    "audit_payload",
    "score_runtime_historical_attribution_candidates",
]
