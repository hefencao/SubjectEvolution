from __future__ import annotations

from dataclasses import asdict, replace

import numpy as np
import pytest

from se.policy import Action
from se.subject_vm import (
    OP_LINEAR,
    SUBJECT_VM_RECALL_REQUEST_EMISSION_DISABLED_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_EMISSION_GRAPH_TOKEN_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_PREDICTION_SCHEMA,
    SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_SCHEMA,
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
    SubjectVMRecallRequestEmissionConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
    SubjectVMThoughtEventRecallRequest,
    SubjectVMThoughtTokenBatch,
    SubjectVMTraceConfig,
    subject_vm_recalled_prediction_error_feedback_start,
    load_subject_vm_config,
    validate_subject_vm_config,
)
from se.subject_vm.thought_event import SubjectVMThoughtEventAccounting



def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=1, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _cfg() -> SubjectVMConfig:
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
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
            enabled=True,
            fact_clip=8.0,
            max_ingress_paths=4,
            recalled_prediction_error_schema=SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_SCHEMA,
            recalled_prediction_error_clip=8.0,
        ),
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


def _append_event(runtime: SubjectVMRuntime, *, tick: int, event_id: int, token: np.ndarray, error0: float) -> None:
    assert runtime.storage is not None
    assert runtime.trace_storage is not None
    assert runtime.thought_event_arena is not None
    row = np.asarray([0], dtype=np.int32)
    token_batch = SubjectVMThoughtTokenBatch(
        tick=tick, rows=row, emitted=np.asarray([True]),
        tokens=np.asarray([token], dtype=np.float32),
        action_potentials=np.zeros((1, len(Action)), dtype=np.float32),
    )
    event = _objective(runtime, tick=tick, event_id=event_id)
    runtime.trace_storage.append(
        event, token_batch, owner_entity_ids=runtime.storage.owner_entity_id,
        owner_subject_ids=runtime.storage.owner_subject_id, accounting=runtime.trace_accounting,
    )
    predicted = np.zeros((1, 21), dtype=np.float32)
    error = np.zeros((1, 21), dtype=np.float32)
    error[0, 0] = np.float32(error0)
    runtime.trace_storage.record_prediction_settlement(
        SubjectVMPredictionSettlementBatch(
            tick=tick, rows=row, settled=np.asarray([True]),
            commitment_serial=np.asarray([1000 + event_id], dtype=np.uint64),
            commitment_action_ids=np.asarray([int(Action.HARVEST)], dtype=np.int16),
            event_ids=np.asarray([event_id], dtype=np.uint64),
            prediction_values=predicted, realized_values=predicted + error, error_values=error,
            write_applied=np.asarray([False]),
            updated_node_count=np.asarray([0], dtype=np.uint16),
            updated_edge_count=np.asarray([0], dtype=np.uint16),
        )
    )
    runtime.thought_event_arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=tick, rows=row, event_ids=np.asarray([event_id], dtype=np.uint64),
            entity_ids=runtime.storage.owner_entity_id[row].copy(),
            subject_ids=runtime.storage.owner_subject_id[row].copy(), emitted=np.asarray([True]),
            tokens=np.asarray([token], dtype=np.float32), parent_count=np.zeros(1, dtype=np.uint8),
            parent_event_ids=np.zeros((1, 2), dtype=np.uint64),
            parent_weights=np.zeros((1, 2), dtype=np.float32),
            address_keys=np.zeros((1, 16), dtype=np.float32),
        ),
        owner_entity_ids=runtime.storage.owner_entity_id,
        owner_subject_ids=runtime.storage.owner_subject_id,
        accounting=SubjectVMThoughtEventAccounting(),
    )


def _runtime():
    runtime = SubjectVMRuntime.initialize(
        _cfg(), entity_capacity=1, active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([51], dtype=np.uint64), subject_ids=np.asarray([61], dtype=np.uint64),
    )
    assert runtime.storage is not None
    storage = runtime.storage
    storage.node_expressed[0, 0] = True
    storage.node_operator_id[0, 0] = OP_LINEAR
    storage.node_feedback_port[0, 0] = np.int16(
        subject_vm_recalled_prediction_error_feedback_start(runtime.cfg.feedback_ingress)
    )
    storage.node_feedback_gate[0, 0] = np.float32(1.0)
    matching = np.asarray([0.0, 1.0, 0.0, 0.8, 0.0, 0.6, 0.0, 1.2], dtype=np.float32)
    distractor = matching.copy(); distractor[[1, 3, 5, 7]] *= -1.0
    _append_event(runtime, tick=10, event_id=1001, token=matching, error0=0.75)
    _append_event(runtime, tick=11, event_id=1002, token=distractor, error0=-2.0)
    query = np.zeros((1, 8), dtype=np.float32); query[0, [1, 3, 5, 7]] = matching[[1, 3, 5, 7]]
    mask = np.zeros((1, 8), dtype=bool); mask[0, [1, 3, 5, 7]] = True
    request = SubjectVMThoughtEventRecallRequest(
        query_schema=SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
        request_source="neutral-predictor", requested=np.asarray([True]),
        query_tokens=query, query_coordinate_mask=mask,
    )
    return runtime, request


def _emission_cfg() -> SubjectVMRecallRequestEmissionConfig:
    return SubjectVMRecallRequestEmissionConfig(
        schema=SUBJECT_VM_RECALL_REQUEST_EMISSION_GRAPH_TOKEN_SCHEMA,
        enabled=True,
        request_token_port=0,
        request_threshold=0.5,
        query_token_ports=(1,),
    )


def _runtime_with_emission():
    runtime, request = _runtime()
    runtime.cfg = replace(
        runtime.cfg,
        thought_event=replace(
            runtime.cfg.thought_event,
            recall=replace(
                runtime.cfg.thought_event.recall,
                request_emission=_emission_cfg(),
            ),
        ),
    )
    # Storage owns the same frozen config contract as runtime.
    assert runtime.storage is not None
    runtime.storage.cfg = runtime.cfg
    storage = runtime.storage

    # Node 0 already reads the recalled historical prediction error coordinate 0.
    # Also expose it as the request control coordinate.
    storage.node_trace_port[0, 0] = np.int16(0)
    storage.node_trace_gate[0, 0] = np.float32(1.0)

    # Node 1 receives a zero-delay phase-later transformation of node 0 and emits
    # a separate latent query coordinate.  The adapter sees only the graph-produced
    # token after the full ordinary activation has completed.
    storage.node_expressed[0, 1] = True
    storage.node_operator_id[0, 1] = OP_LINEAR
    storage.node_activation_period[0, 1] = np.uint16(1)
    storage.node_activation_phase[0, 0] = np.uint8(0)
    storage.node_activation_phase[0, 1] = np.uint8(1)
    storage.node_trace_port[0, 1] = np.int16(1)
    storage.node_trace_gate[0, 1] = np.float32(1.0)

    storage.edge_expressed[0, 0] = True
    storage.edge_source[0, 0] = np.int32(0)
    storage.edge_target[0, 0] = np.int32(1)
    storage.edge_forward_gate[0, 0] = np.float32(2.0)
    storage.edge_delay[0, 0] = np.uint16(0)
    storage.edge_bandwidth[0, 0] = np.float32(8.0)
    storage.edge_phase_mask[0, 0] = np.uint8(1)
    storage.validate_internal()
    return runtime, request


def test_qe0_request_emission_is_default_off_and_json_roundtrips() -> None:
    base = _cfg()
    assert base.thought_event.recall.request_emission == SubjectVMRecallRequestEmissionConfig()
    restored = load_subject_vm_config(asdict(base))
    assert restored.thought_event.recall.request_emission.schema == SUBJECT_VM_RECALL_REQUEST_EMISSION_DISABLED_SCHEMA

    enabled = replace(
        base,
        thought_event=replace(
            base.thought_event,
            recall=replace(base.thought_event.recall, request_emission=_emission_cfg()),
        ),
    )
    validate_subject_vm_config(enabled)
    restored_enabled = load_subject_vm_config(asdict(enabled))
    assert restored_enabled.thought_event.recall.request_emission == _emission_cfg()


def test_qe0_emission_requires_latent_shared_recall_and_disjoint_control_query_ports() -> None:
    base = _cfg()
    with pytest.raises(ValueError, match="control port must be excluded"):
        validate_subject_vm_config(
            replace(
                base,
                thought_event=replace(
                    base.thought_event,
                    recall=replace(
                        base.thought_event.recall,
                        request_emission=replace(_emission_cfg(), query_token_ports=(0, 1)),
                    ),
                ),
            )
        )
    with pytest.raises(ValueError, match="latent-token Shared Recall schema"):
        validate_subject_vm_config(
            replace(
                base,
                thought_event=replace(
                    base.thought_event,
                    recall=SubjectVMThoughtEventRecallConfig(
                        schema="single-fact-addressed-prior-thought-event-recall-v1",
                        enabled=True,
                        content_mode="identity",
                        min_age_ticks=1,
                        max_ingress_paths=1,
                        request_emission=_emission_cfg(),
                    ),
                ),
            )
        )


def test_qe0_historical_error_is_transformed_into_ephemeral_next_recall_request_in_one_activation() -> None:
    runtime, initial_request = _runtime_with_emission()
    result = runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=12,
        output_width=len(Action),
        thought_event_recall_request=initial_request,
    )
    assert runtime.last_thought_event_recall_selection is not None
    assert runtime.last_thought_event_recall_selection.event_ids.tolist() == [1001]
    emitted = result.emitted_recall_request
    assert emitted is not None
    assert emitted.query_schema == SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA
    assert emitted.request_source == "graph-token-emission"
    assert emitted.requested.tolist() == [True]
    assert emitted.query_coordinate_mask.tolist() == [[False, True, False, False, False, False, False, False]]
    # historical error0=0.75 -> node0 token[0]=0.75 (request gate), then a
    # zero-delay phase-later edge with gate 2.0 -> token[1]=1.5 (query state).
    assert emitted.query_tokens[0, 0] == pytest.approx(0.75)
    assert emitted.query_tokens[0, 1] == pytest.approx(1.5)
    assert runtime.last_emitted_thought_event_recall_request is emitted
    # Emission itself does not perform another memory selection.
    assert runtime.thought_event_recall_accounting.selected_events == 1


def test_qe0_evidence_cut_preserves_initial_selection_but_suppresses_emitted_request() -> None:
    runtime, initial_request = _runtime_with_emission()
    assert runtime.trace_storage is not None
    assert runtime.trace_storage.prediction_evidence_valid is not None
    runtime.trace_storage.prediction_evidence_valid[:] = False
    result = runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=12,
        output_width=len(Action),
        thought_event_recall_request=initial_request,
    )
    assert runtime.last_thought_event_recall_selection is not None
    assert runtime.last_thought_event_recall_selection.event_ids.tolist() == [1001]
    emitted = result.emitted_recall_request
    assert emitted is not None
    assert emitted.requested.tolist() == [False]
    assert emitted.query_tokens[0, 0] == pytest.approx(0.0)
    assert emitted.query_tokens[0, 1] == pytest.approx(0.0)


def test_qe0_emission_cut_preserves_graph_transformation_without_creating_request() -> None:
    runtime, initial_request = _runtime_with_emission()
    runtime.cfg = replace(
        runtime.cfg,
        thought_event=replace(
            runtime.cfg.thought_event,
            recall=replace(
                runtime.cfg.thought_event.recall,
                request_emission=SubjectVMRecallRequestEmissionConfig(),
            ),
        ),
    )
    assert runtime.storage is not None
    runtime.storage.cfg = runtime.cfg
    result = runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=12,
        output_width=len(Action),
        thought_event_recall_request=initial_request,
    )
    assert runtime.last_thought_event_recall_selection is not None
    assert runtime.last_thought_event_recall_selection.event_ids.tolist() == [1001]
    assert result.thought_tokens is not None
    assert result.thought_tokens.tokens[0, 0] == pytest.approx(0.75)
    assert result.thought_tokens.tokens[0, 1] == pytest.approx(1.5)
    assert result.emitted_recall_request is None
    assert runtime.last_emitted_thought_event_recall_request is None


def test_qe0_initial_request_source_does_not_change_emitted_query() -> None:
    predictor, pred_request = _runtime_with_emission()
    solver, solver_request = _runtime_with_emission()
    solver_request = replace(solver_request, request_source="general-solver")
    pred_result = predictor.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=12,
        output_width=len(Action),
        thought_event_recall_request=pred_request,
    )
    solver_result = solver.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=12,
        output_width=len(Action),
        thought_event_recall_request=solver_request,
    )
    assert pred_result.emitted_recall_request is not None
    assert solver_result.emitted_recall_request is not None
    np.testing.assert_array_equal(
        pred_result.emitted_recall_request.requested,
        solver_result.emitted_recall_request.requested,
    )
    np.testing.assert_array_equal(
        pred_result.emitted_recall_request.query_coordinate_mask,
        solver_result.emitted_recall_request.query_coordinate_mask,
    )
    np.testing.assert_allclose(
        pred_result.emitted_recall_request.query_tokens,
        solver_result.emitted_recall_request.query_tokens,
        rtol=0.0,
        atol=0.0,
    )
