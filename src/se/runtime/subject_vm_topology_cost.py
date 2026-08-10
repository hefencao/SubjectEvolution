from __future__ import annotations

from typing import Any

import numpy as np


def add_subject_vm_topology_physical_cost(
    simulation: Any,
    active: np.ndarray,
    cost: np.ndarray,
    stats: Any,
) -> np.ndarray:
    """Settle SG-06A content-independent expressed-node/edge maintenance cost."""
    batch = simulation.subject_vm.topology_physical_cost_for_rows(
        active, tick=simulation.tick
    )
    stats.subject_vm_topology_expressed_nodes = int(
        np.sum(batch.expressed_node_count, dtype=np.int64)
    )
    stats.subject_vm_topology_expressed_edges = int(
        np.sum(batch.expressed_edge_count, dtype=np.int64)
    )
    stats.subject_vm_topology_physical_cost_units = int(
        np.sum(batch.counted_cost_units, dtype=np.int64)
    )
    stats.subject_vm_topology_physical_energy = float(
        np.sum(batch.energy_cost, dtype=np.float64)
    )
    if not np.any(batch.energy_cost != 0.0):
        return np.asarray(cost, dtype=np.float64)
    return np.asarray(cost, dtype=np.float64) + batch.energy_cost


__all__ = ["add_subject_vm_topology_physical_cost"]
