"""Branch-neutral live ThoughtEvent recall request contract."""
from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from .config import SubjectVMRecallRequestEmissionConfig
    from .trace import SubjectVMThoughtTokenBatch

SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA = (
    "partial-latent-token-cosine-query-v1"
)


@dataclass(frozen=True)
class SubjectVMThoughtEventRecallRequest:
    """One value-neutral request to the shared ThoughtEvent memory owner.

    ``request_source`` is provenance only. It must never alter selection
    semantics. ``query_coordinate_mask`` identifies which latent coordinates
    participate in address similarity; it does not name those coordinates or
    assign them goal/value semantics.
    """

    query_schema: str
    request_source: str
    requested: np.ndarray
    query_tokens: np.ndarray
    query_coordinate_mask: np.ndarray
    excluded_event_ids: np.ndarray | None = None

    def normalized(
        self,
        *,
        row_count: int,
        token_width: int,
    ) -> "SubjectVMThoughtEventRecallRequest":
        if self.query_schema != SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA:
            raise ValueError("unsupported subject_vm ThoughtEvent recall request query schema")
        source = str(self.request_source).strip()
        if not source:
            raise ValueError("subject_vm ThoughtEvent recall request_source must be non-empty")
        requested = np.asarray(self.requested, dtype=bool)
        tokens = np.asarray(self.query_tokens, dtype=np.float32)
        mask = np.asarray(self.query_coordinate_mask, dtype=bool)
        if requested.shape != (int(row_count),):
            raise ValueError("subject_vm ThoughtEvent recall requested mask shape mismatch")
        expected = (int(row_count), int(token_width))
        if tokens.shape != expected:
            raise ValueError("subject_vm ThoughtEvent recall query token shape mismatch")
        if mask.shape != expected:
            raise ValueError("subject_vm ThoughtEvent recall query coordinate mask shape mismatch")
        if np.any(~np.isfinite(tokens)):
            raise ValueError("subject_vm ThoughtEvent recall query tokens must be finite")
        excluded = (
            np.zeros(int(row_count), dtype=np.uint64)
            if self.excluded_event_ids is None
            else np.asarray(self.excluded_event_ids, dtype=np.uint64)
        )
        if excluded.shape != (int(row_count),):
            raise ValueError("subject_vm ThoughtEvent recall excluded event ids shape mismatch")
        return SubjectVMThoughtEventRecallRequest(
            query_schema=self.query_schema,
            request_source=source,
            requested=requested.copy(),
            query_tokens=tokens.copy(),
            query_coordinate_mask=mask.copy(),
            excluded_event_ids=excluded.copy(),
        )

    def subset(self, positions: np.ndarray) -> "SubjectVMThoughtEventRecallRequest":
        """Return a row-aligned subset without changing query semantics."""
        pos = np.asarray(positions, dtype=np.int32)
        if pos.ndim != 1:
            raise ValueError("subject_vm ThoughtEvent recall subset positions must be one-dimensional")
        count = int(np.asarray(self.requested).size)
        if np.any(pos < 0) or np.any(pos >= count) or np.unique(pos).size != pos.size:
            raise ValueError("subject_vm ThoughtEvent recall subset positions are invalid")
        normalized = self.normalized(
            row_count=count, token_width=int(np.asarray(self.query_tokens).shape[1])
        )
        return SubjectVMThoughtEventRecallRequest(
            query_schema=normalized.query_schema,
            request_source=normalized.request_source,
            requested=normalized.requested[pos].copy(),
            query_tokens=normalized.query_tokens[pos].copy(),
            query_coordinate_mask=normalized.query_coordinate_mask[pos].copy(),
            excluded_event_ids=normalized.excluded_event_ids[pos].copy(),
        )


@dataclass(frozen=True)
class SubjectVMCarriedRecallRequest:
    """One emitted Shared Recall request preserved for the next owner-matched activation."""

    source_tick: int
    rows: np.ndarray
    entity_ids: np.ndarray
    subject_ids: np.ndarray
    source_event_ids: np.ndarray
    request: SubjectVMThoughtEventRecallRequest

    def normalized(self, *, token_width: int) -> "SubjectVMCarriedRecallRequest":
        rows = np.asarray(self.rows, dtype=np.int32)
        entity_ids = np.asarray(self.entity_ids, dtype=np.uint64)
        subject_ids = np.asarray(self.subject_ids, dtype=np.uint64)
        source_event_ids = np.asarray(self.source_event_ids, dtype=np.uint64)
        count = int(rows.size)
        if entity_ids.shape != (count,) or subject_ids.shape != (count,):
            raise ValueError("subject_vm carried recall owner identity shape mismatch")
        if source_event_ids.shape != (count,):
            raise ValueError("subject_vm carried recall source event id shape mismatch")
        request = self.request.normalized(row_count=count, token_width=int(token_width))
        return SubjectVMCarriedRecallRequest(
            source_tick=int(self.source_tick),
            rows=rows.copy(),
            entity_ids=entity_ids.copy(),
            subject_ids=subject_ids.copy(),
            source_event_ids=source_event_ids.copy(),
            request=request,
        )

    def snapshot_state(self) -> dict[str, object]:
        normalized = self.normalized(token_width=int(np.asarray(self.request.query_tokens).shape[1]))
        return {
            "source_tick": int(normalized.source_tick),
            "rows": normalized.rows.tolist(),
            "entity_ids": normalized.entity_ids.astype(np.uint64).tolist(),
            "subject_ids": normalized.subject_ids.astype(np.uint64).tolist(),
            "source_event_ids": normalized.source_event_ids.astype(np.uint64).tolist(),
            "request": {
                "query_schema": normalized.request.query_schema,
                "request_source": normalized.request.request_source,
                "requested": normalized.request.requested.tolist(),
                "query_tokens": normalized.request.query_tokens.tolist(),
                "query_coordinate_mask": normalized.request.query_coordinate_mask.tolist(),
                "excluded_event_ids": normalized.request.excluded_event_ids.astype(np.uint64).tolist(),
            },
        }

    @classmethod
    def from_snapshot(cls, payload: dict[str, object]) -> "SubjectVMCarriedRecallRequest":
        request_payload = payload.get("request")
        if not isinstance(request_payload, dict):
            raise ValueError("subject_vm carried recall snapshot request must be an object")
        request = SubjectVMThoughtEventRecallRequest(
            query_schema=str(request_payload.get("query_schema", "")),
            request_source=str(request_payload.get("request_source", "")),
            requested=np.asarray(request_payload.get("requested", []), dtype=bool),
            query_tokens=np.asarray(request_payload.get("query_tokens", []), dtype=np.float32),
            query_coordinate_mask=np.asarray(
                request_payload.get("query_coordinate_mask", []), dtype=bool
            ),
            excluded_event_ids=np.asarray(
                request_payload.get("excluded_event_ids", []), dtype=np.uint64
            ),
        )
        return cls(
            source_tick=int(payload.get("source_tick", -1)),
            rows=np.asarray(payload.get("rows", []), dtype=np.int32),
            entity_ids=np.asarray(payload.get("entity_ids", []), dtype=np.uint64),
            subject_ids=np.asarray(payload.get("subject_ids", []), dtype=np.uint64),
            source_event_ids=np.asarray(payload.get("source_event_ids", []), dtype=np.uint64),
            request=request,
        )

def emit_graph_token_recall_request(
    tokens: "SubjectVMThoughtTokenBatch | None",
    *,
    cfg: "SubjectVMRecallRequestEmissionConfig",
    request_source: str = "graph-token-emission",
) -> SubjectVMThoughtEventRecallRequest | None:
    """Project one graph-produced token batch into an ephemeral Shared Recall request.

    The adapter only exposes graph state through a declared request gate and
    declared query coordinates. It performs no memory search and no second graph
    activation. ``request_source`` is provenance-only, consistent with LRQ0.
    """
    if not bool(cfg.enabled):
        return None
    if tokens is None:
        return None
    values = np.asarray(tokens.tokens, dtype=np.float32)
    emitted = np.asarray(tokens.emitted, dtype=bool)
    if values.ndim != 2 or emitted.shape != (values.shape[0],):
        raise ValueError("subject_vm graph-token recall request token batch shape mismatch")
    request_port = int(cfg.request_token_port)
    if request_port < 0 or request_port >= values.shape[1]:
        raise ValueError("subject_vm graph-token recall request control port is outside token width")
    requested = emitted & (values[:, request_port] >= float(cfg.request_threshold))
    coordinate_mask = np.zeros_like(values, dtype=bool)
    for raw_port in cfg.query_token_ports:
        port = int(raw_port)
        if port < 0 or port >= values.shape[1]:
            raise ValueError("subject_vm graph-token recall request query port is outside token width")
        coordinate_mask[:, port] = True
    return SubjectVMThoughtEventRecallRequest(
        query_schema=SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
        request_source=str(request_source),
        requested=requested.copy(),
        query_tokens=values.copy(),
        query_coordinate_mask=coordinate_mask,
        excluded_event_ids=None,
    )


__all__ = [
    "SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA",
    "SubjectVMThoughtEventRecallRequest",
    "SubjectVMCarriedRecallRequest",
    "emit_graph_token_recall_request",
]
