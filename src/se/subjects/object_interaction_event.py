"""Low-semantic carrier-side physical object-interaction events.

This module materializes a sparse event for the *current physical carrier* of
an object when an ordinary subject-owned OI1 intent interacts with that carried
relation.  It intentionally exposes only event presence and realized material
displacement magnitude as carrier coordinates.

Stable relation/event/receiver identities are internal routing/provenance keys;
they are not carrier values.  The batch contains no requester identity,
requested amount, interaction kind/failure reason, requester integrity damage,
conditioning custody event identity, Action ID, reward/value/fitness, or
Subject Graph state.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

INTERACTION_EVENT_SCHEMA = "carrier-side-object-interaction-event-v1"
INTERACTION_EVENT_CARRIER_WIDTH = 2


@dataclass(frozen=True)
class ReceivedObjectInteractionEventBatch:
    schema: str
    row_count: int
    event_ids: np.ndarray
    receiver_rows: np.ndarray
    receiver_entity_ids: np.ndarray
    receiver_subject_ids: np.ndarray
    relation_ids: np.ndarray
    interaction_ticks: np.ndarray
    carrier_values: np.ndarray

    def __post_init__(self) -> None:
        if self.schema != INTERACTION_EVENT_SCHEMA:
            raise ValueError("unsupported object interaction event schema")
        n = int(np.asarray(self.event_ids).size)
        vectors = (
            self.receiver_rows,
            self.receiver_entity_ids,
            self.receiver_subject_ids,
            self.relation_ids,
            self.interaction_ticks,
        )
        if self.row_count < 0 or any(np.asarray(value).shape != (n,) for value in vectors):
            raise ValueError("object interaction event vectors must align")
        carriers = np.asarray(self.carrier_values)
        if carriers.shape != (n, INTERACTION_EVENT_CARRIER_WIDTH):
            raise ValueError("object interaction events require two carrier coordinates")
        if n and (
            np.any(np.asarray(self.event_ids) == 0)
            or np.any(np.asarray(self.receiver_entity_ids) == 0)
            or np.any(np.asarray(self.receiver_subject_ids) == 0)
            or np.any(np.asarray(self.relation_ids) == 0)
            or np.any(np.asarray(self.receiver_rows) < 0)
            or np.any(np.asarray(self.receiver_rows) >= self.row_count)
            or np.any(~np.isfinite(carriers))
            or np.any(carriers < 0.0)
            or np.any(carriers[:, 0] != np.float32(1.0))
        ):
            raise ValueError("object interaction event batch contains invalid canonical values")

    @classmethod
    def empty(cls, row_count: int) -> "ReceivedObjectInteractionEventBatch":
        return cls(
            schema=INTERACTION_EVENT_SCHEMA,
            row_count=int(row_count),
            event_ids=np.empty(0, dtype=np.uint64),
            receiver_rows=np.empty(0, dtype=np.int32),
            receiver_entity_ids=np.empty(0, dtype=np.uint64),
            receiver_subject_ids=np.empty(0, dtype=np.uint64),
            relation_ids=np.empty(0, dtype=np.uint64),
            interaction_ticks=np.empty(0, dtype=np.int64),
            carrier_values=np.empty((0, INTERACTION_EVENT_CARRIER_WIDTH), dtype=np.float32),
        )

    @property
    def size(self) -> int:
        return int(self.event_ids.size)


def build_carrier_side_object_interaction_events(
    *,
    intents: Any,
    resolution: Any,
    entities: Any,
    origin: str,
) -> ReceivedObjectInteractionEventBatch:
    """Materialize carrier-side events from one ordinary OI1 settlement batch.

    ``origin`` is an ownership gate, not a semantic input.  Explicit staging
    does not create a subject-received event in this substrate.
    """

    row_count = int(np.asarray(entities.alive).size)
    if origin != "subject-intent-owner" or intents is None or resolution is None:
        return ReceivedObjectInteractionEventBatch.empty(row_count)
    intent_ids = np.asarray(intents.intent_id, dtype=np.uint64)
    resolution_ids = np.asarray(resolution.intent_id, dtype=np.uint64)
    if intent_ids.shape != resolution_ids.shape or not np.array_equal(intent_ids, resolution_ids):
        raise ValueError("object interaction event intents/resolution identity mismatch")
    n = int(intent_ids.size)
    if n == 0:
        return ReceivedObjectInteractionEventBatch.empty(row_count)

    carrier_ids = np.asarray(resolution.conditioning_carrier_entity_id, dtype=np.uint64)
    relation_ids = np.asarray(intents.object_id, dtype=np.uint64)
    if carrier_ids.shape != (n,) or relation_ids.shape != (n,):
        raise ValueError("object interaction event relation vectors do not align")
    entity_ids = np.asarray(entities.entity_id, dtype=np.uint64)
    subject_ids = np.asarray(entities.primary_subject_id, dtype=np.uint64)
    alive = np.asarray(entities.alive, dtype=bool)
    id_to_row = {int(eid): i for i, eid in enumerate(entity_ids.tolist()) if int(eid) > 0}

    chosen: list[int] = []
    receiver_rows: list[int] = []
    for i, carrier_id in enumerate(carrier_ids.tolist()):
        if int(carrier_id) <= 0:
            continue
        row = id_to_row.get(int(carrier_id))
        if row is None or not bool(alive[row]) or int(subject_ids[row]) <= 0:
            continue
        # The requester does not receive the carrier-side event through this
        # path even if future schemas add self-custody interactions.
        if int(carrier_id) == int(np.asarray(intents.subject_id, dtype=np.uint64)[i]):
            continue
        chosen.append(i)
        receiver_rows.append(int(row))
    if not chosen:
        return ReceivedObjectInteractionEventBatch.empty(row_count)

    idx = np.asarray(chosen, dtype=np.int64)
    rows = np.asarray(receiver_rows, dtype=np.int32)
    settled = np.abs(np.asarray(resolution.settled_amount, dtype=np.float32)[idx])
    carriers = np.column_stack((np.ones(idx.size, dtype=np.float32), settled)).astype(np.float32)
    batch = ReceivedObjectInteractionEventBatch(
        schema=INTERACTION_EVENT_SCHEMA,
        row_count=row_count,
        event_ids=intent_ids[idx].copy(),
        receiver_rows=rows,
        receiver_entity_ids=entity_ids[rows].copy(),
        receiver_subject_ids=subject_ids[rows].copy(),
        relation_ids=relation_ids[idx].copy(),
        interaction_ticks=np.full(idx.size, int(resolution.settle_tick), dtype=np.int64),
        carrier_values=carriers,
    )
    return batch


def interaction_event_audit_payload() -> dict[str, Any]:
    return {
        "schema": INTERACTION_EVENT_SCHEMA,
        "carrier_width": INTERACTION_EVENT_CARRIER_WIDTH,
        "receiver": "current-physical-object-carrier-subject",
        "origin_gate": "subject-intent-owner-only",
        "carrier_coordinates": ["interaction-presence", "realized-material-displacement-magnitude"],
        "relation_id_subject_visible": False,
        "event_id_subject_visible": False,
        "requester_identity_carrier": False,
        "requested_amount_carrier": False,
        "interaction_kind_or_failure_reason_carrier": False,
        "requester_integrity_damage_carrier": False,
        "conditioning_custody_event_identity_carrier": False,
        "canonical_action_identity_carrier": False,
        "reward_value_fitness_carrier": False,
        "subject_graph_consumer": False,
        "policy_consumer": False,
        "modulation_or_live_write": False,
    }


__all__ = [
    "INTERACTION_EVENT_CARRIER_WIDTH",
    "INTERACTION_EVENT_SCHEMA",
    "ReceivedObjectInteractionEventBatch",
    "build_carrier_side_object_interaction_events",
    "interaction_event_audit_payload",
]
