"""Role-neutral one-step action/consequence feedback for Subject VM.

FB-I1 deliberately stores only the latest settled event for each subject row:
the actual sampled Action as a one-hot coordinate plus the continuous
Objective-Fact vector already used elsewhere by Subject VM.  It is not a
reward, value estimate, causal label, predictor, or lifetime learning store.
The previous event can be read only on a strictly later activation tick and is
overwritten by the next settled event.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .config import (
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_EVENT_WIDTH,
    SUBJECT_VM_MODULATION_FACT_WIDTH,
)
from .modulation import objective_fact_vector
from .trace import SubjectVMObjectiveEventBatch


@dataclass(frozen=True)
class SubjectVMFeedbackIngressBatch:
    """One-step feedback values aligned to an activation row batch."""

    tick: int
    rows: np.ndarray
    selected: np.ndarray
    event_ids: np.ndarray
    event_ticks: np.ndarray
    action_ids: np.ndarray
    values: np.ndarray


def commit_latest_objective_feedback(
    storage: object,
    batch: SubjectVMObjectiveEventBatch,
) -> None:
    """Overwrite each row's one-step feedback carrier with a settled event."""
    rows = storage._rows(batch.rows)
    count = int(rows.size)
    event_ids = np.asarray(batch.event_ids, dtype=np.uint64)
    entity_ids = np.asarray(batch.entity_ids, dtype=np.uint64)
    subject_ids = np.asarray(batch.subject_ids, dtype=np.uint64)
    action_ids = np.asarray(batch.action_ids, dtype=np.int16)
    if event_ids.shape != (count,) or entity_ids.shape != (count,) or subject_ids.shape != (count,):
        raise ValueError("subject_vm feedback event identity batch shape mismatch")
    if action_ids.shape != (count,):
        raise ValueError("subject_vm feedback action batch shape mismatch")
    if np.any(event_ids == 0):
        raise ValueError("subject_vm feedback event IDs must be nonzero")
    if np.any(action_ids < 0) or np.any(action_ids >= SUBJECT_VM_FEEDBACK_ACTION_WIDTH):
        raise ValueError("subject_vm feedback action is outside the Action width")
    if not np.array_equal(storage.owner_entity_id[rows], entity_ids):
        raise ValueError("subject_vm feedback entity ownership is stale")
    if not np.array_equal(storage.owner_subject_id[rows], subject_ids):
        raise ValueError("subject_vm feedback subject ownership is stale")

    objective_delta = np.asarray(batch.objective_delta, dtype=np.float32)
    resource_delta = np.asarray(batch.resolution_resource_delta, dtype=np.float32)
    internal_delta = np.asarray(
        batch.resolution_internal_resource_delta, dtype=np.float32
    )
    energy_cost = np.asarray(batch.resolution_energy_cost, dtype=np.float32)
    if objective_delta.shape[0] != count or resource_delta.shape != (count, 4):
        raise ValueError("subject_vm feedback objective batch shape mismatch")
    if internal_delta.shape != (count, 4) or energy_cost.shape != (count,):
        raise ValueError("subject_vm feedback resolution batch shape mismatch")

    for index, row in enumerate(rows.tolist()):
        facts = objective_fact_vector(
            objective_delta=objective_delta[index],
            resource_delta=resource_delta[index],
            internal_resource_delta=internal_delta[index],
            energy_cost=float(energy_cost[index]),
        )
        storage.feedback_valid[row] = True
        storage.feedback_event_id[row] = event_ids[index]
        storage.feedback_event_tick[row] = np.int64(batch.tick)
        storage.feedback_action_id[row] = action_ids[index]
        storage.feedback_fact[row] = facts.astype(np.float32)


def read_latest_objective_feedback(
    storage: object,
    *,
    rows: np.ndarray,
    tick: int,
    fact_clip: float,
) -> SubjectVMFeedbackIngressBatch:
    """Read the latest settled event only when it strictly predates activation."""
    normalized = storage._rows(rows)
    if not np.isfinite(fact_clip) or float(fact_clip) <= 0.0:
        raise ValueError("subject_vm feedback fact_clip must be positive and finite")

    count = int(normalized.size)
    selected = np.zeros(count, dtype=bool)
    event_ids = np.zeros(count, dtype=np.uint64)
    event_ticks = np.full(count, -1, dtype=np.int64)
    action_ids = np.full(count, -1, dtype=np.int16)
    values = np.zeros((count, SUBJECT_VM_FEEDBACK_EVENT_WIDTH), dtype=np.float32)

    for index, row in enumerate(normalized.tolist()):
        if not bool(storage.feedback_valid[row]):
            continue
        event_tick = int(storage.feedback_event_tick[row])
        if event_tick >= int(tick):
            raise ValueError("subject_vm feedback event must strictly predate activation tick")
        event_id = int(storage.feedback_event_id[row])
        action_id = int(storage.feedback_action_id[row])
        if event_id <= 0 or not 0 <= action_id < SUBJECT_VM_FEEDBACK_ACTION_WIDTH:
            raise ValueError("subject_vm feedback carrier identity is invalid")
        facts = np.asarray(storage.feedback_fact[row], dtype=np.float32)
        if facts.shape != (SUBJECT_VM_MODULATION_FACT_WIDTH,) or np.any(~np.isfinite(facts)):
            raise ValueError("subject_vm feedback fact carrier is invalid")
        values[index, action_id] = np.float32(1.0)
        values[index, SUBJECT_VM_FEEDBACK_ACTION_WIDTH:] = np.clip(
            facts, -float(fact_clip), float(fact_clip)
        ).astype(np.float32)
        selected[index] = True
        event_ids[index] = np.uint64(event_id)
        event_ticks[index] = np.int64(event_tick)
        action_ids[index] = np.int16(action_id)

    return SubjectVMFeedbackIngressBatch(
        tick=int(tick),
        rows=normalized.copy(),
        selected=selected,
        event_ids=event_ids,
        event_ticks=event_ticks,
        action_ids=action_ids,
        values=values,
    )


__all__ = [
    "SubjectVMFeedbackIngressBatch",
    "commit_latest_objective_feedback",
    "read_latest_objective_feedback",
]
