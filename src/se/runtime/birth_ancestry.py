"""Bounded ancestry events materialized from committed birth allocation facts.

This module deliberately owns no ancestry history.  Callers may stream the
returned immutable-shaped batch into study-local or analysis-local ancestry
accumulators after child Subject IDs have been registered.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from se.evolution.lifecycle import (
    BirthAllocationPlan,
    genetic_parentage_request_indices,
    validate_genetic_parentage_plan,
)


@dataclass(frozen=True)
class BirthAncestryEventBatch:
    """Immediate genetic provenance for one committed birth batch."""

    tick: int
    child_entity_ids: np.ndarray
    child_subject_ids: np.ndarray
    genetic_parent_count: np.ndarray
    genetic_parent_entity_ids: np.ndarray
    genetic_parent_subject_ids: np.ndarray

    @property
    def size(self) -> int:
        return int(np.asarray(self.child_entity_ids).size)


def empty_birth_ancestry_events(tick: int) -> BirthAncestryEventBatch:
    """Return an empty bounded endpoint for one simulation tick."""

    return BirthAncestryEventBatch(
        tick=int(tick),
        child_entity_ids=np.empty(0, dtype=np.uint64),
        child_subject_ids=np.empty(0, dtype=np.uint64),
        genetic_parent_count=np.empty(0, dtype=np.uint8),
        genetic_parent_entity_ids=np.empty((0, 2), dtype=np.uint64),
        genetic_parent_subject_ids=np.empty((0, 2), dtype=np.uint64),
    )


def materialize_birth_ancestry_events(
    birth_allocation: BirthAllocationPlan,
    child_subject_ids: np.ndarray,
) -> BirthAncestryEventBatch:
    """Materialize 1/2-parent provenance without reading legacy ``lineage_id``.

    ``BirthAllocationPlan`` is the committed request/offspring identity source;
    ``child_subject_ids`` is supplied after body registration.  The function
    keeps no history and does not infer, choose, or search for genetic parents.
    """

    count = int(birth_allocation.size)
    requests = birth_allocation.requests
    children = np.asarray(birth_allocation.offspring_entity_ids)
    child_subjects = np.asarray(child_subject_ids)
    physical_parent_entities = np.asarray(requests.parent_entity_ids)
    physical_parent_subjects = np.asarray(requests.parent_subject_ids)
    arrays = (
        children,
        child_subjects,
        physical_parent_entities,
        physical_parent_subjects,
    )
    if any(value.ndim != 1 for value in arrays):
        raise ValueError("birth ancestry inputs must be one-dimensional arrays")
    if requests.size != count or any(value.size != count for value in arrays):
        raise ValueError("birth ancestry inputs must align with the birth allocation")
    if any(not np.issubdtype(value.dtype, np.integer) for value in arrays):
        raise ValueError("birth ancestry identities must use integer dtypes")
    if count and (
        np.any(children <= 0)
        or np.any(child_subjects <= 0)
        or np.any(physical_parent_entities <= 0)
        or np.any(physical_parent_subjects <= 0)
    ):
        raise ValueError("birth ancestry stable identities must be positive")

    parent_count = np.ones(count, dtype=np.uint8)
    parent_entities = np.zeros((count, 2), dtype=np.uint64)
    parent_subjects = np.zeros((count, 2), dtype=np.uint64)
    parent_entities[:, 0] = physical_parent_entities.astype(np.uint64, copy=False)
    parent_subjects[:, 0] = physical_parent_subjects.astype(np.uint64, copy=False)

    genetic_parentage = requests.genetic_parentage
    if genetic_parentage is not None:
        validate_genetic_parentage_plan(
            genetic_parentage, expected_birth_count=count
        )
        recombinant_rows = genetic_parentage_request_indices(
            genetic_parentage, expected_birth_count=count
        )
        parent_count[recombinant_rows] = np.uint8(2)
        parent_entities[recombinant_rows, 0] = genetic_parentage.parent_a_entity_ids
        parent_entities[recombinant_rows, 1] = genetic_parentage.parent_b_entity_ids
        parent_subjects[recombinant_rows, 0] = genetic_parentage.parent_a_subject_ids
        parent_subjects[recombinant_rows, 1] = genetic_parentage.parent_b_subject_ids

    return BirthAncestryEventBatch(
        tick=int(requests.tick),
        child_entity_ids=children.astype(np.uint64, copy=True),
        child_subject_ids=child_subjects.astype(np.uint64, copy=True),
        genetic_parent_count=parent_count,
        genetic_parent_entity_ids=parent_entities,
        genetic_parent_subject_ids=parent_subjects,
    )


__all__ = ["BirthAncestryEventBatch", "empty_birth_ancestry_events", "materialize_birth_ancestry_events"]
