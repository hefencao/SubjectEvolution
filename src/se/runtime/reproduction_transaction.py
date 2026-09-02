"""Default-off one-slot local reciprocal reproduction transaction owner.

The joint schema operates after ordinary reproduction resource/fertility
eligibility but before population-capacity truncation.  It pairs only final
REPRODUCE candidates, folds each pair into one birth event, and keeps acting
participation separate from genetic ancestry and the legacy physical carrier.
"""
from __future__ import annotations

import hashlib
from typing import Any

import numpy as np

from se.cfg import REPRODUCTION_TRANSACTION_LOCAL_RECIPROCAL_JOINT_SCHEMA
from se.evolution.lifecycle import (
    BirthAllocationPlan,
    BirthRequestPlan,
    canonical_genetic_parentage_plan,
    canonical_joint_reproduction_participation_plan,
    joint_reproduction_birth_request_indices,
    validate_joint_reproduction_participation_plan,
)
from se.intents import FailureReason
from .reproduction import offspring_energy_endowment, reproduction_energy_cost
from .reproduction_pairing import _local_pair_ids


def _compatibility_carrier_entity_id(
    run_seed: int, tick: int, entity_a: int, entity_b: int
) -> int:
    lo, hi = sorted((int(entity_a), int(entity_b)))
    digest = hashlib.sha256(
        f"{REPRODUCTION_TRANSACTION_LOCAL_RECIPROCAL_JOINT_SCHEMA}:carrier:{int(run_seed)}:{int(tick)}:{lo}:{hi}".encode()
    ).digest()
    return lo if (digest[0] & 1) == 0 else hi


def _candidate_cells(snapshot: Any, parent_rows: np.ndarray) -> np.ndarray:
    active = np.asarray(snapshot.active)
    cells = np.asarray(snapshot.cells)
    parents = np.asarray(parent_rows)
    if active.ndim != 1 or cells.ndim != 1 or active.size != cells.size:
        raise ValueError("joint reproduction active cell snapshot must be aligned one-dimensional arrays")
    if parents.ndim != 1 or not np.issubdtype(parents.dtype, np.integer):
        raise ValueError("joint reproduction candidate parent rows must be a one-dimensional integer array")
    if active.size and (np.any(active < 0) or np.unique(active).size != active.size):
        raise ValueError("joint reproduction active rows must be unique and non-negative")
    cell_by_row = {int(row): int(cell) for row, cell in zip(active.tolist(), cells.tolist(), strict=True)}
    out = np.empty(parents.size, dtype=np.int32)
    for index, parent in enumerate(parents.tolist()):
        cell = cell_by_row.get(int(parent))
        if cell is None:
            raise ValueError("joint reproduction candidate is missing from active cell snapshot")
        out[index] = np.int32(cell)
    return out


def plan_joint_reproduction_birth_requests(
    snapshot: Any,
    intents: Any,
    ordered_candidate_rows: np.ndarray,
    resolutions: Any,
    *,
    cfg: Any,
) -> BirthRequestPlan:
    """Fold local candidate pairs into one-slot events and apply capacity.

    ``ordered_candidate_rows`` must already be in the production ordinary
    capacity-priority order.  Event priority is the earlier participant's
    ordinary rank, equivalent to deleting each pair's later duplicate before
    truncating to the number of free child slots.
    """
    candidates = np.asarray(ordered_candidate_rows)
    if candidates.ndim != 1 or not np.issubdtype(candidates.dtype, np.integer):
        raise ValueError("joint reproduction candidates must be a one-dimensional integer array")
    candidates = candidates.astype(np.int32, copy=False)
    if cfg.entities.reproduction_transaction_schema != REPRODUCTION_TRANSACTION_LOCAL_RECIPROCAL_JOINT_SCHEMA:
        raise ValueError("joint reproduction planner requires enabled joint transaction schema")
    if not cfg.world.periodic:
        raise ValueError("joint reproduction requires periodic world geometry")
    if candidates.size == 0:
        return BirthRequestPlan(
            source_rows=np.empty(0, dtype=np.int32),
            parent_indices=np.empty(0, dtype=np.int32),
            parent_entity_ids=np.empty(0, dtype=np.uint64),
            parent_subject_ids=np.empty(0, dtype=np.uint64),
            tick=int(intents.submit_tick),
            capacity_arbitration=cfg.entities.reproduction_capacity_arbitration,
            capacity_candidate_count=0,
            capacity_available_slots=int(snapshot.free_slot_count),
        )

    carrier_rows = np.asarray(intents.carrier_index, dtype=np.int32)
    carrier_ids = np.asarray(intents.carrier_id, dtype=np.uint64)
    world_entity_ids = np.asarray(snapshot.entity_id, dtype=np.uint64)
    world_subject_ids = np.asarray(snapshot.primary_subject_id, dtype=np.uint64)
    parents = carrier_rows[candidates]
    ids = carrier_ids[candidates]
    if np.unique(ids).size != ids.size or np.unique(parents).size != parents.size:
        raise ValueError("joint reproduction capacity candidates require unique acting identities")
    if np.any(ids == 0) or not np.array_equal(world_entity_ids[parents], ids):
        raise ValueError("joint reproduction candidate entity identity is stale")
    subjects = world_subject_ids[parents].astype(np.uint64, copy=True)
    if np.any(subjects == 0):
        raise ValueError("joint reproduction candidates require positive subject identities")
    cells = _candidate_cells(snapshot, parents)
    pairs = _local_pair_ids(
        ids,
        cells,
        run_seed=int(cfg.run.seed),
        tick=int(intents.submit_tick),
        grid_x=int(cfg.world.grid_x),
        grid_y=int(cfg.world.grid_y),
        namespace=REPRODUCTION_TRANSACTION_LOCAL_RECIPROCAL_JOINT_SCHEMA,
    )
    pairmate: dict[int, int] = {}
    for first, second in pairs:
        pairmate[int(first)] = int(second)
        pairmate[int(second)] = int(first)

    rank_by_entity = {int(entity_id): rank for rank, entity_id in enumerate(ids.tolist())}
    candidate_by_entity = {int(entity_id): int(candidates[rank]) for rank, entity_id in enumerate(ids.tolist())}
    parent_by_entity = {int(entity_id): int(parents[rank]) for rank, entity_id in enumerate(ids.tolist())}
    subject_by_entity = {int(entity_id): int(subjects[rank]) for rank, entity_id in enumerate(ids.tolist())}

    events: list[tuple[int, tuple[int, ...], int]] = []
    emitted: set[int] = set()
    for rank, entity_id_raw in enumerate(ids.tolist()):
        entity_id = int(entity_id_raw)
        if entity_id in emitted:
            continue
        mate = pairmate.get(entity_id)
        if mate is None:
            events.append((rank, (entity_id,), entity_id))
            emitted.add(entity_id)
            continue
        first, second = sorted((entity_id, mate))
        earlier = entity_id if rank_by_entity[entity_id] < rank_by_entity[mate] else mate
        if entity_id != earlier:
            continue
        carrier = _compatibility_carrier_entity_id(
            int(cfg.run.seed), int(intents.submit_tick), first, second
        )
        events.append((rank, (first, second), carrier))
        emitted.update((first, second))

    free_slots = int(snapshot.free_slot_count)
    if free_slots < 0:
        raise ValueError("joint reproduction free-slot count must be non-negative")
    accepted_events = events[:free_slots]
    accepted_entities = {entity for _, members, _ in accepted_events for entity in members}
    rejected_rows = np.asarray(
        [candidate_by_entity[int(entity_id)] for entity_id in ids.tolist() if int(entity_id) not in accepted_entities],
        dtype=np.int32,
    )
    if rejected_rows.size:
        resolutions.success[rejected_rows] = False
        resolutions.failure_reason[rejected_rows] = FailureReason.INSUFFICIENT_CAPACITY

    request_source_rows: list[int] = []
    request_parent_rows: list[int] = []
    request_parent_entities: list[int] = []
    request_parent_subjects: list[int] = []
    joint_request_indices: list[int] = []
    joint_a_sources: list[int] = []
    joint_b_sources: list[int] = []
    joint_a_rows: list[int] = []
    joint_b_rows: list[int] = []
    joint_a_entities: list[int] = []
    joint_b_entities: list[int] = []
    joint_a_subjects: list[int] = []
    joint_b_subjects: list[int] = []
    joint_carriers: list[int] = []

    for request_index, (_, members, carrier_entity) in enumerate(accepted_events):
        carrier_source = candidate_by_entity[carrier_entity]
        carrier_parent = parent_by_entity[carrier_entity]
        request_source_rows.append(carrier_source)
        request_parent_rows.append(carrier_parent)
        request_parent_entities.append(carrier_entity)
        request_parent_subjects.append(subject_by_entity[carrier_entity])
        if len(members) == 1:
            resolutions.energy_cost[carrier_source] = np.float32(
                np.asarray(reproduction_energy_cost(snapshot.genotype[[carrier_parent]], cfg), dtype=np.float32)[0]
            )
            continue
        first, second = members
        a_source = candidate_by_entity[first]
        b_source = candidate_by_entity[second]
        a_parent = parent_by_entity[first]
        b_parent = parent_by_entity[second]
        costs = np.asarray(
            reproduction_energy_cost(snapshot.genotype[[a_parent, b_parent]], cfg), dtype=np.float32
        )
        resolutions.energy_cost[a_source] = np.float32(0.5 * float(costs[0]))
        resolutions.energy_cost[b_source] = np.float32(0.5 * float(costs[1]))
        joint_request_indices.append(request_index)
        joint_a_sources.append(a_source)
        joint_b_sources.append(b_source)
        joint_a_rows.append(a_parent)
        joint_b_rows.append(b_parent)
        joint_a_entities.append(first)
        joint_b_entities.append(second)
        joint_a_subjects.append(subject_by_entity[first])
        joint_b_subjects.append(subject_by_entity[second])
        joint_carriers.append(carrier_entity)

    joint = None
    parentage = None
    if joint_request_indices:
        joint = canonical_joint_reproduction_participation_plan(
            birth_request_indices=np.asarray(joint_request_indices, dtype=np.int32),
            participant_a_source_rows=np.asarray(joint_a_sources, dtype=np.int32),
            participant_b_source_rows=np.asarray(joint_b_sources, dtype=np.int32),
            participant_a_indices=np.asarray(joint_a_rows, dtype=np.int32),
            participant_b_indices=np.asarray(joint_b_rows, dtype=np.int32),
            participant_a_entity_ids=np.asarray(joint_a_entities, dtype=np.uint64),
            participant_a_subject_ids=np.asarray(joint_a_subjects, dtype=np.uint64),
            participant_b_entity_ids=np.asarray(joint_b_entities, dtype=np.uint64),
            participant_b_subject_ids=np.asarray(joint_b_subjects, dtype=np.uint64),
            compatibility_carrier_entity_ids=np.asarray(joint_carriers, dtype=np.uint64),
        )
        parentage = canonical_genetic_parentage_plan(
            parent_a_indices=np.asarray(joint_a_rows, dtype=np.int32),
            parent_b_indices=np.asarray(joint_b_rows, dtype=np.int32),
            parent_a_entity_ids=np.asarray(joint_a_entities, dtype=np.uint64),
            parent_a_subject_ids=np.asarray(joint_a_subjects, dtype=np.uint64),
            parent_b_entity_ids=np.asarray(joint_b_entities, dtype=np.uint64),
            parent_b_subject_ids=np.asarray(joint_b_subjects, dtype=np.uint64),
            birth_request_indices=np.asarray(joint_request_indices, dtype=np.int32),
        )

    return BirthRequestPlan(
        source_rows=np.asarray(request_source_rows, dtype=np.int32),
        parent_indices=np.asarray(request_parent_rows, dtype=np.int32),
        parent_entity_ids=np.asarray(request_parent_entities, dtype=np.uint64),
        parent_subject_ids=np.asarray(request_parent_subjects, dtype=np.uint64),
        tick=int(intents.submit_tick),
        genetic_parentage=parentage,
        joint_participation=joint,
        capacity_arbitration=cfg.entities.reproduction_capacity_arbitration,
        capacity_candidate_count=len(events),
        capacity_available_slots=free_slots,
    )


def validate_joint_participant_state(
    entities: Any, joint_participation: Any, *, expected_birth_count: int
) -> None:
    """Validate acting-parent rows/identities against current living state."""
    validate_joint_reproduction_participation_plan(
        joint_participation, expected_birth_count=int(expected_birth_count)
    )
    a = np.asarray(joint_participation.participant_a_indices, dtype=np.int32)
    b = np.asarray(joint_participation.participant_b_indices, dtype=np.int32)
    capacity = int(np.asarray(entities.alive).size)
    if (
        np.any(a < 0) or np.any(a >= capacity) or np.any(b < 0) or np.any(b >= capacity)
        or not np.all(entities.alive[a]) or not np.all(entities.alive[b])
    ):
        raise ValueError("joint reproduction participants do not match current entity occupancy")
    for rows, entity_ids, subject_ids, label in (
        (a, joint_participation.participant_a_entity_ids, joint_participation.participant_a_subject_ids, "A"),
        (b, joint_participation.participant_b_entity_ids, joint_participation.participant_b_subject_ids, "B"),
    ):
        if not np.array_equal(entities.entity_id[rows], np.asarray(entity_ids, dtype=np.uint64)):
            raise ValueError(f"joint reproduction participant {label} entity IDs are stale")
        if not np.array_equal(entities.primary_subject_id[rows], np.asarray(subject_ids, dtype=np.uint64)):
            raise ValueError(f"joint reproduction participant {label} subject IDs are stale")


def joint_offspring_endowment(
    genotype: np.ndarray,
    birth_request_count: int,
    joint_participation: Any,
    cfg: Any,
    *,
    neutralized: bool,
) -> tuple[np.ndarray, np.ndarray]:
    """Return sparse joint request indices and their weighted child endowment."""
    if joint_participation is None:
        return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float32)
    validate_joint_reproduction_participation_plan(
        joint_participation, expected_birth_count=int(birth_request_count)
    )
    indices = joint_reproduction_birth_request_indices(
        joint_participation, expected_birth_count=int(birth_request_count)
    )
    a = np.asarray(joint_participation.participant_a_indices, dtype=np.int32)
    b = np.asarray(joint_participation.participant_b_indices, dtype=np.int32)
    a_endowment = np.asarray(
        offspring_energy_endowment(genotype[a], cfg, neutralized=neutralized), dtype=np.float32
    )
    b_endowment = np.asarray(
        offspring_energy_endowment(genotype[b], cfg, neutralized=neutralized), dtype=np.float32
    )
    return indices, (0.5 * a_endowment + 0.5 * b_endowment).astype(np.float32)


def settle_reproduction_parent_debits(
    entities: Any,
    allocation: BirthAllocationPlan,
    accepted_physical_parents: np.ndarray,
    cfg: Any,
) -> None:
    """Apply ordinary singleton or contribution-weighted joint parent debits."""
    requests = allocation.requests
    parents = np.asarray(accepted_physical_parents, dtype=np.int32)
    if parents.size != allocation.size:
        raise ValueError("accepted physical parents must align with committed births")
    joint = requests.joint_participation
    if joint is None:
        if parents.size:
            entities.energy[parents] -= np.asarray(
                reproduction_energy_cost(entities.genotype[parents], cfg), dtype=np.float32
            )
            entities.fertility[parents] -= np.float32(0.5)
        return

    validate_joint_reproduction_participation_plan(joint, expected_birth_count=allocation.size)
    joint_indices = joint_reproduction_birth_request_indices(joint, expected_birth_count=allocation.size)
    joint_mask = np.zeros(allocation.size, dtype=bool)
    joint_mask[joint_indices] = True
    singleton_parents = parents[~joint_mask]
    a = np.asarray(joint.participant_a_indices, dtype=np.int32)
    b = np.asarray(joint.participant_b_indices, dtype=np.int32)
    capacity = entities.alive.size
    if (
        np.any(a < 0) or np.any(a >= capacity) or np.any(b < 0) or np.any(b >= capacity)
        or not np.all(entities.alive[a]) or not np.all(entities.alive[b])
    ):
        raise ValueError("joint reproduction participants are stale before debit settlement")
    if not np.array_equal(entities.entity_id[a], joint.participant_a_entity_ids):
        raise ValueError("joint reproduction participant A entity IDs are stale")
    if not np.array_equal(entities.primary_subject_id[a], joint.participant_a_subject_ids):
        raise ValueError("joint reproduction participant A subject IDs are stale")
    if not np.array_equal(entities.entity_id[b], joint.participant_b_entity_ids):
        raise ValueError("joint reproduction participant B entity IDs are stale")
    if not np.array_equal(entities.primary_subject_id[b], joint.participant_b_subject_ids):
        raise ValueError("joint reproduction participant B subject IDs are stale")
    participant_rows = np.concatenate((singleton_parents, a, b))
    if np.unique(participant_rows).size != participant_rows.size:
        raise ValueError("one acting parent cannot settle more than one reproduction event in the same tick")
    if singleton_parents.size:
        entities.energy[singleton_parents] -= np.asarray(
            reproduction_energy_cost(entities.genotype[singleton_parents], cfg), dtype=np.float32
        )
        entities.fertility[singleton_parents] -= np.float32(0.5)
    a_cost = np.asarray(reproduction_energy_cost(entities.genotype[a], cfg), dtype=np.float32)
    b_cost = np.asarray(reproduction_energy_cost(entities.genotype[b], cfg), dtype=np.float32)
    entities.energy[a] -= np.float32(0.5) * a_cost
    entities.energy[b] -= np.float32(0.5) * b_cost
    entities.fertility[a] -= np.float32(0.25)
    entities.fertility[b] -= np.float32(0.25)


__all__ = [
    "joint_offspring_endowment",
    "plan_joint_reproduction_birth_requests",
    "settle_reproduction_parent_debits",
    "validate_joint_participant_state",
]
