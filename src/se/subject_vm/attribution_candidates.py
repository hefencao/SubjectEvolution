"""Read-only SG-11 historical candidate substrate over runtime-owned ThoughtEvents.

This module owns no credit score and is not called from activation.  It removes
experiment-side candidate membership by enumerating the complete bounded set
from a Subject VM ThoughtEvent arena while preserving real token/DAG metadata.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .thought_event import SubjectVMThoughtEventArena

HISTORICAL_ATTRIBUTION_CANDIDATE_SCHEMA = (
    "se-subject-vm-historical-attribution-candidates-sg11r3-v1"
)


@dataclass(frozen=True)
class SubjectVMHistoricalAttributionCandidateBatch:
    schema: str
    tick: int
    row: int
    event_ids: np.ndarray
    event_ticks: np.ndarray
    delay_ticks: np.ndarray
    tokens: np.ndarray
    parent_count: np.ndarray
    parent_event_ids: np.ndarray
    parent_weights: np.ndarray

    @property
    def candidate_count(self) -> int:
        return int(self.event_ids.size)


def _immutable_copy(value: np.ndarray) -> np.ndarray:
    result = np.asarray(value).copy()
    result.setflags(write=False)
    return result


def snapshot_runtime_historical_attribution_candidates(
    arena: SubjectVMThoughtEventArena,
    row: int,
    *,
    tick: int,
    min_delay_ticks: int = 1,
    max_delay_ticks: int | None = None,
) -> SubjectVMHistoricalAttributionCandidateBatch:
    """Enumerate every retained historical ThoughtEvent in the requested window.

    No semantic role, causal label, score, random sample, top-k filter, or ring
    slot is accepted or returned.  Event identity/tick remain provenance fields
    only and are forbidden as future causal-label features.
    """
    normalized = arena._rows(np.asarray([row], dtype=np.int32))
    subject_row = int(normalized[0])
    now = int(tick)
    minimum = int(min_delay_ticks)
    if now < 0:
        raise ValueError("subject_vm historical attribution tick must be non-negative")
    if minimum < 1:
        raise ValueError("subject_vm historical attribution min delay must be at least one tick")
    maximum = None if max_delay_ticks is None else int(max_delay_ticks)
    if maximum is not None and maximum < minimum:
        raise ValueError("subject_vm historical attribution max delay must cover min delay")

    delays = now - arena.event_tick[subject_row]
    mask = (
        arena.event_valid[subject_row]
        & (delays >= minimum)
        & (now <= arena.expiry_tick[subject_row])
    )
    if maximum is not None:
        mask &= delays <= maximum
    slots = np.flatnonzero(mask)
    if slots.size:
        # Deterministic only to remove storage-ring placement from the surface.
        # Numeric event-ID order is not an attribution feature.
        slots = slots[np.argsort(arena.event_id[subject_row, slots], kind="stable")]

    return SubjectVMHistoricalAttributionCandidateBatch(
        schema=HISTORICAL_ATTRIBUTION_CANDIDATE_SCHEMA,
        tick=now,
        row=subject_row,
        event_ids=_immutable_copy(arena.event_id[subject_row, slots]),
        event_ticks=_immutable_copy(arena.event_tick[subject_row, slots]),
        delay_ticks=_immutable_copy(delays[slots].astype(np.int64, copy=False)),
        tokens=_immutable_copy(arena.token[subject_row, slots]),
        parent_count=_immutable_copy(arena.parent_count[subject_row, slots]),
        parent_event_ids=_immutable_copy(arena.parent_event_id[subject_row, slots]),
        parent_weights=_immutable_copy(arena.parent_weight[subject_row, slots]),
    )
