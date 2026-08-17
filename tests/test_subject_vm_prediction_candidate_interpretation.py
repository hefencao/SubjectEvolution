from __future__ import annotations

import hashlib

import numpy as np
import pytest

from se.subject_vm import (
    ACTIVATION_PHASE_MASK,
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_MODULATION_FACT_WIDTH,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_PREDICTION_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMPredictionCandidateProjectionBatch,
    SubjectVMPredictionConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMTraceConfig,
)

ROWS = np.asarray([0], dtype=np.int32)
CONTEXT_NODE = 0
FACT_NODE = 1
READOUT_NODE = 2
CONTEXT_EDGE = 0
FACT_EDGE = 1
FACT_INDEX = 0


def _cfg(*, graph_owned: bool = True, candidate_projection: bool = True) -> SubjectVMConfig:
    return SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3B_SCHEMA,
        node_state_width=2,
        regions=tuple(
            SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
            for name in SUBJECT_VM_REGION_NAMES
        ),
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            token_width=2,
            token_clip=8.0,
            capacity_per_subject=4,
            retention_ticks=8,
        ),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
            decay=0.5,
            clip=4.0,
            max_age_ticks=4,
        ),
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
            enabled=True,
            fact_clip=8.0,
            max_ingress_paths=4,
        ),
        feedback_plasticity=SubjectVMFeedbackPlasticityConfig(
            schema=SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
            enabled=True,
            modulation_clip=8.0,
            modulation_readout_schema=(
                SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA
                if graph_owned else "mean-expressed-state-v1"
            ),
            step_scale=0.25,
            node_bias_delta_clip=1.0,
            edge_forward_gate_delta_clip=1.0,
            node_bias_bound=8.0,
            edge_forward_gate_bound=8.0,
            max_l1_delta_per_tick=2.0,
        ),
        prediction=SubjectVMPredictionConfig(
            schema=SUBJECT_VM_PREDICTION_SCHEMA,
            enabled=True,
            max_active_paths=1,
            prediction_clip=8.0,
            error_clip=8.0,
            learning_rate=0.25,
            learned_delta_clip=2.0,
            write_enabled=False,
            edge_write_enabled=False,
            action_conditioning_enabled=True,
            candidate_projection_enabled=candidate_projection,
        ),
    )


def _runtime(*, fact_gate: float = 1.0, modulation_gate: float = 1.0) -> SubjectVMRuntime:
    runtime = SubjectVMRuntime.initialize(
        _cfg(),
        entity_capacity=1,
        active_rows=ROWS,
        entity_ids=np.asarray([11], dtype=np.uint64),
        subject_ids=np.asarray([101], dtype=np.uint64),
    )
    assert runtime.storage is not None
    s = runtime.storage
    s.node_expressed[0, :3] = True
    s.node_operator_id[0, :3] = np.uint16(OP_LINEAR)
    s.node_activation_phase[0, CONTEXT_NODE] = np.uint16(0)
    s.node_activation_phase[0, FACT_NODE] = np.uint16(0)
    s.node_activation_phase[0, READOUT_NODE] = np.uint16(1)
    s.node_input_port[0, CONTEXT_NODE] = np.int16(0)
    s.node_input_gate[0, CONTEXT_NODE] = np.float32(1.0)
    s.node_feedback_port[0, FACT_NODE] = np.int16(SUBJECT_VM_FEEDBACK_ACTION_WIDTH + FACT_INDEX)
    s.node_feedback_gate[0, FACT_NODE] = np.float32(fact_gate)
    s.node_modulation_gate[0, READOUT_NODE] = np.float32(modulation_gate)
    s.edge_expressed[0, :2] = True
    s.edge_source[0, CONTEXT_EDGE] = np.int32(CONTEXT_NODE)
    s.edge_target[0, CONTEXT_EDGE] = np.int32(READOUT_NODE)
    s.edge_source[0, FACT_EDGE] = np.int32(FACT_NODE)
    s.edge_target[0, FACT_EDGE] = np.int32(READOUT_NODE)
    s.edge_forward_gate[0, :2] = np.float32(1.0)
    s.edge_bandwidth[0, :2] = np.float32(8.0)
    s.edge_phase_mask[0, :2] = np.uint8(ACTIVATION_PHASE_MASK)
    s.validate_internal()
    return runtime


def _candidates(a0: float, a1: float, *, feasible=(True, True)) -> SubjectVMPredictionCandidateProjectionBatch:
    values = np.zeros((1, SUBJECT_VM_FEEDBACK_ACTION_WIDTH, SUBJECT_VM_MODULATION_FACT_WIDTH), dtype=np.float32)
    values[0, 0, FACT_INDEX] = np.float32(a0 if feasible[0] else 0.0)
    values[0, 1, FACT_INDEX] = np.float32(a1 if feasible[1] else 0.0)
    mask = np.zeros((1, SUBJECT_VM_FEEDBACK_ACTION_WIDTH), dtype=bool)
    mask[0, 0] = bool(feasible[0]); mask[0, 1] = bool(feasible[1])
    path_count = np.zeros_like(mask, dtype=np.uint16)
    path_count[mask] = 1
    return SubjectVMPredictionCandidateProjectionBatch(
        tick=17,
        rows=ROWS.copy(),
        action_ids=np.arange(SUBJECT_VM_FEEDBACK_ACTION_WIDTH, dtype=np.int16),
        feasible=mask,
        active_path_count=path_count,
        values=values,
    )


def _digest(runtime: SubjectVMRuntime) -> str:
    assert runtime.storage is not None and runtime.prediction_owner is not None
    h = hashlib.sha256()
    for payload in (runtime.storage.snapshot_state()["arrays"], runtime.prediction_owner.snapshot_state()["arrays"]):
        for name in sorted(payload):
            array = np.asarray(payload[name])
            h.update(name.encode()); h.update(str(array.dtype).encode()); h.update(array.tobytes())
    return h.hexdigest()


def _interpret(runtime: SubjectVMRuntime, candidates, context: float):
    inputs = np.zeros((1, 16), dtype=np.float32)
    inputs[0, 0] = np.float32(context)
    return runtime.interpret_prediction_candidates(
        ROWS, input_values=inputs, tick=17, candidates=candidates
    )


def test_candidate_interpretation_reuses_graph_owned_context_and_is_live_read_only() -> None:
    runtime = _runtime()
    before = _digest(runtime)
    positive_context = _interpret(runtime, _candidates(0.5, -0.5), 1.0)
    negative_context = _interpret(runtime, _candidates(0.5, -0.5), -1.0)
    after = _digest(runtime)

    assert positive_context.values[0, 0] == pytest.approx(1.5)
    assert positive_context.values[0, 1] == pytest.approx(0.5)
    assert negative_context.values[0, 0] == pytest.approx(-0.5)
    assert negative_context.values[0, 1] == pytest.approx(-1.5)
    assert positive_context.feedback_routed[0, :2].tolist() == [True, True]
    assert np.all(positive_context.values[0, 2:] == 0.0)
    assert np.all(~positive_context.feedback_routed[0, 2:])
    assert before == after


def test_candidate_interpretation_follows_facts_not_action_axis_labels() -> None:
    runtime = _runtime()
    original = _interpret(runtime, _candidates(0.75, -0.25), 0.25)
    swapped = _interpret(runtime, _candidates(-0.25, 0.75), 0.25)
    assert original.values[0, 0] == pytest.approx(swapped.values[0, 1])
    assert original.values[0, 1] == pytest.approx(swapped.values[0, 0])


def test_candidate_interpretation_fact_route_and_modulation_gate_are_causal_cuts() -> None:
    fact_cut = _interpret(_runtime(fact_gate=0.0), _candidates(1.0, -1.0), 0.5)
    assert fact_cut.feedback_routed[0, :2].tolist() == [False, False]
    assert np.all(fact_cut.values == 0.0)

    readout_cut = _interpret(_runtime(modulation_gate=0.0), _candidates(1.0, -1.0), 0.5)
    assert readout_cut.feedback_routed[0, :2].tolist() == [True, True]
    assert np.all(readout_cut.values == 0.0)


def test_candidate_interpretation_infeasible_candidates_remain_exact_zero() -> None:
    runtime = _runtime()
    only_a0 = _interpret(runtime, _candidates(0.5, -0.5, feasible=(True, False)), 0.0)
    assert only_a0.feedback_routed[0, 0]
    assert only_a0.values[0, 0] == pytest.approx(0.5)
    assert not np.any(only_a0.feedback_routed[0, 1:])
    assert np.all(only_a0.values[0, 1:] == 0.0)


def test_candidate_interpretation_requires_existing_candidate_and_graph_owned_owners() -> None:
    runtime = SubjectVMRuntime.initialize(
        _cfg(graph_owned=False),
        entity_capacity=1,
        active_rows=ROWS,
        entity_ids=np.asarray([11], dtype=np.uint64),
        subject_ids=np.asarray([101], dtype=np.uint64),
    )
    with pytest.raises(RuntimeError, match="graph-owned modulation"):
        _interpret(runtime, _candidates(0.5, -0.5), 0.0)

    disabled = SubjectVMRuntime.initialize(
        _cfg(candidate_projection=False),
        entity_capacity=1,
        active_rows=ROWS,
        entity_ids=np.asarray([11], dtype=np.uint64),
        subject_ids=np.asarray([101], dtype=np.uint64),
    )
    with pytest.raises(RuntimeError, match="prediction candidate projection"):
        _interpret(disabled, _candidates(0.5, -0.5), 0.0)
