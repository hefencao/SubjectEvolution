"""Generic low-semantic process operators over sparse environment objects.

ENV-B freezes the world semantics: material-changing operators settle
synchronously from the same pre-step snapshot and oversubscribed source
coordinates are scaled proportionally.  ENV-C adds an execution-only sparse
scheduler while retaining an eager reference implementation for parity tests.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import math
from typing import Any

import numpy as np

from ..cfg import EnvironmentConfig, EnvironmentObjectProcessConfig
from .object_process_scheduler import (
    EAGER_PROCESS_EXECUTION_SCHEMA,
    SPARSE_DIRTY_PROCESS_EXECUTION_SCHEMA,
    SparseObjectProcessScheduler,
)
from .objects import EMISSION_CHANNELS, EnvironmentObjectStore


GENERIC_OBJECT_PROCESS_SCHEMA = "generic-object-process-operators-v1"
_PROCESS_OPERATORS = ("transfer", "transform", "emit", "decay")
_OPERATOR_INDEX = {name: index for index, name in enumerate(_PROCESS_OPERATORS)}


@dataclass
class EnvironmentObjectProcessSystem:
    schema: str
    execution_schema: str
    specs: tuple[EnvironmentObjectProcessConfig, ...]
    process_id: np.ndarray
    source_index: np.ndarray
    target_index: np.ndarray
    ticks_settled: int
    requested_material_by_operator: np.ndarray
    eligible_requested_material_by_operator: np.ndarray
    settled_material_by_operator: np.ndarray
    requested_per_tick_by_operator: np.ndarray
    material_roundoff_total: float
    last_tick: int
    scheduler: SparseObjectProcessScheduler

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
        object_index = {
            int(object_id): index for index, object_id in enumerate(store.object_id.tolist())
        }
        source_index = np.asarray(
            [object_index[int(item.source_object_id)] for item in specs], dtype=np.int32
        )
        target_index = np.asarray(
            [
                object_index[int(item.target_object_id)] if item.target_object_id else -1
                for item in specs
            ],
            dtype=np.int32,
        )
        requested_per_tick = np.zeros(len(_PROCESS_OPERATORS), dtype=np.float64)
        by_operator: dict[str, list[float]] = {name: [] for name in _PROCESS_OPERATORS}
        for spec in specs:
            if spec.operator != "emit":
                by_operator[spec.operator].append(float(spec.amount_per_tick))
        for operator, terms in by_operator.items():
            if terms:
                requested_per_tick[_OPERATOR_INDEX[operator]] = math.fsum(sorted(terms))
        scheduler = SparseObjectProcessScheduler.from_specs(
            specs, source_index, store
        )
        return cls(
            schema=str(cfg.environment_object_process_schema),
            execution_schema=str(cfg.environment_object_process_execution_schema),
            specs=specs,
            process_id=np.asarray([item.process_id for item in specs], dtype=np.uint64),
            source_index=source_index,
            target_index=target_index,
            ticks_settled=0,
            requested_material_by_operator=np.zeros(len(_PROCESS_OPERATORS), dtype=np.float64),
            eligible_requested_material_by_operator=np.zeros(len(_PROCESS_OPERATORS), dtype=np.float64),
            settled_material_by_operator=np.zeros(len(_PROCESS_OPERATORS), dtype=np.float64),
            requested_per_tick_by_operator=requested_per_tick,
            material_roundoff_total=0.0,
            last_tick=-1,
            scheduler=scheduler,
        )

    @property
    def enabled(self) -> bool:
        return self.schema == GENERIC_OBJECT_PROCESS_SCHEMA

    @property
    def count(self) -> int:
        return len(self.specs)

    @property
    def material_process_count(self) -> int:
        return sum(1 for item in self.specs if item.operator != "emit")

    def semantic_payload(self) -> dict[str, Any]:
        # execution_schema is deliberately omitted: ENV-C changes execution cost,
        # not the frozen ENV-B world/process semantics.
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

    def ensure_runtime_state(
        self,
        cfg: EnvironmentConfig,
        store: EnvironmentObjectStore,
    ) -> None:
        """Upgrade ENV-B eager checkpoints without inventing sparse history."""
        if not hasattr(self, "execution_schema"):
            self.execution_schema = EAGER_PROCESS_EXECUTION_SCHEMA
        configured_execution = str(cfg.environment_object_process_execution_schema)
        if self.execution_schema != configured_execution:
            raise ValueError(
                "checkpoint environment object process execution schema does not match configuration"
            )
        if not hasattr(self, "eligible_requested_material_by_operator"):
            # Pre-ENV-F checkpoints have no gates, so every configured request
            # was physically eligible whenever it was counted.
            self.eligible_requested_material_by_operator = np.asarray(
                self.requested_material_by_operator, dtype=np.float64
            ).copy()
        if not hasattr(self, "requested_per_tick_by_operator"):
            requested_per_tick = np.zeros(len(_PROCESS_OPERATORS), dtype=np.float64)
            terms: dict[str, list[float]] = {name: [] for name in _PROCESS_OPERATORS}
            for spec in self.specs:
                if spec.operator != "emit":
                    terms[spec.operator].append(float(spec.amount_per_tick))
            for operator, values in terms.items():
                if values:
                    requested_per_tick[_OPERATOR_INDEX[operator]] = math.fsum(
                        sorted(values)
                    )
            self.requested_per_tick_by_operator = requested_per_tick
        if not hasattr(self, "scheduler"):
            if configured_execution == SPARSE_DIRTY_PROCESS_EXECUTION_SCHEMA:
                raise ValueError(
                    "checkpoint predates enabled sparse environment object process scheduler state"
                )
            self.scheduler = SparseObjectProcessScheduler.from_specs(
                self.specs,
                self.source_index,
                store,
                prior_ticks_settled=int(self.ticks_settled),
                reconstruct_eager_counters=True,
            )

    def step(
        self,
        store: EnvironmentObjectStore,
        *,
        tick: int,
        opportunity_mask: np.ndarray | None = None,
        refresh_gated_emissions: bool = False,
    ) -> None:
        if not self.enabled:
            if self.count:
                raise AssertionError("disabled environment object process system must be empty")
            return
        if tick <= self.last_tick:
            raise AssertionError(
                "environment object processes must settle at most once per increasing tick"
            )
        if self.count == 0:
            raise AssertionError("enabled environment object process system cannot be empty")

        eligible = (
            np.ones(self.count, dtype=bool)
            if opportunity_mask is None
            else np.asarray(opportunity_mask, dtype=bool)
        )
        if eligible.shape != (self.count,):
            raise AssertionError("environment object process opportunity mask shape invariant failed")

        self.requested_material_by_operator += self.requested_per_tick_by_operator
        eligible_terms: dict[str, list[float]] = {name: [] for name in _PROCESS_OPERATORS}
        for index, spec in enumerate(self.specs):
            if eligible[index] and spec.operator != "emit":
                eligible_terms[spec.operator].append(float(spec.amount_per_tick))
        for operator, terms in eligible_terms.items():
            if terms:
                self.eligible_requested_material_by_operator[_OPERATOR_INDEX[operator]] += math.fsum(
                    sorted(terms)
                )

        if self.execution_schema == EAGER_PROCESS_EXECUTION_SCHEMA:
            dirty_coordinates, settled_by_operator = self._step_eager_material(store, eligible)
            self.scheduler.material_process_evaluations += self.material_process_count
            self.scheduler.source_group_evaluations += self.scheduler.source_group_count
            emission_group_ids = tuple(range(self.scheduler.emission_group_count))
        elif self.execution_schema == SPARSE_DIRTY_PROCESS_EXECUTION_SCHEMA:
            dirty_coordinates, settled_by_operator = self._step_sparse_material(store, eligible)
            self.scheduler.update_active_groups(store, dirty_coordinates)
            emission_group_ids = self.scheduler.dirty_emission_group_ids(dirty_coordinates)
        else:  # validated config should make this unreachable
            raise AssertionError(
                f"unknown environment object process execution schema: {self.execution_schema}"
            )

        for operator, terms in settled_by_operator.items():
            if terms:
                self.settled_material_by_operator[_OPERATOR_INDEX[operator]] += math.fsum(
                    sorted(terms)
                )

        if refresh_gated_emissions:
            emission_group_ids = tuple(range(self.scheduler.emission_group_count))
        self.scheduler.recompute_emission_groups(
            store,
            self.specs,
            self.source_index,
            emission_group_ids,
            eligible_process_mask=eligible,
        )
        self.ticks_settled += 1
        self.last_tick = int(tick)
        self.validate(store)

    def _step_eager_material(
        self, store: EnvironmentObjectStore, eligible: np.ndarray
    ) -> tuple[set[tuple[int, int]], dict[str, list[float]]]:
        before = store.material_state.astype(np.float64, copy=True)
        demand_terms: dict[tuple[int, int], list[float]] = {}
        for index, spec in enumerate(self.specs):
            if spec.operator == "emit" or not bool(eligible[index]):
                continue
            key = (int(self.source_index[index]), int(spec.source_material_channel))
            demand_terms.setdefault(key, []).append(float(spec.amount_per_tick))

        scale: dict[tuple[int, int], float] = {}
        for key, terms in demand_terms.items():
            demand = math.fsum(sorted(terms))
            available = float(before[key])
            scale[key] = min(1.0, available / demand) if demand > 0.0 else 1.0

        delta_terms: dict[tuple[int, int], list[float]] = {}
        settled_by_operator: dict[str, list[float]] = {
            name: [] for name in _PROCESS_OPERATORS
        }
        for index, spec in enumerate(self.specs):
            if spec.operator == "emit" or not bool(eligible[index]):
                continue
            source_row = int(self.source_index[index])
            source_key = (source_row, int(spec.source_material_channel))
            amount = float(spec.amount_per_tick) * scale[source_key]
            delta_terms.setdefault(source_key, []).append(-amount)
            target_row = (
                int(self.target_index[index]) if spec.operator == "transfer" else source_row
            )
            target_key = (target_row, int(spec.target_material_channel))
            delta_terms.setdefault(target_key, []).append(amount)
            settled_by_operator[spec.operator].append(amount)

        dirty_coordinates = self._apply_material_deltas(store, delta_terms)
        self.scheduler.update_active_groups(store, dirty_coordinates)
        return dirty_coordinates, settled_by_operator

    def _step_sparse_material(
        self, store: EnvironmentObjectStore, eligible: np.ndarray
    ) -> tuple[set[tuple[int, int]], dict[str, list[float]]]:
        delta_terms: dict[tuple[int, int], list[float]] = {}
        settled_by_operator: dict[str, list[float]] = {
            name: [] for name in _PROCESS_OPERATORS
        }
        active_group_ids = self.scheduler.active_group_ids()
        for group_id in active_group_ids:
            row = int(self.scheduler.source_group_row[group_id])
            channel = int(self.scheduler.source_group_channel[group_id])
            available = float(store.material_state[row, channel])
            if available <= 0.0:
                continue
            process_indices = tuple(
                index
                for index in self.scheduler.source_group_processes[group_id]
                if bool(eligible[index])
            )
            if not process_indices:
                continue
            demand = math.fsum(
                sorted(float(self.specs[index].amount_per_tick) for index in process_indices)
            )
            scale = min(1.0, available / demand) if demand > 0.0 else 1.0
            self.scheduler.source_group_evaluations += 1
            self.scheduler.material_process_evaluations += len(process_indices)
            source_key = (row, channel)
            for index in process_indices:
                spec = self.specs[index]
                amount = float(spec.amount_per_tick) * scale
                delta_terms.setdefault(source_key, []).append(-amount)
                target_row = (
                    int(self.target_index[index])
                    if spec.operator == "transfer"
                    else row
                )
                target_key = (target_row, int(spec.target_material_channel))
                delta_terms.setdefault(target_key, []).append(amount)
                settled_by_operator[spec.operator].append(amount)

        dirty_coordinates = self._apply_material_deltas(store, delta_terms)
        return dirty_coordinates, settled_by_operator

    def _apply_material_deltas(
        self,
        store: EnvironmentObjectStore,
        delta_terms: dict[tuple[int, int], list[float]],
    ) -> set[tuple[int, int]]:
        dirty_coordinates: set[tuple[int, int]] = set()
        roundoff_terms: list[float] = []
        for key in sorted(delta_terms):
            before = float(store.material_state[key])
            after64 = before + math.fsum(sorted(delta_terms[key]))
            if after64 < -1e-12:
                raise AssertionError("object process settlement produced negative material")
            after32 = np.float32(max(after64, 0.0))
            store.material_state[key] = after32
            roundoff_terms.append(float(after32) - before)
            if float(after32) != before:
                dirty_coordinates.add(key)
        if roundoff_terms:
            self.material_roundoff_total += math.fsum(sorted(roundoff_terms))
        return dirty_coordinates

    def notify_material_changed(
        self,
        store: EnvironmentObjectStore,
        *,
        object_index: int,
        material_channel: int,
    ) -> None:
        """Future-safe hook for object-state owners outside ENV-B/ENV-C.

        No current Subject/action/observation path calls this method.  It makes
        the scheduler dependency boundary explicit before later stages add new
        object-state writers.
        """
        key = (int(object_index), int(material_channel))
        self.scheduler.update_active_groups(store, (key,))
        group_ids = self.scheduler.dirty_emission_group_ids((key,))
        self.scheduler.recompute_emission_groups(
            store, self.specs, self.source_index, group_ids
        )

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
        if self.execution_schema not in {
            EAGER_PROCESS_EXECUTION_SCHEMA,
            SPARSE_DIRTY_PROCESS_EXECUTION_SCHEMA,
        }:
            raise AssertionError("environment object process execution schema invariant failed")
        for values, label in (
            (self.requested_material_by_operator, "requested"),
            (self.eligible_requested_material_by_operator, "eligible-requested"),
            (self.settled_material_by_operator, "settled"),
            (self.requested_per_tick_by_operator, "requested-per-tick"),
        ):
            if values.shape != (len(_PROCESS_OPERATORS),):
                raise AssertionError(
                    f"environment object process {label} counter shape invariant failed"
                )
            if not np.all(np.isfinite(values)) or np.any(values < 0.0):
                raise AssertionError(
                    f"environment object process {label} counters must be finite and non-negative"
                )
        if not np.isfinite(self.material_roundoff_total):
            raise AssertionError("environment object process roundoff ledger must be finite")
        if store.emission_state.shape != (store.count, EMISSION_CHANNELS):
            raise AssertionError("environment object emission state shape invariant failed")
        if np.any(~np.isfinite(store.emission_state)) or np.any(store.emission_state < 0.0):
            raise AssertionError("environment object emission state must be finite and non-negative")
        self.scheduler.validate(store, self.count)

    def audit_payload(self) -> dict[str, Any]:
        reference_evaluations = int(self.ticks_settled) * int(self.material_process_count)
        return {
            "schema": self.schema,
            "execution_schema": self.execution_schema,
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
            "eligible_requested_material_by_operator": {
                name: float(self.eligible_requested_material_by_operator[index])
                for index, name in enumerate(_PROCESS_OPERATORS)
            },
            "settled_material_by_operator": {
                name: float(self.settled_material_by_operator[index])
                for index, name in enumerate(_PROCESS_OPERATORS)
            },
            "material_roundoff_total": float(self.material_roundoff_total),
            "scheduler": {
                "source_group_count": self.scheduler.source_group_count,
                "active_source_group_count": len(self.scheduler.active_source_groups),
                "material_process_evaluations": int(
                    self.scheduler.material_process_evaluations
                ),
                "reference_material_process_evaluations": reference_evaluations,
                "skipped_material_process_evaluations": max(
                    0,
                    reference_evaluations
                    - int(self.scheduler.material_process_evaluations),
                ),
                "source_group_evaluations": int(self.scheduler.source_group_evaluations),
                "source_group_sleep_transitions": int(
                    self.scheduler.source_group_sleep_transitions
                ),
                "source_group_wake_transitions": int(
                    self.scheduler.source_group_wake_transitions
                ),
                "emission_group_count": self.scheduler.emission_group_count,
                "emission_group_recomputations": int(
                    self.scheduler.emission_group_recomputations
                ),
                "time_skipping": False,
                "wake_contract": "material-delta-reactivates-dormant-source-group-v1",
            },
            "subject_state_feedback": False,
            "lineage_feedback": False,
            "group_feedback": False,
            "outcome_feedback": False,
            "action_consumer": False,
            "observation_consumer": False,
        }


__all__ = [
    "EAGER_PROCESS_EXECUTION_SCHEMA",
    "EnvironmentObjectProcessSystem",
    "GENERIC_OBJECT_PROCESS_SCHEMA",
    "SPARSE_DIRTY_PROCESS_EXECUTION_SCHEMA",
]
