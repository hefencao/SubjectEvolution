"""Generic low-semantic process operators over sparse environment objects (ENV-B).

The process layer is deliberately world/object-only.  It never reads subject,
lineage, group, policy, fitness, or experimental outcomes.  Material-changing
operators settle synchronously from the same pre-step material snapshot.  If
multiple processes oversubscribe one source object/channel, all requests from
that source coordinate are scaled by the same factor, making config ordering
non-semantic while preventing negative stock.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import math
from typing import Any

import numpy as np

from ..cfg import EnvironmentConfig, EnvironmentObjectProcessConfig
from .objects import EMISSION_CHANNELS, EnvironmentObjectStore, MATERIAL_CHANNELS


GENERIC_OBJECT_PROCESS_SCHEMA = "generic-object-process-operators-v1"
_PROCESS_OPERATORS = ("transfer", "transform", "emit", "decay")
_OPERATOR_INDEX = {name: index for index, name in enumerate(_PROCESS_OPERATORS)}


@dataclass
class EnvironmentObjectProcessSystem:
    schema: str
    specs: tuple[EnvironmentObjectProcessConfig, ...]
    process_id: np.ndarray
    source_index: np.ndarray
    target_index: np.ndarray
    ticks_settled: int
    requested_material_by_operator: np.ndarray
    settled_material_by_operator: np.ndarray
    material_roundoff_total: float
    last_tick: int

    @classmethod
    def from_config(
        cls,
        cfg: EnvironmentConfig,
        store: EnvironmentObjectStore,
    ) -> "EnvironmentObjectProcessSystem":
        specs = (
            tuple(cfg.environment_object_processes)
            if cfg.environment_object_process_schema == GENERIC_OBJECT_PROCESS_SCHEMA
            else ()
        )
        object_index = {int(object_id): index for index, object_id in enumerate(store.object_id.tolist())}
        source_index = np.asarray(
            [object_index[int(item.source_object_id)] for item in specs], dtype=np.int32
        )
        target_index = np.asarray(
            [object_index[int(item.target_object_id)] if item.target_object_id else -1 for item in specs],
            dtype=np.int32,
        )
        return cls(
            schema=str(cfg.environment_object_process_schema),
            specs=specs,
            process_id=np.asarray([item.process_id for item in specs], dtype=np.uint64),
            source_index=source_index,
            target_index=target_index,
            ticks_settled=0,
            requested_material_by_operator=np.zeros(len(_PROCESS_OPERATORS), dtype=np.float64),
            settled_material_by_operator=np.zeros(len(_PROCESS_OPERATORS), dtype=np.float64),
            material_roundoff_total=0.0,
            last_tick=-1,
        )

    @property
    def enabled(self) -> bool:
        return self.schema == GENERIC_OBJECT_PROCESS_SCHEMA

    @property
    def count(self) -> int:
        return len(self.specs)

    def semantic_payload(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "processes": [
                {
                    "process_id": int(item.process_id),
                    "operator": item.operator,
                    "source_object_id": int(item.source_object_id),
                    "source_material_channel": int(item.source_material_channel),
                    "target_object_id": int(item.target_object_id),
                    "target_material_channel": int(item.target_material_channel),
                    "amount_per_tick": float(item.amount_per_tick),
                    "emission_channel": int(item.emission_channel),
                    "emission_gain": float(item.emission_gain),
                }
                for item in self.specs
            ],
        }

    def configured_sha256(self) -> str:
        encoded = json.dumps(
            self.semantic_payload(), ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()

    def step(self, store: EnvironmentObjectStore, *, tick: int) -> None:
        if not self.enabled:
            if self.count:
                raise AssertionError("disabled environment object process system must be empty")
            return
        if tick <= self.last_tick:
            raise AssertionError("environment object processes must settle at most once per increasing tick")
        if self.count == 0:
            raise AssertionError("enabled environment object process system cannot be empty")

        before = store.material_state.astype(np.float64, copy=True)
        requested = np.zeros(self.count, dtype=np.float64)
        demand_terms: dict[tuple[int, int], list[float]] = {}
        requested_by_operator: dict[str, list[float]] = {name: [] for name in _PROCESS_OPERATORS}
        for index, spec in enumerate(self.specs):
            if spec.operator == "emit":
                continue
            amount = float(spec.amount_per_tick)
            requested[index] = amount
            key = (int(self.source_index[index]), int(spec.source_material_channel))
            demand_terms.setdefault(key, []).append(amount)
            requested_by_operator[spec.operator].append(amount)

        scale: dict[tuple[int, int], float] = {}
        for key, terms in demand_terms.items():
            demand = math.fsum(sorted(terms))
            available = float(before[key])
            scale[key] = min(1.0, available / demand) if demand > 0.0 else 1.0

        delta_terms: dict[tuple[int, int], list[float]] = {}
        settled_by_operator: dict[str, list[float]] = {name: [] for name in _PROCESS_OPERATORS}
        for index, spec in enumerate(self.specs):
            if spec.operator == "emit":
                continue
            source_row = int(self.source_index[index])
            source_key = (source_row, int(spec.source_material_channel))
            amount = requested[index] * scale[source_key]
            delta_terms.setdefault(source_key, []).append(-amount)
            target_row = int(self.target_index[index]) if spec.operator == "transfer" else source_row
            target_key = (target_row, int(spec.target_material_channel))
            delta_terms.setdefault(target_key, []).append(amount)
            settled_by_operator[spec.operator].append(amount)

        after64 = before.copy()
        for key, terms in delta_terms.items():
            after64[key] += math.fsum(sorted(terms))
        if np.any(after64 < -1e-12):
            raise AssertionError("object process settlement produced negative material")
        after64 = np.maximum(after64, 0.0)
        store.material_state[...] = after64.astype(np.float32)
        total_before = float(before.sum(dtype=np.float64))
        total_after = float(store.material_state.sum(dtype=np.float64))
        self.material_roundoff_total += total_after - total_before

        for operator, terms in requested_by_operator.items():
            if terms:
                index = _OPERATOR_INDEX[operator]
                self.requested_material_by_operator[index] += math.fsum(sorted(terms))
        for operator, terms in settled_by_operator.items():
            if terms:
                index = _OPERATOR_INDEX[operator]
                self.settled_material_by_operator[index] += math.fsum(sorted(terms))

        # Emission is an objective, non-material carrier-strength projection.
        # It is recomputed from zero each process tick rather than accumulated,
        # so it cannot create an unbounded hidden stock. No observation or
        # propagation path consumes it in ENV-B.
        emission_terms: dict[tuple[int, int], list[float]] = {}
        for index, spec in enumerate(self.specs):
            if spec.operator != "emit":
                continue
            row = int(self.source_index[index])
            contribution = (
                float(store.material_state[row, spec.source_material_channel])
                * float(spec.emission_gain)
            )
            emission_terms.setdefault((row, int(spec.emission_channel)), []).append(contribution)
        store.emission_state.fill(np.float32(0.0))
        for key, terms in emission_terms.items():
            store.emission_state[key] = np.float32(math.fsum(sorted(terms)))

        self.ticks_settled += 1
        self.last_tick = int(tick)
        self.validate(store)

    def validate(self, store: EnvironmentObjectStore) -> None:
        if self.process_id.shape != (self.count,):
            raise AssertionError("environment object process id shape invariant failed")
        if self.source_index.shape != (self.count,) or self.target_index.shape != (self.count,):
            raise AssertionError("environment object process index shape invariant failed")
        if self.count and not np.array_equal(self.process_id, np.sort(self.process_id)):
            raise AssertionError("environment object process order must be canonical by process_id")
        if self.count and (np.any(self.source_index < 0) or np.any(self.source_index >= store.count)):
            raise AssertionError("environment object process source index invariant failed")
        if self.count and np.any(self.target_index >= store.count):
            raise AssertionError("environment object process target index invariant failed")
        if self.requested_material_by_operator.shape != (len(_PROCESS_OPERATORS),):
            raise AssertionError("environment object process requested counter shape invariant failed")
        if self.settled_material_by_operator.shape != (len(_PROCESS_OPERATORS),):
            raise AssertionError("environment object process settled counter shape invariant failed")
        if not np.all(np.isfinite(self.requested_material_by_operator)) or np.any(
            self.requested_material_by_operator < 0.0
        ):
            raise AssertionError("environment object process requested counters must be finite and non-negative")
        if not np.all(np.isfinite(self.settled_material_by_operator)) or np.any(
            self.settled_material_by_operator < 0.0
        ):
            raise AssertionError("environment object process settled counters must be finite and non-negative")
        if not np.isfinite(self.material_roundoff_total):
            raise AssertionError("environment object process roundoff ledger must be finite")
        if store.emission_state.shape != (store.count, EMISSION_CHANNELS):
            raise AssertionError("environment object emission state shape invariant failed")
        if np.any(~np.isfinite(store.emission_state)) or np.any(store.emission_state < 0.0):
            raise AssertionError("environment object emission state must be finite and non-negative")

    def audit_payload(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "process_count": self.count,
            "configured_sha256": self.configured_sha256(),
            "operators": list(_PROCESS_OPERATORS),
            "settlement": "synchronous-prestep-source-scaling-v1",
            "material_conservation": "global-sum-conserved-up-to-float32-roundoff",
            "emission_contract": "post-settlement-nonmaterial-projection-reset-each-tick-v1",
            "ticks_settled": int(self.ticks_settled),
            "requested_material_by_operator": {
                name: float(self.requested_material_by_operator[index])
                for index, name in enumerate(_PROCESS_OPERATORS)
            },
            "settled_material_by_operator": {
                name: float(self.settled_material_by_operator[index])
                for index, name in enumerate(_PROCESS_OPERATORS)
            },
            "material_roundoff_total": float(self.material_roundoff_total),
            "subject_state_feedback": False,
            "lineage_feedback": False,
            "group_feedback": False,
            "outcome_feedback": False,
            "action_consumer": False,
            "observation_consumer": False,
        }


__all__ = ["EnvironmentObjectProcessSystem", "GENERIC_OBJECT_PROCESS_SCHEMA"]
