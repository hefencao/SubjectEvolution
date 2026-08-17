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


def _cfg(*, candidate_enabled: bool = True) -> SubjectVMConfig:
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
            candidate_projection_enabled=candidate_enabled,
            action_conditioned_shared_write_enabled=True,
            action_binding_write_enabled=True,
        ),
    )


def _runtime(*, candidate_enabled: bool = True) -> SubjectVMRuntime:
    runtime = SubjectVMRuntime.initialize(
        _cfg(candidate_enabled=candidate_enabled),
        entity_capacity=1,
        active_rows=np.array([0], dtype=np.int32),
        entity_ids=np.array([71], dtype=np.uint64),
        subject_ids=np.array([701], dtype=np.uint64),
    )
    assert runtime.storage is not None
    s = runtime.storage
    # x1, x2, A0 identity, A1 identity, terminal prediction readout.
    s.node_expressed[0, :5] = True
    s.node_operator_id[0, :5] = OP_LINEAR
    s.node_activation_phase[0, :4] = 0
    s.node_activation_phase[0, 4] = 1
    s.node_input_port[0, 0] = 0
    s.node_input_port[0, 1] = 1
    s.node_input_gate[0, :2] = 1.0
    s.node_bias[0, 2:4] = 1.0
    s.node_output_port[0, 2:4] = np.array([0, 1], dtype=np.int16)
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
    # Target-style BIND relation y=.75*x1+.25*x2 + {A0:-.5,A1:+.5}.
    s.edge_learned_forward_gate_delta[0, :4] = np.array(
        [0.75, 0.25, -0.5, 0.5], dtype=np.float32
    )
    s.validate_internal()
    return runtime


def _activate(runtime: SubjectVMRuntime, context: tuple[float, float]) -> np.ndarray:
    inputs = np.zeros((1, 16), dtype=np.float32)
    inputs[0, :2] = context
    result = runtime.activate(
        rows=np.array([0], dtype=np.int32), input_values=inputs, tick=10, output_width=8
    )
    return result.action_potentials.copy()


def _snapshot_arrays(runtime: SubjectVMRuntime) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    assert runtime.storage is not None and runtime.prediction_owner is not None
    storage_payload = runtime.storage.snapshot_state()["arrays"]
    owner_payload = runtime.prediction_owner.snapshot_state()["arrays"]
    return (
        {k: np.asarray(v).copy() for k, v in storage_payload.items()},
        {k: np.asarray(v).copy() for k, v in owner_payload.items()},
    )


def _assert_snapshots_equal(
    before: tuple[dict[str, np.ndarray], dict[str, np.ndarray]],
    after: tuple[dict[str, np.ndarray], dict[str, np.ndarray]],
) -> None:
    for lhs, rhs in zip(before, after):
        assert lhs.keys() == rhs.keys()
        for key in lhs:
            assert np.array_equal(lhs[key], rhs[key]), key


def test_candidate_projection_requires_explicit_config_and_action_conditioning() -> None:
    cfg = _cfg()
    invalid = replace(
        cfg,
        prediction=replace(
            cfg.prediction,
            action_conditioning_enabled=False,
            candidate_projection_enabled=True,
        ),
    )
    with pytest.raises(ValueError, match="candidate projection requires Action conditioning"):
        validate_subject_vm_config(invalid)

    runtime = _runtime(candidate_enabled=False)
    _activate(runtime, (1.0, -1.0))
    with pytest.raises(RuntimeError, match="candidate projection is not enabled"):
        runtime.project_prediction_candidates(
            np.array([0], dtype=np.int32),
            tick=10,
            action_mask=np.ones((1, 8), dtype=bool),
        )


def test_candidate_projection_recovers_distinct_action_consequences_before_commit() -> None:
    runtime = _runtime()
    action_potentials = _activate(runtime, (1.0, -1.0))
    assert np.count_nonzero(action_potentials) == 0
    assert runtime.prediction_owner is not None
    assert not bool(runtime.prediction_owner.commitment_valid[0])

    mask = np.zeros((1, 8), dtype=bool)
    mask[0, :2] = True
    batch = runtime.project_prediction_candidates(
        np.array([0], dtype=np.int32), tick=10, action_mask=mask
    )
    # shared=.75*1+.25*(-1)=.5; target offsets are -0.5/+0.5.
    assert float(batch.values[0, 0, RESOURCE0_FACT]) == pytest.approx(0.0, abs=1e-7)
    assert float(batch.values[0, 1, RESOURCE0_FACT]) == pytest.approx(1.0, abs=1e-7)
    assert np.count_nonzero(batch.values[0, 2:]) == 0
    assert np.array_equal(batch.action_ids, np.arange(8, dtype=np.int16))
    assert np.array_equal(batch.feasible, mask)
    assert not bool(runtime.prediction_owner.commitment_valid[0])


def test_candidate_projection_masks_infeasible_actions_exactly() -> None:
    runtime = _runtime()
    _activate(runtime, (-1.0, 1.0))
    mask = np.zeros((1, 8), dtype=bool)
    mask[0, 1] = True
    batch = runtime.project_prediction_candidates(
        np.array([0], dtype=np.int32), tick=10, action_mask=mask
    )
    # shared=-.5; A1 offset +.5 -> 0; all infeasible Actions remain exact zero.
    assert np.count_nonzero(batch.values) == 0
    assert int(batch.active_path_count[0, 1]) == 1
    assert np.count_nonzero(batch.active_path_count[0, [0, 2, 3, 4, 5, 6, 7]]) == 0


def test_candidate_projection_is_exact_read_only_on_graph_and_prediction_owner() -> None:
    runtime = _runtime()
    action_potentials = _activate(runtime, (1.0, 1.0))
    before = _snapshot_arrays(runtime)
    mask = np.zeros((1, 8), dtype=bool)
    mask[0, :2] = True
    first = runtime.project_prediction_candidates(
        np.array([0], dtype=np.int32), tick=10, action_mask=mask
    )
    second = runtime.project_prediction_candidates(
        np.array([0], dtype=np.int32), tick=10, action_mask=mask.copy()
    )
    after = _snapshot_arrays(runtime)
    _assert_snapshots_equal(before, after)
    assert np.array_equal(first.values, second.values)
    assert np.array_equal(first.feasible, second.feasible)
    assert np.count_nonzero(action_potentials) == 0


def test_candidate_projection_rejects_noncanonical_mask_shape() -> None:
    runtime = _runtime()
    _activate(runtime, (0.0, 0.0))
    with pytest.raises(ValueError, match="Action mask shape mismatch"):
        runtime.project_prediction_candidates(
            np.array([0], dtype=np.int32),
            tick=10,
            action_mask=np.ones((1, 2), dtype=bool),
        )


def test_candidate_projection_preserves_preexisting_settled_error_lifecycle() -> None:
    """Read-only candidate projection must not require historical error state to be absent."""
    from se.experiments.subject_vm_prediction_candidate_projection_pcf0 import _activate, _event, _runtime

    runtime = _runtime(candidate_enabled=True)
    _activate(runtime, (-1.0, -1.0), tick=10)
    runtime.commit_prediction(
        np.array([0], dtype=np.int32),
        tick=10,
        sampled_actions=np.array([0], dtype=np.int16),
    )
    runtime.commit_objective_events(_event(runtime, y=-1.5, action=0, tick=11, event_id=91))
    assert runtime.prediction_owner is not None
    assert not bool(runtime.prediction_owner.commitment_valid[0])
    assert bool(runtime.prediction_owner.error_valid[0])
    before_error = runtime.prediction_owner.error_values[0].copy()
    mask = np.zeros((1, 8), dtype=bool)
    mask[0, :2] = True
    runtime.project_prediction_candidates(np.array([0], dtype=np.int32), tick=12, action_mask=mask)
    assert not bool(runtime.prediction_owner.commitment_valid[0])
    assert bool(runtime.prediction_owner.error_valid[0])
    np.testing.assert_array_equal(runtime.prediction_owner.error_values[0], before_error)
