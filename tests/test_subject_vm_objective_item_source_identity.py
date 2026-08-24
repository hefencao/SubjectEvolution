from __future__ import annotations

from copy import deepcopy
from dataclasses import replace

import numpy as np
import pytest

from se.policy import Action
from se.subject_vm import (
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_INTERMEDIATE_THOUGHT_EVENT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL,
    SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_INTERNAL,
    SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_NONE,
    SubjectVMCognitiveMicrostepConfig,
    SubjectVMEntityRelationWorkingSetOwner,
    SubjectVMObjectiveEventBatch,
    SubjectVMRuntime,
    SubjectVMThoughtEventAccounting,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtTokenBatch,
    validate_subject_vm_config,
)
from se.subject_vm.runtime import SubjectVMPendingActivationMetadata
from tests.test_subject_vm_candidate_result_persistence import _integration_config


WORLD_ALIVE = np.asarray([True, True, True, False], dtype=bool)
WORLD_ENTITY_IDS = np.asarray([101, 201, 301, 0], dtype=np.uint64)
WORLD_SUBJECT_IDS = np.asarray([1101, 1201, 1301, 0], dtype=np.uint64)


def _args(count: int) -> tuple[np.ndarray, np.ndarray]:
    coordinates = np.full(
        (count, SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH), -1, dtype=np.int16
    )
    return coordinates, np.zeros_like(coordinates, dtype=np.float32)


def _owner(*, capacity: int = 4, retention: int = 4) -> SubjectVMEntityRelationWorkingSetOwner:
    owner = SubjectVMEntityRelationWorkingSetOwner(
        entity_capacity=3,
        relation_capacity=1,
        retention_ticks=retention,
        row_capacity=4,
        objective_item_capacity=capacity,
    )
    rows = np.asarray([0], dtype=np.int32)
    owner.initialize_rows(rows, WORLD_ENTITY_IDS[:1], WORLD_SUBJECT_IDS[:1])
    _refresh_owner(owner, rows)
    return owner


def _refresh_owner(
    owner: SubjectVMEntityRelationWorkingSetOwner,
    rows: np.ndarray,
    *,
    alive: np.ndarray = WORLD_ALIVE,
    entity_ids: np.ndarray = WORLD_ENTITY_IDS,
    subject_ids: np.ndarray = WORLD_SUBJECT_IDS,
    tick: int = 1,
) -> None:
    normalized = np.asarray(rows, dtype=np.int32)
    owner.refresh_observations(
        rows=normalized,
        owner_entity_ids=entity_ids[normalized],
        owner_subject_ids=subject_ids[normalized],
        owner_energy_ratio=np.full(normalized.size, 0.2, dtype=np.float32),
        observed_entity_ids=np.zeros((normalized.size, 1), dtype=np.uint64),
        observed_energy_ratio=np.zeros((normalized.size, 1), dtype=np.float32),
        observed_mask=np.zeros((normalized.size, 1), dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=tick,
    )


def _emit_item(
    owner: SubjectVMEntityRelationWorkingSetOwner,
    *,
    row: int = 0,
    item_id: int = 0,
    target_entity_id: int = 0,
    target_subject_id: int = 0,
    tick: int = 1,
    ordinal: int = 1,
) -> int:
    rows = np.asarray([row], dtype=np.int32)
    coordinates, values = _args(1)
    assigned = owner.record_objective_items(
        rows=rows,
        item_ids=np.asarray([item_id], dtype=np.uint64),
        parent_item_ids=np.zeros(1, dtype=np.uint64),
        item_kinds=np.zeros(1, dtype=np.int16),
        target_entity_ids=np.asarray([target_entity_id], dtype=np.uint64),
        target_subject_ids=np.asarray([target_subject_id], dtype=np.uint64),
        present=np.ones(1, dtype=bool),
        feasible=np.zeros(1, dtype=bool),
        residuals=np.zeros(1, dtype=np.float32),
        action_ids=np.full(1, -1, dtype=np.int16),
        argument_coordinates=coordinates,
        argument_values=values,
        cognition_ordinals=np.asarray([ordinal], dtype=np.int32),
        alive=WORLD_ALIVE,
        world_entity_ids=WORLD_ENTITY_IDS,
        world_subject_ids=WORLD_SUBJECT_IDS,
        tick=tick,
    )
    return int(assigned[0])


def _runtime_config(*, persist_internal: bool = False):
    base = _integration_config(candidate_results=False)
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
        objective_item_capacity=4,
    )
    microstep = replace(
        base.thought_event.recall.cognitive_microstep,
        intermediate_thought_event_schema=(
            SUBJECT_VM_INTERMEDIATE_THOUGHT_EVENT_SCHEMA
            if persist_internal
            else base.thought_event.recall.cognitive_microstep.intermediate_thought_event_schema
        ),
        persist_intermediate_thought_events=persist_internal,
    )
    cfg = replace(
        base,
        activation=activation,
        thought_event=replace(
            base.thought_event,
            recall=replace(base.thought_event.recall, cognitive_microstep=microstep),
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _runtime(*, rows: tuple[int, ...] = (0,), persist_internal: bool = False) -> SubjectVMRuntime:
    active_rows = np.asarray(rows, dtype=np.int32)
    alive = np.zeros(4, dtype=bool)
    alive[active_rows] = True
    entity_ids = np.zeros(4, dtype=np.uint64)
    subject_ids = np.zeros(4, dtype=np.uint64)
    entity_ids[:3] = WORLD_ENTITY_IDS[:3]
    subject_ids[:3] = WORLD_SUBJECT_IDS[:3]
    runtime = SubjectVMRuntime.initialize(
        _runtime_config(persist_internal=persist_internal),
        entity_capacity=4,
        active_rows=active_rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    owner = runtime.entity_relation_working_set_owner
    assert owner is not None
    _refresh_owner(
        owner,
        active_rows,
        alive=alive,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    return runtime


def _runtime_item(runtime: SubjectVMRuntime, *, row: int = 0, tick: int = 1) -> int:
    owner = runtime.entity_relation_working_set_owner
    storage = runtime.storage
    assert owner is not None and storage is not None
    rows = np.asarray([row], dtype=np.int32)
    coordinates, values = _args(1)
    alive = storage.occupied.copy()
    return int(
        runtime.record_objective_items(
            rows=rows,
            item_ids=np.zeros(1, dtype=np.uint64),
            parent_item_ids=np.zeros(1, dtype=np.uint64),
            item_kinds=np.zeros(1, dtype=np.int16),
            target_entity_ids=np.zeros(1, dtype=np.uint64),
            target_subject_ids=np.zeros(1, dtype=np.uint64),
            present=np.ones(1, dtype=bool),
            feasible=np.zeros(1, dtype=bool),
            residuals=np.zeros(1, dtype=np.float32),
            action_ids=np.full(1, -1, dtype=np.int16),
            argument_coordinates=coordinates,
            argument_values=values,
            cognition_ordinals=np.ones(1, dtype=np.int32),
            alive=alive,
            world_entity_ids=storage.owner_entity_id.copy(),
            world_subject_ids=storage.owner_subject_id.copy(),
            tick=tick,
        )[0]
    )


def _metadata(
    runtime: SubjectVMRuntime,
    rows: np.ndarray,
    item_ids: np.ndarray,
    *,
    emitted: np.ndarray | None = None,
) -> SubjectVMPendingActivationMetadata:
    normalized = np.asarray(rows, dtype=np.int32)
    emitted_values = (
        np.ones(normalized.size, dtype=bool)
        if emitted is None
        else np.asarray(emitted, dtype=bool)
    )
    tokens = SubjectVMThoughtTokenBatch(
        tick=1,
        rows=normalized.copy(),
        emitted=emitted_values,
        tokens=np.zeros(
            (normalized.size, int(runtime.cfg.trace.token_width)), dtype=np.float32
        ),
        action_potentials=np.zeros(
            (normalized.size, len(Action)), dtype=np.float32
        ),
    )
    return SubjectVMPendingActivationMetadata(
        rows=normalized.copy(),
        objective_item_ids=np.asarray(item_ids, dtype=np.uint64).copy(),
        thought_tokens=tokens,
        address_keys=None,
        target_candidates=None,
        recall_selection=None,
        recall_parent_weights=None,
    )


def _objective_batch(
    runtime: SubjectVMRuntime, rows: np.ndarray, event_ids: np.ndarray, *, tick: int = 1
) -> SubjectVMObjectiveEventBatch:
    storage = runtime.storage
    assert storage is not None
    normalized = np.asarray(rows, dtype=np.int32)
    count = normalized.size
    return SubjectVMObjectiveEventBatch(
        tick=tick,
        rows=normalized.copy(),
        event_ids=np.asarray(event_ids, dtype=np.uint64).copy(),
        entity_ids=storage.owner_entity_id[normalized].copy(),
        subject_ids=storage.owner_subject_id[normalized].copy(),
        action_ids=np.full(count, int(Action.HARVEST), dtype=np.int16),
        target_subject_ids=np.zeros(count, dtype=np.uint64),
        success=np.zeros(count, dtype=bool),
        failure_reason=np.ones(count, dtype=np.uint8),
        sampled_probability=np.full(count, 0.25, dtype=np.float32),
        objective_delta=np.zeros((count, 12), dtype=np.float32),
        resolution_resource_delta=np.zeros((count, 4), dtype=np.float32),
        resolution_internal_resource_delta=np.zeros((count, 4), dtype=np.float32),
        resolution_energy_cost=np.zeros(count, dtype=np.float32),
    )


def _source_fields(
    owner: SubjectVMEntityRelationWorkingSetOwner, item_id: int, *, tick: int = 1
) -> tuple[int, int, int]:
    view = owner.view(np.asarray([0], dtype=np.int32), tick=tick).normalized()
    slot = int(np.flatnonzero(view.objective_item_identity[0] == np.uint64(item_id))[0])
    return (
        int(view.objective_item_source_event_ids[0, slot]),
        int(view.objective_item_source_event_ticks[0, slot]),
        int(view.objective_item_source_kinds[0, slot]),
    )


def test_owner_handle_binds_exact_source_without_neural_change() -> None:
    owner = _owner()
    item_id = _emit_item(owner)
    before = owner.view(np.asarray([0], dtype=np.int32), tick=1).normalized()
    neural_before = before.neural_objective_item_values().copy()
    full_before = before.neural_input_values().copy()

    bound = owner.bind_objective_item_sources(
        rows=np.asarray([0], dtype=np.int32),
        item_ids=np.asarray([item_id], dtype=np.uint64),
        event_ids=np.asarray([7001], dtype=np.uint64),
        event_ticks=np.asarray([1], dtype=np.int64),
        source_kinds=np.asarray([SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL], dtype=np.int8),
    )
    assert bound.tolist() == [True]
    assert _source_fields(owner, item_id) == (7001, 1, int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL))

    after = owner.view(np.asarray([0], dtype=np.int32), tick=1).normalized()
    np.testing.assert_array_equal(after.neural_objective_item_values(), neural_before)
    np.testing.assert_array_equal(after.neural_input_values(), full_before)
    assert after.neural_objective_item_values().shape == neural_before.shape


def test_internal_and_final_commits_bind_their_exact_lifecycle_kind() -> None:
    runtime = _runtime(persist_internal=True)
    owner = runtime.entity_relation_working_set_owner
    assert owner is not None
    item_internal = _runtime_item(runtime)
    rows = np.asarray([0], dtype=np.int32)
    internal_ids = runtime.commit_internal_thought_events(
        _metadata(runtime, rows, np.asarray([item_internal], dtype=np.uint64)),
        tick=1,
        cognition_ordinal=1,
    )
    assert int(internal_ids[0]) != 0
    assert _source_fields(owner, item_internal) == (
        int(internal_ids[0]),
        1,
        int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_INTERNAL),
    )

    item_final = _runtime_item(runtime)
    runtime.restore_pending_activation_metadata(
        _metadata(runtime, rows, np.asarray([item_final], dtype=np.uint64))
    )
    runtime.commit_objective_events(
        _objective_batch(runtime, rows, np.asarray([7002], dtype=np.uint64))
    )
    assert _source_fields(owner, item_final) == (
        7002,
        1,
        int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL),
    )


def test_silent_or_non_event_rows_remain_unbound() -> None:
    runtime = _runtime(rows=(0, 1))
    owner = runtime.entity_relation_working_set_owner
    assert owner is not None
    rows = np.asarray([0, 1], dtype=np.int32)
    item_ids = np.asarray([_runtime_item(runtime, row=0), _runtime_item(runtime, row=1)], dtype=np.uint64)
    runtime.restore_pending_activation_metadata(
        _metadata(runtime, rows, item_ids, emitted=np.asarray([True, False]))
    )
    runtime.commit_objective_events(
        _objective_batch(runtime, rows, np.asarray([7003, 7004], dtype=np.uint64))
    )
    view = owner.view(rows, tick=1).normalized()
    assert int(view.objective_item_source_event_ids[0, 0]) == 7003
    assert int(view.objective_item_source_event_ids[1, 0]) == 0
    assert int(view.objective_item_source_event_ticks[1, 0]) == -1
    assert int(view.objective_item_source_kinds[1, 0]) == int(
        SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_NONE
    )


@pytest.mark.parametrize("field", ["entity_id", "subject_id"])
def test_runtime_owner_identity_mismatch_fails_closed(field: str) -> None:
    runtime = _runtime()
    owner = runtime.entity_relation_working_set_owner
    arena = runtime.thought_event_arena
    storage = runtime.storage
    assert owner is not None and arena is not None and storage is not None
    item_id = _runtime_item(runtime)
    rows = np.asarray([0], dtype=np.int32)
    event_id = 7005 if field == "entity_id" else 7006
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=1,
            rows=rows,
            event_ids=np.asarray([event_id], dtype=np.uint64),
            entity_ids=storage.owner_entity_id[rows].copy(),
            subject_ids=storage.owner_subject_id[rows].copy(),
            emitted=np.ones(1, dtype=bool),
            tokens=np.zeros((1, arena.token_width), dtype=np.float32),
            parent_count=np.zeros(1, dtype=np.uint8),
            parent_event_ids=np.zeros((1, arena.max_parent_count), dtype=np.uint64),
            parent_weights=np.zeros((1, arena.max_parent_count), dtype=np.float32),
            cognition_ordinals=np.ones(1, dtype=np.uint8),
        ),
        owner_entity_ids=storage.owner_entity_id,
        owner_subject_ids=storage.owner_subject_id,
        accounting=SubjectVMThoughtEventAccounting(),
    )
    slot = arena.event_slot(0, event_id)
    assert slot is not None
    getattr(arena, field)[0, slot] = np.uint64(999999)
    bound = runtime._bind_committed_objective_item_sources(
        rows=rows,
        item_ids=np.asarray([item_id], dtype=np.uint64),
        event_ids=np.asarray([event_id], dtype=np.uint64),
        tick=1,
        source_kind=int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL),
    )
    assert bound.tolist() == [False]
    assert _source_fields(owner, item_id) == (0, -1, int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_NONE))


def test_row_tick_kind_and_event_item_mismatches_fail_closed() -> None:
    owner = _owner()
    item_id = _emit_item(owner)
    assert not owner.bind_objective_item_sources(
        rows=np.asarray([1], dtype=np.int32),
        item_ids=np.asarray([item_id], dtype=np.uint64),
        event_ids=np.asarray([7010], dtype=np.uint64),
        event_ticks=np.asarray([1], dtype=np.int64),
        source_kinds=np.asarray([SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL], dtype=np.int8),
    )[0]
    for event_id, tick, kind in (
        (7011, 0, SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL),
        (7012, 2, SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL),
        (7013, 1, np.int8(9)),
        (0, -1, SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_NONE),
    ):
        assert not owner.bind_objective_item_sources(
            rows=np.asarray([0], dtype=np.int32),
            item_ids=np.asarray([item_id], dtype=np.uint64),
            event_ids=np.asarray([event_id], dtype=np.uint64),
            event_ticks=np.asarray([tick], dtype=np.int64),
            source_kinds=np.asarray([kind], dtype=np.int8),
        )[0]
    assert _source_fields(owner, item_id) == (0, -1, int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_NONE))


def test_duplicate_or_ambiguous_event_and_item_identity_fails_closed() -> None:
    owner = _owner(capacity=3)
    first = _emit_item(owner, ordinal=1)
    second = _emit_item(owner, ordinal=2)
    assert owner.bind_objective_item_sources(
        rows=np.asarray([0], dtype=np.int32),
        item_ids=np.asarray([first], dtype=np.uint64),
        event_ids=np.asarray([7020], dtype=np.uint64),
        event_ticks=np.asarray([1], dtype=np.int64),
        source_kinds=np.asarray([SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_INTERNAL], dtype=np.int8),
    )[0]
    assert not owner.bind_objective_item_sources(
        rows=np.asarray([0], dtype=np.int32),
        item_ids=np.asarray([second], dtype=np.uint64),
        event_ids=np.asarray([7020], dtype=np.uint64),
        event_ticks=np.asarray([1], dtype=np.int64),
        source_kinds=np.asarray([SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL], dtype=np.int8),
    )[0]
    assert _source_fields(owner, second) == (0, -1, int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_NONE))

    owner.objective_item_identity[0, 1] = np.uint64(first)
    assert not owner.bind_objective_item_sources(
        rows=np.asarray([0], dtype=np.int32),
        item_ids=np.asarray([first], dtype=np.uint64),
        event_ids=np.asarray([7021], dtype=np.uint64),
        event_ticks=np.asarray([1], dtype=np.int64),
        source_kinds=np.asarray([SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL], dtype=np.int8),
    )[0]


def test_item_eviction_expiry_death_remap_and_row_compaction_clear_or_move_source() -> None:
    owner = _owner(capacity=1, retention=2)
    first = _emit_item(owner)
    owner.bind_objective_item_sources(
        rows=np.asarray([0], dtype=np.int32),
        item_ids=np.asarray([first], dtype=np.uint64),
        event_ids=np.asarray([7030], dtype=np.uint64),
        event_ticks=np.asarray([1], dtype=np.int64),
        source_kinds=np.asarray([SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL], dtype=np.int8),
    )
    _emit_item(owner, tick=2, ordinal=2)
    view = owner.view(np.asarray([0], dtype=np.int32), tick=2).normalized()
    assert np.all(view.objective_item_source_event_ids == 0)

    replacement = _emit_item(owner, tick=2, ordinal=3)
    owner.bind_objective_item_sources(
        rows=np.asarray([0], dtype=np.int32),
        item_ids=np.asarray([replacement], dtype=np.uint64),
        event_ids=np.asarray([7031], dtype=np.uint64),
        event_ticks=np.asarray([2], dtype=np.int64),
        source_kinds=np.asarray([SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL], dtype=np.int8),
    )
    _refresh_owner(owner, np.asarray([0], dtype=np.int32), tick=4)
    assert np.all(owner.view(np.asarray([0], dtype=np.int32), tick=4).objective_item_source_event_ids == 0)

    targeted = _owner(capacity=2)
    target_item = _emit_item(
        targeted, target_entity_id=201, target_subject_id=1201
    )
    targeted.bind_objective_item_sources(
        rows=np.asarray([0], dtype=np.int32),
        item_ids=np.asarray([target_item], dtype=np.uint64),
        event_ids=np.asarray([7032], dtype=np.uint64),
        event_ticks=np.asarray([1], dtype=np.int64),
        source_kinds=np.asarray([SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL], dtype=np.int8),
    )
    dead = WORLD_ALIVE.copy()
    dead[1] = False
    _refresh_owner(targeted, np.asarray([0], dtype=np.int32), alive=dead)
    assert np.all(targeted.view(np.asarray([0], dtype=np.int32), tick=1).objective_item_source_event_ids == 0)

    compacted = _owner()
    compacted_item = _emit_item(compacted)
    compacted.bind_objective_item_sources(
        rows=np.asarray([0], dtype=np.int32),
        item_ids=np.asarray([compacted_item], dtype=np.uint64),
        event_ids=np.asarray([7033], dtype=np.uint64),
        event_ticks=np.asarray([1], dtype=np.int64),
        source_kinds=np.asarray([SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL], dtype=np.int8),
    )
    compacted.move_rows(np.asarray([0], dtype=np.int32), np.asarray([1], dtype=np.int32))
    moved = compacted.view(np.asarray([1], dtype=np.int32), tick=1).normalized()
    assert int(moved.objective_item_source_event_ids[0, 0]) == 7033


def test_event_expiry_and_explicit_reconcile_clear_source_binding() -> None:
    runtime = _runtime()
    owner = runtime.entity_relation_working_set_owner
    assert owner is not None
    item_id = _runtime_item(runtime)
    rows = np.asarray([0], dtype=np.int32)
    runtime.restore_pending_activation_metadata(
        _metadata(runtime, rows, np.asarray([item_id], dtype=np.uint64))
    )
    runtime.commit_objective_events(
        _objective_batch(runtime, rows, np.asarray([7040], dtype=np.uint64))
    )
    assert _source_fields(owner, item_id) == (
        7040,
        1,
        int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL),
    )
    runtime.advance_thought_events(rows, tick=runtime.cfg.thought_event.retention_ticks + 3)
    assert _source_fields(owner, item_id, tick=runtime.cfg.thought_event.retention_ticks + 3)[0] == 0

    fresh = _owner()
    fresh_item = _emit_item(fresh)
    fresh.bind_objective_item_sources(
        rows=np.asarray([0], dtype=np.int32),
        item_ids=np.asarray([fresh_item], dtype=np.uint64),
        event_ids=np.asarray([7041], dtype=np.uint64),
        event_ticks=np.asarray([1], dtype=np.int64),
        source_kinds=np.asarray([SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL], dtype=np.int8),
    )
    assert fresh.reconcile_objective_item_sources(
        np.asarray([0], dtype=np.int32), valid_event_ids_by_row={0: set()}
    ) == 1
    assert _source_fields(fresh, fresh_item) == (0, -1, int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_NONE))


def test_owner_and_runtime_snapshot_restore_clone_and_old_source_arrays() -> None:
    owner = _owner()
    item_id = _emit_item(owner)
    owner.bind_objective_item_sources(
        rows=np.asarray([0], dtype=np.int32),
        item_ids=np.asarray([item_id], dtype=np.uint64),
        event_ids=np.asarray([7050], dtype=np.uint64),
        event_ticks=np.asarray([1], dtype=np.int64),
        source_kinds=np.asarray([SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_INTERNAL], dtype=np.int8),
    )
    restored_owner = SubjectVMEntityRelationWorkingSetOwner.from_snapshot(owner.snapshot_state())
    cloned_owner = owner.clone()
    assert _source_fields(restored_owner, item_id) == (7050, 1, int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_INTERNAL))
    assert _source_fields(cloned_owner, item_id) == (7050, 1, int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_INTERNAL))
    old_payload = deepcopy(owner.snapshot_state())
    for name in (
        "objective_item_source_event_id",
        "objective_item_source_event_tick",
        "objective_item_source_kind",
    ):
        old_payload["arrays"].pop(name)
    old_owner = SubjectVMEntityRelationWorkingSetOwner.from_snapshot(old_payload)
    assert _source_fields(old_owner, item_id) == (0, -1, int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_NONE))

    runtime = _runtime()
    runtime_item = _runtime_item(runtime)
    rows = np.asarray([0], dtype=np.int32)
    runtime.restore_pending_activation_metadata(
        _metadata(runtime, rows, np.asarray([runtime_item], dtype=np.uint64))
    )
    runtime.commit_objective_events(
        _objective_batch(runtime, rows, np.asarray([7051], dtype=np.uint64))
    )
    storage = runtime.storage
    assert storage is not None
    runtime_clone = runtime.clone()
    runtime_restored = SubjectVMRuntime.restore(
        runtime.cfg,
        entity_capacity=4,
        payload=runtime.snapshot_state(),
        alive=storage.occupied.copy(),
        entity_ids=storage.owner_entity_id.copy(),
        subject_ids=storage.owner_subject_id.copy(),
    )
    assert _source_fields(runtime_clone.entity_relation_working_set_owner, runtime_item) == (7051, 1, int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL))  # type: ignore[arg-type]
    assert _source_fields(runtime_restored.entity_relation_working_set_owner, runtime_item) == (7051, 1, int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL))  # type: ignore[arg-type]

    old_runtime_payload = deepcopy(runtime.snapshot_state())
    for name in (
        "objective_item_source_event_id",
        "objective_item_source_event_tick",
        "objective_item_source_kind",
    ):
        old_runtime_payload["entity_relation_working_set"]["arrays"].pop(name)
    old_runtime = SubjectVMRuntime.restore(
        runtime.cfg,
        entity_capacity=4,
        payload=old_runtime_payload,
        alive=storage.occupied.copy(),
        entity_ids=storage.owner_entity_id.copy(),
        subject_ids=storage.owner_subject_id.copy(),
    )
    assert _source_fields(old_runtime.entity_relation_working_set_owner, runtime_item) == (0, -1, int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_NONE))  # type: ignore[arg-type]


def test_pending_item_handles_support_subset_merge_take_and_partial_guards() -> None:
    runtime = _runtime(rows=(0, 1))
    rows = np.asarray([0, 1], dtype=np.int32)
    metadata = _metadata(runtime, rows, np.asarray([8001, 8002], dtype=np.uint64))
    subset = SubjectVMRuntime.subset_pending_activation_metadata(
        metadata, np.asarray([1], dtype=np.int32)
    )
    np.testing.assert_array_equal(subset.objective_item_ids, np.asarray([8002], dtype=np.uint64))
    first = SubjectVMRuntime.subset_pending_activation_metadata(
        metadata, np.asarray([0], dtype=np.int32)
    )
    merged = SubjectVMRuntime.merge_pending_activation_metadata(
        [first, subset], row_order=np.asarray([1, 0], dtype=np.int32)
    )
    np.testing.assert_array_equal(merged.objective_item_ids, np.asarray([8002, 8001], dtype=np.uint64))

    runtime.restore_pending_activation_metadata(metadata)
    with pytest.raises(RuntimeError, match="partial activation"):
        runtime.snapshot_state()
    with pytest.raises(RuntimeError, match="partial activation"):
        runtime.clone()
    taken = runtime.take_pending_activation_metadata()
    np.testing.assert_array_equal(taken.objective_item_ids, np.asarray([8001, 8002], dtype=np.uint64))
