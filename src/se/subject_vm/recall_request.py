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
        return SubjectVMThoughtEventRecallRequest(
            query_schema=self.query_schema,
            request_source=source,
            requested=requested.copy(),
            query_tokens=tokens.copy(),
            query_coordinate_mask=mask.copy(),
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
    )


__all__ = [
    "SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA",
    "SubjectVMThoughtEventRecallRequest",
    "emit_graph_token_recall_request",
]
