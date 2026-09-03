from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from se.evolution.recombination import (
    FIXED_LOCUS_RECOMBINATION_SCHEMA,
    FixedLocusRecombinationConfig,
    recombine_entity_scalar_loci,
)
from se.random_api import RandomContext, Stream, normal, uniform01
from se.runtime.state import _wrap_periodic_float32

DISABLED_SCHEMA = "disabled"
ENABLED_SCHEMA = "inherited-energy-costed-isotropic-natal-dispersal-v1"
BASE_BIRTH_PHASE = 70
NATAL_DISPERSAL_PHASE = 72
BASE_BIRTH_SIGMA = 0.35


@dataclass(frozen=True)
class NatalDispersalPrototypeConfig:
    schema: str = DISABLED_SCHEMA
    enabled: bool = False
    max_distance: float = 0.0
    energy_per_distance: float = 0.0


@dataclass(frozen=True)
class NatalDispersalPlan:
    base_x: np.ndarray
    base_y: np.ndarray
    requested_distance: np.ndarray
    affordable_distance: np.ndarray
    final_x: np.ndarray
    final_y: np.ndarray
    realized_distance: np.ndarray
    energy_debit: np.ndarray
    energy_after: np.ndarray
    direction_x: np.ndarray
    direction_y: np.ndarray


def validate_config(cfg: NatalDispersalPrototypeConfig) -> None:
    if not cfg.enabled:
        if cfg != NatalDispersalPrototypeConfig():
            raise ValueError("disabled natal dispersal requires exact zero/default fields")
        return
    if cfg.schema != ENABLED_SCHEMA:
        raise ValueError("enabled natal dispersal requires the admitted schema")
    if not np.isfinite(cfg.max_distance) or cfg.max_distance <= 0.0:
        raise ValueError("enabled natal dispersal requires positive finite max_distance")
    if not np.isfinite(cfg.energy_per_distance) or cfg.energy_per_distance <= 0.0:
        raise ValueError("enabled natal dispersal requires positive finite energy_per_distance")


def genome_size_with_candidate(base_genome_size: int, cfg: NatalDispersalPrototypeConfig) -> int:
    validate_config(cfg)
    base = int(base_genome_size)
    if base <= 0:
        raise ValueError("base genome size must be positive")
    return base + (1 if cfg.enabled else 0)


def dispersal_gene_index(base_genome_size: int, cfg: NatalDispersalPrototypeConfig) -> int | None:
    validate_config(cfg)
    return int(base_genome_size) if cfg.enabled else None


def baseline_birth_positions(
    *,
    run_seed: int,
    tick: int,
    child_entity_ids: np.ndarray,
    parent_x: np.ndarray,
    parent_y: np.ndarray,
    world_width: float,
    world_height: float,
    periodic: bool,
) -> tuple[np.ndarray, np.ndarray]:
    """Exact study-local transcription of the current production placement bytes."""
    ids = np.asarray(child_entity_ids, dtype=np.uint64)
    px = np.asarray(parent_x, dtype=np.float32)
    py = np.asarray(parent_y, dtype=np.float32)
    if ids.ndim != 1 or px.shape != ids.shape or py.shape != ids.shape:
        raise ValueError("birth placement arrays must be aligned one-dimensional rows")
    ctx = RandomContext(int(run_seed), int(tick), phase=BASE_BIRTH_PHASE, stream=Stream.REPRODUCTION)
    x = px + normal(ctx, ids, 0.0, BASE_BIRTH_SIGMA, 0).astype(np.float32)
    y = py + normal(ctx, ids, 0.0, BASE_BIRTH_SIGMA, 2).astype(np.float32)
    if periodic:
        x = _wrap_periodic_float32(x, float(world_width))
        y = _wrap_periodic_float32(y, float(world_height))
    else:
        x = np.clip(x, 0.0, float(world_width)).astype(np.float32)
        y = np.clip(y, 0.0, float(world_height)).astype(np.float32)
    return x, y


def transmitted_child_genotype(
    *,
    parent_a: np.ndarray,
    parent_a_entity_id: int,
    parent_a_subject_id: int,
    child_entity_id: int,
    run_seed: int,
    parent_b: np.ndarray | None = None,
    parent_b_entity_id: int | None = None,
    parent_b_subject_id: int | None = None,
) -> np.ndarray:
    """Compose the pre-birth-mutation genotype used by natal placement.

    Single-parent birth copies the already admitted extended genotype exactly.
    Two-parent birth delegates the whole vector, including the appended locus,
    to the existing generic caller-order-neutral fixed-locus recombination.
    """
    a = np.asarray(parent_a, dtype=np.float32)
    if a.ndim != 1:
        raise ValueError("parent genotype must be one-dimensional")
    if parent_b is None:
        return a.copy()
    b = np.asarray(parent_b, dtype=np.float32)
    if b.shape != a.shape:
        raise ValueError("two-parent genotypes must have equal shape")
    if parent_b_entity_id is None or parent_b_subject_id is None:
        raise ValueError("two-parent transmission requires complete parent identities")
    result = recombine_entity_scalar_loci(
        cfg=FixedLocusRecombinationConfig(schema=FIXED_LOCUS_RECOMBINATION_SCHEMA, enabled=True),
        parent_a_alleles=a,
        parent_b_alleles=b,
        parent_a_entity_id=int(parent_a_entity_id),
        parent_a_subject_id=int(parent_a_subject_id),
        parent_b_entity_id=int(parent_b_entity_id),
        parent_b_subject_id=int(parent_b_subject_id),
        run_seed=int(run_seed),
        child_entity_id=int(child_entity_id),
    )
    return np.asarray(result.child_alleles, dtype=np.float32)


def allele_to_fraction(allele: np.ndarray) -> np.ndarray:
    values = np.asarray(allele, dtype=np.float64)
    clipped = np.clip(values, -1.0, 1.0)
    return 0.5 * (clipped + 1.0)


def _realized_delta(
    start: np.ndarray,
    final: np.ndarray,
    extent: float,
    *,
    periodic: bool,
) -> np.ndarray:
    raw = np.asarray(final, dtype=np.float64) - np.asarray(start, dtype=np.float64)
    if not periodic:
        return raw
    half = 0.5 * float(extent)
    return np.mod(raw + half, float(extent)) - half


def plan_natal_dispersal(
    *,
    cfg: NatalDispersalPrototypeConfig,
    run_seed: int,
    tick: int,
    child_entity_ids: np.ndarray,
    base_x: np.ndarray,
    base_y: np.ndarray,
    transmitted_allele: np.ndarray,
    offspring_energy: np.ndarray,
    world_width: float,
    world_height: float,
    periodic: bool,
) -> NatalDispersalPlan:
    """Plan a stateless, role-neutral, physically paid natal displacement.

    Disabled mode returns the base placement without touching the enabled RNG
    namespace. Enabled mode samples only direction; inherited allele owns the
    requested distance. Energy availability limits the attempted distance.
    Cost is charged on realized physical distance after boundary semantics.
    """
    validate_config(cfg)
    ids = np.asarray(child_entity_ids, dtype=np.uint64)
    x0 = np.asarray(base_x, dtype=np.float32)
    y0 = np.asarray(base_y, dtype=np.float32)
    allele = np.asarray(transmitted_allele, dtype=np.float32)
    energy = np.asarray(offspring_energy, dtype=np.float64)
    if ids.ndim != 1 or any(value.shape != ids.shape for value in (x0, y0, allele, energy)):
        raise ValueError("natal dispersal rows must be aligned one-dimensional arrays")
    if np.any(~np.isfinite(energy)) or np.any(energy < 0.0):
        raise ValueError("offspring energy must be finite and non-negative")
    if not cfg.enabled:
        zeros = np.zeros(ids.size, dtype=np.float64)
        return NatalDispersalPlan(
            base_x=x0.copy(),
            base_y=y0.copy(),
            requested_distance=zeros.copy(),
            affordable_distance=zeros.copy(),
            final_x=x0.copy(),
            final_y=y0.copy(),
            realized_distance=zeros.copy(),
            energy_debit=zeros.copy(),
            energy_after=energy.copy(),
            direction_x=zeros.copy(),
            direction_y=zeros.copy(),
        )
    if cfg.max_distance > 0.5 * min(float(world_width), float(world_height)):
        raise ValueError("max_distance must not exceed half the minimum world extent")

    requested = allele_to_fraction(allele) * float(cfg.max_distance)
    affordable = np.minimum(requested, energy / float(cfg.energy_per_distance))
    ctx = RandomContext(int(run_seed), int(tick), phase=NATAL_DISPERSAL_PHASE, stream=Stream.REPRODUCTION)
    angle = 2.0 * np.pi * np.asarray(uniform01(ctx, ids, 0), dtype=np.float64)
    direction_x = np.cos(angle)
    direction_y = np.sin(angle)
    trial_x = (x0.astype(np.float64) + affordable * direction_x).astype(np.float32)
    trial_y = (y0.astype(np.float64) + affordable * direction_y).astype(np.float32)
    if periodic:
        final_x = _wrap_periodic_float32(trial_x, float(world_width))
        final_y = _wrap_periodic_float32(trial_y, float(world_height))
    else:
        final_x = np.clip(trial_x, 0.0, float(world_width)).astype(np.float32)
        final_y = np.clip(trial_y, 0.0, float(world_height)).astype(np.float32)
    dx = _realized_delta(x0, final_x, float(world_width), periodic=periodic)
    dy = _realized_delta(y0, final_y, float(world_height), periodic=periodic)
    realized = np.hypot(dx, dy)
    debit = realized * float(cfg.energy_per_distance)
    # Float32 coordinate rounding can move the last ulp above the analytical
    # affordable distance. The contract is physical debit, so cap only the
    # debit to the already available endowment; no position or direction is changed.
    debit = np.minimum(debit, energy)
    energy_after = np.maximum(energy - debit, 0.0)
    return NatalDispersalPlan(
        base_x=x0.copy(),
        base_y=y0.copy(),
        requested_distance=requested,
        affordable_distance=affordable,
        final_x=final_x,
        final_y=final_y,
        realized_distance=realized,
        energy_debit=debit,
        energy_after=energy_after,
        direction_x=direction_x,
        direction_y=direction_y,
    )
