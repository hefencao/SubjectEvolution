"""Receiver-local payload bytes and immutable packet-copy provenance."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import numpy as np

from .epistemic_packet import TOKEN_WIDTH


@dataclass(frozen=True)
class EpistemicCopyProvenance:
    copy_id: int
    local_content_id: int
    holder_subject_id: int
    source_subject_id: int
    source_action_event_id: int
    physical_signal_event_id: int
    receive_tick: int
    transport_confidence: float


class ThoughtTokenPayloadStore:
    """Deduplicate packet bytes only within one receiver authority."""

    def __init__(self) -> None:
        self.next_content_id = 1
        self.holder_subject_id: dict[int, int] = {}
        self.payload_q: dict[int, np.ndarray] = {}
        self.digest: dict[int, str] = {}
        self._holder_digest_to_content_id: dict[tuple[int, str], int] = {}
        self.copy_provenance: dict[int, EpistemicCopyProvenance] = {}

    @property
    def content_count(self) -> int:
        return len(self.payload_q)

    @property
    def copy_count(self) -> int:
        return len(self.copy_provenance)

    def intern(self, *, holder_subject_id: int, payload_q: np.ndarray) -> int:
        holder = int(holder_subject_id)
        payload = np.asarray(payload_q, dtype=np.int16)
        if holder <= 0 or payload.shape != (TOKEN_WIDTH,):
            raise ValueError("epistemic payload store requires positive holder and 24D payload")
        raw = np.asarray(payload, dtype="<i2").tobytes(order="C")
        digest = hashlib.sha256(raw).hexdigest()
        key = (holder, digest)
        existing = self._holder_digest_to_content_id.get(key)
        if existing is not None:
            return int(existing)
        content_id = int(self.next_content_id)
        self.next_content_id += 1
        self.holder_subject_id[content_id] = holder
        self.payload_q[content_id] = payload.copy()
        self.digest[content_id] = digest
        self._holder_digest_to_content_id[key] = content_id
        return content_id

    def record_copy(
        self,
        *,
        copy_id: int,
        local_content_id: int,
        holder_subject_id: int,
        source_subject_id: int,
        source_action_event_id: int,
        physical_signal_event_id: int,
        receive_tick: int,
        transport_confidence: float,
    ) -> EpistemicCopyProvenance:
        values = (
            int(copy_id), int(local_content_id), int(holder_subject_id),
            int(source_subject_id), int(source_action_event_id),
            int(physical_signal_event_id),
        )
        if any(value <= 0 for value in values) or int(receive_tick) < 0:
            raise ValueError("epistemic copy provenance identity is invalid")
        if int(local_content_id) not in self.payload_q:
            raise KeyError("epistemic copy references unknown local content")
        if self.holder_subject_id[int(local_content_id)] != int(holder_subject_id):
            raise ValueError("epistemic copy holder differs from local content authority")
        confidence = float(transport_confidence)
        if not 0.0 <= confidence <= 1.0:
            raise ValueError("epistemic transport confidence must be in [0, 1]")
        if int(copy_id) in self.copy_provenance:
            raise ValueError("epistemic copy provenance identity was reused")
        record = EpistemicCopyProvenance(
            copy_id=int(copy_id),
            local_content_id=int(local_content_id),
            holder_subject_id=int(holder_subject_id),
            source_subject_id=int(source_subject_id),
            source_action_event_id=int(source_action_event_id),
            physical_signal_event_id=int(physical_signal_event_id),
            receive_tick=int(receive_tick),
            transport_confidence=confidence,
        )
        self.copy_provenance[int(copy_id)] = record
        return record

    def payload(self, local_content_id: int) -> np.ndarray:
        try:
            return self.payload_q[int(local_content_id)].copy()
        except KeyError as exc:
            raise KeyError(f"unknown receiver-local epistemic content {local_content_id}") from exc

    def reconcile_active_copy_ids(self, active_copy_ids: np.ndarray) -> None:
        active = {int(value) for value in np.asarray(active_copy_ids, dtype=np.uint64).tolist()}
        for copy_id in tuple(self.copy_provenance):
            if copy_id not in active:
                self.copy_provenance.pop(copy_id, None)
        referenced = {record.local_content_id for record in self.copy_provenance.values()}
        for content_id in tuple(self.payload_q):
            if content_id in referenced:
                continue
            holder = self.holder_subject_id.pop(content_id)
            digest = self.digest.pop(content_id)
            self.payload_q.pop(content_id, None)
            self._holder_digest_to_content_id.pop((holder, digest), None)


__all__ = ["EpistemicCopyProvenance", "ThoughtTokenPayloadStore"]
