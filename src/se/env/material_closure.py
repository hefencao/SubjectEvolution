"""World-only material-cycle closure contract (ENV-E1).

The closure layer does not add a new material operator.  It binds the already
frozen ENV-B transfer/transform/decay semantics into one explicitly closed
cycle and exposes a minimal conservation/circulation provenance surface.  It
never reads entity, lineage, group, policy, or outcome state.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any, Iterable

import numpy as np


DISABLED_MATERIAL_CLOSURE_SCHEMA = "disabled"
CLOSED_OBJECT_MATERIAL_CYCLE_SCHEMA = "closed-object-material-cycle-v1"
_MATERIAL_OPERATORS = frozenset({"transfer", "transform", "decay"})


def _target_coordinate(spec: Any) -> tuple[int, int]:
    object_id = (
        int(spec.target_object_id)
        if str(spec.operator) == "transfer"
        else int(spec.source_object_id)
    )
    return object_id, int(spec.target_material_channel)


def material_cycle_edges(process_specs: Iterable[Any]) -> tuple[
    tuple[int, tuple[int, int], tuple[int, int]], ...
]:
    edges: list[tuple[int, tuple[int, int], tuple[int, int]]] = []
    for spec in process_specs:
        if str(spec.operator) not in _MATERIAL_OPERATORS:
            continue
        edges.append(
            (
                int(spec.process_id),
                (int(spec.source_object_id), int(spec.source_material_channel)),
                _target_coordinate(spec),
            )
        )
    return tuple(edges)


def validate_material_cycle_contract(
    *,
    schema: str,
    object_specs: Iterable[Any],
    process_specs: Iterable[Any],
) -> tuple[tuple[int, int], ...]:
    """Validate and return canonical participant coordinates.

    ENV-E1 intentionally recognizes only a single closed material component.
    All configured material-changing object processes participate in it.  A
    later stage may generalize to multiple local closures, but v1 does not
    silently guess subsets from process IDs or outcomes.
    """
    schema = str(schema)
    if schema == DISABLED_MATERIAL_CLOSURE_SCHEMA:
        return ()
    if schema != CLOSED_OBJECT_MATERIAL_CYCLE_SCHEMA:
        raise ValueError(
            "environment.environment_material_closure_schema must be disabled or "
            f"{CLOSED_OBJECT_MATERIAL_CYCLE_SCHEMA}"
        )

    edges = material_cycle_edges(process_specs)
    if not edges:
        raise ValueError("enabled ENV-E1 material closure requires material-changing processes")

    nodes = tuple(sorted({source for _, source, _ in edges} | {target for _, _, target in edges}))
    if len(nodes) < 2:
        raise ValueError("ENV-E1 material closure requires at least two material coordinates")

    object_by_id = {int(item.object_id): item for item in object_specs}
    for object_id, channel in nodes:
        if object_id not in object_by_id:
            raise ValueError("ENV-E1 closure coordinate must reference an existing object")
        if channel < 0 or channel >= 4:
            raise ValueError("ENV-E1 closure material channel must be in [0, 3]")

    outgoing: dict[tuple[int, int], set[tuple[int, int]]] = {node: set() for node in nodes}
    incoming: dict[tuple[int, int], set[tuple[int, int]]] = {node: set() for node in nodes}
    for _, source, target in edges:
        outgoing[source].add(target)
        incoming[target].add(source)
    if any(not outgoing[node] or not incoming[node] for node in nodes):
        raise ValueError("ENV-E1 material closure requires every coordinate to have in/out flow")

    def _reachable(
        start: tuple[int, int], graph: dict[tuple[int, int], set[tuple[int, int]]]
    ) -> set[tuple[int, int]]:
        seen: set[tuple[int, int]] = set()
        stack = [start]
        while stack:
            current = stack.pop()
            if current in seen:
                continue
            seen.add(current)
            stack.extend(sorted(graph[current] - seen, reverse=True))
        return seen

    root = nodes[0]
    if _reachable(root, outgoing) != set(nodes) or _reachable(root, incoming) != set(nodes):
        raise ValueError("ENV-E1 material process graph must be one strongly connected cycle network")

    initial_inventory = math.fsum(
        float(object_by_id[object_id].material_state[channel])
        for object_id, channel in nodes
    )
    if not math.isfinite(initial_inventory) or initial_inventory <= 0.0:
        raise ValueError("ENV-E1 material closure requires positive finite initial inventory")
    return nodes


@dataclass(frozen=True)
class EnvironmentMaterialClosureSystem:
    schema: str
    participant_coordinates: tuple[tuple[int, int], ...]
    participant_rows: np.ndarray
    participant_channels: np.ndarray
    process_ids: tuple[int, ...]
    initial_inventory: float

    @classmethod
    def from_config(cls, cfg: Any, store: Any, process_system: Any) -> "EnvironmentMaterialClosureSystem":
        schema = str(getattr(cfg, "environment_material_closure_schema", "disabled"))
        coordinates = validate_material_cycle_contract(
            schema=schema,
            object_specs=tuple(getattr(cfg, "environment_objects", ())),
            process_specs=tuple(getattr(cfg, "environment_object_processes", ())),
        )
        if not coordinates:
            return cls(
                schema=DISABLED_MATERIAL_CLOSURE_SCHEMA,
                participant_coordinates=(),
                participant_rows=np.zeros(0, dtype=np.int32),
                participant_channels=np.zeros(0, dtype=np.int32),
                process_ids=(),
                initial_inventory=0.0,
            )
        row_by_id = {
            int(object_id): row for row, object_id in enumerate(store.object_id.tolist())
        }
        rows = np.asarray([row_by_id[obj] for obj, _ in coordinates], dtype=np.int32)
        channels = np.asarray([channel for _, channel in coordinates], dtype=np.int32)
        object_by_id = {
            int(item.object_id): item for item in tuple(getattr(cfg, "environment_objects", ()))
        }
        initial_inventory = math.fsum(
            float(object_by_id[object_id].material_state[channel])
            for object_id, channel in coordinates
        )
        process_ids = tuple(
            int(spec.process_id)
            for spec in tuple(getattr(cfg, "environment_object_processes", ()))
            if str(spec.operator) in _MATERIAL_OPERATORS
        )
        system = cls(
            schema=schema,
            participant_coordinates=coordinates,
            participant_rows=rows,
            participant_channels=channels,
            process_ids=process_ids,
            initial_inventory=float(initial_inventory),
        )
        system.validate(store, process_system)
        return system

    @property
    def enabled(self) -> bool:
        return self.schema == CLOSED_OBJECT_MATERIAL_CYCLE_SCHEMA

    def current_inventory(self, store: Any) -> float:
        if not self.enabled:
            return 0.0
        return math.fsum(
            float(store.material_state[int(row), int(channel)])
            for row, channel in zip(
                self.participant_rows.tolist(),
                self.participant_channels.tolist(),
                strict=True,
            )
        )

    def closure_residual(self, store: Any, process_system: Any) -> float:
        if not self.enabled:
            return 0.0
        observed_delta = self.current_inventory(store) - float(self.initial_inventory)
        return observed_delta - float(process_system.material_roundoff_total)

    def validate(self, store: Any, process_system: Any) -> None:
        if not self.enabled:
            if self.participant_coordinates or self.process_ids:
                raise AssertionError("disabled material closure must not retain participants")
            return
        if self.participant_rows.shape != (len(self.participant_coordinates),):
            raise AssertionError("ENV-E1 participant row shape invariant failed")
        if self.participant_channels.shape != (len(self.participant_coordinates),):
            raise AssertionError("ENV-E1 participant channel shape invariant failed")
        if not process_system.enabled:
            raise AssertionError("ENV-E1 material closure requires enabled object processes")
        configured_material_process_ids = tuple(
            int(spec.process_id)
            for spec in process_system.specs
            if str(spec.operator) in _MATERIAL_OPERATORS
        )
        if self.process_ids != configured_material_process_ids:
            raise AssertionError("ENV-E1 material closure process identity invariant failed")
        residual = self.closure_residual(store, process_system)
        if not math.isfinite(residual) or abs(residual) > 2e-6:
            raise AssertionError(
                f"ENV-E1 participant inventory closure residual too large: {residual}"
            )

    def audit_payload(self, store: Any, process_system: Any) -> dict[str, Any]:
        if not self.enabled:
            return {
                "schema": self.schema,
                "enabled": False,
                "world_only": True,
            }
        current = self.current_inventory(store)
        throughput = math.fsum(
            float(v) for v in process_system.settled_material_by_operator.tolist()
        )
        return {
            "schema": self.schema,
            "enabled": True,
            "participant_coordinate_count": len(self.participant_coordinates),
            "participant_coordinates": [
                {"object_id": int(object_id), "material_channel": int(channel)}
                for object_id, channel in self.participant_coordinates
            ],
            "process_ids": [int(v) for v in self.process_ids],
            "graph_contract": "single-strongly-connected-material-process-component-v1",
            "initial_inventory": float(self.initial_inventory),
            "current_inventory": float(current),
            "material_roundoff_total": float(process_system.material_roundoff_total),
            "closure_residual": float(self.closure_residual(store, process_system)),
            "settled_throughput_total": float(throughput),
            "ticks_settled": int(process_system.ticks_settled),
            "world_only": True,
            "subject_interaction": False,
            "subject_state_feedback": False,
            "lineage_feedback": False,
            "group_feedback": False,
            "outcome_feedback": False,
            "population_feedback": False,
            "alive_feedback": False,
            "formal_environment_plurality_audit_authorized": False,
        }


__all__ = [
    "CLOSED_OBJECT_MATERIAL_CYCLE_SCHEMA",
    "DISABLED_MATERIAL_CLOSURE_SCHEMA",
    "EnvironmentMaterialClosureSystem",
    "material_cycle_edges",
    "validate_material_cycle_contract",
]
