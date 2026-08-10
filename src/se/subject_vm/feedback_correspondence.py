"""Experiment-only holder correspondence controls for Subject VM feedback.

The intervention preserves the exact within-tick multiset of settled feedback
content (actual sampled Action plus the 21D Objective-Fact source fields) and
only changes which subject row receives which complete feedback event.  It does
not alter world state, action resolution, Subject VM graph structure/cost, or
ordinary random streams.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np

from ..random_api import RandomContext, Stream, uniform01
from .trace import SubjectVMObjectiveEventBatch

SUBJECT_VM_FEEDBACK_CORRESPONDENCE_SCHEMA = "within-tick-subject-vm-feedback-event-derangement-v1"


@dataclass(frozen=True)
class SubjectVMFeedbackCorrespondenceAudit:
    eligible_rows: int
    permuted_rows: int
    fixed_points: int


def shuffle_subject_vm_feedback_correspondence(
    batch: SubjectVMObjectiveEventBatch,
    *,
    stable_entity_ids: np.ndarray,
    seed: int,
    tick: int,
) -> tuple[SubjectVMObjectiveEventBatch, SubjectVMFeedbackCorrespondenceAudit]:
    """Derange complete settled feedback events among current holders.

    For n>1, stable entity IDs are ordered by a dedicated causal-intervention
    stream and each recipient receives the previous donor's complete feedback
    content. Recipient row/entity/subject ownership remains unchanged.  The
    feedback event ID moves with its Action/consequence content so provenance
    continues to identify the donor objective event.
    """
    ids = np.asarray(stable_entity_ids, dtype=np.uint64)
    rows = np.asarray(batch.rows, dtype=np.int32)
    count = int(rows.size)
    if ids.shape != (count,):
        raise ValueError("Subject VM feedback shuffle IDs must align with event rows")
    if count <= 1:
        return batch, SubjectVMFeedbackCorrespondenceAudit(
            eligible_rows=count,
            permuted_rows=0,
            fixed_points=count,
        )
    if np.unique(ids).size != count or np.any(ids == 0):
        raise ValueError("Subject VM feedback shuffle requires positive unique stable IDs")
    if int(batch.tick) != int(tick):
        raise ValueError("Subject VM feedback shuffle tick mismatch")

    ctx = RandomContext(int(seed), int(tick), phase=98, stream=Stream.CAUSAL_INTERVENTION)
    keys = np.asarray(uniform01(ctx, ids, draw_index=0), dtype=np.float64)
    order = np.argsort(keys, kind="stable")
    donor_for_recipient = np.arange(count, dtype=np.int32)
    donor_for_recipient[order] = np.roll(order, 1)
    fixed_points = int(np.count_nonzero(donor_for_recipient == np.arange(count)))
    if fixed_points:
        raise AssertionError("Subject VM feedback cyclic derangement produced fixed points")

    donor = donor_for_recipient
    shuffled = replace(
        batch,
        event_ids=np.asarray(batch.event_ids, dtype=np.uint64)[donor].copy(),
        action_ids=np.asarray(batch.action_ids, dtype=np.int16)[donor].copy(),
        objective_delta=np.asarray(batch.objective_delta, dtype=np.float32)[donor].copy(),
        resolution_resource_delta=np.asarray(batch.resolution_resource_delta, dtype=np.float32)[donor].copy(),
        resolution_internal_resource_delta=np.asarray(batch.resolution_internal_resource_delta, dtype=np.float32)[donor].copy(),
        resolution_energy_cost=np.asarray(batch.resolution_energy_cost, dtype=np.float32)[donor].copy(),
    )
    return shuffled, SubjectVMFeedbackCorrespondenceAudit(
        eligible_rows=count,
        permuted_rows=count,
        fixed_points=0,
    )


__all__ = [
    "SUBJECT_VM_FEEDBACK_CORRESPONDENCE_SCHEMA",
    "SubjectVMFeedbackCorrespondenceAudit",
    "shuffle_subject_vm_feedback_correspondence",
]
