"""Bounded delayed content-address candidates for Subject VM Stage 3B-2."""
from __future__ import annotations

from dataclasses import dataclass
from functools import cmp_to_key
from typing import Iterable

import numpy as np

from .config import SubjectVMAssociationConfig

ASSOCIATION_REASON_CODES = {
    "not-requested": 0,
    "zero-query": 1,
    "no-candidate": 2,
    "zero-candidate": 3,
    "below-threshold": 4,
    "assigned": 5,
}
ASSOCIATION_REASON_NAMES = tuple(
    name for name, _ in sorted(ASSOCIATION_REASON_CODES.items(), key=lambda item: item[1])
)


@dataclass(frozen=True)
class SubjectVMTokenSimilarityCandidate:
    """One value-neutral token-address candidate produced by shared cosine math."""

    slot: int
    similarity: float
    event_tick: int
    event_id: int
    cognition_ordinal: int = 0


@dataclass(frozen=True)
class SubjectVMDelayedAssociationCandidate:
    """One bounded association result with up to two selected references.

    The scalar ``associated_*`` fields remain the primary reference used by
    legacy readers. ``selected_*`` records the complete bounded allocation for
    experiment-only multi-candidate studies. Similarity is address evidence
    only and is never interpreted as value or used as proposal strength.
    """

    requested: bool
    assigned: bool
    associated_event_id: int = 0
    associated_event_tick: int = -1
    delay_ticks: int = 0
    similarity: float = 0.0
    reason: str = "not-requested"
    selected_event_ids: tuple[int, ...] = ()
    selected_event_ticks: tuple[int, ...] = ()
    selected_delay_ticks: tuple[int, ...] = ()
    selected_similarities: tuple[float, ...] = ()
    evaluated_candidate_count: int = 0
    above_threshold_candidate_count: int = 0

    @property
    def selected_count(self) -> int:
        return len(self.selected_event_ids)


def _candidate_order(tie_break: str):
    def compare(
        left: tuple[float, int, int, int, int],
        right: tuple[float, int, int, int, int],
    ) -> int:
        left_score, left_tick, left_ordinal, left_event_id, _ = left
        right_score, right_tick, right_ordinal, right_event_id, _ = right
        if not np.isclose(left_score, right_score, rtol=0.0, atol=1e-12):
            return -1 if left_score > right_score else 1
        if left_tick != right_tick:
            if tie_break == "latest":
                return -1 if left_tick > right_tick else 1
            return -1 if left_tick < right_tick else 1
        if left_ordinal != right_ordinal:
            if tie_break == "latest":
                return -1 if left_ordinal > right_ordinal else 1
            return -1 if left_ordinal < right_ordinal else 1
        if left_event_id != right_event_id:
            return -1 if left_event_id < right_event_id else 1
        return 0

    return cmp_to_key(compare)


def rank_token_similarity_candidates(
    *,
    query_token: np.ndarray,
    historical_tokens: np.ndarray,
    event_valid: np.ndarray,
    event_ticks: np.ndarray,
    event_ids: np.ndarray,
    event_ordinals: np.ndarray | None = None,
    coordinate_mask: np.ndarray | None = None,
    excluded_token_ports: Iterable[int] = (),
    tie_break: str = "latest",
) -> tuple[SubjectVMTokenSimilarityCandidate, ...]:
    """Rank historical tokens with the existing value-neutral cosine contract.

    ``coordinate_mask`` is part of the address query, not a semantic concept
    label.  Excluded/control coordinates are removed from both query and
    candidates so a request/proposal/control value cannot improve its own
    similarity.  ``event_id`` and ``event_tick`` are deterministic tie-break
    metadata only; neither contributes to similarity or value.
    """
    if tie_break not in {"latest", "oldest"}:
        raise ValueError("subject_vm token similarity tie_break must be latest or oldest")
    query = np.asarray(query_token, dtype=np.float64)
    if query.ndim != 1:
        raise ValueError("subject_vm token similarity query must be one-dimensional")
    if np.any(~np.isfinite(query)):
        raise ValueError("subject_vm token similarity query must be finite")
    candidates = np.asarray(historical_tokens, dtype=np.float64)
    if candidates.ndim != 2 or candidates.shape[1] != query.size:
        raise ValueError("subject_vm token similarity candidate shape mismatch")
    valid = np.asarray(event_valid, dtype=bool)
    ticks = np.asarray(event_ticks, dtype=np.int64)
    ids = np.asarray(event_ids, dtype=np.uint64)
    ordinals = (
        np.zeros(valid.shape, dtype=np.uint8)
        if event_ordinals is None
        else np.asarray(event_ordinals, dtype=np.uint8)
    )
    if valid.shape != (candidates.shape[0],) or ticks.shape != valid.shape or ids.shape != valid.shape or ordinals.shape != valid.shape:
        raise ValueError("subject_vm token similarity event metadata shape mismatch")

    if coordinate_mask is None:
        mask = np.ones(query.size, dtype=bool)
    else:
        mask = np.asarray(coordinate_mask, dtype=bool).copy()
        if mask.shape != (query.size,):
            raise ValueError("subject_vm token similarity coordinate mask shape mismatch")
    for raw_port in excluded_token_ports:
        port = int(raw_port)
        if port < 0 or port >= query.size:
            raise ValueError("subject_vm token similarity excluded port is outside token width")
        mask[port] = False

    masked_query = np.where(mask, query, 0.0)
    query_norm = float(np.linalg.norm(masked_query))
    if query_norm == 0.0:
        return ()

    scored: list[tuple[float, int, int, int, int]] = []
    for slot in np.flatnonzero(valid).tolist():
        candidate = np.where(mask, candidates[slot], 0.0)
        candidate_norm = float(np.linalg.norm(candidate))
        if candidate_norm == 0.0:
            continue
        score = float(np.dot(masked_query, candidate) / (query_norm * candidate_norm))
        score = float(np.clip(score, -1.0, 1.0))
        scored.append((score, int(ticks[slot]), int(ordinals[slot]), int(ids[slot]), int(slot)))
    scored.sort(key=_candidate_order(tie_break))
    return tuple(
        SubjectVMTokenSimilarityCandidate(
            slot=int(slot),
            similarity=float(score),
            event_tick=int(event_tick),
            event_id=int(event_id),
            cognition_ordinal=int(cognition_ordinal),
        )
        for score, event_tick, cognition_ordinal, event_id, slot in scored
    )


def select_delayed_association_candidate(
    *,
    cfg: SubjectVMAssociationConfig,
    tie_break: str = "latest",
    candidate_limit: int = 1,
    current_tick: int,
    current_token: np.ndarray,
    event_valid: np.ndarray,
    event_ids: np.ndarray,
    event_ticks: np.ndarray,
    historical_tokens: np.ndarray,
    excluded_slot: int,
    excluded_token_ports: Iterable[int] = (),
) -> SubjectVMDelayedAssociationCandidate:
    """Select a deterministic bounded historical-token allocation.

    Request and optional downstream-control coordinates are excluded from both
    query and candidate vectors. Therefore a request/proposal gate cannot
    improve its own content-address score. ``candidate_limit=1`` preserves the
    historical single-winner contract. ``candidate_limit=2`` selects at most
    the first two address candidates under the same score and time ordering;
    downstream code combines their objective facts with equal weights into one
    proposal, preserving the one-proposal and one-event-delta budget.
    """
    if tie_break not in {"latest", "oldest"}:
        raise ValueError("subject_vm association tie_break must be latest or oldest")
    if int(candidate_limit) not in {1, 2}:
        raise ValueError("subject_vm association candidate_limit must be one or two")
    token = np.asarray(current_token, dtype=np.float64)
    if np.any(~np.isfinite(token)):
        raise ValueError("subject_vm association token must be finite")
    request = float(token[int(cfg.request_token_port)])
    if request < float(cfg.request_threshold):
        return SubjectVMDelayedAssociationCandidate(requested=False, assigned=False)

    query_mask = np.ones(token.size, dtype=bool)
    query_mask[int(cfg.request_token_port)] = False
    for raw_port in excluded_token_ports:
        port = int(raw_port)
        if port < 0 or port >= token.size:
            raise ValueError("subject_vm association excluded port is outside token width")
        query_mask[port] = False
    if float(np.linalg.norm(np.where(query_mask, token, 0.0))) == 0.0:
        return SubjectVMDelayedAssociationCandidate(
            requested=True, assigned=False, reason="zero-query"
        )

    valid = np.asarray(event_valid, dtype=bool).copy()
    ticks = np.asarray(event_ticks, dtype=np.int64)
    ids = np.asarray(event_ids, dtype=np.uint64)
    candidates = np.asarray(historical_tokens, dtype=np.float64)
    if valid.ndim != 1 or ticks.shape != valid.shape or ids.shape != valid.shape:
        raise ValueError("subject_vm association event metadata shape mismatch")
    if candidates.shape != (valid.size, token.size):
        raise ValueError("subject_vm association historical token shape mismatch")
    if 0 <= int(excluded_slot) < valid.size:
        valid[int(excluded_slot)] = False
    delays = int(current_tick) - ticks
    valid &= delays >= int(cfg.min_delay_ticks)
    valid &= delays <= int(cfg.max_delay_ticks)
    if not np.any(valid):
        return SubjectVMDelayedAssociationCandidate(
            requested=True, assigned=False, reason="no-candidate"
        )

    ranked = rank_token_similarity_candidates(
        query_token=token,
        historical_tokens=candidates,
        event_valid=valid,
        event_ticks=ticks,
        event_ids=ids,
        coordinate_mask=query_mask,
        tie_break=tie_break,
    )
    if not ranked:
        return SubjectVMDelayedAssociationCandidate(
            requested=True,
            assigned=False,
            reason="zero-candidate",
            evaluated_candidate_count=0,
            above_threshold_candidate_count=0,
        )

    best_score = float(ranked[0].similarity)
    eligible = [
        item for item in ranked
        if float(item.similarity) >= float(cfg.similarity_threshold)
    ]
    evaluated_count = int(len(ranked))
    above_threshold_count = int(len(eligible))
    if best_score < float(cfg.similarity_threshold):
        return SubjectVMDelayedAssociationCandidate(
            requested=True,
            assigned=False,
            similarity=best_score,
            reason="below-threshold",
            evaluated_candidate_count=evaluated_count,
            above_threshold_candidate_count=above_threshold_count,
        )

    selected = eligible[: int(candidate_limit)]
    primary = selected[0]
    selected_event_ids = tuple(int(item.event_id) for item in selected)
    selected_event_ticks = tuple(int(item.event_tick) for item in selected)
    selected_delays = tuple(int(current_tick) - int(item.event_tick) for item in selected)
    selected_similarities = tuple(float(item.similarity) for item in selected)
    return SubjectVMDelayedAssociationCandidate(
        requested=True,
        assigned=True,
        associated_event_id=int(primary.event_id),
        associated_event_tick=int(primary.event_tick),
        delay_ticks=int(current_tick) - int(primary.event_tick),
        similarity=float(primary.similarity),
        reason="assigned",
        selected_event_ids=selected_event_ids,
        selected_event_ticks=selected_event_ticks,
        selected_delay_ticks=selected_delays,
        selected_similarities=selected_similarities,
        evaluated_candidate_count=evaluated_count,
        above_threshold_candidate_count=above_threshold_count,
    )


__all__ = [
    "ASSOCIATION_REASON_CODES",
    "ASSOCIATION_REASON_NAMES",
    "SubjectVMTokenSimilarityCandidate",
    "SubjectVMDelayedAssociationCandidate",
    "rank_token_similarity_candidates",
    "select_delayed_association_candidate",
]
