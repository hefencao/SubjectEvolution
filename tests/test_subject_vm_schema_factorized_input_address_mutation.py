from __future__ import annotations

from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import pytest

from se.config_identity import strip_inactive_extensions
from se.subject_vm import (
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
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
    sample_schema_factorized_input_port,
    subject_vm_input_port_descriptors,
    validate_subject_vm_config,
)
from se.subject_vm.config import (
    SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
    SubjectVMEpistemicIngressConfig,
    load_subject_vm_config,
    subject_vm_input_port_width,
)
from se.subject_vm.lifecycle import _draw, _identity_seed, _nonzero_gate
from se.subject_vm.ports import subject_vm_input_port_names
from se.subject_vm.profiles import unified_subject_vm_capability_config

ROOT = Path(__file__).resolve().parents[1]


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=0, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _topology(*, address_schema: str, disable_probability: float = 0.0) -> SubjectVMTopologyEvolutionConfig:
    return SubjectVMTopologyEvolutionConfig(
        schema=SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=1.0,
        node_expression_probability=0.0,
        node_operator_probability=0.0,
        node_phase_probability=0.0,
        node_input_probability=1.0,
        node_input_address_mutation_schema=address_schema,
        node_input_disable_probability=disable_probability,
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


def _cfg(*, address_schema: str, disable_probability: float = 0.0) -> SubjectVMConfig:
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
        topology_evolution=_topology(
            address_schema=address_schema,
            disable_probability=disable_probability,
        ),
    )


def _birth(cfg: SubjectVMConfig, *, child_entity: int, child_subject: int) -> tuple[int, float]:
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
    storage.node_input_port[0, 0] = np.int16(3)
    storage.node_input_gate[0, 0] = np.float32(0.25)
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
    return int(storage.node_input_port[1, 0]), float(storage.node_input_gate[1, 0])


def test_current_unified_descriptor_is_exact_flat_bijection() -> None:
    activation = unified_subject_vm_capability_config().activation
    names = subject_vm_input_port_names(activation)
    descriptors = subject_vm_input_port_descriptors(activation)
    assert len(descriptors) == subject_vm_input_port_width(activation) == len(names) == 86
    assert [item.flat_port for item in descriptors] == list(range(86))
    assert [item.name for item in descriptors] == list(names)
    assert len({item.path for item in descriptors}) == 86
    assert descriptors[23].name == "entity-reference-1-observed-current"
    assert descriptors[23].path == ("entity-reference", "slot-1", "observed-current")
    assert descriptors[-1].path == (
        "objective-item", "slot-3", "world-feedback", "age-fraction"
    )


def test_explicit_legacy_462_descriptor_remains_available() -> None:
    current = unified_subject_vm_capability_config().activation
    legacy = replace(
        current,
        input_port_schema=(
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA
        ),
    )
    names = subject_vm_input_port_names(legacy)
    descriptors = subject_vm_input_port_descriptors(legacy)
    assert len(descriptors) == subject_vm_input_port_width(legacy) == len(names) == 462
    assert descriptors[-1].path == (
        "objective-item", "slot-3", "source-recall-match", "position-3", "match"
    )


def test_config_defaults_strip_legacy_extension_and_validate_factorized_q() -> None:
    legacy = _cfg(address_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_LEGACY_FLAT_SCHEMA)
    restored = load_subject_vm_config(asdict(legacy))
    assert restored.topology_evolution.node_input_address_mutation_schema == SUBJECT_VM_INPUT_ADDRESS_MUTATION_LEGACY_FLAT_SCHEMA
    assert restored.topology_evolution.node_input_disable_probability == 0.0
    stripped = strip_inactive_extensions({"subject_vm": asdict(legacy)})
    topology = stripped["subject_vm"]["topology_evolution"]
    assert "node_input_address_mutation_schema" not in topology
    assert "node_input_disable_probability" not in topology

    factorized = _cfg(
        address_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_SCHEMA_TREE_SCHEMA,
        disable_probability=0.2,
    )
    validate_subject_vm_config(factorized)
    roundtrip = load_subject_vm_config(asdict(factorized))
    assert roundtrip.topology_evolution.node_input_address_mutation_schema == SUBJECT_VM_INPUT_ADDRESS_MUTATION_SCHEMA_TREE_SCHEMA
    assert roundtrip.topology_evolution.node_input_disable_probability == pytest.approx(0.2)
    with pytest.raises(ValueError, match="legacy-flat.*disable"):
        validate_subject_vm_config(replace(legacy, topology_evolution=replace(legacy.topology_evolution, node_input_disable_probability=0.2)))
    with pytest.raises(ValueError, match="disable probability"):
        validate_subject_vm_config(replace(factorized, topology_evolution=replace(factorized.topology_evolution, node_input_disable_probability=1.1)))


def test_legacy_birth_path_matches_historical_stream_formula_exactly() -> None:
    cfg = _cfg(address_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_LEGACY_FLAT_SCHEMA)
    child_entity = 9017
    child_subject = 9917
    port, gate = _birth(cfg, child_entity=child_entity, child_subject=child_subject)
    seed = _identity_seed(
        parent_entity_id=1001,
        child_entity_id=child_entity,
        child_subject_id=child_subject,
    )
    width = subject_vm_input_port_width(cfg.activation)
    choice = int(_draw(seed, 92) * (width + 1)) % (width + 1)
    expected_port = -1 if choice == width else choice
    expected_gate = (
        0.0
        if expected_port < 0
        else _nonzero_gate(cfg.topology_evolution, seed, 93, 0.25)
    )
    assert port == expected_port
    assert gate == float(np.float32(expected_gate))


def test_factorized_sampler_is_deterministic_semantic_blind_and_flat_compatible() -> None:
    activation = unified_subject_vm_capability_config().activation
    draws = {
        700: 0.9,
        701: 0.49,
        702: 0.3,
        703: 0.7,
        704: 0.1,
        705: 0.8,
        706: 0.2,
        707: 0.6,
        708: 0.4,
    }
    draw = lambda stream: draws.get(stream, 0.5)
    first = sample_schema_factorized_input_port(
        activation, disable_probability=0.2, draw=draw, stream_base=700
    )
    second = sample_schema_factorized_input_port(
        activation, disable_probability=0.2, draw=draw, stream_base=700
    )
    assert first == second
    assert 0 <= first < subject_vm_input_port_width(activation)
    assert sample_schema_factorized_input_port(
        activation, disable_probability=1.0, draw=lambda _: 0.0, stream_base=700
    ) == -1

    source = (ROOT / "src/se/subject_vm/input_address_mutation.py").read_text()
    for forbidden in ("move_social", "fitness", "reward", "selection", "assessor"):
        assert forbidden not in source.lower()


def test_factorized_birth_keeps_flat_storage_and_uses_isolated_proposal_streams() -> None:
    cfg = _cfg(address_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_SCHEMA_TREE_SCHEMA)
    first = _birth(cfg, child_entity=9021, child_subject=9921)
    repeated = _birth(cfg, child_entity=9021, child_subject=9921)
    assert first == repeated
    port, gate = first
    assert 0 <= port < subject_vm_input_port_width(cfg.activation)
    assert -1.0 <= gate <= 1.0 and abs(gate) >= 1.0e-7

    source = (ROOT / "src/se/subject_vm/lifecycle.py").read_text()
    input_block = source[
        source.index("if expressed.size and _draw(seed, 90) < float(cfg.node_input_probability):") :
        source.index("# Generic cognition-token output projection")
    ]
    for historical in ("_draw(seed, 90)", "_draw(seed, 91)", "_draw(seed, 92)", "_nonzero_gate(cfg, seed, 93"):
        assert historical in input_block
    assert "stream_base=700" in input_block
    assert "node_input_port" in SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([1], dtype=np.uint64),
        subject_ids=np.asarray([1], dtype=np.uint64),
    ).storage.node_structural_array_names()



def _epistemic_activation():
    activation = unified_subject_vm_capability_config().activation
    return replace(
        activation,
        epistemic_ingress=SubjectVMEpistemicIngressConfig(
            schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
            enabled=True,
        ),
    )


def test_epistemic_enabled_descriptor_is_exact_111d_structural_bijection() -> None:
    disabled = unified_subject_vm_capability_config().activation
    enabled = _epistemic_activation()
    old = subject_vm_input_port_descriptors(disabled)
    descriptors = subject_vm_input_port_descriptors(enabled)
    names = subject_vm_input_port_names(enabled)
    assert len(old) == 86
    assert len(descriptors) == len(names) == subject_vm_input_port_width(enabled) == 111
    assert descriptors[:86] == old
    assert [item.flat_port for item in descriptors] == list(range(111))
    assert len({item.path for item in descriptors}) == 111
    assert descriptors[86].name == "epistemic-packet-present"
    assert descriptors[86].path == ("epistemic", "evidence", "presence")
    assert descriptors[87].path == (
        "epistemic", "evidence", "thought-token", "coordinate-0"
    )
    assert descriptors[-1].path == (
        "epistemic", "evidence", "thought-token", "coordinate-23"
    )


def test_epistemic_factorized_sampler_targets_presence_and_token_without_new_weights() -> None:
    activation = _epistemic_activation()
    base = {700: 0.5, 701: 0.5, 702: 0.5}
    presence = sample_schema_factorized_input_port(
        activation,
        disable_probability=0.0,
        draw=lambda stream: {**base, 703: 0.25}.get(stream, 0.5),
        stream_base=700,
    )
    token0 = sample_schema_factorized_input_port(
        activation,
        disable_probability=0.0,
        draw=lambda stream: {**base, 703: 0.75, 704: 0.01}.get(stream, 0.5),
        stream_base=700,
    )
    assert presence == 86
    assert token0 == 87


def test_operations_birth_mutation_can_retarget_existing_node_to_epistemic_presence(monkeypatch) -> None:
    import se.subject_vm.lifecycle as lifecycle_module

    base = unified_subject_vm_capability_config()
    cfg = replace(
        base,
        activation=_epistemic_activation(),
        topology_evolution=_topology(
            address_schema=SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
            disable_probability=0.0,
        ),
    )
    draws = {
        90: 0.0,   # address mutation hit
        91: 0.0,   # first expressed node
        700: 0.5,  # disable gate is q=0
        701: 0.5,  # root sibling index 2 => epistemic
        702: 0.5,  # sole evidence child
        703: 0.25, # presence sibling
        800: 0.5,  # presence-mutation gate stays off
    }
    monkeypatch.setattr(
        lifecycle_module,
        "_draw",
        lambda _seed, stream: float(draws.get(int(stream), 0.5)),
    )
    port, gate = _birth(cfg, child_entity=9031, child_subject=9931)
    assert port == 86
    assert abs(gate) >= 1.0e-7
