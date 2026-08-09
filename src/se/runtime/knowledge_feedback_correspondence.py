"""Experiment-only correspondence controls for legacy knowledge feedback.

The helper preserves the per-tick multiset of objective consequence vectors and
only changes which living carrier receives which vector as learning feedback.
It never changes world state, action resolution, stable IDs, or the ordinary
random streams used by the simulation.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ..random_api import RandomContext, Stream, uniform01


@dataclass(frozen=True)
class KnowledgeFeedbackCorrespondenceAudit:
    eligible_rows: int
    permuted_rows: int
    fixed_points: int


def shuffle_knowledge_feedback_correspondence(
    outcome_vectors: np.ndarray,
    *,
    stable_entity_ids: np.ndarray,
    seed: int,
    tick: int,
) -> tuple[np.ndarray, KnowledgeFeedbackCorrespondenceAudit]:
    """Return a deterministic within-tick derangement of feedback rows.

    For ``n > 1`` rows, carriers are ordered by a dedicated causal-intervention
    random stream and each carrier receives the previous carrier's consequence
    vector in that order.  The operation is therefore a derangement with zero
    fixed points while preserving the exact multiset of consequence vectors.
    The dedicated stream prevents the intervention from consuming or shifting
    ordinary world/action random draws.
    """

    vectors = np.asarray(outcome_vectors, dtype=np.float32)
    ids = np.asarray(stable_entity_ids, dtype=np.uint64)
    if vectors.ndim != 2:
        raise ValueError("knowledge feedback vectors must be a rank-2 matrix")
    if ids.shape != (vectors.shape[0],):
        raise ValueError("stable entity IDs must align with feedback rows")
    rows = int(vectors.shape[0])
    if rows <= 1:
        return vectors.copy(), KnowledgeFeedbackCorrespondenceAudit(
            eligible_rows=rows,
            permuted_rows=0,
            fixed_points=rows,
        )
    if np.unique(ids).size != rows or np.any(ids == 0):
        raise ValueError("feedback shuffle requires positive unique stable entity IDs")

    ctx = RandomContext(
        int(seed), int(tick), phase=97, stream=Stream.CAUSAL_INTERVENTION
    )
    keys = np.asarray(uniform01(ctx, ids, draw_index=0), dtype=np.float64)
    order = np.argsort(keys, kind="stable")
    donor_for_recipient = np.arange(rows, dtype=np.int32)
    donor_for_recipient[order] = np.roll(order, 1)
    fixed_points = int(np.count_nonzero(donor_for_recipient == np.arange(rows)))
    if fixed_points:
        raise AssertionError("cyclic feedback shuffle unexpectedly produced fixed points")
    shuffled = vectors[donor_for_recipient].copy()
    return shuffled, KnowledgeFeedbackCorrespondenceAudit(
        eligible_rows=rows,
        permuted_rows=rows,
        fixed_points=0,
    )


__all__ = [
    "KnowledgeFeedbackCorrespondenceAudit",
    "shuffle_knowledge_feedback_correspondence",
]
