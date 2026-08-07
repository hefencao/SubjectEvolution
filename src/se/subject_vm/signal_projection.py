"""Role-neutral Subject Graph node readout into direct SignalEvent carriers.

The projection is deliberately small and semantically unowned.  Each expressed
node may project its current scalar state through one bounded gate into one of
three physical carrier coordinates.  Carrier coordinates have no designer
meaning.  Counted and physical costs depend only on the number of active
projection paths, never on carrier content, sign, receiver identity or outcome.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .storage import SubjectVMStorage

SIGNAL_CARRIER_WIDTH = 3


@dataclass(frozen=True)
class SubjectVMSignalProjectionBatch:
    rows: np.ndarray
    carriers: np.ndarray
    active_path_count: np.ndarray
    counted_cost_units: np.ndarray
    physical_energy: np.ndarray

    @property
    def total_active_paths(self) -> int:
        return int(np.sum(self.active_path_count, dtype=np.int64))

    @property
    def total_counted_cost_units(self) -> int:
        return int(np.sum(self.counted_cost_units, dtype=np.int64))

    @property
    def total_physical_energy(self) -> float:
        return float(np.sum(self.physical_energy, dtype=np.float64))


@dataclass
class SubjectVMSignalProjectionAccounting:
    projection_calls: int = 0
    projected_rows: int = 0
    active_path_units: int = 0
    counted_cost_units: int = 0
    physical_energy: float = 0.0
    inherited_births: int = 0
    mutated_births: int = 0
    port_mutations: int = 0
    gate_mutations: int = 0

    def record(self, batch: SubjectVMSignalProjectionBatch) -> None:
        self.projection_calls += 1
        self.projected_rows += int(batch.rows.size)
        self.active_path_units += batch.total_active_paths
        self.counted_cost_units += batch.total_counted_cost_units
        self.physical_energy += batch.total_physical_energy


def project_signal_carriers(
    storage: SubjectVMStorage,
    rows: np.ndarray,
) -> SubjectVMSignalProjectionBatch:
    """Project current node state into bounded three-coordinate carriers."""
    cfg = storage.cfg.signal_projection
    if not cfg.enabled:
        raise RuntimeError("subject_vm signal projection is not enabled")
    normalized = np.asarray(rows, dtype=np.int32)
    if normalized.ndim != 1:
        raise ValueError("signal projection rows must be one-dimensional")
    if normalized.size and (
        np.any(normalized < 0)
        or np.any(normalized >= storage.entity_capacity)
        or np.unique(normalized).size != normalized.size
    ):
        raise ValueError("signal projection rows must be unique in-capacity indices")
    if normalized.size and np.any(~storage.occupied[normalized]):
        raise ValueError("signal projection requires occupied Subject VM rows")

    carriers = np.zeros((normalized.size, SIGNAL_CARRIER_WIDTH), dtype=np.float32)
    active_counts = np.zeros(normalized.size, dtype=np.uint16)
    for batch_index, row in enumerate(normalized.tolist()):
        active = np.flatnonzero(
            storage.node_expressed[row] & (storage.node_signal_port[row] >= 0)
        )
        if active.size > int(cfg.max_active_paths):
            raise ValueError("subject_vm signal projection path count exceeds config")
        active_counts[batch_index] = np.uint16(active.size)
        for node in active.tolist():
            port = int(storage.node_signal_port[row, node])
            carriers[batch_index, port] += np.float32(
                float(storage.node_state[row, node, 0])
                * float(storage.node_signal_gate[row, node])
            )
    np.clip(carriers, -float(cfg.output_clip), float(cfg.output_clip), out=carriers)

    physical_cfg = cfg.physical_cost
    if physical_cfg.enabled:
        units = active_counts.astype(np.int64) * int(physical_cfg.active_path_cost_units)
        energy = units.astype(np.float64) * float(physical_cfg.energy_per_cost_unit)
    else:
        units = np.zeros(normalized.size, dtype=np.int64)
        energy = np.zeros(normalized.size, dtype=np.float64)
    return SubjectVMSignalProjectionBatch(
        rows=normalized.copy(),
        carriers=carriers,
        active_path_count=active_counts,
        counted_cost_units=units,
        physical_energy=energy,
    )


__all__ = [
    "SIGNAL_CARRIER_WIDTH",
    "SubjectVMSignalProjectionAccounting",
    "SubjectVMSignalProjectionBatch",
    "project_signal_carriers",
]
