from __future__ import annotations

from dataclasses import replace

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
)

RESOURCE0_FACT = len(OBJECTIVE_EVENT_DELTA_NAMES)
CONTEXTS = ((-1.0, -1.0), (-1.0, 1.0), (1.0, -1.0), (1.0, 1.0))


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _cfg(*, edge_write_enabled: bool = True) -> SubjectVMConfig:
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
            max_active_paths=2,
            prediction_clip=8.0,
            error_clip=8.0,
            learning_rate=0.5,
            learned_delta_clip=8.0,
            write_enabled=False,
            edge_write_enabled=edge_write_enabled,
            edge_learning_rate=0.25 if edge_write_enabled else 0.0,
            edge_learned_delta_clip=2.0 if edge_write_enabled else 0.0,
            max_edge_write_paths=2 if edge_write_enabled else 0,
        ),
    )


def _runtime(*, edge_write_enabled: bool = True, capacity: int = 1, active_rows=(0,)) -> SubjectVMRuntime:
    entity_ids = np.zeros(capacity, dtype=np.uint64)
    subject_ids = np.zeros(capacity, dtype=np.uint64)
    for row in active_rows:
        entity_ids[row] = np.uint64(31 + row)
        subject_ids[row] = np.uint64(301 + row)
    runtime = SubjectVMRuntime.initialize(
        _cfg(edge_write_enabled=edge_write_enabled),
        entity_capacity=capacity,
        active_rows=np.asarray(active_rows, dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    _install(runtime, row=0)
    return runtime


def _install(runtime: SubjectVMRuntime, *, row: int) -> None:
    assert runtime.storage is not None
    s = runtime.storage
    s.node_expressed[row, :3] = True
    s.node_operator_id[row, :3] = OP_LINEAR
    s.node_activation_phase[row, :2] = 0
    s.node_activation_phase[row, 2] = 1
    s.node_input_port[row, 0] = 0
    s.node_input_port[row, 1] = 1
    s.node_input_gate[row, :2] = 1.0
    s.node_prediction_port[row, 2] = np.int16(RESOURCE0_FACT)
    s.node_prediction_gate[row, 2] = np.float32(1.0)
    s.edge_expressed[row, :2] = True
    s.edge_source[row, :2] = np.asarray([0, 1], dtype=np.int16)
    s.edge_target[row, :2] = np.int16(2)
    s.edge_forward_gate[row, :2] = np.float32(0.0)
    s.edge_bandwidth[row, :2] = np.float32(8.0)
    s.edge_delay[row, :2] = np.uint8(0)
    s.edge_phase_mask[row, :2] = np.uint8(ACTIVATION_PHASE_MASK)
    s.validate_internal()


def _activate(runtime: SubjectVMRuntime, x: tuple[float, float], *, tick: int):
    inputs = np.zeros((1, 16), dtype=np.float32)
    inputs[0, :2] = np.asarray(x, dtype=np.float32)
    activation = runtime.activate(
        rows=np.array([0], dtype=np.int32),
        input_values=inputs,
        tick=tick,
        output_width=8,
    )
    projection = runtime.commit_prediction(np.array([0], dtype=np.int32), tick=tick)
    return activation, float(projection.values[0, RESOURCE0_FACT])


def _event(runtime: SubjectVMRuntime, y: float, *, tick: int, event_id: int) -> SubjectVMObjectiveEventBatch:
    assert runtime.storage is not None
    resource = np.zeros((1, 4), dtype=np.float32)
    resource[0, 0] = np.float32(y)
    return SubjectVMObjectiveEventBatch(
        tick=tick,
        rows=np.array([0], dtype=np.int32),
        event_ids=np.array([event_id], dtype=np.uint64),
        entity_ids=runtime.storage.owner_entity_id[[0]].copy(),
        subject_ids=runtime.storage.owner_subject_id[[0]].copy(),
        action_ids=np.array([0], dtype=np.int16),
        target_subject_ids=np.array([0], dtype=np.uint64),
        success=np.array([True]),
        failure_reason=np.array([0], dtype=np.uint8),
        sampled_probability=np.array([0.5], dtype=np.float32),
        objective_delta=np.zeros((1, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32),
        resolution_resource_delta=resource,
        resolution_internal_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_energy_cost=np.zeros(1, dtype=np.float32),
    )


def _target(x: tuple[float, float]) -> float:
    return 0.75 * x[0] + 0.25 * x[1]


def _settle(runtime: SubjectVMRuntime, x: tuple[float, float], *, tick: int, event_id: int):
    activation, prediction = _activate(runtime, x, tick=tick)
    runtime.commit_objective_events(_event(runtime, _target(x), tick=tick + 1, event_id=event_id))
    return activation, prediction


def _train_leave_one_out(runtime: SubjectVMRuntime, heldout: int, *, epochs: int = 48) -> None:
    train = [x for index, x in enumerate(CONTEXTS) if index != heldout]
    tick = 0
    event_id = 1
    for _ in range(epochs):
        for x in train:
            _settle(runtime, x, tick=tick, event_id=event_id)
            tick += 2
            event_id += 1


def test_fixed_topology_edge_learning_generalizes_to_zero_sample_heldout_context() -> None:
    for heldout, x in enumerate(CONTEXTS):
        runtime = _runtime()
        _train_leave_one_out(runtime, heldout)
        activation, prediction = _activate(runtime, x, tick=10_000 + heldout)
        assert np.count_nonzero(activation.action_potentials) == 0
        assert prediction == pytest.approx(_target(x), abs=2e-3)
        assert runtime.storage is not None
        assert runtime.storage.edge_learned_forward_gate_delta[0, 0] == pytest.approx(0.75, abs=2e-3)
        assert runtime.storage.edge_learned_forward_gate_delta[0, 1] == pytest.approx(0.25, abs=2e-3)
        assert np.count_nonzero(runtime.storage.edge_learned_forward_gate_delta[0, 2:]) == 0
        # Probe-only heldout: no settlement has been delivered for this commitment.
        assert runtime.prediction_owner is not None and bool(runtime.prediction_owner.commitment_valid[0])


def test_edge_write_cut_and_feature_cut_are_exact_null_controls() -> None:
    cut = _runtime(edge_write_enabled=False)
    _train_leave_one_out(cut, 3)
    activation, prediction = _activate(cut, CONTEXTS[3], tick=20_000)
    assert prediction == pytest.approx(0.0)
    assert np.count_nonzero(activation.action_potentials) == 0
    assert cut.storage is not None
    assert np.count_nonzero(cut.storage.edge_learned_forward_gate_delta) == 0

    intact = _runtime()
    _train_leave_one_out(intact, 3)
    activation, prediction = _activate(intact, (0.0, 0.0), tick=20_001)
    assert prediction == pytest.approx(0.0)
    assert np.count_nonzero(activation.action_potentials) == 0


def test_edge_update_uses_frozen_commitment_time_eligibility_and_survives_checkpoint_clone() -> None:
    runtime = _runtime(capacity=2, active_rows=(0,))
    _activate(runtime, (1.0, -1.0), tick=0)
    assert runtime.prediction_owner is not None and runtime.storage is not None
    owner = runtime.prediction_owner
    np.testing.assert_allclose(owner.commitment_edge_derivative[0, :2], [1.0, -1.0])

    clone = runtime.clone()
    assert clone.prediction_owner is not None
    np.testing.assert_array_equal(
        clone.prediction_owner.commitment_edge_derivative,
        owner.commitment_edge_derivative,
    )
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
    np.testing.assert_array_equal(
        restored.prediction_owner.commitment_edge_derivative,
        owner.commitment_edge_derivative,
    )

    # Mutating current source state after commitment must not change credit coordinates.
    runtime.storage.node_state[0, 0, 0] = np.float32(-7.0)
    runtime.storage.node_state[0, 1, 0] = np.float32(5.0)
    runtime.commit_objective_events(_event(runtime, 0.5, tick=1, event_id=1))
    assert runtime.storage.edge_learned_forward_gate_delta[0, 0] == pytest.approx(0.125)
    assert runtime.storage.edge_learned_forward_gate_delta[0, 1] == pytest.approx(-0.125)

    # Structural prediction ancestry inherits; acquired edge deltas and pending eligibility do not.
    runtime.inherit_births(
        np.array([0], dtype=np.int32),
        np.array([1], dtype=np.int32),
        np.array([31, 32], dtype=np.uint64),
        np.array([301, 302], dtype=np.uint64),
    )
    assert runtime.storage.edge_expressed[1, 0]
    assert runtime.storage.node_prediction_port[1, 2] == RESOURCE0_FACT
    assert np.count_nonzero(runtime.storage.edge_learned_forward_gate_delta[1]) == 0
    assert not bool(runtime.prediction_owner.commitment_valid[1])
    assert np.all(runtime.prediction_owner.commitment_edge_fact_port[1] == -1)
    assert np.count_nonzero(runtime.prediction_owner.commitment_edge_derivative[1]) == 0


def test_legacy_p1_prediction_owner_snapshot_restores_with_inert_g0_edge_eligibility() -> None:
    from se.subject_vm.prediction import PREDICTION_OWNER_SCHEMA_V1, SubjectVMPredictionOwner

    runtime = _runtime()
    assert runtime.prediction_owner is not None and runtime.storage is not None
    _activate(runtime, (1.0, 1.0), tick=0)
    payload = runtime.prediction_owner.snapshot_state()
    payload["schema"] = PREDICTION_OWNER_SCHEMA_V1
    payload.pop("edge_capacity")
    payload["arrays"].pop("commitment_edge_fact_port")
    payload["arrays"].pop("commitment_edge_derivative")
    payload["arrays"].pop("commitment_action_id")
    restored = SubjectVMPredictionOwner.from_snapshot(
        1,
        payload,
        edge_capacity=runtime.storage.edge_capacity,
    )
    assert np.all(restored.commitment_edge_fact_port == -1)
    assert np.count_nonzero(restored.commitment_edge_derivative) == 0
    assert np.all(restored.commitment_action_id == -1)
    # Historical P1 commitment/error data still round-trips unchanged.
    legacy_names = tuple(
        name for name in runtime.prediction_owner.snapshot_array_names()
        if name not in {"commitment_edge_fact_port", "commitment_edge_derivative", "commitment_action_id"}
    )
    for name in legacy_names:
        np.testing.assert_array_equal(getattr(restored, name), getattr(runtime.prediction_owner, name))


def test_prediction_edge_credit_ignores_nontransmitted_edges_and_storage_rejects_their_learned_delta() -> None:
    runtime = _runtime()
    assert runtime.storage is not None
    storage = runtime.storage
    storage.edge_phase_mask[0, 0] = np.uint8(0)
    storage.validate_internal()

    _activate(runtime, (1.0, 1.0), tick=0)
    assert runtime.prediction_owner is not None
    assert int(runtime.prediction_owner.commitment_edge_fact_port[0, 0]) == -1
    assert runtime.prediction_owner.commitment_edge_derivative[0, 0] == pytest.approx(0.0)
    assert int(runtime.prediction_owner.commitment_edge_fact_port[0, 1]) == RESOURCE0_FACT
    runtime.commit_objective_events(_event(runtime, 1.0, tick=1, event_id=1))
    assert storage.edge_learned_forward_gate_delta[0, 0] == pytest.approx(0.0)
    assert storage.edge_learned_forward_gate_delta[0, 1] != pytest.approx(0.0)

    storage.edge_learned_forward_gate_delta[0, 0] = np.float32(0.1)
    with pytest.raises(ValueError, match="learned edge deltas without feedback plasticity"):
        storage.validate_internal()
