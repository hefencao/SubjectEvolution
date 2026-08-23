"""R4 bounded multi-evidence activation route tests."""
from __future__ import annotations

from dataclasses import asdict
from types import SimpleNamespace

import numpy as np
import pytest

from se.policy import Action
from se.runtime.subject_vm_activation import ingest_selected_event_tags
from se.subject_vm import (
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
    SubjectVMThoughtEventRecallRequest,
    SubjectVMThoughtEventAccounting,
    SubjectVMRuntime,
    SubjectVMRegionConfig,
    SubjectVMTraceConfig,
    load_subject_vm_config,
)
from tests.test_subject_vm_r4_multi_evidence import _arena, _commit
from tests.test_subject_vm_r4_subslice2 import _runtime_with_working_set_and_flag


def _runtime() -> SubjectVMRuntime:
    regions = tuple(
        SubjectVMRegionConfig(
            name=name,
            node_capacity=2,
            edge_capacity=2,
            update_period=1,
        )
        for name in SUBJECT_VM_REGION_NAMES
    )
    cfg = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3_SCHEMA,
        node_state_width=1,
        regions=regions,
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=4,
            token_clip=8.0,
            capacity_per_subject=8,
            retention_ticks=64,
        ),
        thought_event=SubjectVMThoughtEventConfig(
            schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
            enabled=True,
            capacity_per_subject=8,
            max_parent_count=2,
            retention_ticks=64,
            recall=SubjectVMThoughtEventRecallConfig(
                schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
                enabled=True,
                content_mode="identity",
                min_age_ticks=1,
                max_ingress_paths=2,
                multi_evidence_max_results=2,
                query_similarity_threshold=0.0,
            ),
        ),
    )
    return SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([11], dtype=np.uint64),
        subject_ids=np.asarray([21], dtype=np.uint64),
    )


def _append(runtime: SubjectVMRuntime, event_id: int, tick: int, value: float) -> None:
    arena = runtime.thought_event_arena
    assert arena is not None
    token = np.asarray([[value, 0.0, 0.0, 0.0]], dtype=np.float32)
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=tick,
            rows=np.asarray([0], dtype=np.int32),
            event_ids=np.asarray([event_id], dtype=np.uint64),
            entity_ids=np.asarray([11], dtype=np.uint64),
            subject_ids=np.asarray([21], dtype=np.uint64),
            emitted=np.asarray([True]),
            tokens=token,
            parent_count=np.asarray([0], dtype=np.uint8),
            parent_event_ids=np.zeros((1, 2), dtype=np.uint64),
            parent_weights=np.zeros((1, 2), dtype=np.float32),
        ),
        owner_entity_ids=np.asarray([11], dtype=np.uint64),
        owner_subject_ids=np.asarray([21], dtype=np.uint64),
        accounting=SubjectVMThoughtEventAccounting(),
    )


def test_multi_evidence_route_reads_distinct_events_into_flattened_ports() -> None:
    runtime = _runtime()
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, :2] = True
    storage.node_operator_id[0, :2] = OP_LINEAR
    storage.node_activation_period[0, :2] = np.uint16(1)
    storage.node_recall_port[0, :2] = np.asarray([0, 4], dtype=np.int16)
    storage.node_recall_gate[0, :2] = np.float32(1.0)
    storage.validate_internal()
    _append(runtime, 100, 2, 0.5)
    _append(runtime, 101, 3, 0.25)
    request = SubjectVMThoughtEventRecallRequest(
        query_schema="partial-latent-token-cosine-query-v1",
        request_source="test",
        requested=np.asarray([True]),
        query_tokens=np.asarray([[1.0, 0.0, 0.0, 0.0]], dtype=np.float32),
        query_coordinate_mask=np.asarray([[True, False, False, False]]),
    )
    runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=5,
        output_width=len(Action),
        thought_event_recall_request=request,
    )
    np.testing.assert_allclose(
        storage.node_state[0, :2, 0], np.asarray([0.25, 0.5], dtype=np.float32)
    )
    selection = runtime.last_thought_event_recall_selection
    assert selection is not None
    assert selection.multi_event_ids is not None
    assert selection.multi_event_ids.tolist() == [[101, 100]]
    assert selection.recalled_token_block is not None
    assert selection.recalled_token_block.shape == (1, 8)
    assert runtime.thought_event_recall_accounting.selected_events == 2
    assert runtime.thought_event_recall_accounting.ingress_paths == 4


def test_multi_evidence_config_is_explicit_and_legacy_k_zero_remains_valid() -> None:
    runtime = _runtime()
    restored = load_subject_vm_config(asdict(runtime.cfg))
    assert restored.thought_event.recall.multi_evidence_max_results == 2
    legacy = asdict(runtime.cfg)
    legacy["thought_event"]["recall"]["schema"] = "bounded-multi-coordinate-latent-token-query-prior-thought-event-recall-v1"
    legacy["thought_event"]["recall"]["multi_evidence_max_results"] = 0
    assert load_subject_vm_config(legacy).thought_event.recall.multi_evidence_max_results == 0

    wrong_schema = asdict(runtime.cfg)
    wrong_schema["thought_event"]["recall"]["schema"] = "bounded-multi-coordinate-latent-token-query-prior-thought-event-recall-v1"
    wrong_schema["thought_event"]["recall"]["multi_evidence_max_results"] = 1
    with pytest.raises(ValueError, match="requires the bounded multi-evidence schema"):
        load_subject_vm_config(wrong_schema)

    over_bound = asdict(runtime.cfg)
    over_bound["thought_event"]["recall"]["multi_evidence_max_results"] = 5
    with pytest.raises(ValueError, match=r"must be in \[0, 4\]"):
        load_subject_vm_config(over_bound)

    insufficient_parent_capacity = asdict(runtime.cfg)
    insufficient_parent_capacity["thought_event"]["max_parent_count"] = 1
    with pytest.raises(ValueError, match="parent capacity"):
        load_subject_vm_config(insufficient_parent_capacity)


def test_multi_evidence_provenance_consumes_each_selected_event_identity() -> None:
    runtime, rows = _runtime_with_working_set_and_flag(flag=True)
    arena = _arena()
    _commit(arena, 0, tick=2, event_id=100, entity_id=11, subject_id=101)
    _commit(arena, 0, tick=3, event_id=101, entity_id=11, subject_id=101)
    arena.tag_event_entities(0, 100, [12])
    arena.tag_event_entities(0, 101, [13])
    runtime.thought_event_arena = arena

    written = ingest_selected_event_tags(
        runtime,
        rows=rows,
        selection=SimpleNamespace(
            selected=np.asarray([True], dtype=bool),
            event_ids=np.asarray([101], dtype=np.uint64),
            multi_event_ids=np.asarray([[101, 100]], dtype=np.uint64),
        ),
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
