"""World settlement for staged SubjectVM epistemic readback reservations."""
from __future__ import annotations

from typing import Any

import numpy as np


def add_subject_vm_epistemic_readback_physical_cost(
    simulation: Any,
    active: np.ndarray,
    cost: np.ndarray,
    stats: Any,
) -> np.ndarray:
    """Settle one accumulated cognition-sequence readback batch into energy."""
    runtime = simulation.subject_vm
    batch = runtime.epistemic_readback_physical_cost_for_rows(
        active, tick=simulation.tick
    )
    stats.subject_vm_epistemic_readback_projection_cost_units = int(
        np.sum(batch.projection_cost_units, dtype=np.int64)
    )
    stats.subject_vm_epistemic_readback_search_cost_units = int(
        np.sum(batch.search_cost_units, dtype=np.int64)
    )
    stats.subject_vm_epistemic_readback_read_cost_units = int(
        np.sum(batch.read_cost_units, dtype=np.int64)
    )
    stats.subject_vm_epistemic_readback_ingress_cost_units = int(
        np.sum(batch.ingress_cost_units, dtype=np.int64)
    )
    stats.subject_vm_epistemic_readback_physical_cost_units = int(
        np.sum(batch.total_cost_units, dtype=np.int64)
    )
    stats.subject_vm_epistemic_readback_physical_energy = float(
        np.sum(batch.energy_cost, dtype=np.float64)
    )
    if stats.subject_vm_epistemic_readback_physical_cost_units:
        runtime.epistemic_readback_accounting.record_settled_cost(batch)
    runtime.clear_epistemic_readback_physical_cost_batch()
    if not np.any(batch.energy_cost != 0.0):
        return np.asarray(cost, dtype=np.float64)
    return np.asarray(cost, dtype=np.float64) + batch.energy_cost


__all__ = ["add_subject_vm_epistemic_readback_physical_cost"]
