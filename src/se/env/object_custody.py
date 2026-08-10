"""ENV-E3 physical object custody, containment, detection and contested access.

The world records who physically carries an object, not who socially owns it.
Custody changes objective position, exposure and manipulation affordances.  Stable
carrier IDs and custody modes are observer-side provenance and are never injected
into ENV-D subject carriers.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
import hashlib
import math
from typing import Any

import numpy as np

from ..cfg import SimulationConfig

CUSTODY_SCHEMA = "identity-preserving-object-custody-v1"
CONTEST_SCHEMA = "detection-agility-contested-access-v1"


class ObjectCustodyMode(IntEnum):
    FREE = 0
    ATTACHED_EXPOSED = 1
    ATTACHED_CONTAINED = 2


class ObjectCustodyTransition(IntEnum):
    NONE = 0
    ATTACHED_EXPOSED = 1
    ATTACHED_CONTAINED = 2
    RELEASE = 3


class ObjectCustodyTransitionFailure(IntEnum):
    NONE = 0
    DISABLED = 1
    INVALID_ACTOR = 2
    INVALID_OBJECT = 3
    OUT_OF_CONTACT_RANGE = 4
    INVALID_TRANSITION = 5
    INSUFFICIENT_ENERGY = 6
    NO_STATE_CHANGE = 7
    OBJECT_NOT_DETECTED = 8
    CONTESTED_ACCESS_LOST = 9
    PHYSICALLY_INACCESSIBLE = 10


@dataclass(frozen=True)
class ObjectCustodyTransitionResult:
    success: bool
    failure: ObjectCustodyTransitionFailure
    object_id: int
    actor_entity_id: int
    previous_carrier_entity_id: int
    resulting_carrier_entity_id: int
    previous_mode: int
    resulting_mode: int
    contested: bool
    energy_cost: float
    integrity_damage: float
    source_action_event_id: int
    source_action_event_tick: int


@dataclass(frozen=True)
class ContestedAccessResult:
    detected: bool
    allowed: bool
    probability: float
    draw: float
    actor_agility: float
    carrier_agility: float
    carrier_alive: bool


@dataclass
class ObjectCustodySystem:
    schema: str
    contested_access_schema: str
    contained_emission_scale: float
    contained_structure_scale: float
    detection_threshold: float
    contained_access_base_probability: float
    exposed_access_base_probability: float
    contested_agility_scale: float
    transition_energy_cost: float
    contested_failure_integrity_cost: float
    contained_maintenance_energy_cost: float
    explicit_staging_transitions: int = 0
    endogenous_transition_attempts: int = 0
    endogenous_transition_successes: int = 0
    endogenous_contested_transition_attempts: int = 0
    endogenous_contested_transition_losses: int = 0
    endogenous_transition_energy_cost_total: float = 0.0
    endogenous_contested_integrity_damage_total: float = 0.0
    endogenous_batch_settlements: int = 0
    endogenous_multi_actor_object_contests: int = 0
    contained_maintenance_ticks: int = 0
    contained_maintenance_object_ticks: int = 0
    contained_maintenance_energy_cost_total: float = 0.0
    contained_maintenance_energy_shortfall_total: float = 0.0
    contested_failure_consequence_events: int = 0
    contested_failure_consequence_energy_or_integrity_shortfall_total: float = 0.0
    sync_updates: int = 0
    released_missing_carrier: int = 0
    contested_attempts: int = 0
    contested_detected: int = 0
    contested_allowed: int = 0

    @classmethod
    def from_config(cls, cfg: SimulationConfig) -> "ObjectCustodySystem":
        e = cfg.environment
        return cls(
            schema=str(e.environment_object_custody_schema),
            contested_access_schema=str(e.environment_object_contested_access_schema),
            contained_emission_scale=float(e.environment_object_contained_emission_scale),
            contained_structure_scale=float(e.environment_object_contained_structure_scale),
            detection_threshold=float(e.environment_object_detection_threshold),
            contained_access_base_probability=float(e.environment_object_contained_access_base_probability),
            exposed_access_base_probability=float(e.environment_object_exposed_access_base_probability),
            contested_agility_scale=float(e.environment_object_contested_agility_scale),
            transition_energy_cost=float(e.environment_object_custody_transition_energy_cost),
            contested_failure_integrity_cost=float(e.environment_object_contested_failure_integrity_cost),
            contained_maintenance_energy_cost=float(e.environment_object_contained_maintenance_energy_cost),
        )

    @property
    def enabled(self) -> bool:
        return self.schema == CUSTODY_SCHEMA

    @property
    def contested_enabled(self) -> bool:
        return self.contested_access_schema == CONTEST_SCHEMA

    @staticmethod
    def _clear_custody_provenance(store: Any, pos: int) -> None:
        store.custody_source_event_id[pos] = np.uint64(0)
        store.custody_source_event_tick[pos] = np.int64(-1)
        store.custody_source_actor_entity_id[pos] = np.uint64(0)
        store.custody_source_actor_subject_id[pos] = np.uint64(0)

    @staticmethod
    def _set_custody_provenance(
        store: Any,
        pos: int,
        *,
        source_action_event_id: int,
        source_action_event_tick: int,
        actor_entity_id: int,
        actor_subject_id: int,
    ) -> None:
        event_id = int(source_action_event_id)
        if event_id <= 0:
            ObjectCustodySystem._clear_custody_provenance(store, pos)
            return
        if int(source_action_event_tick) < 0 or int(actor_entity_id) <= 0 or int(actor_subject_id) <= 0:
            raise ValueError("custody endogenous provenance identity is invalid")
        store.custody_source_event_id[pos] = np.uint64(event_id)
        store.custody_source_event_tick[pos] = np.int64(source_action_event_tick)
        store.custody_source_actor_entity_id[pos] = np.uint64(actor_entity_id)
        store.custody_source_actor_subject_id[pos] = np.uint64(actor_subject_id)

    def stage_attach(self, store: Any, *, object_id: int, carrier_entity_id: int, contained: bool) -> None:
        if not self.enabled:
            raise RuntimeError("ENV-E3 custody is disabled")
        pos = int(np.searchsorted(store.object_id, np.uint64(object_id)))
        if pos >= store.count or int(store.object_id[pos]) != int(object_id):
            raise ValueError("unknown object_id")
        if int(carrier_entity_id) <= 0:
            raise ValueError("carrier_entity_id must be positive")
        store.carrier_entity_id[pos] = np.uint64(carrier_entity_id)
        store.custody_mode[pos] = np.uint8(
            ObjectCustodyMode.ATTACHED_CONTAINED if contained else ObjectCustodyMode.ATTACHED_EXPOSED
        )
        self._clear_custody_provenance(store, pos)
        self.explicit_staging_transitions += 1

    def stage_set_contained(self, store: Any, *, object_id: int, contained: bool) -> None:
        pos = int(np.searchsorted(store.object_id, np.uint64(object_id)))
        if pos >= store.count or int(store.object_id[pos]) != int(object_id):
            raise ValueError("unknown object_id")
        if int(store.carrier_entity_id[pos]) == 0:
            raise ValueError("cannot change containment of a free object")
        store.custody_mode[pos] = np.uint8(
            ObjectCustodyMode.ATTACHED_CONTAINED if contained else ObjectCustodyMode.ATTACHED_EXPOSED
        )
        self._clear_custody_provenance(store, pos)
        self.explicit_staging_transitions += 1

    def stage_release(self, store: Any, *, object_id: int) -> None:
        pos = int(np.searchsorted(store.object_id, np.uint64(object_id)))
        if pos >= store.count or int(store.object_id[pos]) != int(object_id):
            raise ValueError("unknown object_id")
        store.carrier_entity_id[pos] = np.uint64(0)
        store.custody_mode[pos] = np.uint8(ObjectCustodyMode.FREE)
        self._clear_custody_provenance(store, pos)
        self.explicit_staging_transitions += 1

    def sync(self, store: Any, entities: Any) -> None:
        """Move attached objects with their carrier; release only if identity disappeared.

        Dead/disabled carriers keep custody at their last body position, making a corpse-like
        state physically distinct from a vanished/reused entity slot and allowing zero-defense
        contested access without inventing a social "corpse ownership" rule.
        """
        if not self.enabled or store.count == 0:
            return
        id_to_row = {int(eid): i for i, eid in enumerate(np.asarray(entities.entity_id).tolist()) if int(eid) > 0}
        for obj in np.flatnonzero(store.custody_mode != int(ObjectCustodyMode.FREE)).tolist():
            carrier = int(store.carrier_entity_id[obj])
            row = id_to_row.get(carrier)
            if row is None:
                store.carrier_entity_id[obj] = np.uint64(0)
                store.custody_mode[obj] = np.uint8(ObjectCustodyMode.FREE)
                self._clear_custody_provenance(store, obj)
                self.released_missing_carrier += 1
                continue
            store.x[obj] = np.float32(entities.x[row])
            store.y[obj] = np.float32(entities.y[row])
            self.sync_updates += 1

    @staticmethod
    def _periodic_distance(cfg: SimulationConfig, ax: float, ay: float, bx: float, by: float) -> float:
        dx = abs(float(ax) - float(bx))
        dy = abs(float(ay) - float(by))
        if cfg.world.periodic:
            dx = min(dx, float(cfg.world.width) - dx)
            dy = min(dy, float(cfg.world.height) - dy)
        return float(math.hypot(dx, dy))

    def settle_transition(
        self, *, cfg: SimulationConfig, store: Any, entities: Any, actor_row: int,
        object_id: int, transition: int, tick: int, contact_radius: float,
        source_action_event_id: int = 0, source_action_event_tick: int | None = None,
    ) -> ObjectCustodyTransitionResult:
        """Settle one low-semantic endogenous custody transition.

        The transition is objective world physics only.  It does not decide which
        transition an entity should request.  A subject-side owner must select the
        target from subject-visible observation before calling this seam.
        """
        actor = int(actor_row)
        actor_id = 0
        if 0 <= actor < int(np.asarray(entities.entity_id).size):
            actor_id = int(entities.entity_id[actor])
        def result(
            failure: ObjectCustodyTransitionFailure, *, success: bool = False,
            previous_carrier: int = 0, resulting_carrier: int = 0,
            previous_mode: int = int(ObjectCustodyMode.FREE),
            resulting_mode: int = int(ObjectCustodyMode.FREE),
            contested: bool = False, energy_cost: float = 0.0, integrity_damage: float = 0.0,
        ) -> ObjectCustodyTransitionResult:
            return ObjectCustodyTransitionResult(
                success=bool(success), failure=failure, object_id=int(object_id),
                actor_entity_id=int(actor_id), previous_carrier_entity_id=int(previous_carrier),
                resulting_carrier_entity_id=int(resulting_carrier), previous_mode=int(previous_mode),
                resulting_mode=int(resulting_mode), contested=bool(contested),
                energy_cost=float(energy_cost), integrity_damage=float(integrity_damage),
                source_action_event_id=int(source_action_event_id),
                source_action_event_tick=int(tick if source_action_event_tick is None else source_action_event_tick),
            )

        if not self.enabled:
            return result(ObjectCustodyTransitionFailure.DISABLED)
        if actor_id <= 0 or not bool(entities.alive[actor]):
            return result(ObjectCustodyTransitionFailure.INVALID_ACTOR)
        try:
            requested = ObjectCustodyTransition(int(transition))
        except ValueError:
            return result(ObjectCustodyTransitionFailure.INVALID_TRANSITION)
        if requested == ObjectCustodyTransition.NONE:
            return result(ObjectCustodyTransitionFailure.INVALID_TRANSITION)

        self.sync(store, entities)
        pos = int(np.searchsorted(store.object_id, np.uint64(object_id)))
        if pos >= store.count or int(store.object_id[pos]) != int(object_id):
            return result(ObjectCustodyTransitionFailure.INVALID_OBJECT)
        previous_carrier = int(store.carrier_entity_id[pos])
        previous_mode = int(store.custody_mode[pos])
        distance = self._periodic_distance(
            cfg, entities.x[actor], entities.y[actor], store.x[pos], store.y[pos]
        )
        if distance > float(contact_radius) + 1.0e-7:
            return result(
                ObjectCustodyTransitionFailure.OUT_OF_CONTACT_RANGE,
                previous_carrier=previous_carrier, resulting_carrier=previous_carrier,
                previous_mode=previous_mode, resulting_mode=previous_mode,
            )

        if previous_carrier not in (0, actor_id):
            if not self.detected(
                sensor_quality=float(entities.sensor_quality()[actor]), mode=previous_mode
            ):
                return result(
                    ObjectCustodyTransitionFailure.OBJECT_NOT_DETECTED,
                    previous_carrier=previous_carrier, resulting_carrier=previous_carrier,
                    previous_mode=previous_mode, resulting_mode=previous_mode,
                )

        attempt_cost = float(self.transition_energy_cost)
        if float(entities.energy[actor]) + 1.0e-12 < attempt_cost:
            return result(
                ObjectCustodyTransitionFailure.INSUFFICIENT_ENERGY,
                previous_carrier=previous_carrier, resulting_carrier=previous_carrier,
                previous_mode=previous_mode, resulting_mode=previous_mode,
            )
        if attempt_cost > 0.0:
            entities.energy[actor] = np.float32(float(entities.energy[actor]) - attempt_cost)
        self.endogenous_transition_attempts += 1
        self.endogenous_transition_energy_cost_total += attempt_cost

        desired_mode = (
            int(ObjectCustodyMode.ATTACHED_EXPOSED)
            if requested == ObjectCustodyTransition.ATTACHED_EXPOSED
            else int(ObjectCustodyMode.ATTACHED_CONTAINED)
            if requested == ObjectCustodyTransition.ATTACHED_CONTAINED
            else int(ObjectCustodyMode.FREE)
        )
        if previous_carrier == 0:
            if requested == ObjectCustodyTransition.RELEASE:
                return result(
                    ObjectCustodyTransitionFailure.NO_STATE_CHANGE,
                    previous_carrier=0, resulting_carrier=0, previous_mode=previous_mode,
                    resulting_mode=previous_mode, energy_cost=attempt_cost,
                )
            store.carrier_entity_id[pos] = np.uint64(actor_id)
            store.custody_mode[pos] = np.uint8(desired_mode)
            self._set_custody_provenance(
                store, pos, source_action_event_id=source_action_event_id,
                source_action_event_tick=int(tick if source_action_event_tick is None else source_action_event_tick),
                actor_entity_id=actor_id, actor_subject_id=int(entities.primary_subject_id[actor]),
            )
            self.endogenous_transition_successes += 1
            return result(
                ObjectCustodyTransitionFailure.NONE, success=True, previous_carrier=0,
                resulting_carrier=actor_id, previous_mode=previous_mode,
                resulting_mode=desired_mode, energy_cost=attempt_cost,
            )

        if previous_carrier == actor_id:
            if requested == ObjectCustodyTransition.RELEASE:
                store.carrier_entity_id[pos] = np.uint64(0)
                store.custody_mode[pos] = np.uint8(ObjectCustodyMode.FREE)
                self._set_custody_provenance(
                    store, pos, source_action_event_id=source_action_event_id,
                    source_action_event_tick=int(tick if source_action_event_tick is None else source_action_event_tick),
                    actor_entity_id=actor_id, actor_subject_id=int(entities.primary_subject_id[actor]),
                )
                self.endogenous_transition_successes += 1
                return result(
                    ObjectCustodyTransitionFailure.NONE, success=True, previous_carrier=actor_id,
                    resulting_carrier=0, previous_mode=previous_mode,
                    resulting_mode=int(ObjectCustodyMode.FREE), energy_cost=attempt_cost,
                )
            if previous_mode == desired_mode:
                return result(
                    ObjectCustodyTransitionFailure.NO_STATE_CHANGE, previous_carrier=actor_id,
                    resulting_carrier=actor_id, previous_mode=previous_mode,
                    resulting_mode=previous_mode, energy_cost=attempt_cost,
                )
            store.custody_mode[pos] = np.uint8(desired_mode)
            self._set_custody_provenance(
                store, pos, source_action_event_id=source_action_event_id,
                source_action_event_tick=int(tick if source_action_event_tick is None else source_action_event_tick),
                actor_entity_id=actor_id, actor_subject_id=int(entities.primary_subject_id[actor]),
            )
            self.endogenous_transition_successes += 1
            return result(
                ObjectCustodyTransitionFailure.NONE, success=True, previous_carrier=actor_id,
                resulting_carrier=actor_id, previous_mode=previous_mode,
                resulting_mode=desired_mode, energy_cost=attempt_cost,
            )

        if requested == ObjectCustodyTransition.RELEASE:
            return result(
                ObjectCustodyTransitionFailure.INVALID_TRANSITION,
                previous_carrier=previous_carrier, resulting_carrier=previous_carrier,
                previous_mode=previous_mode, resulting_mode=previous_mode, energy_cost=attempt_cost,
            )
        if not self.contested_enabled:
            return result(
                ObjectCustodyTransitionFailure.PHYSICALLY_INACCESSIBLE,
                previous_carrier=previous_carrier, resulting_carrier=previous_carrier,
                previous_mode=previous_mode, resulting_mode=previous_mode, energy_cost=attempt_cost,
            )
        id_to_row = {
            int(eid): i for i, eid in enumerate(np.asarray(entities.entity_id).tolist()) if int(eid) > 0
        }
        carrier_row = id_to_row.get(previous_carrier)
        if carrier_row is None:
            return result(
                ObjectCustodyTransitionFailure.PHYSICALLY_INACCESSIBLE,
                previous_carrier=previous_carrier, resulting_carrier=previous_carrier,
                previous_mode=previous_mode, resulting_mode=previous_mode, energy_cost=attempt_cost,
            )
        contest = self.contested_access(
            cfg=cfg, entities=entities, actor_row=actor, carrier_row=int(carrier_row),
            object_id=int(object_id), mode=previous_mode, tick=int(tick),
        )
        self.endogenous_contested_transition_attempts += 1
        if not contest.allowed:
            damage = self.settle_contested_failure_consequence(entities=entities, actor_row=actor)
            self.endogenous_contested_transition_losses += 1
            failure = (
                ObjectCustodyTransitionFailure.OBJECT_NOT_DETECTED
                if not contest.detected else ObjectCustodyTransitionFailure.CONTESTED_ACCESS_LOST
            )
            return result(
                failure, previous_carrier=previous_carrier, resulting_carrier=previous_carrier,
                previous_mode=previous_mode, resulting_mode=previous_mode, contested=True,
                energy_cost=attempt_cost, integrity_damage=damage,
            )
        store.carrier_entity_id[pos] = np.uint64(actor_id)
        store.custody_mode[pos] = np.uint8(desired_mode)
        self._set_custody_provenance(
            store, pos, source_action_event_id=source_action_event_id,
            source_action_event_tick=int(tick if source_action_event_tick is None else source_action_event_tick),
            actor_entity_id=actor_id, actor_subject_id=int(entities.primary_subject_id[actor]),
        )
        self.endogenous_transition_successes += 1
        return result(
            ObjectCustodyTransitionFailure.NONE, success=True, previous_carrier=previous_carrier,
            resulting_carrier=actor_id, previous_mode=previous_mode, resulting_mode=desired_mode,
            contested=True, energy_cost=attempt_cost,
        )

    @staticmethod
    def _stable_group_draw(*, object_id: int, tick: int, participant_ids: tuple[int, ...]) -> float:
        payload = f"{object_id}:{tick}:" + ":".join(str(value) for value in sorted(participant_ids))
        word = int.from_bytes(hashlib.blake2b(payload.encode("ascii"), digest_size=8).digest(), "big")
        return (word + 0.5) / float(1 << 64)

    def settle_transition_batch(
        self,
        *,
        cfg: SimulationConfig,
        store: Any,
        entities: Any,
        actor_rows: np.ndarray,
        object_ids: np.ndarray,
        transitions: np.ndarray,
        tick: int,
        contact_radius: float,
        source_action_event_ids: np.ndarray | None = None,
        source_action_event_ticks: np.ndarray | None = None,
    ) -> tuple[ObjectCustodyTransitionResult, ...]:
        """Settle simultaneous custody requests without entity-row ordering bias.

        All requests are validated and charged against the same pre-settlement
        custody snapshot.  Requests for the same object are then arbitrated as
        one symmetric physical contest.  For a carried object the pre-tick
        carrier is the incumbent; challenger log-weight uses the same base
        access logit and agility difference as ``contested_access``.  With one
        challenger this therefore reduces to the existing pairwise logistic
        contract.  Stable entity IDs key deterministic randomness but never
        receive a privileged score or semantic role.
        """
        rows = np.asarray(actor_rows, dtype=np.int32)
        oids = np.asarray(object_ids, dtype=np.uint64)
        requested_raw = np.asarray(transitions, dtype=np.int16)
        if rows.ndim != 1 or oids.shape != rows.shape or requested_raw.shape != rows.shape:
            raise ValueError("ENV-E3A transition batch arrays must be aligned 1D vectors")
        source_ids = (
            np.zeros(rows.size, dtype=np.uint64)
            if source_action_event_ids is None
            else np.asarray(source_action_event_ids, dtype=np.uint64)
        )
        source_ticks = (
            np.full(rows.size, int(tick), dtype=np.int64)
            if source_action_event_ticks is None
            else np.asarray(source_action_event_ticks, dtype=np.int64)
        )
        if source_ids.shape != rows.shape or source_ticks.shape != rows.shape:
            raise ValueError("ENV-E3A transition provenance arrays must align with requests")
        if rows.size == 0:
            return ()
        self.sync(store, entities)
        self.endogenous_batch_settlements += 1
        id_to_row = {
            int(eid): i for i, eid in enumerate(np.asarray(entities.entity_id).tolist()) if int(eid) > 0
        }
        pre_carrier = np.asarray(store.carrier_entity_id, dtype=np.uint64).copy()
        pre_mode = np.asarray(store.custody_mode, dtype=np.uint8).copy()
        actor_ids = np.asarray(entities.entity_id[rows], dtype=np.uint64)
        results: list[ObjectCustodyTransitionResult | None] = [None] * int(rows.size)
        eligible_by_object: dict[int, list[int]] = {}

        def make_result(
            i: int,
            failure: ObjectCustodyTransitionFailure,
            *,
            success: bool = False,
            previous_carrier: int = 0,
            resulting_carrier: int = 0,
            previous_mode: int = int(ObjectCustodyMode.FREE),
            resulting_mode: int = int(ObjectCustodyMode.FREE),
            contested: bool = False,
            energy_cost: float = 0.0,
            integrity_damage: float = 0.0,
        ) -> ObjectCustodyTransitionResult:
            return ObjectCustodyTransitionResult(
                success=bool(success), failure=failure, object_id=int(oids[i]),
                actor_entity_id=int(actor_ids[i]), previous_carrier_entity_id=int(previous_carrier),
                resulting_carrier_entity_id=int(resulting_carrier), previous_mode=int(previous_mode),
                resulting_mode=int(resulting_mode), contested=bool(contested),
                energy_cost=float(energy_cost), integrity_damage=float(integrity_damage),
                source_action_event_id=int(source_ids[i]),
                source_action_event_tick=int(source_ticks[i]),
            )

        attempt_cost = float(self.transition_energy_cost)
        for i, actor in enumerate(rows.tolist()):
            actor_id = int(actor_ids[i])
            if not self.enabled:
                results[i] = make_result(i, ObjectCustodyTransitionFailure.DISABLED)
                continue
            if actor_id <= 0 or actor < 0 or actor >= int(np.asarray(entities.entity_id).size) or not bool(entities.alive[actor]):
                results[i] = make_result(i, ObjectCustodyTransitionFailure.INVALID_ACTOR)
                continue
            try:
                requested = ObjectCustodyTransition(int(requested_raw[i]))
            except ValueError:
                results[i] = make_result(i, ObjectCustodyTransitionFailure.INVALID_TRANSITION)
                continue
            if requested == ObjectCustodyTransition.NONE:
                results[i] = make_result(i, ObjectCustodyTransitionFailure.INVALID_TRANSITION)
                continue
            pos = int(np.searchsorted(store.object_id, oids[i]))
            if pos >= store.count or int(store.object_id[pos]) != int(oids[i]):
                results[i] = make_result(i, ObjectCustodyTransitionFailure.INVALID_OBJECT)
                continue
            previous_carrier = int(pre_carrier[pos])
            previous_mode = int(pre_mode[pos])
            distance = self._periodic_distance(
                cfg, entities.x[actor], entities.y[actor], store.x[pos], store.y[pos]
            )
            if distance > float(contact_radius) + 1.0e-7:
                results[i] = make_result(
                    i, ObjectCustodyTransitionFailure.OUT_OF_CONTACT_RANGE,
                    previous_carrier=previous_carrier, resulting_carrier=previous_carrier,
                    previous_mode=previous_mode, resulting_mode=previous_mode,
                )
                continue
            if previous_carrier not in (0, actor_id):
                if not self.detected(sensor_quality=float(entities.sensor_quality()[actor]), mode=previous_mode):
                    results[i] = make_result(
                        i, ObjectCustodyTransitionFailure.OBJECT_NOT_DETECTED,
                        previous_carrier=previous_carrier, resulting_carrier=previous_carrier,
                        previous_mode=previous_mode, resulting_mode=previous_mode,
                    )
                    continue
                if requested == ObjectCustodyTransition.RELEASE:
                    # A non-carrier cannot release someone else's physical relation.
                    results[i] = make_result(
                        i, ObjectCustodyTransitionFailure.INVALID_TRANSITION,
                        previous_carrier=previous_carrier, resulting_carrier=previous_carrier,
                        previous_mode=previous_mode, resulting_mode=previous_mode,
                    )
                    continue
                if not self.contested_enabled:
                    results[i] = make_result(
                        i, ObjectCustodyTransitionFailure.PHYSICALLY_INACCESSIBLE,
                        previous_carrier=previous_carrier, resulting_carrier=previous_carrier,
                        previous_mode=previous_mode, resulting_mode=previous_mode,
                    )
                    continue
            if previous_carrier == 0 and requested == ObjectCustodyTransition.RELEASE:
                results[i] = make_result(
                    i, ObjectCustodyTransitionFailure.INVALID_TRANSITION,
                    previous_carrier=0, resulting_carrier=0,
                    previous_mode=previous_mode, resulting_mode=previous_mode,
                )
                continue
            if float(entities.energy[actor]) + 1.0e-12 < attempt_cost:
                results[i] = make_result(
                    i, ObjectCustodyTransitionFailure.INSUFFICIENT_ENERGY,
                    previous_carrier=previous_carrier, resulting_carrier=previous_carrier,
                    previous_mode=previous_mode, resulting_mode=previous_mode,
                )
                continue
            if attempt_cost > 0.0:
                entities.energy[actor] = np.float32(float(entities.energy[actor]) - attempt_cost)
            self.endogenous_transition_attempts += 1
            self.endogenous_transition_energy_cost_total += attempt_cost
            eligible_by_object.setdefault(pos, []).append(i)

        for pos, indices in eligible_by_object.items():
            previous_carrier = int(pre_carrier[pos])
            previous_mode = int(pre_mode[pos])
            oid = int(store.object_id[pos])
            carrier_row = id_to_row.get(previous_carrier) if previous_carrier else None
            self_indices = [i for i in indices if int(actor_ids[i]) == previous_carrier and previous_carrier != 0]
            challenger_indices = sorted(
                (i for i in indices if int(actor_ids[i]) != previous_carrier),
                key=lambda i: int(actor_ids[i]),
            )

            winner_index: int | None = None
            incumbent_wins = previous_carrier != 0
            if previous_carrier == 0:
                if len(challenger_indices) == 1:
                    winner_index = challenger_indices[0]
                elif challenger_indices:
                    self.endogenous_multi_actor_object_contests += 1
                    participant_ids = tuple(int(actor_ids[i]) for i in challenger_indices)
                    logits = np.asarray([
                        self.contested_agility_scale * self._agility(entities, int(rows[i]), cfg.entities.max_energy)
                        for i in challenger_indices
                    ], dtype=np.float64)
                    weights = np.exp(logits - np.max(logits))
                    draw = self._stable_group_draw(object_id=oid, tick=int(tick), participant_ids=participant_ids)
                    threshold = draw * float(weights.sum())
                    cursor = 0.0
                    for local, weight in zip(challenger_indices, weights.tolist(), strict=True):
                        cursor += float(weight)
                        if threshold <= cursor:
                            winner_index = local
                            break
                    if winner_index is None:
                        winner_index = challenger_indices[-1]
            elif challenger_indices:
                self.endogenous_contested_transition_attempts += len(challenger_indices)
                self.contested_attempts += len(challenger_indices)
                self.contested_detected += len(challenger_indices)
                if len(challenger_indices) > 1 or self_indices:
                    self.endogenous_multi_actor_object_contests += 1
                if carrier_row is None:
                    # Identity disappeared after the pre-snapshot: no challenger
                    # receives a row-order advantage; all requests fail this tick.
                    incumbent_wins = True
                else:
                    carrier_agility = self._agility(entities, int(carrier_row), cfg.entities.max_energy)
                    base = self.contained_access_base_probability if previous_mode == int(ObjectCustodyMode.ATTACHED_CONTAINED) else 0.5
                    base = float(np.clip(base, 1e-9, 1.0 - 1e-9))
                    prior = math.log(base / (1.0 - base))
                    participant_ids = (previous_carrier,) + tuple(int(actor_ids[i]) for i in challenger_indices)
                    if len(challenger_indices) == 1:
                        challenger = challenger_indices[0]
                        probability = 1.0 / (1.0 + math.exp(-float(np.clip(
                            prior + self.contested_agility_scale * (
                                self._agility(entities, int(rows[challenger]), cfg.entities.max_energy) - carrier_agility
                            ), -60.0, 60.0
                        ))))
                        draw = self._stable_draw(
                            actor_id=int(actor_ids[challenger]), carrier_id=previous_carrier,
                            object_id=oid, tick=int(tick),
                        )
                        if draw < probability:
                            winner_index = challenger
                            incumbent_wins = False
                    else:
                        logits = [self.contested_agility_scale * carrier_agility]
                        logits.extend(
                            prior + self.contested_agility_scale * self._agility(entities, int(rows[i]), cfg.entities.max_energy)
                            for i in challenger_indices
                        )
                        values = np.asarray(logits, dtype=np.float64)
                        weights = np.exp(values - np.max(values))
                        draw = self._stable_group_draw(object_id=oid, tick=int(tick), participant_ids=participant_ids)
                        threshold = draw * float(weights.sum())
                        cursor = 0.0
                        selected = 0
                        for j, weight in enumerate(weights.tolist()):
                            cursor += float(weight)
                            if threshold <= cursor:
                                selected = j
                                break
                        if selected > 0:
                            winner_index = challenger_indices[selected - 1]
                            incumbent_wins = False
                    self.contested_allowed += int(not incumbent_wins)

            if winner_index is not None:
                winner_id = int(actor_ids[winner_index])
                requested = ObjectCustodyTransition(int(requested_raw[winner_index]))
                desired_mode = (
                    int(ObjectCustodyMode.ATTACHED_EXPOSED)
                    if requested == ObjectCustodyTransition.ATTACHED_EXPOSED
                    else int(ObjectCustodyMode.ATTACHED_CONTAINED)
                )
                store.carrier_entity_id[pos] = np.uint64(winner_id)
                store.custody_mode[pos] = np.uint8(desired_mode)
                self._set_custody_provenance(
                    store, pos, source_action_event_id=int(source_ids[winner_index]),
                    source_action_event_tick=int(source_ticks[winner_index]), actor_entity_id=winner_id,
                    actor_subject_id=int(entities.primary_subject_id[int(rows[winner_index])]),
                )
                self.endogenous_transition_successes += 1
                results[winner_index] = make_result(
                    winner_index, ObjectCustodyTransitionFailure.NONE, success=True,
                    previous_carrier=previous_carrier, resulting_carrier=winner_id,
                    previous_mode=previous_mode, resulting_mode=desired_mode,
                    contested=(len(indices) > 1 or previous_carrier not in (0, winner_id)),
                    energy_cost=attempt_cost,
                )
            elif previous_carrier != 0 and incumbent_wins and self_indices:
                # At most one request per actor is emitted by SUBJ-OA1.
                i = self_indices[0]
                requested = ObjectCustodyTransition(int(requested_raw[i]))
                if requested == ObjectCustodyTransition.RELEASE:
                    store.carrier_entity_id[pos] = np.uint64(0)
                    store.custody_mode[pos] = np.uint8(ObjectCustodyMode.FREE)
                    self._set_custody_provenance(
                        store, pos, source_action_event_id=int(source_ids[i]),
                        source_action_event_tick=int(source_ticks[i]), actor_entity_id=actor_id,
                        actor_subject_id=int(entities.primary_subject_id[int(rows[i])]),
                    )
                    self.endogenous_transition_successes += 1
                    results[i] = make_result(
                        i, ObjectCustodyTransitionFailure.NONE, success=True,
                        previous_carrier=previous_carrier, resulting_carrier=0,
                        previous_mode=previous_mode, resulting_mode=int(ObjectCustodyMode.FREE),
                        contested=bool(challenger_indices), energy_cost=attempt_cost,
                    )
                else:
                    desired_mode = (
                        int(ObjectCustodyMode.ATTACHED_EXPOSED)
                        if requested == ObjectCustodyTransition.ATTACHED_EXPOSED
                        else int(ObjectCustodyMode.ATTACHED_CONTAINED)
                    )
                    if desired_mode == previous_mode:
                        results[i] = make_result(
                            i, ObjectCustodyTransitionFailure.NO_STATE_CHANGE,
                            previous_carrier=previous_carrier, resulting_carrier=previous_carrier,
                            previous_mode=previous_mode, resulting_mode=previous_mode,
                            contested=bool(challenger_indices), energy_cost=attempt_cost,
                        )
                    else:
                        store.custody_mode[pos] = np.uint8(desired_mode)
                        self._set_custody_provenance(
                            store, pos, source_action_event_id=int(source_ids[i]),
                            source_action_event_tick=int(source_ticks[i]), actor_entity_id=int(actor_ids[i]),
                            actor_subject_id=int(entities.primary_subject_id[int(rows[i])]),
                        )
                        self.endogenous_transition_successes += 1
                        results[i] = make_result(
                            i, ObjectCustodyTransitionFailure.NONE, success=True,
                            previous_carrier=previous_carrier, resulting_carrier=previous_carrier,
                            previous_mode=previous_mode, resulting_mode=desired_mode,
                            contested=bool(challenger_indices), energy_cost=attempt_cost,
                        )

            # Any eligible requester without a result lost a simultaneous
            # contest or issued a self request superseded by a challenger.
            for i in indices:
                if results[i] is not None:
                    continue
                contested = bool(len(indices) > 1 or previous_carrier not in (0, int(actor_ids[i])))
                damage = (
                    self.settle_contested_failure_consequence(entities=entities, actor_row=int(rows[i]))
                    if contested else 0.0
                )
                if contested:
                    self.endogenous_contested_transition_losses += 1
                current_carrier = int(store.carrier_entity_id[pos])
                current_mode = int(store.custody_mode[pos])
                results[i] = make_result(
                    i,
                    ObjectCustodyTransitionFailure.CONTESTED_ACCESS_LOST if contested else ObjectCustodyTransitionFailure.NO_STATE_CHANGE,
                    previous_carrier=previous_carrier, resulting_carrier=current_carrier,
                    previous_mode=previous_mode, resulting_mode=current_mode,
                    contested=contested, energy_cost=attempt_cost, integrity_damage=damage,
                )

        if any(item is None for item in results):
            raise RuntimeError("ENV-E3A transition batch left an unsettled request")
        return tuple(item for item in results if item is not None)

    def settle_contested_failure_consequence(self, *, entities: Any, actor_row: int) -> float:
        """Apply the uniform objective consequence for one failed contested attempt."""
        configured = float(self.contested_failure_integrity_cost)
        if configured <= 0.0:
            return 0.0
        row = int(actor_row)
        before = max(float(entities.integrity[row]), 0.0)
        paid = min(before, configured)
        entities.integrity[row] = np.float32(max(before - paid, 0.0))
        self.contested_failure_consequence_events += 1
        self.endogenous_contested_integrity_damage_total += paid
        self.contested_failure_consequence_energy_or_integrity_shortfall_total += configured - paid
        return float(paid)

    def settle_contained_maintenance(self, *, store: Any, entities: Any) -> dict[str, float | int]:
        """Debit uniform per-object maintenance from living contained carriers.

        This is ordinary world physics: it reads only the current physical
        custody relation and carrier energy.  It does not inspect selected
        Action, lineage, population, fitness, or outcome.  Zero cost is fully
        inert for archived ENV-E3 studies.
        """
        if not self.enabled or self.contained_maintenance_energy_cost <= 0.0 or store.count == 0:
            return {"object_ticks": 0, "requested_energy": 0.0, "paid_energy": 0.0, "shortfall_energy": 0.0}
        id_to_row = {
            int(eid): i for i, eid in enumerate(np.asarray(entities.entity_id).tolist())
            if int(eid) > 0 and bool(entities.alive[i])
        }
        counts: dict[int, int] = {}
        for obj in np.flatnonzero(store.custody_mode == int(ObjectCustodyMode.ATTACHED_CONTAINED)).tolist():
            carrier = int(store.carrier_entity_id[obj])
            row = id_to_row.get(carrier)
            if row is not None:
                counts[row] = counts.get(row, 0) + 1
        requested_total = 0.0
        paid_total = 0.0
        object_ticks = 0
        per_object = float(self.contained_maintenance_energy_cost)
        for row, count in counts.items():
            requested = per_object * int(count)
            available = max(float(entities.energy[row]), 0.0)
            paid = min(available, requested)
            entities.energy[row] = np.float32(max(available - paid, 0.0))
            requested_total += requested
            paid_total += paid
            object_ticks += int(count)
        shortfall = requested_total - paid_total
        self.contained_maintenance_ticks += 1
        self.contained_maintenance_object_ticks += object_ticks
        self.contained_maintenance_energy_cost_total += paid_total
        self.contained_maintenance_energy_shortfall_total += shortfall
        return {
            "object_ticks": int(object_ticks),
            "requested_energy": float(requested_total),
            "paid_energy": float(paid_total),
            "shortfall_energy": float(shortfall),
        }

    def exposure_scales(self, store: Any, indices: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        modes = np.asarray(store.custody_mode[indices], dtype=np.uint8)
        contained = modes == int(ObjectCustodyMode.ATTACHED_CONTAINED)
        emission = np.where(contained, self.contained_emission_scale, 1.0).astype(np.float32)
        structure = np.where(contained, self.contained_structure_scale, 1.0).astype(np.float32)
        return emission, structure

    def detection_scale(self, mode: int) -> float:
        if int(mode) == int(ObjectCustodyMode.ATTACHED_CONTAINED):
            return max(self.contained_emission_scale, self.contained_structure_scale)
        return 1.0

    def detected(self, *, sensor_quality: float, mode: int) -> bool:
        if int(mode) == int(ObjectCustodyMode.FREE):
            return True
        return float(sensor_quality) * self.detection_scale(mode) >= self.detection_threshold

    @staticmethod
    def _agility(entities: Any, row: int, max_energy: float, *, alive_defense: bool = True) -> float:
        gene = float(np.clip(entities.genotype[row, 5], -1.0, 1.0))
        base = 0.35 + 0.10 * gene
        if not alive_defense or not bool(entities.alive[row]):
            return 0.0
        energy = float(np.clip(float(entities.energy[row]) / max(max_energy, 1e-12), 0.0, 1.0))
        integrity = float(np.clip(float(entities.integrity[row]), 0.0, 1.0))
        return base * math.sqrt(energy * integrity)

    @staticmethod
    def _stable_draw(*, actor_id: int, carrier_id: int, object_id: int, tick: int) -> float:
        payload = f"{actor_id}:{carrier_id}:{object_id}:{tick}".encode("ascii")
        word = int.from_bytes(hashlib.blake2b(payload, digest_size=8).digest(), "big")
        return (word + 0.5) / float(1 << 64)

    def contested_access(
        self, *, cfg: SimulationConfig, entities: Any, actor_row: int, carrier_row: int,
        object_id: int, mode: int, tick: int,
    ) -> ContestedAccessResult:
        actor_id = int(entities.entity_id[actor_row])
        carrier_id = int(entities.entity_id[carrier_row])
        quality = float(entities.sensor_quality()[actor_row])
        detected = self.detected(sensor_quality=quality, mode=mode)
        actor_agility = self._agility(entities, actor_row, cfg.entities.max_energy)
        carrier_alive = bool(entities.alive[carrier_row])
        carrier_agility = self._agility(entities, carrier_row, cfg.entities.max_energy)
        if int(mode) == int(ObjectCustodyMode.ATTACHED_CONTAINED):
            base = self.contained_access_base_probability
        else:
            base = self.exposed_access_base_probability
        base = float(np.clip(base, 1e-9, 1.0 - 1e-9))
        logit = math.log(base / (1.0 - base)) + self.contested_agility_scale * (actor_agility - carrier_agility)
        probability = 1.0 / (1.0 + math.exp(-float(np.clip(logit, -60.0, 60.0))))
        draw = self._stable_draw(actor_id=actor_id, carrier_id=carrier_id, object_id=object_id, tick=tick)
        allowed = bool(detected and (draw < probability))
        self.contested_attempts += 1
        self.contested_detected += int(detected)
        self.contested_allowed += int(allowed)
        return ContestedAccessResult(
            detected=bool(detected), allowed=allowed, probability=float(probability), draw=float(draw),
            actor_agility=float(actor_agility), carrier_agility=float(carrier_agility), carrier_alive=carrier_alive,
        )

    def audit_payload(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "enabled": self.enabled,
            "social_ownership_world_truth": False,
            "carrier_entity_id_subject_visible": False,
            "custody_mode_subject_visible": False,
            "custody_transition_provenance_subject_visible": False,
            "custody_transition_provenance_policy_consumer": False,
            "custody_transition_provenance_random_stream_consumer": False,
            "custody_transition_provenance_semantic_world_identity_input": False,
            "contained_emission_scale": self.contained_emission_scale,
            "contained_structure_scale": self.contained_structure_scale,
            "detection_threshold": self.detection_threshold,
            "contested_access_schema": self.contested_access_schema,
            "contained_access_base_probability": self.contained_access_base_probability,
            "exposed_access_base_probability": self.exposed_access_base_probability,
            "contested_agility_scale": self.contested_agility_scale,
            "transition_energy_cost": self.transition_energy_cost,
            "contested_failure_integrity_cost": self.contested_failure_integrity_cost,
            "contained_maintenance_energy_cost": self.contained_maintenance_energy_cost,
            "explicit_staging_transitions": self.explicit_staging_transitions,
            "endogenous_transition_attempts": self.endogenous_transition_attempts,
            "endogenous_transition_successes": self.endogenous_transition_successes,
            "endogenous_contested_transition_attempts": self.endogenous_contested_transition_attempts,
            "endogenous_contested_transition_losses": self.endogenous_contested_transition_losses,
            "endogenous_transition_energy_cost_total": self.endogenous_transition_energy_cost_total,
            "endogenous_contested_integrity_damage_total": self.endogenous_contested_integrity_damage_total,
            "endogenous_batch_settlements": self.endogenous_batch_settlements,
            "endogenous_multi_actor_object_contests": self.endogenous_multi_actor_object_contests,
            "simultaneous_request_arbitration": "prestate-symmetric-softmax-v1",
            "entity_row_order_controls_winner": False,
            "contained_maintenance_ticks": self.contained_maintenance_ticks,
            "contained_maintenance_object_ticks": self.contained_maintenance_object_ticks,
            "contained_maintenance_energy_cost_total": self.contained_maintenance_energy_cost_total,
            "contained_maintenance_energy_shortfall_total": self.contained_maintenance_energy_shortfall_total,
            "contained_maintenance_reads_action_or_outcome": False,
            "contested_failure_consequence_events": self.contested_failure_consequence_events,
            "contested_failure_consequence_shortfall_total": self.contested_failure_consequence_energy_or_integrity_shortfall_total,
            "contested_failure_consequence_uniform_across_interaction_kinds": True,
            "sync_updates": self.sync_updates,
            "released_missing_carrier": self.released_missing_carrier,
            "contested_attempts": self.contested_attempts,
            "contested_detected": self.contested_detected,
            "contested_allowed": self.contested_allowed,
            "population_feedback": False,
            "lineage_feedback": False,
            "outcome_feedback": False,
        }


__all__ = [
    "CONTEST_SCHEMA", "CUSTODY_SCHEMA", "ContestedAccessResult", "ObjectCustodyMode",
    "ObjectCustodySystem", "ObjectCustodyTransition", "ObjectCustodyTransitionFailure",
    "ObjectCustodyTransitionResult",
]
