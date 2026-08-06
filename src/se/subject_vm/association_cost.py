"""Value-free physical settlement for extra historical Objective-Fact reads."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .config import (
    SUBJECT_VM_MODULATION_FACT_WIDTH,
    SubjectVMAssociationFactReadPhysicalCostConfig,
)


@dataclass(frozen=True)
class SubjectVMAssociationPhysicalCostBatch:
    tick: int
    rows: np.ndarray
    extra_reference_count: np.ndarray
    extra_coordinate_reads: np.ndarray
    total_cost_units: np.ndarray
    energy_cost: np.ndarray


def build_association_physical_cost_batch(
    *,
    tick: int,
    rows: np.ndarray,
    selected_reference_count: np.ndarray,
    cfg: SubjectVMAssociationFactReadPhysicalCostConfig,
) -> SubjectVMAssociationPhysicalCostBatch:
    normalized = np.asarray(rows, dtype=np.int32)
    selected = np.asarray(selected_reference_count, dtype=np.int64)
    if normalized.ndim != 1 or selected.shape != normalized.shape:
        raise ValueError("association physical cost rows and selections must align")
    if np.any(selected < 0):
        raise ValueError("association selected reference count must be non-negative")
    extra = np.maximum(selected - 1, 0)
    coordinate_reads = extra * int(SUBJECT_VM_MODULATION_FACT_WIDTH)
    if cfg.enabled:
        units = extra * int(cfg.extra_reference_base_cost_units) + coordinate_reads * int(
            cfg.extra_reference_per_coordinate_cost_units
        )
        energy = units.astype(np.float64) * float(cfg.energy_per_cost_unit)
    else:
        units = np.zeros_like(extra)
        energy = np.zeros(extra.shape, dtype=np.float64)
    if np.any(units < 0) or np.any(~np.isfinite(energy)):
        raise ValueError("association physical cost batch is invalid")
    return SubjectVMAssociationPhysicalCostBatch(
        tick=int(tick),
        rows=normalized.copy(),
        extra_reference_count=extra,
        extra_coordinate_reads=coordinate_reads,
        total_cost_units=units.astype(np.int64, copy=False),
        energy_cost=energy,
    )


__all__ = [
    "SubjectVMAssociationPhysicalCostBatch",
    "build_association_physical_cost_batch",
]
