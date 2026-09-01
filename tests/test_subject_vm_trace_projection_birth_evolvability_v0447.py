from __future__ import annotations

from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import pytest

from se.subject_vm import (
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE2_SCHEMA,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMTraceConfig,
    SubjectVMTopologyEvolutionConfig,
    validate_subject_vm_config,
)
from se.subject_vm.config import load_subject_vm_config

ROOT = Path(__file__).resolve().parents[1]


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=0, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _topology(*, trace_probability: float) -> SubjectVMTopologyEvolutionConfig:
    return SubjectVMTopologyEvolutionConfig(
        schema=SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=1.0,
        node_expression_probability=0.0,
        node_operator_probability=0.0,
        node_phase_probability=0.0,
        node_input_probability=0.0,
        node_trace_probability=trace_probability,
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


def _cfg(*, trace_probability: float) -> SubjectVMConfig:
    return SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3B_SCHEMA,
        node_state_width=2,
        regions=_regions(),
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=4,
            token_clip=8.0,
            capacity_per_subject=8,
            retention_ticks=8,
        ),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
            decay=0.5,
            clip=4.0,
            max_age_ticks=4,
        ),
        topology_evolution=_topology(trace_probability=trace_probability),
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
            enabled=True,
            fact_clip=8.0,
            max_ingress_paths=4,
        ),
        feedback_plasticity=SubjectVMFeedbackPlasticityConfig(
            schema=SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
            enabled=True,
            modulation_clip=4.0,
            step_scale=0.25,
            node_bias_delta_clip=0.5,
            edge_forward_gate_delta_clip=0.5,
            node_bias_bound=4.0,
            edge_forward_gate_bound=4.0,
            max_l1_delta_per_tick=1.0,
        ),
    )


def _runtime(cfg: SubjectVMConfig) -> SubjectVMRuntime:
    validate_subject_vm_config(cfg)
    return SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=np.asarray([1001, 1002], dtype=np.uint64),
        subject_ids=np.asarray([5001, 5002], dtype=np.uint64),
    )


def _prepare_parent(runtime: SubjectVMRuntime, *, action_output_port: int = 0) -> None:
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, 0] = True
    storage.node_activation_period[0, 0] = np.uint16(1)
    storage.node_output_port[0, 0] = np.int16(action_output_port)
    storage.node_output_gate[0, 0] = np.float32(1.0)
    storage.validate_internal()


def _birth(
    runtime: SubjectVMRuntime,
    *,
    child_entity: int,
    child_subject: int,
) -> tuple[int, float, int]:
    storage = runtime.storage
    assert storage is not None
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
    return (
        int(storage.node_trace_port[1, 0]),
        float(storage.node_trace_gate[1, 0]),
        int(runtime.topology_evolution_accounting.node_trace_mutations),
    )


def test_trace_projection_mutation_requires_an_enabled_trace_surface() -> None:
    cfg = SubjectVMConfig(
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
        topology_evolution=_topology(trace_probability=1.0),
    )
    with pytest.raises(ValueError, match="requires an enabled trace token surface"):
        validate_subject_vm_config(cfg)


def test_trace_projection_default_off_inherits_existing_binding_exactly() -> None:
    runtime = _runtime(_cfg(trace_probability=0.0))
    _prepare_parent(runtime)
    storage = runtime.storage
    assert storage is not None
    storage.node_trace_port[0, 0] = np.int16(3)
    storage.node_trace_gate[0, 0] = np.float32(-0.375)
    port, gate, count = _birth(runtime, child_entity=9001, child_subject=9901)
    assert port == 3
    assert gate == pytest.approx(-0.375)
    assert count == 0
    assert runtime.topology_evolution_accounting.mutated_births == 0


def test_trace_projection_birth_mutation_is_deterministic_bounded_and_role_neutral() -> None:
    def once(*, action_output_port: int) -> tuple[int, float, int, int]:
        runtime = _runtime(_cfg(trace_probability=1.0))
        _prepare_parent(runtime, action_output_port=action_output_port)
        port, gate, count = _birth(runtime, child_entity=9017, child_subject=9917)
        return port, gate, count, int(runtime.topology_evolution_accounting.birth_mutation_cost_units)

    first = once(action_output_port=0)
    repeated = once(action_output_port=0)
    recoded_action = once(action_output_port=7)
    assert first == repeated == recoded_action
    port, gate, count, cost = first
    assert port in {-1, 0, 1, 2, 3}
    assert count == 1 and cost == 3
    if port < 0:
        assert gate == 0.0
    else:
        assert -1.0 <= gate <= 1.0 and abs(gate) >= 1.0e-7


def test_trace_projection_mutation_can_create_active_binding_from_empty_surface() -> None:
    created: list[tuple[int, float]] = []
    for offset in range(1, 17):
        runtime = _runtime(_cfg(trace_probability=1.0))
        _prepare_parent(runtime)
        port, gate, count = _birth(
            runtime,
            child_entity=9100 + offset,
            child_subject=9900 + offset,
        )
        assert count == 1
        if port >= 0:
            created.append((port, gate))
    assert created
    assert all(0 <= port < 4 and abs(gate) >= 1.0e-7 for port, gate in created)


def test_trace_projection_config_loader_roundtrips_enabled_field() -> None:
    cfg = _cfg(trace_probability=0.65)
    restored = load_subject_vm_config(asdict(cfg))
    assert restored.topology_evolution.node_trace_probability == pytest.approx(0.65)


def test_trace_projection_birth_owner_is_semantic_blind_and_stream_isolated() -> None:
    source = (ROOT / "src/se/subject_vm/lifecycle.py").read_text(encoding="utf-8")
    start = source.index("def _mutate_topology_row")
    end = source.index("def _mutate_feedback_ingress_row")
    topology = source[start:end]
    assert "_draw(seed, 600)" in topology
    assert "_draw(seed, 601)" in topology
    assert "_draw(seed, 602)" in topology
    assert "_nonzero_gate(cfg, seed, 603" in topology
    for forbidden in (
        "query_token_ports",
        "source_recall",
        "thought_event",
        "reward",
        "fitness",
        "selection",
    ):
        assert forbidden not in topology.lower()

    other = source[end:]
    for stream in (600, 601, 602, 603):
        assert f"_draw(seed, {stream})" not in other
        assert f"_signed_unit(seed, {stream})" not in other
        assert f"_nonzero_gate(cfg, seed, {stream}" not in other
