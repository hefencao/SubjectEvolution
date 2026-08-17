from __future__ import annotations

import numpy as np
import pytest

from se.subject_vm import (
    ACTIVATION_PHASE_MASK,
    OBJECTIVE_EVENT_DELTA_NAMES,
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_PREDICTION_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE2_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMObjectiveEventBatch,
    SubjectVMPredictionConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    validate_subject_vm_config,
)

RESOURCE0_FACT = len(OBJECTIVE_EVENT_DELTA_NAMES)


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _cfg(*, action_binding_write_enabled: bool = True) -> SubjectVMConfig:
    return SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE2_SCHEMA,
        node_state_width=3,
        regions=_regions(),
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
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
            edge_write_enabled=True,
            edge_learning_rate=0.25,
            edge_learned_delta_clip=2.0,
            max_edge_write_paths=4,
            action_conditioning_enabled=True,
            action_conditioned_shared_write_enabled=True,
            action_binding_write_enabled=action_binding_write_enabled,
        ),
    )


def _runtime(*, action_binding_write_enabled: bool = True, capacity: int = 1) -> SubjectVMRuntime:
    runtime = SubjectVMRuntime.initialize(
        _cfg(action_binding_write_enabled=action_binding_write_enabled),
        entity_capacity=capacity,
        active_rows=np.array([0], dtype=np.int32),
        entity_ids=np.array([31] + [0] * (capacity - 1), dtype=np.uint64),
        subject_ids=np.array([301] + [0] * (capacity - 1), dtype=np.uint64),
    )
    assert runtime.storage is not None
    s = runtime.storage
    # x1, x2, Action-0 identity, Action-1 identity, prediction readout.
    s.node_expressed[0, :5] = True
    s.node_operator_id[0, :5] = OP_LINEAR
    s.node_activation_phase[0, :4] = 0
    s.node_activation_phase[0, 4] = 1
    s.node_input_port[0, 0] = 0
    s.node_input_port[0, 1] = 1
    s.node_input_gate[0, :2] = 1.0
    s.node_bias[0, 2:4] = 1.0
    s.node_output_port[0, 2:4] = np.array([0, 1], dtype=np.int16)
    # Structural Action identity is present but this isolated component does not drive Action.
    s.node_output_gate[0, 2:4] = 0.0
    s.node_prediction_port[0, 4] = np.int16(RESOURCE0_FACT)
    s.node_prediction_gate[0, 4] = 1.0
    s.edge_expressed[0, :4] = True
    s.edge_source[0, :4] = np.array([0, 1, 2, 3], dtype=np.int16)
    s.edge_target[0, :4] = np.int16(4)
    s.edge_forward_gate[0, :4] = 0.0
    s.edge_bandwidth[0, :4] = 8.0
    s.edge_delay[0, :4] = 0
    s.edge_phase_mask[0, :4] = np.uint8(ACTIVATION_PHASE_MASK)
    s.validate_internal()
    return runtime


def _activate(runtime: SubjectVMRuntime, x: tuple[float, float], action: int, *, tick: int):
    inputs = np.zeros((1, 16), dtype=np.float32)
    inputs[0, :2] = x
    activation = runtime.activate(
        rows=np.array([0], dtype=np.int32),
        input_values=inputs,
        tick=tick,
        output_width=8,
    )
    projection = runtime.commit_prediction(
        np.array([0], dtype=np.int32),
        tick=tick,
        sampled_actions=np.array([action], dtype=np.int16),
    )
    return activation, float(projection.values[0, RESOURCE0_FACT])


def _event(runtime: SubjectVMRuntime, y: float, action: int, *, tick: int) -> SubjectVMObjectiveEventBatch:
    assert runtime.storage is not None
    resource = np.zeros((1, 4), dtype=np.float32)
    resource[0, 0] = y
    return SubjectVMObjectiveEventBatch(
        tick=tick,
        rows=np.array([0], dtype=np.int32),
        event_ids=np.array([1000 + tick], dtype=np.uint64),
        entity_ids=runtime.storage.owner_entity_id[[0]].copy(),
        subject_ids=runtime.storage.owner_subject_id[[0]].copy(),
        action_ids=np.array([action], dtype=np.int16),
        target_subject_ids=np.array([0], dtype=np.uint64),
        success=np.array([True]),
        failure_reason=np.array([0], dtype=np.uint8),
        sampled_probability=np.array([0.5], dtype=np.float32),
        objective_delta=np.zeros((1, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32),
        resolution_resource_delta=resource,
        resolution_internal_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_energy_cost=np.zeros(1, dtype=np.float32),
    )


def test_action_conditioned_projection_reuses_structural_action_identity_without_action_control() -> None:
    runtime = _runtime()
    assert runtime.storage is not None
    runtime.storage.edge_learned_forward_gate_delta[0, :4] = np.array(
        [0.75, 0.25, 0.5, -0.5], dtype=np.float32
    )

    activation0, pred0 = _activate(runtime, (1.0, -1.0), 0, tick=0)
    assert np.count_nonzero(activation0.action_potentials) == 0
    assert pred0 == pytest.approx(1.0)
    runtime.commit_objective_events(_event(runtime, 1.0, 0, tick=1))

    activation1, pred1 = _activate(runtime, (1.0, -1.0), 1, tick=2)
    assert np.count_nonzero(activation1.action_potentials) == 0
    assert pred1 == pytest.approx(0.0)
    runtime.commit_objective_events(_event(runtime, 0.0, 1, tick=3))


def test_action_conditioning_requires_post_sample_action_and_settlement_identity_match() -> None:
    runtime = _runtime()
    with pytest.raises(ValueError, match="requires sampled Actions"):
        inputs = np.zeros((1, 16), dtype=np.float32)
        runtime.activate(rows=np.array([0], dtype=np.int32), input_values=inputs, tick=0, output_width=8)
        runtime.commit_prediction(np.array([0], dtype=np.int32), tick=0)

    _activate(runtime, (0.0, 0.0), 0, tick=2)
    assert runtime.prediction_owner is not None
    assert int(runtime.prediction_owner.commitment_action_id[0]) == 0
    with pytest.raises(ValueError, match="differs from committed sampled Action"):
        runtime.commit_objective_events(_event(runtime, 0.0, 1, tick=3))
    assert bool(runtime.prediction_owner.commitment_valid[0])


def test_prediction_error_updates_only_shared_and_committed_action_binding_edges() -> None:
    runtime = _runtime()
    _activate(runtime, (1.0, -1.0), 0, tick=0)
    assert runtime.prediction_owner is not None and runtime.storage is not None
    np.testing.assert_allclose(
        runtime.prediction_owner.commitment_edge_derivative[0, :4],
        [1.0, -1.0, 1.0, 0.0],
    )
    runtime.commit_objective_events(_event(runtime, 1.0, 0, tick=1))
    np.testing.assert_allclose(
        runtime.storage.edge_learned_forward_gate_delta[0, :4],
        [0.25, -0.25, 0.25, 0.0],
    )
    assert runtime.last_prediction_settlement_batch is not None
    assert int(runtime.last_prediction_settlement_batch.commitment_action_ids[0]) == 0



def test_action_conditioned_shared_write_can_be_frozen_while_binding_recalibrates() -> None:
    from dataclasses import replace

    runtime = _runtime()
    runtime.cfg = replace(
        runtime.cfg,
        prediction=replace(runtime.cfg.prediction, action_conditioned_shared_write_enabled=False),
    )
    assert runtime.storage is not None
    runtime.storage.cfg = runtime.cfg
    runtime.storage.edge_learned_forward_gate_delta[0, :2] = np.array([0.75, 0.25], dtype=np.float32)
    _activate(runtime, (1.0, -1.0), 0, tick=0)
    runtime.commit_objective_events(_event(runtime, 1.0, 0, tick=1))
    np.testing.assert_allclose(runtime.storage.edge_learned_forward_gate_delta[0, :2], [0.75, 0.25])
    assert runtime.storage.edge_learned_forward_gate_delta[0, 2] == pytest.approx(0.125)
    assert runtime.storage.edge_learned_forward_gate_delta[0, 3] == pytest.approx(0.0)

def test_action_binding_write_cut_preserves_shared_prediction_learning_but_cuts_binding_delta() -> None:
    runtime = _runtime(action_binding_write_enabled=False)
    _activate(runtime, (1.0, -1.0), 0, tick=0)
    runtime.commit_objective_events(_event(runtime, 1.0, 0, tick=1))
    assert runtime.storage is not None
    np.testing.assert_allclose(
        runtime.storage.edge_learned_forward_gate_delta[0, :4],
        [0.25, -0.25, 0.0, 0.0],
    )



def test_action_conditioned_prediction_readout_fails_closed_if_it_can_leak_unfiltered_state() -> None:
    runtime = _runtime()
    assert runtime.storage is not None
    s = runtime.storage
    s.node_expressed[0, 5] = True
    s.node_operator_id[0, 5] = OP_LINEAR
    s.node_activation_phase[0, 5] = 2
    s.edge_expressed[0, 4] = True
    s.edge_source[0, 4] = np.int16(4)
    s.edge_target[0, 4] = np.int16(5)
    s.edge_forward_gate[0, 4] = 1.0
    s.edge_bandwidth[0, 4] = 8.0
    s.edge_phase_mask[0, 4] = np.uint8(ACTIVATION_PHASE_MASK)
    inputs = np.zeros((1, 16), dtype=np.float32)
    runtime.activate(rows=np.array([0], dtype=np.int32), input_values=inputs, tick=0, output_width=8)
    with pytest.raises(ValueError, match="cannot drive downstream activation edges"):
        runtime.commit_prediction(
            np.array([0], dtype=np.int32),
            tick=0,
            sampled_actions=np.array([0], dtype=np.int16),
        )

def test_action_commitment_survives_checkpoint_clone_and_resets_at_birth() -> None:
    runtime = _runtime(capacity=2)
    _activate(runtime, (1.0, 1.0), 1, tick=0)
    assert runtime.prediction_owner is not None and runtime.storage is not None
    clone = runtime.clone()
    assert clone.prediction_owner is not None
    assert int(clone.prediction_owner.commitment_action_id[0]) == 1

    payload = runtime.snapshot_state()
    assert payload is not None
    restored = SubjectVMRuntime.restore(
        runtime.cfg,
        entity_capacity=2,
        payload=payload,
        alive=np.array([True, False]),
        entity_ids=runtime.storage.owner_entity_id.copy(),
        subject_ids=runtime.storage.owner_subject_id.copy(),
    )
    assert restored.prediction_owner is not None
    assert int(restored.prediction_owner.commitment_action_id[0]) == 1

    runtime.inherit_births(
        np.array([0], dtype=np.int32),
        np.array([1], dtype=np.int32),
        np.array([31, 77], dtype=np.uint64),
        np.array([301, 707], dtype=np.uint64),
    )
    assert int(runtime.prediction_owner.commitment_action_id[1]) == -1
    assert not bool(runtime.prediction_owner.commitment_valid[1])
    assert np.count_nonzero(runtime.storage.edge_learned_forward_gate_delta[1]) == 0


def test_v2_prediction_owner_snapshot_restores_with_no_committed_action_identity() -> None:
    from se.subject_vm.prediction import PREDICTION_OWNER_SCHEMA_V2, SubjectVMPredictionOwner

    runtime = _runtime()
    assert runtime.prediction_owner is not None and runtime.storage is not None
    payload = runtime.prediction_owner.snapshot_state()
    payload["schema"] = PREDICTION_OWNER_SCHEMA_V2
    payload["arrays"].pop("commitment_action_id")
    restored = SubjectVMPredictionOwner.from_snapshot(
        1, payload, edge_capacity=runtime.storage.edge_capacity
    )
    assert np.all(restored.commitment_action_id == -1)


def test_config_rejects_action_binding_write_without_action_conditioning() -> None:
    from dataclasses import replace

    cfg = _cfg()
    cfg = replace(
        cfg,
        prediction=replace(
            cfg.prediction,
            action_conditioning_enabled=False,
            action_binding_write_enabled=True,
        ),
    )
    with pytest.raises(ValueError, match="require Action conditioning"):
        validate_subject_vm_config(cfg)
