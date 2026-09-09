from __future__ import annotations

from dataclasses import asdict, replace

import numpy as np
import pytest

from se.cfg import load_config
from se.config_identity import strip_inactive_extensions
from se.subject_vm import (
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_FOUNDER_INITIALIZATION_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE2_SCHEMA,
    SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMFounderInitializationConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMTopologyEvolutionConfig,
    validate_subject_vm_config,
)
from se.subject_vm.config import load_subject_vm_config
from se.subject_vm.runtime import RUNTIME_SCHEMA_V30


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _cfg(*, founder: bool, ordinary_mutation_probability: float = 0.0) -> SubjectVMConfig:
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
        founder_initialization=(
            SubjectVMFounderInitializationConfig(
                schema=SUBJECT_VM_FOUNDER_INITIALIZATION_SCHEMA,
                enabled=True,
            )
            if founder
            else SubjectVMFounderInitializationConfig()
        ),
        topology_evolution=SubjectVMTopologyEvolutionConfig(
            schema=SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
            enabled=True,
            mutation_probability=ordinary_mutation_probability,
            node_expression_probability=1.0,
            node_operator_probability=1.0,
            node_phase_probability=1.0,
            node_input_probability=1.0,
            node_output_probability=1.0,
            node_modulation_probability=1.0,
            edge_expression_probability=1.0,
            edge_routing_probability=1.0,
            edge_parameter_probability=1.0,
            gate_mutation_std=0.25,
            gate_min=-1.5,
            gate_max=1.5,
            bandwidth_mutation_std=0.25,
            bandwidth_min=0.25,
            bandwidth_max=2.0,
            max_activation_phase=3,
            max_expressed_nodes=4,
            max_expressed_edges=4,
            birth_mutation_base_cost_units=2,
            birth_mutation_per_field_cost_units=1,
        ),
    )


def _ids(capacity: int) -> tuple[np.ndarray, np.ndarray]:
    return (
        np.arange(1001, 1001 + capacity, dtype=np.uint64),
        np.arange(5001, 5001 + capacity, dtype=np.uint64),
    )


def _structure(runtime: SubjectVMRuntime, rows: np.ndarray) -> dict[str, np.ndarray]:
    storage = runtime.storage
    assert storage is not None
    return {
        name: getattr(storage, name)[rows].copy()
        for name in storage.structural_array_names()
    }


def test_founder_initialization_is_default_off_and_identity_compatible() -> None:
    disabled = _cfg(founder=False)
    enabled = _cfg(founder=True)
    validate_subject_vm_config(disabled)
    validate_subject_vm_config(enabled)

    base = load_config("configs/mvp_small.json")
    stripped = strip_inactive_extensions(asdict(replace(base, subject_vm=disabled)))
    assert "founder_initialization" not in stripped["subject_vm"]
    enabled_payload = strip_inactive_extensions(asdict(replace(base, subject_vm=enabled)))
    assert enabled_payload["subject_vm"]["founder_initialization"] == {
        "schema": SUBJECT_VM_FOUNDER_INITIALIZATION_SCHEMA,
        "enabled": True,
    }

    parsed = load_subject_vm_config(asdict(enabled))
    assert parsed.founder_initialization == enabled.founder_initialization
    with pytest.raises(ValueError, match="requires enabled topology evolution"):
        validate_subject_vm_config(
            replace(
                enabled,
                topology_evolution=SubjectVMTopologyEvolutionConfig(),
            )
        )
    with pytest.raises(ValueError, match="positive node-expression proposal supply"):
        validate_subject_vm_config(
            replace(
                enabled,
                topology_evolution=replace(enabled.topology_evolution, node_expression_probability=0.0),
            )
        )


def test_founder_initialization_requires_run_seed_and_is_deterministic() -> None:
    cfg = _cfg(founder=True)
    rows = np.arange(64, dtype=np.int32)
    entities, subjects = _ids(64)
    with pytest.raises(ValueError, match="requires explicit run_seed"):
        SubjectVMRuntime.initialize(
            cfg,
            entity_capacity=64,
            active_rows=rows,
            entity_ids=entities,
            subject_ids=subjects,
        )

    def once(seed: int) -> tuple[dict[str, np.ndarray], dict[str, int]]:
        runtime = SubjectVMRuntime.initialize(
            cfg,
            entity_capacity=64,
            active_rows=rows,
            entity_ids=entities,
            subject_ids=subjects,
            run_seed=seed,
        )
        return _structure(runtime, rows), asdict(runtime.founder_initialization_accounting)

    a, aa = once(17001)
    b, ba = once(17001)
    c, _ = once(17002)
    assert aa == ba
    assert aa["initialized_rows"] == 64
    assert aa["nonempty_rows"] == 64
    assert all(np.array_equal(a[name], b[name]) for name in a)
    assert any(not np.array_equal(a[name], c[name]) for name in a)


def test_founder_genesis_is_separate_from_ordinary_birth_mutation_and_acquired_state() -> None:
    cfg = _cfg(founder=True, ordinary_mutation_probability=0.0)
    entities, subjects = _ids(2)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=entities,
        subject_ids=subjects,
        run_seed=18001,
    )
    storage = runtime.storage
    assert storage is not None
    assert runtime.founder_initialization_accounting.initialized_rows == 1
    assert runtime.founder_initialization_accounting.nonempty_rows == 1
    assert runtime.topology_evolution_accounting.inherited_births == 0
    assert runtime.topology_evolution_accounting.mutated_births == 0
    assert float(np.abs(storage.node_learned_bias_delta).sum()) == 0.0
    assert float(np.abs(storage.edge_learned_forward_gate_delta).sum()) == 0.0
    assert float(np.abs(storage.node_state).sum()) == 0.0
    assert float(np.abs(storage.node_eligibility_value).sum()) == 0.0
    assert float(np.abs(storage.eligibility_value).sum()) == 0.0

    parent_structure = _structure(runtime, np.asarray([0], dtype=np.int32))
    runtime.inherit_births(
        np.asarray([0], dtype=np.int32),
        np.asarray([1], dtype=np.int32),
        entities,
        subjects,
    )
    child_structure = _structure(runtime, np.asarray([1], dtype=np.int32))
    for name in parent_structure:
        assert np.array_equal(parent_structure[name][0], child_structure[name][0]), name
    assert runtime.topology_evolution_accounting.inherited_births == 1
    assert runtime.topology_evolution_accounting.mutated_births == 0
    assert runtime.founder_initialization_accounting.initialized_rows == 1


def test_disabled_founder_initialization_keeps_true_empty_u0() -> None:
    cfg = _cfg(founder=False, ordinary_mutation_probability=0.0)
    rows = np.arange(8, dtype=np.int32)
    entities, subjects = _ids(8)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=8,
        active_rows=rows,
        entity_ids=entities,
        subject_ids=subjects,
    )
    storage = runtime.storage
    assert storage is not None
    assert not np.any(storage.node_expressed)
    assert not np.any(storage.edge_expressed)
    assert asdict(runtime.founder_initialization_accounting) == {
        "initialized_rows": 0,
        "nonempty_rows": 0,
        "topology_changed_rows": 0,
        "feedback_ingress_changed_rows": 0,
        "feedback_plasticity_changed_rows": 0,
        "node_expression_initializations": 0,
        "edge_expression_initializations": 0,
        "feedback_path_initializations": 0,
        "node_eligibility_initializations": 0,
        "edge_eligibility_initializations": 0,
        "structured_operation_field_initializations": 0,
    }


def test_founder_accounting_roundtrips_without_replaying_genesis() -> None:
    cfg = _cfg(founder=True, ordinary_mutation_probability=0.0)
    rows = np.arange(4, dtype=np.int32)
    entities, subjects = _ids(4)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=4,
        active_rows=rows,
        entity_ids=entities,
        subject_ids=subjects,
        run_seed=19001,
    )
    before = _structure(runtime, rows)
    accounting = asdict(runtime.founder_initialization_accounting)
    snapshot = runtime.snapshot_state()
    assert snapshot is not None

    restored = SubjectVMRuntime.restore(
        cfg,
        entity_capacity=4,
        payload=snapshot,
        alive=np.ones(4, dtype=bool),
        entity_ids=entities,
        subject_ids=subjects,
    )
    cloned = runtime.clone()
    for candidate in (restored, cloned):
        assert asdict(candidate.founder_initialization_accounting) == accounting
        structure = _structure(candidate, rows)
        assert all(np.array_equal(before[name], structure[name]) for name in before)
        assert candidate.topology_evolution_accounting.mutated_births == 0


def test_v30_checkpoint_restores_without_replaying_founder_genesis() -> None:
    cfg = _cfg(founder=True, ordinary_mutation_probability=0.0)
    rows = np.arange(4, dtype=np.int32)
    entities, subjects = _ids(4)
    runtime = SubjectVMRuntime.initialize(
        cfg, entity_capacity=4, active_rows=rows, entity_ids=entities, subject_ids=subjects,
        run_seed=20001,
    )
    before = _structure(runtime, rows)
    snapshot = runtime.snapshot_state()
    assert snapshot is not None
    legacy = dict(snapshot)
    legacy["schema"] = RUNTIME_SCHEMA_V30
    legacy.pop("founder_initialization_accounting", None)
    restored = SubjectVMRuntime.restore(
        cfg, entity_capacity=4, payload=legacy, alive=np.ones(4, dtype=bool),
        entity_ids=entities, subject_ids=subjects,
    )
    after = _structure(restored, rows)
    assert all(np.array_equal(before[name], after[name]) for name in before)
    assert all(value == 0 for value in asdict(restored.founder_initialization_accounting).values())
    assert restored.topology_evolution_accounting.mutated_births == 0


def test_current_checkpoint_requires_founder_accounting_field() -> None:
    cfg = _cfg(founder=True, ordinary_mutation_probability=0.0)
    rows = np.arange(2, dtype=np.int32)
    entities, subjects = _ids(2)
    runtime = SubjectVMRuntime.initialize(
        cfg, entity_capacity=2, active_rows=rows, entity_ids=entities, subject_ids=subjects,
        run_seed=21001,
    )
    snapshot = runtime.snapshot_state()
    assert snapshot is not None
    broken = dict(snapshot)
    broken.pop("founder_initialization_accounting", None)
    with pytest.raises(ValueError, match="missing founder_initialization_accounting"):
        SubjectVMRuntime.restore(
            cfg, entity_capacity=2, payload=broken, alive=np.ones(2, dtype=bool),
            entity_ids=entities, subject_ids=subjects,
        )
