from __future__ import annotations

from typing import Any

import numpy as np


def add_subject_vm_recall_physical_cost(
    simulation: Any,
    active: np.ndarray,
    cost: np.ndarray,
    stats: Any,
) -> np.ndarray:
    """Settle the staged Subject VM recall-cost batch into entity energy."""

    batch = simulation.subject_vm.recall_physical_cost_for_rows(
        active, tick=simulation.tick
    )
    if not np.any(batch.energy_cost != 0.0):
        return np.asarray(cost, dtype=np.float64)
    stats.subject_vm_recall_physical_cost_units = int(
        np.sum(batch.total_cost_units, dtype=np.int64)
    )
    stats.subject_vm_recall_structure_cost_units = int(
        np.sum(batch.structure_cost_units, dtype=np.int64)
    )
    stats.subject_vm_recall_search_cost_units = int(
        np.sum(batch.search_cost_units, dtype=np.int64)
    )
    stats.subject_vm_recall_read_cost_units = int(
        np.sum(batch.read_cost_units, dtype=np.int64)
    )
    stats.subject_vm_recall_ingress_cost_units = int(
        np.sum(batch.ingress_cost_units, dtype=np.int64)
    )
    stats.subject_vm_recall_physical_energy = float(
        np.sum(batch.energy_cost, dtype=np.float64)
    )
    return np.asarray(cost, dtype=np.float64) + batch.energy_cost
