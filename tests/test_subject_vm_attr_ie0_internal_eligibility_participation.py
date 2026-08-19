from __future__ import annotations

import numpy as np

from se.subject_vm.activation import execute_activation
from se.subject_vm.config import (
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMRegionConfig,
    SubjectVMTraceConfig,
    subject_vm_feedback_event_width,
    validate_subject_vm_config,
)
from se.subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG, SubjectVMStorage


def _cfg() -> SubjectVMConfig:
    regions = tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )
    cfg = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3B_SCHEMA,
        node_state_width=2,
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
            token_width=2,
            token_clip=8.0,
            capacity_per_subject=4,
            retention_ticks=8,
        ),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
            decay=0.99,
            clip=8.0,
            max_age_ticks=8,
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
            modulation_clip=4.0,
            step_scale=0.25,
            node_bias_delta_clip=1.0,
            edge_forward_gate_delta_clip=1.0,
            node_bias_bound=4.0,
            edge_forward_gate_bound=4.0,
            max_l1_delta_per_tick=2.0,
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _storage() -> SubjectVMStorage:
    cfg = _cfg()
    storage = SubjectVMStorage(cfg, 1)
    storage.initialize_rows(
        np.asarray([0], dtype=np.int32),
        np.asarray([11], dtype=np.uint64),
        np.asarray([101], dtype=np.uint64),
    )
    # node0 -> node1 is used only to generate a local eligibility mark. node2
    # is a feedback readout that supplies the later modulation value.
    storage.node_expressed[0, :3] = True
    storage.node_activation_phase[0, 0] = np.uint16(0)
    storage.node_activation_phase[0, 1] = np.uint16(1)
    storage.node_activation_phase[0, 2] = np.uint16(0)
    storage.node_input_port[0, 0] = np.int16(0)
    storage.node_input_gate[0, 0] = np.float32(1.0)
    storage.node_feedback_port[0, 2] = np.int16(0)
    storage.node_feedback_gate[0, 2] = np.float32(1.0)
    storage.node_modulation_gate[0, 2] = np.float32(1.0)

    storage.edge_expressed[0, 0] = True
    storage.edge_source[0, 0] = np.int32(0)
    storage.edge_target[0, 0] = np.int32(1)
    storage.edge_forward_gate[0, 0] = np.float32(1.0)
    storage.edge_bandwidth[0, 0] = np.float32(8.0)
    storage.edge_phase_mask[0, 0] = ACTIVATION_PHASE_MASK
    storage.plasticity_flags[0, 0] = LOCAL_ELIGIBILITY_FLAG
    storage.edge_eligibility_gate[0, 0] = np.float32(1.0)
    storage.validate_internal()
    return storage


def _feedback(storage: SubjectVMStorage) -> np.ndarray:
    width = subject_vm_feedback_event_width(storage.cfg.feedback_ingress)
    values = np.zeros((1, width), dtype=np.float32)
    values[0, 0] = np.float32(1.0)
    return values


def test_internal_activation_marks_eligibility_without_applying_feedback_plasticity() -> None:
    storage = _storage()
    before_delta = storage.edge_learned_forward_gate_delta.copy()
    result = execute_activation(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.asarray([[1.0] + [0.0] * 15], dtype=np.float32),
        tick=10,
        output_width=8,
        enable_learning_writes=True,
        enable_eligibility_writes=True,
        enable_feedback_plasticity_writes=False,
    )
    assert result.eligibility_usage is not None
    assert result.eligibility_usage.edge_marks >= 1
    assert result.feedback_plasticity is None
    assert float(storage.eligibility_value[0, 0]) != 0.0
    np.testing.assert_array_equal(storage.edge_learned_forward_gate_delta, before_delta)


def test_later_feedback_consumes_internal_mark_and_cut_removes_only_that_credit() -> None:
    intact = _storage()
    cut = _storage()
    rows = np.asarray([0], dtype=np.int32)
    inputs = np.asarray([[1.0] + [0.0] * 15], dtype=np.float32)

    execute_activation(
        intact, rows=rows, input_values=inputs, tick=10, output_width=8,
        enable_learning_writes=True, enable_eligibility_writes=True,
        enable_feedback_plasticity_writes=False,
    )
    execute_activation(
        cut, rows=rows, input_values=inputs, tick=10, output_width=8,
        enable_learning_writes=False, enable_eligibility_writes=False,
        enable_feedback_plasticity_writes=False,
    )
    assert float(intact.eligibility_value[0, 0]) != 0.0
    assert float(cut.eligibility_value[0, 0]) == 0.0

    zeros = np.zeros((1, 16), dtype=np.float32)
    intact_result = execute_activation(
        intact, rows=rows, input_values=zeros, tick=11, output_width=8,
        feedback_values=_feedback(intact),
        feedback_event_ids=np.asarray([7001], dtype=np.uint64),
        feedback_event_ticks=np.asarray([10], dtype=np.int64),
        enable_learning_writes=True,
        enable_eligibility_writes=False,
        enable_feedback_plasticity_writes=True,
    )
    cut_result = execute_activation(
        cut, rows=rows, input_values=zeros, tick=11, output_width=8,
        feedback_values=_feedback(cut),
        feedback_event_ids=np.asarray([7001], dtype=np.uint64),
        feedback_event_ticks=np.asarray([10], dtype=np.int64),
        enable_learning_writes=True,
        enable_eligibility_writes=False,
        enable_feedback_plasticity_writes=True,
    )
    assert intact_result.feedback_plasticity is not None
    assert cut_result.feedback_plasticity is not None
    assert intact_result.feedback_plasticity.updated_edges.tolist() == [1]
    assert cut_result.feedback_plasticity.updated_edges.tolist() == [0]
    assert float(intact.edge_learned_forward_gate_delta[0, 0]) != 0.0
    assert float(cut.edge_learned_forward_gate_delta[0, 0]) == 0.0
