from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import numpy as np

from se.cfg import load_config, validate_config
from se.runtime.sim import Simulation
from se.subject_vm import (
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
)


def _cfg(*, seed: int, action_conditioning_enabled: bool):
    project = Path(__file__).resolve().parents[1]
    base = load_config(project / "configs/mvp_short_subject_vm_stage1_smoke.json")
    regions = tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )
    subject_vm = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE2_SCHEMA,
        node_state_width=3,
        regions=regions,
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
            action_conditioning_enabled=action_conditioning_enabled,
        ),
    )
    cfg = replace(
        base,
        run=replace(base.run, seed=seed, ticks=2),
        world=replace(base.world, initial_entities=32, max_entities=32),
        subject_vm=subject_vm,
    )
    validate_config(cfg)
    return cfg


def _sim(tmp_path: Path, *, seed: int, action_conditioning_enabled: bool) -> Simulation:
    sim = Simulation(
        _cfg(seed=seed, action_conditioning_enabled=action_conditioning_enabled),
        tmp_path,
        backend="cpu",
    )
    assert sim.subject_vm.storage is not None
    storage = sim.subject_vm.storage
    storage.node_expressed[:, 0] = True
    storage.node_operator_id[:, 0] = OP_LINEAR
    storage.node_prediction_port[:, 0] = np.int16(0)
    storage.node_prediction_gate[:, 0] = np.float32(1.0)
    storage.validate_internal()
    return sim


def test_ordinary_world_round_trip_preserves_action_neutral_prediction(tmp_path: Path) -> None:
    sim = _sim(tmp_path / "neutral", seed=69700, action_conditioning_enabled=False)
    active_before = np.flatnonzero(sim.entities.alive).astype(np.int32)
    sim.step()

    settlement = sim.subject_vm.last_prediction_settlement_batch
    assert settlement is not None
    assert sim.subject_vm.prediction_owner is not None
    assert int(sim.subject_vm.prediction_accounting.committed_rows) == int(active_before.size)
    assert int(sim.subject_vm.prediction_accounting.settled_rows) == int(active_before.size)
    assert np.all(settlement.settled)
    assert np.all(settlement.commitment_action_ids == -1)
    assert not np.any(sim.subject_vm.prediction_owner.commitment_valid[active_before])


def test_ordinary_world_round_trip_commits_final_action_when_conditioned(tmp_path: Path) -> None:
    sim = _sim(tmp_path / "conditioned", seed=69700, action_conditioning_enabled=True)
    active_before = np.flatnonzero(sim.entities.alive).astype(np.int32)
    sim.step()

    settlement = sim.subject_vm.last_prediction_settlement_batch
    assert settlement is not None
    assert sim.subject_vm.prediction_owner is not None
    np.testing.assert_array_equal(
        settlement.commitment_action_ids,
        np.asarray(sim.last_intents.action, dtype=np.int16),
    )
    assert np.all(settlement.settled)
    assert int(sim.subject_vm.prediction_accounting.committed_rows) == int(active_before.size)
    assert int(sim.subject_vm.prediction_accounting.settled_rows) == int(active_before.size)
    assert not np.any(sim.subject_vm.prediction_owner.commitment_valid[active_before])
