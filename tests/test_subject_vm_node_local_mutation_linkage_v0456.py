from __future__ import annotations

from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import pytest

from se.cfg import load_config
from se.checkpointing import config_sha256
from se.config_identity import strip_inactive_extensions
from se.subject_vm import (
    LOCAL_ELIGIBILITY_FLAG,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_EVOLUTION_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_NODE_LOCAL_MUTATION_LINKAGE_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackIngressEvolutionConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMFeedbackPlasticityEvolutionConfig,
    SubjectVMNodeLocalMutationLinkageConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMTopologyEvolutionConfig,
    SubjectVMTraceConfig,
    validate_subject_vm_config,
)
from se.subject_vm.config import load_subject_vm_config

ROOT = Path(__file__).resolve().parents[1]


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=0, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _topology(*, node_expression_probability: float = 0.0) -> SubjectVMTopologyEvolutionConfig:
    return SubjectVMTopologyEvolutionConfig(
        schema=SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=1.0,
        node_expression_probability=node_expression_probability,
        node_operator_probability=0.0,
        node_phase_probability=0.0,
        node_input_probability=0.0,
        node_output_probability=0.0,
        node_modulation_probability=1.0,
        node_retention_probability=0.0,
        edge_expression_probability=0.0,
        edge_routing_probability=0.0,
        edge_parameter_probability=0.0,
        gate_mutation_std=0.25,
        gate_min=-2.0,
        gate_max=2.0,
        bandwidth_mutation_std=0.25,
        bandwidth_min=0.25,
        bandwidth_max=2.0,
        max_activation_phase=3,
        max_expressed_nodes=8,
        max_expressed_edges=0,
        birth_mutation_base_cost_units=2,
        birth_mutation_per_field_cost_units=1,
    )


def _cfg(*, linked: bool, node_expression_probability: float = 0.0) -> SubjectVMConfig:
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
        topology_evolution=_topology(
            node_expression_probability=node_expression_probability
        ),
        node_local_mutation_linkage=(
            SubjectVMNodeLocalMutationLinkageConfig(
                schema=SUBJECT_VM_NODE_LOCAL_MUTATION_LINKAGE_SCHEMA,
                enabled=True,
            )
            if linked
            else SubjectVMNodeLocalMutationLinkageConfig()
        ),
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
            enabled=True,
            fact_clip=8.0,
            max_ingress_paths=8,
            evolution=SubjectVMFeedbackIngressEvolutionConfig(
                schema=SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA,
                enabled=True,
                mutation_probability=1.0,
                port_mutation_probability=1.0,
                gate_mutation_probability=1.0,
                gate_mutation_std=0.5,
                gate_min=-2.0,
                gate_max=2.0,
            ),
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
            evolution=SubjectVMFeedbackPlasticityEvolutionConfig(
                schema=SUBJECT_VM_FEEDBACK_PLASTICITY_EVOLUTION_SCHEMA,
                enabled=True,
                mutation_probability=1.0,
                node_eligibility_probability=1.0,
                edge_eligibility_probability=0.0,
                disable_probability=0.0,
                gate_mutation_std=0.5,
                gate_min=-2.0,
                gate_max=2.0,
            ),
        ),
    )


def _runtime(cfg: SubjectVMConfig) -> SubjectVMRuntime:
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
    storage.node_expressed[0, :] = True
    storage.validate_internal()
    return runtime


def _birth(cfg: SubjectVMConfig, *, child_entity: int, child_subject: int) -> SubjectVMRuntime:
    runtime = _runtime(cfg)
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
    storage.validate_internal()
    return runtime


def _single_nonzero_index(values: np.ndarray) -> int:
    indices = np.flatnonzero(values)
    assert indices.size == 1
    return int(indices[0])


def test_nglk_default_off_is_stripped_and_preserves_config_identity() -> None:
    cfg = _cfg(linked=False)
    base = load_config("configs/mvp_small.json")
    payload = strip_inactive_extensions(asdict(replace(base, subject_vm=cfg)))
    assert "node_local_mutation_linkage" not in payload["subject_vm"]
    restored = load_subject_vm_config(asdict(cfg))
    assert restored.node_local_mutation_linkage == SubjectVMNodeLocalMutationLinkageConfig()
    assert config_sha256(replace(base, subject_vm=cfg)) == config_sha256(
        replace(base, subject_vm=replace(cfg))
    )


def test_nglk_enabled_roundtrips_and_requires_fixed_node_expression() -> None:
    enabled = _cfg(linked=True)
    restored = load_subject_vm_config(asdict(enabled))
    assert restored.node_local_mutation_linkage == enabled.node_local_mutation_linkage
    with pytest.raises(ValueError, match="node_expression_probability=0"):
        validate_subject_vm_config(
            _cfg(linked=True, node_expression_probability=0.25)
        )


def test_nglk_default_off_birth_omits_linkage_snapshot_state() -> None:
    runtime = _birth(_cfg(linked=False), child_entity=9001, child_subject=9901)
    assert asdict(runtime.node_local_mutation_linkage_accounting) == {
        "enabled_births": 0,
        "linked_host_births": 0,
        "empty_expressed_births": 0,
    }
    assert "node_local_mutation_linkage_accounting" not in runtime.snapshot_state()


def test_nglk_links_existing_node_local_hosts_without_changing_field_proposals() -> None:
    # This stable identity has distinct legacy hosts, making the covariance change
    # explicit while all stateless proposal streams remain directly comparable.
    child_entity = 9017
    child_subject = 9917
    legacy = _birth(
        _cfg(linked=False), child_entity=child_entity, child_subject=child_subject
    )
    linked = _birth(
        _cfg(linked=True), child_entity=child_entity, child_subject=child_subject
    )
    a = legacy.storage
    b = linked.storage
    assert a is not None and b is not None

    legacy_mod = _single_nonzero_index(a.node_modulation_gate[1])
    linked_mod = _single_nonzero_index(b.node_modulation_gate[1])
    legacy_elig = _single_nonzero_index(a.node_eligibility_gate[1])
    linked_elig = _single_nonzero_index(b.node_eligibility_gate[1])
    legacy_feedback = np.flatnonzero(a.node_feedback_port[1] >= 0)
    linked_feedback = np.flatnonzero(b.node_feedback_port[1] >= 0)
    assert legacy_feedback.size == linked_feedback.size == 1

    # Enabled linkage changes only host covariance: all three existing node-local
    # owners land on one NGLK-selected node, while the legacy owners need not.
    assert linked_mod == linked_elig == int(linked_feedback[0])
    assert len({legacy_mod, legacy_elig, int(legacy_feedback[0])}) > 1

    # Mutation decisions and proposal/value streams are unchanged.  Values are
    # therefore identical; only their node index changes.
    assert float(a.node_modulation_gate[1, legacy_mod]) == pytest.approx(
        float(b.node_modulation_gate[1, linked_mod])
    )
    assert float(a.node_eligibility_gate[1, legacy_elig]) == pytest.approx(
        float(b.node_eligibility_gate[1, linked_elig])
    )
    assert int(a.node_feedback_port[1, legacy_feedback[0]]) == int(
        b.node_feedback_port[1, linked_feedback[0]]
    )
    assert float(a.node_feedback_gate[1, legacy_feedback[0]]) == pytest.approx(
        float(b.node_feedback_gate[1, linked_feedback[0]])
    )
    assert asdict(legacy.topology_evolution_accounting) == asdict(
        linked.topology_evolution_accounting
    )
    assert asdict(legacy.feedback_ingress_accounting) == asdict(
        linked.feedback_ingress_accounting
    )
    assert asdict(legacy.feedback_plasticity_accounting) == asdict(
        linked.feedback_plasticity_accounting
    )
    assert asdict(linked.node_local_mutation_linkage_accounting) == {
        "enabled_births": 1,
        "linked_host_births": 1,
        "empty_expressed_births": 0,
    }


def test_nglk_is_identity_deterministic_and_checkpointed_only_when_enabled() -> None:
    first = _birth(_cfg(linked=True), child_entity=9021, child_subject=9921)
    repeated = _birth(_cfg(linked=True), child_entity=9021, child_subject=9921)
    assert first.storage is not None and repeated.storage is not None
    np.testing.assert_array_equal(
        first.storage.node_modulation_gate[1], repeated.storage.node_modulation_gate[1]
    )
    np.testing.assert_array_equal(
        first.storage.node_feedback_port[1], repeated.storage.node_feedback_port[1]
    )
    np.testing.assert_array_equal(
        first.storage.node_eligibility_gate[1], repeated.storage.node_eligibility_gate[1]
    )
    payload = first.snapshot_state()
    assert payload["node_local_mutation_linkage_accounting"] == {
        "enabled_births": 1,
        "linked_host_births": 1,
        "empty_expressed_births": 0,
    }
    clone = first.clone()
    assert asdict(clone.node_local_mutation_linkage_accounting) == payload[
        "node_local_mutation_linkage_accounting"
    ]


def test_nglk_source_keeps_fpla_edges_and_specialized_projection_owners_independent() -> None:
    source = (ROOT / "src/se/subject_vm/lifecycle.py").read_text(encoding="utf-8")
    assert '_MUTATION_NAMESPACE_NODE_GENE_LINKAGE = 0x4E474C4B  # "NGLK"' in source
    assert '_MUTATION_NAMESPACE_FEEDBACK_PLASTICITY = 0x46504C41  # "FPLA"' in source
    assert "namespace=_MUTATION_NAMESPACE_NODE_GENE_LINKAGE" in source
    plasticity = source[source.index("def _mutate_feedback_plasticity_row"):source.index("def _mutate_signal_projection_row")]
    assert "namespace = _MUTATION_NAMESPACE_FEEDBACK_PLASTICITY" in plasticity
    assert "linked_node_host" in plasticity
    # Edge eligibility keeps its FPLA host stream instead of consuming NGLK.
    assert "_draw(seed, 107, namespace=namespace)" in plasticity
    specialized = source[source.index("def _mutate_signal_projection_row"):source.index("def inherit_birth_rows")]
    assert "linked_node_host" not in specialized
