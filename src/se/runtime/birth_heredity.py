"""Birth-heredity dispatch kept separate from world-step orchestration."""
from __future__ import annotations

import numpy as np

from se.evolution.lifecycle import (
    BirthAllocationPlan,
    genetic_parentage_request_indices,
    validate_genetic_parentage_plan,
)


def inherit_subject_vm_births_from_allocation(
    simulation: object,
    birth_allocation: BirthAllocationPlan,
    accepted_parents: np.ndarray,
    newborns: np.ndarray,
) -> None:
    """Consume already-resolved genetic parentage without choosing a mate."""
    genetic_parentage = birth_allocation.requests.genetic_parentage
    if genetic_parentage is None:
        # Preserve the historical single-call path exactly when the optional
        # sidecar is absent.
        simulation.subject_vm.inherit_births(
            accepted_parents,
            newborns,
            simulation.entities.entity_id,
            simulation.entities.primary_subject_id,
            run_seed=int(simulation.cfg.run.seed),
            tick=int(birth_allocation.requests.tick),
        )
        return

    birth_count = int(birth_allocation.size)
    validate_genetic_parentage_plan(
        genetic_parentage, expected_birth_count=birth_count
    )
    recombinant_request_indices = genetic_parentage_request_indices(
        genetic_parentage, expected_birth_count=birth_count
    )
    child_rows = np.asarray(newborns, dtype=np.int32)
    physical_parent_rows = np.asarray(accepted_parents, dtype=np.int32)
    if (
        child_rows.ndim != 1
        or physical_parent_rows.ndim != 1
        or child_rows.size != birth_count
        or physical_parent_rows.size != birth_count
    ):
        raise ValueError("SubjectVM birth dispatch rows must align with the birth allocation")

    # Recombined inheritance is the fallible path and already publishes from a
    # validated scratch batch atomically.  Run it before the exact historical
    # single-parent complement so an invalid recombinant sidecar cannot publish
    # any single child first.  This function still chooses no mate.
    simulation.subject_vm.inherit_recombined_births(
        genetic_parentage.parent_a_indices,
        genetic_parentage.parent_b_indices,
        child_rows[recombinant_request_indices],
        simulation.entities.entity_id,
        simulation.entities.primary_subject_id,
        run_seed=int(simulation.cfg.run.seed),
        tick=int(birth_allocation.requests.tick),
    )
    single_mask = np.ones(birth_count, dtype=np.bool_)
    single_mask[recombinant_request_indices] = False
    if np.any(single_mask):
        simulation.subject_vm.inherit_births(
            physical_parent_rows[single_mask],
            child_rows[single_mask],
            simulation.entities.entity_id,
            simulation.entities.primary_subject_id,
            run_seed=int(simulation.cfg.run.seed),
            tick=int(birth_allocation.requests.tick),
        )


__all__ = ["inherit_subject_vm_births_from_allocation"]
