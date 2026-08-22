"""SUBJECT-NN-R4 subslice-1 deterministic mechanism tests.

Visited set, arena entity tagging/query, bounded ordered multi-evidence
selection and identity-only ingestion via the existing explicit seam.
"""
from __future__ import annotations

import numpy as np
import pytest

from se.subject_vm import (
    SubjectVMRecallVisitedSet,
    THOUGHT_EVENT_ENTITY_TAG_CAPACITY,
    THOUGHT_EVENT_RELATION_TAG_CAPACITY,
)
from se.subject_vm.thought_event import SubjectVMThoughtEventArena


def _arena(row_capacity=8):
    from se.subject_vm import (
        SUBJECT_VM_STAGE3_SCHEMA,
        SUBJECT_VM_TRACE_SCHEMA,
        SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
        SubjectVMConfig,
        SubjectVMTraceConfig,
    )
    from se.subject_vm import (
        SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
        SubjectVMThoughtEventConfig,
    )
    cfg = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3_SCHEMA,
        node_state_width=1,
        thought_event=SubjectVMThoughtEventConfig(
            schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
            enabled=True,
            capacity_per_subject=row_capacity,
            max_parent_count=2,
            retention_ticks=64,
        ),
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=8,
            token_clip=8.0,
            capacity_per_subject=row_capacity,
            retention_ticks=64,
        ),
    )
    return SubjectVMThoughtEventArena(cfg, entity_capacity=2)


def _commit(arena, row, tick, event_id, entity_id, subject_id, ordinal=1):
    from se.subject_vm import SubjectVMThoughtEventAccounting, SubjectVMThoughtEventAppendBatch

    tokens = np.zeros((1, int(arena.token_width)), dtype=np.float32)
    tokens[0, 0] = float(event_id % 7) + 0.5
    batch = SubjectVMThoughtEventAppendBatch(
        tick=int(tick),
        rows=np.asarray([row], dtype=np.int32),
        event_ids=np.asarray([event_id], dtype=np.uint64),
        entity_ids=np.asarray([entity_id], dtype=np.uint64),
        subject_ids=np.asarray([subject_id], dtype=np.uint64),
        emitted=np.asarray([True], dtype=bool),
        tokens=tokens,
        parent_count=np.zeros(1, dtype=np.int64),
        parent_event_ids=np.zeros((1, int(arena.max_parent_count)), dtype=np.uint64),
        parent_weights=np.zeros((1, int(arena.max_parent_count)), dtype=np.float32),
        cognition_ordinals=np.asarray([ordinal], dtype=np.uint8),
    )
    arena.append(
        batch,
        owner_entity_ids=np.asarray([entity_id], dtype=np.uint64),
        owner_subject_ids=np.asarray([subject_id], dtype=np.uint64),
        accounting=SubjectVMThoughtEventAccounting(),
    )



def test_visited_set_capacity_eviction_and_order() -> None:
    visited = SubjectVMRecallVisitedSet(capacity=2)
    assert visited.add(10) is True
    assert visited.add(10) is False  # duplicate no-op
    visited.add(11)
    assert visited.as_tuple() == (10, 11)
    visited.add(12)
    assert visited.as_tuple() == (11, 12) and visited.evicted_count == 1
    assert 10 not in visited


def test_arena_tagging_and_entity_addressed_query() -> None:
    arena = _arena()
    _commit(arena, row=0, tick=2, event_id=100, entity_id=11, subject_id=101)
    _commit(arena, row=0, tick=3, event_id=101, entity_id=11, subject_id=101)

    arena.tag_event_entities(0, 100, [201])
    arena.tag_event_entities(0, 101, [202])

    slots = arena.event_slots_tagged_with(0, 201, before_tick=99)
    assert len(slots) == 1 and int(arena.event_id[0, slots[0]]) == 100

    zero = arena.event_slots_tagged_with(0, 999, before_tick=99)
    assert zero == []  # zero-match yields zero selection, never a fallback

    with pytest.raises(ValueError):
        arena.tag_event_entities(0, 100, [0])


def test_multi_evidence_selection_order_k_and_exclusion() -> None:
    arena = _arena()
    _commit(arena, 0, tick=2, event_id=100, entity_id=11, subject_id=101)
    _commit(arena, 0, tick=3, event_id=101, entity_id=11, subject_id=101)
    _commit(arena, 0, tick=4, event_id=102, entity_id=11, subject_id=101)

    results = arena.select_multi_evidence_events(0, tick=99, k=2)
    assert [r[0] for r in results] == [102, 101]  # newest-first deterministic

    with_visited = arena.select_multi_evidence_events(
        0, tick=99, k=2, visited_ids=(102,)
    )
    assert [r[0] for r in with_visited] == [101, 100]

    capped = arena.select_multi_evidence_events(0, tick=99, k=5)
    assert len(capped) == 3  # bounded by available strict-prior events


def test_multi_evidence_entity_filter_and_zero_match() -> None:
    arena = _arena()
    _commit(arena, 0, tick=2, event_id=100, entity_id=11, subject_id=101)
    _commit(arena, 0, tick=3, event_id=101, entity_id=11, subject_id=101)
    arena.tag_event_entities(0, 100, [201])
    arena.tag_event_entities(0, 101, [202])

    only_201 = arena.select_multi_evidence_events(
        0, tick=99, k=3, entity_tag=201
    )
    assert [r[0] for r in only_201] == [100]

    none = arena.select_multi_evidence_events(0, tick=99, k=3, entity_tag=777)
    assert none == []


def test_tag_capacity_and_retained_requirement() -> None:
    arena = _arena()
    _commit(arena, 0, tick=2, event_id=100, entity_id=11, subject_id=101)
    with pytest.raises(ValueError, match="capacity"):
        arena.tag_event_entities(0, 100, [201, 202, 203, 204, 205])
    with pytest.raises(ValueError, match="retained"):
        arena.tag_event_entities(0, 404, [201])


def test_explicit_relation_sidecar_is_exact_event_bound_and_roundtrips() -> None:
    arena = _arena()
    _commit(arena, 0, tick=2, event_id=100, entity_id=11, subject_id=101)
    arena.tag_event_relations(
        0,
        100,
        relation_event_ids=[9001],
        relation_event_ticks=[2],
        source_entity_ids=[11],
        target_entity_ids=[201],
        source_subject_ids=[101],
        target_subject_ids=[20101],
    )
    (
        relation_ids,
        relation_ticks,
        sources,
        targets,
        source_subjects,
        target_subjects,
    ) = arena.event_relation_provenance(0, 100)
    assert relation_ids.tolist() == [9001, 0, 0, 0]
    assert relation_ticks.tolist() == [2, -1, -1, -1]
    assert sources.tolist() == [11, 0, 0, 0]
    assert targets.tolist() == [201, 0, 0, 0]
    assert source_subjects.tolist() == [101, 0, 0, 0]
    assert target_subjects.tolist() == [20101, 0, 0, 0]
    with pytest.raises(ValueError, match="cannot be rebound"):
        arena.tag_event_relations(
            0,
            100,
            relation_event_ids=[9001],
            relation_event_ticks=[2],
            source_entity_ids=[11],
            target_entity_ids=[202],
            source_subject_ids=[101],
            target_subject_ids=[20201],
        )
    restored = SubjectVMThoughtEventArena.from_snapshot(
        arena.cfg, arena.entity_capacity, arena.snapshot_state()
    )
    np.testing.assert_array_equal(restored.event_relation_ids, arena.event_relation_ids)
    np.testing.assert_array_equal(
        restored.event_relation_source_subject_ids,
        arena.event_relation_source_subject_ids,
    )


def test_relation_sidecar_capacity_and_future_ticks_fail_closed() -> None:
    arena = _arena()
    _commit(arena, 0, tick=2, event_id=100, entity_id=11, subject_id=101)
    with pytest.raises(ValueError, match="bounded"):
        arena.tag_event_relations(
            0,
            100,
            relation_event_ids=list(range(1, THOUGHT_EVENT_RELATION_TAG_CAPACITY + 2)),
            relation_event_ticks=[2] * (THOUGHT_EVENT_RELATION_TAG_CAPACITY + 1),
            source_entity_ids=[11] * (THOUGHT_EVENT_RELATION_TAG_CAPACITY + 1),
            target_entity_ids=[201] * (THOUGHT_EVENT_RELATION_TAG_CAPACITY + 1),
            source_subject_ids=[101] * (THOUGHT_EVENT_RELATION_TAG_CAPACITY + 1),
            target_subject_ids=[20101] * (THOUGHT_EVENT_RELATION_TAG_CAPACITY + 1),
        )
    with pytest.raises(ValueError, match="future"):
        arena.tag_event_relations(
            0,
            100,
            relation_event_ids=[9002],
            relation_event_ticks=[3],
            source_entity_ids=[11],
            target_entity_ids=[201],
            source_subject_ids=[101],
            target_subject_ids=[20101],
        )


def test_legacy_snapshot_without_tags_restores_with_zeros() -> None:
    arena = _arena()
    _commit(arena, 0, tick=2, event_id=100, entity_id=11, subject_id=101)
    payload = arena.snapshot_state()
    payload["arrays"].pop("event_entity_tags")  # simulate pre-R4 checkpoint

    restored = SubjectVMThoughtEventArena.from_snapshot(
        arena.cfg, arena.entity_capacity, payload
    )
    assert restored.event_entity_tags.shape == arena.event_entity_tags.shape
    assert int(restored.event_entity_tags.sum()) == 0


def test_pre_relation_snapshot_restores_empty_relation_sidecar() -> None:
    arena = _arena()
    _commit(arena, 0, tick=2, event_id=100, entity_id=11, subject_id=101)
    payload = arena.snapshot_state()
    payload["schema"] = "se-subject-vm-thought-event-arena-t1-v3"
    for name in (
        "event_relation_ids",
        "event_relation_ticks",
        "event_relation_source_ids",
        "event_relation_target_ids",
        "event_relation_source_subject_ids",
        "event_relation_target_subject_ids",
    ):
        payload["arrays"].pop(name)
    restored = SubjectVMThoughtEventArena.from_snapshot(
        arena.cfg, arena.entity_capacity, payload
    )
    assert not np.any(restored.event_relation_ids)


def test_entity_tag_capacity_constant_exported() -> None:
    assert THOUGHT_EVENT_ENTITY_TAG_CAPACITY == 4
