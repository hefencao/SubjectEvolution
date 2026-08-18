from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from se.policy import Action
from se.subject_vm import (
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_PREDICTION_ERROR_INGRESS_SCHEMA,
    SUBJECT_VM_PREDICTION_SCHEMA,
    SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMObjectiveEventBatch,
    SubjectVMPredictionConfig,
    SubjectVMPredictionSettlementBatch,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
    SubjectVMThoughtEventRecallRequest,
    SubjectVMThoughtTokenBatch,
    SubjectVMTraceConfig,
    subject_vm_feedback_event_width,
    subject_vm_prediction_error_feedback_start,
    subject_vm_recalled_prediction_error_feedback_start,
    validate_subject_vm_config,
)
from se.subject_vm.activation import OP_LINEAR
from se.subject_vm.thought_event import SubjectVMThoughtEventAccounting


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=1, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _cfg(*, latest_error: bool = False) -> SubjectVMConfig:
    feedback = SubjectVMFeedbackIngressConfig(
        schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
        enabled=True,
        fact_clip=8.0,
        max_ingress_paths=4,
        prediction_error_schema=(SUBJECT_VM_PREDICTION_ERROR_INGRESS_SCHEMA if latest_error else "disabled"),
        prediction_error_clip=8.0 if latest_error else 0.0,
        recalled_prediction_error_schema=SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_SCHEMA,
        recalled_prediction_error_clip=8.0,
    )
    cfg = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3_SCHEMA,
        node_state_width=2,
        regions=_regions(),
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=16.0,
            output_clip=16.0,
        ),
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=8,
            token_clip=16.0,
            capacity_per_subject=4,
            retention_ticks=32,
        ),
        thought_event=SubjectVMThoughtEventConfig(
            schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
            enabled=True,
            capacity_per_subject=4,
            max_parent_count=2,
            retention_ticks=32,
            recall=SubjectVMThoughtEventRecallConfig(
                schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
                enabled=True,
                content_mode="identity",
                min_age_ticks=1,
                max_ingress_paths=4,
                query_similarity_threshold=0.8,
            ),
        ),
        feedback_ingress=feedback,
        prediction=SubjectVMPredictionConfig(
            schema=SUBJECT_VM_PREDICTION_SCHEMA,
            enabled=True,
            max_active_paths=1,
            prediction_clip=8.0,
            error_clip=8.0,
            learning_rate=0.5,
            learned_delta_clip=8.0,
            write_enabled=False,
            action_conditioning_enabled=True,
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _objective(runtime: SubjectVMRuntime, *, tick: int, event_id: int) -> SubjectVMObjectiveEventBatch:
    assert runtime.storage is not None
    return SubjectVMObjectiveEventBatch(
        tick=tick,
        rows=np.asarray([0], dtype=np.int32),
        event_ids=np.asarray([event_id], dtype=np.uint64),
        entity_ids=runtime.storage.owner_entity_id[[0]].copy(),
        subject_ids=runtime.storage.owner_subject_id[[0]].copy(),
        action_ids=np.asarray([int(Action.HARVEST)], dtype=np.int16),
        target_subject_ids=np.asarray([0], dtype=np.uint64),
        success=np.asarray([False]),
        failure_reason=np.asarray([1], dtype=np.uint8),
        sampled_probability=np.asarray([0.25], dtype=np.float32),
        objective_delta=np.zeros((1, 12), dtype=np.float32),
        resolution_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_internal_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_energy_cost=np.zeros(1, dtype=np.float32),
    )


def _append_event(
    runtime: SubjectVMRuntime,
    *,
    tick: int,
    event_id: int,
    token: np.ndarray,
    error0: float,
) -> None:
    assert runtime.storage is not None
    assert runtime.trace_storage is not None
    assert runtime.thought_event_arena is not None
    row = np.asarray([0], dtype=np.int32)
    token_batch = SubjectVMThoughtTokenBatch(
        tick=tick,
        rows=row,
        emitted=np.asarray([True]),
        tokens=np.asarray([token], dtype=np.float32),
        action_potentials=np.zeros((1, len(Action)), dtype=np.float32),
    )
    event = _objective(runtime, tick=tick, event_id=event_id)
    runtime.trace_storage.append(
        event,
        token_batch,
        owner_entity_ids=runtime.storage.owner_entity_id,
        owner_subject_ids=runtime.storage.owner_subject_id,
        accounting=runtime.trace_accounting,
    )
    predicted = np.zeros((1, 21), dtype=np.float32)
    error = np.zeros((1, 21), dtype=np.float32)
    error[0, 0] = np.float32(error0)
    runtime.trace_storage.record_prediction_settlement(
        SubjectVMPredictionSettlementBatch(
            tick=tick,
            rows=row,
            settled=np.asarray([True]),
            commitment_serial=np.asarray([1000 + event_id], dtype=np.uint64),
            commitment_action_ids=np.asarray([int(Action.HARVEST)], dtype=np.int16),
            event_ids=np.asarray([event_id], dtype=np.uint64),
            prediction_values=predicted,
            realized_values=predicted + error,
            error_values=error,
            write_applied=np.asarray([False]),
            updated_node_count=np.asarray([0], dtype=np.uint16),
            updated_edge_count=np.asarray([0], dtype=np.uint16),
        )
    )
    runtime.thought_event_arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=tick,
            rows=row,
            event_ids=np.asarray([event_id], dtype=np.uint64),
            entity_ids=runtime.storage.owner_entity_id[row].copy(),
            subject_ids=runtime.storage.owner_subject_id[row].copy(),
            emitted=np.asarray([True]),
            tokens=np.asarray([token], dtype=np.float32),
            parent_count=np.zeros(1, dtype=np.uint8),
            parent_event_ids=np.zeros((1, 2), dtype=np.uint64),
            parent_weights=np.zeros((1, 2), dtype=np.float32),
            address_keys=np.zeros((1, 16), dtype=np.float32),
        ),
        owner_entity_ids=runtime.storage.owner_entity_id,
        owner_subject_ids=runtime.storage.owner_subject_id,
        accounting=SubjectVMThoughtEventAccounting(),
    )


def _runtime() -> tuple[SubjectVMRuntime, SubjectVMThoughtEventRecallRequest]:
    runtime = SubjectVMRuntime.initialize(
        _cfg(),
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([51], dtype=np.uint64),
        subject_ids=np.asarray([61], dtype=np.uint64),
    )
    assert runtime.storage is not None
    storage = runtime.storage
    # One graph node reads only historical-error coordinate 0 and emits Action 0.
    storage.node_expressed[0, 0] = True
    storage.node_operator_id[0, 0] = OP_LINEAR
    storage.node_feedback_port[0, 0] = np.int16(
        subject_vm_recalled_prediction_error_feedback_start(runtime.cfg.feedback_ingress)
    )
    storage.node_feedback_gate[0, 0] = np.float32(2.0)
    storage.node_output_port[0, 0] = np.int16(0)
    storage.node_output_gate[0, 0] = np.float32(1.0)
    storage.validate_internal()

    matching = np.asarray([0.0, 1.0, 0.0, 0.8, 0.0, 0.6, 0.0, 1.2], dtype=np.float32)
    distractor = matching.copy()
    distractor[[1, 3, 5, 7]] *= -1.0
    _append_event(runtime, tick=10, event_id=1001, token=matching, error0=0.75)
    _append_event(runtime, tick=11, event_id=1002, token=distractor, error0=-2.0)
    query = np.zeros((1, 8), dtype=np.float32)
    query[0, [1, 3, 5, 7]] = matching[[1, 3, 5, 7]]
    mask = np.zeros((1, 8), dtype=bool)
    mask[0, [1, 3, 5, 7]] = True
    request = SubjectVMThoughtEventRecallRequest(
        query_schema=SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
        request_source="neutral-predictor",
        requested=np.asarray([True]),
        query_tokens=query,
        query_coordinate_mask=mask,
    )
    return runtime, request


def test_feedback_width_keeps_latest_and_recalled_prediction_error_segments_disjoint() -> None:
    recalled_only = _cfg(latest_error=False).feedback_ingress
    both = _cfg(latest_error=True).feedback_ingress
    assert subject_vm_recalled_prediction_error_feedback_start(recalled_only) == subject_vm_prediction_error_feedback_start(recalled_only)
    assert subject_vm_feedback_event_width(recalled_only) == subject_vm_recalled_prediction_error_feedback_start(recalled_only) + 21
    assert subject_vm_recalled_prediction_error_feedback_start(both) == subject_vm_prediction_error_feedback_start(both) + 21
    assert subject_vm_feedback_event_width(both) == subject_vm_recalled_prediction_error_feedback_start(both) + 21


def test_recalled_historical_prediction_error_enters_same_live_activation_with_selected_event_identity() -> None:
    runtime, request = _runtime()
    result = runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=12,
        output_width=8,
        contribution_trace_rows=np.asarray([0], dtype=np.int32),
        thought_event_recall_request=request,
    )
    assert runtime.last_thought_event_recall_selection is not None
    assert runtime.last_thought_event_recall_selection.event_ids.tolist() == [1001]
    assert result.action_potentials[0, 0] == pytest.approx(1.5)
    assert runtime.feedback_ingress_accounting.selected_recalled_prediction_error_rows == 1
    assert result.contribution_trace is not None
    record = result.contribution_trace.records[0]
    assert record["recalled_event_id"] == 1001
    assert record["recalled_prediction_error_event_id"] == 1001
    assert record["recalled_prediction_error_event_tick"] == 10
    node = next(n for n in record["node_activations"] if n["node_index"] == 0)
    assert node["feedback_value"] == pytest.approx(0.75)
    assert node["feedback_contribution"] == pytest.approx(1.5)


def test_request_cut_preserves_configured_feedback_path_but_has_zero_historical_error_ingress() -> None:
    runtime, request = _runtime()
    cut = replace(request, requested=np.asarray([False]))
    result = runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=12,
        output_width=8,
        contribution_trace_rows=np.asarray([0], dtype=np.int32),
        thought_event_recall_request=cut,
    )
    assert runtime.storage is not None
    assert int(runtime.storage.node_feedback_port[0, 0]) >= 0
    assert runtime.last_thought_event_recall_selection is not None
    assert runtime.last_thought_event_recall_selection.event_ids.tolist() == [0]
    assert result.action_potentials[0, 0] == pytest.approx(0.0)
    assert runtime.feedback_ingress_accounting.selected_recalled_prediction_error_rows == 0
    assert result.contribution_trace is not None
    assert result.contribution_trace.records[0]["recalled_prediction_error_event_id"] == 0


def test_evidence_cut_keeps_shared_recall_selection_but_removes_historical_error_graph_effect() -> None:
    runtime, request = _runtime()
    assert runtime.trace_storage is not None
    assert runtime.trace_storage.prediction_evidence_valid is not None
    runtime.trace_storage.prediction_evidence_valid[:] = False
    result = runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=12,
        output_width=8,
        contribution_trace_rows=np.asarray([0], dtype=np.int32),
        thought_event_recall_request=request,
    )
    assert runtime.last_thought_event_recall_selection is not None
    assert runtime.last_thought_event_recall_selection.event_ids.tolist() == [1001]
    assert result.action_potentials[0, 0] == pytest.approx(0.0)
    assert runtime.feedback_ingress_accounting.selected_recalled_prediction_error_rows == 0
    assert result.contribution_trace is not None
    record = result.contribution_trace.records[0]
    assert record["recalled_event_id"] == 1001
    assert record["recalled_prediction_error_event_id"] == 0
