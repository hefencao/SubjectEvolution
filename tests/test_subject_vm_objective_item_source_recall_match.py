from __future__ import annotations

from dataclasses import replace

import numpy as np

from se.subject_vm import (
    OP_LINEAR,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
    SubjectVMRuntime,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventAccounting,
    SubjectVMThoughtEventRecallRequest,
    validate_subject_vm_config,
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_INPUT_PORT_SCHEMA,
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL,
    SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_POSITION_COUNT,
    build_objective_input_ports,
    build_objective_item_source_recall_match_values,
    overlay_objective_item_source_recall_match_input,
    subject_vm_input_port_names,
    subject_vm_input_port_width,
    subject_vm_recall_input_width,
)
from tests.test_subject_vm_objective_item_relation_context import _context_feedback_activation
from tests.test_subject_vm_objective_item_source_identity import _emit_item, _owner, _runtime_config

ROWS = np.asarray([0], dtype=np.int32)


def _activation(schema: str):
    _, activation = _context_feedback_activation(
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_INPUT_PORT_SCHEMA
    )
    return replace(
        activation,
        input_port_schema=schema,
        objective_item_capacity=2,
        relation_reference_capacity=1,
        relation_reference_token_ports=(3,),
    )


def _bound_view(left: int, right: int):
    owner = _owner(capacity=2, retention=8)
    first = _emit_item(owner, ordinal=1)
    second = _emit_item(owner, ordinal=2)
    assert owner.bind_objective_item_sources(
        rows=ROWS,
        item_ids=np.asarray([first], dtype=np.uint64),
        event_ids=np.asarray([left], dtype=np.uint64),
        event_ticks=np.asarray([1], dtype=np.int64),
        source_kinds=np.asarray([SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL], dtype=np.int8),
    ).tolist() == [True]
    assert owner.bind_objective_item_sources(
        rows=ROWS,
        item_ids=np.asarray([second], dtype=np.uint64),
        event_ids=np.asarray([right], dtype=np.uint64),
        event_ticks=np.asarray([1], dtype=np.int64),
        source_kinds=np.asarray([SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL], dtype=np.int8),
    ).tolist() == [True]
    return owner.view(ROWS, tick=1).normalized()


def _unbound_view():
    owner = _owner(capacity=2, retention=8)
    _emit_item(owner, ordinal=1)
    _emit_item(owner, ordinal=2)
    return owner.view(ROWS, tick=1).normalized()


def _ports(activation, view):
    return build_objective_input_ports(
        energy=np.asarray([1.0], dtype=np.float32),
        max_energy=1.0,
        integrity=np.asarray([1.0], dtype=np.float32),
        fertility=np.asarray([1.0], dtype=np.float32),
        local_resources=np.zeros((1, 4), dtype=np.float32),
        resource_capacity=(1.0, 1.0, 1.0, 1.0),
        signals=np.zeros((1, 3), dtype=np.float32),
        uncertainty=np.zeros((1, 3), dtype=np.float32),
        retained_policy_state=np.zeros((1, 4), dtype=np.float32),
        activation_config=activation,
        entity_relation_working_set=view,
    )


def test_source_recall_match_schema_is_strict_default_off_superset_of_v0409() -> None:
    old = _activation(SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_INPUT_PORT_SCHEMA)
    new = _activation(
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA
    )
    assert SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_POSITION_COUNT == 4
    assert subject_vm_input_port_width(new) == subject_vm_input_port_width(old) + 2 * 4
    old_names = subject_vm_input_port_names(old)
    new_names = subject_vm_input_port_names(new)
    assert [name for name in new_names if "source-recall-position" in name] == [
        f"objective-item-{item}-source-recall-position-{position}-match"
        for item in range(2)
        for position in range(4)
    ]
    # Removing only the new per-item blocks must restore the complete v0.409 ABI.
    assert tuple(name for name in new_names if "source-recall-position" not in name) == old_names
    base = _runtime_config()
    assert subject_vm_recall_input_width(
        token_width=base.trace.token_width, recall=base.thought_event.recall
    ) == subject_vm_recall_input_width(
        token_width=base.trace.token_width, recall=base.thought_event.recall
    )


def test_source_recall_match_values_are_exact_structural_relation_in_logical_item_order() -> None:
    view = _bound_view(7001, 7002)
    recalled = np.asarray([[7002, 7001, 0, 0]], dtype=np.uint64)
    values = build_objective_item_source_recall_match_values(view, recalled)
    np.testing.assert_array_equal(
        values.reshape(1, 2, 4),
        np.asarray([[[0, 1, 0, 0], [1, 0, 0, 0]]], dtype=np.float32),
    )

    swapped = build_objective_item_source_recall_match_values(
        _bound_view(7002, 7001), recalled
    )
    np.testing.assert_array_equal(
        swapped.reshape(1, 2, 4),
        np.asarray([[[1, 0, 0, 0], [0, 1, 0, 0]]], dtype=np.float32),
    )
    assert not np.array_equal(values, swapped)

    # Stable IDs have no neural magnitude: recoding both sides preserves equality.
    recoded = build_objective_item_source_recall_match_values(
        _bound_view(9001, 9002), np.asarray([[9002, 9001, 0, 0]], dtype=np.uint64)
    )
    np.testing.assert_array_equal(values, recoded)

    # Missing source or one-sided identity shuffle fails closed to zero.
    cut = build_objective_item_source_recall_match_values(
        _unbound_view(), recalled
    )
    shuffled = build_objective_item_source_recall_match_values(
        view, np.asarray([[8002, 8001, 0, 0]], dtype=np.uint64)
    )
    assert not np.any(cut)
    assert not np.any(shuffled)


def test_build_ports_zero_pad_match_then_activation_local_overlay_changes_only_match_block() -> None:
    view = _bound_view(7001, 7002)
    old = _activation(SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_INPUT_PORT_SCHEMA)
    new = _activation(
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA
    )
    old_ports = _ports(old, view)
    zero_padded = _ports(new, view)
    names = subject_vm_input_port_names(new)
    match_indices = [i for i, name in enumerate(names) if "source-recall-position" in name]
    nonmatch_indices = [i for i, name in enumerate(names) if "source-recall-position" not in name]
    assert not np.any(zero_padded[:, match_indices])
    np.testing.assert_array_equal(zero_padded[:, nonmatch_indices], old_ports)

    overlaid = overlay_objective_item_source_recall_match_input(
        zero_padded,
        activation_config=new,
        entity_relation_working_set=view,
        selected_event_ids=np.asarray([[7002, 7001, 0, 0]], dtype=np.uint64),
    )
    np.testing.assert_array_equal(overlaid[:, nonmatch_indices], old_ports)
    np.testing.assert_array_equal(
        overlaid[:, match_indices],
        np.asarray([[0, 1, 0, 0, 1, 0, 0, 0]], dtype=np.float32),
    )
    # Overlay is copy-on-write: caller-provided ordinary inputs stay zero-padded.
    assert not np.any(zero_padded[:, match_indices])


def test_match_builder_rejects_wrong_k_shape_instead_of_guessing_positions() -> None:
    view = _bound_view(7001, 7002)
    for invalid in (
        np.asarray([[7001, 7002]], dtype=np.uint64),
        np.asarray([7001, 7002, 0, 0], dtype=np.uint64),
        np.asarray([[7001, 7002, 0, 0], [0, 0, 0, 0]], dtype=np.uint64),
    ):
        try:
            build_objective_item_source_recall_match_values(view, invalid)
        except ValueError:
            pass
        else:
            raise AssertionError(f"invalid selected-event shape accepted: {invalid.shape}")



def test_runtime_overlays_current_recall_match_after_selection_without_mutating_caller_input() -> None:
    base = _runtime_config()
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
        objective_item_capacity=2,
    )
    cfg = replace(
        base,
        activation=activation,
        thought_event=replace(
            base.thought_event,
            max_parent_count=4,
            recall=replace(
                base.thought_event.recall,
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
    validate_subject_vm_config(cfg)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=4,
        active_rows=ROWS,
        entity_ids=np.asarray([101, 201, 301, 0], dtype=np.uint64),
        subject_ids=np.asarray([1101, 1201, 1301, 0], dtype=np.uint64),
    )
    owner = runtime.entity_relation_working_set_owner
    arena = runtime.thought_event_arena
    storage = runtime.storage
    assert owner is not None and arena is not None and storage is not None
    owner.refresh_observations(
        rows=ROWS,
        owner_entity_ids=np.asarray([101], dtype=np.uint64),
        owner_subject_ids=np.asarray([1101], dtype=np.uint64),
        owner_energy_ratio=np.asarray([0.5], dtype=np.float32),
        observed_entity_ids=np.zeros((1, 1), dtype=np.uint64),
        observed_energy_ratio=np.zeros((1, 1), dtype=np.float32),
        observed_mask=np.zeros((1, 1), dtype=bool),
        alive=np.asarray([True, True, True, False], dtype=bool),
        world_entity_ids=np.asarray([101, 201, 301, 0], dtype=np.uint64),
        world_subject_ids=np.asarray([1101, 1201, 1301, 0], dtype=np.uint64),
        tick=2,
    )
    first = _emit_item(owner, tick=1, ordinal=1)
    second = _emit_item(owner, tick=2, ordinal=2)
    assert owner.bind_objective_item_sources(
        rows=ROWS,
        item_ids=np.asarray([first], dtype=np.uint64),
        event_ids=np.asarray([100], dtype=np.uint64),
        event_ticks=np.asarray([1], dtype=np.int64),
        source_kinds=np.asarray([SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL], dtype=np.int8),
    ).tolist() == [True]
    assert owner.bind_objective_item_sources(
        rows=ROWS,
        item_ids=np.asarray([second], dtype=np.uint64),
        event_ids=np.asarray([101], dtype=np.uint64),
        event_ticks=np.asarray([2], dtype=np.int64),
        source_kinds=np.asarray([SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL], dtype=np.int8),
    ).tolist() == [True]
    for event_id, tick, value in ((100, 1, 0.5), (101, 2, 1.0)):
        token=np.zeros((1, cfg.trace.token_width), dtype=np.float32); token[0,0]=value
        arena.append(
            SubjectVMThoughtEventAppendBatch(
                tick=tick,
                rows=ROWS,
                event_ids=np.asarray([event_id], dtype=np.uint64),
                entity_ids=np.asarray([101], dtype=np.uint64),
                subject_ids=np.asarray([1101], dtype=np.uint64),
                emitted=np.asarray([True]),
                tokens=token,
                parent_count=np.asarray([0], dtype=np.uint8),
                parent_event_ids=np.zeros((1, cfg.thought_event.max_parent_count), dtype=np.uint64),
                parent_weights=np.zeros((1, cfg.thought_event.max_parent_count), dtype=np.float32),
            ),
            owner_entity_ids=np.asarray([101], dtype=np.uint64),
            owner_subject_ids=np.asarray([1101], dtype=np.uint64),
            accounting=SubjectVMThoughtEventAccounting(),
        )
    view=owner.view(ROWS,tick=3).normalized()
    ordinary=_ports(activation,view)
    names=subject_vm_input_port_names(activation)
    probe_name="objective-item-0-source-recall-position-1-match"
    probe_index=names.index(probe_name)
    assert ordinary[0,probe_index]==0.0
    storage.node_expressed[0,0]=True
    storage.node_operator_id[0,0]=OP_LINEAR
    storage.node_activation_period[0,0]=np.uint16(1)
    storage.node_input_port[0,0]=np.int16(probe_index)
    storage.node_input_gate[0,0]=np.float32(1.0)
    storage.node_output_port[0,0]=np.int16(0)
    storage.node_output_gate[0,0]=np.float32(1.0)
    storage.validate_internal()
    request=SubjectVMThoughtEventRecallRequest(
        query_schema="partial-latent-token-cosine-query-v1",
        request_source="test",
        requested=np.asarray([True]),
        query_tokens=np.pad(np.asarray([[1.0]],dtype=np.float32),((0,0),(0,cfg.trace.token_width-1))),
        query_coordinate_mask=np.pad(np.asarray([[True]]),((0,0),(0,cfg.trace.token_width-1))),
    )
    result=runtime.activate(
        rows=ROWS,
        input_values=ordinary,
        tick=3,
        output_width=8,
        thought_event_recall_request=request,
        entity_relation_working_set=view,
    )
    selection=runtime.last_thought_event_recall_selection
    assert selection is not None and selection.multi_event_ids is not None
    assert selection.multi_event_ids.tolist()==[[101,100]]
    assert result.action_potentials[0,0]==np.float32(1.0)
    assert ordinary[0,probe_index]==np.float32(0.0)
