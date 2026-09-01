from __future__ import annotations

from dataclasses import asdict, replace

import numpy as np

from se.cfg import load_config
from se.checkpointing import config_sha256
from se.config_identity import strip_inactive_extensions
from se.subject_vm import (
    ACTIVATION_PHASE_MASK,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE2_SCHEMA,
    SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
    SUBJECT_VM_TOPOLOGY_PHYSICAL_COST_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMTopologyEvolutionConfig,
    SubjectVMTopologyPhysicalCostConfig,
    build_topology_physical_cost_batch,
    validate_subject_vm_config,
)
from se.subject_vm.runtime import RUNTIME_SCHEMA_V16
from se.subject_vm.storage import STORAGE_SCHEMA_V12


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _cfg(*, mutate: bool = True, physical: bool = True) -> SubjectVMConfig:
    probability = 1.0 if mutate else 0.0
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
        topology_evolution=SubjectVMTopologyEvolutionConfig(
            schema=SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
            enabled=True,
            mutation_probability=probability,
            node_expression_probability=probability,
            node_operator_probability=probability,
            node_phase_probability=probability,
            node_input_probability=probability,
            node_output_probability=probability,
            node_modulation_probability=probability,
            edge_expression_probability=probability,
            edge_routing_probability=probability,
            edge_parameter_probability=probability,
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
            physical_cost=(
                SubjectVMTopologyPhysicalCostConfig(
                    schema=SUBJECT_VM_TOPOLOGY_PHYSICAL_COST_SCHEMA,
                    enabled=True,
                    active_node_cost_units=3,
                    active_edge_cost_units=5,
                    energy_per_cost_unit=0.002,
                )
                if physical
                else SubjectVMTopologyPhysicalCostConfig()
            ),
        ),
    )


def _runtime(cfg: SubjectVMConfig, *, capacity: int = 2) -> SubjectVMRuntime:
    rows = np.arange(capacity, dtype=np.int32)
    return SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=capacity,
        active_rows=rows,
        entity_ids=np.arange(1001, 1001 + capacity, dtype=np.uint64),
        subject_ids=np.arange(5001, 5001 + capacity, dtype=np.uint64),
    )


def _replace_child(runtime: SubjectVMRuntime, *, child_entity: int, child_subject: int) -> None:
    storage = runtime.storage
    assert storage is not None
    child = np.array([1], dtype=np.int32)
    parent = np.array([0], dtype=np.int32)
    runtime.release_deaths(child, storage.owner_entity_id.copy(), storage.owner_subject_id.copy())
    entity_ids = storage.owner_entity_id.copy()
    subject_ids = storage.owner_subject_id.copy()
    entity_ids[1] = np.uint64(child_entity)
    subject_ids[1] = np.uint64(child_subject)
    runtime.inherit_births(parent, child, entity_ids, subject_ids)


def _structure(runtime: SubjectVMRuntime, row: int = 1) -> dict[str, np.ndarray]:
    storage = runtime.storage
    assert storage is not None
    names = (
        "node_expressed", "node_operator_id", "node_activation_phase",
        "node_input_port", "node_input_gate", "node_output_port", "node_output_gate",
        "node_modulation_gate",
        "edge_expressed", "edge_source", "edge_target", "edge_forward_gate",
        "edge_delay", "edge_bandwidth", "edge_phase_mask",
    )
    return {name: getattr(storage, name)[row].copy() for name in names}


def test_sg06a_config_is_opt_in_and_preserves_prior_canonical_identity() -> None:
    disabled = SubjectVMConfig(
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
    enabled = _cfg()
    validate_subject_vm_config(disabled)
    validate_subject_vm_config(enabled)
    payload = strip_inactive_extensions(asdict(replace(load_config("configs/mvp_small.json"), subject_vm=disabled)))
    assert "topology_evolution" not in payload["subject_vm"]
    legacy_enabled = strip_inactive_extensions(
        asdict(replace(load_config("configs/mvp_small.json"), subject_vm=_cfg(mutate=False, physical=False)))
    )
    assert "node_modulation_probability" not in legacy_enabled["subject_vm"]["topology_evolution"]
    assert "node_trace_probability" not in legacy_enabled["subject_vm"]["topology_evolution"]
    assert "reward" not in str(asdict(enabled)).lower()
    assert "value" not in str(asdict(enabled.topology_evolution)).lower()
    base = load_config("configs/mvp_small.json")
    assert config_sha256(replace(base, subject_vm=disabled)) == config_sha256(
        replace(base, subject_vm=replace(disabled))
    )


def test_sg06a_clean_graph_birth_mutation_is_identity_derived_and_rng_free() -> None:
    cfg = _cfg(mutate=True, physical=False)

    def once() -> tuple[dict[str, np.ndarray], dict[str, int | float]]:
        runtime = _runtime(cfg)
        storage = runtime.storage
        assert storage is not None
        assert not np.any(storage.node_expressed)
        assert not np.any(storage.edge_expressed)
        _replace_child(runtime, child_entity=9001, child_subject=9901)
        storage.validate_internal()
        structure = _structure(runtime)
        accounting = asdict(runtime.topology_evolution_accounting)
        assert int(np.count_nonzero(structure["node_expressed"])) >= 1
        assert int(np.count_nonzero(structure["node_expressed"])) <= 4
        assert int(np.count_nonzero(structure["edge_expressed"])) <= 4
        assert accounting["inherited_births"] == 1
        assert accounting["mutated_births"] == 1
        assert accounting["node_expression_mutations"] == 1
        assert accounting["node_modulation_mutations"] == 1
        assert np.count_nonzero(structure["node_modulation_gate"]) >= 1
        assert accounting["birth_mutation_cost_units"] > 0
        return structure, accounting

    structure_a, accounting_a = once()
    structure_b, accounting_b = once()
    assert structure_a.keys() == structure_b.keys()
    for key in structure_a:
        np.testing.assert_array_equal(structure_a[key], structure_b[key])
    assert accounting_a == accounting_b


def test_sg06a_zero_mutation_is_exact_structural_inheritance() -> None:
    runtime = _runtime(_cfg(mutate=False, physical=False))
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, 0:2] = True
    storage.node_input_port[0, 0] = 3
    storage.node_input_gate[0, 0] = np.float32(-0.5)
    storage.node_output_port[0, 1] = 4
    storage.node_output_gate[0, 1] = np.float32(0.75)
    storage.node_modulation_gate[0, 1] = np.float32(-0.33)
    storage.edge_expressed[0, 0] = True
    storage.edge_source[0, 0] = 0
    storage.edge_target[0, 0] = 1
    storage.edge_forward_gate[0, 0] = np.float32(0.25)
    storage.edge_delay[0, 0] = 1
    storage.edge_bandwidth[0, 0] = np.float32(1.0)
    storage.edge_phase_mask[0, 0] = ACTIVATION_PHASE_MASK
    before = _structure(runtime, row=0)
    _replace_child(runtime, child_entity=9002, child_subject=9902)
    after = _structure(runtime, row=1)
    for key in before:
        np.testing.assert_array_equal(before[key], after[key])
    assert runtime.topology_evolution_accounting.inherited_births == 1
    assert runtime.topology_evolution_accounting.mutated_births == 0


def test_sg06a_physical_cost_depends_only_on_expressed_counts() -> None:
    runtime = _runtime(_cfg(mutate=False, physical=True))
    storage = runtime.storage
    assert storage is not None
    rows = np.array([0, 1], dtype=np.int32)
    storage.node_expressed[0, 0:2] = True
    storage.node_expressed[1, 0] = True
    storage.edge_expressed[0, 0] = True
    storage.edge_source[0, 0] = 0
    storage.edge_target[0, 0] = 1
    storage.edge_delay[0, 0] = 1
    storage.edge_bandwidth[0, 0] = 1.0
    storage.edge_phase_mask[0, 0] = ACTIVATION_PHASE_MASK
    storage.validate_internal()
    first = build_topology_physical_cost_batch(storage, rows=rows, tick=7)
    assert first.expressed_node_count.tolist() == [2, 1]
    assert first.expressed_edge_count.tolist() == [1, 0]
    assert first.counted_cost_units.tolist() == [11, 3]
    np.testing.assert_allclose(first.energy_cost, [0.022, 0.006])

    storage.node_operator_id[0, 0] = 3
    storage.node_input_port[0, 0] = 15
    storage.node_input_gate[0, 0] = -1.49
    storage.node_output_port[0, 1] = 7
    storage.node_output_gate[0, 1] = 1.49
    storage.edge_source[0, 0] = 1
    storage.edge_target[0, 0] = 0
    storage.edge_forward_gate[0, 0] = -1.49
    storage.edge_bandwidth[0, 0] = 1.75
    storage.validate_internal()
    second = build_topology_physical_cost_batch(storage, rows=rows, tick=8)
    np.testing.assert_array_equal(first.expressed_node_count, second.expressed_node_count)
    np.testing.assert_array_equal(first.expressed_edge_count, second.expressed_edge_count)
    np.testing.assert_array_equal(first.counted_cost_units, second.counted_cost_units)
    np.testing.assert_array_equal(first.energy_cost, second.energy_cost)


def test_sg06a_storage_rejects_structure_above_configured_bound() -> None:
    runtime = _runtime(_cfg(mutate=False, physical=False))
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, 0:5] = True
    try:
        storage.validate_internal()
    except ValueError as exc:
        assert "node count exceeds topology bound" in str(exc)
    else:
        raise AssertionError("topology bound must reject oversized checkpoint structure")


def test_sg06a_clone_and_v16_runtime_restore_preserve_compatibility() -> None:
    runtime = _runtime(_cfg(mutate=True, physical=True))
    _replace_child(runtime, child_entity=9003, child_subject=9903)
    snapshot = runtime.snapshot_state()
    clone = runtime.clone()
    assert asdict(clone.topology_evolution_accounting) == asdict(runtime.topology_evolution_accounting)
    assert clone.storage is not None and runtime.storage is not None
    for key, value in _structure(runtime).items():
        np.testing.assert_array_equal(value, _structure(clone)[key])

    # A pre-SG06A runtime snapshot has no topology accounting.  It remains
    # restorable when the topology extension is disabled.
    disabled_cfg = replace(_cfg(mutate=False, physical=False), topology_evolution=SubjectVMTopologyEvolutionConfig())
    old_runtime = _runtime(disabled_cfg)
    old_snapshot = old_runtime.snapshot_state()
    old_snapshot["schema"] = RUNTIME_SCHEMA_V16
    old_snapshot.pop("topology_evolution_accounting", None)
    restored = SubjectVMRuntime.restore(
        disabled_cfg,
        payload=old_snapshot,
        entity_capacity=2,
        alive=np.array([True, True], dtype=bool),
        entity_ids=np.array([1001, 1002], dtype=np.uint64),
        subject_ids=np.array([5001, 5002], dtype=np.uint64),
    )
    assert asdict(restored.topology_evolution_accounting) == asdict(type(restored.topology_evolution_accounting)())


def test_sg12c_modulation_gate_current_snapshot_roundtrip_and_v12_compatibility() -> None:
    cfg = _cfg(mutate=False, physical=False)
    runtime = _runtime(cfg)
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, 0] = True
    storage.node_modulation_gate[0, 0] = np.float32(-0.75)
    storage.validate_internal()

    clone = runtime.clone()
    assert clone.storage is not None
    assert float(clone.storage.node_modulation_gate[0, 0]) == -0.75

    legacy = runtime.snapshot_state()
    legacy["storage"]["schema"] = STORAGE_SCHEMA_V12
    legacy["storage"]["arrays"].pop("node_modulation_gate")
    restored = SubjectVMRuntime.restore(
        cfg,
        payload=legacy,
        entity_capacity=2,
        alive=np.array([True, True], dtype=bool),
        entity_ids=np.array([1001, 1002], dtype=np.uint64),
        subject_ids=np.array([5001, 5002], dtype=np.uint64),
    )
    assert restored.storage is not None
    assert np.count_nonzero(restored.storage.node_modulation_gate) == 0
