from __future__ import annotations

from typing import Any

import numpy as np


def add_subject_vm_feedback_plasticity_physical_cost(
    simulation: Any,
    active: np.ndarray,
    cost: np.ndarray,
    stats: Any,
) -> np.ndarray:
    """Settle value-free operation cost for distributed feedback plasticity."""
    batch = simulation.subject_vm.feedback_plasticity_physical_cost_for_rows(
        active, tick=simulation.tick
    )
    stats.subject_vm_feedback_plasticity_updated_targets = int(
        np.sum(batch.updated_nodes, dtype=np.int64)
        + np.sum(batch.updated_edges, dtype=np.int64)
    )
    stats.subject_vm_feedback_plasticity_physical_cost_units = int(
        np.sum(batch.cost_units, dtype=np.int64)
    )
    stats.subject_vm_feedback_plasticity_physical_energy = float(
        np.sum(batch.energy_cost, dtype=np.float64)
    )
    if not np.any(batch.energy_cost != 0.0):
        return np.asarray(cost, dtype=np.float64)
    return np.asarray(cost, dtype=np.float64) + batch.energy_cost


__all__ = ["add_subject_vm_feedback_plasticity_physical_cost"]
