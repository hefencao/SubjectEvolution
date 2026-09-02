"""Birth-heredity dispatch kept separate from world-step orchestration."""
from __future__ import annotations

import numpy as np

from se.evolution.lifecycle import BirthAllocationPlan


def inherit_subject_vm_births_from_allocation(
    simulation: object,
    birth_allocation: BirthAllocationPlan,
    accepted_parents: np.ndarray,
    newborns: np.ndarray,
) -> None:
    """Consume already-resolved genetic parentage without choosing a mate."""
    genetic_parentage = birth_allocation.requests.genetic_parentage
    if genetic_parentage is None:
        simulation.subject_vm.inherit_births(
            accepted_parents,
            newborns,
            simulation.entities.entity_id,
            simulation.entities.primary_subject_id,
        )
        return
    simulation.subject_vm.inherit_recombined_births(
        genetic_parentage.parent_a_indices,
        genetic_parentage.parent_b_indices,
        newborns,
        simulation.entities.entity_id,
        simulation.entities.primary_subject_id,
        run_seed=int(simulation.cfg.run.seed),
    )


__all__ = ["inherit_subject_vm_births_from_allocation"]
