from __future__ import annotations

from dataclasses import asdict, replace

import numpy as np
import pytest

from se.subject_vm import (
    OBJECTIVE_EVENT_DELTA_NAMES,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_PREDICTION_ERROR_INGRESS_SCHEMA,
    SUBJECT_VM_PREDICTION_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMObjectiveEventBatch,
    SubjectVMPredictionConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMTraceConfig,
    strip_disabled_subject_vm_section,
    subject_vm_feedback_event_width,
    subject_vm_prediction_error_feedback_start,
    validate_subject_vm_config,
)
from se.subject_vm.feedback_ingress import read_latest_objective_feedback
from se.subject_vm.storage import LOCAL_ELIGIBILITY_FLAG

RESOURCE0_FACT = len(OBJECTIVE_EVENT_DELTA_NAMES)


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=3, edge_capacity=1, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _cfg(*, error_ingress: bool = True) -> SubjectVMConfig:
    ingress = SubjectVMFeedbackIngressConfig(
        schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
        enabled=True,
        fact_clip=8.0,
        max_ingress_paths=4,
        prediction_error_schema=(
            SUBJECT_VM_PREDICTION_ERROR_INGRESS_SCHEMA if error_ingress else "disabled"
        ),
        prediction_error_clip=8.0 if error_ingress else 0.0,
    )
    return SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3B_SCHEMA,
        node_state_width=2,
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
            token_width=2,
            token_clip=8.0,
            capacity_per_subject=4,
            retention_ticks=8,
        ),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
            decay=0.5,
            clip=4.0,
            max_age_ticks=8,
            temporal_basis_schema=SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA,
            temporal_mix_clip=2.0,
            policy_decision_schema=SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA,
        ),
        feedback_ingress=ingress,
        feedback_plasticity=SubjectVMFeedbackPlasticityConfig(
            schema=SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
            enabled=True,
            modulation_clip=4.0,
            step_scale=0.25,
            node_bias_delta_clip=1.0,
            edge_forward_gate_delta_clip=1.0,
            node_bias_bound=4.0,
            edge_forward_gate_bound=4.0,
            max_l1_delta_per_tick=4.0,
            modulation_readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
            eligibility_source_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA,
        ),
        prediction=SubjectVMPredictionConfig(
            schema=SUBJECT_VM_PREDICTION_SCHEMA,
            enabled=True,
            max_active_paths=2,
            prediction_clip=8.0,
            error_clip=8.0,
            learning_rate=0.5,
            learned_delta_clip=8.0,
            write_enabled=False,
            action_conditioning_enabled=True,
        ),
    )


def _runtime(*, prediction_value: float, error_ingress: bool = True, feedback_gate: float = 1.0) -> SubjectVMRuntime:
    cfg = _cfg(error_ingress=error_ingress)
    validate_subject_vm_config(cfg)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([11], dtype=np.uint64),
        subject_ids=np.asarray([101], dtype=np.uint64),
    )
    assert runtime.storage is not None
    storage = runtime.storage
    # Ordinary policy output nodes. No prediction owner writes these ports.
    storage.node_expressed[0, :8] = True
    for node in range(8):
        storage.node_output_port[0, node] = np.int16(node)
        storage.node_output_gate[0, node] = np.float32(1.0)
        storage.node_bias[0, node] = np.float32(0.0)
        storage.node_plasticity_flags[0, node] = LOCAL_ELIGIBILITY_FLAG
        storage.node_eligibility_gate[0, node] = np.float32(1.0)
        storage.node_eligibility_temporal_mix[0, node] = np.float32(0.0)

    # Graph-owned interpretation node reads only the optional neutral error segment.
    storage.node_expressed[0, 8] = True
    if error_ingress:
        error_start = subject_vm_prediction_error_feedback_start(cfg.feedback_ingress)
        storage.node_feedback_port[0, 8] = np.int16(error_start + RESOURCE0_FACT)
        storage.node_feedback_gate[0, 8] = np.float32(feedback_gate)
        storage.node_modulation_gate[0, 8] = np.float32(1.0)

    # Terminal-neutral prediction readout. With Action conditioning enabled the
    # prediction is its bias; it cannot expose output/modulation/feedback routes.
    storage.node_expressed[0, 9] = True
    storage.node_prediction_port[0, 9] = np.int16(RESOURCE0_FACT)
    storage.node_prediction_gate[0, 9] = np.float32(1.0)
    storage.node_bias[0, 9] = np.float32(prediction_value)
    storage.validate_internal()
    return runtime


def _event(runtime: SubjectVMRuntime, *, tick: int, event_id: int, action_id: int = 3, resource0: float = 1.0) -> SubjectVMObjectiveEventBatch:
    assert runtime.storage is not None
    resource = np.zeros((1, 4), dtype=np.float32)
    resource[0, 0] = np.float32(resource0)
    return SubjectVMObjectiveEventBatch(
        tick=tick,
        rows=np.asarray([0], dtype=np.int32),
        event_ids=np.asarray([event_id], dtype=np.uint64),
        entity_ids=runtime.storage.owner_entity_id[[0]].copy(),
        subject_ids=runtime.storage.owner_subject_id[[0]].copy(),
        action_ids=np.asarray([action_id], dtype=np.int16),
        target_subject_ids=np.asarray([0], dtype=np.uint64),
        success=np.asarray([True]),
        failure_reason=np.asarray([0], dtype=np.uint8),
        sampled_probability=np.asarray([0.5], dtype=np.float32),
        objective_delta=np.zeros((1, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32),
        resolution_resource_delta=resource,
        resolution_internal_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_energy_cost=np.zeros(1, dtype=np.float32),
    )


def _commit_decision_and_prediction(runtime: SubjectVMRuntime, *, action_id: int = 3) -> np.ndarray:
    first = runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=0,
        output_width=8,
    )
    logits = first.action_potentials.copy()
    runtime.commit_policy_decision_eligibility(
        rows=np.asarray([0], dtype=np.int32),
        sampled_actions=np.asarray([action_id], dtype=np.int16),
        logits=logits,
        action_mask=np.ones((1, 8), dtype=bool),
        temperature=1.0,
        tick=0,
    )
    runtime.commit_prediction(
        np.asarray([0], dtype=np.int32),
        tick=0,
        sampled_actions=np.asarray([action_id], dtype=np.int16),
    )
    return first.action_potentials.copy()


def _settle_and_consume(runtime: SubjectVMRuntime, *, event_id: int = 17, action_id: int = 3) -> tuple[np.ndarray, np.ndarray]:
    before_action = _commit_decision_and_prediction(runtime, action_id=action_id)
    runtime.commit_objective_events(_event(runtime, tick=1, event_id=event_id, action_id=action_id))
    second = runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=2,
        output_width=8,
    )
    assert runtime.storage is not None
    return before_action, runtime.storage.node_learned_bias_delta[0, :8].copy()


def test_prediction_error_ingress_is_default_disabled_and_extends_existing_feedback_width_only_when_opted_in() -> None:
    disabled = _cfg(error_ingress=False)
    enabled = _cfg(error_ingress=True)
    validate_subject_vm_config(disabled)
    validate_subject_vm_config(enabled)
    assert subject_vm_feedback_event_width(enabled.feedback_ingress) == subject_vm_feedback_event_width(disabled.feedback_ingress) + 21
    stripped = strip_disabled_subject_vm_section({"subject_vm": asdict(disabled)})
    feedback = stripped["subject_vm"]["feedback_ingress"]
    assert "prediction_error_schema" not in feedback
    assert "prediction_error_clip" not in feedback

    invalid = replace(
        disabled,
        feedback_ingress=replace(
            disabled.feedback_ingress,
            prediction_error_schema=SUBJECT_VM_PREDICTION_ERROR_INGRESS_SCHEMA,
            prediction_error_clip=8.0,
        ),
        prediction=SubjectVMPredictionConfig(),
    )
    with pytest.raises(ValueError, match="requires enabled neutral prediction owner"):
        validate_subject_vm_config(invalid)


def test_matching_settled_error_is_exposed_but_last_error_is_not_reused_for_a_newer_event() -> None:
    runtime = _runtime(prediction_value=0.0)
    _commit_decision_and_prediction(runtime)
    runtime.commit_objective_events(_event(runtime, tick=1, event_id=17))
    assert runtime.storage is not None and runtime.prediction_owner is not None
    batch = read_latest_objective_feedback(
        runtime.storage,
        rows=np.asarray([0], dtype=np.int32),
        tick=2,
        fact_clip=8.0,
        prediction_error=runtime.prediction_owner,
    )
    start = subject_vm_prediction_error_feedback_start(runtime.cfg.feedback_ingress)
    assert batch.prediction_error_selected.tolist() == [True]
    assert batch.values[0, start + RESOURCE0_FACT] == pytest.approx(1.0)

    # A newer realized event without a matching prediction settlement must not
    # inherit the owner's retained prior error by accident.
    runtime.commit_objective_events(_event(runtime, tick=2, event_id=18))
    stale = read_latest_objective_feedback(
        runtime.storage,
        rows=np.asarray([0], dtype=np.int32),
        tick=3,
        fact_clip=8.0,
        prediction_error=runtime.prediction_owner,
    )
    assert stale.event_ids.tolist() == [18]
    assert stale.prediction_error_selected.tolist() == [False]
    assert np.count_nonzero(stale.values[0, start : start + 21]) == 0


def test_same_realized_fact_opposite_prediction_error_produces_opposite_future_policy_update() -> None:
    positive = _runtime(prediction_value=0.0)
    negative = _runtime(prediction_value=2.0)
    zero = _runtime(prediction_value=1.0)

    action_before_positive, positive_delta = _settle_and_consume(positive)
    action_before_negative, negative_delta = _settle_and_consume(negative)
    action_before_zero, zero_delta = _settle_and_consume(zero)

    # Prediction is terminal-neutral: changing only its committed value cannot
    # change the Action potentials in the decision that created eligibility.
    np.testing.assert_array_equal(action_before_positive, action_before_negative)
    np.testing.assert_array_equal(action_before_positive, action_before_zero)

    sampled = 3
    others = np.arange(8) != sampled
    assert positive_delta[sampled] > 0.0
    assert np.all(positive_delta[others] < 0.0)
    assert negative_delta[sampled] < 0.0
    assert np.all(negative_delta[others] > 0.0)
    np.testing.assert_array_equal(zero_delta, np.zeros_like(zero_delta))
    np.testing.assert_allclose(negative_delta, -positive_delta, rtol=0.0, atol=1e-7)

    assert positive.last_feedback_plasticity_batch is not None
    assert negative.last_feedback_plasticity_batch is not None
    assert float(positive.last_feedback_plasticity_batch.modulation[0]) > 0.0
    assert float(negative.last_feedback_plasticity_batch.modulation[0]) < 0.0
    assert float(zero.last_feedback_plasticity_batch.modulation[0]) == 0.0
    assert positive.feedback_ingress_accounting.selected_prediction_error_rows == 1


def test_feedback_port_cut_keeps_matching_error_observable_but_policy_update_exact_null() -> None:
    cut = _runtime(prediction_value=0.0, feedback_gate=0.0)
    _settle_and_consume(cut)
    assert cut.storage is not None
    assert cut.feedback_ingress_accounting.selected_prediction_error_rows == 1
    np.testing.assert_array_equal(
        cut.storage.node_learned_bias_delta[0, :8], np.zeros(8, dtype=np.float32)
    )
    assert cut.last_feedback_plasticity_batch is not None
    assert not bool(cut.last_feedback_plasticity_batch.feedback_routed[0])


def test_prediction_error_feedback_port_is_within_existing_mutable_port_owner_width() -> None:
    runtime = _runtime(prediction_value=0.0)
    assert runtime.storage is not None
    start = subject_vm_prediction_error_feedback_start(runtime.cfg.feedback_ingress)
    assert int(runtime.storage.node_feedback_port[0, 8]) == start + RESOURCE0_FACT
    assert start + RESOURCE0_FACT < subject_vm_feedback_event_width(runtime.cfg.feedback_ingress)
