"""Value-free carrier-side physical consequence content for ordinary OI1.

CAT-A5 deliberately exposed only interaction presence and absolute realized
material displacement.  That carrier is low-semantic but collapses opposite
physical directions (material leaving versus entering the carried relation).

This substrate keeps the same sparse current-carrier routing contract while
preserving only the *signed realized relation-material delta* as the second
carrier coordinate.  The sign is physical direction relative to the carried
relation, not value/valence: negative means material left the relation,
positive means material entered it, and zero means no realized material
change.  It is derived from settled object material delta, not requested
interaction kind.

Stable event/relation/receiver identities remain internal routing keys.  No
requester identity, requested amount, failure reason, requester integrity
damage, conditioning provenance, Action identity, reward/value/fitness or
Subject Graph state is carried.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from .object_interaction_event import build_carrier_side_object_interaction_events

INTERACTION_CONSEQUENCE_CONTENT_SCHEMA = "carrier-side-object-interaction-signed-relation-delta-v1"
INTERACTION_CONSEQUENCE_CONTENT_WIDTH = 2


@dataclass(frozen=True)
class CarrierSideObjectInteractionConsequenceBatch:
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
        if self.schema != INTERACTION_CONSEQUENCE_CONTENT_SCHEMA:
            raise ValueError("unsupported object interaction consequence content schema")
        n = int(np.asarray(self.event_ids).size)
        vectors = (
            self.receiver_rows,
            self.receiver_entity_ids,
            self.receiver_subject_ids,
            self.relation_ids,
            self.interaction_ticks,
        )
        if self.row_count < 0 or any(np.asarray(value).shape != (n,) for value in vectors):
            raise ValueError("object interaction consequence vectors must align")
        values = np.asarray(self.carrier_values)
        if values.shape != (n, INTERACTION_CONSEQUENCE_CONTENT_WIDTH):
            raise ValueError("object interaction consequence content requires two coordinates")
        if n and (
            np.any(np.asarray(self.event_ids) == 0)
            or np.any(np.asarray(self.receiver_entity_ids) == 0)
            or np.any(np.asarray(self.receiver_subject_ids) == 0)
            or np.any(np.asarray(self.relation_ids) == 0)
            or np.any(np.asarray(self.receiver_rows) < 0)
            or np.any(np.asarray(self.receiver_rows) >= self.row_count)
            or np.any(~np.isfinite(values))
            or np.any(values[:, 0] != np.float32(1.0))
        ):
            raise ValueError("object interaction consequence batch contains invalid canonical values")

    @classmethod
    def empty(cls, row_count: int) -> "CarrierSideObjectInteractionConsequenceBatch":
        return cls(
            schema=INTERACTION_CONSEQUENCE_CONTENT_SCHEMA,
            row_count=int(row_count),
            event_ids=np.empty(0, dtype=np.uint64),
            receiver_rows=np.empty(0, dtype=np.int32),
            receiver_entity_ids=np.empty(0, dtype=np.uint64),
            receiver_subject_ids=np.empty(0, dtype=np.uint64),
            relation_ids=np.empty(0, dtype=np.uint64),
            interaction_ticks=np.empty(0, dtype=np.int64),
            carrier_values=np.empty((0, INTERACTION_CONSEQUENCE_CONTENT_WIDTH), dtype=np.float32),
        )

    @property
    def size(self) -> int:
        return int(self.event_ids.size)


def build_carrier_side_object_interaction_consequence_content(
    *,
    intents: Any,
    resolution: Any,
    entities: Any,
    origin: str,
) -> CarrierSideObjectInteractionConsequenceBatch:
    """Materialize signed realized relation-local material change.

    Routing is intentionally delegated to the already-qualified CAT-A5
    current-carrier materializer.  The only additional content is the sum of
    the *settled* object-material delta for the matching intent/event.  OI1
    currently changes at most one material channel per intent, so the sum is a
    signed scalar physical displacement without exposing channel identity.
    """

    base = build_carrier_side_object_interaction_events(
        intents=intents,
        resolution=resolution,
        entities=entities,
        origin=origin,
    )
    if base.size == 0:
        return CarrierSideObjectInteractionConsequenceBatch.empty(int(base.row_count))

    resolution_ids = np.asarray(resolution.intent_id, dtype=np.uint64)
    object_delta = np.asarray(resolution.object_material_delta, dtype=np.float32)
    if object_delta.ndim != 2 or object_delta.shape[0] != resolution_ids.size:
        raise ValueError("object interaction consequence resolution delta does not align")
    if np.any(~np.isfinite(object_delta)):
        raise ValueError("object interaction consequence material delta must be finite")
    index_by_event = {int(event_id): index for index, event_id in enumerate(resolution_ids.tolist())}
    chosen: list[int] = []
    for event_id in np.asarray(base.event_ids, dtype=np.uint64).tolist():
        index = index_by_event.get(int(event_id))
        if index is None:
            raise ValueError("object interaction consequence event missing from resolution")
        chosen.append(int(index))
    idx = np.asarray(chosen, dtype=np.int64)
    signed_delta = np.sum(object_delta[idx], axis=1, dtype=np.float64).astype(np.float32)
    values = np.column_stack((np.ones(idx.size, dtype=np.float32), signed_delta)).astype(np.float32)
    return CarrierSideObjectInteractionConsequenceBatch(
        schema=INTERACTION_CONSEQUENCE_CONTENT_SCHEMA,
        row_count=int(base.row_count),
        event_ids=np.asarray(base.event_ids, dtype=np.uint64).copy(),
        receiver_rows=np.asarray(base.receiver_rows, dtype=np.int32).copy(),
        receiver_entity_ids=np.asarray(base.receiver_entity_ids, dtype=np.uint64).copy(),
        receiver_subject_ids=np.asarray(base.receiver_subject_ids, dtype=np.uint64).copy(),
        relation_ids=np.asarray(base.relation_ids, dtype=np.uint64).copy(),
        interaction_ticks=np.asarray(base.interaction_ticks, dtype=np.int64).copy(),
        carrier_values=values,
    )


def interaction_consequence_content_audit_payload() -> dict[str, Any]:
    return {
        "schema": INTERACTION_CONSEQUENCE_CONTENT_SCHEMA,
        "carrier_width": INTERACTION_CONSEQUENCE_CONTENT_WIDTH,
        "receiver": "current-physical-object-carrier-subject",
        "origin_gate": "subject-intent-owner-only",
        "carrier_coordinates": ["interaction-presence", "signed-realized-relation-material-displacement"],
        "signed_direction_is_value_semantics": False,
        "direction_source": "settled-object-material-delta-sum",
        "raw_material_channel_identity_carrier": False,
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
        "credit_magnitude_or_sign": False,
        "modulation_or_live_write": False,
    }


__all__ = [
    "INTERACTION_CONSEQUENCE_CONTENT_SCHEMA",
    "INTERACTION_CONSEQUENCE_CONTENT_WIDTH",
    "CarrierSideObjectInteractionConsequenceBatch",
    "build_carrier_side_object_interaction_consequence_content",
    "interaction_consequence_content_audit_payload",
]
