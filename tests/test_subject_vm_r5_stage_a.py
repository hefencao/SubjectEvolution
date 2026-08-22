"""SUBJECT-NN-R5 stage-a deterministic mechanism tests: trajectory recording."""
from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from se.subject_vm import (
    SubjectVMRuntime,
    SubjectVMTrajectoryRecorder,
)
from tests.test_subject_vm_e2_candidate_route import _config_with_route


def _runtime(with_trajectory: bool):
    base = _config_with_route(enabled=True)
    cfg = replace(
        base,
        thought_event=replace(
            base.thought_event,
            enabled=True,
            capacity_per_subject=8,
            max_parent_count=2,
            retention_ticks=64,
        ),
    )
    if with_trajectory:
        cfg = replace(
            cfg,
            activation=replace(
                cfg.activation,
                trajectory_recording_enabled=True,
                emission_credit_capture_enabled=True,
            ),
        )
    rows = np.asarray([0], dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=rows,
        entity_ids=np.asarray([11, 12], dtype=np.uint64),
        subject_ids=np.asarray([101, 102], dtype=np.uint64),
    )
    storage = runtime.storage
    storage.node_expressed[0, 0] = True
    storage.node_activation_period[0, 0] = np.uint16(1)
    storage.node_input_port[0, 0] = np.int16(0)
    storage.node_input_gate[0, 0] = np.float32(1.0)
    storage.node_trace_port[0, 0] = np.int16(9)
    storage.node_trace_gate[0, 0] = np.float32(1.0)
    return runtime


def _drive(runtime):
    inputs = np.zeros((1, 16), dtype=np.float32)
    inputs[:, 0] = 1.0
    result = runtime.activate(
        rows=np.asarray([0], dtype=np.int32), input_values=inputs, tick=3, output_width=8
    )
    runtime.discard_pending_activation_metadata()
    return result


def test_disabled_records_nothing() -> None:
    runtime = _runtime(with_trajectory=False)
    _drive(runtime)
    assert runtime.trajectory_recorder is None
    assert runtime.last_trajectory_steps == []


def test_structural_step_recorded_with_carrier_key_and_ports() -> None:
    runtime = _runtime(with_trajectory=True)
    _drive(runtime)
    recorder = runtime.trajectory_recorder
    assert recorder is not None and len(recorder) == 1
    step = recorder.steps[0]
    assert (step.tick, step.cognition_ordinal, step.row) == (3, 1, 0)
    assert step.action_id == 1
    assert step.carrier_key == (3, 1, 0)
    assert 9 in step.structural_token_ports
    assert len(step.net_support_fingerprint) == 64
    # residual facts are caller-attached; absent at structural capture time
    assert step.residual is None and step.feasible is None


def test_attach_residual_updates_exact_step() -> None:
    runtime = _runtime(with_trajectory=True)
    _drive(runtime)
    ok = runtime.trajectory_recorder.attach_residual(
        tick=3, row=0, cognition_ordinal=1, residual=-0.25, feasible=False
    )
    assert ok is True
    step = runtime.trajectory_recorder.steps[0]
    assert step.residual == pytest.approx(-0.25) and step.feasible is False

    ok_missing = runtime.trajectory_recorder.attach_residual(
        tick=99, row=0, cognition_ordinal=1, residual=1.0, feasible=True
    )
    assert ok_missing is False


def test_snapshot_restore_clone_carry_trajectory() -> None:
    runtime = _runtime(with_trajectory=True)
    _drive(runtime)
    payload = runtime.trajectory_recorder.snapshot_state()
    restored = SubjectVMTrajectoryRecorder.from_snapshot(payload)
    clone = SubjectVMTrajectoryRecorder.from_snapshot(payload)
    assert len(restored) == 1 and len(clone) == 1
    a = restored.steps[0]
    b = clone.steps[0]
    assert a == b
    restored.attach_residual(tick=3, row=0, cognition_ordinal=1, residual=0.5, feasible=True)
    assert clone.steps[0].residual is None  # independence after restore


def test_fingerprint_deterministic_across_runs() -> None:
    from se.subject_vm import trajectory_net_support_fingerprint as fp

    net_n = np.asarray([[0.0, 0.5], [0.25, 0.0]], dtype=np.float32)
    net_e = np.asarray([[0.1], [0.0]], dtype=np.float32)
    f1 = fp(net_n, net_e)
    f2 = fp(net_n.copy(), net_e.copy())
    f3 = fp(net_n * 2, net_e)
    assert f1 == f2 and f1 != f3 and len(f3) == 64
