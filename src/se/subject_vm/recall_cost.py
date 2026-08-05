"""Phenotype-sensitive, value-free recall-structure cost accounting for T12."""
from __future__ import annotations

from dataclasses import dataclass
import math

import numpy as np

from .config import SubjectVMRecallPhysicalCostConfig, SubjectVMRecallStructureCostConfig
from .storage import SubjectVMStorage


@dataclass(frozen=True)
class SubjectVMRecallStructureCostBatch:
    rows: np.ndarray
    configured_paths: np.ndarray
    active_paths: np.ndarray
    disabled_rows: np.ndarray
    ingress_coordinates: np.ndarray
    gate_quanta: np.ndarray
    routed_edges: np.ndarray
    edge_gate_quanta: np.ndarray
    bandwidth_quanta: np.ndarray
    cross_region_edges: np.ndarray
    total_cost_units: np.ndarray


@dataclass(frozen=True)
class SubjectVMRecallPhysicalCostBatch:
    tick: int
    rows: np.ndarray
    structure_cost_units: np.ndarray
    search_cost_units: np.ndarray
    read_cost_units: np.ndarray
    ingress_cost_units: np.ndarray
    total_cost_units: np.ndarray
    energy_cost: np.ndarray


def build_recall_physical_cost_batch(
    *,
    tick: int,
    rows: np.ndarray,
    physical_cfg: SubjectVMRecallPhysicalCostConfig,
    structure_cost_units: np.ndarray,
    search_cost_units: np.ndarray,
    read_cost_units: np.ndarray,
    ingress_cost_units: np.ndarray,
) -> SubjectVMRecallPhysicalCostBatch:
    normalized = np.asarray(rows, dtype=np.int32)
    components = [
        np.asarray(structure_cost_units, dtype=np.int64),
        np.asarray(search_cost_units, dtype=np.int64),
        np.asarray(read_cost_units, dtype=np.int64),
        np.asarray(ingress_cost_units, dtype=np.int64),
    ]
    if any(value.shape != normalized.shape for value in components):
        raise ValueError("recall physical cost components must align with rows")
    selected = (
        components[0] if physical_cfg.include_structure_maintenance else 0
    ) + (components[1] if physical_cfg.include_search else 0) + (
        components[2] if physical_cfg.include_read else 0
    ) + (components[3] if physical_cfg.include_ingress else 0)
    total = np.asarray(selected, dtype=np.int64)
    if np.any(total < 0):
        raise ValueError("recall physical cost units must be non-negative")
    energy = total.astype(np.float64) * float(physical_cfg.energy_per_cost_unit)
    return SubjectVMRecallPhysicalCostBatch(
        tick=int(tick),
        rows=normalized.copy(),
        structure_cost_units=components[0].copy(),
        search_cost_units=components[1].copy(),
        read_cost_units=components[2].copy(),
        ingress_cost_units=components[3].copy(),
        total_cost_units=total,
        energy_cost=energy,
    )


def _quanta(value: float, quantum: float) -> int:
    if value == 0.0:
        return 0
    return int(math.ceil(abs(float(value)) / float(quantum) - 1e-12))


def recall_structure_cost_rows(
    storage: SubjectVMStorage,
    rows: np.ndarray,
    cfg: SubjectVMRecallStructureCostConfig,
) -> SubjectVMRecallStructureCostBatch:
    """Return exact per-row structural cost without changing simulation state.

    A configured path has a valid recall port.  An active path additionally has
    a non-zero finite gate.  Port identity is deliberately not priced: the
    current schema reads one coordinate regardless of which coordinate it is.
    """
    normalized = storage._rows(np.asarray(rows, dtype=np.int32))
    n = normalized.size
    configured_paths = np.zeros(n, dtype=np.int64)
    active_paths = np.zeros(n, dtype=np.int64)
    disabled_rows = np.zeros(n, dtype=np.int64)
    ingress_coordinates = np.zeros(n, dtype=np.int64)
    gate_quanta = np.zeros(n, dtype=np.int64)
    routed_edges = np.zeros(n, dtype=np.int64)
    edge_gate_quanta = np.zeros(n, dtype=np.int64)
    bandwidth_quanta = np.zeros(n, dtype=np.int64)
    cross_region_edges = np.zeros(n, dtype=np.int64)
    total = np.zeros(n, dtype=np.int64)

    for index, row in enumerate(normalized.tolist()):
        configured = np.flatnonzero(
            storage.node_expressed[row] & (storage.node_recall_port[row] >= 0)
        )
        active = configured[storage.node_recall_gate[row, configured] != 0.0]
        configured_paths[index] = configured.size
        active_paths[index] = active.size
        disabled_rows[index] = int(active.size == 0)
        ingress_coordinates[index] = active.size
        gate_quanta[index] = sum(
            _quanta(float(storage.node_recall_gate[row, node]), cfg.gate_quantum)
            for node in active.tolist()
        )
        active_set = set(int(v) for v in active.tolist())
        for edge in np.flatnonzero(storage.edge_expressed[row]).tolist():
            source = int(storage.edge_source[row, edge])
            if source not in active_set:
                continue
            routed_edges[index] += 1
            edge_gate_quanta[index] += _quanta(
                float(storage.edge_forward_gate[row, edge]), cfg.edge_gate_quantum
            )
            bandwidth_quanta[index] += _quanta(
                float(storage.edge_bandwidth[row, edge]), cfg.bandwidth_quantum
            )
            target = int(storage.edge_target[row, edge])
            if (
                0 <= source < storage.node_capacity
                and 0 <= target < storage.node_capacity
                and int(storage.node_region[row, source])
                != int(storage.node_region[row, target])
            ):
                cross_region_edges[index] += 1
        total[index] = (
            active_paths[index] * int(cfg.active_path_base_cost_units)
            + ingress_coordinates[index] * int(cfg.ingress_coordinate_cost_units)
            + gate_quanta[index] * int(cfg.gate_quantum_cost_units)
            + routed_edges[index] * int(cfg.routed_edge_base_cost_units)
            + edge_gate_quanta[index] * int(cfg.edge_gate_quantum_cost_units)
            + bandwidth_quanta[index] * int(cfg.bandwidth_quantum_cost_units)
            + cross_region_edges[index] * int(cfg.cross_region_edge_cost_units)
        )

    return SubjectVMRecallStructureCostBatch(
        rows=normalized.copy(),
        configured_paths=configured_paths,
        active_paths=active_paths,
        disabled_rows=disabled_rows,
        ingress_coordinates=ingress_coordinates,
        gate_quanta=gate_quanta,
        routed_edges=routed_edges,
        edge_gate_quanta=edge_gate_quanta,
        bandwidth_quanta=bandwidth_quanta,
        cross_region_edges=cross_region_edges,
        total_cost_units=total,
    )


__all__ = ["SubjectVMRecallPhysicalCostBatch", "SubjectVMRecallStructureCostBatch", "build_recall_physical_cost_batch", "recall_structure_cost_rows"]
