"""Sparse multi-axis environment-object substrate (ENV-A).

ENV-A intentionally provides only identity and objective state storage.  No
subject action, observation, lifecycle, process, reward, or policy path reads
this store yet.  Later ENV stages may operate on the same arrays through
explicitly versioned interfaces.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Any

import numpy as np

from ..cfg import SimulationConfig


SPARSE_MULTI_AXIS_OBJECT_SCHEMA = "sparse-multi-axis-object-substrate-v1"
MATERIAL_CHANNELS = 4
EMISSION_CHANNELS = 4


@dataclass
class EnvironmentObjectStore:
    schema: str
    object_id: np.ndarray
    x: np.ndarray
    y: np.ndarray
    material_state: np.ndarray
    emission_state: np.ndarray
    mass: np.ndarray
    temperature: np.ndarray
    integrity: np.ndarray
    mobility: np.ndarray
    # ENV-E3 physical custody.  carrier_entity_id is not social ownership.
    carrier_entity_id: np.ndarray
    custody_mode: np.ndarray
    # Observer-side causal provenance for the latest endogenous transition that
    # established the current custody state.  These coordinates never enter
    # subject observation, policy, randomness, or semantic world identity.
    custody_source_event_id: np.ndarray
    custody_source_event_tick: np.ndarray
    custody_source_actor_entity_id: np.ndarray
    custody_source_actor_subject_id: np.ndarray

    @classmethod
    def from_config(cls, cfg: SimulationConfig) -> "EnvironmentObjectStore":
        specs = tuple(cfg.environment.environment_objects)
        if cfg.environment.environment_object_schema != SPARSE_MULTI_AXIS_OBJECT_SCHEMA:
            specs = ()
        count = len(specs)
        if count:
            object_id = np.asarray([item.object_id for item in specs], dtype=np.uint64)
            position = np.asarray([item.position for item in specs], dtype=np.float32)
            material = np.asarray([item.material_state for item in specs], dtype=np.float32)
            mass = np.asarray([item.mass for item in specs], dtype=np.float32)
            temperature = np.asarray([item.temperature for item in specs], dtype=np.float32)
            integrity = np.asarray([item.integrity for item in specs], dtype=np.float32)
            mobility = np.asarray([item.mobility for item in specs], dtype=np.float32)
        else:
            object_id = np.zeros(0, dtype=np.uint64)
            position = np.zeros((0, 2), dtype=np.float32)
            material = np.zeros((0, MATERIAL_CHANNELS), dtype=np.float32)
            mass = np.zeros(0, dtype=np.float32)
            temperature = np.zeros(0, dtype=np.float32)
            integrity = np.zeros(0, dtype=np.float32)
            mobility = np.zeros(0, dtype=np.float32)
        store = cls(
            schema=str(cfg.environment.environment_object_schema),
            object_id=object_id,
            x=position[:, 0].copy(),
            y=position[:, 1].copy(),
            material_state=material,
            emission_state=np.zeros((count, EMISSION_CHANNELS), dtype=np.float32),
            mass=mass,
            temperature=temperature,
            integrity=integrity,
            mobility=mobility,
            carrier_entity_id=np.zeros(count, dtype=np.uint64),
            custody_mode=np.zeros(count, dtype=np.uint8),
            custody_source_event_id=np.zeros(count, dtype=np.uint64),
            custody_source_event_tick=np.full(count, -1, dtype=np.int64),
            custody_source_actor_entity_id=np.zeros(count, dtype=np.uint64),
            custody_source_actor_subject_id=np.zeros(count, dtype=np.uint64),
        )
        store.validate(world_width=cfg.world.width, world_height=cfg.world.height)
        return store

    @property
    def count(self) -> int:
        return int(self.object_id.size)

    @property
    def enabled(self) -> bool:
        return self.schema == SPARSE_MULTI_AXIS_OBJECT_SCHEMA

    def clone(self) -> "EnvironmentObjectStore":
        return EnvironmentObjectStore(
            schema=self.schema,
            object_id=self.object_id.copy(),
            x=self.x.copy(),
            y=self.y.copy(),
            material_state=self.material_state.copy(),
            emission_state=self.emission_state.copy(),
            mass=self.mass.copy(),
            temperature=self.temperature.copy(),
            integrity=self.integrity.copy(),
            mobility=self.mobility.copy(),
            carrier_entity_id=self.carrier_entity_id.copy(),
            custody_mode=self.custody_mode.copy(),
            custody_source_event_id=self.custody_source_event_id.copy(),
            custody_source_event_tick=self.custody_source_event_tick.copy(),
            custody_source_actor_entity_id=self.custody_source_actor_entity_id.copy(),
            custody_source_actor_subject_id=self.custody_source_actor_subject_id.copy(),
        )

    def snapshot_state(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "object_id": self.object_id.copy(),
            "x": self.x.copy(),
            "y": self.y.copy(),
            "material_state": self.material_state.copy(),
            "emission_state": self.emission_state.copy(),
            "mass": self.mass.copy(),
            "temperature": self.temperature.copy(),
            "integrity": self.integrity.copy(),
            "mobility": self.mobility.copy(),
            "carrier_entity_id": self.carrier_entity_id.copy(),
            "custody_mode": self.custody_mode.copy(),
            "custody_source_event_id": self.custody_source_event_id.copy(),
            "custody_source_event_tick": self.custody_source_event_tick.copy(),
            "custody_source_actor_entity_id": self.custody_source_actor_entity_id.copy(),
            "custody_source_actor_subject_id": self.custody_source_actor_subject_id.copy(),
        }

    @classmethod
    def restore_state(cls, payload: dict[str, Any]) -> "EnvironmentObjectStore":
        return cls(
            schema=str(payload["schema"]),
            object_id=np.asarray(payload["object_id"], dtype=np.uint64).copy(),
            x=np.asarray(payload["x"], dtype=np.float32).copy(),
            y=np.asarray(payload["y"], dtype=np.float32).copy(),
            material_state=np.asarray(payload["material_state"], dtype=np.float32).copy(),
            emission_state=np.asarray(
                payload.get("emission_state", np.zeros((len(payload["object_id"]), EMISSION_CHANNELS))),
                dtype=np.float32,
            ).copy(),
            mass=np.asarray(payload["mass"], dtype=np.float32).copy(),
            temperature=np.asarray(payload["temperature"], dtype=np.float32).copy(),
            integrity=np.asarray(payload["integrity"], dtype=np.float32).copy(),
            mobility=np.asarray(payload["mobility"], dtype=np.float32).copy(),
            carrier_entity_id=np.asarray(
                payload.get("carrier_entity_id", np.zeros(len(payload["object_id"]))), dtype=np.uint64
            ).copy(),
            custody_mode=np.asarray(
                payload.get("custody_mode", np.zeros(len(payload["object_id"]))), dtype=np.uint8
            ).copy(),
            custody_source_event_id=np.asarray(
                payload.get("custody_source_event_id", np.zeros(len(payload["object_id"]))), dtype=np.uint64
            ).copy(),
            custody_source_event_tick=np.asarray(
                payload.get("custody_source_event_tick", np.full(len(payload["object_id"]), -1)), dtype=np.int64
            ).copy(),
            custody_source_actor_entity_id=np.asarray(
                payload.get("custody_source_actor_entity_id", np.zeros(len(payload["object_id"]))), dtype=np.uint64
            ).copy(),
            custody_source_actor_subject_id=np.asarray(
                payload.get("custody_source_actor_subject_id", np.zeros(len(payload["object_id"]))), dtype=np.uint64
            ).copy(),
        )

    def semantic_payload(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "schema": self.schema,
            "object_id": [int(v) for v in self.object_id.tolist()],
            "position": [
                [float(x), float(y)] for x, y in zip(self.x.tolist(), self.y.tolist(), strict=True)
            ],
            "material_state": [[float(v) for v in row] for row in self.material_state.tolist()],
            "physical_state": [
                {
                    "mass": float(self.mass[i]),
                    "temperature": float(self.temperature[i]),
                    "integrity": float(self.integrity[i]),
                    "mobility": float(self.mobility[i]),
                }
                for i in range(self.count)
            ],
        }
        # Preserve ENV-A state identities while making active ENV-B carrier
        # state part of runtime object identity as soon as it is nonzero.
        if np.any(self.emission_state != 0.0):
            payload["emission_state"] = [
                [float(v) for v in row] for row in self.emission_state.tolist()
            ]
        if np.any(self.custody_mode != 0) or np.any(self.carrier_entity_id != 0):
            payload["custody"] = [
                {"carrier_entity_id": int(self.carrier_entity_id[i]), "mode": int(self.custody_mode[i])}
                for i in range(self.count)
            ]
        return payload

    def state_sha256(self) -> str:
        encoded = json.dumps(
            self.semantic_payload(), ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()

    def validate(self, *, world_width: float, world_height: float) -> None:
        n = self.count
        if self.object_id.shape != (n,):
            raise AssertionError("environment object id shape invariant failed")
        for name in (
            "x", "y", "mass", "temperature", "integrity", "mobility",
            "carrier_entity_id", "custody_mode", "custody_source_event_id",
            "custody_source_event_tick", "custody_source_actor_entity_id",
            "custody_source_actor_subject_id",
        ):
            if getattr(self, name).shape != (n,):
                raise AssertionError(f"environment object {name} shape invariant failed")
        if self.material_state.shape != (n, MATERIAL_CHANNELS):
            raise AssertionError("environment object material shape invariant failed")
        if self.emission_state.shape != (n, EMISSION_CHANNELS):
            raise AssertionError("environment object emission shape invariant failed")
        if n == 0:
            if self.enabled:
                raise AssertionError("enabled environment object store cannot be empty")
            return
        if not self.enabled:
            raise AssertionError("disabled environment object store must be empty")
        if np.any(self.object_id == 0) or np.unique(self.object_id).size != n:
            raise AssertionError("environment object IDs must be positive and unique")
        if not np.array_equal(self.object_id, np.sort(self.object_id)):
            raise AssertionError("environment object storage order must be canonical by object_id")
        if np.any(~np.isfinite(self.x)) or np.any(~np.isfinite(self.y)):
            raise AssertionError("environment object positions must be finite")
        if np.any(self.x < 0.0) or np.any(self.x >= world_width) or np.any(self.y < 0.0) or np.any(self.y >= world_height):
            raise AssertionError("environment object positions must lie inside world bounds")
        if np.any(~np.isfinite(self.material_state)) or np.any(self.material_state < 0.0):
            raise AssertionError("environment object material state must be finite and non-negative")
        if np.any(~np.isfinite(self.emission_state)) or np.any(self.emission_state < 0.0):
            raise AssertionError("environment object emission state must be finite and non-negative")
        if np.any(~np.isfinite(self.mass)) or np.any(self.mass <= 0.0):
            raise AssertionError("environment object mass must be positive and finite")
        if np.any(~np.isfinite(self.temperature)):
            raise AssertionError("environment object temperature must be finite")
        if np.any(~np.isfinite(self.integrity)) or np.any(self.integrity < 0.0) or np.any(self.integrity > 1.0):
            raise AssertionError("environment object integrity must be in [0, 1]")
        if np.any(~np.isfinite(self.mobility)) or np.any(self.mobility < 0.0) or np.any(self.mobility > 1.0):
            raise AssertionError("environment object mobility must be in [0, 1]")
        if np.any(self.custody_mode > 2):
            raise AssertionError("environment object custody_mode must be free/exposed/contained")
        if np.any((self.custody_mode == 0) != (self.carrier_entity_id == 0)):
            raise AssertionError("free custody requires carrier 0 and attached custody requires carrier")
        source_valid = self.custody_source_event_id != 0
        if np.any(source_valid & (self.custody_source_event_tick < 0)):
            raise AssertionError("custody source event requires a non-negative tick")
        if np.any(source_valid & (self.custody_source_actor_entity_id == 0)):
            raise AssertionError("custody source event requires actor entity identity")
        if np.any(source_valid & (self.custody_source_actor_subject_id == 0)):
            raise AssertionError("custody source event requires actor subject identity")
        if np.any(~source_valid & (self.custody_source_event_tick != -1)):
            raise AssertionError("empty custody provenance requires tick -1")
        if np.any(~source_valid & (self.custody_source_actor_entity_id != 0)) or np.any(
            ~source_valid & (self.custody_source_actor_subject_id != 0)
        ):
            raise AssertionError("empty custody provenance requires zero actor identities")


__all__ = ["EMISSION_CHANNELS", "EnvironmentObjectStore", "MATERIAL_CHANNELS", "SPARSE_MULTI_AXIS_OBJECT_SCHEMA"]
