from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from se.subject_vm.activation import execute_activation
from se.subject_vm.config import (
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA,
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
from se.subject_vm.policy_decision_eligibility import commit_sampled_policy_eligibility
from se.subject_vm.storage import LOCAL_ELIGIBILITY_FLAG, STORAGE_SCHEMA_V10, SubjectVMStorage


def _cfg(*, decision: bool = True, read_decision: bool = True) -> SubjectVMConfig:
    regions = tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=1, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )
    return SubjectVMConfig(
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
            decay=0.5,
            clip=4.0,
            max_age_ticks=4,
            temporal_basis_schema=SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA,
            temporal_mix_clip=2.0,
            policy_decision_schema=(
                SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA if decision else "disabled"
            ),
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
            step_scale=0.1,
            node_bias_delta_clip=0.5,
            edge_forward_gate_delta_clip=0.5,
            node_bias_bound=4.0,
            edge_forward_gate_bound=4.0,
            max_l1_delta_per_tick=1.0,
            eligibility_source_schema=(
                SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA
                if read_decision
                else "local-activity-v1"
            ),
        ),
    )


def _storage(cfg: SubjectVMConfig) -> SubjectVMStorage:
    validate_subject_vm_config(cfg)
    storage = SubjectVMStorage(cfg, 1)
    storage.initialize_rows(
        np.asarray([0], dtype=np.int32),
        np.asarray([11], dtype=np.uint64),
        np.asarray([101], dtype=np.uint64),
    )
    storage.node_expressed[0, :8] = True
    for node in range(8):
        storage.node_output_port[0, node] = np.int16(node)
        storage.node_output_gate[0, node] = np.float32(1.0)
        storage.node_bias[0, node] = np.float32(0.25 + node * 0.01)
        storage.node_plasticity_flags[0, node] = LOCAL_ELIGIBILITY_FLAG
        storage.node_eligibility_gate[0, node] = np.float32(1.0)
        storage.node_eligibility_temporal_mix[0, node] = np.float32(0.5 if node % 2 == 0 else -0.5)
    storage.node_feedback_port[0, 0] = np.int16(0)
    storage.node_feedback_gate[0, 0] = np.float32(1.0)
    storage.validate_internal()
    return storage


def test_sampled_policy_score_commit_occurs_after_sample_and_has_all_action_signs() -> None:
    storage = _storage(_cfg())
    # Populate current node states through the ordinary activation path first.
    execute_activation(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=0,
        output_width=8,
        feedback_values=np.zeros((1, subject_vm_feedback_event_width(storage.cfg.feedback_ingress)), dtype=np.float32),
        feedback_event_ids=np.asarray([0], dtype=np.uint64),
        feedback_event_ticks=np.asarray([-1], dtype=np.int64),
    )
    before_bias = storage.node_learned_bias_delta.copy()
    batch = commit_sampled_policy_eligibility(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        sampled_actions=np.asarray([3], dtype=np.int16),
        logits=np.zeros((1, 8), dtype=np.float32),
        action_mask=np.ones((1, 8), dtype=bool),
        temperature=1.0,
        tick=0,
    )
    marks = storage.node_policy_eligibility_value[0, :8]
    assert batch.marked_output_nodes.tolist() == [8]
    assert marks[3] > 0.0
    assert np.all(marks[np.arange(8) != 3] < 0.0)
    assert np.allclose(marks[np.arange(8) != 3], -0.125)
    assert float(marks[3]) == pytest.approx(0.875)
    # The post-sample commit is eligibility only: it cannot rewrite the Action
    # or any acquired parameter in the same decision.
    assert np.array_equal(storage.node_learned_bias_delta, before_bias)
    assert np.allclose(storage.node_policy_eligibility_fast_value[0, :8], marks)


def test_feedback_plasticity_can_read_only_prior_sampled_policy_eligibility() -> None:
    storage = _storage(_cfg())
    execute_activation(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=0,
        output_width=8,
        feedback_values=np.zeros((1, subject_vm_feedback_event_width(storage.cfg.feedback_ingress)), dtype=np.float32),
        feedback_event_ids=np.asarray([0], dtype=np.uint64),
        feedback_event_ticks=np.asarray([-1], dtype=np.int64),
    )
    commit_sampled_policy_eligibility(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        sampled_actions=np.asarray([3], dtype=np.int16),
        logits=np.zeros((1, 8), dtype=np.float32),
        action_mask=np.ones((1, 8), dtype=bool),
        temperature=1.0,
        tick=0,
    )
    # Deliberately inject opposite local-activity eligibility.  The v13 readout
    # must ignore it and use only the prior decision-conditioned trace.
    storage.node_eligibility_value[0, :8] = np.float32(4.0)
    storage.node_eligibility_fast_value[0, :8] = np.float32(4.0)
    feedback = np.zeros((1, subject_vm_feedback_event_width(storage.cfg.feedback_ingress)), dtype=np.float32)
    feedback[0, 0] = 1.0
    result = execute_activation(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=1,
        output_width=8,
        feedback_values=feedback,
        feedback_event_ids=np.asarray([17], dtype=np.uint64),
        feedback_event_ticks=np.asarray([0], dtype=np.int64),
    )
    assert result.feedback_plasticity is not None
    assert result.feedback_plasticity.updated_edges.tolist() == [0]
    learned = storage.node_learned_bias_delta[0, :8]
    # Positive endogenous modulation preserves the sampled-action score signs.
    assert learned[3] > 0.0
    assert np.all(learned[np.arange(8) != 3] < 0.0)


def test_v10_storage_restore_zero_fills_new_dynamic_policy_eligibility() -> None:
    cfg = _cfg()
    storage = _storage(cfg)
    payload = storage.snapshot_state()
    payload["schema"] = STORAGE_SCHEMA_V10
    for name in (
        "node_policy_eligibility_value",
        "node_policy_eligibility_fast_value",
        "node_policy_eligibility_age",
    ):
        payload["arrays"].pop(name)
    restored = SubjectVMStorage.from_snapshot(cfg, 1, payload)
    assert not np.any(restored.node_policy_eligibility_value)
    assert not np.any(restored.node_policy_eligibility_fast_value)
    assert not np.any(restored.node_policy_eligibility_age)


def test_policy_decision_feedback_source_requires_decision_owner() -> None:
    cfg = _cfg(decision=False, read_decision=True)
    with pytest.raises(ValueError, match="requires sampled-policy eligibility"):
        validate_subject_vm_config(cfg)


def test_policy_decision_dynamic_trace_does_not_inherit_on_birth() -> None:
    cfg = _cfg()
    storage = SubjectVMStorage(cfg, 2)
    storage.initialize_rows(
        np.asarray([0], dtype=np.int32),
        np.asarray([11], dtype=np.uint64),
        np.asarray([101], dtype=np.uint64),
    )
    storage.node_expressed[0, 0] = True
    storage.node_output_port[0, 0] = np.int16(0)
    storage.node_output_gate[0, 0] = np.float32(1.0)
    storage.node_plasticity_flags[0, 0] = LOCAL_ELIGIBILITY_FLAG
    storage.node_eligibility_gate[0, 0] = np.float32(0.75)
    storage.node_eligibility_temporal_mix[0, 0] = np.float32(-0.5)
    storage.node_policy_eligibility_value[0, 0] = np.float32(1.25)
    storage.node_policy_eligibility_fast_value[0, 0] = np.float32(0.75)
    storage.node_policy_eligibility_age[0, 0] = np.int16(2)

    storage.inherit_structure(
        np.asarray([0], dtype=np.int32),
        np.asarray([1], dtype=np.int32),
        np.asarray([12], dtype=np.uint64),
        np.asarray([102], dtype=np.uint64),
    )
    assert float(storage.node_eligibility_gate[1, 0]) == pytest.approx(0.75)
    assert float(storage.node_eligibility_temporal_mix[1, 0]) == pytest.approx(-0.5)
    assert not np.any(storage.node_policy_eligibility_value[1])
    assert not np.any(storage.node_policy_eligibility_fast_value[1])
    assert not np.any(storage.node_policy_eligibility_age[1])
