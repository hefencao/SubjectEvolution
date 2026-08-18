from __future__ import annotations

from dataclasses import asdict

import numpy as np
import pytest

from se.policy import Action
from se.subject_vm import (
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
    SubjectVMThoughtEventRecallRequest,
    SubjectVMTraceConfig,
    load_subject_vm_config,
)
from se.subject_vm.thought_event import SubjectVMThoughtEventAccounting


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _config(*, schema: str = SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA) -> SubjectVMConfig:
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
            capacity_per_subject=8,
            max_parent_count=2,
            retention_ticks=16,
            recall=SubjectVMThoughtEventRecallConfig(
                schema=schema,
                enabled=True,
                content_mode="identity",
                min_age_ticks=1,
                max_ingress_paths=4 if schema == SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA else 1,
                query_similarity_threshold=0.8 if schema == SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA else 0.0,
            ),
        ),
    )


def _runtime(*, schema: str = SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA) -> SubjectVMRuntime:
    runtime = SubjectVMRuntime.initialize(
        _config(schema=schema),
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([11], dtype=np.uint64),
        subject_ids=np.asarray([21], dtype=np.uint64),
    )
    storage = runtime.storage
    assert storage is not None
    path_count = 4 if schema == SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA else 1
    storage.node_expressed[0, :path_count] = True
    storage.node_operator_id[0, :path_count] = OP_LINEAR
    storage.node_activation_period[0, :path_count] = np.uint16(1)
    storage.node_activation_phase[0, :path_count] = np.uint8(0)
    storage.node_recall_port[0, :path_count] = np.arange(path_count, dtype=np.int16)
    storage.node_recall_gate[0, :path_count] = np.float32(1.0)
    storage.validate_internal()
    arena = runtime.thought_event_arena
    assert arena is not None
    for tick, event_id, token in (
        (4, 401, [0.25, 2.0, 7.0, 4.0]),
        (5, 402, [7.5, -2.0, 0.5, -4.0]),
    ):
        arena.append(
            SubjectVMThoughtEventAppendBatch(
                tick=tick,
                rows=np.asarray([0], dtype=np.int32),
                event_ids=np.asarray([event_id], dtype=np.uint64),
                entity_ids=np.asarray([11], dtype=np.uint64),
                subject_ids=np.asarray([21], dtype=np.uint64),
                emitted=np.asarray([True]),
                tokens=np.asarray([token], dtype=np.float32),
                parent_count=np.asarray([0], dtype=np.uint8),
                parent_event_ids=np.zeros((1, arena.max_parent_count), dtype=np.uint64),
                parent_weights=np.zeros((1, arena.max_parent_count), dtype=np.float32),
                address_keys=np.zeros((1, arena.address_width), dtype=np.float32),
            ),
            owner_entity_ids=np.asarray([11], dtype=np.uint64),
            owner_subject_ids=np.asarray([21], dtype=np.uint64),
            accounting=SubjectVMThoughtEventAccounting(),
        )
    return runtime


def _request(source: str, *, requested: bool = True) -> SubjectVMThoughtEventRecallRequest:
    # Coordinates 0 and 2 deliberately contain distractor-like garbage.  They
    # are masked out; only latent coordinates 1 and 3 address memory.
    return SubjectVMThoughtEventRecallRequest(
        query_schema=SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
        request_source=source,
        requested=np.asarray([requested]),
        query_tokens=np.asarray([[99.0, 1.0, -99.0, 2.0]], dtype=np.float32),
        query_coordinate_mask=np.asarray([[False, True, False, True]], dtype=bool),
    )


def _activate(runtime: SubjectVMRuntime, source: str, *, requested: bool = True) -> tuple[int, np.ndarray]:
    runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=6,
        output_width=len(Action),
        thought_event_recall_request=_request(source, requested=requested),
    )
    selection = runtime.last_thought_event_recall_selection
    assert selection is not None
    event_id = int(selection.event_ids[0])
    state = runtime.storage.node_state[0, :4, 0].copy()  # type: ignore[union-attr]
    return event_id, state


def test_pred_lrq0_config_is_opt_in_and_keeps_legacy_schema_query_free() -> None:
    restored = load_subject_vm_config(asdict(_config()))
    assert restored.thought_event.recall.query_similarity_threshold == pytest.approx(0.8)
    legacy = _config(schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_SCHEMA)
    restored_legacy = load_subject_vm_config(asdict(legacy))
    assert restored_legacy.thought_event.recall.query_similarity_threshold == 0.0


def test_pred_lrq0_partial_latent_query_selects_older_match_and_reads_same_token() -> None:
    runtime = _runtime()
    event_id, state = _activate(runtime, "neutral-predictor")
    assert event_id == 401
    np.testing.assert_allclose(state, [0.25, 2.0, 7.0, 4.0], rtol=0.0, atol=1e-7)
    selection = runtime.last_thought_event_recall_selection
    assert selection is not None
    assert selection.request_source == "neutral-predictor"
    assert selection.query_schema == SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA
    assert float(selection.similarities[0]) == pytest.approx(1.0)  # type: ignore[index]
    assert runtime.thought_event_recall_accounting.ingress_paths == 4


def test_pred_lrq0_request_source_is_provenance_only() -> None:
    predictor = _runtime()
    solver = _runtime()
    pred_event, pred_state = _activate(predictor, "neutral-predictor")
    solver_event, solver_state = _activate(solver, "general-solver")
    assert pred_event == solver_event == 401
    np.testing.assert_array_equal(pred_state, solver_state)
    pred_selection = predictor.last_thought_event_recall_selection
    solver_selection = solver.last_thought_event_recall_selection
    assert pred_selection is not None and solver_selection is not None
    assert float(pred_selection.similarities[0]) == float(solver_selection.similarities[0])  # type: ignore[index]
    assert pred_selection.request_source != solver_selection.request_source


def test_pred_lrq0_unrequested_row_preserves_structure_but_has_no_selection_or_ingress() -> None:
    runtime = _runtime()
    event_id, state = _activate(runtime, "general-solver", requested=False)
    assert event_id == 0
    np.testing.assert_allclose(state, 0.0, rtol=0.0, atol=1e-7)
    assert runtime.thought_event_recall_accounting.selected_events == 0
    assert runtime.thought_event_recall_accounting.ingress_paths == 0


def test_pred_lrq0_legacy_fact_addressed_schema_rejects_branch_request() -> None:
    runtime = _runtime(schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_SCHEMA)
    with pytest.raises(ValueError, match="does not accept a branch latent-token request"):
        runtime.activate(
            rows=np.asarray([0], dtype=np.int32),
            input_values=np.zeros((1, 16), dtype=np.float32),
            tick=6,
            output_width=len(Action),
            thought_event_recall_request=_request("neutral-predictor"),
        )
