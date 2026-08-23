"""SUBJECT-NN-R4 subslice-2 tests: auto-ingestion of selected event tags."""
from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import numpy as np

from se.subject_vm import SubjectVMRuntime
from se.policy import Action
from se.subject_vm.thought_event import SubjectVMThoughtEventAppendBatch, SubjectVMThoughtEventAccounting
from se.runtime.subject_vm_activation import ingest_selected_event_tags
from se.runtime.subject_vm_trace import capture_subject_vm_objective_snapshot
from tests.test_subject_vm_r4_multi_evidence import _arena, _commit
from tests.test_subject_vm_thought_event_t1 import _event, _express, _runtime


def _runtime_with_working_set_and_flag(flag: bool):
    from se.subject_vm import (
        SUBJECT_VM_STAGE3_SCHEMA,
        SUBJECT_VM_TRACE_SCHEMA,
        SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
        SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
        SubjectVMConfig,
        SubjectVMActivationConfig,
        SubjectVMTraceConfig,
        SubjectVMThoughtEventConfig,
        SUBJECT_VM_ENTITY_RELATION_WORKING_SET_INPUT_PORT_SCHEMA,
    )
    cfg = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3_SCHEMA,
        node_state_width=1,
        activation=SubjectVMActivationConfig(
            schema="bounded-phased-forward-routing-v1",
            input_port_schema=SUBJECT_VM_ENTITY_RELATION_WORKING_SET_INPUT_PORT_SCHEMA,
            output_port_schema="action-potential-output-ports-v1",
            activation_clip=8.0,
            output_clip=8.0,
            entity_reference_capacity=4,
            relation_reference_capacity=2,
            reference_retention_ticks=64,
        ),
        thought_event=SubjectVMThoughtEventConfig(
            schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
            enabled=True,
            capacity_per_subject=8,
            max_parent_count=2,
            retention_ticks=64,
        ),
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=8,
            token_clip=8.0,
            capacity_per_subject=8,
            retention_ticks=64,
        ),
    )
    cfg = replace(
        cfg,
        thought_event=replace(
            cfg.thought_event,
            recall=replace(cfg.thought_event.recall, auto_ingest_selected_provenance=flag),
        ),
    )
    rows = np.asarray([0], dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=3,
        active_rows=rows,
        entity_ids=np.asarray([11, 12, 13], dtype=np.uint64),
        subject_ids=np.asarray([101, 102, 103], dtype=np.uint64),
    )
    return runtime, rows


def _selection(row=0, event_id=100):
    selected = np.zeros(2, dtype=bool)
    return SimpleNamespace(
        selected=selected,
        event_ids=np.asarray([event_id, 0], dtype=np.uint64),
        row_override=row,
    )


def test_auto_ingest_writes_identity_only_reference() -> None:
    runtime, rows = _runtime_with_working_set_and_flag(flag=True)
    arena = _arena()
    _commit(arena, 0, tick=2, event_id=100, entity_id=12, subject_id=102)
    arena.tag_event_entities(0, 100, [12])
    runtime.thought_event_arena = arena

    selection = SimpleNamespace(
        selected=np.asarray([True], dtype=bool),
        event_ids=np.asarray([100], dtype=np.uint64),
    )
    written = ingest_selected_event_tags(
        runtime,
        rows=rows,
        selection=selection,
        alive=np.asarray([True, True, True]),
        world_entity_ids=np.asarray([11, 12, 13], dtype=np.uint64),
        world_subject_ids=np.asarray([101, 102, 103], dtype=np.uint64),
        tick=5,
    )
    assert written == 1
    owner = runtime.entity_relation_working_set_owner
    assert owner is not None
    # identity-only: present in slot but fact_present stays False outside owner slot0
    assert bool(np.any(owner.entity_id[0] != 0))  # identity-only reference landed
    # fact-present must stay unset for the ingested (non-owner) slot
    assert not bool(owner.entity_fact_present[0].any())


def test_auto_ingest_consumes_explicit_relation_sidecar_without_inference() -> None:
    runtime, rows = _runtime_with_working_set_and_flag(flag=True)
    arena = _arena()
    _commit(arena, 0, tick=2, event_id=100, entity_id=11, subject_id=101)
    arena.tag_event_relations(
        0,
        100,
        relation_event_ids=[9001],
        relation_event_ticks=[2],
        source_entity_ids=[11],
        target_entity_ids=[12],
        source_subject_ids=[101],
        target_subject_ids=[102],
    )
    runtime.thought_event_arena = arena
    selection = SimpleNamespace(
        selected=np.asarray([True], dtype=bool),
        event_ids=np.asarray([100], dtype=np.uint64),
    )
    written = ingest_selected_event_tags(
        runtime,
        rows=rows,
        selection=selection,
        alive=np.asarray([True, True, True]),
        world_entity_ids=np.asarray([11, 12, 13], dtype=np.uint64),
        world_subject_ids=np.asarray([101, 102, 103], dtype=np.uint64),
        tick=5,
    )
    assert written == 1
    owner = runtime.entity_relation_working_set_owner
    assert owner is not None
    target_slot = int(np.flatnonzero(owner.entity_id[0] == np.uint64(12))[0])
    assert not bool(owner.entity_fact_present[0, target_slot])
    assert owner.relation_event_id[0, 0] == np.uint64(9001)
    assert owner.entity_id[0, int(owner.relation_source_slot[0, 0])] == np.uint64(11)
    assert owner.entity_id[0, int(owner.relation_target_slot[0, 0])] == np.uint64(12)


def test_relation_endpoint_lifecycle_fails_closed_for_dead_or_remapped_subject() -> None:
    for alive, world_subject_ids in (
        (
            np.asarray([True, False, True]),
            np.asarray([101, 102, 103], dtype=np.uint64),
        ),
        (
            np.asarray([True, True, True]),
            np.asarray([101, 999, 103], dtype=np.uint64),
        ),
    ):
        runtime, rows = _runtime_with_working_set_and_flag(flag=True)
        arena = _arena()
        _commit(arena, 0, tick=2, event_id=100, entity_id=11, subject_id=101)
        arena.tag_event_relations(
            0,
            100,
            relation_event_ids=[9001],
            relation_event_ticks=[2],
            source_entity_ids=[11],
            target_entity_ids=[12],
            source_subject_ids=[101],
            target_subject_ids=[102],
        )
        runtime.thought_event_arena = arena
        written = ingest_selected_event_tags(
            runtime,
            rows=rows,
            selection=SimpleNamespace(
                selected=np.asarray([True], dtype=bool),
                event_ids=np.asarray([100], dtype=np.uint64),
            ),
            alive=alive,
            world_entity_ids=np.asarray([11, 12, 13], dtype=np.uint64),
            world_subject_ids=world_subject_ids,
            tick=5,
        )
        assert written == 0
        owner = runtime.entity_relation_working_set_owner
        assert owner is not None
        assert not bool(owner.relation_event_id[0].any())
        assert owner.entity_id[0, 1:].tolist() == [0, 0, 0]


def test_disabled_flag_is_noop() -> None:
    runtime, rows = _runtime_with_working_set_and_flag(flag=False)
    arena = _arena()
    _commit(arena, 0, tick=2, event_id=100, entity_id=12, subject_id=102)
    arena.tag_event_entities(0, 100, [12])
    runtime.thought_event_arena = arena
    selection = SimpleNamespace(
        selected=np.asarray([True], dtype=bool),
        event_ids=np.asarray([100], dtype=np.uint64),
    )
    assert (
        ingest_selected_event_tags(
            runtime,
            rows=rows,
            selection=selection,
            alive=np.asarray([True, True, True]),
            world_entity_ids=np.asarray([11, 12, 13], dtype=np.uint64),
            world_subject_ids=np.asarray([101, 102, 103], dtype=np.uint64),
            tick=5,
        )
        == 0
    )


def test_selected_event_identity_is_not_replaced_by_newer_latest_event() -> None:
    runtime, rows = _runtime_with_working_set_and_flag(flag=True)
    arena = _arena()
    _commit(arena, 0, tick=2, event_id=100, entity_id=11, subject_id=101)
    arena.tag_event_entities(0, 100, [12, 13])
    _commit(arena, 0, tick=3, event_id=101, entity_id=11, subject_id=101)
    arena.tag_event_entities(0, 101, [12])
    runtime.thought_event_arena = arena

    selection = SimpleNamespace(
        selected=np.asarray([True], dtype=bool),
        event_ids=np.asarray([100], dtype=np.uint64),
    )
    written = ingest_selected_event_tags(
        runtime,
        rows=rows,
        selection=selection,
        alive=np.asarray([True, True, True]),
        world_entity_ids=np.asarray([11, 12, 13], dtype=np.uint64),
        world_subject_ids=np.asarray([101, 102, 103], dtype=np.uint64),
        tick=5,
    )
    assert written == 2
    owner = runtime.entity_relation_working_set_owner
    assert owner is not None
    assert set(int(value) for value in owner.entity_id[0].tolist()) >= {11, 12, 13}
    assert not bool(owner.entity_fact_present[0, 1:].any())


def test_missing_selected_event_fails_closed_without_working_set_write() -> None:
    runtime, rows = _runtime_with_working_set_and_flag(flag=True)
    arena = _arena()
    _commit(arena, 0, tick=2, event_id=100, entity_id=11, subject_id=101)
    arena.tag_event_entities(0, 100, [12])
    runtime.thought_event_arena = arena

    selection = SimpleNamespace(
        selected=np.asarray([True], dtype=bool),
        event_ids=np.asarray([999], dtype=np.uint64),
    )
    assert (
        ingest_selected_event_tags(
            runtime,
            rows=rows,
            selection=selection,
            alive=np.asarray([True, True, True]),
            world_entity_ids=np.asarray([11, 12, 13], dtype=np.uint64),
            world_subject_ids=np.asarray([101, 102, 103], dtype=np.uint64),
            tick=5,
        )
        == 0
    )
    owner = runtime.entity_relation_working_set_owner
    assert owner is not None
    assert owner.entity_id[0, 1:].tolist() == [0, 0, 0]


def test_objective_target_provenance_becomes_recall_identity_sidecar() -> None:
    runtime = _runtime(thought_event=True, capacity=2, active=1)
    _express(runtime)
    runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=1,
        output_width=8,
    )
    event = _event(runtime, event_id=901, tick=1)
    event = replace(
        event,
        target_subject_ids=np.asarray([102], dtype=np.uint64),
        target_entity_ids=np.asarray([12], dtype=np.uint64),
    )
    runtime.commit_objective_events(event)
    arena = runtime.thought_event_arena
    assert arena is not None
    slot = arena.event_slot(0, 901)
    assert slot is not None
    assert arena.event_entity_tags[0, slot, 0] == 12
    (
        relation_ids,
        relation_ticks,
        sources,
        targets,
        source_subjects,
        target_subjects,
    ) = arena.event_relation_provenance(0, 901)
    assert relation_ids[0] == np.uint64(901)
    assert relation_ticks[0] == 1
    assert sources[0] == np.uint64(11)
    assert targets[0] == np.uint64(12)
    assert source_subjects[0] == np.uint64(101)
    assert target_subjects[0] == np.uint64(102)


def test_explicit_relation_sidecar_wins_over_legacy_target_fallback() -> None:
    runtime = _runtime(thought_event=True, capacity=2, active=1)
    _express(runtime)
    runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=1,
        output_width=8,
    )
    event = replace(
        _event(runtime, event_id=902, tick=1),
        target_subject_ids=np.asarray([102], dtype=np.uint64),
        target_entity_ids=np.asarray([12], dtype=np.uint64),
        relation_reference_slots=np.asarray([0], dtype=np.int16),
        relation_reference_event_ids=np.asarray([9001], dtype=np.uint64),
        relation_source_entity_ids=np.asarray([11], dtype=np.uint64),
        relation_target_entity_ids=np.asarray([12], dtype=np.uint64),
        relation_source_subject_ids=np.asarray([101], dtype=np.uint64),
        relation_target_subject_ids=np.asarray([102], dtype=np.uint64),
    )
    runtime.commit_objective_events(event)
    arena = runtime.thought_event_arena
    assert arena is not None
    (
        relation_ids,
        relation_ticks,
        sources,
        targets,
        source_subjects,
        target_subjects,
    ) = arena.event_relation_provenance(0, 902)
    assert relation_ids[0] == np.uint64(9001)
    assert relation_ticks[0] == 1
    assert sources[0] == np.uint64(11)
    assert targets[0] == np.uint64(12)
    assert source_subjects[0] == np.uint64(101)
    assert target_subjects[0] == np.uint64(102)
    assert relation_ids[1] == np.uint64(0)


def test_candidate_relation_snapshot_fails_closed_for_dead_or_remapped_subject() -> None:
    def _snapshot(*, alive_target: bool, target_subject: int):
        entities = SimpleNamespace(
            alive=np.asarray([True, alive_target, True], dtype=bool),
            entity_id=np.asarray([11, 12, 13], dtype=np.uint64),
            primary_subject_id=np.asarray([101, target_subject, 103], dtype=np.uint64),
            energy=np.ones(3, dtype=np.float32),
            integrity=np.ones(3, dtype=np.float32),
            fertility=np.ones(3, dtype=np.float32),
            x=np.zeros(3, dtype=np.float32),
            y=np.zeros(3, dtype=np.float32),
            vx=np.zeros(3, dtype=np.float32),
            vy=np.zeros(3, dtype=np.float32),
            information_store=np.zeros(3, dtype=np.float32),
        )
        simulation = SimpleNamespace(
            tick=4,
            entities=entities,
            subject_vm=SimpleNamespace(
                has_pending_thought_tokens=True,
                has_active_evaluation_windows=False,
                feedback_ingress_enabled=False,
                prediction_enabled=False,
            ),
        )
        intents = SimpleNamespace(
            carrier_index=np.asarray([0], dtype=np.int32),
            target_index=np.asarray([1], dtype=np.int32),
            intent_id=np.asarray([77], dtype=np.uint64),
            action=np.asarray([int(Action.SHARE)], dtype=np.int16),
            sampled_probability=np.asarray([1.0], dtype=np.float32),
            target_entity_id=np.asarray([12], dtype=np.uint64),
            argument_coordinates=None,
            argument_values=None,
            relation_reference_slots=np.asarray([0], dtype=np.int16),
            relation_reference_event_ids=np.asarray([9001], dtype=np.uint64),
            relation_source_entity_ids=np.asarray([11], dtype=np.uint64),
            relation_target_entity_ids=np.asarray([12], dtype=np.uint64),
            relation_source_subject_ids=np.asarray([101], dtype=np.uint64),
            relation_target_subject_ids=np.asarray([102], dtype=np.uint64),
        )
        return capture_subject_vm_objective_snapshot(simulation, intents)

    valid = _snapshot(alive_target=True, target_subject=102)
    assert valid is not None
    assert valid.relation_reference_slots.tolist() == [0]
    assert valid.relation_source_subject_ids.tolist() == [101]
    assert valid.relation_target_subject_ids.tolist() == [102]

    for alive_target, target_subject in ((False, 102), (True, 999)):
        invalid = _snapshot(alive_target=alive_target, target_subject=target_subject)
        assert invalid is not None
        assert invalid.relation_reference_slots.tolist() == [-1]
        assert invalid.relation_reference_event_ids.tolist() == [0]
        assert invalid.relation_source_entity_ids.tolist() == [0]
        assert invalid.relation_target_entity_ids.tolist() == [0]
        assert invalid.relation_source_subject_ids.tolist() == [0]
        assert invalid.relation_target_subject_ids.tolist() == [0]


def test_recycled_event_slot_cannot_retain_old_entity_tags() -> None:
    runtime, rows = _runtime_with_working_set_and_flag(flag=True)
    arena = _arena(row_capacity=2)
    _commit(arena, 0, tick=2, event_id=100, entity_id=11, subject_id=101)
    arena.tag_event_entities(0, 100, [12, 13])
    # The helper arena has a bounded ring; advance until event 100 is recycled.
    _commit(arena, 0, tick=3, event_id=101, entity_id=11, subject_id=101)
    _commit(arena, 0, tick=4, event_id=102, entity_id=11, subject_id=101)
    arena.tag_event_entities(0, 102, [12])
    runtime.thought_event_arena = arena

    selection = SimpleNamespace(
        selected=np.asarray([True], dtype=bool),
        event_ids=np.asarray([102], dtype=np.uint64),
    )
    written = ingest_selected_event_tags(
        runtime,
        rows=rows,
        selection=selection,
        alive=np.asarray([True, True, True]),
        world_entity_ids=np.asarray([11, 12, 13], dtype=np.uint64),
        world_subject_ids=np.asarray([101, 102, 103], dtype=np.uint64),
        tick=10,
    )
    assert written == 1
    owner = runtime.entity_relation_working_set_owner
    assert owner is not None
    assert 12 in set(int(value) for value in owner.entity_id[0].tolist())
    assert 13 not in set(int(value) for value in owner.entity_id[0].tolist())
