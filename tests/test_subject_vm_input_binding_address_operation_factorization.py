from __future__ import annotations

from dataclasses import asdict, replace

import numpy as np
import pytest

from se.config_identity import strip_inactive_extensions
from se.subject_vm import (
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_INPUT_ADDRESS_MUTATION_LEGACY_FLAT_SCHEMA,
    SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
    SUBJECT_VM_INPUT_ADDRESS_MUTATION_SCHEMA_TREE_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE2_SCHEMA,
    SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMTopologyEvolutionConfig,
    validate_subject_vm_config,
)
from se.subject_vm.config import load_subject_vm_config, subject_vm_input_port_width
from se.subject_vm.input_address_mutation import sample_schema_factorized_input_port
from se.subject_vm.lifecycle import _draw, _identity_seed


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=0, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _topology(
    *,
    schema: str,
    address_probability: float = 1.0,
    presence_probability: float = 0.0,
    disable_probability: float = 0.0,
) -> SubjectVMTopologyEvolutionConfig:
    return SubjectVMTopologyEvolutionConfig(
        schema=SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=1.0,
        node_expression_probability=0.0,
        node_operator_probability=0.0,
        node_phase_probability=0.0,
        node_input_probability=address_probability,
        node_input_address_mutation_schema=schema,
        node_input_disable_probability=disable_probability,
        node_input_presence_probability=presence_probability,
        node_trace_probability=0.0,
        node_output_probability=0.0,
        node_modulation_probability=0.0,
        node_retention_probability=0.0,
        edge_expression_probability=0.0,
        edge_routing_probability=0.0,
        edge_parameter_probability=0.0,
        gate_mutation_std=0.25,
        gate_min=-1.0,
        gate_max=1.0,
        bandwidth_mutation_std=0.25,
        bandwidth_min=0.25,
        bandwidth_max=2.0,
        max_activation_phase=3,
        max_expressed_nodes=8,
        max_expressed_edges=0,
        birth_mutation_base_cost_units=2,
        birth_mutation_per_field_cost_units=1,
    )


def _cfg(**kwargs: object) -> SubjectVMConfig:
    return SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE2_SCHEMA,
        node_state_width=2,
        regions=_regions(),
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        topology_evolution=_topology(**kwargs),
    )


def _birth(
    cfg: SubjectVMConfig,
    *,
    parent_port: int,
    parent_gate: float,
    child_entity: int,
    child_subject: int,
) -> tuple[SubjectVMRuntime, int, float]:
    validate_subject_vm_config(cfg)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=np.asarray([1001, 1002], dtype=np.uint64),
        subject_ids=np.asarray([5001, 5002], dtype=np.uint64),
    )
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, 0] = True
    storage.node_activation_period[0, 0] = np.uint16(1)
    storage.node_input_port[0, 0] = np.int16(parent_port)
    storage.node_input_gate[0, 0] = np.float32(parent_gate)
    storage.validate_internal()
    runtime.release_deaths(
        np.asarray([1], dtype=np.int32),
        storage.owner_entity_id.copy(),
        storage.owner_subject_id.copy(),
    )
    entity_ids = storage.owner_entity_id.copy()
    subject_ids = storage.owner_subject_id.copy()
    entity_ids[1] = np.uint64(child_entity)
    subject_ids[1] = np.uint64(child_subject)
    runtime.inherit_births(
        np.asarray([0], dtype=np.int32),
        np.asarray([1], dtype=np.int32),
        entity_ids,
        subject_ids,
    )
    return runtime, int(storage.node_input_port[1, 0]), float(storage.node_input_gate[1, 0])


def _expected_tree_address(cfg: SubjectVMConfig, *, child_entity: int, child_subject: int) -> int:
    seed = _identity_seed(
        parent_entity_id=1001,
        child_entity_id=child_entity,
        child_subject_id=child_subject,
    )
    return sample_schema_factorized_input_port(
        cfg.activation,
        disable_probability=0.0,
        draw=lambda stream: _draw(seed, stream),
        stream_base=700,
    )


def test_operation_schema_config_is_default_off_and_keeps_old_mode_constraints() -> None:
    legacy = _cfg(schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_LEGACY_FLAT_SCHEMA)
    validate_subject_vm_config(legacy)
    assert legacy.topology_evolution.node_input_presence_probability == 0.0
    stripped = strip_inactive_extensions({"subject_vm": asdict(legacy)})
    topology = stripped["subject_vm"]["topology_evolution"]
    assert "node_input_presence_probability" not in topology
    assert "node_input_address_mutation_schema" not in topology
    assert "node_input_disable_probability" not in topology

    tree = _cfg(
        schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_SCHEMA_TREE_SCHEMA,
        disable_probability=0.2,
    )
    validate_subject_vm_config(tree)
    operations = _cfg(
        schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
        address_probability=0.4,
        presence_probability=0.6,
    )
    validate_subject_vm_config(operations)
    restored = load_subject_vm_config(asdict(operations))
    assert restored.topology_evolution.node_input_address_mutation_schema == SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA
    assert restored.topology_evolution.node_input_presence_probability == pytest.approx(0.6)

    with pytest.raises(ValueError, match="presence_probability=0"):
        validate_subject_vm_config(replace(tree, topology_evolution=replace(tree.topology_evolution, node_input_presence_probability=0.1)))
    with pytest.raises(ValueError, match="disable_probability=0"):
        validate_subject_vm_config(replace(operations, topology_evolution=replace(operations.topology_evolution, node_input_disable_probability=0.1)))
    with pytest.raises(ValueError, match="node_input_presence_probability"):
        validate_subject_vm_config(replace(operations, topology_evolution=replace(operations.topology_evolution, node_input_presence_probability=1.1)))


def test_presence_priority_binds_absent_and_suppresses_same_birth_address_accounting() -> None:
    cfg = _cfg(
        schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
        address_probability=1.0,
        presence_probability=1.0,
    )
    child_entity, child_subject = 9101, 9901
    expected = _expected_tree_address(cfg, child_entity=child_entity, child_subject=child_subject)
    runtime, port, gate = _birth(
        cfg, parent_port=-1, parent_gate=0.0,
        child_entity=child_entity, child_subject=child_subject,
    )
    a = runtime.topology_evolution_accounting
    assert port == expected and gate != 0.0
    assert a.node_input_presence_mutations == 1
    assert a.node_input_address_mutations == 0
    assert a.node_input_address_suppressed_by_presence == 1
    assert a.node_input_mutations == 1
    assert a.mutated_births == 1
    assert a.birth_mutation_cost_units == 3


def test_presence_priority_unbinds_present_without_sampling_address_as_realized_change() -> None:
    cfg = _cfg(
        schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
        address_probability=1.0,
        presence_probability=1.0,
    )
    runtime, port, gate = _birth(
        cfg, parent_port=7, parent_gate=0.375,
        child_entity=9102, child_subject=9902,
    )
    a = runtime.topology_evolution_accounting
    assert (port, gate) == (-1, 0.0)
    assert a.node_input_presence_mutations == 1
    assert a.node_input_address_mutations == 0
    assert a.node_input_address_suppressed_by_presence == 1
    assert a.node_input_mutations == 1
    assert a.birth_mutation_cost_units == 3


def test_address_only_is_active_only_gate_preserving_and_realized_only_accounted() -> None:
    cfg = _cfg(
        schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
        address_probability=1.0,
        presence_probability=0.0,
    )
    child_entity, child_subject = 9103, 9903
    expected = _expected_tree_address(cfg, child_entity=child_entity, child_subject=child_subject)
    width = subject_vm_input_port_width(cfg.activation)
    parent_port = (expected + 1) % width
    runtime, port, gate = _birth(
        cfg, parent_port=parent_port, parent_gate=-0.375,
        child_entity=child_entity, child_subject=child_subject,
    )
    a = runtime.topology_evolution_accounting
    assert port == expected != parent_port
    assert gate == float(np.float32(-0.375))
    assert a.node_input_presence_mutations == 0
    assert a.node_input_address_mutations == 1
    assert a.node_input_mutations == 1
    assert a.node_input_address_unbound_noops == 0
    assert a.birth_mutation_cost_units == 3

    unbound_runtime, unbound_port, unbound_gate = _birth(
        cfg, parent_port=-1, parent_gate=0.0,
        child_entity=9104, child_subject=9904,
    )
    u = unbound_runtime.topology_evolution_accounting
    assert (unbound_port, unbound_gate) == (-1, 0.0)
    assert u.node_input_address_unbound_noops == 1
    assert u.node_input_mutations == 0
    assert u.mutated_births == 0
    assert u.birth_mutation_cost_units == 0


def test_legacy_and_tree_q_modes_keep_presence_accounting_zero() -> None:
    legacy = _cfg(schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_LEGACY_FLAT_SCHEMA)
    legacy_runtime, _, _ = _birth(
        legacy, parent_port=3, parent_gate=0.25,
        child_entity=9105, child_subject=9905,
    )
    tree = _cfg(schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_SCHEMA_TREE_SCHEMA, disable_probability=0.2)
    tree_runtime, _, _ = _birth(
        tree, parent_port=3, parent_gate=0.25,
        child_entity=9106, child_subject=9906,
    )
    for runtime in (legacy_runtime, tree_runtime):
        a = runtime.topology_evolution_accounting
        assert a.node_input_mutations == 1
        assert a.node_input_presence_mutations == 0
        assert a.node_input_address_mutations == 0
        assert a.node_input_address_suppressed_by_presence == 0
        assert a.node_input_address_unbound_noops == 0
        assert a.node_input_address_same_noops == 0


def test_snapshot_missing_new_accounting_counters_restores_zero_defaults() -> None:
    cfg = _cfg(
        schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
        address_probability=1.0,
        presence_probability=1.0,
    )
    runtime, _, _ = _birth(
        cfg, parent_port=-1, parent_gate=0.0,
        child_entity=9107, child_subject=9907,
    )
    payload = runtime.snapshot_state()
    assert payload is not None
    raw = payload["topology_evolution_accounting"]
    for key in (
        "node_input_presence_mutations",
        "node_input_address_mutations",
        "node_input_address_suppressed_by_presence",
        "node_input_address_unbound_noops",
        "node_input_address_same_noops",
    ):
        raw.pop(key)
    storage = runtime.storage
    assert storage is not None
    restored = SubjectVMRuntime.restore(
        cfg,
        payload=payload,
        entity_capacity=2,
        alive=storage.occupied.copy(),
        entity_ids=storage.owner_entity_id.copy(),
        subject_ids=storage.owner_subject_id.copy(),
    )
    a = restored.topology_evolution_accounting
    assert a.node_input_mutations == 1
    assert a.node_input_presence_mutations == 0
    assert a.node_input_address_mutations == 0
    assert a.node_input_address_suppressed_by_presence == 0
    assert a.node_input_address_unbound_noops == 0
    assert a.node_input_address_same_noops == 0
