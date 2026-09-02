"""Backend-neutral birth allocation and death-event planning.

Lifecycle planners read immutable array snapshots and return auditable plans.
They never mutate entity arrays, the free-slot pool, or the candidate-subject
graph; one later world-commit phase remains responsible for those writes.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from enum import IntFlag

import numpy as np

from .recombination import GeneticParentIdentity


# Historical source-review token: GENETIC_PARENTAGE_SCHEMA = "canonical-two-parent-genetic-parentage-v1"
GENETIC_PARENTAGE_SCHEMA = "canonical-sparse-two-parent-genetic-parentage-v2"
JOINT_REPRODUCTION_PARTICIPATION_SCHEMA = "local-reciprocal-joint-participation-v1"


class DeathCause(IntFlag):
    """Composable reasons recorded for one end-of-tick death."""

    NONE = 0
    ENERGY_DEPLETED = 1
    INTEGRITY_DEPLETED = 2
    MAX_AGE = 4


@dataclass(frozen=True)
class GeneticParentagePlan:
    """Optional sparse two-parent overrides for accepted birth-request rows.

    ``birth_request_indices=None`` is the dense compatibility form used by the
    v1 ABI: one genetic-parentage row must align with every birth request.  An
    explicit integer array activates the v2 sparse form and names exactly the
    request rows that receive two genetic parents; all complement rows retain
    ordinary single-parent heredity.
    """

    parent_a_indices: np.ndarray
    parent_b_indices: np.ndarray
    parent_a_entity_ids: np.ndarray
    parent_a_subject_ids: np.ndarray
    parent_b_entity_ids: np.ndarray
    parent_b_subject_ids: np.ndarray
    birth_request_indices: np.ndarray | None = None
    schema: str = GENETIC_PARENTAGE_SCHEMA

    @property
    def size(self) -> int:
        return int(np.asarray(self.parent_a_indices).size)


def genetic_parentage_request_indices(
    plan: GeneticParentagePlan, *, expected_birth_count: int | None = None
) -> np.ndarray:
    """Return canonical request rows covered by a two-parent sidecar.

    The absent index array deliberately preserves the v1 dense construction
    contract.  Sparse callers must provide explicit request indices so a short
    sidecar can never silently reinterpret itself as the first ``k`` births.
    """

    size = plan.size
    raw = plan.birth_request_indices
    if raw is None:
        if expected_birth_count is not None and size != int(expected_birth_count):
            # Keep the historical diagnostic token for frozen source reviews.
            raise ValueError("genetic parentage size must match birth requests")
        return np.arange(size, dtype=np.int32)
    values = np.asarray(raw)
    if values.ndim != 1 or not np.issubdtype(values.dtype, np.integer):
        raise ValueError("genetic parentage request indices must be a one-dimensional integer array")
    if values.size != size:
        raise ValueError("genetic parentage request indices must align with parentage rows")
    indices = values.astype(np.int32, copy=False)
    if indices.size and (
        np.any(indices < 0)
        or np.any(indices[1:] <= indices[:-1])
    ):
        raise ValueError("genetic parentage request indices must be unique and canonical ascending")
    if expected_birth_count is not None and indices.size and np.any(
        indices >= int(expected_birth_count)
    ):
        raise ValueError("genetic parentage request index is outside the birth-request batch")
    return indices


def canonical_genetic_parentage_plan(
    *,
    parent_a_indices: np.ndarray,
    parent_b_indices: np.ndarray,
    parent_a_entity_ids: np.ndarray,
    parent_a_subject_ids: np.ndarray,
    parent_b_entity_ids: np.ndarray,
    parent_b_subject_ids: np.ndarray,
    birth_request_indices: np.ndarray | None = None,
) -> GeneticParentagePlan:
    arrays = [
        np.asarray(parent_a_indices), np.asarray(parent_b_indices),
        np.asarray(parent_a_entity_ids), np.asarray(parent_a_subject_ids),
        np.asarray(parent_b_entity_ids), np.asarray(parent_b_subject_ids),
    ]
    if any(value.ndim != 1 for value in arrays) or len({value.size for value in arrays}) != 1:
        raise ValueError("genetic parentage arrays must be aligned one-dimensional arrays")
    if any(not np.issubdtype(value.dtype, np.integer) for value in arrays):
        raise ValueError("genetic parentage arrays must use integer dtypes")
    size = int(arrays[0].size)
    a_rows = arrays[0].astype(np.int32, copy=True)
    b_rows = arrays[1].astype(np.int32, copy=True)
    a_e = arrays[2].astype(np.uint64, copy=True)
    a_s = arrays[3].astype(np.uint64, copy=True)
    b_e = arrays[4].astype(np.uint64, copy=True)
    b_s = arrays[5].astype(np.uint64, copy=True)
    request_rows: np.ndarray | None
    if birth_request_indices is None:
        request_rows = None
    else:
        raw_request_rows = np.asarray(birth_request_indices)
        if (
            raw_request_rows.ndim != 1
            or raw_request_rows.size != size
            or not np.issubdtype(raw_request_rows.dtype, np.integer)
        ):
            raise ValueError("genetic parentage request indices must align as an integer array")
        request_rows = raw_request_rows.astype(np.int32, copy=True)
    for index in range(size):
        first = GeneticParentIdentity(int(a_e[index]), int(a_s[index]))
        second = GeneticParentIdentity(int(b_e[index]), int(b_s[index]))
        if first == second:
            raise ValueError("two-parent genetic parentage requires distinct stable identities")
        if first > second:
            a_rows[index], b_rows[index] = b_rows[index], a_rows[index]
            a_e[index], b_e[index] = b_e[index], a_e[index]
            a_s[index], b_s[index] = b_s[index], a_s[index]
    if request_rows is not None and size:
        order = np.argsort(request_rows, kind="stable")
        request_rows = request_rows[order]
        a_rows, b_rows = a_rows[order], b_rows[order]
        a_e, a_s = a_e[order], a_s[order]
        b_e, b_s = b_e[order], b_s[order]
    plan = GeneticParentagePlan(
        parent_a_indices=a_rows, parent_b_indices=b_rows,
        parent_a_entity_ids=a_e, parent_a_subject_ids=a_s,
        parent_b_entity_ids=b_e, parent_b_subject_ids=b_s,
        birth_request_indices=request_rows,
    )
    validate_genetic_parentage_plan(plan)
    return plan


def validate_genetic_parentage_plan(
    plan: GeneticParentagePlan,
    *,
    expected_birth_count: int | None = None,
    expected_size: int | None = None,
) -> None:
    """Validate dense-compatibility or sparse v2 two-parent parentage.

    ``expected_size`` remains as a compatibility alias for the former public
    validator keyword.  New callers should use ``expected_birth_count``.
    """

    if expected_size is not None:
        if expected_birth_count is not None and int(expected_birth_count) != int(expected_size):
            raise ValueError("conflicting genetic parentage expected birth counts")
        expected_birth_count = int(expected_size)
    if plan.schema != GENETIC_PARENTAGE_SCHEMA:
        raise ValueError("unsupported genetic parentage schema")
    arrays = tuple(
        np.asarray(value)
        for value in (
            plan.parent_a_indices, plan.parent_b_indices,
            plan.parent_a_entity_ids, plan.parent_a_subject_ids,
            plan.parent_b_entity_ids, plan.parent_b_subject_ids,
        )
    )
    if any(value.ndim != 1 for value in arrays) or len({value.size for value in arrays}) != 1:
        raise ValueError("genetic parentage arrays must be aligned one-dimensional arrays")
    if any(not np.issubdtype(value.dtype, np.integer) for value in arrays):
        raise ValueError("genetic parentage arrays must use integer dtypes")
    if arrays[0].size <= 0:
        raise ValueError("genetic parentage override must be non-empty; use None for no two-parent births")
    genetic_parentage_request_indices(plan, expected_birth_count=expected_birth_count)
    if arrays[0].size and (
        np.any(arrays[0] < 0) or np.any(arrays[1] < 0)
        or np.any(arrays[2] <= 0) or np.any(arrays[3] <= 0)
        or np.any(arrays[4] <= 0) or np.any(arrays[5] <= 0)
    ):
        raise ValueError("genetic parentage requires non-negative rows and positive stable IDs")
    for ae, ass, be, bs in zip(arrays[2].tolist(), arrays[3].tolist(), arrays[4].tolist(), arrays[5].tolist(), strict=True):
        first = GeneticParentIdentity(int(ae), int(ass))
        second = GeneticParentIdentity(int(be), int(bs))
        if first >= second:
            raise ValueError("genetic parentage must be distinct and canonical stable-ID ordered")


@dataclass(frozen=True)
class JointReproductionParticipationPlan:
    """Sparse acting-parent provenance for one-slot joint birth events.

    This is deliberately distinct from :class:`GeneticParentagePlan`: genetic
    ancestry alone never implies that both genetic parents issued REPRODUCE,
    paid a debit, or participated in capacity arbitration.
    """

    birth_request_indices: np.ndarray
    participant_a_source_rows: np.ndarray
    participant_b_source_rows: np.ndarray
    participant_a_indices: np.ndarray
    participant_b_indices: np.ndarray
    participant_a_entity_ids: np.ndarray
    participant_a_subject_ids: np.ndarray
    participant_b_entity_ids: np.ndarray
    participant_b_subject_ids: np.ndarray
    compatibility_carrier_entity_ids: np.ndarray
    schema: str = JOINT_REPRODUCTION_PARTICIPATION_SCHEMA

    @property
    def size(self) -> int:
        return int(np.asarray(self.birth_request_indices).size)


def joint_reproduction_birth_request_indices(
    plan: JointReproductionParticipationPlan, *, expected_birth_count: int | None = None
) -> np.ndarray:
    values = np.asarray(plan.birth_request_indices)
    if values.ndim != 1 or not np.issubdtype(values.dtype, np.integer):
        raise ValueError("joint reproduction birth request indices must be a one-dimensional integer array")
    indices = values.astype(np.int32, copy=False)
    if indices.size and (np.any(indices < 0) or np.any(indices[1:] <= indices[:-1])):
        raise ValueError("joint reproduction birth request indices must be unique and canonical ascending")
    if expected_birth_count is not None and indices.size and np.any(indices >= int(expected_birth_count)):
        raise ValueError("joint reproduction birth request index is outside the birth-request batch")
    return indices


def canonical_joint_reproduction_participation_plan(
    *,
    birth_request_indices: np.ndarray,
    participant_a_source_rows: np.ndarray,
    participant_b_source_rows: np.ndarray,
    participant_a_indices: np.ndarray,
    participant_b_indices: np.ndarray,
    participant_a_entity_ids: np.ndarray,
    participant_a_subject_ids: np.ndarray,
    participant_b_entity_ids: np.ndarray,
    participant_b_subject_ids: np.ndarray,
    compatibility_carrier_entity_ids: np.ndarray,
) -> JointReproductionParticipationPlan:
    raw = [
        np.asarray(birth_request_indices),
        np.asarray(participant_a_source_rows), np.asarray(participant_b_source_rows),
        np.asarray(participant_a_indices), np.asarray(participant_b_indices),
        np.asarray(participant_a_entity_ids), np.asarray(participant_a_subject_ids),
        np.asarray(participant_b_entity_ids), np.asarray(participant_b_subject_ids),
        np.asarray(compatibility_carrier_entity_ids),
    ]
    if any(value.ndim != 1 for value in raw) or len({value.size for value in raw}) != 1:
        raise ValueError("joint reproduction participation arrays must be aligned one-dimensional arrays")
    if any(not np.issubdtype(value.dtype, np.integer) for value in raw):
        raise ValueError("joint reproduction participation arrays must use integer dtypes")
    request = raw[0].astype(np.int32, copy=True)
    a_source = raw[1].astype(np.int32, copy=True)
    b_source = raw[2].astype(np.int32, copy=True)
    a_rows = raw[3].astype(np.int32, copy=True)
    b_rows = raw[4].astype(np.int32, copy=True)
    a_e = raw[5].astype(np.uint64, copy=True)
    a_s = raw[6].astype(np.uint64, copy=True)
    b_e = raw[7].astype(np.uint64, copy=True)
    b_s = raw[8].astype(np.uint64, copy=True)
    carrier = raw[9].astype(np.uint64, copy=True)
    for index in range(request.size):
        first = GeneticParentIdentity(int(a_e[index]), int(a_s[index]))
        second = GeneticParentIdentity(int(b_e[index]), int(b_s[index]))
        if first == second:
            raise ValueError("joint reproduction requires distinct acting-parent stable identities")
        if first > second:
            a_source[index], b_source[index] = b_source[index], a_source[index]
            a_rows[index], b_rows[index] = b_rows[index], a_rows[index]
            a_e[index], b_e[index] = b_e[index], a_e[index]
            a_s[index], b_s[index] = b_s[index], a_s[index]
    if request.size:
        order = np.argsort(request, kind="stable")
        request = request[order]
        a_source, b_source = a_source[order], b_source[order]
        a_rows, b_rows = a_rows[order], b_rows[order]
        a_e, a_s = a_e[order], a_s[order]
        b_e, b_s = b_e[order], b_s[order]
        carrier = carrier[order]
    plan = JointReproductionParticipationPlan(
        birth_request_indices=request,
        participant_a_source_rows=a_source, participant_b_source_rows=b_source,
        participant_a_indices=a_rows, participant_b_indices=b_rows,
        participant_a_entity_ids=a_e, participant_a_subject_ids=a_s,
        participant_b_entity_ids=b_e, participant_b_subject_ids=b_s,
        compatibility_carrier_entity_ids=carrier,
    )
    validate_joint_reproduction_participation_plan(plan)
    return plan


def validate_joint_reproduction_participation_plan(
    plan: JointReproductionParticipationPlan, *, expected_birth_count: int | None = None
) -> None:
    if plan.schema != JOINT_REPRODUCTION_PARTICIPATION_SCHEMA:
        raise ValueError("unsupported joint reproduction participation schema")
    arrays = tuple(np.asarray(value) for value in (
        plan.birth_request_indices,
        plan.participant_a_source_rows, plan.participant_b_source_rows,
        plan.participant_a_indices, plan.participant_b_indices,
        plan.participant_a_entity_ids, plan.participant_a_subject_ids,
        plan.participant_b_entity_ids, plan.participant_b_subject_ids,
        plan.compatibility_carrier_entity_ids,
    ))
    if any(value.ndim != 1 for value in arrays) or len({value.size for value in arrays}) != 1:
        raise ValueError("joint reproduction participation arrays must be aligned one-dimensional arrays")
    if any(not np.issubdtype(value.dtype, np.integer) for value in arrays):
        raise ValueError("joint reproduction participation arrays must use integer dtypes")
    if arrays[0].size <= 0:
        raise ValueError("joint reproduction participation must be non-empty; use None for no joint births")
    request_indices = joint_reproduction_birth_request_indices(plan, expected_birth_count=expected_birth_count)
    if np.any(arrays[1] < 0) or np.any(arrays[2] < 0) or np.any(arrays[3] < 0) or np.any(arrays[4] < 0):
        raise ValueError("joint reproduction source/entity rows must be non-negative")
    if any(np.any(value <= 0) for value in arrays[5:]):
        raise ValueError("joint reproduction stable identities must be positive")
    seen_sources: set[int] = set()
    seen_entities: set[int] = set()
    for i, (ae, ass, be, bs, carrier) in enumerate(zip(
        arrays[5].tolist(), arrays[6].tolist(), arrays[7].tolist(), arrays[8].tolist(), arrays[9].tolist(), strict=True
    )):
        first = GeneticParentIdentity(int(ae), int(ass))
        second = GeneticParentIdentity(int(be), int(bs))
        if first >= second:
            raise ValueError("joint reproduction participants must be distinct and canonical stable-ID ordered")
        if int(carrier) not in {int(ae), int(be)}:
            raise ValueError("joint reproduction compatibility carrier must be one acting parent")
        for source in (int(arrays[1][i]), int(arrays[2][i])):
            if source in seen_sources:
                raise ValueError("joint reproduction acting source row may participate in at most one event")
            seen_sources.add(source)
        for entity in (int(ae), int(be)):
            if entity in seen_entities:
                raise ValueError("joint reproduction acting entity may participate in at most one event")
            seen_entities.add(entity)
    if request_indices.size != arrays[0].size:
        raise ValueError("joint reproduction request-index validation failed")


@dataclass(frozen=True)
class BirthRequestPlan:
    """Accepted reproduction intents before physical slots are reserved."""

    source_rows: np.ndarray
    parent_indices: np.ndarray
    parent_entity_ids: np.ndarray
    parent_subject_ids: np.ndarray
    tick: int
    genetic_parentage: GeneticParentagePlan | None = None
    joint_participation: JointReproductionParticipationPlan | None = None
    # Resolution provenance needed to distinguish and replay model versions.
    capacity_arbitration: str = "unspecified"
    capacity_candidate_count: int = 0
    capacity_available_slots: int = 0

    @property
    def size(self) -> int:
        return int(self.source_rows.size)


@dataclass(frozen=True)
class BirthAllocationPlan:
    """Birth requests paired with deterministic slots and stable entity IDs."""

    requests: BirthRequestPlan
    slots: np.ndarray
    offspring_entity_ids: np.ndarray
    free_pool_version: int

    @property
    def size(self) -> int:
        return int(self.slots.size)


@dataclass(frozen=True)
class DeathEventPlan:
    """Canonical end-of-tick deaths captured before any slot is reclaimed."""

    entity_indices: np.ndarray
    entity_ids: np.ndarray
    primary_subject_ids: np.ndarray
    cause_code: np.ndarray
    final_energy: np.ndarray
    final_integrity: np.ndarray
    tick: int

    @property
    def size(self) -> int:
        return int(self.entity_indices.size)


def empty_birth_request_plan(
    tick: int,
    *,
    capacity_arbitration: str = "unspecified",
    capacity_candidate_count: int = 0,
    capacity_available_slots: int = 0,
) -> BirthRequestPlan:
    return BirthRequestPlan(
        source_rows=np.empty(0, dtype=np.int32),
        parent_indices=np.empty(0, dtype=np.int32),
        parent_entity_ids=np.empty(0, dtype=np.uint64),
        parent_subject_ids=np.empty(0, dtype=np.uint64),
        tick=int(tick),
        capacity_arbitration=str(capacity_arbitration),
        capacity_candidate_count=int(capacity_candidate_count),
        capacity_available_slots=int(capacity_available_slots),
    )


def empty_birth_allocation_plan(tick: int, free_pool_version: int = 0) -> BirthAllocationPlan:
    return BirthAllocationPlan(
        requests=empty_birth_request_plan(tick),
        slots=np.empty(0, dtype=np.int32),
        offspring_entity_ids=np.empty(0, dtype=np.uint64),
        free_pool_version=int(free_pool_version),
    )


def empty_death_event_plan(tick: int) -> DeathEventPlan:
    return DeathEventPlan(
        entity_indices=np.empty(0, dtype=np.int32),
        entity_ids=np.empty(0, dtype=np.uint64),
        primary_subject_ids=np.empty(0, dtype=np.uint64),
        cause_code=np.empty(0, dtype=np.uint8),
        final_energy=np.empty(0, dtype=np.float32),
        final_integrity=np.empty(0, dtype=np.float32),
        tick=int(tick),
    )


def plan_birth_allocations(
    requests: BirthRequestPlan,
    free_slots: Sequence[int] | np.ndarray,
    next_entity_id: int,
    free_pool_version: int = 0,
) -> BirthAllocationPlan:
    """Pair accepted requests with a versioned LIFO slot-pool view.

    Only the suffix needed by this allocation is copied.  This keeps planning
    proportional to the accepted birth count even when the CPU pool is a large
    Python list; device and distributed adapters can provide an integer array
    with the same read-only sequence contract.
    """
    if int(free_pool_version) < 0:
        raise ValueError("free-slot pool version must be non-negative")
    request_arrays = (
        requests.source_rows,
        requests.parent_indices,
        requests.parent_entity_ids,
        requests.parent_subject_ids,
    )
    request_values = tuple(np.asarray(value) for value in request_arrays)
    if any(value.ndim != 1 for value in request_values):
        raise ValueError("birth request arrays must be one-dimensional")
    if len({value.size for value in request_values}) != 1:
        raise ValueError("birth request arrays must have the same length")
    if any(not np.issubdtype(value.dtype, np.integer) for value in request_values):
        raise ValueError("birth request arrays must use integer dtypes")
    if int(requests.tick) < 0:
        raise ValueError("birth request tick must be non-negative")
    if requests.genetic_parentage is not None:
        validate_genetic_parentage_plan(requests.genetic_parentage, expected_birth_count=requests.size)
    if requests.joint_participation is not None:
        validate_joint_reproduction_participation_plan(
            requests.joint_participation, expected_birth_count=requests.size
        )
        if requests.genetic_parentage is None:
            raise ValueError("joint reproduction participation requires two-parent genetic parentage")
        joint_indices = joint_reproduction_birth_request_indices(
            requests.joint_participation, expected_birth_count=requests.size
        )
        genetic_indices = genetic_parentage_request_indices(
            requests.genetic_parentage, expected_birth_count=requests.size
        )
        if not np.array_equal(joint_indices, genetic_indices):
            raise ValueError("joint reproduction participation must align exactly with genetic parentage rows")
        joint = requests.joint_participation
        genetic = requests.genetic_parentage
        for joint_values, genetic_values in (
            (joint.participant_a_indices, genetic.parent_a_indices),
            (joint.participant_b_indices, genetic.parent_b_indices),
            (joint.participant_a_entity_ids, genetic.parent_a_entity_ids),
            (joint.participant_a_subject_ids, genetic.parent_a_subject_ids),
            (joint.participant_b_entity_ids, genetic.parent_b_entity_ids),
            (joint.participant_b_subject_ids, genetic.parent_b_subject_ids),
        ):
            if not np.array_equal(np.asarray(joint_values), np.asarray(genetic_values)):
                raise ValueError("joint reproduction participants must match genetic parentage exactly")
    if (
        int(requests.capacity_candidate_count) < 0
        or int(requests.capacity_available_slots) < 0
    ):
        raise ValueError("birth request capacity provenance must be non-negative")
    if requests.capacity_arbitration in {
        "stable-id-v1",
        "stateless-random-v1",
    } and (
        requests.size > int(requests.capacity_candidate_count)
        or requests.size > int(requests.capacity_available_slots)
    ):
        raise ValueError("birth request selection exceeds its capacity provenance")
    if requests.size and (
        np.any(request_values[0] < 0)
        or np.any(request_values[1] < 0)
        or np.any(request_values[2] <= 0)
        or np.any(request_values[3] <= 0)
    ):
        raise ValueError("birth requests require non-negative rows and positive stable IDs")
    if requests.size == 0:
        # Preserve resolution provenance even when capacity accepted nobody.
        # Replacing the request with a generic empty plan would erase the
        # configured rule and the number of rejected candidates precisely in
        # the fully saturated case where that audit matters most.
        return BirthAllocationPlan(
            requests=requests,
            slots=np.empty(0, dtype=np.int32),
            offspring_entity_ids=np.empty(0, dtype=np.uint64),
            free_pool_version=int(free_pool_version),
        )
    try:
        available_count = len(free_slots)
        selected = np.asarray(free_slots[-requests.size :])
    except (TypeError, ValueError) as exc:
        raise ValueError("free-slot pool must be a one-dimensional integer sequence") from exc
    if requests.size > available_count:
        raise ValueError("birth request plan exceeds the free-slot snapshot")
    if selected.ndim != 1 or not np.issubdtype(selected.dtype, np.integer):
        raise ValueError("free-slot pool must be a one-dimensional integer sequence")
    if np.any(selected < 0) or np.any(selected > np.iinfo(np.int32).max):
        raise ValueError("allocated free slots must fit the non-negative int32 range")
    first_id = int(next_entity_id)
    final_id = first_id + requests.size - 1
    if first_id <= 0 or final_id > np.iinfo(np.uint64).max:
        raise OverflowError("offspring entity IDs exceed the uint64 stable-ID range")

    # EntityState historically uses list.pop(), so the final pool element is
    # allocated first.  Encode that policy explicitly in the immutable plan;
    # alternative pool adapters only need to preserve this sequence contract.
    slots = selected[::-1].astype(np.int32, copy=True)
    if np.unique(slots).size != slots.size:
        raise ValueError("allocated free slots must be unique")
    offspring_ids = np.arange(first_id, first_id + requests.size, dtype=np.uint64)
    return BirthAllocationPlan(
        requests=requests,
        slots=slots,
        offspring_entity_ids=offspring_ids,
        free_pool_version=int(free_pool_version),
    )


def plan_death_events(
    *,
    active: np.ndarray,
    entity_ids: np.ndarray,
    primary_subject_ids: np.ndarray,
    energy: np.ndarray,
    integrity: np.ndarray,
    age: np.ndarray,
    max_age: int,
    tick: int,
) -> DeathEventPlan:
    """Build stable slot-ordered death events from an end-of-tick snapshot."""
    active_snapshot = np.asarray(active)
    if active_snapshot.ndim != 1 or not np.issubdtype(active_snapshot.dtype, np.integer):
        raise ValueError("active entity indices must be a one-dimensional integer array")
    active_values = active_snapshot.astype(np.int32, copy=False)
    snapshots = tuple(
        np.asarray(value)
        for value in (entity_ids, primary_subject_ids, energy, integrity, age)
    )
    if any(value.ndim != 1 for value in snapshots):
        raise ValueError("death lifecycle snapshots must be one-dimensional")
    if len({value.size for value in snapshots}) != 1:
        raise ValueError("death lifecycle snapshots must have the same capacity")
    if (
        not np.issubdtype(snapshots[0].dtype, np.integer)
        or not np.issubdtype(snapshots[1].dtype, np.integer)
        or not np.issubdtype(snapshots[2].dtype, np.number)
        or not np.issubdtype(snapshots[3].dtype, np.number)
        or not np.issubdtype(snapshots[4].dtype, np.integer)
    ):
        raise ValueError("death lifecycle snapshots use incompatible dtypes")
    if int(tick) < 0:
        raise ValueError("death event tick must be non-negative")
    if active_values.size == 0:
        return empty_death_event_plan(tick)
    capacity = snapshots[0].size
    if np.any(active_values < 0) or np.any(active_values >= capacity):
        raise ValueError("active entity index is outside the lifecycle snapshot")
    if np.any(active_values[1:] <= active_values[:-1]):
        raise ValueError("active entity indices must be unique and slot ordered")
    if np.any(snapshots[0][active_values] <= 0) or np.any(
        snapshots[1][active_values] <= 0
    ):
        raise ValueError("active death snapshots require positive stable IDs")
    if max_age <= 0:
        raise ValueError("max_age must be positive")

    energy_dead = snapshots[2][active_values] <= 0.0
    integrity_dead = snapshots[3][active_values] <= 0.0
    age_dead = snapshots[4][active_values] >= max_age
    dead_mask = energy_dead | integrity_dead | age_dead
    if not np.any(dead_mask):
        return empty_death_event_plan(tick)
    indices = active_values[dead_mask]
    cause = (
        energy_dead[dead_mask].astype(np.uint8) * int(DeathCause.ENERGY_DEPLETED)
        | integrity_dead[dead_mask].astype(np.uint8) * int(DeathCause.INTEGRITY_DEPLETED)
        | age_dead[dead_mask].astype(np.uint8) * int(DeathCause.MAX_AGE)
    ).astype(np.uint8)
    return DeathEventPlan(
        entity_indices=indices.astype(np.int32, copy=False),
        entity_ids=np.asarray(snapshots[0], dtype=np.uint64)[indices].copy(),
        primary_subject_ids=np.asarray(snapshots[1], dtype=np.uint64)[indices].copy(),
        cause_code=cause,
        final_energy=np.asarray(snapshots[2], dtype=np.float32)[indices].copy(),
        final_integrity=np.asarray(snapshots[3], dtype=np.float32)[indices].copy(),
        tick=int(tick),
    )


__all__ = [
    "BirthAllocationPlan",
    "BirthRequestPlan",
    "JointReproductionParticipationPlan",
    "JOINT_REPRODUCTION_PARTICIPATION_SCHEMA",
    "canonical_joint_reproduction_participation_plan",
    "joint_reproduction_birth_request_indices",
    "validate_joint_reproduction_participation_plan",
    "validate_genetic_parentage_plan",
    "genetic_parentage_request_indices",
    "canonical_genetic_parentage_plan",
    "GeneticParentagePlan",
    "GENETIC_PARENTAGE_SCHEMA",
    "DeathCause",
    "DeathEventPlan",
    "empty_birth_allocation_plan",
    "empty_birth_request_plan",
    "empty_death_event_plan",
    "plan_birth_allocations",
    "plan_death_events",
]
