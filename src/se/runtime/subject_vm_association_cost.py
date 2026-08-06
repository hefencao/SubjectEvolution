"""Settle post-event multi-history Objective-Fact read costs."""
from __future__ import annotations

from typing import Any

import numpy as np

from ..subject_vm import SubjectVMAssociationPhysicalCostBatch


def settle_subject_vm_association_physical_cost(
    simulation: Any,
    batch: SubjectVMAssociationPhysicalCostBatch | None,
    stats: Any,
) -> None:
    """Debit the association batch without changing action selection.

    Association and modulation are computed after the objective event has been
    committed.  Their read cost is therefore settled immediately after that
    commit and before death planning.  The event's own Objective-Fact remains a
    record of the action/world transition that preceded the association read;
    the debit is visible to subsequent world state and subsequent events.
    """

    if batch is None or not np.any(batch.energy_cost != 0.0):
        return
    rows = np.asarray(batch.rows, dtype=np.int32)
    energy = np.asarray(batch.energy_cost, dtype=np.float64)
    if rows.ndim != 1 or energy.shape != rows.shape:
        raise ValueError("association physical cost batch shape mismatch")
    if np.any(rows < 0) or np.any(rows >= simulation.entities.alive.size):
        raise ValueError("association physical cost row is outside entity capacity")
    if np.any(~simulation.entities.alive[rows]):
        raise ValueError("association physical cost cannot debit a dead entity")
    if np.any(energy < 0.0) or np.any(~np.isfinite(energy)):
        raise ValueError("association physical energy must be finite and non-negative")

    stats.subject_vm_association_extra_fact_references = int(
        np.sum(batch.extra_reference_count, dtype=np.int64)
    )
    stats.subject_vm_association_extra_fact_coordinates = int(
        np.sum(batch.extra_coordinate_reads, dtype=np.int64)
    )
    stats.subject_vm_association_physical_cost_units = int(
        np.sum(batch.total_cost_units, dtype=np.int64)
    )
    stats.subject_vm_association_physical_energy = float(
        np.sum(energy, dtype=np.float64)
    )
    if bool(
        getattr(
            simulation,
            "subject_vm_association_physical_cost_ablation_enabled",
            False,
        )
    ):
        stats.subject_vm_association_physical_settlement_ablated = 1
        return

    entity_energy = simulation.entities.energy
    entity_integrity = simulation.entities.integrity
    entity_energy[rows] -= energy.astype(np.float32)
    starving = entity_energy[rows] < 0.0
    if np.any(starving):
        starving_rows = rows[starving]
        entity_integrity[starving_rows] += entity_energy[starving_rows] * np.float32(0.05)
    entity_energy[rows] = np.maximum(entity_energy[rows], 0.0)


__all__ = ["settle_subject_vm_association_physical_cost"]
