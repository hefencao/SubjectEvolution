from __future__ import annotations

import inspect
from pathlib import Path

from se.subject_vm import (
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
)

import contract as C


def test_all_three_profiles_validate_without_runtime_or_supply() -> None:
    for profile in C.PROFILES:
        cfg = C.composed_subject_vm_config(profile)
        assert cfg.activation.input_port_schema == SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA
        assert cfg.trace.token_width == 24
        assert cfg.thought_event.enabled and cfg.thought_event.recall.enabled
        assert cfg.thought_event.recall.request_emission.query_token_ports == (20,)
        assert cfg.feedback_plasticity.modulation_readout_schema == SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA
        assert cfg.interaction_event_reception.enabled


def test_carrier_preserving_generic_field_union_uses_existing_anchors_only() -> None:
    for profile, owner in (("standing", 0.75), ("ecological", 0.01)):
        cfg = C.composed_subject_vm_config(profile); top = cfg.topology_evolution
        assert top.mutation_probability == owner
        assert top.node_input_probability == top.node_trace_probability == top.node_modulation_probability == 0.65
        assert top.node_operator_probability == top.node_phase_probability == 0.65
        assert top.edge_routing_probability == top.edge_parameter_probability == 0.65
        assert top.node_expression_probability == top.edge_expression_probability == top.node_output_probability == 0.0
        assert top.node_bias_probability == top.node_retention_probability == top.node_period_probability == 0.0
        assert cfg.feedback_ingress.evolution.mutation_probability == owner
        assert cfg.feedback_ingress.evolution.port_mutation_probability == cfg.feedback_ingress.evolution.gate_mutation_probability == 0.65
        assert cfg.feedback_plasticity.evolution.mutation_probability == owner
        assert cfg.feedback_plasticity.evolution.node_eligibility_probability == cfg.feedback_plasticity.evolution.edge_eligibility_probability == 0.5


def test_none_profile_preserves_same_capability_and_ecology_consumers_with_mutation_off() -> None:
    cfg = C.composed_subject_vm_config("none")
    assert cfg.topology_evolution.mutation_probability == 0.0
    assert cfg.feedback_ingress.evolution.mutation_probability == 0.0
    assert cfg.feedback_plasticity.evolution.mutation_probability == 0.0
    assert cfg.feedback_ingress.max_ingress_paths == 4 and cfg.feedback_ingress.interaction_event_slots == 4
    assert cfg.feedback_plasticity.step_scale == 0.10
    assert cfg.feedback_plasticity.node_bias_delta_clip == cfg.feedback_plasticity.edge_forward_gate_delta_clip == 0.20
    assert cfg.feedback_plasticity.max_l1_delta_per_tick == 0.50
    assert cfg.node_state_width == 2


def test_contract_is_config_only_and_does_not_execute_birth_or_simulation() -> None:
    source = inspect.getsource(C)
    assert "Simulation(" not in source
    assert ".inherit_births(" not in source
    assert "SubjectVMRuntime.initialize" not in source
    payload = C.audit_payload()
    assert payload["simulation_runs"] == payload["simulation_step_calls"] == payload["fresh_supply_runs"] == 0
    assert payload["runtime_or_birth_instantiated"] is False
    assert payload["next_gate"]["selection_preregistration_admitted_now"] is False
    assert payload["next_gate"]["V7_authorized"] is False


def test_tracked_audit_matches_contract_exactly() -> None:
    import json
    path = Path(__file__).with_name("source_audit.json")
    assert json.loads(path.read_text(encoding="utf-8")) == C.audit_payload()
