from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import numpy as np

from se.cfg import load_config
from se.experiments.subject_vm_thought_chain_action_prerequisite import (
    Parameters as ChainParameters,
    _arm_subject_vm,
    _configure_graph,
)
from se.runtime.signalling import emit_actor_signals
from se.runtime.sim import Simulation
from se.subject_vm.config import (
    SUBJECT_VM_SIGNAL_PROJECTION_EVOLUTION_SCHEMA,
    SUBJECT_VM_SIGNAL_PROJECTION_PHYSICAL_COST_SCHEMA,
    SUBJECT_VM_SIGNAL_PROJECTION_SCHEMA,
    SubjectVMSignalProjectionConfig,
    SubjectVMSignalProjectionEvolutionConfig,
    SubjectVMSignalProjectionPhysicalCostConfig,
)
from se.subject_vm.runtime import SubjectVMRuntime
from se.subject_vm.storage import STORAGE_SCHEMA_V5, SubjectVMStorage

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "configs" / "mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"
SAFE_SCALE = 0.0000078125


def _projection(*, evolution: bool = False) -> SubjectVMSignalProjectionConfig:
    return SubjectVMSignalProjectionConfig(
        schema=SUBJECT_VM_SIGNAL_PROJECTION_SCHEMA,
        enabled=True,
        carrier_width=3,
        output_clip=2.0,
        max_active_paths=3,
        evolution=(
            SubjectVMSignalProjectionEvolutionConfig(
                schema=SUBJECT_VM_SIGNAL_PROJECTION_EVOLUTION_SCHEMA,
                enabled=True,
                mutation_probability=1.0,
                port_mutation_probability=0.0,
                gate_mutation_probability=1.0,
                gate_mutation_std=0.25,
                gate_min=-2.0,
                gate_max=2.0,
            )
            if evolution
            else SubjectVMSignalProjectionEvolutionConfig()
        ),
        physical_cost=SubjectVMSignalProjectionPhysicalCostConfig(
            schema=SUBJECT_VM_SIGNAL_PROJECTION_PHYSICAL_COST_SCHEMA,
            enabled=True,
            active_path_cost_units=2,
            energy_per_cost_unit=SAFE_SCALE,
        ),
    )


def _runtime(rows: int = 4, *, evolution: bool = False) -> SubjectVMRuntime:
    base = load_config(BASE)
    svm = _arm_subject_vm(base, "intact-chain")
    svm = replace(svm, signal_projection=_projection(evolution=evolution))
    active = np.arange(rows, dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        svm,
        entity_capacity=max(rows * 2, rows),
        active_rows=active,
        entity_ids=np.arange(1001, 1001 + rows, dtype=np.uint64),
        subject_ids=np.arange(2001, 2001 + rows, dtype=np.uint64),
    )
    _configure_graph(runtime, replace(ChainParameters(), subjects=rows))
    return runtime


def test_role_neutral_projection_is_bounded_and_cost_is_content_independent() -> None:
    runtime = _runtime(3)
    storage = runtime.storage
    assert storage is not None
    rows = np.arange(3, dtype=np.int32)
    storage.node_signal_port[rows, 8] = np.asarray([0, 1, 2], dtype=np.int16)
    storage.node_signal_gate[rows, 8] = np.asarray([1.0, 0.5, 2.0], dtype=np.float32)
    storage.node_state[rows, 8, 0] = np.asarray([0.75, 1.0, 2.0], dtype=np.float32)
    storage.validate_internal()

    first = runtime.project_signal_carriers(rows)
    assert np.allclose(first.carriers, [[0.75, 0, 0], [0, 0.5, 0], [0, 0, 2.0]])
    assert first.active_path_count.tolist() == [1, 1, 1]
    assert first.counted_cost_units.tolist() == [2, 2, 2]
    assert np.allclose(first.physical_energy, np.full(3, 2 * SAFE_SCALE))

    # Change content, including sign and clipping, without changing structure.
    storage.node_state[rows, 8, 0] = np.asarray([-8.0, 0.01, 99.0], dtype=np.float32)
    second = runtime.project_signal_carriers(rows)
    assert np.allclose(second.carriers, [[-2.0, 0, 0], [0, 0.005, 0], [0, 0, 2.0]])
    assert np.array_equal(second.counted_cost_units, first.counted_cost_units)
    assert np.array_equal(second.physical_energy, first.physical_energy)


def test_signal_projection_structure_is_inherited_and_gate_mutation_is_bounded() -> None:
    runtime = _runtime(2, evolution=True)
    storage = runtime.storage
    assert storage is not None
    parents = np.asarray([0, 1], dtype=np.int32)
    children = np.asarray([2, 3], dtype=np.int32)
    storage.node_signal_port[parents, 8] = np.asarray([0, 2], dtype=np.int16)
    storage.node_signal_gate[parents, 8] = np.asarray([0.5, -0.75], dtype=np.float32)
    storage.validate_internal()

    entity_ids = np.asarray([1001, 1002, 3001, 3002], dtype=np.uint64)
    subject_ids = np.asarray([2001, 2002, 4001, 4002], dtype=np.uint64)
    runtime.inherit_births(parents, children, entity_ids, subject_ids)
    assert storage.node_signal_port[children, 8].tolist() == [0, 2]
    assert np.all(storage.node_signal_gate[children, 8] >= -2.0)
    assert np.all(storage.node_signal_gate[children, 8] <= 2.0)
    assert not np.array_equal(storage.node_signal_gate[children, 8], storage.node_signal_gate[parents, 8])
    accounting = runtime.signal_projection_accounting
    assert accounting.inherited_births == 2
    assert accounting.mutated_births == 2
    assert accounting.port_mutations == 0
    assert accounting.gate_mutations == 2


def test_v5_storage_snapshot_restores_with_signal_projection_neutral() -> None:
    base = load_config(BASE)
    svm = _arm_subject_vm(base, "intact-chain")
    runtime = SubjectVMRuntime.initialize(
        svm,
        entity_capacity=2,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([11], dtype=np.uint64),
        subject_ids=np.asarray([21], dtype=np.uint64),
    )
    storage = runtime.storage
    assert storage is not None
    snapshot = storage.snapshot_state()
    old = dict(snapshot)
    old["schema"] = STORAGE_SCHEMA_V5
    old["arrays"] = {
        key: value
        for key, value in snapshot["arrays"].items()
        if key not in {"node_signal_port", "node_signal_gate"}
    }
    restored = SubjectVMStorage.from_snapshot(svm, 2, old)
    assert np.all(restored.node_signal_port == -1)
    assert np.all(restored.node_signal_gate == 0.0)
    restored.validate_internal()


def test_real_direct_signal_uses_projected_carrier_without_changing_public_plan() -> None:
    base = load_config(BASE)
    svm = replace(_arm_subject_vm(base, "intact-chain"), signal_projection=_projection())
    cfg = replace(
        base,
        subject_vm=svm,
        information=replace(
            base.information,
            channel_loss=0.0,
            receiver_noise=0.0,
            classification_error=0.0,
            source_noise=0.0,
            max_signal_delay=0,
        ),
    )
    sim = Simulation(cfg, "/mnt/data/c3_sender_transport_test", backend="cpu")
    p = replace(ChainParameters(), subjects=4)
    _configure_graph(sim.subject_vm, p)
    storage = sim.subject_vm.storage
    assert storage is not None
    senders = np.arange(4, dtype=np.int32)
    receivers = np.arange(4, 8, dtype=np.int32)
    storage.node_signal_port[senders, 8] = np.asarray([0, 1, 2, 0], dtype=np.int16)
    storage.node_signal_gate[senders, 8] = np.float32(1.0)
    storage.node_state[senders, 8, 0] = np.asarray([2.0, 2.0, 2.0, 2.0], dtype=np.float32)
    storage.validate_internal()
    cells = sim.spatial.cell_ids(sim.entities.x[senders], sim.entities.y[senders])
    local = sim.environment.cell_values(cells)
    energy_before = sim.entities.energy[senders].astype(np.float64).copy()

    plan, direct_count, _, projection = emit_actor_signals(
        sim, senders, cells, local, receivers, np.ones(4, dtype=np.float32)
    )
    assert direct_count == 4
    assert projection is not None
    assert np.allclose(
        projection.carriers,
        [[2.0, 0, 0], [0, 2.0, 0], [0, 0, 2.0], [2.0, 0, 0]],
    )
    # Public environmental signal batches remain the legacy three fields and
    # do not depend on the node carrier projection.
    assert [batch.channel for batch in plan.batches] == [0, 1, 2]
    assert [batch.emitter for batch in plan.batches] == ["actor-resource", "actor-danger", "actor-social"]

    active = np.arange(8, dtype=np.int32)
    events = sim.information._receive_direct_events(
        active,
        sim.entities.entity_id,
        np.full(sim.entities.entity_id.shape, 2.0, dtype=np.float32),
        run_seed=cfg.run.seed,
        tick=1,
    )
    assert events.size == 4
    assert np.allclose(events.carrier_values, projection.carriers)
    assert events.source_ids.tolist() == sim.entities.entity_id[senders].astype(int).tolist()
    assert events.receiver_ids.tolist() == sim.entities.entity_id[receivers].astype(int).tolist()
    expected_extra = np.asarray(projection.physical_energy, dtype=np.float64)
    actual_total_debit = energy_before - sim.entities.energy[senders].astype(np.float64)
    base_debit = np.full(4, float(cfg.entities.signal_cost), dtype=np.float64)
    assert np.allclose(actual_total_debit - base_debit, expected_extra, atol=2e-7)


def test_formal_c3_assessment_fixture_and_epoch_are_frozen() -> None:
    import json
    from se.experiments.subject_vm_short_paired_study import _canonical_sha256

    fixture = json.loads((ROOT / "tests/fixtures/subject_vm_communication_sender_c3_v1.json").read_text())
    assert fixture["passed"] is True
    assert fixture["passed_seed_count"] == 6
    target = json.loads((ROOT / "protocols/targets/subject_vm_communication_sender_c3_v1.json").read_text())
    decision = json.loads((ROOT / "protocols/decisions/subject_vm_communication_sender_c3_v1.json").read_text())
    unsigned = dict(decision)
    recorded = unsigned.pop("decision_sha256")
    assert recorded == _canonical_sha256(unsigned)
    epoch = json.loads((ROOT / "protocols/epochs/subject_graph_vm_v1.json").read_text())
    assert target["evidence_identity"]["assessment_sha256"] == fixture["assessment_sha256"]
    assert decision["assessment_sha256"] == fixture["assessment_sha256"]
    assert decision["study_sha256"] == fixture["study_sha256"]
    assert decision["communication_factorial_authorized"] is True
    assert epoch["status"] == "communication-c5r-replicated-c7-target-selection-qualified-c8-preregistration-next"
    assert epoch["subject_vm_communication_sender_c3_contract"]["communication_factorial_authorized"] is True
    assert epoch["subject_vm_communication_sender_c3_contract"]["structured_ingress_authorized"] is False
