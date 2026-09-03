"""Study-local identity cut for natal-dispersal physical expression.

The cut deliberately leaves the enabled config and hereditary tail untouched.
It replaces only the birth-seam settlement call with an identity result: base
compatibility placement and newborn endowment pass through unchanged, and no
phase-72 direction draw is requested.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from typing import Iterator

import numpy as np

from se.runtime.natal_dispersal import NatalDispersalSettlement
import se.runtime.state as state_module


@dataclass
class ExpressionCutAudit:
    calls: int = 0
    rows: int = 0


def identity_natal_dispersal_settlement(
    *,
    cfg,
    child_entity_ids: np.ndarray,
    base_x: np.ndarray,
    base_y: np.ndarray,
    transmitted_allele: np.ndarray,
    offspring_energy: np.ndarray,
    tick: int,
) -> NatalDispersalSettlement:
    """Return a no-op physical settlement without touching the natal RNG."""
    del cfg, tick
    ids = np.asarray(child_entity_ids, dtype=np.uint64)
    x = np.asarray(base_x, dtype=np.float32)
    y = np.asarray(base_y, dtype=np.float32)
    allele = np.asarray(transmitted_allele, dtype=np.float32)
    energy = np.asarray(offspring_energy, dtype=np.float32)
    if ids.ndim != 1 or any(value.shape != ids.shape for value in (x, y, allele, energy)):
        raise ValueError("natal expression-cut rows must be aligned one-dimensional arrays")
    zeros = np.zeros(ids.shape, dtype=np.float64)
    return NatalDispersalSettlement(
        requested_distance=zeros.copy(),
        affordable_distance=zeros.copy(),
        realized_distance=zeros.copy(),
        energy_debit=zeros.copy(),
        energy_after=energy.copy(),
        final_x=x.copy(),
        final_y=y.copy(),
    )


@contextmanager
def natal_dispersal_expression_cut() -> Iterator[ExpressionCutAudit]:
    """Temporarily replace only ``EntityState`` natal physical settlement."""
    audit = ExpressionCutAudit()
    original = state_module.settle_natal_dispersal

    def _cut(**kwargs):
        audit.calls += 1
        audit.rows += int(np.asarray(kwargs["child_entity_ids"]).size)
        return identity_natal_dispersal_settlement(**kwargs)

    state_module.settle_natal_dispersal = _cut
    try:
        yield audit
    finally:
        state_module.settle_natal_dispersal = original


def prospective_first_accepted_birth_tick(allocations) -> int | None:
    """Return the first accepted physical-birth tick using allocation facts only."""
    for allocation in allocations:
        if int(allocation.size) > 0:
            return int(allocation.requests.tick)
    return None


__all__ = [
    "ExpressionCutAudit",
    "identity_natal_dispersal_settlement",
    "natal_dispersal_expression_cut",
    "prospective_first_accepted_birth_tick",
]
