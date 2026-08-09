from __future__ import annotations

from typing import Any

import numpy as np


def add_subject_vm_feedback_physical_cost(
    simulation: Any,
    active: np.ndarray,
    cost: np.ndarray,
    stats: Any,
) -> np.ndarray:
    """Settle staged FB-I2 content-independent active-path cost into energy."""

    batch = simulation.subject_vm.feedback_physical_cost_for_rows(
        active, tick=simulation.tick
    )
    if not np.any(batch.energy_cost != 0.0):
        return np.asarray(cost, dtype=np.float64)
    stats.subject_vm_feedback_active_paths = int(
        np.sum(batch.active_path_count, dtype=np.int64)
    )
    stats.subject_vm_feedback_physical_cost_units = int(
        np.sum(batch.counted_cost_units, dtype=np.int64)
    )
    stats.subject_vm_feedback_physical_energy = float(
        np.sum(batch.energy_cost, dtype=np.float64)
    )
    return np.asarray(cost, dtype=np.float64) + batch.energy_cost


__all__ = ["add_subject_vm_feedback_physical_cost"]
