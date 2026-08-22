"""SUBJECT-NN-E2 deterministic mechanism tests for the candidate route."""
from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from se.subject_vm import (
    SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
    SubjectVMRuntime,
    derive_action_candidates,
    subject_vm_candidate_route_enabled,
)
from se.subject_vm import SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA
from tests.test_subject_vm_prediction_error_ingress import _cfg as _base_config

TOKEN_WIDTH = 24
ACTION_PORTS = tuple(range(8, 16))
ARGUMENT_PORTS = (16, 17, 18)


def _config_with_route(enabled: bool):
    cfg = _base_config(error_ingress=False)
    activation = cfg.activation
    if enabled:
        activation = replace(
            activation,
            candidate_action_token_ports=ACTION_PORTS,
            candidate_argument_token_ports=ARGUMENT_PORTS,
        )
        emission = replace(
            cfg.thought_event.recall.request_emission,
            enabled=True,
            schema=SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
            query_token_ports=(20,),
        )
        recall = replace(cfg.thought_event.recall, enabled=True, request_emission=emission)
        thought_event = replace(
            cfg.thought_event,
            enabled=True,
            recall=recall,
        )
        return replace(
            cfg,
            activation=activation,
            trace=replace(cfg.trace, token_width=TOKEN_WIDTH),
            thought_event=thought_event,
        )
    return replace(cfg, activation=activation)


def _operation(tokens_rows, emitted):
    tokens = np.zeros((len(tokens_rows), TOKEN_WIDTH), dtype=np.float32)
    for i, row in enumerate(tokens_rows):
        for coordinate in row:
            tokens[i, coordinate] = 1.0
    return tokens, np.asarray(emitted, dtype=bool)


def test_route_enabled_requires_both_port_groups() -> None:
    assert not subject_vm_candidate_route_enabled(_config_with_route(False).activation)
    assert subject_vm_candidate_route_enabled(_config_with_route(True).activation)


def test_derive_exactly_one_semantics_and_fail_closed_counters() -> None:
    # row0: action A1 + argument coord 17 -> emitted candidate with arg port value
    # row1: two positive actions -> ambiguous drop
    # row2: zero actions -> silent
    # row3: one action + two arguments -> ambiguous drop
    tokens, emitted = _operation(
        [
            {9, ARGUMENT_PORTS[1]},
            {10, 11},
            {},
            {12, ARGUMENT_PORTS[0], ARGUMENT_PORTS[2]},
            {},
        ],
        [True, True, True, True, False],
    )
    batch, acc = derive_action_candidates(
        operation_tokens=tokens,
        emitted=emitted,
        action_ports=ACTION_PORTS,
        argument_ports=ARGUMENT_PORTS,
    )
    assert batch is not None and batch.rows.tolist() == [0]
    assert batch.action_ids.tolist() == [1]
    assert batch.argument_coordinates.tolist() == [[1]]  # Objective-Fact coordinate = index in declared group
    assert batch.entity_reference_slots.tolist() == [-1]
    assert batch.argument_values.tolist() == [[1.0]]
    assert acc.rows_seen == 5
    assert acc.emitted_candidates == 1
    assert acc.silent_rows == 1
    assert acc.ambiguous_action_rows == 1
    assert acc.ambiguous_argument_rows == 1


def test_derive_preserves_noncontiguous_world_rows() -> None:
    tokens, emitted = _operation([{9}, {10}], [True, True])
    batch, _ = derive_action_candidates(
        operation_tokens=tokens,
        emitted=emitted,
        action_ports=ACTION_PORTS,
        argument_ports=ARGUMENT_PORTS,
        rows=np.asarray([3, 25], dtype=np.int32),
    )
    assert batch is not None
    assert batch.rows.tolist() == [3, 25]


def test_derive_rejects_misdeclared_ports() -> None:
    tokens, emitted = _operation([set()], [True])
    with pytest.raises(ValueError, match="eight action token ports"):
        derive_action_candidates(
            operation_tokens=tokens,
            emitted=emitted,
            action_ports=(0, 1),
            argument_ports=ARGUMENT_PORTS,
        )
    with pytest.raises(ValueError, match="outside token width"):
        derive_action_candidates(
            operation_tokens=tokens,
            emitted=emitted,
            action_ports=ACTION_PORTS,
            argument_ports=(TOKEN_WIDTH + 1,),
        )


def test_runtime_disabled_default_leaves_candidates_none() -> None:
    cfg = _config_with_route(enabled=False)
    rows = np.asarray([0], dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=rows,
        entity_ids=np.asarray([11, 12], dtype=np.uint64),
        subject_ids=np.asarray([101, 102], dtype=np.uint64),
    )
    inputs = np.zeros((rows.size, 16), dtype=np.float32)
    inputs[:, 0] = 1.0
    result = runtime.activate(rows=rows, input_values=inputs, tick=3, output_width=8)
    runtime.discard_pending_activation_metadata()
    assert runtime.last_emitted_action_candidates is None


def test_runtime_route_produces_candidates_from_graph_output() -> None:
    cfg = _config_with_route(enabled=True)
    rows = np.asarray([0], dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=rows,
        entity_ids=np.asarray([11, 12], dtype=np.uint64),
        subject_ids=np.asarray([101, 102], dtype=np.uint64),
    )
    # Founder-wire an expressed node whose state lands on action port coordinate
    # 9 (canonical Action id 1) so the graph itself emits a candidate.
    storage = runtime.storage
    node = 0
    storage.node_expressed[row := 0, node] = True
    storage.node_activation_period[row, node] = np.uint16(1)
    storage.node_input_port[row, node] = np.int16(0)
    storage.node_input_gate[row, node] = np.float32(1.0)
    storage.node_trace_port[row, node] = np.int16(9)
    storage.node_trace_gate[row, node] = np.float32(1.0)

    inputs = np.zeros((rows.size, 16), dtype=np.float32)
    inputs[:, 0] = 1.0
    result = runtime.activate(rows=rows, input_values=inputs, tick=3, output_width=8)
    runtime.discard_pending_activation_metadata()

    candidates = runtime.last_emitted_action_candidates
    assert candidates is not None
    assert candidates.schema == SUBJECT_VM_ACTION_CANDIDATE_SCHEMA
    assert candidates.action_ids.tolist() == [1]
    assert candidates.entity_reference_slots.tolist() == [-1]

    accounting = runtime.last_candidate_route_accounting
    assert accounting is not None and accounting.emitted_candidates == 1


def test_runtime_route_preserves_noncontiguous_rows_and_sparse_capture() -> None:
    base = _config_with_route(enabled=True)
    cfg = replace(
        base,
        activation=replace(
            base.activation,
            emission_credit_capture_enabled=True,
            trajectory_recording_enabled=True,
        ),
    )
    rows = np.asarray([3, 25], dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=32,
        active_rows=rows,
        entity_ids=np.arange(1000, 1032, dtype=np.uint64),
        subject_ids=np.arange(2000, 2032, dtype=np.uint64),
    )

    # Only the second, non-contiguous world row emits.  The first row is a
    # valid silent member of the activation cohort and must not shift the
    # candidate or carrier token position to dense world-row 25.
    storage = runtime.storage
    storage.node_expressed[25, 0] = True
    storage.node_activation_period[25, 0] = np.uint16(1)
    storage.node_input_port[25, 0] = np.int16(0)
    storage.node_input_gate[25, 0] = np.float32(1.0)
    storage.node_trace_port[25, 0] = np.int16(9)
    storage.node_trace_gate[25, 0] = np.float32(1.0)

    inputs = np.zeros((rows.size, 16), dtype=np.float32)
    inputs[:, 0] = 1.0
    runtime.activate(
        rows=rows,
        input_values=inputs,
        tick=3,
        output_width=8,
    )
    runtime.discard_pending_activation_metadata()

    candidates = runtime.last_emitted_action_candidates
    assert candidates is not None and candidates.rows.tolist() == [25]
    snapshots = runtime.last_emission_credit_snapshots
    assert snapshots is not None and snapshots.rows.tolist() == [25]
    assert runtime.last_trajectory_steps[0].row == 25
