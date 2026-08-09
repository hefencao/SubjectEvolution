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
    contested_agility_scale: float
    explicit_staging_transitions: int = 0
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
            contested_agility_scale=float(e.environment_object_contested_agility_scale),
        )

    @property
    def enabled(self) -> bool:
        return self.schema == CUSTODY_SCHEMA

    @property
    def contested_enabled(self) -> bool:
        return self.contested_access_schema == CONTEST_SCHEMA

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
        self.explicit_staging_transitions += 1

    def stage_release(self, store: Any, *, object_id: int) -> None:
        pos = int(np.searchsorted(store.object_id, np.uint64(object_id)))
        if pos >= store.count or int(store.object_id[pos]) != int(object_id):
            raise ValueError("unknown object_id")
        store.carrier_entity_id[pos] = np.uint64(0)
        store.custody_mode[pos] = np.uint8(ObjectCustodyMode.FREE)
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
                self.released_missing_carrier += 1
                continue
            store.x[obj] = np.float32(entities.x[row])
            store.y[obj] = np.float32(entities.y[row])
            self.sync_updates += 1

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
            base = 0.5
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
            "contained_emission_scale": self.contained_emission_scale,
            "contained_structure_scale": self.contained_structure_scale,
            "detection_threshold": self.detection_threshold,
            "contested_access_schema": self.contested_access_schema,
            "contained_access_base_probability": self.contained_access_base_probability,
            "contested_agility_scale": self.contested_agility_scale,
            "explicit_staging_transitions": self.explicit_staging_transitions,
            "sync_updates": self.sync_updates,
            "released_missing_carrier": self.released_missing_carrier,
            "contested_attempts": self.contested_attempts,
            "contested_detected": self.contested_detected,
            "contested_allowed": self.contested_allowed,
            "population_feedback": False,
            "lineage_feedback": False,
            "outcome_feedback": False,
        }


__all__ = ["CONTEST_SCHEMA", "CUSTODY_SCHEMA", "ContestedAccessResult", "ObjectCustodyMode", "ObjectCustodySystem"]
