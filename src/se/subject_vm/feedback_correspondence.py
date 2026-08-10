"""Experiment-only correspondence controls for Subject VM feedback.

Two interventions are intentionally distinct:

* holder-event derangement (FB-I4): move the complete settled Action +
  Objective-Fact feedback event to another holder.  This preserves the event's
  internal action-to-consequence pairing and therefore tests self-holder versus
  donor-event correspondence.
* consequence-only derangement (FB-I5 prerequisite): keep each holder's own
  settled event identity and actual sampled Action, while replacing only the
  Objective-Fact source fields with another holder's same-tick consequence.
  This preserves world/action settlement and the exact consequence multiset but
  cuts the holder Action/context -> consequence correspondence used by a
  reinforcement-like feedback loop.

Neither helper changes world state, ordinary random streams, graph structure,
physical cost, ThoughtEvent objective facts, or the authoritative objective
trace.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np

from ..random_api import RandomContext, Stream, uniform01
from .trace import SubjectVMObjectiveEventBatch

SUBJECT_VM_FEEDBACK_CORRESPONDENCE_SCHEMA = (
    "within-tick-subject-vm-feedback-event-derangement-v1"
)
SUBJECT_VM_FEEDBACK_CONSEQUENCE_CORRESPONDENCE_SCHEMA = (
    "within-tick-subject-vm-feedback-consequence-derangement-v1"
)


@dataclass(frozen=True)
class SubjectVMFeedbackCorrespondenceAudit:
    eligible_rows: int
    permuted_rows: int
    fixed_points: int


def _donor_derangement(
    *, stable_entity_ids: np.ndarray, seed: int, tick: int, phase: int
) -> tuple[np.ndarray, SubjectVMFeedbackCorrespondenceAudit]:
    ids = np.asarray(stable_entity_ids, dtype=np.uint64)
    count = int(ids.size)
    if ids.shape != (count,):
        raise ValueError("Subject VM feedback shuffle IDs must be a vector")
    if count <= 1:
        return np.arange(count, dtype=np.int32), SubjectVMFeedbackCorrespondenceAudit(
            eligible_rows=count,
            permuted_rows=0,
            fixed_points=count,
        )
    if np.unique(ids).size != count or np.any(ids == 0):
        raise ValueError("Subject VM feedback shuffle requires positive unique stable IDs")
    ctx = RandomContext(
        int(seed), int(tick), phase=int(phase), stream=Stream.CAUSAL_INTERVENTION
    )
    keys = np.asarray(uniform01(ctx, ids, draw_index=0), dtype=np.float64)
    order = np.argsort(keys, kind="stable")
    donor_for_recipient = np.arange(count, dtype=np.int32)
    donor_for_recipient[order] = np.roll(order, 1)
    fixed_points = int(
        np.count_nonzero(donor_for_recipient == np.arange(count, dtype=np.int32))
    )
    if fixed_points:
        raise AssertionError("Subject VM feedback cyclic derangement produced fixed points")
    return donor_for_recipient, SubjectVMFeedbackCorrespondenceAudit(
        eligible_rows=count,
        permuted_rows=count,
        fixed_points=0,
    )


def _validate_batch_identity(
    batch: SubjectVMObjectiveEventBatch,
    *, stable_entity_ids: np.ndarray,
    tick: int,
) -> None:
    ids = np.asarray(stable_entity_ids, dtype=np.uint64)
    rows = np.asarray(batch.rows, dtype=np.int32)
    if ids.shape != (int(rows.size),):
        raise ValueError("Subject VM feedback shuffle IDs must align with event rows")
    if int(batch.tick) != int(tick):
        raise ValueError("Subject VM feedback shuffle tick mismatch")


def shuffle_subject_vm_feedback_correspondence(
    batch: SubjectVMObjectiveEventBatch,
    *,
    stable_entity_ids: np.ndarray,
    seed: int,
    tick: int,
) -> tuple[SubjectVMObjectiveEventBatch, SubjectVMFeedbackCorrespondenceAudit]:
    """Derange complete settled feedback events among current holders.

    This is the frozen FB-I4 intervention.  The event ID moves with its actual
    Action and consequence fields, so the event's internal action-to-consequence
    pairing remains exact while the holder changes.
    """
    _validate_batch_identity(batch, stable_entity_ids=stable_entity_ids, tick=tick)
    donor, audit = _donor_derangement(
        stable_entity_ids=stable_entity_ids, seed=seed, tick=tick, phase=98
    )
    if audit.permuted_rows == 0:
        return batch, audit
    shuffled = replace(
        batch,
        event_ids=np.asarray(batch.event_ids, dtype=np.uint64)[donor].copy(),
        action_ids=np.asarray(batch.action_ids, dtype=np.int16)[donor].copy(),
        objective_delta=np.asarray(batch.objective_delta, dtype=np.float32)[donor].copy(),
        resolution_resource_delta=np.asarray(
            batch.resolution_resource_delta, dtype=np.float32
        )[donor].copy(),
        resolution_internal_resource_delta=np.asarray(
            batch.resolution_internal_resource_delta, dtype=np.float32
        )[donor].copy(),
        resolution_energy_cost=np.asarray(
            batch.resolution_energy_cost, dtype=np.float32
        )[donor].copy(),
    )
    return shuffled, audit


def shuffle_subject_vm_feedback_consequence_correspondence(
    batch: SubjectVMObjectiveEventBatch,
    *,
    stable_entity_ids: np.ndarray,
    seed: int,
    tick: int,
) -> tuple[SubjectVMObjectiveEventBatch, SubjectVMFeedbackCorrespondenceAudit]:
    """Derange only consequence source fields while retaining holder Action.

    Recipient rows, entity/subject ownership, event IDs and actual sampled
    Action IDs remain authoritative.  Only fields consumed by
    :func:`objective_fact_vector` are taken from another same-tick holder.  The
    exact consequence multiset is preserved and no ordinary random stream is
    consumed.
    """
    _validate_batch_identity(batch, stable_entity_ids=stable_entity_ids, tick=tick)
    donor, audit = _donor_derangement(
        stable_entity_ids=stable_entity_ids, seed=seed, tick=tick, phase=99
    )
    if audit.permuted_rows == 0:
        return batch, audit
    shuffled = replace(
        batch,
        # Deliberately preserve event_ids/action_ids and all holder identity.
        objective_delta=np.asarray(batch.objective_delta, dtype=np.float32)[donor].copy(),
        resolution_resource_delta=np.asarray(
            batch.resolution_resource_delta, dtype=np.float32
        )[donor].copy(),
        resolution_internal_resource_delta=np.asarray(
            batch.resolution_internal_resource_delta, dtype=np.float32
        )[donor].copy(),
        resolution_energy_cost=np.asarray(
            batch.resolution_energy_cost, dtype=np.float32
        )[donor].copy(),
    )
    return shuffled, audit


__all__ = [
    "SUBJECT_VM_FEEDBACK_CORRESPONDENCE_SCHEMA",
    "SUBJECT_VM_FEEDBACK_CONSEQUENCE_CORRESPONDENCE_SCHEMA",
    "SubjectVMFeedbackCorrespondenceAudit",
    "shuffle_subject_vm_feedback_correspondence",
    "shuffle_subject_vm_feedback_consequence_correspondence",
]
