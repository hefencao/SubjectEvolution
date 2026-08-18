"""Branch-neutral live ThoughtEvent recall request contract."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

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


__all__ = [
    "SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA",
    "SubjectVMThoughtEventRecallRequest",
]
