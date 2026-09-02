"""Default-off role-neutral local reciprocal genetic-parent pairing.

The producer consumes only an already accepted ``BirthRequestPlan`` plus the
resolver's immutable physical cell/identity snapshot.  It does not own ordinary
reproduction eligibility, capacity, cost, birth count, offspring placement, or
semantic mate preference.
"""
from __future__ import annotations

from dataclasses import replace
import hashlib

import numpy as np

from se.cfg import (
    REPRODUCTION_GENETIC_EXCHANGE_DISABLED_SCHEMA,
    REPRODUCTION_GENETIC_EXCHANGE_LOCAL_RECIPROCAL_SCHEMA,
)
from se.evolution.lifecycle import (
    BirthRequestPlan,
    canonical_genetic_parentage_plan,
)


def _edge_key(
    run_seed: int, tick: int, entity_a: int, entity_b: int, *, namespace: str = REPRODUCTION_GENETIC_EXCHANGE_LOCAL_RECIPROCAL_SCHEMA
) -> str:
    lo, hi = sorted((int(entity_a), int(entity_b)))
    return hashlib.sha256(
        f"{namespace}:{int(run_seed)}:{int(tick)}:{lo}:{hi}".encode()
    ).hexdigest()


def _accepted_parent_cells(
    requests: BirthRequestPlan,
    *,
    active_indices: np.ndarray,
    active_cells: np.ndarray,
    entity_ids: np.ndarray,
    subject_ids: np.ndarray,
    grid_x: int,
    grid_y: int,
) -> np.ndarray:
    active = np.asarray(active_indices)
    cells = np.asarray(active_cells)
    world_entities = np.asarray(entity_ids)
    world_subjects = np.asarray(subject_ids)
    request_arrays = tuple(
        np.asarray(value)
        for value in (
            requests.source_rows,
            requests.parent_indices,
            requests.parent_entity_ids,
            requests.parent_subject_ids,
        )
    )
    if any(value.ndim != 1 for value in request_arrays) or len({value.size for value in request_arrays}) != 1:
        raise ValueError("accepted reproduction request arrays must be aligned one-dimensional arrays")
    if any(not np.issubdtype(value.dtype, np.integer) for value in request_arrays):
        raise ValueError("accepted reproduction request arrays must use integer dtypes")
    if active.ndim != 1 or cells.ndim != 1 or active.size != cells.size:
        raise ValueError("active reproduction cell snapshot must be aligned one-dimensional arrays")
    if not np.issubdtype(active.dtype, np.integer) or not np.issubdtype(cells.dtype, np.integer):
        raise ValueError("active reproduction cell snapshot must use integer dtypes")
    if world_entities.ndim != 1 or world_subjects.ndim != 1 or world_entities.size != world_subjects.size:
        raise ValueError("current reproduction identity arrays must be aligned one-dimensional arrays")
    if not np.issubdtype(world_entities.dtype, np.integer) or not np.issubdtype(world_subjects.dtype, np.integer):
        raise ValueError("current reproduction identity arrays must use integer dtypes")
    if int(grid_x) <= 0 or int(grid_y) <= 0:
        raise ValueError("reproduction pairing grid dimensions must be positive")
    if active.size and (np.any(active < 0) or np.unique(active).size != active.size):
        raise ValueError("active reproduction cell snapshot requires unique non-negative rows")
    cell_count = int(grid_x) * int(grid_y)
    if cells.size and (np.any(cells < 0) or np.any(cells >= cell_count)):
        raise ValueError("active reproduction cell snapshot contains an invalid cell")

    parents = request_arrays[1].astype(np.int64, copy=False)
    parent_entities = request_arrays[2].astype(np.uint64, copy=False)
    parent_subjects = request_arrays[3].astype(np.uint64, copy=False)
    if parents.size and (
        np.any(parents < 0)
        or np.any(parents >= world_entities.size)
        or np.any(parent_entities == 0)
        or np.any(parent_subjects == 0)
    ):
        raise ValueError("accepted reproduction parents require valid rows and positive stable identities")
    if np.unique(parent_entities).size != parent_entities.size or np.unique(parents).size != parents.size:
        raise ValueError("duplicate accepted reproduction parent identity")
    if parents.size and not np.array_equal(world_entities[parents], parent_entities):
        raise ValueError("accepted reproduction parent entity IDs are stale")
    if parents.size and not np.array_equal(world_subjects[parents], parent_subjects):
        raise ValueError("accepted reproduction parent subject IDs are stale")

    cell_by_row = {int(row): int(cell) for row, cell in zip(active.tolist(), cells.tolist(), strict=True)}
    parent_cells = np.empty(parents.size, dtype=np.int32)
    for request_index, parent in enumerate(parents.tolist()):
        cell = cell_by_row.get(int(parent))
        if cell is None:
            raise ValueError("accepted reproduction parent is missing from active cell snapshot")
        parent_cells[request_index] = np.int32(cell)
    return parent_cells


def _local_pair_ids(
    parent_entity_ids: np.ndarray,
    parent_cells: np.ndarray,
    *,
    run_seed: int,
    tick: int,
    grid_x: int,
    grid_y: int,
    namespace: str = REPRODUCTION_GENETIC_EXCHANGE_LOCAL_RECIPROCAL_SCHEMA,
) -> tuple[tuple[int, int], ...]:
    ids = np.asarray(parent_entity_ids, dtype=np.uint64)
    cells = np.asarray(parent_cells, dtype=np.int32)
    if ids.size < 2:
        return ()

    buckets: dict[int, list[int]] = {}
    for request_index, cell in enumerate(cells.tolist()):
        buckets.setdefault(int(cell), []).append(request_index)

    edges: list[tuple[str, int, int]] = []
    for request_index, cell in enumerate(cells.tolist()):
        cx = int(cell) % int(grid_x)
        cy = int(cell) // int(grid_x)
        neighbor_cells = {
            ((cy + dy) % int(grid_y)) * int(grid_x) + ((cx + dx) % int(grid_x))
            for dy in (-1, 0, 1)
            for dx in (-1, 0, 1)
        }
        for neighbor_cell in neighbor_cells:
            for other_index in buckets.get(neighbor_cell, ()):
                if other_index <= request_index:
                    continue
                a = int(ids[request_index])
                b = int(ids[other_index])
                lo, hi = sorted((a, b))
                edges.append((_edge_key(run_seed, tick, lo, hi, namespace=namespace), lo, hi))

    used: set[int] = set()
    pairs: list[tuple[int, int]] = []
    for _, first, second in sorted(edges):
        if first in used or second in used:
            continue
        used.update((first, second))
        pairs.append((first, second))
    return tuple(pairs)


def apply_reproduction_genetic_exchange(
    requests: BirthRequestPlan,
    *,
    schema: str,
    active_indices: np.ndarray,
    active_cells: np.ndarray,
    entity_ids: np.ndarray,
    subject_ids: np.ndarray,
    run_seed: int,
    grid_x: int,
    grid_y: int,
    periodic: bool,
) -> BirthRequestPlan:
    """Attach sparse two-parent overrides without changing accepted births.

    ``disabled`` returns the exact input object.  The enabled schema fails
    closed on preexisting parentage because producer precedence/merging is not
    part of the admitted contract.
    """

    if schema == REPRODUCTION_GENETIC_EXCHANGE_DISABLED_SCHEMA:
        return requests
    if schema != REPRODUCTION_GENETIC_EXCHANGE_LOCAL_RECIPROCAL_SCHEMA:
        raise ValueError(f"unsupported reproduction genetic exchange schema: {schema!r}")
    if not periodic:
        raise ValueError("local reciprocal reproduction genetic exchange requires periodic world geometry")
    if requests.genetic_parentage is not None:
        raise ValueError("enabled reproduction genetic exchange refuses preexisting genetic_parentage")

    parent_cells = _accepted_parent_cells(
        requests,
        active_indices=active_indices,
        active_cells=active_cells,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
        grid_x=grid_x,
        grid_y=grid_y,
    )
    if requests.size < 2:
        return requests
    pairs = _local_pair_ids(
        requests.parent_entity_ids,
        parent_cells,
        run_seed=run_seed,
        tick=requests.tick,
        grid_x=grid_x,
        grid_y=grid_y,
    )
    if not pairs:
        return requests

    ids = np.asarray(requests.parent_entity_ids, dtype=np.uint64)
    request_by_entity = {int(entity_id): i for i, entity_id in enumerate(ids.tolist())}
    request_rows: list[int] = []
    parent_a_rows: list[int] = []
    parent_b_rows: list[int] = []
    parent_a_entities: list[int] = []
    parent_b_entities: list[int] = []
    parent_a_subjects: list[int] = []
    parent_b_subjects: list[int] = []
    parents = np.asarray(requests.parent_indices, dtype=np.int32)
    subjects = np.asarray(requests.parent_subject_ids, dtype=np.uint64)

    for first, second in pairs:
        first_request = request_by_entity[first]
        second_request = request_by_entity[second]
        first_row = int(parents[first_request])
        second_row = int(parents[second_request])
        first_subject = int(subjects[first_request])
        second_subject = int(subjects[second_request])
        for birth_request_index in (first_request, second_request):
            request_rows.append(int(birth_request_index))
            parent_a_rows.append(first_row)
            parent_b_rows.append(second_row)
            parent_a_entities.append(first)
            parent_b_entities.append(second)
            parent_a_subjects.append(first_subject)
            parent_b_subjects.append(second_subject)

    parentage = canonical_genetic_parentage_plan(
        parent_a_indices=np.asarray(parent_a_rows, dtype=np.int32),
        parent_b_indices=np.asarray(parent_b_rows, dtype=np.int32),
        parent_a_entity_ids=np.asarray(parent_a_entities, dtype=np.uint64),
        parent_a_subject_ids=np.asarray(parent_a_subjects, dtype=np.uint64),
        parent_b_entity_ids=np.asarray(parent_b_entities, dtype=np.uint64),
        parent_b_subject_ids=np.asarray(parent_b_subjects, dtype=np.uint64),
        birth_request_indices=np.asarray(request_rows, dtype=np.int32),
    )
    return replace(requests, genetic_parentage=parentage)


__all__ = ["apply_reproduction_genetic_exchange"]
