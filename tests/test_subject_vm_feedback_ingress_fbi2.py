from __future__ import annotations

from dataclasses import asdict, replace

import numpy as np
import pytest

from se.cfg import load_config
from se.checkpointing import config_sha256
from se.config_identity import strip_inactive_extensions
from se.runtime.sim import Simulation
from se.subject_vm import (
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_FEEDBACK_EVENT_WIDTH,
    SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_PHYSICAL_COST_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE2_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackIngressEvolutionConfig,
    SubjectVMFeedbackIngressPhysicalCostConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    build_feedback_physical_cost_batch,
    validate_subject_vm_config,
)


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _cfg(*, evolve: bool, physical: bool, mutation: float = 1.0) -> SubjectVMConfig:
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
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
            enabled=True,
            fact_clip=4.0,
            max_ingress_paths=2,
            evolution=(
                SubjectVMFeedbackIngressEvolutionConfig(
                    schema=SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA,
                    enabled=True,
                    mutation_probability=mutation,
                    port_mutation_probability=1.0 if mutation else 0.0,
                    gate_mutation_probability=1.0 if mutation else 0.0,
                    gate_mutation_std=0.25,
                    gate_min=-1.5,
                    gate_max=1.5,
                )
                if evolve
                else SubjectVMFeedbackIngressEvolutionConfig()
            ),
            physical_cost=(
                SubjectVMFeedbackIngressPhysicalCostConfig(
                    schema=SUBJECT_VM_FEEDBACK_INGRESS_PHYSICAL_COST_SCHEMA,
                    enabled=True,
                    active_path_cost_units=3,
                    energy_per_cost_unit=0.002,
                )
                if physical
                else SubjectVMFeedbackIngressPhysicalCostConfig()
            ),
        ),
    )


def _runtime(cfg: SubjectVMConfig, capacity: int = 4) -> SubjectVMRuntime:
    entity_ids = np.arange(1001, 1001 + capacity, dtype=np.uint64)
    subject_ids = np.arange(5001, 5001 + capacity, dtype=np.uint64)
    return SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=capacity,
        active_rows=np.arange(capacity, dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )


def _prime_feedback_paths(runtime: SubjectVMRuntime, rows: np.ndarray) -> None:
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[rows, 0] = True
    storage.node_operator_id[rows, 0] = OP_LINEAR
    storage.node_activation_phase[rows, 0] = 0
    storage.node_feedback_port[rows, 0] = 0
    storage.node_feedback_gate[rows, 0] = 0.75
    storage.node_output_port[rows, 0] = 0
    storage.node_output_gate[rows, 0] = 1.0
    storage.validate_internal()


def test_fbi2_config_is_opt_in_and_preserves_fbi1_canonical_identity() -> None:
    base = _cfg(evolve=False, physical=False)
    enabled = _cfg(evolve=True, physical=True)
    validate_subject_vm_config(base)
    validate_subject_vm_config(enabled)
    assert enabled.feedback_ingress.evolution.enabled
    assert enabled.feedback_ingress.physical_cost.enabled
    assert "reward" not in str(asdict(enabled)).lower()
    assert "value" not in str(asdict(enabled)).lower()

    cfg_file = load_config("configs/mvp_small.json")
    legacy_active = replace(cfg_file, subject_vm=base)
    stripped = strip_inactive_extensions(asdict(legacy_active))
    feedback = stripped["subject_vm"]["feedback_ingress"]
    assert "evolution" not in feedback
    assert "physical_cost" not in feedback

    # The existing FB-I1 canonical config identity must not change merely
    # because FB-I2 disabled extension fields now exist in the dataclass.
    round_trip = replace(cfg_file, subject_vm=replace(base))
    assert config_sha256(legacy_active) == config_sha256(round_trip)


def test_fbi2_birth_mutation_is_identity_derived_bounded_and_repeatable() -> None:
    cfg = _cfg(evolve=True, physical=False)
    parent_rows = np.array([0, 1], dtype=np.int32)
    child_rows = np.array([2, 3], dtype=np.int32)

    def run_once() -> tuple[np.ndarray, np.ndarray, dict[str, int | float]]:
        runtime = _runtime(cfg)
        storage = runtime.storage
        assert storage is not None
        _prime_feedback_paths(runtime, parent_rows)
        runtime.release_deaths(
            child_rows,
            storage.owner_entity_id.copy(),
            storage.owner_subject_id.copy(),
        )
        entity_ids = storage.owner_entity_id.copy()
        subject_ids = storage.owner_subject_id.copy()
        entity_ids[child_rows] = np.array([9001, 9002], dtype=np.uint64)
        subject_ids[child_rows] = np.array([9901, 9902], dtype=np.uint64)
        runtime.inherit_births(parent_rows, child_rows, entity_ids, subject_ids)
        ports = storage.node_feedback_port[child_rows].copy()
        gates = storage.node_feedback_gate[child_rows].copy()
        assert np.all((ports >= -1) & (ports < SUBJECT_VM_FEEDBACK_EVENT_WIDTH))
        for row in child_rows.tolist():
            active = storage.node_expressed[row] & (storage.node_feedback_port[row] >= 0)
            assert int(np.count_nonzero(active)) <= 2
        active_gates = gates[ports >= 0]
        assert np.all(active_gates >= -1.5)
        assert np.all(active_gates <= 1.5)
        assert not np.any(storage.feedback_valid[child_rows])
        return ports, gates, asdict(runtime.feedback_ingress_accounting)

    ports_a, gates_a, accounting_a = run_once()
    ports_b, gates_b, accounting_b = run_once()
    np.testing.assert_array_equal(ports_a, ports_b)
    np.testing.assert_array_equal(gates_a, gates_b)
    assert accounting_a == accounting_b
    assert accounting_a["inherited_births"] == 2
    assert accounting_a["mutated_births"] == 2
    assert accounting_a["port_mutations"] == 2
    # A port mutation can disable a path; gate mutation is then intentionally skipped.
    assert 0 <= int(accounting_a["gate_mutations"]) <= 2


def test_fbi2_physical_cost_depends_only_on_active_path_count() -> None:
    runtime = _runtime(_cfg(evolve=False, physical=True), capacity=2)
    storage = runtime.storage
    assert storage is not None
    rows = np.array([0, 1], dtype=np.int32)
    _prime_feedback_paths(runtime, rows)
    storage.node_expressed[0, 1] = True
    storage.node_operator_id[0, 1] = OP_LINEAR
    storage.node_feedback_port[0, 1] = SUBJECT_VM_FEEDBACK_EVENT_WIDTH - 1
    storage.node_feedback_gate[0, 1] = -1.25
    storage.validate_internal()

    first = build_feedback_physical_cost_batch(storage, rows=rows, tick=7)
    assert first.active_path_count.tolist() == [2, 1]
    assert first.counted_cost_units.tolist() == [6, 3]
    np.testing.assert_allclose(first.energy_cost, [0.012, 0.006])

    # Change ports and gate signs/magnitudes while preserving active path count.
    storage.node_feedback_port[0, 0] = 17
    storage.node_feedback_gate[0, 0] = -0.01
    storage.node_feedback_port[0, 1] = 3
    storage.node_feedback_gate[0, 1] = 1.49
    storage.node_feedback_port[1, 0] = 28
    storage.node_feedback_gate[1, 0] = -1.49
    second = build_feedback_physical_cost_batch(storage, rows=rows, tick=8)
    np.testing.assert_array_equal(second.active_path_count, first.active_path_count)
    np.testing.assert_array_equal(second.counted_cost_units, first.counted_cost_units)
    np.testing.assert_array_equal(second.energy_cost, first.energy_cost)


def test_fbi2_runtime_stages_and_simulation_settles_physical_cost(tmp_path) -> None:
    subject_vm = _cfg(evolve=False, physical=True)
    cfg = load_config("configs/mvp_small.json")
    cfg = replace(
        cfg,
        run=replace(
            cfg.run,
            ticks=2,
            metrics_period=100,
            checkpoint_period=100,
            full_checkpoint_enabled=False,
        ),
        world=replace(cfg.world, initial_entities=16, max_entities=32),
        subject_vm=subject_vm,
    )
    sim = Simulation(cfg, tmp_path / "run", backend="cpu")
    storage = sim.subject_vm.storage
    assert storage is not None
    active = np.flatnonzero(sim.entities.alive).astype(np.int32)
    _prime_feedback_paths(sim.subject_vm, active)

    stats = sim.step()
    assert stats.subject_vm_feedback_active_paths == active.size
    assert stats.subject_vm_feedback_physical_cost_units == active.size * 3
    assert stats.subject_vm_feedback_physical_energy == pytest.approx(active.size * 3 * 0.002)
    assert sim.subject_vm.feedback_ingress_accounting.active_path_units == active.size
    assert sim.subject_vm.feedback_ingress_accounting.counted_cost_units == active.size * 3


def test_fbi2_accounting_roundtrips_clone_and_runtime_checkpoint(tmp_path) -> None:
    cfg = _cfg(evolve=True, physical=True, mutation=0.0)
    runtime = _runtime(cfg, capacity=2)
    rows = np.array([0, 1], dtype=np.int32)
    _prime_feedback_paths(runtime, rows)
    runtime.activate(
        rows=rows,
        input_values=np.zeros((2, 16), dtype=np.float32),
        tick=0,
        output_width=8,
    )
    before = asdict(runtime.feedback_ingress_accounting)
    assert before["active_path_units"] == 2
    clone = runtime.clone()
    assert asdict(clone.feedback_ingress_accounting) == before

    payload = runtime.snapshot_state()
    assert payload is not None
    assert payload["feedback_ingress_accounting"] == before
    assert runtime.storage is not None
    restored = SubjectVMRuntime.restore(
        cfg,
        entity_capacity=2,
        payload=payload,
        alive=np.array([True, True]),
        entity_ids=runtime.storage.owner_entity_id.copy(),
        subject_ids=runtime.storage.owner_subject_id.copy(),
    )
    assert asdict(restored.feedback_ingress_accounting) == before
