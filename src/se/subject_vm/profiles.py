"""Production-owned, role-neutral SubjectVM capability profiles.

This module owns reusable SubjectVM capability/configuration surfaces.  It does
not own world physics, selection, mutation incidence, reward/value semantics, or
benchmark-specific target logic.
"""
from __future__ import annotations

from .config import (
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
    SUBJECT_VM_COGNITIVE_MICROSTEP_ORDERED_BUDGET_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMCognitiveMicrostepConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMRecallRequestEmissionConfig,
    SubjectVMRegionConfig,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
    SubjectVMTraceConfig,
    validate_subject_vm_config,
)


def unified_subject_vm_capability_config() -> SubjectVMConfig:
    """Return the production-owned unified role-neutral cognition capability.

    The profile is intentionally free of birth-evolution incidence and ecology
    policy.  Consumers may layer those owners with ``dataclasses.replace`` while
    retaining this cognition ABI unchanged.
    """

    activation = SubjectVMActivationConfig(
        schema=SUBJECT_VM_ACTIVATION_SCHEMA,
        input_port_schema=(
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA
        ),
        output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
        activation_clip=8.0,
        output_clip=8.0,
        entity_reference_capacity=5,
        relation_reference_capacity=1,
        reference_retention_ticks=24,
        objective_item_capacity=4,
        entity_reference_token_ports=(0, 1, 2, 3, 4),
        relation_reference_token_ports=(5,),
        objective_item_reference_token_ports=(6, 7, 19, 21),
        candidate_action_token_ports=(8, 9, 10, 11, 12, 13, 14, 15),
        candidate_argument_token_ports=(16, 17, 18),
        pre_mask_candidate_evaluation_enabled=True,
        emission_credit_capture_enabled=True,
        trajectory_recording_enabled=True,
    )
    recall = SubjectVMThoughtEventRecallConfig(
        schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
        enabled=True,
        min_age_ticks=1,
        max_ingress_paths=2,
        auto_ingest_selected_provenance=True,
        multi_evidence_max_results=2,
        request_emission=SubjectVMRecallRequestEmissionConfig(
            schema=SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
            enabled=True,
            query_token_ports=(20,),
        ),
        cognitive_microstep=SubjectVMCognitiveMicrostepConfig(
            schema=SUBJECT_VM_COGNITIVE_MICROSTEP_ORDERED_BUDGET_SCHEMA,
            enabled=True,
            max_microsteps=2,
            exclude_previous_recalled_event=True,
        ),
    )
    cfg = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3B_SCHEMA,
        node_state_width=2,
        regions=tuple(
            SubjectVMRegionConfig(
                name=name,
                node_capacity=4,
                edge_capacity=4,
                update_period=1,
            )
            for name in SUBJECT_VM_REGION_NAMES
        ),
        activation=activation,
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=24,
            token_clip=8.0,
            capacity_per_subject=12,
            retention_ticks=48,
        ),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
            decay=0.9,
            clip=8.0,
            max_age_ticks=24,
        ),
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
            enabled=True,
            fact_clip=4.0,
            max_ingress_paths=2,
            candidate_residual_schema=SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
            candidate_residual_clip=4.0,
        ),
        feedback_plasticity=SubjectVMFeedbackPlasticityConfig(
            schema=SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
            enabled=True,
            modulation_clip=1.0,
            modulation_readout_schema=(
                SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA
            ),
            step_scale=0.1,
            node_bias_delta_clip=0.5,
            edge_forward_gate_delta_clip=0.5,
            node_bias_bound=2.0,
            edge_forward_gate_bound=4.0,
            max_l1_delta_per_tick=16.0,
            emission_carrier_consumption_enabled=False,
            emission_credit_binding_enabled=False,
        ),
        thought_event=SubjectVMThoughtEventConfig(
            schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
            enabled=True,
            capacity_per_subject=64,
            max_parent_count=2,
            retention_ticks=48,
            recall=recall,
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


__all__ = ["unified_subject_vm_capability_config"]
