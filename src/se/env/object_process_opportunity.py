"""Objective abiotic opportunity windows for ENV-F object processes.

ENV-F composes the frozen ENV-B process graph with the already available V6
entity-independent abiotic field compositor.  A gate is a physical opportunity
window: the process may settle at a tick only when all configured field windows
for that process are open at the selected source/target object cell.

The layer never reads subject, population, lineage, group, policy, fitness, or
outcome state.  It changes process availability only; it does not create or
remove material and does not alter the synchronous pre-step settlement rule.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Any

import numpy as np

from .diversity import COMPOSABLE_ABIOTIC_FIELD_SCHEMA, composable_scalar_field


DISABLED_PROCESS_GATE_SCHEMA = "disabled"
ABIOTIC_PROCESS_WINDOW_GATE_SCHEMA = "abiotic-process-window-gates-v1"
_SUPPORTED_FIELDS = ("terrain", "signal_openness", "hazard")


@dataclass
class EnvironmentObjectProcessOpportunitySystem:
    schema: str
    gate_specs: tuple[Any, ...]
    process_gate_indices: tuple[tuple[int, ...], ...]
    gated_process_indices: tuple[int, ...]
    gated_emission_process_indices: tuple[int, ...]
    object_cell_x: np.ndarray
    object_cell_y: np.ndarray
    ticks_evaluated: int
    gate_evaluations: int
    process_open_evaluations: np.ndarray
    process_closed_evaluations: np.ndarray
    last_open_mask: np.ndarray

    @classmethod
    def from_config(
        cls,
        cfg: Any,
        store: Any,
        process_system: Any,
    ) -> "EnvironmentObjectProcessOpportunitySystem":
        environment = cfg.environment
        schema = str(getattr(environment, "environment_object_process_gate_schema", "disabled"))
        gate_specs = (
            tuple(getattr(environment, "environment_object_process_gates", ()))
            if schema == ABIOTIC_PROCESS_WINDOW_GATE_SCHEMA
            else ()
        )
        process_index = {
            int(process_id): index
            for index, process_id in enumerate(process_system.process_id.tolist())
        }
        gate_indices: list[list[int]] = [[] for _ in range(process_system.count)]
        for gate_index, gate in enumerate(gate_specs):
            gate_indices[process_index[int(gate.process_id)]].append(gate_index)
        process_gate_indices = tuple(tuple(indices) for indices in gate_indices)
        gated_process_indices = tuple(
            index for index, indices in enumerate(process_gate_indices) if indices
        )
        gated_emission_process_indices = tuple(
            index
            for index in gated_process_indices
            if str(process_system.specs[index].operator) == "emit"
        )

        width = float(cfg.world.width)
        height = float(cfg.world.height)
        grid_x = int(cfg.world.grid_x)
        grid_y = int(cfg.world.grid_y)
        if store.count:
            cell_x = np.floor(np.asarray(store.x, dtype=np.float64) / width * grid_x).astype(np.int32)
            cell_y = np.floor(np.asarray(store.y, dtype=np.float64) / height * grid_y).astype(np.int32)
            cell_x = np.clip(cell_x, 0, grid_x - 1)
            cell_y = np.clip(cell_y, 0, grid_y - 1)
        else:
            cell_x = np.zeros(0, dtype=np.int32)
            cell_y = np.zeros(0, dtype=np.int32)
        system = cls(
            schema=schema,
            gate_specs=gate_specs,
            process_gate_indices=process_gate_indices,
            gated_process_indices=gated_process_indices,
            gated_emission_process_indices=gated_emission_process_indices,
            object_cell_x=cell_x,
            object_cell_y=cell_y,
            ticks_evaluated=0,
            gate_evaluations=0,
            process_open_evaluations=np.zeros(process_system.count, dtype=np.int64),
            process_closed_evaluations=np.zeros(process_system.count, dtype=np.int64),
            last_open_mask=np.ones(process_system.count, dtype=bool),
        )
        system.validate(cfg, store, process_system)
        return system

    @property
    def enabled(self) -> bool:
        return self.schema == ABIOTIC_PROCESS_WINDOW_GATE_SCHEMA

    def semantic_payload(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "gates": [
                {
                    "process_id": int(gate.process_id),
                    "field": str(gate.field),
                    "sample_at": str(gate.sample_at),
                    "lower_bound": float(gate.lower_bound),
                    "upper_bound": float(gate.upper_bound),
                }
                for gate in self.gate_specs
            ],
        }

    def configured_sha256(self) -> str:
        encoded = json.dumps(
            self.semantic_payload(), ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()

    def _field_grid(self, cfg: Any, *, field: str, tick: int) -> np.ndarray:
        environment = cfg.environment
        components = getattr(environment, f"{field}_field_components")
        baseline = float(getattr(environment, f"{field}_field_baseline"))
        gy, gx = int(cfg.world.grid_y), int(cfg.world.grid_x)
        yy, xx = np.mgrid[0:gy, 0:gx]
        xnorm = xx.astype(np.float64) / max(gx - 1, 1)
        ynorm = yy.astype(np.float64) / max(gy - 1, 1)
        return np.asarray(
            composable_scalar_field(
                components,
                baseline,
                xnorm,
                ynorm,
                tick=int(tick),
                xp=np,
            ),
            dtype=np.float32,
        )

    def evaluate(
        self,
        cfg: Any,
        store: Any,
        process_system: Any,
        *,
        tick: int,
    ) -> np.ndarray:
        """Return the per-process physical-opportunity mask for ``tick``."""
        open_mask = np.ones(process_system.count, dtype=bool)
        if not self.enabled:
            self.last_open_mask = open_mask
            return open_mask

        field_cache = {
            field: self._field_grid(cfg, field=field, tick=tick)
            for field in sorted({str(gate.field) for gate in self.gate_specs})
        }
        for process_index in self.gated_process_indices:
            process = process_system.specs[process_index]
            process_open = True
            for gate_index in self.process_gate_indices[process_index]:
                gate = self.gate_specs[gate_index]
                row = (
                    int(process_system.target_index[process_index])
                    if str(gate.sample_at) == "target"
                    else int(process_system.source_index[process_index])
                )
                value = float(
                    field_cache[str(gate.field)][
                        int(self.object_cell_y[row]), int(self.object_cell_x[row])
                    ]
                )
                process_open = process_open and (
                    float(gate.lower_bound) <= value <= float(gate.upper_bound)
                )
                self.gate_evaluations += 1
            open_mask[process_index] = process_open
            if process_open:
                self.process_open_evaluations[process_index] += 1
            else:
                self.process_closed_evaluations[process_index] += 1
        self.ticks_evaluated += 1
        self.last_open_mask = open_mask
        return open_mask

    def validate(self, cfg: Any, store: Any, process_system: Any) -> None:
        if self.schema not in {DISABLED_PROCESS_GATE_SCHEMA, ABIOTIC_PROCESS_WINDOW_GATE_SCHEMA}:
            raise AssertionError("ENV-F process opportunity schema invariant failed")
        if self.process_open_evaluations.shape != (process_system.count,):
            raise AssertionError("ENV-F process-open counter shape invariant failed")
        if self.process_closed_evaluations.shape != (process_system.count,):
            raise AssertionError("ENV-F process-closed counter shape invariant failed")
        if self.last_open_mask.shape != (process_system.count,):
            raise AssertionError("ENV-F process opportunity mask shape invariant failed")
        if self.object_cell_x.shape != (store.count,) or self.object_cell_y.shape != (store.count,):
            raise AssertionError("ENV-F object-cell index shape invariant failed")
        if self.enabled:
            if cfg.environment.abiotic_field_schema != COMPOSABLE_ABIOTIC_FIELD_SCHEMA:
                raise AssertionError("ENV-F enabled opportunity system requires composable abiotic fields")
            if not self.gate_specs or not self.gated_process_indices:
                raise AssertionError("ENV-F enabled opportunity system requires configured gates")
        elif self.gate_specs or self.gated_process_indices:
            raise AssertionError("disabled ENV-F opportunity system must be empty")
        if self.ticks_evaluated < 0 or self.gate_evaluations < 0:
            raise AssertionError("ENV-F opportunity counters must be non-negative")
        if np.any(self.process_open_evaluations < 0) or np.any(self.process_closed_evaluations < 0):
            raise AssertionError("ENV-F opportunity process counters must be non-negative")

    def audit_payload(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "enabled": self.enabled,
            "configured_sha256": self.configured_sha256(),
            "gate_count": len(self.gate_specs),
            "gated_process_count": len(self.gated_process_indices),
            "gated_emission_process_count": len(self.gated_emission_process_indices),
            "ticks_evaluated": int(self.ticks_evaluated),
            "gate_evaluations": int(self.gate_evaluations),
            "process_open_evaluations": {
                str(int(process_id)): int(self.process_open_evaluations[index])
                for index, process_id in enumerate(self._process_ids_for_audit())
                if index in self.gated_process_indices
            },
            "process_closed_evaluations": {
                str(int(process_id)): int(self.process_closed_evaluations[index])
                for index, process_id in enumerate(self._process_ids_for_audit())
                if index in self.gated_process_indices
            },
            "sampling_contract": "object-cell-sample-of-composable-abiotic-field-at-current-tick-v1",
            "combination_contract": "all-gates-on-process-must-be-open-v1",
            "material_creation": False,
            "material_destruction": False,
            "subject_state_feedback": False,
            "population_feedback": False,
            "alive_feedback": False,
            "lineage_feedback": False,
            "group_feedback": False,
            "outcome_feedback": False,
            "formal_environment_plurality_audit_authorized": False,
        }

    def _process_ids_for_audit(self) -> tuple[int, ...]:
        # Derive process IDs from gate ownership without checkpointing a second
        # semantic copy. Ungated slots remain zero and are omitted by audit.
        ids = [0] * len(self.process_gate_indices)
        for process_index, gate_indices in enumerate(self.process_gate_indices):
            if gate_indices:
                ids[process_index] = int(self.gate_specs[gate_indices[0]].process_id)
        return tuple(ids)


__all__ = [
    "ABIOTIC_PROCESS_WINDOW_GATE_SCHEMA",
    "DISABLED_PROCESS_GATE_SCHEMA",
    "EnvironmentObjectProcessOpportunitySystem",
]
