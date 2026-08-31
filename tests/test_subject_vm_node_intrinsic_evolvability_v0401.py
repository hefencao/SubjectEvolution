from __future__ import annotations

from dataclasses import asdict, replace

import numpy as np
import pytest

from se.cfg import load_config
from se.checkpointing import config_sha256
from se.config_identity import strip_inactive_extensions
from se.subject_vm import (
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMRegionConfig,
    SubjectVMTraceConfig,
    SubjectVMRuntime,
    SubjectVMTopologyEvolutionConfig,
    validate_subject_vm_config,
)
from se.subject_vm.config import load_subject_vm_config


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=0, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _cfg(*, mutate_intrinsic: bool) -> SubjectVMConfig:
    probability = 1.0 if mutate_intrinsic else 0.0
    intrinsic = {
        "node_period_probability": probability,
        "max_activation_period": 3 if mutate_intrinsic else 0,
        "node_bias_probability": probability,
        "bias_mutation_std": 0.25 if mutate_intrinsic else 0.0,
        "bias_min": -1.0 if mutate_intrinsic else 0.0,
        "bias_max": 1.0 if mutate_intrinsic else 0.0,
    }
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
            token_width=2,
            token_clip=8.0,
            capacity_per_subject=4,
            retention_ticks=8,
        ),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
            decay=0.5,
            clip=4.0,
            max_age_ticks=4,
        ),
        topology_evolution=SubjectVMTopologyEvolutionConfig(
            schema=SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
            enabled=True,
            mutation_probability=probability,
            node_expression_probability=0.0,
            node_operator_probability=0.0,
            node_phase_probability=0.0,
            node_input_probability=0.0,
            node_output_probability=0.0,
            node_modulation_probability=0.0,
            node_retention_probability=0.0,
            retention_mutation_std=0.0,
            retention_min=0.0,
            retention_max=0.0,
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
            max_expressed_nodes=4,
            max_expressed_edges=0,
            birth_mutation_base_cost_units=2,
            birth_mutation_per_field_cost_units=1,
            **intrinsic,
        ),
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
        active_rows=np.array([0, 1], dtype=np.int32),
        entity_ids=np.array([1001, 1002], dtype=np.uint64),
        subject_ids=np.array([5001, 5002], dtype=np.uint64),
    )


def _birth(runtime: SubjectVMRuntime, *, child_entity: int = 9001, child_subject: int = 9901) -> None:
    storage = runtime.storage
    assert storage is not None
    parent = np.array([0], dtype=np.int32)
    child = np.array([1], dtype=np.int32)
    runtime.release_deaths(child, storage.owner_entity_id.copy(), storage.owner_subject_id.copy())
    entity_ids = storage.owner_entity_id.copy()
    subject_ids = storage.owner_subject_id.copy()
    entity_ids[1] = np.uint64(child_entity)
    subject_ids[1] = np.uint64(child_subject)
    runtime.inherit_births(parent, child, entity_ids, subject_ids)


def _prepare_single_node(runtime: SubjectVMRuntime, *, output_port: int) -> None:
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, 0] = True
    storage.node_activation_period[0, 0] = np.uint16(1)
    storage.node_bias[0, 0] = np.float32(0.0)
    storage.node_learned_bias_delta[0, 0] = np.float32(0.75)
    storage.node_output_port[0, 0] = np.int16(output_port)
    storage.node_output_gate[0, 0] = np.float32(0.5)


def test_intrinsic_period_and_bias_mutation_is_role_neutral_bounded_and_counted() -> None:
    def once(*, output_port: int) -> tuple[int, float, float, dict[str, int | float]]:
        runtime = _runtime(_cfg(mutate_intrinsic=True))
        _prepare_single_node(runtime, output_port=output_port)
        _birth(runtime)
        storage = runtime.storage
        assert storage is not None
        accounting = asdict(runtime.topology_evolution_accounting)
        return (
            int(storage.node_activation_period[1, 0]),
            float(storage.node_bias[1, 0]),
            float(storage.node_learned_bias_delta[1, 0]),
            accounting,
        )

    first = once(output_port=1)
    recoded = once(output_port=7)
    assert first[:3] == recoded[:3]
    period, bias, learned, accounting = first
    assert 1 <= period <= 3 and period != 1
    assert -1.0 <= bias <= 1.0 and bias != 0.0
    assert learned == 0.0
    assert accounting["inherited_births"] == 1
    assert accounting["mutated_births"] == 1
    assert accounting["node_period_mutations"] == 1
    assert accounting["node_bias_mutations"] == 1
    assert accounting["birth_mutation_cost_units"] == 4


def test_intrinsic_zero_mutation_inherits_period_and_bias_but_not_learned_delta() -> None:
    runtime = _runtime(_cfg(mutate_intrinsic=False))
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, 0] = True
    storage.node_activation_period[0, 0] = np.uint16(3)
    storage.node_bias[0, 0] = np.float32(-0.375)
    storage.node_learned_bias_delta[0, 0] = np.float32(0.625)
    _birth(runtime, child_entity=9002, child_subject=9902)
    assert int(storage.node_activation_period[1, 0]) == 3
    assert float(storage.node_bias[1, 0]) == pytest.approx(-0.375)
    assert float(storage.node_learned_bias_delta[1, 0]) == 0.0
    assert runtime.topology_evolution_accounting.node_period_mutations == 0
    assert runtime.topology_evolution_accounting.node_bias_mutations == 0


def test_intrinsic_disabled_fields_preserve_legacy_config_identity() -> None:
    base = load_config("configs/mvp_small.json")
    legacy = _cfg(mutate_intrinsic=False)
    payload = strip_inactive_extensions(asdict(replace(base, subject_vm=legacy)))
    topology = payload["subject_vm"]["topology_evolution"]
    for name in (
        "node_period_probability",
        "max_activation_period",
        "node_bias_probability",
        "bias_mutation_std",
        "bias_min",
        "bias_max",
    ):
        assert name not in topology
    explicit_defaults = replace(
        legacy,
        topology_evolution=replace(
            legacy.topology_evolution,
            node_period_probability=0.0,
            max_activation_period=0,
            node_bias_probability=0.0,
            bias_mutation_std=0.0,
            bias_min=0.0,
            bias_max=0.0,
        ),
    )
    assert config_sha256(replace(base, subject_vm=legacy)) == config_sha256(
        replace(base, subject_vm=explicit_defaults)
    )


def test_intrinsic_config_loader_roundtrips_enabled_fields() -> None:
    cfg = _cfg(mutate_intrinsic=True)
    restored = load_subject_vm_config(asdict(cfg))
    assert restored.topology_evolution.node_period_probability == 1.0
    assert restored.topology_evolution.max_activation_period == 3
    assert restored.topology_evolution.node_bias_probability == 1.0
    assert restored.topology_evolution.bias_mutation_std == 0.25
    assert restored.topology_evolution.bias_min == -1.0
    assert restored.topology_evolution.bias_max == 1.0


def test_intrinsic_mutation_parameters_cannot_be_dormant_or_degenerate() -> None:
    cfg = _cfg(mutate_intrinsic=False)
    with pytest.raises(ValueError, match="disabled subject_vm node period mutation"):
        validate_subject_vm_config(
            replace(
                cfg,
                topology_evolution=replace(cfg.topology_evolution, max_activation_period=3),
            )
        )
    with pytest.raises(ValueError, match="disabled subject_vm node bias mutation"):
        validate_subject_vm_config(
            replace(
                cfg,
                topology_evolution=replace(cfg.topology_evolution, bias_mutation_std=0.25),
            )
        )
    enabled = _cfg(mutate_intrinsic=True)
    with pytest.raises(ValueError, match="max_activation_period"):
        validate_subject_vm_config(
            replace(
                enabled,
                topology_evolution=replace(enabled.topology_evolution, max_activation_period=1),
            )
        )
