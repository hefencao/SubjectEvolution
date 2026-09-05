"""Role-neutral fixed ThoughtToken packet codec and physical sidecar types."""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np

from ..cfg import EPISTEMIC_PACKET_SCHEMA as PACKET_SCHEMA
from ..random_api import RandomContext, Stream, bernoulli
TOKEN_WIDTH = 24
TOKEN_CLIP = 8.0
PROVENANCE_HEADER_BYTES = 16
PAYLOAD_BYTES = TOKEN_WIDTH * np.dtype(np.int16).itemsize
WIRE_BYTES = PROVENANCE_HEADER_BYTES + PAYLOAD_BYTES
PACKET_DAMAGE_PHASE = 194


def quantize_thought_token(token: np.ndarray, *, clip: float = TOKEN_CLIP) -> np.ndarray:
    values = np.asarray(token, dtype=np.float32)
    if values.shape != (TOKEN_WIDTH,) or np.any(~np.isfinite(values)):
        raise ValueError("epistemic packet ThoughtToken must be one finite 24D vector")
    if not np.isfinite(clip) or clip <= 0.0:
        raise ValueError("epistemic packet token clip must be positive and finite")
    bounded = np.clip(values.astype(np.float64), -float(clip), float(clip))
    return np.rint(bounded * (32767.0 / float(clip))).astype(np.int16)


def dequantize_thought_token(payload_q: np.ndarray, *, clip: float = TOKEN_CLIP) -> np.ndarray:
    q = np.asarray(payload_q, dtype=np.int16)
    if q.shape != (TOKEN_WIDTH,):
        raise ValueError("epistemic packet payload must contain one 24D int16 token")
    return (q.astype(np.float64) * (float(clip) / 32767.0)).astype(np.float32)


@dataclass(frozen=True)
class EpistemicPacketSidecarBatch:
    """Opaque packet rows aligned to direct-message emission or reception rows.

    Physical SignalEvent identity is intentionally absent: InformationSystem
    creates and owns that identity, then keeps this sidecar aligned to the same
    valid row and delay bucket.
    """

    present: np.ndarray
    source_subject_ids: np.ndarray
    source_action_event_ids: np.ndarray
    payload_q: np.ndarray

    def normalized(self, row_count: int) -> "EpistemicPacketSidecarBatch":
        present = np.asarray(self.present, dtype=bool)
        subjects = np.asarray(self.source_subject_ids, dtype=np.uint64)
        actions = np.asarray(self.source_action_event_ids, dtype=np.uint64)
        payload = np.asarray(self.payload_q, dtype=np.int16)
        if (
            present.shape != (row_count,)
            or subjects.shape != (row_count,)
            or actions.shape != (row_count,)
            or payload.shape != (row_count, TOKEN_WIDTH)
        ):
            raise ValueError("epistemic packet sidecar rows do not align")
        if np.any(present & ((subjects == 0) | (actions == 0))):
            raise ValueError("present epistemic packet requires source provenance")
        if np.any((~present) & ((subjects != 0) | (actions != 0))):
            raise ValueError("absent epistemic packet cannot retain source provenance")
        if np.any(payload[~present] != 0):
            raise ValueError("absent epistemic packet cannot retain payload bytes")
        return EpistemicPacketSidecarBatch(
            present=present.copy(),
            source_subject_ids=subjects.copy(),
            source_action_event_ids=actions.copy(),
            payload_q=payload.copy(),
        )

    def subset(self, selected: np.ndarray) -> "EpistemicPacketSidecarBatch":
        index = np.asarray(selected)
        return EpistemicPacketSidecarBatch(
            present=np.asarray(self.present)[index].copy(),
            source_subject_ids=np.asarray(self.source_subject_ids)[index].copy(),
            source_action_event_ids=np.asarray(self.source_action_event_ids)[index].copy(),
            payload_q=np.asarray(self.payload_q)[index].copy(),
        ).normalized(int(np.asarray(self.present)[index].size))

    @classmethod
    def empty(cls, row_count: int) -> "EpistemicPacketSidecarBatch":
        return cls(
            present=np.zeros(row_count, dtype=bool),
            source_subject_ids=np.zeros(row_count, dtype=np.uint64),
            source_action_event_ids=np.zeros(row_count, dtype=np.uint64),
            payload_q=np.zeros((row_count, TOKEN_WIDTH), dtype=np.int16),
        )

    @property
    def size(self) -> int:
        return int(np.count_nonzero(np.asarray(self.present, dtype=bool)))


@dataclass(frozen=True)
class EpistemicIngressBatch:
    """At most one just-accepted external token per receiver for one world tick."""

    tick: int
    rows: np.ndarray
    signal_event_ids: np.ndarray
    local_content_ids: np.ndarray
    source_subject_ids: np.ndarray
    source_action_event_ids: np.ndarray
    payload_q: np.ndarray

    def normalized(self) -> "EpistemicIngressBatch":
        rows = np.asarray(self.rows, dtype=np.int32)
        count = rows.size
        events = np.asarray(self.signal_event_ids, dtype=np.uint64)
        content = np.asarray(self.local_content_ids, dtype=np.uint64)
        subjects = np.asarray(self.source_subject_ids, dtype=np.uint64)
        actions = np.asarray(self.source_action_event_ids, dtype=np.uint64)
        payload = np.asarray(self.payload_q, dtype=np.int16)
        if int(self.tick) < 0 or any(
            value.shape != (count,) for value in (events, content, subjects, actions)
        ) or payload.shape != (count, TOKEN_WIDTH):
            raise ValueError("epistemic ingress batch shape/tick is invalid")
        if count and (
            np.unique(rows).size != count
            or np.any(rows < 0)
            or np.any(events == 0)
            or np.any(content == 0)
            or np.any(subjects == 0)
            or np.any(actions == 0)
        ):
            raise ValueError("epistemic ingress identity is invalid")
        return EpistemicIngressBatch(
            tick=int(self.tick), rows=rows.copy(), signal_event_ids=events.copy(),
            local_content_ids=content.copy(), source_subject_ids=subjects.copy(),
            source_action_event_ids=actions.copy(), payload_q=payload.copy(),
        )

    @classmethod
    def empty(cls, tick: int) -> "EpistemicIngressBatch":
        return cls(
            tick=int(tick), rows=np.empty(0, dtype=np.int32),
            signal_event_ids=np.empty(0, dtype=np.uint64),
            local_content_ids=np.empty(0, dtype=np.uint64),
            source_subject_ids=np.empty(0, dtype=np.uint64),
            source_action_event_ids=np.empty(0, dtype=np.uint64),
            payload_q=np.empty((0, TOKEN_WIDTH), dtype=np.int16),
        )

    def values_for_rows(self, rows: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        requested = np.asarray(rows, dtype=np.int32)
        present = np.zeros(requested.size, dtype=bool)
        values = np.zeros((requested.size, TOKEN_WIDTH), dtype=np.float32)
        position = {int(row): i for i, row in enumerate(np.asarray(self.rows, dtype=np.int32).tolist())}
        payload = np.asarray(self.payload_q, dtype=np.int16)
        for out, row in enumerate(requested.tolist()):
            source = position.get(int(row))
            if source is None:
                continue
            present[out] = True
            values[out] = dequantize_thought_token(payload[source])
        return present, values


def damage_packet_payload(
    payload_q: np.ndarray,
    *,
    signal_event_id: int,
    run_seed: int,
    emit_tick: int,
    probability_per_payload_byte: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Return content-neutral damaged payload and damaged byte positions."""
    q = np.asarray(payload_q, dtype=np.int16)
    if q.shape != (TOKEN_WIDTH,):
        raise ValueError("epistemic packet damage requires one 24D payload")
    probability = float(probability_per_payload_byte)
    if not 0.0 <= probability <= 1.0:
        raise ValueError("epistemic packet damage probability must be in [0, 1]")
    if signal_event_id <= 0:
        raise ValueError("epistemic packet damage requires physical signal event identity")
    if probability == 0.0:
        return q.copy(), np.empty(0, dtype=np.int32)
    raw = np.frombuffer(np.asarray(q, dtype="<i2").tobytes(order="C"), dtype=np.uint8).copy()
    byte_index = np.arange(raw.size, dtype=np.uint64)
    keys = np.full(raw.size, np.uint64(signal_event_id), dtype=np.uint64)
    ctx = RandomContext(
        int(run_seed), int(emit_tick), phase=PACKET_DAMAGE_PHASE, stream=Stream.KNOWLEDGE_DAMAGE
    )
    damaged = np.asarray(
        bernoulli(ctx, keys, probability, draw_index=byte_index), dtype=bool
    )
    raw[damaged] ^= np.uint8(0x01)
    result = np.frombuffer(raw.tobytes(), dtype="<i2").astype(np.int16, copy=True)
    return result, np.flatnonzero(damaged).astype(np.int32, copy=False)


__all__ = [
    "PACKET_SCHEMA",
    "TOKEN_WIDTH",
    "TOKEN_CLIP",
    "PROVENANCE_HEADER_BYTES",
    "PAYLOAD_BYTES",
    "WIRE_BYTES",
    "PACKET_DAMAGE_PHASE",
    "EpistemicPacketSidecarBatch",
    "EpistemicIngressBatch",
    "quantize_thought_token",
    "dequantize_thought_token",
    "damage_packet_payload",
]
