"""Thin Simulation-side orchestration for accepted birth heredity.

This module keeps reproduction pairing and bounded ancestry publication out of
``runtime.sim`` while preserving its existing transaction order: resolve first,
then plan/commit births, then dispatch SubjectVM heredity after child subjects
exist.  It owns no reproduction eligibility, capacity, cost, or mate semantics.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

import numpy as np

from se.cfg import REPRODUCTION_GENETIC_EXCHANGE_DISABLED_SCHEMA
from se.evolution.lifecycle import BirthAllocationPlan, BirthRequestPlan, empty_birth_allocation_plan

from .birth_ancestry import empty_birth_ancestry_events, materialize_birth_ancestry_events
from .birth_heredity import inherit_subject_vm_births_from_allocation
from .reproduction_pairing import apply_reproduction_genetic_exchange

if TYPE_CHECKING:
    from se.execution import ActionResolutionSnapshot


def initialize_birth_runtime(simulation: Any) -> None:
    """Initialize bounded birth endpoints without adding history ownership."""

    simulation.last_birth_allocation = empty_birth_allocation_plan(0)
    simulation.last_birth_ancestry_events = empty_birth_ancestry_events(0)


def prepare_birth_requests(
    simulation: Any,
    requests: BirthRequestPlan,
    snapshot: "ActionResolutionSnapshot",
) -> BirthRequestPlan:
    """Apply the configured post-resolver genetic-exchange transformer."""

    cfg = simulation.cfg
    return apply_reproduction_genetic_exchange(
        requests,
        schema=cfg.entities.reproduction_genetic_exchange_schema,
        active_indices=snapshot.active,
        active_cells=snapshot.cells,
        entity_ids=snapshot.entity_id,
        subject_ids=snapshot.primary_subject_id,
        run_seed=cfg.run.seed,
        grid_x=cfg.world.grid_x,
        grid_y=cfg.world.grid_y,
        periodic=cfg.world.periodic,
    )


def stage_birth_allocation(simulation: Any, allocation: BirthAllocationPlan) -> None:
    """Publish the committed allocation candidate and reset this tick's ancestry endpoint."""

    simulation.last_birth_allocation = allocation
    simulation.last_birth_ancestry_events = empty_birth_ancestry_events(
        int(allocation.requests.tick)
    )


def commit_subject_vm_birth_runtime(
    simulation: Any,
    allocation: BirthAllocationPlan,
    accepted_parents: np.ndarray,
    newborns: np.ndarray,
) -> None:
    """Dispatch heredity, then expose bounded ancestry after child Subject IDs exist."""

    inherit_subject_vm_births_from_allocation(
        simulation, allocation, accepted_parents, newborns
    )
    if (
        simulation.cfg.entities.reproduction_genetic_exchange_schema
        != REPRODUCTION_GENETIC_EXCHANGE_DISABLED_SCHEMA
        or allocation.requests.genetic_parentage is not None
    ):
        simulation.last_birth_ancestry_events = materialize_birth_ancestry_events(
            allocation, simulation.entities.primary_subject_id[newborns]
        )


__all__ = [
    "commit_subject_vm_birth_runtime",
    "initialize_birth_runtime",
    "prepare_birth_requests",
    "stage_birth_allocation",
]
