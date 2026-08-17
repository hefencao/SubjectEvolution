from __future__ import annotations

from dataclasses import asdict, replace

import numpy as np
import pytest

from se.subject_vm import (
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
    strip_disabled_subject_vm_section,
)
from se.subject_vm.storage import STORAGE_SCHEMA_V13, SubjectVMStorage

RESOURCE0_FACT = len(OBJECTIVE_EVENT_DELTA_NAMES)
INTERNAL2_FACT = len(OBJECTIVE_EVENT_DELTA_NAMES) + 4 + 2
ENERGY_COST_FACT = len(OBJECTIVE_EVENT_DELTA_NAMES) + 4 + 4


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _prediction_cfg(*, write_enabled: bool = True) -> SubjectVMConfig:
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
            max_active_paths=4,
            prediction_clip=8.0,
            error_clip=8.0,
            learning_rate=0.5,
            learned_delta_clip=8.0,
            write_enabled=write_enabled,
        ),
    )


def _runtime(*, write_enabled: bool = True, capacity: int = 1, active_rows: tuple[int, ...] = (0,)) -> SubjectVMRuntime:
    entity_ids = np.zeros(capacity, dtype=np.uint64)
    subject_ids = np.zeros(capacity, dtype=np.uint64)
    for row in active_rows:
        entity_ids[row] = np.uint64(11 + row)
        subject_ids[row] = np.uint64(101 + row)
    return SubjectVMRuntime.initialize(
        _prediction_cfg(write_enabled=write_enabled),
        entity_capacity=capacity,
        active_rows=np.asarray(active_rows, dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )


def _install_prediction_node(runtime: SubjectVMRuntime, *, port: int = RESOURCE0_FACT, gate: float = 1.0) -> None:
    assert runtime.storage is not None
    storage = runtime.storage
    storage.node_expressed[0, 0] = True
    storage.node_operator_id[0, 0] = OP_LINEAR
    storage.node_prediction_port[0, 0] = np.int16(port)
    storage.node_prediction_gate[0, 0] = np.float32(gate)
    storage.validate_internal()


def _event(
    runtime: SubjectVMRuntime,
    *,
    tick: int,
    event_id: int,
    resource0: float = 0.0,
    internal2: float = 0.0,
    energy_cost: float = 0.0,
) -> SubjectVMObjectiveEventBatch:
    assert runtime.storage is not None
    resource = np.zeros((1, 4), dtype=np.float32)
    resource[0, 0] = np.float32(resource0)
    internal = np.zeros((1, 4), dtype=np.float32)
    internal[0, 2] = np.float32(internal2)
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
        resolution_internal_resource_delta=internal,
        resolution_energy_cost=np.array([energy_cost], dtype=np.float32),
    )


def test_disabled_prediction_preserves_inactive_config_identity() -> None:
    base = SubjectVMConfig(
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
    )
    payload = {"subject_vm": asdict(base)}
    stripped = strip_disabled_subject_vm_section(payload)
    assert "prediction" not in stripped["subject_vm"]


def test_prediction_readout_is_action_neutral_and_cannot_share_action_or_value_owner() -> None:
    runtime = _runtime()
    _install_prediction_node(runtime)
    assert runtime.storage is not None
    inputs = np.zeros((1, 16), dtype=np.float32)
    activation = runtime.activate(rows=np.array([0], dtype=np.int32), input_values=inputs, tick=0, output_width=8)
    assert np.array_equal(activation.action_potentials, np.zeros_like(activation.action_potentials))

    runtime.storage.node_output_port[0, 0] = 3
    with pytest.raises(ValueError, match="cannot directly own Action output"):
        runtime.storage.validate_internal()
    runtime.storage.node_output_port[0, 0] = -1
    runtime.storage.node_modulation_gate[0, 0] = np.float32(1.0)
    with pytest.raises(ValueError, match="cannot also own value modulation"):
        runtime.storage.validate_internal()


def test_prediction_error_preserves_objective_fact_coordinates_and_updates_only_mapped_node() -> None:
    runtime = _runtime()
    _install_prediction_node(runtime, port=RESOURCE0_FACT)
    runtime.commit_prediction(np.array([0], dtype=np.int32), tick=0)
    runtime.commit_objective_events(
        _event(runtime, tick=1, event_id=1, resource0=1.25, internal2=-0.75, energy_cost=0.2)
    )
    batch = runtime.last_prediction_settlement_batch
    assert batch is not None and bool(batch.settled[0])
    assert batch.error_values[0, RESOURCE0_FACT] == pytest.approx(1.25)
    assert batch.error_values[0, INTERNAL2_FACT] == pytest.approx(-0.75)
    assert batch.error_values[0, ENERGY_COST_FACT] == pytest.approx(0.2)
    untouched = batch.error_values[0].copy()
    untouched[[RESOURCE0_FACT, INTERNAL2_FACT, ENERGY_COST_FACT]] = 0.0
    assert np.count_nonzero(untouched) == 0
    assert runtime.storage is not None
    assert runtime.storage.node_learned_bias_delta[0, 0] == pytest.approx(0.625)
    assert np.count_nonzero(runtime.storage.node_learned_bias_delta[0, 1:]) == 0


def test_repeated_objective_consequence_reduces_prediction_error_while_write_cut_does_not_learn() -> None:
    intact = _runtime(write_enabled=True)
    cut = _runtime(write_enabled=False)
    _install_prediction_node(intact)
    _install_prediction_node(cut)
    intact_errors: list[float] = []
    cut_errors: list[float] = []
    for tick in range(6):
        for runtime, errors in ((intact, intact_errors), (cut, cut_errors)):
            runtime.commit_prediction(np.array([0], dtype=np.int32), tick=2 * tick)
            runtime.commit_objective_events(
                _event(runtime, tick=2 * tick + 1, event_id=100 + tick, resource0=1.0)
            )
            batch = runtime.last_prediction_settlement_batch
            assert batch is not None
            errors.append(abs(float(batch.error_values[0, RESOURCE0_FACT])))
    assert intact_errors[0] == pytest.approx(1.0)
    assert intact_errors[-1] < 0.05
    assert cut_errors == pytest.approx([1.0] * 6)
    assert intact.storage is not None and cut.storage is not None
    assert float(intact.storage.node_learned_bias_delta[0, 0]) > 0.9
    assert float(cut.storage.node_learned_bias_delta[0, 0]) == 0.0
    assert cut.prediction_accounting.settled_rows == 6
    assert cut.prediction_accounting.write_rows == 0


def test_prediction_structure_inherits_but_acquired_content_and_dynamic_owner_reset_on_birth() -> None:
    runtime = _runtime(capacity=2, active_rows=(0,))
    _install_prediction_node(runtime)
    assert runtime.storage is not None and runtime.prediction_owner is not None
    runtime.storage.node_learned_bias_delta[0, 0] = np.float32(0.75)
    runtime.commit_prediction(np.array([0], dtype=np.int32), tick=4)

    entity_ids = np.array([11, 12], dtype=np.uint64)
    subject_ids = np.array([101, 102], dtype=np.uint64)
    runtime.inherit_births(
        np.array([0], dtype=np.int32),
        np.array([1], dtype=np.int32),
        entity_ids,
        subject_ids,
    )
    assert runtime.storage.node_prediction_port[1, 0] == RESOURCE0_FACT
    assert runtime.storage.node_prediction_gate[1, 0] == pytest.approx(1.0)
    assert runtime.storage.node_learned_bias_delta[1, 0] == pytest.approx(0.0)
    assert not bool(runtime.prediction_owner.commitment_valid[1])
    assert not bool(runtime.prediction_owner.error_valid[1])
    assert int(runtime.prediction_owner.commitment_serial[1]) == 0


def test_pending_commitment_and_last_error_roundtrip_clone_and_checkpoint_state() -> None:
    runtime = _runtime()
    _install_prediction_node(runtime)
    assert runtime.prediction_owner is not None and runtime.storage is not None
    runtime.commit_prediction(np.array([0], dtype=np.int32), tick=0)
    runtime.commit_objective_events(_event(runtime, tick=1, event_id=1, resource0=1.0))
    runtime.commit_prediction(np.array([0], dtype=np.int32), tick=2)

    clone = runtime.clone()
    assert clone.prediction_owner is not None
    for name in runtime.prediction_owner.snapshot_array_names():
        np.testing.assert_array_equal(getattr(clone.prediction_owner, name), getattr(runtime.prediction_owner, name))

    payload = runtime.snapshot_state()
    assert payload is not None
    restored = SubjectVMRuntime.restore(
        runtime.cfg,
        entity_capacity=1,
        payload=payload,
        alive=np.array([True]),
        entity_ids=runtime.storage.owner_entity_id.copy(),
        subject_ids=runtime.storage.owner_subject_id.copy(),
    )
    assert restored.prediction_owner is not None
    for name in runtime.prediction_owner.snapshot_array_names():
        np.testing.assert_array_equal(getattr(restored.prediction_owner, name), getattr(runtime.prediction_owner, name))


def test_v13_storage_checkpoint_restores_prediction_structure_as_inert_zero() -> None:
    cfg = _prediction_cfg()
    storage = SubjectVMStorage(cfg, entity_capacity=1)
    storage.initialize_rows(np.array([0], dtype=np.int32), np.array([11], dtype=np.uint64), np.array([101], dtype=np.uint64))
    payload = storage.snapshot_state()
    payload["schema"] = STORAGE_SCHEMA_V13
    payload["arrays"].pop("node_prediction_port")
    payload["arrays"].pop("node_prediction_gate")
    restored = SubjectVMStorage.from_snapshot(cfg, 1, payload)
    assert np.all(restored.node_prediction_port == -1)
    assert np.all(restored.node_prediction_gate == 0.0)
