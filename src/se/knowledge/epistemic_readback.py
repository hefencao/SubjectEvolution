"""Receiver-local persistent ThoughtToken content selection for SubjectVM readback."""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np

from .epistemic_packet import TOKEN_WIDTH, dequantize_thought_token, quantize_thought_token
from .epistemic_storage import ThoughtTokenPayloadStore
from .storage import KnowledgeArena
from .types import ACQUISITION_TRANSFER


@dataclass(frozen=True)
class EpistemicReadbackSelectionBatch:
    tick: int
    rows: np.ndarray
    selected: np.ndarray
    local_content_ids: np.ndarray
    similarities: np.ndarray
    eligible_copy_counts: np.ndarray
    ranked_content_counts: np.ndarray


def _eligible_content_ids(
    arena: KnowledgeArena,
    store: ThoughtTokenPayloadStore,
    *,
    holder_subject_id: int,
    tick: int,
) -> list[int]:
    contents: list[int] = []
    for row in arena.rows_for_holder(int(holder_subject_id)):
        if not bool(arena.active[row]) or int(arena.created_tick[row]) >= int(tick):
            continue
        if int(arena.acquisition_kind[row]) != ACQUISITION_TRANSFER:
            continue
        copy_id = int(arena.copy_id[row])
        record = store.copy_provenance.get(copy_id)
        if record is None:
            continue
        content_id = int(arena.content_id[row])
        if record.local_content_id != content_id or record.holder_subject_id != int(holder_subject_id):
            raise AssertionError("epistemic readback copy/content authority drifted")
        if content_id not in store.payload_q:
            raise AssertionError("epistemic readback copy references missing payload")
        contents.append(content_id)
    return contents


def epistemic_readback_eligible_copy_counts(
    arena: KnowledgeArena,
    store: ThoughtTokenPayloadStore,
    *,
    holder_subject_ids: np.ndarray,
    tick: int,
) -> np.ndarray:
    holders = np.asarray(holder_subject_ids, dtype=np.uint64)
    return np.asarray([
        len(_eligible_content_ids(arena, store, holder_subject_id=int(holder), tick=int(tick)))
        for holder in holders.tolist()
    ], dtype=np.int64)


def select_epistemic_readback_contents(
    arena: KnowledgeArena,
    store: ThoughtTokenPayloadStore,
    *,
    rows: np.ndarray,
    holder_subject_ids: np.ndarray,
    tick: int,
    query_values: np.ndarray,
    requested: np.ndarray,
    similarity_threshold: float,
    excluded_content_ids: tuple[frozenset[int], ...] | None = None,
) -> EpistemicReadbackSelectionBatch:
    row_values = np.asarray(rows, dtype=np.int32)
    holders = np.asarray(holder_subject_ids, dtype=np.uint64)
    queries = np.asarray(query_values, dtype=np.float32)
    request = np.asarray(requested, dtype=bool)
    count = row_values.size
    if holders.shape != (count,) or queries.shape != (count, TOKEN_WIDTH) or request.shape != (count,):
        raise ValueError("epistemic readback selection inputs do not align")
    if excluded_content_ids is None:
        excluded_content_ids = tuple(frozenset() for _ in range(count))
    if len(excluded_content_ids) != count:
        raise ValueError("epistemic readback exclusions do not align")

    selected = np.zeros(count, dtype=bool)
    content_ids = np.zeros(count, dtype=np.uint64)
    similarities = np.zeros(count, dtype=np.float64)
    eligible_counts = np.zeros(count, dtype=np.int64)
    ranked_counts = np.zeros(count, dtype=np.int64)
    query_q = np.stack([quantize_thought_token(q) for q in queries]) if count else np.empty((0, TOKEN_WIDTH), dtype=np.int16)

    for out in range(count):
        if not request[out] or not np.any(query_q[out]):
            continue
        copies = _eligible_content_ids(
            arena, store, holder_subject_id=int(holders[out]), tick=int(tick)
        )
        eligible_counts[out] = len(copies)
        unique = sorted(set(copies) - set(excluded_content_ids[out]))
        ranked_counts[out] = len(unique)
        if not unique:
            continue
        left = query_q[out].astype(np.float64)
        left_norm = float(np.linalg.norm(left))
        if left_norm == 0.0:
            continue
        scored: list[tuple[float, int]] = []
        for content_id in unique:
            right = np.asarray(store.payload_q[content_id], dtype=np.int16).astype(np.float64)
            right_norm = float(np.linalg.norm(right))
            if right_norm == 0.0:
                continue
            score = float(np.dot(left, right) / (left_norm * right_norm))
            if score >= float(similarity_threshold):
                scored.append((score, int(content_id)))
        if not scored:
            continue
        best = max(score for score, _ in scored)
        winners = [content_id for score, content_id in scored if score == best]
        if len(winners) != 1:
            similarities[out] = best
            continue
        content_id = winners[0]
        selected[out] = True
        content_ids[out] = np.uint64(content_id)
        similarities[out] = best

    return EpistemicReadbackSelectionBatch(
        tick=int(tick), rows=row_values.copy(), selected=selected,
        local_content_ids=content_ids, similarities=similarities,
        eligible_copy_counts=eligible_counts, ranked_content_counts=ranked_counts,
    )


def materialize_epistemic_readback_tokens(
    store: ThoughtTokenPayloadStore,
    selection: EpistemicReadbackSelectionBatch,
    *,
    paid: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Decode selected payloads only for rows whose read+ingress stage is paid."""
    paid_mask = np.asarray(paid, dtype=bool)
    selected = np.asarray(selection.selected, dtype=bool)
    content_ids = np.asarray(selection.local_content_ids, dtype=np.uint64)
    count = int(selected.size)
    if paid_mask.shape != (count,):
        raise ValueError("epistemic readback materialization payment mask does not align")
    exposed = selected & paid_mask
    tokens = np.zeros((count, TOKEN_WIDTH), dtype=np.float32)
    for index in np.flatnonzero(exposed).tolist():
        content_id = int(content_ids[index])
        if content_id <= 0:
            raise ValueError("paid epistemic readback selection lacks content identity")
        tokens[index] = dequantize_thought_token(store.payload(content_id))
    return exposed, tokens


__all__ = [
    "EpistemicReadbackSelectionBatch",
    "epistemic_readback_eligible_copy_counts",
    "materialize_epistemic_readback_tokens",
    "select_epistemic_readback_contents",
]
