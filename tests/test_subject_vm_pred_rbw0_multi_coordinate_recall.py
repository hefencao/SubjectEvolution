from __future__ import annotations

from dataclasses import asdict

import numpy as np
import pytest

from se.policy import Action
from se.subject_vm import (
    OBJECTIVE_EVENT_DELTA_NAMES,
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMObjectiveEventBatch,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
    SubjectVMTraceConfig,
    load_subject_vm_config,
)
from se.subject_vm.config import (
    SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_MULTI_INGRESS_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_SCHEMA,
)
from se.subject_vm.thought_event import SubjectVMThoughtEventAccounting


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(
            name=name,
            node_capacity=2,
            edge_capacity=2,
            update_period=1,
        )
        for name in SUBJECT_VM_REGION_NAMES
    )


def _config(*, schema: str, max_ingress_paths: int) -> SubjectVMConfig:
    return SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3_SCHEMA,
        node_state_width=3,
        regions=_regions(),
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
            retention_ticks=16,
        ),
        thought_event=SubjectVMThoughtEventConfig(
            schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
            enabled=True,
            capacity_per_subject=4,
            max_parent_count=2,
            retention_ticks=16,
            recall=SubjectVMThoughtEventRecallConfig(
                schema=schema,
                enabled=True,
                content_mode="identity",
                min_age_ticks=1,
                max_ingress_paths=max_ingress_paths,
                ingress_per_path_cost_units=3,
            ),
        ),
    )


def _runtime(cfg: SubjectVMConfig) -> SubjectVMRuntime:
    return SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([11], dtype=np.uint64),
        subject_ids=np.asarray([21], dtype=np.uint64),
    )


def _append_memory(runtime: SubjectVMRuntime) -> np.ndarray:
    arena = runtime.thought_event_arena
    assert arena is not None
    token = np.asarray([[0.5, -1.0, 2.0, 3.0]], dtype=np.float32)
    address = np.zeros((1, arena.address_width), dtype=np.float32)
    address[0, 0] = 1.0
    address[0, 1] = 1.0
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=4,
            rows=np.asarray([0], dtype=np.int32),
            event_ids=np.asarray([401], dtype=np.uint64),
            entity_ids=np.asarray([11], dtype=np.uint64),
            subject_ids=np.asarray([21], dtype=np.uint64),
            emitted=np.asarray([True]),
            tokens=token,
            parent_count=np.asarray([0], dtype=np.uint8),
            parent_event_ids=np.zeros((1, arena.max_parent_count), dtype=np.uint64),
            parent_weights=np.zeros((1, arena.max_parent_count), dtype=np.float32),
            address_keys=address,
        ),
        owner_entity_ids=np.asarray([11], dtype=np.uint64),
        owner_subject_ids=np.asarray([21], dtype=np.uint64),
        accounting=SubjectVMThoughtEventAccounting(),
    )
    return address


def test_pred_rbw0_legacy_fact_addressed_schema_remains_single_path() -> None:
    legacy = _config(
        schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_SCHEMA,
        max_ingress_paths=2,
    )
    with pytest.raises(ValueError, match="exactly one ingress path"):
        load_subject_vm_config(asdict(legacy))


def test_pred_rbw0_new_schema_accepts_bounded_multiple_paths_only() -> None:
    cfg = _config(
        schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_MULTI_INGRESS_SCHEMA,
        max_ingress_paths=4,
    )
    restored = load_subject_vm_config(asdict(cfg))
    assert restored.thought_event.recall.max_ingress_paths == 4

    too_wide = _config(
        schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_MULTI_INGRESS_SCHEMA,
        max_ingress_paths=5,
    )
    with pytest.raises(ValueError, match="bounded multi-coordinate recall"):
        load_subject_vm_config(asdict(too_wide))


def test_pred_rbw0_one_selected_memory_drives_four_coordinates_in_same_activation() -> None:
    cfg = _config(
        schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_MULTI_INGRESS_SCHEMA,
        max_ingress_paths=4,
    )
    runtime = _runtime(cfg)
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, :4] = True
    storage.node_operator_id[0, :4] = OP_LINEAR
    storage.node_activation_period[0, :4] = np.uint16(1)
    storage.node_activation_phase[0, :4] = np.uint8(0)
    storage.node_recall_port[0, :4] = np.asarray([0, 1, 2, 3], dtype=np.int16)
    storage.node_recall_gate[0, :4] = np.float32(1.0)
    storage.validate_internal()

    current = _append_memory(runtime)
    result = runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=current,
        tick=5,
        output_width=len(Action),
        contribution_trace_rows=np.asarray([0], dtype=np.int32),
    )

    np.testing.assert_allclose(
        storage.node_state[0, :4, 0],
        np.asarray([0.5, -1.0, 2.0, 3.0], dtype=np.float32),
        rtol=0.0,
        atol=1e-7,
    )
    assert runtime.thought_event_recall_accounting.selected_events == 1
    assert runtime.thought_event_recall_accounting.ingress_paths == 4
    assert runtime.thought_event_recall_accounting.counted_ingress_cost_units == 12
    trace = result.contribution_trace
    assert trace is not None
    row_trace = trace.records[0]
    recalled = {
        int(item["node_index"]): (int(item["recall_token_port"]), float(item["recall_value"]))
        for item in row_trace["node_activations"]
        if item["recall_token_port"] is not None and int(item["recall_token_port"]) >= 0
    }
    assert recalled == {0: (0, 0.5), 1: (1, -1.0), 2: (2, 2.0), 3: (3, 3.0)}


def test_pred_rbw0_multi_ingress_keeps_one_parent_identity_without_fake_gate_aggregate() -> None:
    cfg = _config(
        schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_MULTI_INGRESS_SCHEMA,
        max_ingress_paths=4,
    )
    runtime = _runtime(cfg)
    storage = runtime.storage
    arena = runtime.thought_event_arena
    assert storage is not None and arena is not None
    storage.node_expressed[0, :4] = True
    storage.node_operator_id[0, :4] = OP_LINEAR
    storage.node_activation_period[0, :4] = np.uint16(1)
    storage.node_activation_phase[0, :4] = np.uint8(0)
    storage.node_recall_port[0, :4] = np.asarray([0, 1, 2, 3], dtype=np.int16)
    storage.node_recall_gate[0, :4] = np.asarray([0.25, -0.5, 1.0, -1.5], dtype=np.float32)
    storage.node_trace_port[0, 0] = np.int16(0)
    storage.node_trace_gate[0, 0] = np.float32(1.0)
    storage.validate_internal()

    current = _append_memory(runtime)
    runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=current,
        tick=5,
        output_width=len(Action),
    )
    runtime.commit_objective_events(
        SubjectVMObjectiveEventBatch(
            tick=5,
            rows=np.asarray([0], dtype=np.int32),
            event_ids=np.asarray([501], dtype=np.uint64),
            entity_ids=np.asarray([11], dtype=np.uint64),
            subject_ids=np.asarray([21], dtype=np.uint64),
            action_ids=np.asarray([int(Action.REST)], dtype=np.int16),
            target_subject_ids=np.asarray([0], dtype=np.uint64),
            success=np.asarray([True]),
            failure_reason=np.asarray([0], dtype=np.uint8),
            sampled_probability=np.asarray([1.0], dtype=np.float32),
            objective_delta=np.zeros((1, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32),
            resolution_resource_delta=np.zeros((1, 4), dtype=np.float32),
            resolution_internal_resource_delta=np.zeros((1, 4), dtype=np.float32),
            resolution_energy_cost=np.zeros(1, dtype=np.float32),
        )
    )
    child_slot = arena.latest_slot(0)
    assert child_slot is not None
    assert int(arena.event_id[0, child_slot]) == 501
    assert int(arena.parent_count[0, child_slot]) == 1
    assert int(arena.parent_event_id[0, child_slot, 0]) == 401
    # Multi-coordinate recall cannot be faithfully collapsed into one signed gate.
    # The parent scalar is therefore only a non-zero lineage sentinel; per-path
    # gates remain in SubjectVMStorage/contribution traces.
    assert float(arena.parent_weight[0, child_slot, 0]) == 1.0
