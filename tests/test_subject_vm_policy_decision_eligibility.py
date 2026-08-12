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
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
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
from se.subject_vm.runtime import SubjectVMRuntime
from se.subject_vm.storage import (
    LOCAL_ELIGIBILITY_FLAG,
    STORAGE_SCHEMA_V10,
    STORAGE_SCHEMA_V11,
    SubjectVMStorage,
)


def _cfg(*, decision: bool = True, read_decision: bool = True, ancestry: bool = False) -> SubjectVMConfig:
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
                SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA
                if decision and ancestry
                else SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA
                if decision
                else "disabled"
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


def _ancestry_storage() -> SubjectVMStorage:
    storage = _storage(_cfg(ancestry=True))
    storage.node_activation_phase[0, 0] = np.uint16(0)
    storage.node_activation_phase[0, 1] = np.uint16(1)
    storage.edge_expressed[0, 0] = True
    storage.edge_source[0, 0] = np.int32(0)
    storage.edge_target[0, 0] = np.int32(1)
    storage.edge_forward_gate[0, 0] = np.float32(0.5)
    storage.edge_delay[0, 0] = np.uint16(0)
    storage.edge_bandwidth[0, 0] = np.float32(8.0)
    storage.edge_phase_mask[0, 0] = np.uint8(1)
    storage.plasticity_flags[0, 0] = LOCAL_ELIGIBILITY_FLAG
    storage.edge_eligibility_gate[0, 0] = np.float32(0.75)
    storage.edge_eligibility_temporal_mix[0, 0] = np.float32(-0.25)
    storage.validate_internal()
    return storage


def _sampled_log_probability(storage: SubjectVMStorage, *, sampled_action: int = 1) -> float:
    result = execute_activation(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=0,
        output_width=8,
        feedback_values=np.zeros(
            (1, subject_vm_feedback_event_width(storage.cfg.feedback_ingress)),
            dtype=np.float32,
        ),
        feedback_event_ids=np.asarray([0], dtype=np.uint64),
        feedback_event_ticks=np.asarray([-1], dtype=np.int64),
    )
    logits = result.action_potentials[0].astype(np.float64)
    shifted = logits - np.max(logits)
    probabilities = np.exp(shifted) / np.sum(np.exp(shifted))
    return float(np.log(probabilities[sampled_action]))


def test_sampled_policy_ancestry_marks_upstream_node_and_edge_after_sample() -> None:
    storage = _ancestry_storage()
    result = execute_activation(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=0,
        output_width=8,
        feedback_values=np.zeros(
            (1, subject_vm_feedback_event_width(storage.cfg.feedback_ingress)), dtype=np.float32
        ),
        feedback_event_ids=np.asarray([0], dtype=np.uint64),
        feedback_event_ticks=np.asarray([-1], dtype=np.int64),
    )
    assert result.policy_causal_trace is not None
    before_node = storage.node_learned_bias_delta.copy()
    before_edge = storage.edge_learned_forward_gate_delta.copy()
    batch = commit_sampled_policy_eligibility(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        sampled_actions=np.asarray([1], dtype=np.int16),
        logits=result.action_potentials.copy(),
        action_mask=np.ones((1, 8), dtype=bool),
        temperature=1.0,
        tick=0,
        causal_trace=result.policy_causal_trace,
    )
    assert batch.marked_causal_nodes[0] >= 2
    assert batch.marked_causal_edges.tolist() == [1]
    assert storage.node_policy_eligibility_value[0, 0] != 0.0
    assert storage.node_policy_eligibility_value[0, 1] != 0.0
    assert storage.edge_policy_eligibility_value[0, 0] != 0.0
    assert np.array_equal(storage.node_learned_bias_delta, before_node)
    assert np.array_equal(storage.edge_learned_forward_gate_delta, before_edge)

    feedback = np.zeros(
        (1, subject_vm_feedback_event_width(storage.cfg.feedback_ingress)), dtype=np.float32
    )
    feedback[0, 0] = 1.0
    next_result = execute_activation(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=1,
        output_width=8,
        feedback_values=feedback,
        feedback_event_ids=np.asarray([17], dtype=np.uint64),
        feedback_event_ticks=np.asarray([0], dtype=np.int64),
    )
    assert next_result.feedback_plasticity is not None
    assert next_result.feedback_plasticity.updated_edges.tolist() == [1]


def test_sampled_policy_ancestry_matches_finite_difference_for_current_tick_parameters() -> None:
    storage = _ancestry_storage()
    result = execute_activation(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=0,
        output_width=8,
        feedback_values=np.zeros(
            (1, subject_vm_feedback_event_width(storage.cfg.feedback_ingress)), dtype=np.float32
        ),
        feedback_event_ids=np.asarray([0], dtype=np.uint64),
        feedback_event_ticks=np.asarray([-1], dtype=np.int64),
    )
    commit_sampled_policy_eligibility(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        sampled_actions=np.asarray([1], dtype=np.int16),
        logits=result.action_potentials.copy(),
        action_mask=np.ones((1, 8), dtype=bool),
        temperature=1.0,
        tick=0,
        causal_trace=result.policy_causal_trace,
    )
    analytic_node = float(storage.node_policy_eligibility_value[0, 0])
    analytic_edge = float(storage.edge_policy_eligibility_value[0, 0])

    epsilon = 1e-4
    plus = _ancestry_storage()
    minus = _ancestry_storage()
    plus.node_learned_bias_delta[0, 0] = np.float32(epsilon)
    minus.node_learned_bias_delta[0, 0] = np.float32(-epsilon)
    numeric_node = (_sampled_log_probability(plus) - _sampled_log_probability(minus)) / (2 * epsilon)

    plus = _ancestry_storage()
    minus = _ancestry_storage()
    plus.edge_learned_forward_gate_delta[0, 0] = np.float32(epsilon)
    minus.edge_learned_forward_gate_delta[0, 0] = np.float32(-epsilon)
    numeric_edge = (_sampled_log_probability(plus) - _sampled_log_probability(minus)) / (2 * epsilon)

    # Eligibility gates are structural multipliers on the causal score trace.
    assert analytic_node == pytest.approx(numeric_node * 1.0, rel=5e-3, abs=5e-4)
    assert analytic_edge == pytest.approx(numeric_edge * 0.75, rel=5e-3, abs=5e-4)


def test_v11_storage_restore_zero_fills_new_dynamic_policy_edge_eligibility() -> None:
    storage = _ancestry_storage()
    payload = storage.snapshot_state()
    payload["schema"] = STORAGE_SCHEMA_V11
    for name in (
        "edge_policy_eligibility_value",
        "edge_policy_eligibility_fast_value",
        "edge_policy_eligibility_age",
    ):
        payload["arrays"].pop(name)
    restored = SubjectVMStorage.from_snapshot(storage.cfg, 1, payload)
    assert not np.any(restored.edge_policy_eligibility_value)
    assert not np.any(restored.edge_policy_eligibility_fast_value)
    assert not np.any(restored.edge_policy_eligibility_age)


def test_sampled_policy_ancestry_dynamic_edge_trace_does_not_inherit_on_birth() -> None:
    cfg = _cfg(ancestry=True)
    storage = SubjectVMStorage(cfg, 2)
    storage.initialize_rows(
        np.asarray([0], dtype=np.int32),
        np.asarray([11], dtype=np.uint64),
        np.asarray([101], dtype=np.uint64),
    )
    storage.edge_expressed[0, 0] = True
    storage.edge_source[0, 0] = np.int32(0)
    storage.edge_target[0, 0] = np.int32(1)
    storage.edge_phase_mask[0, 0] = np.uint8(1)
    storage.plasticity_flags[0, 0] = LOCAL_ELIGIBILITY_FLAG
    storage.edge_eligibility_gate[0, 0] = np.float32(0.75)
    storage.edge_eligibility_temporal_mix[0, 0] = np.float32(-0.25)
    storage.edge_policy_eligibility_value[0, 0] = np.float32(1.0)
    storage.edge_policy_eligibility_fast_value[0, 0] = np.float32(0.5)
    storage.edge_policy_eligibility_age[0, 0] = np.uint16(2)
    storage.inherit_structure(
        np.asarray([0], dtype=np.int32),
        np.asarray([1], dtype=np.int32),
        np.asarray([12], dtype=np.uint64),
        np.asarray([102], dtype=np.uint64),
    )
    assert float(storage.edge_eligibility_gate[1, 0]) == pytest.approx(0.75)
    assert float(storage.edge_eligibility_temporal_mix[1, 0]) == pytest.approx(-0.25)
    assert not np.any(storage.edge_policy_eligibility_value[1])
    assert not np.any(storage.edge_policy_eligibility_fast_value[1])
    assert not np.any(storage.edge_policy_eligibility_age[1])


def test_runtime_ancestry_causal_tape_is_ephemeral_and_blocks_partial_checkpoint_clone() -> None:
    cfg = _cfg(ancestry=True)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([11], dtype=np.uint64),
        subject_ids=np.asarray([101], dtype=np.uint64),
    )
    assert runtime.storage is not None
    runtime.storage = _ancestry_storage()
    result = runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=0,
        output_width=8,
    )
    assert result.policy_causal_trace is not None
    with pytest.raises(RuntimeError, match="cannot checkpoint a partial activation phase"):
        runtime.snapshot_state()
    with pytest.raises(RuntimeError, match="cannot clone a partial activation phase"):
        runtime.clone()

    batch = runtime.commit_policy_decision_eligibility(
        rows=np.asarray([0], dtype=np.int32),
        sampled_actions=np.asarray([1], dtype=np.int16),
        logits=result.action_potentials.copy(),
        action_mask=np.ones((1, 8), dtype=bool),
        temperature=1.0,
        tick=0,
    )
    assert batch is not None
    assert batch.marked_causal_edges.tolist() == [1]
    snapshot = runtime.snapshot_state()
    assert snapshot is not None
    assert "pending_policy_causal_trace" not in snapshot
    cloned = runtime.clone()
    assert cloned.snapshot_state() is not None


def test_sampled_policy_ancestry_delay_edge_marks_gate_without_cross_tick_source_credit() -> None:
    storage = _ancestry_storage()
    # The source node has no direct Action output.  A delayed edge consumes an
    # already-retained previous-state value, so the edge gate is part of the
    # current sampled-policy causal path but the source node's current bias is not.
    storage.node_output_port[0, 0] = np.int16(-1)
    storage.edge_delay[0, 0] = np.uint16(1)
    storage.node_state[0, 0, 0] = np.float32(1.25)
    storage.validate_internal()
    result = execute_activation(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=0,
        output_width=8,
        feedback_values=np.zeros(
            (1, subject_vm_feedback_event_width(storage.cfg.feedback_ingress)), dtype=np.float32
        ),
        feedback_event_ids=np.asarray([0], dtype=np.uint64),
        feedback_event_ticks=np.asarray([-1], dtype=np.int64),
    )
    assert result.policy_causal_trace is not None
    batch = commit_sampled_policy_eligibility(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        sampled_actions=np.asarray([1], dtype=np.int16),
        logits=result.action_potentials.copy(),
        action_mask=np.ones((1, 8), dtype=bool),
        temperature=1.0,
        tick=0,
        causal_trace=result.policy_causal_trace,
    )
    assert batch.marked_causal_edges.tolist() == [1]
    assert storage.edge_policy_eligibility_value[0, 0] != 0.0
    assert storage.node_policy_eligibility_value[0, 0] == 0.0


def test_sampled_policy_ancestry_bandwidth_clipping_fails_closed_for_edge_and_source() -> None:
    storage = _ancestry_storage()
    storage.node_output_port[0, 0] = np.int16(-1)
    storage.edge_bandwidth[0, 0] = np.float32(0.01)
    storage.validate_internal()
    result = execute_activation(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=0,
        output_width=8,
        feedback_values=np.zeros(
            (1, subject_vm_feedback_event_width(storage.cfg.feedback_ingress)), dtype=np.float32
        ),
        feedback_event_ids=np.asarray([0], dtype=np.uint64),
        feedback_event_ticks=np.asarray([-1], dtype=np.int64),
    )
    assert result.policy_causal_trace is not None
    assert bool(result.policy_causal_trace.edge_transmitted[0, 0])
    assert float(result.policy_causal_trace.edge_gate_derivative[0, 0]) == 0.0
    assert float(result.policy_causal_trace.edge_source_derivative[0, 0]) == 0.0
    batch = commit_sampled_policy_eligibility(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        sampled_actions=np.asarray([1], dtype=np.int16),
        logits=result.action_potentials.copy(),
        action_mask=np.ones((1, 8), dtype=bool),
        temperature=1.0,
        tick=0,
        causal_trace=result.policy_causal_trace,
    )
    assert batch.marked_causal_edges.tolist() == [0]
    assert storage.edge_policy_eligibility_value[0, 0] == 0.0
    assert storage.node_policy_eligibility_value[0, 0] == 0.0
