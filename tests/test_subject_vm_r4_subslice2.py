"""SUBJECT-NN-R4 subslice-2 tests: auto-ingestion of selected event tags."""
from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import numpy as np

from se.subject_vm import SubjectVMRuntime
from se.subject_vm.thought_event import SubjectVMThoughtEventAppendBatch, SubjectVMThoughtEventAccounting
from se.runtime.subject_vm_activation import ingest_selected_event_tags
from tests.test_subject_vm_r4_multi_evidence import _arena, _commit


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
