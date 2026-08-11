"""Bounded ordinary reception lifecycle for low-semantic object-interaction events.

This owner stores only A5's two carrier coordinates for the receiving subject.
Stable event/relation/entity/subject identities remain internal lifecycle keys.
When explicitly enabled, feedback_ingress may expose every delivered carrier
coordinate to Subject Graph without exposing those identities or selecting an event.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Protocol

import numpy as np

from .config import SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH

INTERACTION_EVENT_RECEPTION_SCHEMA = "bounded-object-interaction-event-reception-v1"
INTERACTION_EVENT_RECEPTION_CARRIER_WIDTH = SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH


class InteractionEventReceptionInputBatch(Protocol):
    """Structural host boundary; the Subject VM owns no upstream domain batch type."""

    event_ids: np.ndarray
    relation_ids: np.ndarray
    receiver_entity_ids: np.ndarray
    receiver_subject_ids: np.ndarray
    interaction_ticks: np.ndarray
    carrier_values: np.ndarray

    @property
    def size(self) -> int: ...


@dataclass(frozen=True)
class SubjectVMReceivedInteractionEvent:
    event_id: int
    relation_id: int
    receiver_entity_id: int
    receiver_subject_id: int
    interaction_tick: int
    available_tick: int
    expiry_tick: int
    carrier_values: tuple[float, float]


@dataclass(frozen=True)
class SubjectVMInteractionReceptionBatch:
    tick: int
    event_ids: np.ndarray
    relation_ids: np.ndarray
    receiver_entity_ids: np.ndarray
    receiver_subject_ids: np.ndarray
    interaction_ticks: np.ndarray
    carrier_values: np.ndarray

    @classmethod
    def empty(cls, tick: int) -> "SubjectVMInteractionReceptionBatch":
        return cls(
            tick=int(tick),
            event_ids=np.empty(0, dtype=np.uint64),
            relation_ids=np.empty(0, dtype=np.uint64),
            receiver_entity_ids=np.empty(0, dtype=np.uint64),
            receiver_subject_ids=np.empty(0, dtype=np.uint64),
            interaction_ticks=np.empty(0, dtype=np.int64),
            carrier_values=np.empty((0, INTERACTION_EVENT_RECEPTION_CARRIER_WIDTH), dtype=np.float32),
        )

    @property
    def size(self) -> int:
        return int(self.event_ids.size)


@dataclass
class SubjectVMInteractionReceptionAccounting:
    enqueued_events: int = 0
    delivered_events: int = 0
    expired_events: int = 0
    capacity_evictions: int = 0
    death_cleared_events: int = 0
    duplicate_rejections: int = 0
    last_advance_tick: int = -1


class SubjectVMInteractionEventReceptionOwner:
    """Host-authoritative bounded inbox keyed by stable receiving subject identity."""

    def __init__(self, *, capacity_per_subject: int, retention_ticks: int) -> None:
        if not 1 <= int(capacity_per_subject) <= 64:
            raise ValueError("interaction reception capacity_per_subject must be in [1,64]")
        if not 1 <= int(retention_ticks) <= 65535:
            raise ValueError("interaction reception retention_ticks must be in [1,65535]")
        self.capacity_per_subject = int(capacity_per_subject)
        self.retention_ticks = int(retention_ticks)
        self._records: dict[int, list[SubjectVMReceivedInteractionEvent]] = {}
        self.accounting = SubjectVMInteractionReceptionAccounting()
        self.last_reception = SubjectVMInteractionReceptionBatch.empty(-1)

    def enqueue(self, batch: InteractionEventReceptionInputBatch, *, settle_tick: int) -> None:
        if batch.size == 0:
            return
        order = np.lexsort((np.asarray(batch.event_ids, dtype=np.uint64), np.asarray(batch.interaction_ticks, dtype=np.int64)))
        for index in order.tolist():
            interaction_tick = int(batch.interaction_ticks[index])
            if interaction_tick != int(settle_tick):
                raise ValueError("interaction event settle tick mismatch")
            subject_id = int(batch.receiver_subject_ids[index])
            event_id = int(batch.event_ids[index])
            relation_id = int(batch.relation_ids[index])
            if subject_id <= 0 or event_id <= 0 or relation_id <= 0:
                raise ValueError("interaction event reception requires stable positive identities")
            records = self._records.setdefault(subject_id, [])
            if any(int(record.event_id) == event_id for record in records):
                self.accounting.duplicate_rejections += 1
                continue
            available_tick = interaction_tick + 1
            record = SubjectVMReceivedInteractionEvent(
                event_id=event_id,
                relation_id=relation_id,
                receiver_entity_id=int(batch.receiver_entity_ids[index]),
                receiver_subject_id=subject_id,
                interaction_tick=interaction_tick,
                available_tick=available_tick,
                expiry_tick=available_tick + self.retention_ticks - 1,
                carrier_values=(
                    float(batch.carrier_values[index, 0]),
                    float(batch.carrier_values[index, 1]),
                ),
            )
            records.append(record)
            records.sort(key=lambda value: (value.interaction_tick, value.event_id))
            while len(records) > self.capacity_per_subject:
                records.pop(0)
                self.accounting.capacity_evictions += 1
            self.accounting.enqueued_events += 1

    def advance(
        self,
        *,
        tick: int,
        alive: np.ndarray,
        entity_ids: np.ndarray,
        subject_ids: np.ndarray,
    ) -> SubjectVMInteractionReceptionBatch:
        tick = int(tick)
        if tick < int(self.accounting.last_advance_tick):
            raise ValueError("interaction reception cannot move backward in time")
        alive_values = np.asarray(alive, dtype=bool)
        entity_values = np.asarray(entity_ids, dtype=np.uint64)
        subject_values = np.asarray(subject_ids, dtype=np.uint64)
        live_subjects = {
            int(subject_values[row]): int(entity_values[row])
            for row in np.flatnonzero(alive_values & (subject_values != 0)).tolist()
        }
        delivered: list[SubjectVMReceivedInteractionEvent] = []
        for subject_id in sorted(tuple(self._records)):
            records = self._records[subject_id]
            if subject_id not in live_subjects:
                self.accounting.death_cleared_events += len(records)
                del self._records[subject_id]
                continue
            kept: list[SubjectVMReceivedInteractionEvent] = []
            for record in records:
                if tick > int(record.expiry_tick):
                    self.accounting.expired_events += 1
                    continue
                kept.append(record)
                if tick == int(record.available_tick):
                    delivered.append(record)
            if kept:
                self._records[subject_id] = kept
            else:
                del self._records[subject_id]
        delivered.sort(key=lambda value: (value.interaction_tick, value.event_id, value.receiver_subject_id))
        if delivered:
            batch = SubjectVMInteractionReceptionBatch(
                tick=tick,
                event_ids=np.asarray([value.event_id for value in delivered], dtype=np.uint64),
                relation_ids=np.asarray([value.relation_id for value in delivered], dtype=np.uint64),
                receiver_entity_ids=np.asarray([value.receiver_entity_id for value in delivered], dtype=np.uint64),
                receiver_subject_ids=np.asarray([value.receiver_subject_id for value in delivered], dtype=np.uint64),
                interaction_ticks=np.asarray([value.interaction_tick for value in delivered], dtype=np.int64),
                carrier_values=np.asarray([value.carrier_values for value in delivered], dtype=np.float32),
            )
        else:
            batch = SubjectVMInteractionReceptionBatch.empty(tick)
        self.accounting.delivered_events += int(batch.size)
        self.accounting.last_advance_tick = tick
        self.last_reception = batch
        return batch

    def retained_for_subject(self, *, subject_id: int, tick: int) -> tuple[SubjectVMReceivedInteractionEvent, ...]:
        values = [
            value
            for value in self._records.get(int(subject_id), ())
            if int(value.available_tick) <= int(tick) <= int(value.expiry_tick)
        ]
        values.sort(key=lambda value: (value.interaction_tick, value.event_id))
        return tuple(values)

    def release_subjects(self, subject_ids: np.ndarray) -> None:
        for subject_id in np.asarray(subject_ids, dtype=np.uint64).tolist():
            records = self._records.pop(int(subject_id), None)
            if records is not None:
                self.accounting.death_cleared_events += len(records)

    def snapshot_state(self) -> dict[str, Any]:
        return {
            "schema": INTERACTION_EVENT_RECEPTION_SCHEMA,
            "capacity_per_subject": self.capacity_per_subject,
            "retention_ticks": self.retention_ticks,
            "records": {
                str(subject_id): [asdict(value) for value in records]
                for subject_id, records in sorted(self._records.items())
            },
            "accounting": asdict(self.accounting),
            "last_reception": {
                "tick": int(self.last_reception.tick),
                "event_ids": self.last_reception.event_ids.tolist(),
                "relation_ids": self.last_reception.relation_ids.tolist(),
                "receiver_entity_ids": self.last_reception.receiver_entity_ids.tolist(),
                "receiver_subject_ids": self.last_reception.receiver_subject_ids.tolist(),
                "interaction_ticks": self.last_reception.interaction_ticks.tolist(),
                "carrier_values": self.last_reception.carrier_values.tolist(),
            },
        }

    @classmethod
    def from_snapshot(cls, payload: dict[str, Any]) -> "SubjectVMInteractionEventReceptionOwner":
        if payload.get("schema") != INTERACTION_EVENT_RECEPTION_SCHEMA:
            raise ValueError("unsupported interaction reception snapshot schema")
        owner = cls(
            capacity_per_subject=int(payload["capacity_per_subject"]),
            retention_ticks=int(payload["retention_ticks"]),
        )
        owner._records = {
            int(subject_id): [SubjectVMReceivedInteractionEvent(**record) for record in records]
            for subject_id, records in payload.get("records", {}).items()
        }
        owner.accounting = SubjectVMInteractionReceptionAccounting(**payload.get("accounting", {}))
        last = payload.get("last_reception", {"tick": -1})
        owner.last_reception = SubjectVMInteractionReceptionBatch(
            tick=int(last.get("tick", -1)),
            event_ids=np.asarray(last.get("event_ids", ()), dtype=np.uint64),
            relation_ids=np.asarray(last.get("relation_ids", ()), dtype=np.uint64),
            receiver_entity_ids=np.asarray(last.get("receiver_entity_ids", ()), dtype=np.uint64),
            receiver_subject_ids=np.asarray(last.get("receiver_subject_ids", ()), dtype=np.uint64),
            interaction_ticks=np.asarray(last.get("interaction_ticks", ()), dtype=np.int64),
            carrier_values=np.asarray(last.get("carrier_values", ()), dtype=np.float32).reshape((-1, INTERACTION_EVENT_RECEPTION_CARRIER_WIDTH)),
        )
        return owner

    def clone(self) -> "SubjectVMInteractionEventReceptionOwner":
        return type(self).from_snapshot(self.snapshot_state())

    def diagnostics(self) -> dict[str, Any]:
        return {
            "schema": INTERACTION_EVENT_RECEPTION_SCHEMA,
            "capacity_per_subject": self.capacity_per_subject,
            "retention_ticks": self.retention_ticks,
            "pending_subject_count": len(self._records),
            "pending_event_count": sum(len(values) for values in self._records.values()),
            "last_reception_size": int(self.last_reception.size),
            "accounting": asdict(self.accounting),
            "relation_id_subject_visible": False,
            "event_id_subject_visible": False,
            "subject_graph_consumer": False,
            "policy_consumer": False,
            "credit_or_modulation": False,
        }


__all__ = [
    "INTERACTION_EVENT_RECEPTION_SCHEMA",
    "INTERACTION_EVENT_RECEPTION_CARRIER_WIDTH",
    "InteractionEventReceptionInputBatch",
    "SubjectVMInteractionEventReceptionOwner",
    "SubjectVMInteractionReceptionAccounting",
    "SubjectVMInteractionReceptionBatch",
    "SubjectVMReceivedInteractionEvent",
]
