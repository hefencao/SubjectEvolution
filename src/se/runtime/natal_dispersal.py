"""Role-neutral inherited natal-dispersal settlement.

This module owns only the enabled birth-stage physical displacement and energy
settlement.  It does not choose parents, inspect hereditary similarity, or
change ordinary reproduction eligibility/capacity.  Disabled callers should
skip the helper entirely so archived birth RNG and placement remain exact.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from se.cfg import (
    NATAL_DISPERSAL_INHERITED_ENERGY_COSTED_ISOTROPIC_SCHEMA,
    SimulationConfig,
)
from se.random_api import RandomContext, Stream, uniform01

NATAL_DISPERSAL_RANDOM_PHASE = 72


@dataclass(frozen=True)
class NatalDispersalSettlement:
    requested_distance: np.ndarray
    affordable_distance: np.ndarray
    realized_distance: np.ndarray
    energy_debit: np.ndarray
    energy_after: np.ndarray
    final_x: np.ndarray
    final_y: np.ndarray


def _wrap_periodic_float32(values: np.ndarray, extent: float) -> np.ndarray:
    array = np.asarray(values)
    if array.dtype != np.float32:
        raise TypeError("periodic position buffers must use float32")
    extent32 = np.float32(extent)
    if not np.isfinite(extent32) or extent32 <= 0.0:
        raise ValueError("periodic extent must be finite and positive")
    wrapped = np.remainder(array, extent32).astype(np.float32, copy=False)
    rounded_upper = wrapped >= extent32
    if np.any(rounded_upper):
        wrapped = wrapped.copy()
        wrapped[rounded_upper] = np.float32(0.0)
    return wrapped


def _periodic_delta(start: np.ndarray, final: np.ndarray, extent: float) -> np.ndarray:
    raw = np.asarray(final, dtype=np.float64) - np.asarray(start, dtype=np.float64)
    half = 0.5 * float(extent)
    return np.mod(raw + half, float(extent)) - half


def _requested_distance(allele: np.ndarray, max_distance: float) -> np.ndarray:
    values = np.asarray(allele, dtype=np.float64)
    fraction = 0.5 * (np.clip(values, -1.0, 1.0) + 1.0)
    return fraction * float(max_distance)


def settle_natal_dispersal(
    *,
    cfg: SimulationConfig,
    child_entity_ids: np.ndarray,
    base_x: np.ndarray,
    base_y: np.ndarray,
    transmitted_allele: np.ndarray,
    offspring_energy: np.ndarray,
    tick: int,
) -> NatalDispersalSettlement:
    """Return one deterministic enabled natal-dispersal settlement batch."""
    if (
        cfg.entities.natal_dispersal_schema
        != NATAL_DISPERSAL_INHERITED_ENERGY_COSTED_ISOTROPIC_SCHEMA
    ):
        raise ValueError("natal dispersal settlement requires the enabled schema")

    ids = np.asarray(child_entity_ids, dtype=np.uint64)
    x0 = np.asarray(base_x, dtype=np.float32)
    y0 = np.asarray(base_y, dtype=np.float32)
    allele = np.asarray(transmitted_allele, dtype=np.float32)
    energy = np.asarray(offspring_energy, dtype=np.float64)
    if ids.ndim != 1 or any(value.shape != ids.shape for value in (x0, y0, allele, energy)):
        raise ValueError("natal dispersal rows must be aligned one-dimensional arrays")
    if np.any(~np.isfinite(energy)) or np.any(energy < 0.0):
        raise ValueError("offspring energy must be finite and non-negative")

    max_distance = float(cfg.entities.natal_dispersal_max_distance)
    energy_per_distance = float(cfg.entities.natal_dispersal_energy_per_distance)
    requested = _requested_distance(allele, max_distance)
    affordable = np.minimum(requested, energy / energy_per_distance)

    ctx = RandomContext(
        int(cfg.run.seed),
        int(tick),
        phase=NATAL_DISPERSAL_RANDOM_PHASE,
        stream=Stream.REPRODUCTION,
    )
    angle = 2.0 * np.pi * np.asarray(uniform01(ctx, ids, 0), dtype=np.float64)
    trial_x = (x0.astype(np.float64) + affordable * np.cos(angle)).astype(np.float32)
    trial_y = (y0.astype(np.float64) + affordable * np.sin(angle)).astype(np.float32)

    if cfg.world.periodic:
        final_x = _wrap_periodic_float32(trial_x, float(cfg.world.width))
        final_y = _wrap_periodic_float32(trial_y, float(cfg.world.height))
        dx = _periodic_delta(x0, final_x, float(cfg.world.width))
        dy = _periodic_delta(y0, final_y, float(cfg.world.height))
    else:
        final_x = np.clip(trial_x, 0.0, float(cfg.world.width)).astype(np.float32)
        final_y = np.clip(trial_y, 0.0, float(cfg.world.height)).astype(np.float32)
        dx = final_x.astype(np.float64) - x0.astype(np.float64)
        dy = final_y.astype(np.float64) - y0.astype(np.float64)

    realized = np.hypot(dx, dy)
    debit = np.minimum(realized * energy_per_distance, energy)
    energy_after = np.maximum(energy - debit, 0.0).astype(np.float32)
    return NatalDispersalSettlement(
        requested_distance=requested,
        affordable_distance=affordable,
        realized_distance=realized,
        energy_debit=debit,
        energy_after=energy_after,
        final_x=final_x,
        final_y=final_y,
    )


__all__ = [
    "NATAL_DISPERSAL_RANDOM_PHASE",
    "NatalDispersalSettlement",
    "settle_natal_dispersal",
]
