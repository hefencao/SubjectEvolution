"""Versioned configuration for the partitioned unified Subject Graph VM.

The configuration describes generic capacity, scheduling, bounded routing, and
trace-token contracts only.  It must never carry designer-defined cognitive
values, partner classes, social roles, or subjective reward semantics.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

import numpy as np

SUBJECT_VM_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_STAGE1_SCHEMA = "partitioned-subject-graph-vm-stage1-v1"
SUBJECT_VM_STAGE2_SCHEMA = "partitioned-subject-graph-vm-stage2-activation-v1"
SUBJECT_VM_STAGE3_SCHEMA = "partitioned-subject-graph-vm-stage3-token-trace-v1"
SUBJECT_VM_STAGE3B_SCHEMA = "partitioned-subject-graph-vm-stage3b-local-eligibility-v1"
SUBJECT_VM_STAGE3B2_SCHEMA = "partitioned-subject-graph-vm-stage3b2-delayed-association-v1"
SUBJECT_VM_STAGE3B3_SCHEMA = "partitioned-subject-graph-vm-stage3b3-modulation-proposal-v1"
SUBJECT_VM_STAGE3C1_SCHEMA = "partitioned-subject-graph-vm-stage3c1-target-binding-v1"
SUBJECT_VM_STAGE3C2_SCHEMA = "partitioned-subject-graph-vm-stage3c2-update-safety-proposal-v1"
SUBJECT_VM_STAGE3C3_SCHEMA = "partitioned-subject-graph-vm-stage3c3-shadow-transaction-v1"
SUBJECT_VM_STAGE3C4_SCHEMA = "partitioned-subject-graph-vm-stage3c4-guarded-live-write-v1"
SUBJECT_VM_STAGE3C5_SCHEMA = "partitioned-subject-graph-vm-stage3c5-objective-evaluation-window-v1"
SUBJECT_VM_ACTIVATION_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_ACTIVATION_SCHEMA = "bounded-phased-forward-routing-v1"
SUBJECT_VM_INPUT_PORT_SCHEMA = "objective-entity-input-ports-v1"
SUBJECT_VM_EPISTEMIC_INGRESS_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA = "received-thought-token-epistemic-ingress-v1"
SUBJECT_VM_EPISTEMIC_INGRESS_WIDTH = 25
SUBJECT_VM_ENTITY_RELATION_WORKING_SET_INPUT_PORT_SCHEMA = (
    "objective-entity-relation-working-set-input-ports-v1"
)
SUBJECT_VM_ENTITY_RELATION_CANDIDATE_RESULT_INPUT_PORT_SCHEMA = (
    "objective-entity-relation-candidate-result-input-ports-v1"
)
SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA = (
    "objective-entity-relation-objective-item-input-ports-v1"
)
SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA = (
    "objective-entity-relation-objective-item-feedback-input-ports-v1"
)
SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_RESULT_INPUT_PORT_SCHEMA = (
    "objective-entity-relation-objective-item-candidate-result-input-ports-v1"
)
SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_ADDRESS_INPUT_PORT_SCHEMA = (
    "objective-entity-relation-objective-item-address-input-ports-v1"
)
SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_ANCESTRY_INPUT_PORT_SCHEMA = (
    "objective-entity-relation-objective-item-ancestry-input-ports-v1"
)
SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_INPUT_PORT_SCHEMA = (
    "objective-entity-relation-objective-item-candidate-context-input-ports-v1"
)
SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_RELATION_CONTEXT_INPUT_PORT_SCHEMA = (
    "objective-entity-relation-objective-item-relation-context-input-ports-v1"
)
SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_INPUT_PORT_SCHEMA = (
    "objective-entity-relation-objective-item-context-feedback-input-ports-v1"
)
SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA = (
    "objective-entity-relation-objective-item-context-feedback-source-recall-match-input-ports-v1"
)
SUBJECT_VM_OUTPUT_PORT_SCHEMA = "action-potential-output-ports-v1"
SUBJECT_VM_TRACE_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_TRACE_SCHEMA = "continuous-internal-token-objective-event-v1"
SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA = "objective-action-state-delta-v1"
SUBJECT_VM_ELIGIBILITY_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_ELIGIBILITY_SCHEMA = "local-decaying-activity-eligibility-v1"
SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_SCALAR_SCHEMA = "single-exponential-scalar-v1"
SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA = "dual-exponential-role-neutral-basis-v1"
SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA = "sampled-categorical-output-score-v1"
SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA = "sampled-categorical-causal-ancestry-score-v1"
SUBJECT_VM_CANONICAL_DECISION_ANCESTRY_CARRIER_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_CANONICAL_DECISION_ANCESTRY_CARRIER_SCHEMA = "canonical-decision-causal-ancestry-carrier-v1"
SUBJECT_VM_ASSOCIATION_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_ASSOCIATION_SCHEMA = "bounded-delayed-token-similarity-candidate-v1"
SUBJECT_VM_ASSOCIATION_FACT_COST_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_ASSOCIATION_FACT_COST_SCHEMA = "association-objective-fact-read-physical-cost-v1"
SUBJECT_VM_MODULATION_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_MODULATION_SCHEMA = "bounded-objective-contrast-modulation-proposal-v1"
SUBJECT_VM_TARGET_BINDING_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_TARGET_BINDING_SCHEMA = "bootstrap-single-winner-local-eligibility-binding-v1"
SUBJECT_VM_UPDATE_SAFETY_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_UPDATE_SAFETY_SCHEMA = "bounded-compare-and-swap-delta-proposal-v1"
SUBJECT_VM_TRANSACTION_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_TRANSACTION_SCHEMA = "atomic-shadow-cas-rollback-v1"
SUBJECT_VM_LIVE_WRITE_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_LIVE_WRITE_SCHEMA = "guarded-live-write-rollback-window-v1"
SUBJECT_VM_EVALUATION_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_EVALUATION_SCHEMA = "objective-score-free-window-v1"
SUBJECT_VM_THOUGHT_EVENT_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_THOUGHT_EVENT_SCHEMA = "unified-thought-event-arena-t1-v1"
SUBJECT_VM_THOUGHT_EVENT_RECALL_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA = "single-latest-prior-thought-event-recall-v1"
SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_SCHEMA = "single-fact-addressed-prior-thought-event-recall-v1"
SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_MULTI_INGRESS_SCHEMA = (
    "bounded-multi-coordinate-fact-addressed-prior-thought-event-recall-v1"
)
SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA = (
    "bounded-multi-coordinate-latent-token-query-prior-thought-event-recall-v1"
)
# R4's original multi-ingress schema reads several coordinates from one
# selected event.  This opt-in extension keeps that schema byte-compatible
# while allowing a bounded flattened token block containing several distinct
# strict-prior events.  K=0 remains the legacy/single-event path.
SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA = (
    "bounded-multi-evidence-token-block-prior-thought-event-recall-v1"
)
SUBJECT_VM_RECALL_REQUEST_EMISSION_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_RECALL_REQUEST_EMISSION_GRAPH_TOKEN_SCHEMA = (
    "graph-token-shared-recall-request-emission-v1"
)
SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA = (
    "graph-token-ordered-cognition-operation-emission-v1"
)
# The operation carrier remains the same graph-produced structure; this opt-in
# schema only authorizes the first Shared Recall consumer to retain the
# already-resolved entity/relation provenance sidecars instead of dropping
# them at the request boundary.
SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_ADDRESSED_OPERATION_SCHEMA = (
    "graph-token-ordered-addressed-cognition-operation-emission-v1"
)
SUBJECT_VM_RECALL_REQUEST_CARRY_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_RECALL_REQUEST_CARRY_NEXT_ACTIVATION_SCHEMA = (
    "owner-matched-next-activation-recall-request-carry-v1"
)
SUBJECT_VM_RECALL_REQUEST_CARRY_EVIDENCE_LIFECYCLE_SCHEMA = (
    "bounded-evidence-lifecycle-next-activation-recall-carry-v1"
)
SUBJECT_VM_RECALL_EXCLUSION_HISTORY_MAX_CAPACITY = 16
SUBJECT_VM_COGNITIVE_MICROSTEP_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_COGNITIVE_MICROSTEP_SCHEMA = "bounded-shared-recall-subject-graph-cycle-v1"
SUBJECT_VM_COGNITIVE_MICROSTEP_ORDERED_BUDGET_SCHEMA = (
    "bounded-ordered-cognition-operation-budget-v1"
)
SUBJECT_VM_INTERMEDIATE_THOUGHT_EVENT_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_INTERMEDIATE_THOUGHT_EVENT_SCHEMA = "ordered-same-tick-thought-event-v1"
SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_SCHEMA = "bounded-heritable-recall-structure-v1"
SUBJECT_VM_RECALL_STRUCTURE_COST_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_RECALL_STRUCTURE_COST_SCHEMA = "phenotype-sensitive-recall-structure-cost-v1"
SUBJECT_VM_RECALL_PHYSICAL_COST_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_RECALL_PHYSICAL_COST_SCHEMA = "recall-structure-physical-energy-coupling-v1"
SUBJECT_VM_FEEDBACK_INGRESS_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA = "latest-prior-action-objective-fact-ingress-v1"
SUBJECT_VM_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_PREDICTION_ERROR_INGRESS_SCHEMA = "latest-settled-objective-fact-prediction-error-v1"
SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_SCHEMA = "selected-thought-event-prediction-error-v1"
SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA = "pre-mask-action-candidate-residual-ingress-v1"
SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_V2_SCHEMA = "pre-mask-action-candidate-residual-ingress-v2"
SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA = "bounded-heritable-feedback-ingress-v1"
SUBJECT_VM_FEEDBACK_INGRESS_PHYSICAL_COST_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_FEEDBACK_INGRESS_PHYSICAL_COST_SCHEMA = "feedback-ingress-physical-energy-v1"
SUBJECT_VM_INTERACTION_EVENT_ROUTING_POSITIONAL_SCHEMA = "positional-all-event-slots-v1"
SUBJECT_VM_INTERACTION_EVENT_ROUTING_PERMUTATION_INVARIANT_SUM_SCHEMA = "permutation-invariant-interaction-family-sum-v1"
SUBJECT_VM_KNOWLEDGE_RESPONSE_INGRESS_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_KNOWLEDGE_RESPONSE_INGRESS_SCHEMA = "all-held-response-copies-v1"
SUBJECT_VM_FEEDBACK_PLASTICITY_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA = "distributed-endogenous-feedback-plasticity-v1"
SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA = "mean-expressed-v1"
SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_FACT_CAUSAL_SCHEMA = "non-action-feedback-causal-subgraph-mean-v1"
SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA = "fact-causal-node-gated-readout-v1"
SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_LOCAL_SCHEMA = "local-activity-v1"
SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA = "sampled-policy-decision-v1"
SUBJECT_VM_FEEDBACK_PLASTICITY_EVOLUTION_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_FEEDBACK_PLASTICITY_EVOLUTION_SCHEMA = "bounded-heritable-feedback-plasticity-v1"
SUBJECT_VM_FEEDBACK_PLASTICITY_PHYSICAL_COST_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_FEEDBACK_PLASTICITY_PHYSICAL_COST_SCHEMA = "feedback-plasticity-physical-energy-v1"
SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA = (
    "bounded-per-match-emission-credit-lifecycle-v1"
)
SUBJECT_VM_INTERACTION_EVENT_RECEPTION_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SCHEMA = "bounded-object-interaction-event-reception-v1"
SUBJECT_VM_INTERACTION_EVENT_RECEPTION_LEGACY_CARRIER_SCHEMA = "carrier-side-object-interaction-event-v1"
SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SIGNED_CARRIER_SCHEMA = "carrier-side-object-interaction-signed-relation-delta-v1"
SUBJECT_VM_SIGNAL_PROJECTION_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_SIGNAL_PROJECTION_SCHEMA = "bounded-role-neutral-node-carrier-v1"
SUBJECT_VM_SIGNAL_PROJECTION_EVOLUTION_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_SIGNAL_PROJECTION_EVOLUTION_SCHEMA = "bounded-heritable-signal-projection-v1"
SUBJECT_VM_SIGNAL_PROJECTION_PHYSICAL_COST_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_SIGNAL_PROJECTION_PHYSICAL_COST_SCHEMA = "signal-carrier-projection-physical-energy-v1"
SUBJECT_VM_EPISTEMIC_READBACK_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_EPISTEMIC_READBACK_SCHEMA = "dedicated-epistemic-query-readback-v1"
SUBJECT_VM_EPISTEMIC_READBACK_EVOLUTION_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_EPISTEMIC_READBACK_EVOLUTION_SCHEMA = "bounded-heritable-epistemic-query-readout-v1"
SUBJECT_VM_EPISTEMIC_READBACK_PHYSICAL_COST_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_EPISTEMIC_READBACK_PHYSICAL_COST_SCHEMA = "epistemic-readback-physical-energy-v1"
SUBJECT_VM_SIGNAL_TARGET_PROJECTION_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_SIGNAL_TARGET_PROJECTION_SCHEMA = "bounded-role-neutral-partner-slot-v1"
SUBJECT_VM_SIGNAL_TARGET_PROJECTION_EVOLUTION_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_SIGNAL_TARGET_PROJECTION_EVOLUTION_SCHEMA = "bounded-heritable-signal-target-projection-v1"
SUBJECT_VM_SIGNAL_TARGET_PROJECTION_PHYSICAL_COST_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_SIGNAL_TARGET_PROJECTION_PHYSICAL_COST_SCHEMA = "signal-target-projection-physical-energy-v1"
SUBJECT_VM_STRUCTURED_OPERATION_FIELD_READOUT_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_STRUCTURED_OPERATION_FIELD_READOUT_SCHEMA = "graph-owned-typed-descriptor-field-readout-v1"
SUBJECT_VM_STRUCTURED_OPERATION_FIELD_ENUM_WIDTH = 5
SUBJECT_VM_STRUCTURED_OPERATION_FIELD_REFERENCE_WIDTH = 6
SUBJECT_VM_STRUCTURED_OPERATION_FIELD_COEFFICIENT_WIDTH = (
    SUBJECT_VM_STRUCTURED_OPERATION_FIELD_ENUM_WIDTH
    + SUBJECT_VM_STRUCTURED_OPERATION_FIELD_REFERENCE_WIDTH
    + 1
)
SUBJECT_VM_PREDICTION_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_PREDICTION_SCHEMA = "objective-fact-fixed-topology-prediction-v1"
SUBJECT_VM_TOPOLOGY_EVOLUTION_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA = "bounded-heritable-graph-structure-v1"
SUBJECT_VM_FOUNDER_INITIALIZATION_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_FOUNDER_INITIALIZATION_SCHEMA = "role-neutral-single-genesis-pass-v1"
SUBJECT_VM_INPUT_ADDRESS_MUTATION_LEGACY_FLAT_SCHEMA = "legacy-flat-v1"
SUBJECT_VM_INPUT_ADDRESS_MUTATION_SCHEMA_TREE_SCHEMA = "schema-factorized-tree-v1"
SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA = "schema-factorized-operations-v1"
SUBJECT_VM_NODE_LOCAL_MUTATION_LINKAGE_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_NODE_LOCAL_MUTATION_LINKAGE_SCHEMA = "generic-node-local-birth-mutation-host-linkage-v1"
SUBJECT_VM_GENOME_ORGANIZATION_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_GENOME_ORGANIZATION_SCHEMA = "role-neutral-genome-organization-v1"
SUBJECT_VM_TOPOLOGY_PHYSICAL_COST_DISABLED_SCHEMA = "disabled"
SUBJECT_VM_TOPOLOGY_PHYSICAL_COST_SCHEMA = "graph-structure-physical-energy-v1"
SUBJECT_VM_THOUGHT_EVENT_RECALL_CONTENT_MODES = (
    "identity",
    "rotate-one-coordinate-control",
    "zero-content-control",
    "deterministic-cross-subject-shuffle-control",
)
SUBJECT_VM_MODULATION_FACT_WIDTH = 21
SUBJECT_VM_CANDIDATE_RESIDUAL_FACT_WIDTH = 4
SUBJECT_VM_CANDIDATE_ROUTE_ACTION_PORT_COUNT = 8
SUBJECT_VM_FEEDBACK_ACTION_WIDTH = 8
SUBJECT_VM_FEEDBACK_EVENT_WIDTH = SUBJECT_VM_FEEDBACK_ACTION_WIDTH + SUBJECT_VM_MODULATION_FACT_WIDTH
SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH = 2
SUBJECT_VM_KNOWLEDGE_RESPONSE_CONTEXT_BITS = 32
SUBJECT_VM_KNOWLEDGE_RESPONSE_OUTCOME_WIDTH = 5
SUBJECT_VM_KNOWLEDGE_RESPONSE_CARRIER_WIDTH = (
    SUBJECT_VM_KNOWLEDGE_RESPONSE_CONTEXT_BITS
    + SUBJECT_VM_FEEDBACK_ACTION_WIDTH
    + SUBJECT_VM_KNOWLEDGE_RESPONSE_OUTCOME_WIDTH
)
SUBJECT_VM_MODULATION_TARGET_NAMES = (
    "node-bias",
    "node-input-gate",
    "node-output-gate",
    "node-trace-gate",
    "edge-forward-gate",
    "edge-bandwidth",
)
SUBJECT_VM_MODULATION_TARGET_WIDTH = len(SUBJECT_VM_MODULATION_TARGET_NAMES)
SUBJECT_VM_BASE_INPUT_PORT_WIDTH = 16
SUBJECT_VM_ENTITY_REFERENCE_FEATURE_WIDTH = 6
SUBJECT_VM_CANDIDATE_RESULT_FEATURE_WIDTH = 4
SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH = 4
SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_WIDTH = 3
SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_POSITION_COUNT = 4
# A bounded, value-neutral descriptor for a retained candidate operation.  The
# argument coordinate block is one-hot so coordinate ordinals are not treated
# as a scalar priority; the final value in each argument block is clipped by
# the adapter before entering the graph.
SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_WIDTH = (
    SUBJECT_VM_CANDIDATE_ROUTE_ACTION_PORT_COUNT
)
SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_SLOT_COUNT = 8
SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURES_PER_SLOT = (
    SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_SLOT_COUNT + 1
)
SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURE_WIDTH = (
    SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_SLOT_COUNT
    * SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURES_PER_SLOT
)
SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_FEATURE_WIDTH = (
    SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_WIDTH
    + SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURE_WIDTH
)
SUBJECT_VM_REGION_NAMES = (
    "fast-sensorimotor",
    "persistent-state",
    "delayed-association",
    "integrative-drive",
)

FORBIDDEN_COGNITIVE_FIELDS = frozenset(
    {
        "trust",
        "friend",
        "enemy",
        "betrayal",
        "knowledge_value",
        "interest_reward",
        "material_interest",
        "knowledge_interest",
        "protection_value",
        "conflict_value",
        "opportunity_cost_value",
        "group_bonus",
        "reward",
        "subjective_value",
        "valence",
        "polarity",
    }
)


@dataclass(frozen=True)
class SubjectVMRegionConfig:
    """One role-neutral computational partition reservation."""

    name: str
    node_capacity: int
    edge_capacity: int
    update_period: int


@dataclass(frozen=True)
class SubjectVMEpistemicIngressConfig:
    """Default-off reusable external-evidence suffix for one received token."""

    schema: str = SUBJECT_VM_EPISTEMIC_INGRESS_DISABLED_SCHEMA
    enabled: bool = False


@dataclass(frozen=True)
class SubjectVMActivationConfig:
    """Stage-2 bounded forward-routing contract."""

    schema: str = SUBJECT_VM_ACTIVATION_DISABLED_SCHEMA
    input_port_schema: str = SUBJECT_VM_ACTIVATION_DISABLED_SCHEMA
    output_port_schema: str = SUBJECT_VM_ACTIVATION_DISABLED_SCHEMA
    activation_clip: float = 0.0
    output_clip: float = 0.0
    epistemic_ingress: SubjectVMEpistemicIngressConfig = SubjectVMEpistemicIngressConfig()
    entity_reference_capacity: int = 0
    relation_reference_capacity: int = 0
    reference_retention_ticks: int = 0
    objective_item_capacity: int = 0
    entity_reference_token_ports: tuple[int, ...] = ()
    relation_reference_token_ports: tuple[int, ...] = ()
    objective_item_reference_token_ports: tuple[int, ...] = ()
    candidate_action_token_ports: tuple[int, ...] = ()
    candidate_argument_token_ports: tuple[int, ...] = ()
    # Evaluate graph-emitted candidates against the ordinary world facts
    # before policy feasibility masking.  This is a default-off route: it
    # stages only objective residual evidence and never changes logits,
    # masks, arbitration or Action sampling.
    pre_mask_candidate_evaluation_enabled: bool = False
    emission_credit_capture_enabled: bool = False
    trajectory_recording_enabled: bool = False


def subject_vm_entity_relation_working_set_enabled(
    cfg: SubjectVMActivationConfig,
) -> bool:
    """Return whether the activation consumes bounded structural references."""

    return (
        cfg.input_port_schema
        in {
            SUBJECT_VM_ENTITY_RELATION_WORKING_SET_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_CANDIDATE_RESULT_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_RESULT_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_ADDRESS_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_ANCESTRY_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_RELATION_CONTEXT_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
        }
    )


def subject_vm_candidate_result_input_enabled(
    cfg: SubjectVMActivationConfig,
) -> bool:
    """Return whether bounded candidate-result facts are graph-visible."""

    return cfg.input_port_schema in {
        SUBJECT_VM_ENTITY_RELATION_CANDIDATE_RESULT_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_RESULT_INPUT_PORT_SCHEMA,
    }


def subject_vm_objective_item_input_enabled(
    cfg: SubjectVMActivationConfig,
) -> bool:
    """Return whether the bounded neutral ObjectiveItem segment is graph-visible."""

    return cfg.input_port_schema in {
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_RESULT_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_ADDRESS_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_ANCESTRY_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_RELATION_CONTEXT_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
    }


def subject_vm_objective_item_feedback_input_enabled(
    cfg: SubjectVMActivationConfig,
) -> bool:
    """Return whether exact world-feedback context is graph-visible per item."""

    return cfg.input_port_schema in {
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
    }


def subject_vm_objective_item_target_address_input_enabled(
    cfg: SubjectVMActivationConfig,
) -> bool:
    """Return whether neutral ObjectiveItem-to-entity slot bindings are visible."""

    return (
        cfg.input_port_schema
        in {
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_ADDRESS_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_ANCESTRY_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_RELATION_CONTEXT_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
        }
    )


def subject_vm_objective_item_parent_address_input_enabled(
    cfg: SubjectVMActivationConfig,
) -> bool:
    """Return whether neutral ObjectiveItem-to-item parent slots are visible."""

    return cfg.input_port_schema in {
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_ANCESTRY_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_RELATION_CONTEXT_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
    }


def subject_vm_objective_item_candidate_context_input_enabled(
    cfg: SubjectVMActivationConfig,
) -> bool:
    """Return whether neutral Action/argument candidate context is visible."""

    return cfg.input_port_schema in {
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_RELATION_CONTEXT_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
    }


def subject_vm_objective_item_relation_context_input_enabled(
    cfg: SubjectVMActivationConfig,
) -> bool:
    """Return whether neutral ObjectiveItem-to-relation slot bindings are visible."""

    return cfg.input_port_schema in {
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_RELATION_CONTEXT_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
    }


def subject_vm_objective_item_source_recall_match_input_enabled(
    cfg: SubjectVMActivationConfig,
) -> bool:
    """Return whether activation-local ObjectiveItem-to-recall equality is visible."""

    return (
        cfg.input_port_schema
        == SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA
    )


def subject_vm_epistemic_ingress_enabled(
    cfg: SubjectVMActivationConfig | None,
) -> bool:
    """Treat pre-epistemic/duck activation configs as exact disabled."""
    ingress = getattr(cfg, "epistemic_ingress", None)
    return bool(getattr(ingress, "enabled", False))


def subject_vm_base_input_port_width(cfg: SubjectVMActivationConfig) -> int:
    """Return objective/structural width without optional epistemic evidence."""

    if not subject_vm_entity_relation_working_set_enabled(cfg):
        return SUBJECT_VM_BASE_INPUT_PORT_WIDTH
    entity_capacity = int(cfg.entity_reference_capacity)
    relation_capacity = int(cfg.relation_reference_capacity)
    relation_feature_width = 2 + 2 * entity_capacity
    objective_item_target_address_width = (
        entity_capacity
        if subject_vm_objective_item_target_address_input_enabled(cfg)
        else 0
    )
    objective_item_parent_address_width = (
        int(cfg.objective_item_capacity)
        if subject_vm_objective_item_parent_address_input_enabled(cfg)
        else 0
    )
    objective_item_candidate_context_width = (
        int(SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_FEATURE_WIDTH)
        if subject_vm_objective_item_candidate_context_input_enabled(cfg)
        else 0
    )
    objective_item_relation_context_width = (
        relation_capacity
        if subject_vm_objective_item_relation_context_input_enabled(cfg)
        else 0
    )
    objective_item_source_recall_match_width = (
        SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_POSITION_COUNT
        if subject_vm_objective_item_source_recall_match_input_enabled(cfg)
        else 0
    )
    return (
        SUBJECT_VM_BASE_INPUT_PORT_WIDTH
        + entity_capacity * SUBJECT_VM_ENTITY_REFERENCE_FEATURE_WIDTH
        + relation_capacity * relation_feature_width
        + (
            entity_capacity * SUBJECT_VM_CANDIDATE_RESULT_FEATURE_WIDTH
            if subject_vm_candidate_result_input_enabled(cfg)
            else 0
        )
        + (
            int(cfg.objective_item_capacity)
            * (
                SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH
                + (
                    SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_WIDTH
                    if subject_vm_objective_item_feedback_input_enabled(cfg)
                    else 0
                )
                + objective_item_target_address_width
                + objective_item_parent_address_width
                + objective_item_candidate_context_width
                + objective_item_relation_context_width
                + objective_item_source_recall_match_width
                )
            if subject_vm_objective_item_input_enabled(cfg)
            else 0
        )
    )


def subject_vm_input_port_width(cfg: SubjectVMActivationConfig) -> int:
    """Return total graph-visible width including feature-gated evidence suffixes."""
    return subject_vm_base_input_port_width(cfg) + (
        SUBJECT_VM_EPISTEMIC_INGRESS_WIDTH
        if subject_vm_epistemic_ingress_enabled(cfg)
        else 0
    )


def subject_vm_candidate_route_enabled(cfg: SubjectVMActivationConfig) -> bool:
    """Route is enabled only when both structural port groups are declared."""

    return (
        len(cfg.candidate_action_token_ports)
        == SUBJECT_VM_CANDIDATE_ROUTE_ACTION_PORT_COUNT
        and len(cfg.candidate_argument_token_ports) > 0
    )


@dataclass(frozen=True)
class SubjectVMTraceConfig:
    """Stage-3A compact internal-token and objective-event contract.

    The token is a continuous graph-produced readout.  It is not a
    cryptographic hash, a designer-defined concept, reward, valence, credit
    rule, or persistent node/edge execution path.
    """

    schema: str = SUBJECT_VM_TRACE_DISABLED_SCHEMA
    event_schema: str = SUBJECT_VM_TRACE_DISABLED_SCHEMA
    token_width: int = 0
    token_clip: float = 0.0
    capacity_per_subject: int = 0
    retention_ticks: int = 0


@dataclass(frozen=True)
class SubjectVMEligibilityConfig:
    """Stage-3B-1 short-lived local activity carrier.

    Eligibility is unsigned with respect to world outcomes: values retain the
    signed local activation/transmission selected by graph gates, but no event
    field is assigned positive or negative meaning and no parameter is updated.
    """

    schema: str = SUBJECT_VM_ELIGIBILITY_DISABLED_SCHEMA
    decay: float = 0.0
    clip: float = 0.0
    max_age_ticks: int = 0
    temporal_basis_schema: str = SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_SCALAR_SCHEMA
    temporal_mix_clip: float = 0.0
    policy_decision_schema: str = SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_DISABLED_SCHEMA
    canonical_decision_ancestry_carrier_schema: str = (
        SUBJECT_VM_CANONICAL_DECISION_ANCESTRY_CARRIER_DISABLED_SCHEMA
    )


@dataclass(frozen=True)
class SubjectVMAssociationFactReadPhysicalCostConfig:
    """Value-free physical debit for references beyond the primary history.

    The primary historical Objective-Fact read preserves the qualified top-1
    baseline.  Only distinct selected references after the primary are priced.
    Similarity, fact content, proposal sign, target identity and outcomes never
    enter the cost.
    """

    schema: str = SUBJECT_VM_ASSOCIATION_FACT_COST_DISABLED_SCHEMA
    enabled: bool = False
    extra_reference_base_cost_units: int = 0
    extra_reference_per_coordinate_cost_units: int = 0
    energy_per_cost_unit: float = 0.0


@dataclass(frozen=True)
class SubjectVMAssociationConfig:
    """Stage-3B-2 bounded delayed content-address candidate contract.

    One graph-produced token coordinate is a role-neutral request gate.  It is
    excluded from similarity.  Selection records only a historical event
    reference, delay and score; it cannot assign value or update parameters.
    """

    schema: str = SUBJECT_VM_ASSOCIATION_DISABLED_SCHEMA
    request_token_port: int = -1
    request_threshold: float = 0.0
    similarity_threshold: float = 0.0
    min_delay_ticks: int = 0
    max_delay_ticks: int = 0
    fact_read_physical_cost: SubjectVMAssociationFactReadPhysicalCostConfig = (
        SubjectVMAssociationFactReadPhysicalCostConfig()
    )


@dataclass(frozen=True)
class SubjectVMModulationConfig:
    """Stage-3B-3 compact, rejectable modulation-proposal contract.

    The graph supplies bounded token coordinates that project a current-versus-
    historical objective fact contrast into generic parameter-family proposal
    coordinates.  The proposal is audit-only in this stage: it never binds an
    exact node or edge and never writes eligibility or graph parameters.
    """

    schema: str = SUBJECT_VM_MODULATION_DISABLED_SCHEMA
    request_token_port: int = -1
    request_threshold: float = 0.0
    fact_weight_start_port: int = -1
    target_weight_start_port: int = -1
    proposal_clip: float = 0.0


@dataclass(frozen=True)
class SubjectVMTargetBindingConfig:
    """Stage-3C-1 exact target proposal binding without parameter writes.

    The fixed single-winner selector is an explicit bootstrap bias used to
    shorten graph-shaping search. It is not a universal attention claim.
    Candidates are captured after decay and before current-tick eligibility
    marks, preventing same-tick activity from selecting itself.
    """

    schema: str = SUBJECT_VM_TARGET_BINDING_DISABLED_SCHEMA
    min_abs_eligibility: float = 0.0


@dataclass(frozen=True)
class SubjectVMUpdateSafetyConfig:
    """Stage-3C-2 bounded candidate deltas without parameter writes.

    Bounds are generic numerical safety envelopes.  They do not define event
    value, reward, utility, or semantic parameter meaning.
    """

    schema: str = SUBJECT_VM_UPDATE_SAFETY_DISABLED_SCHEMA
    step_scale: float = 0.0
    min_abs_delta: float = 0.0
    family_delta_clip: tuple[float, ...] = ()
    event_l1_budget: float = 0.0
    parameter_lower_bounds: tuple[float, ...] = ()
    parameter_upper_bounds: tuple[float, ...] = ()


@dataclass(frozen=True)
class SubjectVMTransactionConfig:
    """Stage-3C-3 all-or-none shadow apply and rollback validation.

    Cost units are count-only instrumentation.  They are not debited from
    entity energy and do not authorize permanent graph writes.
    """

    schema: str = SUBJECT_VM_TRANSACTION_DISABLED_SCHEMA
    max_targets_per_event: int = 0
    base_cost_units: int = 0
    per_target_cost_units: int = 0


@dataclass(frozen=True)
class SubjectVMLiveWriteConfig:
    """Stage-3C-4 explicitly opted-in, rollback-window live-write experiment.

    This is a bounded engineering bootstrap, not a claim that the proposed
    update is causally correct. Cost values remain count-only instrumentation.
    """

    schema: str = SUBJECT_VM_LIVE_WRITE_DISABLED_SCHEMA
    enabled: bool = False
    ledger_capacity_per_subject: int = 0
    rollback_after_ticks: int = 0
    window_ticks: int = 0
    max_pending_transactions: int = 0
    max_applied_targets_per_window: int = 0
    max_abs_delta_per_window: float = 0.0
    commit_base_cost_units: int = 0
    commit_per_target_cost_units: int = 0
    rollback_base_cost_units: int = 0
    rollback_per_target_cost_units: int = 0

    @property
    def trace_capacity_required(self) -> int:
        return int(self.rollback_after_ticks) + 1


@dataclass(frozen=True)
class SubjectVMEvaluationConfig:
    """Stage-3C-5 objective evidence window without keep/revert decisions."""

    schema: str = SUBJECT_VM_EVALUATION_DISABLED_SCHEMA
    enabled: bool = False
    capacity_per_subject: int = 0
    observation_ticks: int = 0
    control_horizon_ticks: int = 0
    fact_clip: float = 0.0
    registration_cost_units: int = 0
    per_observation_cost_units: int = 0


@dataclass(frozen=True)
class SubjectVMRecallPhysicalCostConfig:
    """T13 conversion of declared recall cost units into physical energy.

    The conversion is value-free and component-selectable for ablation.  It
    never reads Objective-Fact, action success, observer scores or semantic
    labels.
    """

    schema: str = SUBJECT_VM_RECALL_PHYSICAL_COST_DISABLED_SCHEMA
    enabled: bool = False
    energy_per_cost_unit: float = 0.0
    include_structure_maintenance: bool = False
    include_search: bool = False
    include_read: bool = False
    include_ingress: bool = False


@dataclass(frozen=True)
class SubjectVMRecallStructureCostConfig:
    """T12 value-free, phenotype-sensitive recall structure cost contract.

    Costs are integer instrumentation only. They are not debited from energy,
    do not carry Objective-Fact/value semantics, and do not define fitness.
    """

    schema: str = SUBJECT_VM_RECALL_STRUCTURE_COST_DISABLED_SCHEMA
    enabled: bool = False
    active_path_base_cost_units: int = 0
    ingress_coordinate_cost_units: int = 0
    gate_quantum: float = 0.0
    gate_quantum_cost_units: int = 0
    routed_edge_base_cost_units: int = 0
    edge_gate_quantum: float = 0.0
    edge_gate_quantum_cost_units: int = 0
    bandwidth_quantum: float = 0.0
    bandwidth_quantum_cost_units: int = 0
    cross_region_edge_cost_units: int = 0
    neutralized_path_cost_units: int = 0
    neutralized_edge_cost_units: int = 0
    physical_coupling: SubjectVMRecallPhysicalCostConfig = SubjectVMRecallPhysicalCostConfig()


@dataclass(frozen=True)
class SubjectVMRecallStructureEvolutionConfig:
    """T9 bounded hereditary mutation of role-neutral recall structure.

    Mutation is applied only at Subject VM birth inheritance.  It consumes no
    simulation random stream: deterministic stable identities provide the
    mutation draws so enabling this substrate cannot shift unrelated RNG.
    Cost units are count-only instrumentation, not reward or fitness.
    """

    schema: str = SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_DISABLED_SCHEMA
    enabled: bool = False
    mutation_probability: float = 0.0
    port_mutation_probability: float = 0.0
    gate_mutation_probability: float = 0.0
    routing_mutation_probability: float = 0.0
    gate_mutation_std: float = 0.0
    gate_min: float = 0.0
    gate_max: float = 0.0
    birth_mutation_base_cost_units: int = 0
    birth_mutation_per_field_cost_units: int = 0
    maintenance_per_active_path_tick_cost_units: int = 0
    maintenance_per_routed_edge_tick_cost_units: int = 0
    phenotype_cost: SubjectVMRecallStructureCostConfig = SubjectVMRecallStructureCostConfig()


@dataclass(frozen=True)
class SubjectVMRecallRequestEmissionConfig:
    """Default-off graph-token emission at the Shared Recall boundary.

    The legacy schema uses one structural request-control coordinate.  The
    ordered-operation schema has no request threshold/control coordinate and
    treats the query coordinate set as the first consumer-specific projection
    of a graph-produced operation.  Neither schema gives a coordinate semantic
    goal/failure/value meaning or creates a second memory owner.
    """

    schema: str = SUBJECT_VM_RECALL_REQUEST_EMISSION_DISABLED_SCHEMA
    enabled: bool = False
    request_token_port: int = -1
    request_threshold: float = 0.0
    query_token_ports: tuple[int, ...] = ()


@dataclass(frozen=True)
class SubjectVMRecallRequestCarryConfig:
    """Default-off one-activation carry of an emitted Shared Recall request.

    This route only preserves an already-emitted request until the next owner-matched
    activation. It does not advance world time, suppress an Action, or execute a
    second activation. ``exclude_source_event`` prevents the just-committed emitting
    ThoughtEvent from winning its own carried query on the next activation.  The
    evidence-lifecycle schema additionally carries a bounded oldest-to-newest set
    of exact consumed event IDs; it remains an address filter, not a selector or
    semantic completion state.
    """

    schema: str = SUBJECT_VM_RECALL_REQUEST_CARRY_DISABLED_SCHEMA
    enabled: bool = False
    max_age_ticks: int = 0
    exclude_source_event: bool = False
    exclusion_history_capacity: int = 0
    exclusion_history_cost_units: int = 0


@dataclass(frozen=True)
class SubjectVMCognitiveMicrostepConfig:
    """Default-off bounded internal recall/graph cycle within one world tick."""

    schema: str = SUBJECT_VM_COGNITIVE_MICROSTEP_DISABLED_SCHEMA
    enabled: bool = False
    max_microsteps: int = 0
    exclude_previous_recalled_event: bool = False
    intermediate_thought_event_schema: str = SUBJECT_VM_INTERMEDIATE_THOUGHT_EVENT_DISABLED_SCHEMA
    persist_intermediate_thought_events: bool = False


@dataclass(frozen=True)
class SubjectVMThoughtEventRecallConfig:
    """T3 single-path read of one already-committed prior ThoughtEvent.

    The selector is deliberately minimal and deterministic: latest retained
    event from a strictly earlier tick.  ``content_mode`` includes two declared
    experimental controls, not cognitive roles.  Cost units are count-only
    instrumentation and are never interpreted as reward or confidence.
    """

    schema: str = SUBJECT_VM_THOUGHT_EVENT_RECALL_DISABLED_SCHEMA
    enabled: bool = False
    content_mode: str = "identity"
    min_age_ticks: int = 0
    max_ingress_paths: int = 0
    query_similarity_threshold: float = 0.0
    search_per_slot_cost_units: int = 0
    read_base_cost_units: int = 0
    read_per_coordinate_cost_units: int = 0
    ingress_per_path_cost_units: int = 0
    auto_ingest_selected_provenance: bool = False
    multi_evidence_max_results: int = 0
    request_emission: SubjectVMRecallRequestEmissionConfig = SubjectVMRecallRequestEmissionConfig()
    request_carry: SubjectVMRecallRequestCarryConfig = SubjectVMRecallRequestCarryConfig()
    cognitive_microstep: SubjectVMCognitiveMicrostepConfig = SubjectVMCognitiveMicrostepConfig()
    structure_evolution: SubjectVMRecallStructureEvolutionConfig = SubjectVMRecallStructureEvolutionConfig()


def subject_vm_recall_input_width(
    *, token_width: int, recall: SubjectVMThoughtEventRecallConfig
) -> int:
    """Return graph-visible recall width without changing legacy schemas.

    The multi-evidence route exposes K independent token blocks.  All other
    schemas keep the historical single ``token_width`` input.  This helper is
    intentionally purely structural; it carries no ranking or value meaning.
    """

    width = int(token_width)
    if width < 0:
        raise ValueError("subject_vm recall token width must be non-negative")
    k = int(recall.multi_evidence_max_results)
    if recall.schema == SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA and k > 0:
        return width * k
    return width


@dataclass(frozen=True)
class SubjectVMThoughtEventConfig:
    """Bounded immutable ThoughtEvent arena with optional T3 forward recall.

    Cost units are count-only instrumentation.  They are not debited from
    energy and do not define value, importance, confidence, or retention
    utility.
    """

    schema: str = SUBJECT_VM_THOUGHT_EVENT_DISABLED_SCHEMA
    enabled: bool = False
    capacity_per_subject: int = 0
    max_parent_count: int = 0
    retention_ticks: int = 0
    emission_base_cost_units: int = 0
    emission_per_coordinate_cost_units: int = 0
    parent_link_cost_units: int = 0
    retention_per_event_tick_cost_units: int = 0
    recall: SubjectVMThoughtEventRecallConfig = SubjectVMThoughtEventRecallConfig()




@dataclass(frozen=True)
class SubjectVMFeedbackIngressEvolutionConfig:
    """FB-I2 bounded hereditary mutation of role-neutral feedback paths."""

    schema: str = SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_DISABLED_SCHEMA
    enabled: bool = False
    mutation_probability: float = 0.0
    port_mutation_probability: float = 0.0
    gate_mutation_probability: float = 0.0
    gate_mutation_std: float = 0.0
    gate_min: float = 0.0
    gate_max: float = 0.0


@dataclass(frozen=True)
class SubjectVMFeedbackIngressPhysicalCostConfig:
    """Content-independent physical debit for configured active feedback paths."""

    schema: str = SUBJECT_VM_FEEDBACK_INGRESS_PHYSICAL_COST_DISABLED_SCHEMA
    enabled: bool = False
    active_path_cost_units: int = 0
    energy_per_cost_unit: float = 0.0


@dataclass(frozen=True)
class SubjectVMFeedbackIngressConfig:
    """Role-neutral one-step action/consequence feedback ingress.

    The ingress exposes the immediately preceding settled Action one-hot plus
    its continuous Objective-Fact coordinates. When ``interaction_event_slots``
    is enabled it also appends every low-semantic interaction carrier delivered
    by the ordinary bounded reception owner on the current activation tick.
    Event/relation identity, attribution labels and value are never projected.
    FB-I2 optionally exposes bounded hereditary port/gate mutation and a
    content-independent active-path physical cost; both remain disabled by
    default and do not inspect feedback content or outcomes.
    """

    schema: str = SUBJECT_VM_FEEDBACK_INGRESS_DISABLED_SCHEMA
    enabled: bool = False
    fact_clip: float = 0.0
    max_ingress_paths: int = 0
    interaction_event_slots: int = 0
    interaction_event_routing_schema: str = SUBJECT_VM_INTERACTION_EVENT_ROUTING_POSITIONAL_SCHEMA
    knowledge_response_schema: str = SUBJECT_VM_KNOWLEDGE_RESPONSE_INGRESS_DISABLED_SCHEMA
    knowledge_response_slots: int = 0
    knowledge_outcome_clip: float = 0.0
    prediction_error_schema: str = SUBJECT_VM_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA
    prediction_error_clip: float = 0.0
    recalled_prediction_error_schema: str = SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA
    recalled_prediction_error_clip: float = 0.0
    candidate_residual_schema: str = SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_DISABLED_SCHEMA
    candidate_residual_clip: float = 0.0
    evolution: SubjectVMFeedbackIngressEvolutionConfig = SubjectVMFeedbackIngressEvolutionConfig()
    physical_cost: SubjectVMFeedbackIngressPhysicalCostConfig = SubjectVMFeedbackIngressPhysicalCostConfig()

def subject_vm_prediction_error_feedback_start(cfg: SubjectVMFeedbackIngressConfig) -> int:
    """Return the first graph-visible coordinate reserved for prediction error."""
    return (
        int(SUBJECT_VM_FEEDBACK_EVENT_WIDTH)
        + int(cfg.interaction_event_slots) * int(SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH)
        + int(cfg.knowledge_response_slots) * int(SUBJECT_VM_KNOWLEDGE_RESPONSE_CARRIER_WIDTH)
    )


def subject_vm_prediction_error_ingress_enabled(cfg: SubjectVMFeedbackIngressConfig) -> bool:
    return cfg.prediction_error_schema == SUBJECT_VM_PREDICTION_ERROR_INGRESS_SCHEMA


def subject_vm_recalled_prediction_error_feedback_start(cfg: SubjectVMFeedbackIngressConfig) -> int:
    """Return first coordinate reserved for Shared-Recall historical prediction error."""
    width = subject_vm_prediction_error_feedback_start(cfg)
    if subject_vm_prediction_error_ingress_enabled(cfg):
        width += int(SUBJECT_VM_MODULATION_FACT_WIDTH)
    return width


def subject_vm_recalled_prediction_error_ingress_enabled(cfg: SubjectVMFeedbackIngressConfig) -> bool:
    return (
        cfg.recalled_prediction_error_schema
        == SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_SCHEMA
    )


def subject_vm_candidate_residual_feedback_start(cfg: SubjectVMFeedbackIngressConfig) -> int:
    """Return first coordinate reserved for pre-mask candidate residual facts."""
    width = subject_vm_recalled_prediction_error_feedback_start(cfg)
    if subject_vm_recalled_prediction_error_ingress_enabled(cfg):
        width += int(SUBJECT_VM_MODULATION_FACT_WIDTH)
    return width


def subject_vm_candidate_residual_ingress_enabled(cfg: SubjectVMFeedbackIngressConfig) -> bool:
    return cfg.candidate_residual_schema in {
        SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
        SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_V2_SCHEMA,
    }


def subject_vm_candidate_residual_identity_ingress_enabled(
    cfg: SubjectVMFeedbackIngressConfig,
) -> bool:
    """G3R: v2 appends the staged candidate's own action identity one-hot."""

    return (
        cfg.candidate_residual_schema == SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_V2_SCHEMA
    )


def subject_vm_candidate_residual_segment_width(cfg: SubjectVMFeedbackIngressConfig) -> int:
    """Return the graph-visible candidate-residual segment width (0 when off)."""

    if not subject_vm_candidate_residual_ingress_enabled(cfg):
        return 0
    if subject_vm_candidate_residual_identity_ingress_enabled(cfg):
        return int(SUBJECT_VM_CANDIDATE_RESIDUAL_FACT_WIDTH) + int(
            SUBJECT_VM_FEEDBACK_ACTION_WIDTH
        )
    return int(SUBJECT_VM_CANDIDATE_RESIDUAL_FACT_WIDTH)


def subject_vm_feedback_event_width(cfg: SubjectVMFeedbackIngressConfig) -> int:
    """Return the graph-visible feedback width without selecting any event."""
    width = subject_vm_recalled_prediction_error_feedback_start(cfg)
    if subject_vm_recalled_prediction_error_ingress_enabled(cfg):
        width += int(SUBJECT_VM_MODULATION_FACT_WIDTH)
    width += subject_vm_candidate_residual_segment_width(cfg)
    return width


@dataclass(frozen=True)
class SubjectVMFeedbackPlasticityEvolutionConfig:
    """Bounded hereditary mutation of local plasticity participation.

    The mutation touches only generic local eligibility flags/gates.  It does
    not inspect feedback content, action identity, attribution labels or world
    outcomes, and consumes no simulation RNG stream.
    """

    schema: str = SUBJECT_VM_FEEDBACK_PLASTICITY_EVOLUTION_DISABLED_SCHEMA
    enabled: bool = False
    mutation_probability: float = 0.0
    node_eligibility_probability: float = 0.0
    edge_eligibility_probability: float = 0.0
    disable_probability: float = 0.0
    gate_mutation_std: float = 0.0
    gate_min: float = 0.0
    gate_max: float = 0.0


@dataclass(frozen=True)
class SubjectVMFeedbackPlasticityPhysicalCostConfig:
    """Operation-count physical debit for selector-free lifetime plasticity.

    Cost depends only on whether a distributed update operation was executed and
    how many local eligibility carriers changed parameters.  Feedback content,
    update sign, action identity and world outcomes never alter the unit price.
    """

    schema: str = SUBJECT_VM_FEEDBACK_PLASTICITY_PHYSICAL_COST_DISABLED_SCHEMA
    enabled: bool = False
    update_base_cost_units: int = 0
    per_updated_target_cost_units: int = 0
    energy_per_cost_unit: float = 0.0


@dataclass(frozen=True)
class SubjectVMFeedbackPlasticityConfig:
    """Selector-free three-factor lifetime plasticity.

    A current feedback-bearing graph activation produces one role-neutral
    endogenous modulation scalar from the mean expressed graph state.  That
    scalar acts in parallel on every *prior* local eligibility carrier. The
    versioned modulation readout may use the historical mean of all expressed
    state or an opt-in current Objective-Fact-causal graph subgraph. The
    contract contains no historical-event selector, target winner, reward,
    Objective-Fact preference or action-value table. All bounds are numerical
    safety envelopes and the feature is disabled by default.
    """

    schema: str = SUBJECT_VM_FEEDBACK_PLASTICITY_DISABLED_SCHEMA
    enabled: bool = False
    modulation_clip: float = 0.0
    modulation_readout_schema: str = SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA
    step_scale: float = 0.0
    node_bias_delta_clip: float = 0.0
    edge_forward_gate_delta_clip: float = 0.0
    node_bias_bound: float = 0.0
    edge_forward_gate_bound: float = 0.0
    max_l1_delta_per_tick: float = 0.0
    eligibility_source_schema: str = SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_LOCAL_SCHEMA
    emission_carrier_consumption_enabled: bool = False
    emission_credit_binding_enabled: bool = False
    emission_carrier_lifecycle_schema: str = SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_DISABLED_SCHEMA
    evolution: SubjectVMFeedbackPlasticityEvolutionConfig = SubjectVMFeedbackPlasticityEvolutionConfig()
    physical_cost: SubjectVMFeedbackPlasticityPhysicalCostConfig = SubjectVMFeedbackPlasticityPhysicalCostConfig()


@dataclass(frozen=True)
class SubjectVMInteractionEventReceptionConfig:
    """Bounded low-semantic interaction-event reception without graph consumption."""

    schema: str = SUBJECT_VM_INTERACTION_EVENT_RECEPTION_DISABLED_SCHEMA
    enabled: bool = False
    capacity_per_subject: int = 0
    retention_ticks: int = 0
    carrier_schema: str = SUBJECT_VM_INTERACTION_EVENT_RECEPTION_LEGACY_CARRIER_SCHEMA


@dataclass(frozen=True)
class SubjectVMSignalProjectionEvolutionConfig:
    """Heritable role-neutral carrier-port mutation contract."""

    schema: str = SUBJECT_VM_SIGNAL_PROJECTION_EVOLUTION_DISABLED_SCHEMA
    enabled: bool = False
    mutation_probability: float = 0.0
    port_mutation_probability: float = 0.0
    gate_mutation_probability: float = 0.0
    gate_mutation_std: float = 0.0
    gate_min: float = 0.0
    gate_max: float = 0.0


@dataclass(frozen=True)
class SubjectVMSignalProjectionPhysicalCostConfig:
    """Content-independent physical debit for active carrier projection paths."""

    schema: str = SUBJECT_VM_SIGNAL_PROJECTION_PHYSICAL_COST_DISABLED_SCHEMA
    enabled: bool = False
    active_path_cost_units: int = 0
    energy_per_cost_unit: float = 0.0


@dataclass(frozen=True)
class SubjectVMSignalProjectionConfig:
    """Bounded graph-node readout into the three role-neutral signal carriers."""

    schema: str = SUBJECT_VM_SIGNAL_PROJECTION_DISABLED_SCHEMA
    enabled: bool = False
    carrier_width: int = 0
    output_clip: float = 0.0
    max_active_paths: int = 0
    evolution: SubjectVMSignalProjectionEvolutionConfig = SubjectVMSignalProjectionEvolutionConfig()
    physical_cost: SubjectVMSignalProjectionPhysicalCostConfig = SubjectVMSignalProjectionPhysicalCostConfig()


@dataclass(frozen=True)
class SubjectVMEpistemicReadbackEvolutionConfig:
    """Heritable whole-node mutation contract for dedicated memory-query readout."""

    schema: str = SUBJECT_VM_EPISTEMIC_READBACK_EVOLUTION_DISABLED_SCHEMA
    enabled: bool = False
    mutation_probability: float = 0.0
    port_mutation_probability: float = 0.0
    query_gate_mutation_probability: float = 0.0
    request_gate_mutation_probability: float = 0.0
    gate_mutation_std: float = 0.0
    gate_min: float = 0.0
    gate_max: float = 0.0


@dataclass(frozen=True)
class SubjectVMEpistemicReadbackPhysicalCostConfig:
    """Content-neutral physical cost for query projection and reservoir access."""

    schema: str = SUBJECT_VM_EPISTEMIC_READBACK_PHYSICAL_COST_DISABLED_SCHEMA
    enabled: bool = False
    projection_path_cost_units: int = 0
    search_copy_cost_units: int = 0
    read_base_cost_units: int = 0
    read_per_coordinate_cost_units: int = 0
    ingress_cost_units: int = 0
    energy_per_cost_unit: float = 0.0


@dataclass(frozen=True)
class SubjectVMEpistemicReadbackConfig:
    """Dedicated same-graph query/readback contract over 24D epistemic packets."""

    schema: str = SUBJECT_VM_EPISTEMIC_READBACK_DISABLED_SCHEMA
    enabled: bool = False
    query_width: int = 0
    query_clip: float = 0.0
    request_threshold: float = 0.0
    similarity_threshold: float = 0.0
    max_query_paths: int = 0
    max_request_paths: int = 0
    evolution: SubjectVMEpistemicReadbackEvolutionConfig = SubjectVMEpistemicReadbackEvolutionConfig()
    physical_cost: SubjectVMEpistemicReadbackPhysicalCostConfig = SubjectVMEpistemicReadbackPhysicalCostConfig()


@dataclass(frozen=True)
class SubjectVMSignalTargetProjectionEvolutionConfig:
    """Heritable role-neutral candidate-slot projection mutation contract."""

    schema: str = SUBJECT_VM_SIGNAL_TARGET_PROJECTION_EVOLUTION_DISABLED_SCHEMA
    enabled: bool = False
    mutation_probability: float = 0.0
    port_mutation_probability: float = 0.0
    gate_mutation_probability: float = 0.0
    gate_mutation_std: float = 0.0
    gate_min: float = 0.0
    gate_max: float = 0.0


@dataclass(frozen=True)
class SubjectVMSignalTargetProjectionPhysicalCostConfig:
    """Content-independent physical debit for active target projection paths."""

    schema: str = SUBJECT_VM_SIGNAL_TARGET_PROJECTION_PHYSICAL_COST_DISABLED_SCHEMA
    enabled: bool = False
    active_path_cost_units: int = 0
    energy_per_cost_unit: float = 0.0


@dataclass(frozen=True)
class SubjectVMSignalTargetProjectionConfig:
    """Bounded graph-node readout into role-neutral sampled-partner slots."""

    schema: str = SUBJECT_VM_SIGNAL_TARGET_PROJECTION_DISABLED_SCHEMA
    enabled: bool = False
    target_width: int = 0
    score_clip: float = 0.0
    max_active_paths: int = 0
    evolution: SubjectVMSignalTargetProjectionEvolutionConfig = SubjectVMSignalTargetProjectionEvolutionConfig()
    physical_cost: SubjectVMSignalTargetProjectionPhysicalCostConfig = SubjectVMSignalTargetProjectionPhysicalCostConfig()


@dataclass(frozen=True)
class SubjectVMStructuredOperationFieldReadoutConfig:
    """Default-off typed final-actuator field readout owned by SubjectGraph nodes."""

    schema: str = SUBJECT_VM_STRUCTURED_OPERATION_FIELD_READOUT_DISABLED_SCHEMA
    enabled: bool = False
    scalar_clip: float = 0.0


@dataclass(frozen=True)
class SubjectVMPredictionConfig:
    """P1/G0 value-free fixed-topology Objective-Fact prediction contract."""

    schema: str = SUBJECT_VM_PREDICTION_DISABLED_SCHEMA
    enabled: bool = False
    max_active_paths: int = 0
    prediction_clip: float = 0.0
    error_clip: float = 0.0
    learning_rate: float = 0.0
    learned_delta_clip: float = 0.0
    write_enabled: bool = False
    edge_write_enabled: bool = False
    edge_learning_rate: float = 0.0
    edge_learned_delta_clip: float = 0.0
    max_edge_write_paths: int = 0
    action_conditioning_enabled: bool = False
    candidate_projection_enabled: bool = False
    action_conditioned_shared_write_enabled: bool = False
    action_binding_write_enabled: bool = False


@dataclass(frozen=True)
class SubjectVMTopologyPhysicalCostConfig:
    """Content-independent maintenance debit for expressed graph structure."""

    schema: str = SUBJECT_VM_TOPOLOGY_PHYSICAL_COST_DISABLED_SCHEMA
    enabled: bool = False
    active_node_cost_units: int = 0
    active_edge_cost_units: int = 0
    energy_per_cost_unit: float = 0.0


@dataclass(frozen=True)
class SubjectVMTopologyEvolutionConfig:
    """SG-06A role-neutral bounded birth evolution of generic graph structure.

    Specialized recall/feedback/signal/target ports keep their existing owners.
    This contract mutates generic node expression/operator/phase/period, base
    bias, input/output, cognition-token trace projection, retained-state coefficient,
    graph-owned modulation-readout weight, and ordinary edge expression/routing/parameters.
    """

    schema: str = SUBJECT_VM_TOPOLOGY_EVOLUTION_DISABLED_SCHEMA
    enabled: bool = False
    mutation_probability: float = 0.0
    node_expression_probability: float = 0.0
    node_operator_probability: float = 0.0
    node_phase_probability: float = 0.0
    node_period_probability: float = 0.0
    node_bias_probability: float = 0.0
    bias_mutation_std: float = 0.0
    bias_min: float = 0.0
    bias_max: float = 0.0
    node_input_probability: float = 0.0
    node_input_address_mutation_schema: str = SUBJECT_VM_INPUT_ADDRESS_MUTATION_LEGACY_FLAT_SCHEMA
    node_input_disable_probability: float = 0.0
    node_input_presence_probability: float = 0.0
    node_trace_probability: float = 0.0
    node_output_probability: float = 0.0
    node_modulation_probability: float = 0.0
    node_structured_operation_field_readout_probability: float = 0.0
    node_retention_probability: float = 0.0
    retention_mutation_std: float = 0.0
    retention_min: float = 0.0
    retention_max: float = 0.0
    edge_expression_probability: float = 0.0
    edge_routing_probability: float = 0.0
    edge_parameter_probability: float = 0.0
    gate_mutation_std: float = 0.0
    gate_min: float = 0.0
    gate_max: float = 0.0
    bandwidth_mutation_std: float = 0.0
    bandwidth_min: float = 0.0
    bandwidth_max: float = 0.0
    max_activation_phase: int = 0
    max_activation_period: int = 0
    max_expressed_nodes: int = 0
    max_expressed_edges: int = 0
    birth_mutation_base_cost_units: int = 0
    birth_mutation_per_field_cost_units: int = 0
    physical_cost: SubjectVMTopologyPhysicalCostConfig = SubjectVMTopologyPhysicalCostConfig()


@dataclass(frozen=True)
class SubjectVMNodeLocalMutationLinkageConfig:
    """Role-neutral birth-time linkage for node-local mutation host identity.

    The linkage coordinates only the node index chosen by otherwise independent
    mutation owners. It never enables a mutation field or changes its proposal
    stream, value, port, gate, or semantic interpretation.
    """

    schema: str = SUBJECT_VM_NODE_LOCAL_MUTATION_LINKAGE_DISABLED_SCHEMA
    enabled: bool = False


@dataclass(frozen=True)
class SubjectVMGenomeOrganizationMutationConfig:
    """One role-neutral birth relation-mutation gate."""

    enabled: bool = False
    mutation_probability: float = 0.0


@dataclass(frozen=True)
class SubjectVMGenomeOrganizationPlaneConfig:
    """Independent C1/O1 enable plane with optional birth mutation."""

    enabled: bool = False
    mutation: SubjectVMGenomeOrganizationMutationConfig = SubjectVMGenomeOrganizationMutationConfig()


@dataclass(frozen=True)
class SubjectVMGenomeOrganizationConfig:
    """Default-off genotype-sidecar organization for stable SubjectVM loci."""

    schema: str = SUBJECT_VM_GENOME_ORGANIZATION_DISABLED_SCHEMA
    enabled: bool = False
    linkage: SubjectVMGenomeOrganizationPlaneConfig = SubjectVMGenomeOrganizationPlaneConfig()
    ownership: SubjectVMGenomeOrganizationPlaneConfig = SubjectVMGenomeOrganizationPlaneConfig()


@dataclass(frozen=True)
class SubjectVMFounderInitializationConfig:
    """Default-off t=0 initialization of existing heritable structural alleles."""

    schema: str = SUBJECT_VM_FOUNDER_INITIALIZATION_DISABLED_SCHEMA
    enabled: bool = False


@dataclass(frozen=True)
class SubjectVMConfig:
    """Disabled-by-default partitioned graph capacity contract."""

    enabled: bool = False
    schema: str = SUBJECT_VM_DISABLED_SCHEMA
    node_state_width: int = 0
    inherit_structure_on_birth: bool = True
    regions: tuple[SubjectVMRegionConfig, ...] = ()
    activation: SubjectVMActivationConfig = SubjectVMActivationConfig()
    trace: SubjectVMTraceConfig = SubjectVMTraceConfig()
    eligibility: SubjectVMEligibilityConfig = SubjectVMEligibilityConfig()
    association: SubjectVMAssociationConfig = SubjectVMAssociationConfig()
    modulation: SubjectVMModulationConfig = SubjectVMModulationConfig()
    target_binding: SubjectVMTargetBindingConfig = SubjectVMTargetBindingConfig()
    update_safety: SubjectVMUpdateSafetyConfig = SubjectVMUpdateSafetyConfig()
    transaction: SubjectVMTransactionConfig = SubjectVMTransactionConfig()
    live_write: SubjectVMLiveWriteConfig = SubjectVMLiveWriteConfig()
    evaluation: SubjectVMEvaluationConfig = SubjectVMEvaluationConfig()
    thought_event: SubjectVMThoughtEventConfig = SubjectVMThoughtEventConfig()
    founder_initialization: SubjectVMFounderInitializationConfig = SubjectVMFounderInitializationConfig()
    topology_evolution: SubjectVMTopologyEvolutionConfig = SubjectVMTopologyEvolutionConfig()
    node_local_mutation_linkage: SubjectVMNodeLocalMutationLinkageConfig = SubjectVMNodeLocalMutationLinkageConfig()
    genome_organization: SubjectVMGenomeOrganizationConfig = SubjectVMGenomeOrganizationConfig()
    feedback_ingress: SubjectVMFeedbackIngressConfig = SubjectVMFeedbackIngressConfig()
    feedback_plasticity: SubjectVMFeedbackPlasticityConfig = SubjectVMFeedbackPlasticityConfig()
    interaction_event_reception: SubjectVMInteractionEventReceptionConfig = SubjectVMInteractionEventReceptionConfig()
    signal_projection: SubjectVMSignalProjectionConfig = SubjectVMSignalProjectionConfig()
    epistemic_readback: SubjectVMEpistemicReadbackConfig = SubjectVMEpistemicReadbackConfig()
    signal_target_projection: SubjectVMSignalTargetProjectionConfig = SubjectVMSignalTargetProjectionConfig()
    structured_operation_field_readout: SubjectVMStructuredOperationFieldReadoutConfig = SubjectVMStructuredOperationFieldReadoutConfig()
    prediction: SubjectVMPredictionConfig = SubjectVMPredictionConfig()

    @property
    def total_node_capacity(self) -> int:
        return sum(int(region.node_capacity) for region in self.regions)

    @property
    def total_edge_capacity(self) -> int:
        return sum(int(region.edge_capacity) for region in self.regions)

    @property
    def activation_enabled(self) -> bool:
        return self.schema in {
            SUBJECT_VM_STAGE2_SCHEMA,
            SUBJECT_VM_STAGE3_SCHEMA,
            SUBJECT_VM_STAGE3B_SCHEMA,
            SUBJECT_VM_STAGE3B2_SCHEMA,
            SUBJECT_VM_STAGE3B3_SCHEMA,
            SUBJECT_VM_STAGE3C1_SCHEMA,
            SUBJECT_VM_STAGE3C2_SCHEMA,
            SUBJECT_VM_STAGE3C3_SCHEMA,
            SUBJECT_VM_STAGE3C4_SCHEMA,
            SUBJECT_VM_STAGE3C5_SCHEMA,
        }

    @property
    def entity_relation_working_set_enabled(self) -> bool:
        return subject_vm_entity_relation_working_set_enabled(self.activation)

    @property
    def trace_enabled(self) -> bool:
        return self.schema in {
            SUBJECT_VM_STAGE3_SCHEMA,
            SUBJECT_VM_STAGE3B_SCHEMA,
            SUBJECT_VM_STAGE3B2_SCHEMA,
            SUBJECT_VM_STAGE3B3_SCHEMA,
            SUBJECT_VM_STAGE3C1_SCHEMA,
            SUBJECT_VM_STAGE3C2_SCHEMA,
            SUBJECT_VM_STAGE3C3_SCHEMA,
            SUBJECT_VM_STAGE3C4_SCHEMA,
            SUBJECT_VM_STAGE3C5_SCHEMA,
        }

    @property
    def eligibility_enabled(self) -> bool:
        return self.schema in {
            SUBJECT_VM_STAGE3B_SCHEMA,
            SUBJECT_VM_STAGE3B2_SCHEMA,
            SUBJECT_VM_STAGE3B3_SCHEMA,
            SUBJECT_VM_STAGE3C1_SCHEMA,
            SUBJECT_VM_STAGE3C2_SCHEMA,
            SUBJECT_VM_STAGE3C3_SCHEMA,
            SUBJECT_VM_STAGE3C4_SCHEMA,
            SUBJECT_VM_STAGE3C5_SCHEMA,
        }

    @property
    def canonical_decision_ancestry_carrier_enabled(self) -> bool:
        return bool(
            self.eligibility_enabled
            and self.eligibility.canonical_decision_ancestry_carrier_schema
            == SUBJECT_VM_CANONICAL_DECISION_ANCESTRY_CARRIER_SCHEMA
        )

    @property
    def association_enabled(self) -> bool:
        return self.schema in {
            SUBJECT_VM_STAGE3B2_SCHEMA,
            SUBJECT_VM_STAGE3B3_SCHEMA,
            SUBJECT_VM_STAGE3C1_SCHEMA,
            SUBJECT_VM_STAGE3C2_SCHEMA,
            SUBJECT_VM_STAGE3C3_SCHEMA,
            SUBJECT_VM_STAGE3C4_SCHEMA,
            SUBJECT_VM_STAGE3C5_SCHEMA,
        }

    @property
    def modulation_enabled(self) -> bool:
        return self.schema in {
            SUBJECT_VM_STAGE3B3_SCHEMA,
            SUBJECT_VM_STAGE3C1_SCHEMA,
            SUBJECT_VM_STAGE3C2_SCHEMA,
            SUBJECT_VM_STAGE3C3_SCHEMA,
            SUBJECT_VM_STAGE3C4_SCHEMA,
            SUBJECT_VM_STAGE3C5_SCHEMA,
        }

    @property
    def target_binding_enabled(self) -> bool:
        return self.schema in {
            SUBJECT_VM_STAGE3C1_SCHEMA,
            SUBJECT_VM_STAGE3C2_SCHEMA,
            SUBJECT_VM_STAGE3C3_SCHEMA,
            SUBJECT_VM_STAGE3C4_SCHEMA,
            SUBJECT_VM_STAGE3C5_SCHEMA,
        }

    @property
    def update_safety_enabled(self) -> bool:
        return self.schema in {SUBJECT_VM_STAGE3C2_SCHEMA, SUBJECT_VM_STAGE3C3_SCHEMA, SUBJECT_VM_STAGE3C4_SCHEMA, SUBJECT_VM_STAGE3C5_SCHEMA}

    @property
    def transaction_enabled(self) -> bool:
        return self.schema in {SUBJECT_VM_STAGE3C3_SCHEMA, SUBJECT_VM_STAGE3C4_SCHEMA, SUBJECT_VM_STAGE3C5_SCHEMA}

    @property
    def live_write_configured(self) -> bool:
        return self.schema in {SUBJECT_VM_STAGE3C4_SCHEMA, SUBJECT_VM_STAGE3C5_SCHEMA}

    @property
    def live_write_enabled(self) -> bool:
        return self.live_write_configured and bool(self.live_write.enabled)

    @property
    def evaluation_enabled(self) -> bool:
        return self.schema == SUBJECT_VM_STAGE3C5_SCHEMA and bool(self.evaluation.enabled)

    @property
    def thought_event_enabled(self) -> bool:
        return bool(self.thought_event.enabled)

    @property
    def thought_event_recall_enabled(self) -> bool:
        return self.thought_event_enabled and bool(self.thought_event.recall.enabled)

    @property
    def signal_projection_enabled(self) -> bool:
        return bool(self.signal_projection.enabled)

    @property
    def epistemic_readback_enabled(self) -> bool:
        return bool(self.epistemic_readback.enabled)

    @property
    def signal_target_projection_enabled(self) -> bool:
        return bool(self.signal_target_projection.enabled)

    @property
    def prediction_enabled(self) -> bool:
        return bool(self.prediction.enabled)


def _scan_forbidden_keys(value: Any, path: str = "subject_vm") -> None:
    if isinstance(value, Mapping):
        for key, child in value.items():
            normalized = str(key).strip().lower()
            if normalized in FORBIDDEN_COGNITIVE_FIELDS:
                raise ValueError(
                    f"{path}.{key} is forbidden concrete cognition in Subject VM config"
                )
            _scan_forbidden_keys(child, f"{path}.{key}")
    elif isinstance(value, (list, tuple)):
        for index, child in enumerate(value):
            _scan_forbidden_keys(child, f"{path}[{index}]")


def _load_epistemic_ingress_config(raw: Any) -> SubjectVMEpistemicIngressConfig:
    if raw is None:
        return SubjectVMEpistemicIngressConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.activation.epistemic_ingress must be an object")
    unknown = sorted(set(raw) - {"schema", "enabled"})
    if unknown:
        raise ValueError(f"unknown subject_vm.activation.epistemic_ingress fields: {unknown}")
    return SubjectVMEpistemicIngressConfig(
        schema=str(raw.get("schema", SUBJECT_VM_EPISTEMIC_INGRESS_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
    )


def _load_activation_config(raw: Any) -> SubjectVMActivationConfig:
    if raw is None:
        return SubjectVMActivationConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.activation must be an object")
    allowed = {
        "schema",
        "input_port_schema",
        "output_port_schema",
        "activation_clip",
        "output_clip",
        "epistemic_ingress",
        "entity_reference_capacity",
        "relation_reference_capacity",
        "reference_retention_ticks",
        "objective_item_capacity",
        "entity_reference_token_ports",
        "relation_reference_token_ports",
        "objective_item_reference_token_ports",
        "candidate_action_token_ports",
        "candidate_argument_token_ports",
        "pre_mask_candidate_evaluation_enabled",
        "emission_credit_capture_enabled",
        "trajectory_recording_enabled",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.activation fields: {unknown}")
    return SubjectVMActivationConfig(
        schema=str(raw.get("schema", SUBJECT_VM_ACTIVATION_DISABLED_SCHEMA)),
        input_port_schema=str(
            raw.get("input_port_schema", SUBJECT_VM_ACTIVATION_DISABLED_SCHEMA)
        ),
        output_port_schema=str(
            raw.get("output_port_schema", SUBJECT_VM_ACTIVATION_DISABLED_SCHEMA)
        ),
        activation_clip=float(raw.get("activation_clip", 0.0)),
        output_clip=float(raw.get("output_clip", 0.0)),
        epistemic_ingress=_load_epistemic_ingress_config(raw.get("epistemic_ingress")),
        entity_reference_capacity=int(raw.get("entity_reference_capacity", 0)),
        relation_reference_capacity=int(raw.get("relation_reference_capacity", 0)),
        reference_retention_ticks=int(raw.get("reference_retention_ticks", 0)),
        objective_item_capacity=int(raw.get("objective_item_capacity", 0)),
        entity_reference_token_ports=tuple(
            int(value) for value in raw.get("entity_reference_token_ports", ())
        ),
        relation_reference_token_ports=tuple(
            int(value) for value in raw.get("relation_reference_token_ports", ())
        ),
        objective_item_reference_token_ports=tuple(
            int(value) for value in raw.get("objective_item_reference_token_ports", ())
        ),
        candidate_action_token_ports=tuple(
            int(value) for value in raw.get("candidate_action_token_ports", ())
        ),
        candidate_argument_token_ports=tuple(
            int(value) for value in raw.get("candidate_argument_token_ports", ())
        ),
        pre_mask_candidate_evaluation_enabled=bool(
            raw.get("pre_mask_candidate_evaluation_enabled", False)
        ),
        emission_credit_capture_enabled=bool(
            raw.get("emission_credit_capture_enabled", False)
        ),
        trajectory_recording_enabled=bool(raw.get("trajectory_recording_enabled", False)),
    )


def _load_trace_config(raw: Any) -> SubjectVMTraceConfig:
    if raw is None:
        return SubjectVMTraceConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.trace must be an object")
    allowed = {
        "schema",
        "event_schema",
        "token_width",
        "token_clip",
        "capacity_per_subject",
        "retention_ticks",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.trace fields: {unknown}")
    return SubjectVMTraceConfig(
        schema=str(raw.get("schema", SUBJECT_VM_TRACE_DISABLED_SCHEMA)),
        event_schema=str(raw.get("event_schema", SUBJECT_VM_TRACE_DISABLED_SCHEMA)),
        token_width=int(raw.get("token_width", 0)),
        token_clip=float(raw.get("token_clip", 0.0)),
        capacity_per_subject=int(raw.get("capacity_per_subject", 0)),
        retention_ticks=int(raw.get("retention_ticks", 0)),
    )


def _load_eligibility_config(raw: Any) -> SubjectVMEligibilityConfig:
    if raw is None:
        return SubjectVMEligibilityConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.eligibility must be an object")
    allowed = {
        "schema", "decay", "clip", "max_age_ticks", "temporal_basis_schema",
        "temporal_mix_clip", "policy_decision_schema",
        "canonical_decision_ancestry_carrier_schema",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.eligibility fields: {unknown}")
    return SubjectVMEligibilityConfig(
        schema=str(raw.get("schema", SUBJECT_VM_ELIGIBILITY_DISABLED_SCHEMA)),
        decay=float(raw.get("decay", 0.0)),
        clip=float(raw.get("clip", 0.0)),
        max_age_ticks=int(raw.get("max_age_ticks", 0)),
        temporal_basis_schema=str(raw.get("temporal_basis_schema", SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_SCALAR_SCHEMA)),
        temporal_mix_clip=float(raw.get("temporal_mix_clip", 0.0)),
        policy_decision_schema=str(raw.get("policy_decision_schema", SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_DISABLED_SCHEMA)),
        canonical_decision_ancestry_carrier_schema=str(
            raw.get(
                "canonical_decision_ancestry_carrier_schema",
                SUBJECT_VM_CANONICAL_DECISION_ANCESTRY_CARRIER_DISABLED_SCHEMA,
            )
        ),
    )


def _load_association_fact_read_physical_cost_config(
    raw: Any,
) -> SubjectVMAssociationFactReadPhysicalCostConfig:
    if raw is None:
        return SubjectVMAssociationFactReadPhysicalCostConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.association.fact_read_physical_cost must be an object")
    allowed = {
        "schema",
        "enabled",
        "extra_reference_base_cost_units",
        "extra_reference_per_coordinate_cost_units",
        "energy_per_cost_unit",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(
            "unknown subject_vm association fact-read cost fields: " + str(unknown)
        )
    return SubjectVMAssociationFactReadPhysicalCostConfig(
        schema=str(raw.get("schema", SUBJECT_VM_ASSOCIATION_FACT_COST_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        extra_reference_base_cost_units=int(
            raw.get("extra_reference_base_cost_units", 0)
        ),
        extra_reference_per_coordinate_cost_units=int(
            raw.get("extra_reference_per_coordinate_cost_units", 0)
        ),
        energy_per_cost_unit=float(raw.get("energy_per_cost_unit", 0.0)),
    )


def _load_association_config(raw: Any) -> SubjectVMAssociationConfig:
    if raw is None:
        return SubjectVMAssociationConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.association must be an object")
    allowed = {
        "schema",
        "request_token_port",
        "request_threshold",
        "similarity_threshold",
        "min_delay_ticks",
        "max_delay_ticks",
        "fact_read_physical_cost",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.association fields: {unknown}")
    return SubjectVMAssociationConfig(
        schema=str(raw.get("schema", SUBJECT_VM_ASSOCIATION_DISABLED_SCHEMA)),
        request_token_port=int(raw.get("request_token_port", -1)),
        request_threshold=float(raw.get("request_threshold", 0.0)),
        similarity_threshold=float(raw.get("similarity_threshold", 0.0)),
        min_delay_ticks=int(raw.get("min_delay_ticks", 0)),
        max_delay_ticks=int(raw.get("max_delay_ticks", 0)),
        fact_read_physical_cost=_load_association_fact_read_physical_cost_config(
            raw.get("fact_read_physical_cost")
        ),
    )


def _load_modulation_config(raw: Any) -> SubjectVMModulationConfig:
    if raw is None:
        return SubjectVMModulationConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.modulation must be an object")
    allowed = {
        "schema",
        "request_token_port",
        "request_threshold",
        "fact_weight_start_port",
        "target_weight_start_port",
        "proposal_clip",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.modulation fields: {unknown}")
    return SubjectVMModulationConfig(
        schema=str(raw.get("schema", SUBJECT_VM_MODULATION_DISABLED_SCHEMA)),
        request_token_port=int(raw.get("request_token_port", -1)),
        request_threshold=float(raw.get("request_threshold", 0.0)),
        fact_weight_start_port=int(raw.get("fact_weight_start_port", -1)),
        target_weight_start_port=int(raw.get("target_weight_start_port", -1)),
        proposal_clip=float(raw.get("proposal_clip", 0.0)),
    )


def _load_target_binding_config(raw: Any) -> SubjectVMTargetBindingConfig:
    if raw is None:
        return SubjectVMTargetBindingConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.target_binding must be an object")
    allowed = {"schema", "min_abs_eligibility"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.target_binding fields: {unknown}")
    return SubjectVMTargetBindingConfig(
        schema=str(raw.get("schema", SUBJECT_VM_TARGET_BINDING_DISABLED_SCHEMA)),
        min_abs_eligibility=float(raw.get("min_abs_eligibility", 0.0)),
    )


def _float_tuple(raw: Any, *, field: str) -> tuple[float, ...]:
    if raw is None:
        return ()
    if not isinstance(raw, (list, tuple)):
        raise ValueError(f"{field} must be a list")
    return tuple(float(value) for value in raw)


def _load_update_safety_config(raw: Any) -> SubjectVMUpdateSafetyConfig:
    if raw is None:
        return SubjectVMUpdateSafetyConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.update_safety must be an object")
    allowed = {
        "schema",
        "step_scale",
        "min_abs_delta",
        "family_delta_clip",
        "event_l1_budget",
        "parameter_lower_bounds",
        "parameter_upper_bounds",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.update_safety fields: {unknown}")
    return SubjectVMUpdateSafetyConfig(
        schema=str(raw.get("schema", SUBJECT_VM_UPDATE_SAFETY_DISABLED_SCHEMA)),
        step_scale=float(raw.get("step_scale", 0.0)),
        min_abs_delta=float(raw.get("min_abs_delta", 0.0)),
        family_delta_clip=_float_tuple(
            raw.get("family_delta_clip"), field="subject_vm.update_safety.family_delta_clip"
        ),
        event_l1_budget=float(raw.get("event_l1_budget", 0.0)),
        parameter_lower_bounds=_float_tuple(
            raw.get("parameter_lower_bounds"),
            field="subject_vm.update_safety.parameter_lower_bounds",
        ),
        parameter_upper_bounds=_float_tuple(
            raw.get("parameter_upper_bounds"),
            field="subject_vm.update_safety.parameter_upper_bounds",
        ),
    )


def _load_transaction_config(raw: Any) -> SubjectVMTransactionConfig:
    if raw is None:
        return SubjectVMTransactionConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.transaction must be an object")
    allowed = {
        "schema",
        "max_targets_per_event",
        "base_cost_units",
        "per_target_cost_units",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.transaction fields: {unknown}")
    return SubjectVMTransactionConfig(
        schema=str(raw.get("schema", SUBJECT_VM_TRANSACTION_DISABLED_SCHEMA)),
        max_targets_per_event=int(raw.get("max_targets_per_event", 0)),
        base_cost_units=int(raw.get("base_cost_units", 0)),
        per_target_cost_units=int(raw.get("per_target_cost_units", 0)),
    )


def _load_live_write_config(raw: Any) -> SubjectVMLiveWriteConfig:
    if raw is None:
        return SubjectVMLiveWriteConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.live_write must be an object")
    allowed = {
        "schema", "enabled", "ledger_capacity_per_subject",
        "rollback_after_ticks", "window_ticks", "max_pending_transactions",
        "max_applied_targets_per_window", "max_abs_delta_per_window",
        "commit_base_cost_units", "commit_per_target_cost_units",
        "rollback_base_cost_units", "rollback_per_target_cost_units",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.live_write fields: {unknown}")
    return SubjectVMLiveWriteConfig(
        schema=str(raw.get("schema", SUBJECT_VM_LIVE_WRITE_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        ledger_capacity_per_subject=int(raw.get("ledger_capacity_per_subject", 0)),
        rollback_after_ticks=int(raw.get("rollback_after_ticks", 0)),
        window_ticks=int(raw.get("window_ticks", 0)),
        max_pending_transactions=int(raw.get("max_pending_transactions", 0)),
        max_applied_targets_per_window=int(raw.get("max_applied_targets_per_window", 0)),
        max_abs_delta_per_window=float(raw.get("max_abs_delta_per_window", 0.0)),
        commit_base_cost_units=int(raw.get("commit_base_cost_units", 0)),
        commit_per_target_cost_units=int(raw.get("commit_per_target_cost_units", 0)),
        rollback_base_cost_units=int(raw.get("rollback_base_cost_units", 0)),
        rollback_per_target_cost_units=int(raw.get("rollback_per_target_cost_units", 0)),
    )


def _load_evaluation_config(raw: Any) -> SubjectVMEvaluationConfig:
    if raw is None:
        return SubjectVMEvaluationConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.evaluation must be an object")
    allowed = {
        "schema", "enabled", "capacity_per_subject", "observation_ticks",
        "control_horizon_ticks", "fact_clip", "registration_cost_units",
        "per_observation_cost_units",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.evaluation fields: {unknown}")
    return SubjectVMEvaluationConfig(
        schema=str(raw.get("schema", SUBJECT_VM_EVALUATION_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        capacity_per_subject=int(raw.get("capacity_per_subject", 0)),
        observation_ticks=int(raw.get("observation_ticks", 0)),
        control_horizon_ticks=int(raw.get("control_horizon_ticks", 0)),
        fact_clip=float(raw.get("fact_clip", 0.0)),
        registration_cost_units=int(raw.get("registration_cost_units", 0)),
        per_observation_cost_units=int(raw.get("per_observation_cost_units", 0)),
    )


def _load_recall_physical_cost_config(raw: Any) -> SubjectVMRecallPhysicalCostConfig:
    if raw is None:
        return SubjectVMRecallPhysicalCostConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm recall physical_coupling must be an object")
    allowed = {
        "schema", "enabled", "energy_per_cost_unit",
        "include_structure_maintenance", "include_search", "include_read",
        "include_ingress",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm recall physical_coupling fields: {unknown}")
    return SubjectVMRecallPhysicalCostConfig(
        schema=str(raw.get("schema", SUBJECT_VM_RECALL_PHYSICAL_COST_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        energy_per_cost_unit=float(raw.get("energy_per_cost_unit", 0.0)),
        include_structure_maintenance=bool(raw.get("include_structure_maintenance", False)),
        include_search=bool(raw.get("include_search", False)),
        include_read=bool(raw.get("include_read", False)),
        include_ingress=bool(raw.get("include_ingress", False)),
    )


def _load_recall_structure_cost_config(raw: Any) -> SubjectVMRecallStructureCostConfig:
    if raw is None:
        return SubjectVMRecallStructureCostConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.thought_event.recall.structure_evolution.phenotype_cost must be an object")
    allowed = {
        "schema", "enabled", "active_path_base_cost_units",
        "ingress_coordinate_cost_units", "gate_quantum",
        "gate_quantum_cost_units", "routed_edge_base_cost_units",
        "edge_gate_quantum", "edge_gate_quantum_cost_units",
        "bandwidth_quantum", "bandwidth_quantum_cost_units",
        "cross_region_edge_cost_units", "neutralized_path_cost_units",
        "neutralized_edge_cost_units", "physical_coupling",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm recall phenotype_cost fields: {unknown}")
    return SubjectVMRecallStructureCostConfig(
        schema=str(raw.get("schema", SUBJECT_VM_RECALL_STRUCTURE_COST_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        active_path_base_cost_units=int(raw.get("active_path_base_cost_units", 0)),
        ingress_coordinate_cost_units=int(raw.get("ingress_coordinate_cost_units", 0)),
        gate_quantum=float(raw.get("gate_quantum", 0.0)),
        gate_quantum_cost_units=int(raw.get("gate_quantum_cost_units", 0)),
        routed_edge_base_cost_units=int(raw.get("routed_edge_base_cost_units", 0)),
        edge_gate_quantum=float(raw.get("edge_gate_quantum", 0.0)),
        edge_gate_quantum_cost_units=int(raw.get("edge_gate_quantum_cost_units", 0)),
        bandwidth_quantum=float(raw.get("bandwidth_quantum", 0.0)),
        bandwidth_quantum_cost_units=int(raw.get("bandwidth_quantum_cost_units", 0)),
        cross_region_edge_cost_units=int(raw.get("cross_region_edge_cost_units", 0)),
        neutralized_path_cost_units=int(raw.get("neutralized_path_cost_units", 0)),
        neutralized_edge_cost_units=int(raw.get("neutralized_edge_cost_units", 0)),
        physical_coupling=_load_recall_physical_cost_config(raw.get("physical_coupling")),
    )


def _load_recall_structure_evolution_config(raw: Any) -> SubjectVMRecallStructureEvolutionConfig:
    if raw is None:
        return SubjectVMRecallStructureEvolutionConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.thought_event.recall.structure_evolution must be an object")
    allowed = {
        "schema", "enabled", "mutation_probability",
        "port_mutation_probability", "gate_mutation_probability",
        "routing_mutation_probability", "gate_mutation_std",
        "gate_min", "gate_max", "birth_mutation_base_cost_units",
        "birth_mutation_per_field_cost_units",
        "maintenance_per_active_path_tick_cost_units",
        "maintenance_per_routed_edge_tick_cost_units", "phenotype_cost",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(
            "unknown subject_vm.thought_event.recall.structure_evolution fields: "
            f"{unknown}"
        )
    return SubjectVMRecallStructureEvolutionConfig(
        schema=str(raw.get("schema", SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        mutation_probability=float(raw.get("mutation_probability", 0.0)),
        port_mutation_probability=float(raw.get("port_mutation_probability", 0.0)),
        gate_mutation_probability=float(raw.get("gate_mutation_probability", 0.0)),
        routing_mutation_probability=float(raw.get("routing_mutation_probability", 0.0)),
        gate_mutation_std=float(raw.get("gate_mutation_std", 0.0)),
        gate_min=float(raw.get("gate_min", 0.0)),
        gate_max=float(raw.get("gate_max", 0.0)),
        birth_mutation_base_cost_units=int(raw.get("birth_mutation_base_cost_units", 0)),
        birth_mutation_per_field_cost_units=int(raw.get("birth_mutation_per_field_cost_units", 0)),
        maintenance_per_active_path_tick_cost_units=int(raw.get("maintenance_per_active_path_tick_cost_units", 0)),
        maintenance_per_routed_edge_tick_cost_units=int(raw.get("maintenance_per_routed_edge_tick_cost_units", 0)),
        phenotype_cost=_load_recall_structure_cost_config(raw.get("phenotype_cost")),
    )


def _load_recall_request_emission_config(raw: Any) -> SubjectVMRecallRequestEmissionConfig:
    if raw is None:
        return SubjectVMRecallRequestEmissionConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.thought_event.recall.request_emission must be an object")
    allowed = {
        "schema", "enabled", "request_token_port", "request_threshold",
        "query_token_ports",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(
            f"unknown subject_vm.thought_event.recall.request_emission fields: {unknown}"
        )
    ports_raw = raw.get("query_token_ports", ())
    if not isinstance(ports_raw, (list, tuple)):
        raise ValueError("subject_vm recall request_emission query_token_ports must be a list")
    return SubjectVMRecallRequestEmissionConfig(
        schema=str(raw.get("schema", SUBJECT_VM_RECALL_REQUEST_EMISSION_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        request_token_port=int(raw.get("request_token_port", -1)),
        request_threshold=float(raw.get("request_threshold", 0.0)),
        query_token_ports=tuple(int(value) for value in ports_raw),
    )


def _load_recall_request_carry_config(raw: Any) -> SubjectVMRecallRequestCarryConfig:
    if raw is None:
        return SubjectVMRecallRequestCarryConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.thought_event.recall.request_carry must be an object")
    allowed = {
        "schema",
        "enabled",
        "max_age_ticks",
        "exclude_source_event",
        "exclusion_history_capacity",
        "exclusion_history_cost_units",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(
            f"unknown subject_vm.thought_event.recall.request_carry fields: {unknown}"
        )
    return SubjectVMRecallRequestCarryConfig(
        schema=str(raw.get("schema", SUBJECT_VM_RECALL_REQUEST_CARRY_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        max_age_ticks=int(raw.get("max_age_ticks", 0)),
        exclude_source_event=bool(raw.get("exclude_source_event", False)),
        exclusion_history_capacity=int(raw.get("exclusion_history_capacity", 0)),
        exclusion_history_cost_units=int(raw.get("exclusion_history_cost_units", 0)),
    )


def _load_cognitive_microstep_config(raw: Any) -> SubjectVMCognitiveMicrostepConfig:
    if raw is None:
        return SubjectVMCognitiveMicrostepConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.thought_event.recall.cognitive_microstep must be an object")
    allowed = {"schema", "enabled", "max_microsteps", "exclude_previous_recalled_event", "intermediate_thought_event_schema", "persist_intermediate_thought_events"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.thought_event.recall.cognitive_microstep fields: {unknown}")
    return SubjectVMCognitiveMicrostepConfig(
        schema=str(raw.get("schema", SUBJECT_VM_COGNITIVE_MICROSTEP_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        max_microsteps=int(raw.get("max_microsteps", 0)),
        exclude_previous_recalled_event=bool(raw.get("exclude_previous_recalled_event", False)),
        intermediate_thought_event_schema=str(raw.get("intermediate_thought_event_schema", SUBJECT_VM_INTERMEDIATE_THOUGHT_EVENT_DISABLED_SCHEMA)),
        persist_intermediate_thought_events=bool(raw.get("persist_intermediate_thought_events", False)),
    )


def _load_thought_event_recall_config(raw: Any) -> SubjectVMThoughtEventRecallConfig:
    if raw is None:
        return SubjectVMThoughtEventRecallConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.thought_event.recall must be an object")
    allowed = {
        "schema",
        "enabled",
        "content_mode",
        "min_age_ticks",
        "max_ingress_paths",
        "query_similarity_threshold",
        "search_per_slot_cost_units",
        "read_base_cost_units",
        "read_per_coordinate_cost_units",
        "ingress_per_path_cost_units",
        "auto_ingest_selected_provenance",
        "multi_evidence_max_results",
        "request_emission",
        "request_carry",
        "cognitive_microstep",
        "structure_evolution",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.thought_event.recall fields: {unknown}")
    return SubjectVMThoughtEventRecallConfig(
        schema=str(raw.get("schema", SUBJECT_VM_THOUGHT_EVENT_RECALL_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        auto_ingest_selected_provenance=bool(raw.get("auto_ingest_selected_provenance", False)),
        multi_evidence_max_results=int(raw.get("multi_evidence_max_results", 0)),
        content_mode=str(raw.get("content_mode", "identity")),
        min_age_ticks=int(raw.get("min_age_ticks", 0)),
        max_ingress_paths=int(raw.get("max_ingress_paths", 0)),
        query_similarity_threshold=float(raw.get("query_similarity_threshold", 0.0)),
        search_per_slot_cost_units=int(raw.get("search_per_slot_cost_units", 0)),
        read_base_cost_units=int(raw.get("read_base_cost_units", 0)),
        read_per_coordinate_cost_units=int(raw.get("read_per_coordinate_cost_units", 0)),
        ingress_per_path_cost_units=int(raw.get("ingress_per_path_cost_units", 0)),
        request_emission=_load_recall_request_emission_config(raw.get("request_emission")),
        request_carry=_load_recall_request_carry_config(raw.get("request_carry")),
        cognitive_microstep=_load_cognitive_microstep_config(raw.get("cognitive_microstep")),
        structure_evolution=_load_recall_structure_evolution_config(raw.get("structure_evolution")),
    )


def _load_thought_event_config(raw: Any) -> SubjectVMThoughtEventConfig:
    if raw is None:
        return SubjectVMThoughtEventConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.thought_event must be an object")
    allowed = {
        "schema",
        "enabled",
        "capacity_per_subject",
        "max_parent_count",
        "retention_ticks",
        "emission_base_cost_units",
        "emission_per_coordinate_cost_units",
        "parent_link_cost_units",
        "retention_per_event_tick_cost_units",
        "recall",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.thought_event fields: {unknown}")
    return SubjectVMThoughtEventConfig(
        schema=str(raw.get("schema", SUBJECT_VM_THOUGHT_EVENT_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        capacity_per_subject=int(raw.get("capacity_per_subject", 0)),
        max_parent_count=int(raw.get("max_parent_count", 0)),
        retention_ticks=int(raw.get("retention_ticks", 0)),
        emission_base_cost_units=int(raw.get("emission_base_cost_units", 0)),
        emission_per_coordinate_cost_units=int(
            raw.get("emission_per_coordinate_cost_units", 0)
        ),
        parent_link_cost_units=int(raw.get("parent_link_cost_units", 0)),
        retention_per_event_tick_cost_units=int(
            raw.get("retention_per_event_tick_cost_units", 0)
        ),
        recall=_load_thought_event_recall_config(raw.get("recall")),
    )


def _load_feedback_ingress_evolution_config(raw: Any) -> SubjectVMFeedbackIngressEvolutionConfig:
    if raw is None:
        return SubjectVMFeedbackIngressEvolutionConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.feedback_ingress.evolution must be an object")
    allowed = {"schema", "enabled", "mutation_probability", "port_mutation_probability", "gate_mutation_probability", "gate_mutation_std", "gate_min", "gate_max"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.feedback_ingress.evolution fields: {unknown}")
    return SubjectVMFeedbackIngressEvolutionConfig(
        schema=str(raw.get("schema", SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        mutation_probability=float(raw.get("mutation_probability", 0.0)),
        port_mutation_probability=float(raw.get("port_mutation_probability", 0.0)),
        gate_mutation_probability=float(raw.get("gate_mutation_probability", 0.0)),
        gate_mutation_std=float(raw.get("gate_mutation_std", 0.0)),
        gate_min=float(raw.get("gate_min", 0.0)),
        gate_max=float(raw.get("gate_max", 0.0)),
    )


def _load_feedback_ingress_physical_cost_config(raw: Any) -> SubjectVMFeedbackIngressPhysicalCostConfig:
    if raw is None:
        return SubjectVMFeedbackIngressPhysicalCostConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.feedback_ingress.physical_cost must be an object")
    allowed = {"schema", "enabled", "active_path_cost_units", "energy_per_cost_unit"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.feedback_ingress.physical_cost fields: {unknown}")
    return SubjectVMFeedbackIngressPhysicalCostConfig(
        schema=str(raw.get("schema", SUBJECT_VM_FEEDBACK_INGRESS_PHYSICAL_COST_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        active_path_cost_units=int(raw.get("active_path_cost_units", 0)),
        energy_per_cost_unit=float(raw.get("energy_per_cost_unit", 0.0)),
    )


def _load_feedback_ingress_config(raw: Any) -> SubjectVMFeedbackIngressConfig:
    if raw is None:
        return SubjectVMFeedbackIngressConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.feedback_ingress must be an object")
    allowed = {"schema", "enabled", "fact_clip", "max_ingress_paths", "interaction_event_slots", "interaction_event_routing_schema", "knowledge_response_schema", "knowledge_response_slots", "knowledge_outcome_clip", "prediction_error_schema", "prediction_error_clip", "recalled_prediction_error_schema", "recalled_prediction_error_clip", "candidate_residual_schema", "candidate_residual_clip", "evolution", "physical_cost"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.feedback_ingress fields: {unknown}")
    return SubjectVMFeedbackIngressConfig(
        schema=str(raw.get("schema", SUBJECT_VM_FEEDBACK_INGRESS_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        fact_clip=float(raw.get("fact_clip", 0.0)),
        max_ingress_paths=int(raw.get("max_ingress_paths", 0)),
        interaction_event_slots=int(raw.get("interaction_event_slots", 0)),
        interaction_event_routing_schema=str(raw.get("interaction_event_routing_schema", SUBJECT_VM_INTERACTION_EVENT_ROUTING_POSITIONAL_SCHEMA)),
        knowledge_response_schema=str(raw.get("knowledge_response_schema", SUBJECT_VM_KNOWLEDGE_RESPONSE_INGRESS_DISABLED_SCHEMA)),
        knowledge_response_slots=int(raw.get("knowledge_response_slots", 0)),
        knowledge_outcome_clip=float(raw.get("knowledge_outcome_clip", 0.0)),
        prediction_error_schema=str(raw.get("prediction_error_schema", SUBJECT_VM_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA)),
        prediction_error_clip=float(raw.get("prediction_error_clip", 0.0)),
        recalled_prediction_error_schema=str(raw.get("recalled_prediction_error_schema", SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA)),
        recalled_prediction_error_clip=float(raw.get("recalled_prediction_error_clip", 0.0)),
        candidate_residual_schema=str(raw.get("candidate_residual_schema", SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_DISABLED_SCHEMA)),
        candidate_residual_clip=float(raw.get("candidate_residual_clip", 0.0)),
        evolution=_load_feedback_ingress_evolution_config(raw.get("evolution")),
        physical_cost=_load_feedback_ingress_physical_cost_config(raw.get("physical_cost")),
    )


def _load_feedback_plasticity_evolution_config(raw: Any) -> SubjectVMFeedbackPlasticityEvolutionConfig:
    if raw is None:
        return SubjectVMFeedbackPlasticityEvolutionConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.feedback_plasticity.evolution must be an object")
    allowed = {"schema", "enabled", "mutation_probability", "node_eligibility_probability", "edge_eligibility_probability", "disable_probability", "gate_mutation_std", "gate_min", "gate_max"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.feedback_plasticity.evolution fields: {unknown}")
    return SubjectVMFeedbackPlasticityEvolutionConfig(
        schema=str(raw.get("schema", SUBJECT_VM_FEEDBACK_PLASTICITY_EVOLUTION_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        mutation_probability=float(raw.get("mutation_probability", 0.0)),
        node_eligibility_probability=float(raw.get("node_eligibility_probability", 0.0)),
        edge_eligibility_probability=float(raw.get("edge_eligibility_probability", 0.0)),
        disable_probability=float(raw.get("disable_probability", 0.0)),
        gate_mutation_std=float(raw.get("gate_mutation_std", 0.0)),
        gate_min=float(raw.get("gate_min", 0.0)),
        gate_max=float(raw.get("gate_max", 0.0)),
    )


def _load_feedback_plasticity_physical_cost_config(raw: Any) -> SubjectVMFeedbackPlasticityPhysicalCostConfig:
    if raw is None:
        return SubjectVMFeedbackPlasticityPhysicalCostConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.feedback_plasticity.physical_cost must be an object")
    allowed = {"schema", "enabled", "update_base_cost_units", "per_updated_target_cost_units", "energy_per_cost_unit"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.feedback_plasticity.physical_cost fields: {unknown}")
    return SubjectVMFeedbackPlasticityPhysicalCostConfig(
        schema=str(raw.get("schema", SUBJECT_VM_FEEDBACK_PLASTICITY_PHYSICAL_COST_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        update_base_cost_units=int(raw.get("update_base_cost_units", 0)),
        per_updated_target_cost_units=int(raw.get("per_updated_target_cost_units", 0)),
        energy_per_cost_unit=float(raw.get("energy_per_cost_unit", 0.0)),
    )


def _load_feedback_plasticity_config(raw: Any) -> SubjectVMFeedbackPlasticityConfig:
    if raw is None:
        return SubjectVMFeedbackPlasticityConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.feedback_plasticity must be an object")
    allowed = {
        "schema", "enabled", "modulation_clip", "modulation_readout_schema", "step_scale",
        "node_bias_delta_clip", "edge_forward_gate_delta_clip",
        "node_bias_bound", "edge_forward_gate_bound",
        "max_l1_delta_per_tick", "eligibility_source_schema",
        "emission_carrier_consumption_enabled", "emission_credit_binding_enabled",
        "emission_carrier_lifecycle_schema", "evolution", "physical_cost",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.feedback_plasticity fields: {unknown}")
    return SubjectVMFeedbackPlasticityConfig(
        schema=str(raw.get("schema", SUBJECT_VM_FEEDBACK_PLASTICITY_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        modulation_clip=float(raw.get("modulation_clip", 0.0)),
        modulation_readout_schema=str(raw.get("modulation_readout_schema", SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA)),
        step_scale=float(raw.get("step_scale", 0.0)),
        node_bias_delta_clip=float(raw.get("node_bias_delta_clip", 0.0)),
        edge_forward_gate_delta_clip=float(raw.get("edge_forward_gate_delta_clip", 0.0)),
        node_bias_bound=float(raw.get("node_bias_bound", 0.0)),
        edge_forward_gate_bound=float(raw.get("edge_forward_gate_bound", 0.0)),
        max_l1_delta_per_tick=float(raw.get("max_l1_delta_per_tick", 0.0)),
        emission_carrier_consumption_enabled=bool(raw.get("emission_carrier_consumption_enabled", False)),
        emission_credit_binding_enabled=bool(raw.get("emission_credit_binding_enabled", False)),
        emission_carrier_lifecycle_schema=str(
            raw.get(
                "emission_carrier_lifecycle_schema",
                SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_DISABLED_SCHEMA,
            )
        ),
        eligibility_source_schema=str(raw.get(
            "eligibility_source_schema",
            SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_LOCAL_SCHEMA,
        )),
        evolution=_load_feedback_plasticity_evolution_config(raw.get("evolution")),
        physical_cost=_load_feedback_plasticity_physical_cost_config(raw.get("physical_cost")),
    )


def _load_interaction_event_reception_config(raw: Any) -> SubjectVMInteractionEventReceptionConfig:
    if raw is None:
        return SubjectVMInteractionEventReceptionConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.interaction_event_reception must be an object")
    allowed = {"schema", "enabled", "capacity_per_subject", "retention_ticks", "carrier_schema"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.interaction_event_reception fields: {unknown}")
    return SubjectVMInteractionEventReceptionConfig(
        schema=str(raw.get("schema", SUBJECT_VM_INTERACTION_EVENT_RECEPTION_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        capacity_per_subject=int(raw.get("capacity_per_subject", 0)),
        retention_ticks=int(raw.get("retention_ticks", 0)),
        carrier_schema=str(
            raw.get(
                "carrier_schema",
                SUBJECT_VM_INTERACTION_EVENT_RECEPTION_LEGACY_CARRIER_SCHEMA,
            )
        ),
    )


def _load_signal_projection_evolution_config(raw: Any) -> SubjectVMSignalProjectionEvolutionConfig:
    if raw is None:
        return SubjectVMSignalProjectionEvolutionConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.signal_projection.evolution must be an object")
    allowed = {"schema", "enabled", "mutation_probability", "port_mutation_probability", "gate_mutation_probability", "gate_mutation_std", "gate_min", "gate_max"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.signal_projection.evolution fields: {unknown}")
    return SubjectVMSignalProjectionEvolutionConfig(
        schema=str(raw.get("schema", SUBJECT_VM_SIGNAL_PROJECTION_EVOLUTION_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        mutation_probability=float(raw.get("mutation_probability", 0.0)),
        port_mutation_probability=float(raw.get("port_mutation_probability", 0.0)),
        gate_mutation_probability=float(raw.get("gate_mutation_probability", 0.0)),
        gate_mutation_std=float(raw.get("gate_mutation_std", 0.0)),
        gate_min=float(raw.get("gate_min", 0.0)),
        gate_max=float(raw.get("gate_max", 0.0)),
    )


def _load_signal_projection_physical_cost_config(raw: Any) -> SubjectVMSignalProjectionPhysicalCostConfig:
    if raw is None:
        return SubjectVMSignalProjectionPhysicalCostConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.signal_projection.physical_cost must be an object")
    allowed = {"schema", "enabled", "active_path_cost_units", "energy_per_cost_unit"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.signal_projection.physical_cost fields: {unknown}")
    return SubjectVMSignalProjectionPhysicalCostConfig(
        schema=str(raw.get("schema", SUBJECT_VM_SIGNAL_PROJECTION_PHYSICAL_COST_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        active_path_cost_units=int(raw.get("active_path_cost_units", 0)),
        energy_per_cost_unit=float(raw.get("energy_per_cost_unit", 0.0)),
    )


def _load_signal_projection_config(raw: Any) -> SubjectVMSignalProjectionConfig:
    if raw is None:
        return SubjectVMSignalProjectionConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.signal_projection must be an object")
    allowed = {"schema", "enabled", "carrier_width", "output_clip", "max_active_paths", "evolution", "physical_cost"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.signal_projection fields: {unknown}")
    return SubjectVMSignalProjectionConfig(
        schema=str(raw.get("schema", SUBJECT_VM_SIGNAL_PROJECTION_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        carrier_width=int(raw.get("carrier_width", 0)),
        output_clip=float(raw.get("output_clip", 0.0)),
        max_active_paths=int(raw.get("max_active_paths", 0)),
        evolution=_load_signal_projection_evolution_config(raw.get("evolution")),
        physical_cost=_load_signal_projection_physical_cost_config(raw.get("physical_cost")),
    )


def _load_epistemic_readback_evolution_config(raw: Any) -> SubjectVMEpistemicReadbackEvolutionConfig:
    if raw is None:
        return SubjectVMEpistemicReadbackEvolutionConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.epistemic_readback.evolution must be an object")
    allowed = {"schema", "enabled", "mutation_probability", "port_mutation_probability", "query_gate_mutation_probability", "request_gate_mutation_probability", "gate_mutation_std", "gate_min", "gate_max"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.epistemic_readback.evolution fields: {unknown}")
    return SubjectVMEpistemicReadbackEvolutionConfig(
        schema=str(raw.get("schema", SUBJECT_VM_EPISTEMIC_READBACK_EVOLUTION_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        mutation_probability=float(raw.get("mutation_probability", 0.0)),
        port_mutation_probability=float(raw.get("port_mutation_probability", 0.0)),
        query_gate_mutation_probability=float(raw.get("query_gate_mutation_probability", 0.0)),
        request_gate_mutation_probability=float(raw.get("request_gate_mutation_probability", 0.0)),
        gate_mutation_std=float(raw.get("gate_mutation_std", 0.0)),
        gate_min=float(raw.get("gate_min", 0.0)),
        gate_max=float(raw.get("gate_max", 0.0)),
    )


def _load_epistemic_readback_physical_cost_config(raw: Any) -> SubjectVMEpistemicReadbackPhysicalCostConfig:
    if raw is None:
        return SubjectVMEpistemicReadbackPhysicalCostConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.epistemic_readback.physical_cost must be an object")
    allowed = {"schema", "enabled", "projection_path_cost_units", "search_copy_cost_units", "read_base_cost_units", "read_per_coordinate_cost_units", "ingress_cost_units", "energy_per_cost_unit"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.epistemic_readback.physical_cost fields: {unknown}")
    return SubjectVMEpistemicReadbackPhysicalCostConfig(
        schema=str(raw.get("schema", SUBJECT_VM_EPISTEMIC_READBACK_PHYSICAL_COST_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        projection_path_cost_units=int(raw.get("projection_path_cost_units", 0)),
        search_copy_cost_units=int(raw.get("search_copy_cost_units", 0)),
        read_base_cost_units=int(raw.get("read_base_cost_units", 0)),
        read_per_coordinate_cost_units=int(raw.get("read_per_coordinate_cost_units", 0)),
        ingress_cost_units=int(raw.get("ingress_cost_units", 0)),
        energy_per_cost_unit=float(raw.get("energy_per_cost_unit", 0.0)),
    )


def _load_epistemic_readback_config(raw: Any) -> SubjectVMEpistemicReadbackConfig:
    if raw is None:
        return SubjectVMEpistemicReadbackConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.epistemic_readback must be an object")
    allowed = {"schema", "enabled", "query_width", "query_clip", "request_threshold", "similarity_threshold", "max_query_paths", "max_request_paths", "evolution", "physical_cost"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.epistemic_readback fields: {unknown}")
    return SubjectVMEpistemicReadbackConfig(
        schema=str(raw.get("schema", SUBJECT_VM_EPISTEMIC_READBACK_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        query_width=int(raw.get("query_width", 0)),
        query_clip=float(raw.get("query_clip", 0.0)),
        request_threshold=float(raw.get("request_threshold", 0.0)),
        similarity_threshold=float(raw.get("similarity_threshold", 0.0)),
        max_query_paths=int(raw.get("max_query_paths", 0)),
        max_request_paths=int(raw.get("max_request_paths", 0)),
        evolution=_load_epistemic_readback_evolution_config(raw.get("evolution")),
        physical_cost=_load_epistemic_readback_physical_cost_config(raw.get("physical_cost")),
    )


def _load_signal_target_projection_evolution_config(raw: Any) -> SubjectVMSignalTargetProjectionEvolutionConfig:
    if raw is None:
        return SubjectVMSignalTargetProjectionEvolutionConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.signal_target_projection.evolution must be an object")
    allowed = {"schema", "enabled", "mutation_probability", "port_mutation_probability", "gate_mutation_probability", "gate_mutation_std", "gate_min", "gate_max"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.signal_target_projection.evolution fields: {unknown}")
    return SubjectVMSignalTargetProjectionEvolutionConfig(
        schema=str(raw.get("schema", SUBJECT_VM_SIGNAL_TARGET_PROJECTION_EVOLUTION_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        mutation_probability=float(raw.get("mutation_probability", 0.0)),
        port_mutation_probability=float(raw.get("port_mutation_probability", 0.0)),
        gate_mutation_probability=float(raw.get("gate_mutation_probability", 0.0)),
        gate_mutation_std=float(raw.get("gate_mutation_std", 0.0)),
        gate_min=float(raw.get("gate_min", 0.0)),
        gate_max=float(raw.get("gate_max", 0.0)),
    )


def _load_signal_target_projection_physical_cost_config(raw: Any) -> SubjectVMSignalTargetProjectionPhysicalCostConfig:
    if raw is None:
        return SubjectVMSignalTargetProjectionPhysicalCostConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.signal_target_projection.physical_cost must be an object")
    allowed = {"schema", "enabled", "active_path_cost_units", "energy_per_cost_unit"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.signal_target_projection.physical_cost fields: {unknown}")
    return SubjectVMSignalTargetProjectionPhysicalCostConfig(
        schema=str(raw.get("schema", SUBJECT_VM_SIGNAL_TARGET_PROJECTION_PHYSICAL_COST_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        active_path_cost_units=int(raw.get("active_path_cost_units", 0)),
        energy_per_cost_unit=float(raw.get("energy_per_cost_unit", 0.0)),
    )


def _load_signal_target_projection_config(raw: Any) -> SubjectVMSignalTargetProjectionConfig:
    if raw is None:
        return SubjectVMSignalTargetProjectionConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.signal_target_projection must be an object")
    allowed = {"schema", "enabled", "target_width", "score_clip", "max_active_paths", "evolution", "physical_cost"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.signal_target_projection fields: {unknown}")
    return SubjectVMSignalTargetProjectionConfig(
        schema=str(raw.get("schema", SUBJECT_VM_SIGNAL_TARGET_PROJECTION_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        target_width=int(raw.get("target_width", 0)),
        score_clip=float(raw.get("score_clip", 0.0)),
        max_active_paths=int(raw.get("max_active_paths", 0)),
        evolution=_load_signal_target_projection_evolution_config(raw.get("evolution")),
        physical_cost=_load_signal_target_projection_physical_cost_config(raw.get("physical_cost")),
    )


def _load_topology_physical_cost_config(raw: Any) -> SubjectVMTopologyPhysicalCostConfig:
    if raw is None:
        return SubjectVMTopologyPhysicalCostConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.topology_evolution.physical_cost must be an object")
    allowed = {"schema", "enabled", "active_node_cost_units", "active_edge_cost_units", "energy_per_cost_unit"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.topology_evolution.physical_cost fields: {unknown}")
    return SubjectVMTopologyPhysicalCostConfig(
        schema=str(raw.get("schema", SUBJECT_VM_TOPOLOGY_PHYSICAL_COST_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        active_node_cost_units=int(raw.get("active_node_cost_units", 0)),
        active_edge_cost_units=int(raw.get("active_edge_cost_units", 0)),
        energy_per_cost_unit=float(raw.get("energy_per_cost_unit", 0.0)),
    )


def _load_topology_evolution_config(raw: Any) -> SubjectVMTopologyEvolutionConfig:
    if raw is None:
        return SubjectVMTopologyEvolutionConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.topology_evolution must be an object")
    allowed = {
        "schema", "enabled", "mutation_probability",
        "node_expression_probability", "node_operator_probability",
        "node_phase_probability", "node_period_probability", "node_bias_probability",
        "bias_mutation_std", "bias_min", "bias_max",
        "node_input_probability", "node_input_address_mutation_schema", "node_input_disable_probability", "node_input_presence_probability",
        "node_trace_probability", "node_output_probability",
        "node_modulation_probability", "node_structured_operation_field_readout_probability",
        "node_retention_probability",
        "retention_mutation_std", "retention_min", "retention_max",
        "edge_expression_probability", "edge_routing_probability",
        "edge_parameter_probability", "gate_mutation_std", "gate_min", "gate_max",
        "bandwidth_mutation_std", "bandwidth_min", "bandwidth_max",
        "max_activation_phase", "max_activation_period", "max_expressed_nodes", "max_expressed_edges",
        "birth_mutation_base_cost_units", "birth_mutation_per_field_cost_units",
        "physical_cost",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.topology_evolution fields: {unknown}")
    return SubjectVMTopologyEvolutionConfig(
        schema=str(raw.get("schema", SUBJECT_VM_TOPOLOGY_EVOLUTION_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        mutation_probability=float(raw.get("mutation_probability", 0.0)),
        node_expression_probability=float(raw.get("node_expression_probability", 0.0)),
        node_operator_probability=float(raw.get("node_operator_probability", 0.0)),
        node_phase_probability=float(raw.get("node_phase_probability", 0.0)),
        node_period_probability=float(raw.get("node_period_probability", 0.0)),
        node_bias_probability=float(raw.get("node_bias_probability", 0.0)),
        bias_mutation_std=float(raw.get("bias_mutation_std", 0.0)),
        bias_min=float(raw.get("bias_min", 0.0)),
        bias_max=float(raw.get("bias_max", 0.0)),
        node_input_probability=float(raw.get("node_input_probability", 0.0)),
        node_input_address_mutation_schema=str(
            raw.get("node_input_address_mutation_schema", SUBJECT_VM_INPUT_ADDRESS_MUTATION_LEGACY_FLAT_SCHEMA)
        ),
        node_input_disable_probability=float(raw.get("node_input_disable_probability", 0.0)),
        node_input_presence_probability=float(raw.get("node_input_presence_probability", 0.0)),
        node_trace_probability=float(raw.get("node_trace_probability", 0.0)),
        node_output_probability=float(raw.get("node_output_probability", 0.0)),
        node_modulation_probability=float(raw.get("node_modulation_probability", 0.0)),
        node_structured_operation_field_readout_probability=float(
            raw.get("node_structured_operation_field_readout_probability", 0.0)
        ),
        node_retention_probability=float(raw.get("node_retention_probability", 0.0)),
        retention_mutation_std=float(raw.get("retention_mutation_std", 0.0)),
        retention_min=float(raw.get("retention_min", 0.0)),
        retention_max=float(raw.get("retention_max", 0.0)),
        edge_expression_probability=float(raw.get("edge_expression_probability", 0.0)),
        edge_routing_probability=float(raw.get("edge_routing_probability", 0.0)),
        edge_parameter_probability=float(raw.get("edge_parameter_probability", 0.0)),
        gate_mutation_std=float(raw.get("gate_mutation_std", 0.0)),
        gate_min=float(raw.get("gate_min", 0.0)),
        gate_max=float(raw.get("gate_max", 0.0)),
        bandwidth_mutation_std=float(raw.get("bandwidth_mutation_std", 0.0)),
        bandwidth_min=float(raw.get("bandwidth_min", 0.0)),
        bandwidth_max=float(raw.get("bandwidth_max", 0.0)),
        max_activation_phase=int(raw.get("max_activation_phase", 0)),
        max_activation_period=int(raw.get("max_activation_period", 0)),
        max_expressed_nodes=int(raw.get("max_expressed_nodes", 0)),
        max_expressed_edges=int(raw.get("max_expressed_edges", 0)),
        birth_mutation_base_cost_units=int(raw.get("birth_mutation_base_cost_units", 0)),
        birth_mutation_per_field_cost_units=int(raw.get("birth_mutation_per_field_cost_units", 0)),
        physical_cost=_load_topology_physical_cost_config(raw.get("physical_cost")),
    )


def _load_structured_operation_field_readout_config(
    raw: Any,
) -> SubjectVMStructuredOperationFieldReadoutConfig:
    if raw is None:
        return SubjectVMStructuredOperationFieldReadoutConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.structured_operation_field_readout must be an object")
    allowed = {"schema", "enabled", "scalar_clip"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(
            f"unknown subject_vm.structured_operation_field_readout fields: {unknown}"
        )
    return SubjectVMStructuredOperationFieldReadoutConfig(
        schema=str(
            raw.get(
                "schema", SUBJECT_VM_STRUCTURED_OPERATION_FIELD_READOUT_DISABLED_SCHEMA
            )
        ),
        enabled=bool(raw.get("enabled", False)),
        scalar_clip=float(raw.get("scalar_clip", 0.0)),
    )


def _load_prediction_config(raw: Any) -> SubjectVMPredictionConfig:
    if raw is None:
        return SubjectVMPredictionConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.prediction must be an object")
    allowed = {
        "schema", "enabled", "max_active_paths", "prediction_clip",
        "error_clip", "learning_rate", "learned_delta_clip", "write_enabled",
        "edge_write_enabled", "edge_learning_rate", "edge_learned_delta_clip", "max_edge_write_paths",
        "action_conditioning_enabled", "candidate_projection_enabled", "action_conditioned_shared_write_enabled", "action_binding_write_enabled",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.prediction fields: {unknown}")
    return SubjectVMPredictionConfig(
        schema=str(raw.get("schema", SUBJECT_VM_PREDICTION_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        max_active_paths=int(raw.get("max_active_paths", 0)),
        prediction_clip=float(raw.get("prediction_clip", 0.0)),
        error_clip=float(raw.get("error_clip", 0.0)),
        learning_rate=float(raw.get("learning_rate", 0.0)),
        learned_delta_clip=float(raw.get("learned_delta_clip", 0.0)),
        write_enabled=bool(raw.get("write_enabled", False)),
        edge_write_enabled=bool(raw.get("edge_write_enabled", False)),
        edge_learning_rate=float(raw.get("edge_learning_rate", 0.0)),
        edge_learned_delta_clip=float(raw.get("edge_learned_delta_clip", 0.0)),
        max_edge_write_paths=int(raw.get("max_edge_write_paths", 0)),
        action_conditioning_enabled=bool(raw.get("action_conditioning_enabled", False)),
        candidate_projection_enabled=bool(raw.get("candidate_projection_enabled", False)),
        action_conditioned_shared_write_enabled=bool(raw.get("action_conditioned_shared_write_enabled", False)),
        action_binding_write_enabled=bool(raw.get("action_binding_write_enabled", False)),
    )


def _load_node_local_mutation_linkage_config(raw: Any) -> SubjectVMNodeLocalMutationLinkageConfig:
    if raw is None:
        return SubjectVMNodeLocalMutationLinkageConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.node_local_mutation_linkage must be an object")
    allowed = {"schema", "enabled"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.node_local_mutation_linkage fields: {unknown}")
    return SubjectVMNodeLocalMutationLinkageConfig(
        schema=str(raw.get("schema", SUBJECT_VM_NODE_LOCAL_MUTATION_LINKAGE_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
    )


def _load_genome_organization_mutation_config(raw: Any) -> SubjectVMGenomeOrganizationMutationConfig:
    if raw is None:
        return SubjectVMGenomeOrganizationMutationConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm genome_organization mutation must be an object")
    allowed = {"enabled", "mutation_probability"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm genome_organization mutation fields: {unknown}")
    return SubjectVMGenomeOrganizationMutationConfig(
        enabled=bool(raw.get("enabled", False)),
        mutation_probability=float(raw.get("mutation_probability", 0.0)),
    )


def _load_genome_organization_plane_config(raw: Any) -> SubjectVMGenomeOrganizationPlaneConfig:
    if raw is None:
        return SubjectVMGenomeOrganizationPlaneConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm genome_organization plane must be an object")
    allowed = {"enabled", "mutation"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm genome_organization plane fields: {unknown}")
    return SubjectVMGenomeOrganizationPlaneConfig(
        enabled=bool(raw.get("enabled", False)),
        mutation=_load_genome_organization_mutation_config(raw.get("mutation")),
    )


def _load_genome_organization_config(raw: Any) -> SubjectVMGenomeOrganizationConfig:
    if raw is None:
        return SubjectVMGenomeOrganizationConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.genome_organization must be an object")
    allowed = {"schema", "enabled", "linkage", "ownership"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.genome_organization fields: {unknown}")
    return SubjectVMGenomeOrganizationConfig(
        schema=str(raw.get("schema", SUBJECT_VM_GENOME_ORGANIZATION_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
        linkage=_load_genome_organization_plane_config(raw.get("linkage")),
        ownership=_load_genome_organization_plane_config(raw.get("ownership")),
    )


def _load_founder_initialization_config(raw: Any) -> SubjectVMFounderInitializationConfig:
    if raw is None:
        return SubjectVMFounderInitializationConfig()
    if not isinstance(raw, Mapping):
        raise ValueError("subject_vm.founder_initialization must be an object")
    allowed = {"schema", "enabled"}
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm.founder_initialization fields: {unknown}")
    return SubjectVMFounderInitializationConfig(
        schema=str(raw.get("schema", SUBJECT_VM_FOUNDER_INITIALIZATION_DISABLED_SCHEMA)),
        enabled=bool(raw.get("enabled", False)),
    )


def load_subject_vm_config(raw: Mapping[str, Any] | None) -> SubjectVMConfig:
    """Parse an optional Subject VM section without inventing legacy fields."""
    if raw is None:
        return SubjectVMConfig()
    _scan_forbidden_keys(raw)
    allowed = {
        "enabled",
        "schema",
        "node_state_width",
        "inherit_structure_on_birth",
        "regions",
        "activation",
        "trace",
        "eligibility",
        "association",
        "modulation",
        "target_binding",
        "update_safety",
        "transaction",
        "live_write",
        "evaluation",
        "thought_event",
        "founder_initialization",
        "topology_evolution",
        "node_local_mutation_linkage",
        "genome_organization",
        "feedback_ingress",
        "feedback_plasticity",
        "interaction_event_reception",
        "signal_projection",
        "epistemic_readback",
        "signal_target_projection",
        "structured_operation_field_readout",
        "prediction",
    }
    unknown = sorted(set(raw) - allowed)
    if unknown:
        raise ValueError(f"unknown subject_vm configuration fields: {unknown}")
    region_values = raw.get("regions", ())
    if not isinstance(region_values, (list, tuple)):
        raise ValueError("subject_vm.regions must be a list")
    regions: list[SubjectVMRegionConfig] = []
    for index, item in enumerate(region_values):
        if not isinstance(item, Mapping):
            raise ValueError(f"subject_vm.regions[{index}] must be an object")
        allowed_region = {"name", "node_capacity", "edge_capacity", "update_period"}
        unknown_region = sorted(set(item) - allowed_region)
        if unknown_region:
            raise ValueError(
                f"unknown subject_vm.regions[{index}] fields: {unknown_region}"
            )
        try:
            regions.append(
                SubjectVMRegionConfig(
                    name=str(item["name"]),
                    node_capacity=int(item["node_capacity"]),
                    edge_capacity=int(item["edge_capacity"]),
                    update_period=int(item["update_period"]),
                )
            )
        except KeyError as exc:
            raise ValueError(
                f"subject_vm.regions[{index}] is missing {exc.args[0]!r}"
            ) from exc
    cfg = SubjectVMConfig(
        enabled=bool(raw.get("enabled", False)),
        schema=str(raw.get("schema", SUBJECT_VM_DISABLED_SCHEMA)),
        node_state_width=int(raw.get("node_state_width", 0)),
        inherit_structure_on_birth=bool(raw.get("inherit_structure_on_birth", True)),
        regions=tuple(regions),
        activation=_load_activation_config(raw.get("activation")),
        trace=_load_trace_config(raw.get("trace")),
        eligibility=_load_eligibility_config(raw.get("eligibility")),
        association=_load_association_config(raw.get("association")),
        modulation=_load_modulation_config(raw.get("modulation")),
        target_binding=_load_target_binding_config(raw.get("target_binding")),
        update_safety=_load_update_safety_config(raw.get("update_safety")),
        transaction=_load_transaction_config(raw.get("transaction")),
        live_write=_load_live_write_config(raw.get("live_write")),
        evaluation=_load_evaluation_config(raw.get("evaluation")),
        thought_event=_load_thought_event_config(raw.get("thought_event")),
        founder_initialization=_load_founder_initialization_config(raw.get("founder_initialization")),
        topology_evolution=_load_topology_evolution_config(raw.get("topology_evolution")),
        node_local_mutation_linkage=_load_node_local_mutation_linkage_config(raw.get("node_local_mutation_linkage")),
        genome_organization=_load_genome_organization_config(raw.get("genome_organization")),
        feedback_ingress=_load_feedback_ingress_config(raw.get("feedback_ingress")),
        feedback_plasticity=_load_feedback_plasticity_config(raw.get("feedback_plasticity")),
        interaction_event_reception=_load_interaction_event_reception_config(raw.get("interaction_event_reception")),
        signal_projection=_load_signal_projection_config(raw.get("signal_projection")),
        epistemic_readback=_load_epistemic_readback_config(raw.get("epistemic_readback")),
        signal_target_projection=_load_signal_target_projection_config(raw.get("signal_target_projection")),
        structured_operation_field_readout=_load_structured_operation_field_readout_config(
            raw.get("structured_operation_field_readout")
        ),
        prediction=_load_prediction_config(raw.get("prediction")),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _validate_disabled_activation(cfg: SubjectVMActivationConfig) -> None:
    if cfg != SubjectVMActivationConfig():
        raise ValueError("inactive subject_vm activation requires exact disabled defaults")


def _validate_disabled_trace(cfg: SubjectVMTraceConfig) -> None:
    if cfg != SubjectVMTraceConfig():
        raise ValueError("inactive subject_vm trace requires exact disabled defaults")


def _validate_disabled_eligibility(cfg: SubjectVMEligibilityConfig) -> None:
    if cfg != SubjectVMEligibilityConfig():
        raise ValueError(
            "inactive subject_vm eligibility requires exact disabled defaults"
        )


def _validate_disabled_association_fact_read_physical_cost(
    cfg: SubjectVMAssociationFactReadPhysicalCostConfig,
) -> None:
    if cfg != SubjectVMAssociationFactReadPhysicalCostConfig():
        raise ValueError(
            "inactive association fact-read physical cost requires exact disabled defaults"
        )


def _validate_association_fact_read_physical_cost(
    cfg: SubjectVMAssociationFactReadPhysicalCostConfig,
) -> None:
    if cfg.schema != SUBJECT_VM_ASSOCIATION_FACT_COST_SCHEMA or not cfg.enabled:
        raise ValueError(
            "enabled association fact-read physical cost requires the approved schema"
        )
    if cfg.extra_reference_base_cost_units < 0:
        raise ValueError("association extra-reference base cost must be non-negative")
    if cfg.extra_reference_per_coordinate_cost_units < 0:
        raise ValueError("association per-coordinate cost must be non-negative")
    if not (
        cfg.extra_reference_base_cost_units
        or cfg.extra_reference_per_coordinate_cost_units
    ):
        raise ValueError("association fact-read cost must price at least one operation")
    if not 0.0 < float(cfg.energy_per_cost_unit) <= 1.0:
        raise ValueError("association fact-read energy_per_cost_unit must be in (0, 1]")


def _validate_disabled_association(cfg: SubjectVMAssociationConfig) -> None:
    if cfg != SubjectVMAssociationConfig():
        raise ValueError(
            "inactive subject_vm association requires exact disabled defaults"
        )


def _validate_disabled_modulation(cfg: SubjectVMModulationConfig) -> None:
    if cfg != SubjectVMModulationConfig():
        raise ValueError(
            "inactive subject_vm modulation requires exact disabled defaults"
        )


def _validate_disabled_target_binding(cfg: SubjectVMTargetBindingConfig) -> None:
    if cfg != SubjectVMTargetBindingConfig():
        raise ValueError(
            "inactive subject_vm target_binding requires exact disabled defaults"
        )


def _validate_disabled_update_safety(cfg: SubjectVMUpdateSafetyConfig) -> None:
    if cfg != SubjectVMUpdateSafetyConfig():
        raise ValueError(
            "inactive subject_vm update_safety requires exact disabled defaults"
        )


def _validate_disabled_transaction(cfg: SubjectVMTransactionConfig) -> None:
    if cfg != SubjectVMTransactionConfig():
        raise ValueError(
            "inactive subject_vm transaction requires exact disabled defaults"
        )


def _validate_disabled_live_write(cfg: SubjectVMLiveWriteConfig) -> None:
    if cfg != SubjectVMLiveWriteConfig():
        raise ValueError(
            "inactive subject_vm live_write requires exact disabled defaults"
        )


def _validate_disabled_evaluation(cfg: SubjectVMEvaluationConfig) -> None:
    if cfg != SubjectVMEvaluationConfig():
        raise ValueError(
            "inactive subject_vm evaluation requires exact disabled defaults"
        )


def _validate_disabled_thought_event(cfg: SubjectVMThoughtEventConfig) -> None:
    if cfg != SubjectVMThoughtEventConfig():
        raise ValueError(
            "inactive subject_vm thought_event requires exact disabled defaults"
        )


def _validate_disabled_recall_physical_cost(cfg: SubjectVMRecallPhysicalCostConfig) -> None:
    if cfg != SubjectVMRecallPhysicalCostConfig():
        raise ValueError("inactive recall physical coupling requires exact disabled defaults")


def _validate_recall_physical_cost(cfg: SubjectVMRecallPhysicalCostConfig) -> None:
    if cfg.schema != SUBJECT_VM_RECALL_PHYSICAL_COST_SCHEMA or not cfg.enabled:
        raise ValueError("enabled recall physical coupling requires the approved T13 schema")
    if not 0.0 < float(cfg.energy_per_cost_unit) <= 1.0:
        raise ValueError("recall physical energy_per_cost_unit must be in (0, 1]")
    if not any((cfg.include_structure_maintenance, cfg.include_search, cfg.include_read, cfg.include_ingress)):
        raise ValueError("recall physical coupling must include at least one cost component")


def _validate_disabled_recall_structure_cost(cfg: SubjectVMRecallStructureCostConfig) -> None:
    if cfg != SubjectVMRecallStructureCostConfig():
        raise ValueError("inactive recall phenotype cost requires exact disabled defaults")


def _validate_recall_structure_cost(cfg: SubjectVMRecallStructureCostConfig) -> None:
    if cfg.schema != SUBJECT_VM_RECALL_STRUCTURE_COST_SCHEMA or not cfg.enabled:
        raise ValueError("enabled recall phenotype cost requires the approved T12 schema")
    if not 0.0 < cfg.gate_quantum <= 64.0:
        raise ValueError("recall phenotype gate_quantum must be in (0, 64]")
    if not 0.0 < cfg.edge_gate_quantum <= 64.0:
        raise ValueError("recall phenotype edge_gate_quantum must be in (0, 64]")
    if not 0.0 < cfg.bandwidth_quantum <= 64.0:
        raise ValueError("recall phenotype bandwidth_quantum must be in (0, 64]")
    costs = (
        cfg.active_path_base_cost_units, cfg.ingress_coordinate_cost_units,
        cfg.gate_quantum_cost_units, cfg.routed_edge_base_cost_units,
        cfg.edge_gate_quantum_cost_units, cfg.bandwidth_quantum_cost_units,
        cfg.cross_region_edge_cost_units, cfg.neutralized_path_cost_units,
        cfg.neutralized_edge_cost_units,
    )
    if any(int(value) < 0 or int(value) > 1_000_000 for value in costs):
        raise ValueError("recall phenotype costs must be in [0, 1000000]")
    if cfg.physical_coupling.enabled:
        _validate_recall_physical_cost(cfg.physical_coupling)
    else:
        _validate_disabled_recall_physical_cost(cfg.physical_coupling)


def _validate_disabled_recall_structure_evolution(
    cfg: SubjectVMRecallStructureEvolutionConfig,
) -> None:
    if cfg != SubjectVMRecallStructureEvolutionConfig():
        raise ValueError(
            "inactive subject_vm recall structure evolution requires exact disabled defaults"
        )


def _validate_recall_structure_evolution(
    cfg: SubjectVMRecallStructureEvolutionConfig,
) -> None:
    if cfg.schema != SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_SCHEMA or not cfg.enabled:
        raise ValueError(
            "enabled subject_vm recall structure evolution requires the approved T9 schema"
        )
    for name, value in (
        ("mutation_probability", cfg.mutation_probability),
        ("port_mutation_probability", cfg.port_mutation_probability),
        ("gate_mutation_probability", cfg.gate_mutation_probability),
        ("routing_mutation_probability", cfg.routing_mutation_probability),
    ):
        if not 0.0 <= float(value) <= 1.0:
            raise ValueError(f"subject_vm recall structure {name} must be in [0, 1]")
    if not 0.0 < float(cfg.gate_mutation_std) <= 64.0:
        raise ValueError("subject_vm recall structure gate_mutation_std must be in (0, 64]")
    if not (-64.0 <= float(cfg.gate_min) < float(cfg.gate_max) <= 64.0):
        raise ValueError("subject_vm recall structure gate bounds must satisfy -64 <= min < max <= 64")
    costs = (
        cfg.birth_mutation_base_cost_units,
        cfg.birth_mutation_per_field_cost_units,
        cfg.maintenance_per_active_path_tick_cost_units,
        cfg.maintenance_per_routed_edge_tick_cost_units,
    )
    if any(int(value) < 0 or int(value) > 1_000_000 for value in costs):
        raise ValueError("subject_vm recall structure count-only costs must be in [0, 1000000]")
    if cfg.phenotype_cost.enabled:
        _validate_recall_structure_cost(cfg.phenotype_cost)
    else:
        _validate_disabled_recall_structure_cost(cfg.phenotype_cost)


def _validate_disabled_thought_event_recall(
    cfg: SubjectVMThoughtEventRecallConfig,
) -> None:
    if cfg != SubjectVMThoughtEventRecallConfig():
        raise ValueError(
            "inactive subject_vm thought_event recall requires exact disabled defaults"
        )


def _validate_disabled_recall_request_emission(
    cfg: SubjectVMRecallRequestEmissionConfig,
) -> None:
    if cfg != SubjectVMRecallRequestEmissionConfig():
        raise ValueError(
            "inactive subject_vm recall request emission requires exact disabled defaults"
        )


def _validate_recall_request_emission(
    cfg: SubjectVMRecallRequestEmissionConfig,
    *,
    recall: SubjectVMThoughtEventRecallConfig,
    trace: SubjectVMTraceConfig,
) -> None:
    if not cfg.enabled or cfg.schema not in {
        SUBJECT_VM_RECALL_REQUEST_EMISSION_GRAPH_TOKEN_SCHEMA,
        SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
        SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_ADDRESSED_OPERATION_SCHEMA,
    }:
        raise ValueError(
            "enabled subject_vm recall request emission requires approved graph-token schema"
        )
    if recall.schema not in {
        SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
        SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
    }:
        raise ValueError(
            "graph-token recall request emission requires latent-token Shared Recall schema"
        )
    ordered = cfg.schema in {
        SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
        SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_ADDRESSED_OPERATION_SCHEMA,
    }
    request_port = int(cfg.request_token_port)
    if ordered:
        if request_port != -1 or float(cfg.request_threshold) != 0.0:
            raise ValueError(
                "ordered cognition operation emission cannot configure request control/threshold"
            )
    else:
        if not 0 <= request_port < int(trace.token_width):
            raise ValueError(
                "subject_vm recall request emission request_token_port is outside token width"
            )
        if not 0.0 < float(cfg.request_threshold) <= float(trace.token_clip):
            raise ValueError(
                "subject_vm recall request emission request_threshold must be in (0, token_clip]"
            )
    ports = tuple(int(value) for value in cfg.query_token_ports)
    if not ports:
        raise ValueError(
            "subject_vm recall request emission requires at least one query token port"
        )
    reserved = 0 if ordered else 1
    if len(ports) > min(16, int(trace.token_width) - reserved):
        raise ValueError("subject_vm recall request emission query token ports exceed bounded width")
    if len(set(ports)) != len(ports):
        raise ValueError("subject_vm recall request emission query token ports must be unique")
    if not ordered and request_port in ports:
        raise ValueError("subject_vm recall request control port must be excluded from query coordinates")
    if any(port < 0 or port >= int(trace.token_width) for port in ports):
        raise ValueError("subject_vm recall request emission query token port is outside token width")


def _validate_disabled_recall_request_carry(cfg: SubjectVMRecallRequestCarryConfig) -> None:
    if cfg != SubjectVMRecallRequestCarryConfig():
        raise ValueError(
            "inactive subject_vm recall request carry requires exact disabled defaults"
        )


def _validate_recall_request_carry(
    cfg: SubjectVMRecallRequestCarryConfig,
    *,
    recall: SubjectVMThoughtEventRecallConfig,
) -> None:
    if not cfg.enabled:
        raise ValueError(
            "enabled subject_vm recall request carry requires approved next-activation schema"
        )
    if cfg.schema not in {
        SUBJECT_VM_RECALL_REQUEST_CARRY_NEXT_ACTIVATION_SCHEMA,
        SUBJECT_VM_RECALL_REQUEST_CARRY_EVIDENCE_LIFECYCLE_SCHEMA,
    }:
        raise ValueError(
            "enabled subject_vm recall request carry requires approved next-activation schema"
        )
    if (
        not recall.request_emission.enabled
        or recall.request_emission.schema
        != SUBJECT_VM_RECALL_REQUEST_EMISSION_GRAPH_TOKEN_SCHEMA
    ):
        raise ValueError("recall request carry requires graph-token request emission")
    if recall.schema not in {
        SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
        SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
    }:
        raise ValueError("recall request carry requires latent-token Shared Recall schema")
    if int(cfg.max_age_ticks) != 1:
        raise ValueError("next-activation recall request carry max_age_ticks is frozen at 1")
    if not bool(cfg.exclude_source_event):
        raise ValueError("next-activation recall request carry requires source-event exclusion")
    if cfg.schema == SUBJECT_VM_RECALL_REQUEST_CARRY_NEXT_ACTIVATION_SCHEMA:
        if int(cfg.exclusion_history_capacity) != 0 or int(cfg.exclusion_history_cost_units) != 0:
            raise ValueError(
                "legacy next-activation recall request carry cannot configure exclusion history"
            )
        return
    if recall.schema != SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA:
        raise ValueError(
            "evidence lifecycle carry requires bounded multi-evidence recall"
        )
    capacity = int(cfg.exclusion_history_capacity)
    if not 1 <= capacity <= SUBJECT_VM_RECALL_EXCLUSION_HISTORY_MAX_CAPACITY:
        raise ValueError(
            "evidence lifecycle exclusion history capacity must be in [1, 16]"
        )
    cost = int(cfg.exclusion_history_cost_units)
    if not 0 <= cost <= 1_000_000:
        raise ValueError(
            "evidence lifecycle exclusion history cost units must be in [0, 1000000]"
        )


def _validate_disabled_cognitive_microstep(cfg: SubjectVMCognitiveMicrostepConfig) -> None:
    if cfg != SubjectVMCognitiveMicrostepConfig():
        raise ValueError("inactive subject_vm cognitive microstep requires exact disabled defaults")


def _validate_cognitive_microstep(
    cfg: SubjectVMCognitiveMicrostepConfig, *, recall: SubjectVMThoughtEventRecallConfig, thought_event: SubjectVMThoughtEventConfig
) -> None:
    if cfg.schema not in {
        SUBJECT_VM_COGNITIVE_MICROSTEP_SCHEMA,
        SUBJECT_VM_COGNITIVE_MICROSTEP_ORDERED_BUDGET_SCHEMA,
    } or not cfg.enabled:
        raise ValueError("enabled subject_vm cognitive microstep requires approved bounded schema")
    ordered_emission = {
        SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
        SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_ADDRESSED_OPERATION_SCHEMA,
    }
    if cfg.schema == SUBJECT_VM_COGNITIVE_MICROSTEP_ORDERED_BUDGET_SCHEMA:
        emission_matches = recall.request_emission.schema in ordered_emission
    else:
        emission_matches = (
            recall.request_emission.schema
            == SUBJECT_VM_RECALL_REQUEST_EMISSION_GRAPH_TOKEN_SCHEMA
        )
    if not recall.request_emission.enabled or not emission_matches:
        raise ValueError("cognitive microstep emission schema does not match scheduler schema")
    if recall.schema not in {
        SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
        SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
    }:
        raise ValueError("cognitive microstep requires latent-token Shared Recall schema")
    if not 1 <= int(cfg.max_microsteps) <= 4:
        raise ValueError("cognitive microstep max_microsteps must be in [1, 4]")
    if not bool(cfg.exclude_previous_recalled_event):
        raise ValueError("cognitive microstep requires previous-recalled-event exclusion")
    if bool(cfg.persist_intermediate_thought_events):
        if cfg.intermediate_thought_event_schema != SUBJECT_VM_INTERMEDIATE_THOUGHT_EVENT_SCHEMA:
            raise ValueError("intermediate microstep ThoughtEvent persistence requires approved ordered schema")
        if int(thought_event.max_parent_count) < 2:
            raise ValueError("intermediate microstep ThoughtEvent persistence requires max_parent_count >= 2")
        if int(thought_event.capacity_per_subject) < int(cfg.max_microsteps) + 2:
            raise ValueError("intermediate microstep ThoughtEvent persistence requires capacity for bounded internal chain")
    elif cfg.intermediate_thought_event_schema != SUBJECT_VM_INTERMEDIATE_THOUGHT_EVENT_DISABLED_SCHEMA:
        raise ValueError("disabled intermediate microstep ThoughtEvent persistence requires disabled schema")


def _validate_thought_event_recall(
    cfg: SubjectVMThoughtEventRecallConfig,
    *,
    thought_event: SubjectVMThoughtEventConfig,
    trace: SubjectVMTraceConfig,
) -> None:
    if cfg.schema not in {
        SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
        SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_SCHEMA,
        SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_MULTI_INGRESS_SCHEMA,
        SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
        SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
    } or not cfg.enabled:
        raise ValueError(
            "enabled subject_vm thought_event recall requires an approved recall schema"
        )
    if cfg.content_mode not in SUBJECT_VM_THOUGHT_EVENT_RECALL_CONTENT_MODES:
        raise ValueError("subject_vm thought_event recall content_mode is unsupported")
    if cfg.min_age_ticks != 1:
        raise ValueError("subject_vm thought_event recall min_age_ticks is frozen at 1")
    if cfg.schema in {
        SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
        SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_SCHEMA,
    }:
        if cfg.max_ingress_paths != 1:
            raise ValueError("legacy T3/PRED-CTX0 recall supports exactly one ingress path")
        if float(cfg.query_similarity_threshold) != 0.0:
            raise ValueError("legacy recall requires zero latent-token query threshold")
    else:
        maximum = min(16, int(trace.token_width))
        if not 2 <= int(cfg.max_ingress_paths) <= maximum:
            raise ValueError(
                "bounded multi-coordinate recall max_ingress_paths must be in "
                f"[2, {maximum}]"
            )
        if (
            cfg.schema
            not in {
                SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
                SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
            }
            and float(cfg.query_similarity_threshold) != 0.0
        ):
            raise ValueError("fact-addressed multi-coordinate recall requires zero latent-token query threshold")
        if (
            cfg.schema
            in {
                SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
                SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
            }
            and not 0.0 <= float(cfg.query_similarity_threshold) <= 1.0
        ):
            raise ValueError("latent-token recall query similarity threshold must be in [0, 1]")
    k = int(cfg.multi_evidence_max_results)
    if k < 0 or k > 4:
        raise ValueError("subject_vm multi_evidence_max_results must be in [0, 4]")
    if k > 0 and cfg.schema != SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA:
        raise ValueError(
            "multi_evidence_max_results requires the bounded multi-evidence schema"
        )
    if cfg.schema == SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA and k < 1:
        raise ValueError(
            "bounded multi-evidence recall requires multi_evidence_max_results in [1, 4]"
        )
    if (
        cfg.schema == SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA
        and int(thought_event.max_parent_count) < k
    ):
        raise ValueError(
            "bounded multi-evidence recall requires parent capacity >= configured K"
        )
    if cfg.schema == SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA:
        if float(cfg.query_similarity_threshold) < 0.0 or float(cfg.query_similarity_threshold) > 1.0:
            raise ValueError("multi-evidence query similarity threshold must be in [0, 1]")
    if cfg.request_emission.enabled:
        _validate_recall_request_emission(
            cfg.request_emission, recall=cfg, trace=trace
        )
    else:
        _validate_disabled_recall_request_emission(cfg.request_emission)
    if cfg.request_carry.enabled:
        _validate_recall_request_carry(cfg.request_carry, recall=cfg)
    else:
        _validate_disabled_recall_request_carry(cfg.request_carry)
    if cfg.cognitive_microstep.enabled:
        _validate_cognitive_microstep(cfg.cognitive_microstep, recall=cfg, thought_event=thought_event)
    else:
        _validate_disabled_cognitive_microstep(cfg.cognitive_microstep)
    if thought_event.max_parent_count < 1:
        raise ValueError("thought_event recall requires parent DAG capacity")
    if trace.token_width <= 0:
        raise ValueError("thought_event recall requires a positive token width")
    costs = (
        cfg.search_per_slot_cost_units,
        cfg.read_base_cost_units,
        cfg.read_per_coordinate_cost_units,
        cfg.ingress_per_path_cost_units,
    )
    if any(int(value) < 0 or int(value) > 1_000_000 for value in costs):
        raise ValueError(
            "subject_vm thought_event recall count-only costs must be in [0, 1000000]"
        )
    if cfg.structure_evolution.enabled:
        _validate_recall_structure_evolution(cfg.structure_evolution)
    else:
        _validate_disabled_recall_structure_evolution(cfg.structure_evolution)


def _validate_thought_event(
    cfg: SubjectVMThoughtEventConfig,
    *,
    trace: SubjectVMTraceConfig,
    feedback_ingress: SubjectVMFeedbackIngressConfig | None = None,
) -> None:
    if cfg.schema != SUBJECT_VM_THOUGHT_EVENT_SCHEMA or not cfg.enabled:
        raise ValueError(
            "enabled subject_vm thought_event requires the approved T1 schema"
        )
    if trace.schema != SUBJECT_VM_TRACE_SCHEMA or trace.token_width <= 0:
        raise ValueError("subject_vm thought_event requires enabled token trace")
    if not 1 <= cfg.capacity_per_subject <= 65535:
        raise ValueError(
            "subject_vm thought_event capacity_per_subject must be in [1, 65535]"
        )
    if not 1 <= cfg.max_parent_count <= min(8, cfg.capacity_per_subject):
        raise ValueError(
            "subject_vm thought_event max_parent_count must be in [1, min(8, capacity)]"
        )
    if not 1 <= cfg.retention_ticks <= 2_147_483_647:
        raise ValueError(
            "subject_vm thought_event retention_ticks must be in [1, 2147483647]"
        )
    costs = (
        cfg.emission_base_cost_units,
        cfg.emission_per_coordinate_cost_units,
        cfg.parent_link_cost_units,
        cfg.retention_per_event_tick_cost_units,
    )
    if any(int(value) < 0 or int(value) > 1_000_000 for value in costs):
        raise ValueError(
            "subject_vm thought_event count-only costs must be in [0, 1000000]"
        )
    if cfg.recall.enabled:
        _validate_thought_event_recall(cfg.recall, thought_event=cfg, trace=trace)
        if cfg.recall.schema == SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA:
            required_parent_count = int(cfg.recall.multi_evidence_max_results)
            micro_cfg = cfg.recall.cognitive_microstep
            if bool(micro_cfg.enabled and micro_cfg.persist_intermediate_thought_events):
                required_parent_count += 1
            if feedback_ingress is not None and subject_vm_recalled_prediction_error_ingress_enabled(
                feedback_ingress
            ):
                required_parent_count += 1
            if int(cfg.max_parent_count) < required_parent_count:
                raise ValueError(
                    "bounded multi-evidence recall requires parent capacity for selected events and enabled sidecar parents"
                )
    else:
        _validate_disabled_thought_event_recall(cfg.recall)


def _validate_thought_event_extension(cfg: SubjectVMConfig) -> None:
    if cfg.thought_event_enabled:
        if not cfg.enabled or not cfg.trace_enabled:
            raise ValueError(
                "subject_vm thought_event requires enabled Stage-3-or-later Subject VM"
            )
        _validate_thought_event(
            cfg.thought_event,
            trace=cfg.trace,
            feedback_ingress=cfg.feedback_ingress,
        )
    else:
        _validate_disabled_thought_event(cfg.thought_event)


def _validate_activation(cfg: SubjectVMActivationConfig) -> None:
    if cfg.schema != SUBJECT_VM_ACTIVATION_SCHEMA:
        raise ValueError(
            f"active subject_vm requires activation schema {SUBJECT_VM_ACTIVATION_SCHEMA!r}"
        )
    if cfg.input_port_schema not in {
        SUBJECT_VM_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_WORKING_SET_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_CANDIDATE_RESULT_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_RESULT_INPUT_PORT_SCHEMA,
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_ADDRESS_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_ANCESTRY_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_RELATION_CONTEXT_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_INPUT_PORT_SCHEMA,
            SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
        }:
        raise ValueError(
            "active subject_vm requires input ports from an approved objective schema"
        )
    if cfg.output_port_schema != SUBJECT_VM_OUTPUT_PORT_SCHEMA:
        raise ValueError(
            f"active subject_vm requires output ports {SUBJECT_VM_OUTPUT_PORT_SCHEMA!r}"
        )
    if not 0.0 < cfg.activation_clip <= 64.0:
        raise ValueError("subject_vm activation_clip must be in (0, 64]")
    if not 0.0 < cfg.output_clip <= 64.0:
        raise ValueError("subject_vm output_clip must be in (0, 64]")
    if cfg.epistemic_ingress.enabled:
        if cfg.epistemic_ingress.schema != SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA:
            raise ValueError("enabled SubjectVM epistemic ingress requires approved schema")
    elif cfg.epistemic_ingress != SubjectVMEpistemicIngressConfig():
        raise ValueError("disabled SubjectVM epistemic ingress requires exact defaults")
    if cfg.input_port_schema == SUBJECT_VM_INPUT_PORT_SCHEMA:
        if (
            int(cfg.entity_reference_capacity) != 0
            or int(cfg.relation_reference_capacity) != 0
            or int(cfg.reference_retention_ticks) != 0
            or int(cfg.objective_item_capacity) != 0
            or tuple(cfg.entity_reference_token_ports)
            or tuple(cfg.relation_reference_token_ports)
            or tuple(cfg.objective_item_reference_token_ports)
        ):
            raise ValueError(
                "legacy subject_vm input ports require disabled entity/relation references"
            )
        if cfg.pre_mask_candidate_evaluation_enabled and not subject_vm_candidate_route_enabled(cfg):
            raise ValueError(
                "pre-mask candidate evaluation requires the candidate production route"
            )
        return
    if not 2 <= int(cfg.entity_reference_capacity) <= 16:
        raise ValueError("entity reference capacity must be in [2, 16]")
    if not 1 <= int(cfg.relation_reference_capacity) <= 32:
        raise ValueError("relation reference capacity must be in [1, 32]")
    if not 1 <= int(cfg.reference_retention_ticks) <= 65535:
        raise ValueError("reference retention ticks must be in [1, 65535]")
    if subject_vm_objective_item_input_enabled(cfg) and not 1 <= int(cfg.objective_item_capacity) <= 32:
        raise ValueError("objective item capacity must be in [1, 32] when enabled")
    if not subject_vm_objective_item_input_enabled(cfg) and int(cfg.objective_item_capacity) != 0:
        raise ValueError("objective item capacity requires the objective-item input schema")
    if not subject_vm_objective_item_input_enabled(cfg) and tuple(
        cfg.objective_item_reference_token_ports
    ):
        raise ValueError("objective item reference ports require the objective-item input schema")
    if subject_vm_objective_item_input_enabled(cfg) and tuple(
        cfg.objective_item_reference_token_ports
    ) and len(tuple(cfg.objective_item_reference_token_ports)) != int(
        cfg.objective_item_capacity
    ):
        raise ValueError("objective item reference ports must match item capacity")
    if len(tuple(cfg.entity_reference_token_ports)) != int(
        cfg.entity_reference_capacity
    ):
        raise ValueError("entity reference token ports must match entity capacity")
    if len(tuple(cfg.relation_reference_token_ports)) != int(
        cfg.relation_reference_capacity
    ):
        raise ValueError("relation reference token ports must match relation capacity")
    if cfg.pre_mask_candidate_evaluation_enabled and not subject_vm_candidate_route_enabled(cfg):
        raise ValueError(
            "pre-mask candidate evaluation requires the candidate production route"
        )


def _validate_entity_relation_working_set(cfg: SubjectVMConfig) -> None:
    activation = cfg.activation
    if not cfg.entity_relation_working_set_enabled:
        return
    if not cfg.trace_enabled or int(cfg.trace.token_width) <= 0:
        raise ValueError("entity/relation working set requires graph token trace")
    entity_ports = tuple(int(value) for value in activation.entity_reference_token_ports)
    relation_ports = tuple(
        int(value) for value in activation.relation_reference_token_ports
    )
    item_ports = tuple(
        int(value) for value in activation.objective_item_reference_token_ports
    )
    all_ports = entity_ports + relation_ports + item_ports
    if len(set(all_ports)) != len(all_ports):
        raise ValueError("entity/relation reference token ports must be disjoint")
    if any(value < 0 or value >= int(cfg.trace.token_width) for value in all_ports):
        raise ValueError("entity/relation reference token port is outside token width")
    recall = cfg.thought_event.recall
    if (
        not recall.request_emission.enabled
        or recall.request_emission.schema
        not in {
            SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
            SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_ADDRESSED_OPERATION_SCHEMA,
        }
        or not recall.cognitive_microstep.enabled
        or recall.cognitive_microstep.schema
        != SUBJECT_VM_COGNITIVE_MICROSTEP_ORDERED_BUDGET_SCHEMA
    ):
        raise ValueError(
            "entity/relation working set requires ordered cognition operation scheduling"
        )


def _validate_trace(cfg: SubjectVMTraceConfig) -> None:
    if cfg.schema != SUBJECT_VM_TRACE_SCHEMA:
        raise ValueError(
            f"Stage-3 subject_vm requires trace schema {SUBJECT_VM_TRACE_SCHEMA!r}"
        )
    if cfg.event_schema != SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA:
        raise ValueError(
            "Stage-3 subject_vm requires the approved objective event schema"
        )
    if not 1 <= cfg.token_width <= 64:
        raise ValueError("subject_vm trace token_width must be in [1, 64]")
    if not 0.0 < cfg.token_clip <= 64.0:
        raise ValueError("subject_vm trace token_clip must be in (0, 64]")
    if not 1 <= cfg.capacity_per_subject <= 65535:
        raise ValueError("subject_vm trace capacity_per_subject must be in [1, 65535]")
    if not 1 <= cfg.retention_ticks <= 2**31 - 1:
        raise ValueError("subject_vm trace retention_ticks must be positive")


def _validate_eligibility(cfg: SubjectVMEligibilityConfig) -> None:
    if cfg.schema != SUBJECT_VM_ELIGIBILITY_SCHEMA:
        raise ValueError(
            f"Stage-3B subject_vm requires eligibility schema {SUBJECT_VM_ELIGIBILITY_SCHEMA!r}"
        )
    if not 0.0 <= cfg.decay < 1.0:
        raise ValueError("subject_vm eligibility decay must be in [0, 1)")
    if not 0.0 < cfg.clip <= 64.0:
        raise ValueError("subject_vm eligibility clip must be in (0, 64]")
    if not 1 <= cfg.max_age_ticks <= 65535:
        raise ValueError("subject_vm eligibility max_age_ticks must be in [1, 65535]")
    if cfg.temporal_basis_schema not in {
        SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_SCALAR_SCHEMA,
        SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA,
    }:
        raise ValueError("subject_vm eligibility temporal_basis_schema is unsupported")
    if cfg.temporal_basis_schema == SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_SCALAR_SCHEMA:
        if cfg.temporal_mix_clip != 0.0:
            raise ValueError("scalar subject_vm eligibility requires temporal_mix_clip=0")
    elif not 0.0 < cfg.temporal_mix_clip <= 8.0:
        raise ValueError("dual-basis subject_vm eligibility temporal_mix_clip must be in (0, 8]")
    if cfg.policy_decision_schema not in {
        SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_DISABLED_SCHEMA,
        SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA,
        SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
    }:
        raise ValueError("subject_vm policy-decision eligibility schema is unsupported")
    if cfg.canonical_decision_ancestry_carrier_schema not in {
        SUBJECT_VM_CANONICAL_DECISION_ANCESTRY_CARRIER_DISABLED_SCHEMA,
        SUBJECT_VM_CANONICAL_DECISION_ANCESTRY_CARRIER_SCHEMA,
    }:
        raise ValueError("subject_vm canonical decision ancestry carrier schema is unsupported")
    if (
        cfg.canonical_decision_ancestry_carrier_schema
        == SUBJECT_VM_CANONICAL_DECISION_ANCESTRY_CARRIER_SCHEMA
        and cfg.policy_decision_schema
        != SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA
    ):
        raise ValueError(
            "canonical decision ancestry carrier requires sampled-policy causal ancestry"
        )


def _validate_association(
    cfg: SubjectVMAssociationConfig, *, trace: SubjectVMTraceConfig, eligibility: SubjectVMEligibilityConfig
) -> None:
    if cfg.schema != SUBJECT_VM_ASSOCIATION_SCHEMA:
        raise ValueError(
            f"Stage-3B-2 subject_vm requires association schema {SUBJECT_VM_ASSOCIATION_SCHEMA!r}"
        )
    if not 0 <= cfg.request_token_port < trace.token_width:
        raise ValueError("subject_vm association request_token_port is outside token width")
    if not 0.0 < cfg.request_threshold <= trace.token_clip:
        raise ValueError(
            "subject_vm association request_threshold must be in (0, token_clip]"
        )
    if not -1.0 <= cfg.similarity_threshold <= 1.0:
        raise ValueError(
            "subject_vm association similarity_threshold must be in [-1, 1]"
        )
    if cfg.min_delay_ticks < 1:
        raise ValueError("subject_vm association min_delay_ticks must be at least 1")
    if cfg.max_delay_ticks < cfg.min_delay_ticks:
        raise ValueError(
            "subject_vm association max_delay_ticks must be >= min_delay_ticks"
        )
    if cfg.max_delay_ticks > trace.retention_ticks:
        raise ValueError(
            "subject_vm association horizon cannot exceed trace retention"
        )
    if cfg.max_delay_ticks > eligibility.max_age_ticks:
        raise ValueError(
            "subject_vm association horizon cannot exceed local eligibility horizon"
        )
    if cfg.fact_read_physical_cost.enabled:
        _validate_association_fact_read_physical_cost(cfg.fact_read_physical_cost)
    else:
        _validate_disabled_association_fact_read_physical_cost(
            cfg.fact_read_physical_cost
        )


def _validate_modulation(
    cfg: SubjectVMModulationConfig,
    *,
    trace: SubjectVMTraceConfig,
    association: SubjectVMAssociationConfig,
) -> None:
    if cfg.schema != SUBJECT_VM_MODULATION_SCHEMA:
        raise ValueError(
            f"Stage-3B-3 subject_vm requires modulation schema {SUBJECT_VM_MODULATION_SCHEMA!r}"
        )
    if not 0 <= cfg.request_token_port < trace.token_width:
        raise ValueError("subject_vm modulation request_token_port is outside token width")
    if not 0.0 < cfg.request_threshold <= trace.token_clip:
        raise ValueError(
            "subject_vm modulation request_threshold must be in (0, token_clip]"
        )
    if cfg.fact_weight_start_port < 0:
        raise ValueError("subject_vm modulation fact_weight_start_port must be non-negative")
    fact_ports = set(
        range(
            cfg.fact_weight_start_port,
            cfg.fact_weight_start_port + SUBJECT_VM_MODULATION_FACT_WIDTH,
        )
    )
    if not fact_ports or max(fact_ports) >= trace.token_width:
        raise ValueError("subject_vm modulation fact-weight block exceeds token width")
    if cfg.target_weight_start_port < 0:
        raise ValueError("subject_vm modulation target_weight_start_port must be non-negative")
    target_ports = set(
        range(
            cfg.target_weight_start_port,
            cfg.target_weight_start_port + SUBJECT_VM_MODULATION_TARGET_WIDTH,
        )
    )
    if not target_ports or max(target_ports) >= trace.token_width:
        raise ValueError("subject_vm modulation target-weight block exceeds token width")
    control_ports = {int(cfg.request_token_port)} | fact_ports | target_ports
    if len(control_ports) != 1 + len(fact_ports) + len(target_ports):
        raise ValueError("subject_vm modulation token controls must not overlap")
    if int(association.request_token_port) in control_ports:
        raise ValueError(
            "subject_vm association and modulation control ports must not overlap"
        )
    if not 0.0 < cfg.proposal_clip <= 64.0:
        raise ValueError("subject_vm modulation proposal_clip must be in (0, 64]")


def _validate_target_binding(
    cfg: SubjectVMTargetBindingConfig, *, eligibility: SubjectVMEligibilityConfig
) -> None:
    if cfg.schema != SUBJECT_VM_TARGET_BINDING_SCHEMA:
        raise ValueError(
            f"Stage-3C-1 subject_vm requires target binding schema {SUBJECT_VM_TARGET_BINDING_SCHEMA!r}"
        )
    if not 0.0 < cfg.min_abs_eligibility <= eligibility.clip:
        raise ValueError(
            "subject_vm target_binding min_abs_eligibility must be in (0, eligibility.clip]"
        )


def _validate_update_safety(cfg: SubjectVMUpdateSafetyConfig) -> None:
    if cfg.schema != SUBJECT_VM_UPDATE_SAFETY_SCHEMA:
        raise ValueError(
            f"Stage-3C-2 subject_vm requires update safety schema {SUBJECT_VM_UPDATE_SAFETY_SCHEMA!r}"
        )
    if not 0.0 < cfg.step_scale <= 64.0:
        raise ValueError("subject_vm update_safety step_scale must be in (0, 64]")
    if not 0.0 < cfg.min_abs_delta <= 64.0:
        raise ValueError("subject_vm update_safety min_abs_delta must be in (0, 64]")
    width = SUBJECT_VM_MODULATION_TARGET_WIDTH
    if len(cfg.family_delta_clip) != width:
        raise ValueError("subject_vm update_safety family_delta_clip width mismatch")
    if len(cfg.parameter_lower_bounds) != width or len(cfg.parameter_upper_bounds) != width:
        raise ValueError("subject_vm update_safety parameter bound width mismatch")
    values = (
        *cfg.family_delta_clip,
        *cfg.parameter_lower_bounds,
        *cfg.parameter_upper_bounds,
        cfg.event_l1_budget,
    )
    if any(not -64.0 <= float(value) <= 64.0 for value in values):
        raise ValueError("subject_vm update_safety bounds must be finite in [-64, 64]")
    if any(float(value) <= 0.0 for value in cfg.family_delta_clip):
        raise ValueError("subject_vm update_safety family delta clips must be positive")
    if cfg.min_abs_delta > min(cfg.family_delta_clip):
        raise ValueError("subject_vm update_safety min_abs_delta exceeds a family clip")
    if not 0.0 < cfg.event_l1_budget <= sum(cfg.family_delta_clip):
        raise ValueError(
            "subject_vm update_safety event_l1_budget must be in (0, sum(family_delta_clip)]"
        )
    for low, high, clip in zip(
        cfg.parameter_lower_bounds,
        cfg.parameter_upper_bounds,
        cfg.family_delta_clip,
        strict=True,
    ):
        if not float(low) < float(high):
            raise ValueError("subject_vm update_safety lower bounds must be below upper bounds")
        if float(clip) > float(high) - float(low):
            raise ValueError("subject_vm update_safety family clip exceeds parameter range")
    if cfg.parameter_lower_bounds[5] < 0.0:
        raise ValueError("subject_vm edge bandwidth lower bound cannot be negative")


def _validate_transaction(cfg: SubjectVMTransactionConfig) -> None:
    if cfg.schema != SUBJECT_VM_TRANSACTION_SCHEMA:
        raise ValueError(
            f"Stage-3C-3 subject_vm requires transaction schema {SUBJECT_VM_TRANSACTION_SCHEMA!r}"
        )
    if not 1 <= int(cfg.max_targets_per_event) <= SUBJECT_VM_MODULATION_TARGET_WIDTH:
        raise ValueError(
            "subject_vm transaction max_targets_per_event must be in [1, target width]"
        )
    if not 0 <= int(cfg.base_cost_units) <= 1_000_000:
        raise ValueError("subject_vm transaction base_cost_units must be in [0, 1000000]")
    if not 0 <= int(cfg.per_target_cost_units) <= 1_000_000:
        raise ValueError(
            "subject_vm transaction per_target_cost_units must be in [0, 1000000]"
        )
    maximum = int(cfg.base_cost_units) + int(cfg.max_targets_per_event) * int(
        cfg.per_target_cost_units
    )
    if maximum > 2**32 - 1:
        raise ValueError("subject_vm transaction counted cost exceeds uint32 capacity")


def _validate_live_write(
    cfg: SubjectVMLiveWriteConfig, *, trace: SubjectVMTraceConfig
) -> None:
    if cfg.schema != SUBJECT_VM_LIVE_WRITE_SCHEMA:
        raise ValueError(
            f"Stage-3C-4 subject_vm requires live-write schema {SUBJECT_VM_LIVE_WRITE_SCHEMA!r}"
        )
    if not 1 <= cfg.ledger_capacity_per_subject <= 64:
        raise ValueError("subject_vm live_write ledger_capacity_per_subject must be in [1, 64]")
    if not 1 <= cfg.rollback_after_ticks < trace.retention_ticks:
        raise ValueError("subject_vm live_write rollback_after_ticks must be in [1, retention_ticks)")
    if cfg.trace_capacity_required > trace.capacity_per_subject:
        raise ValueError("subject_vm live_write rollback window exceeds trace ring capacity")
    if not cfg.rollback_after_ticks < cfg.window_ticks <= 2**31 - 1:
        raise ValueError("subject_vm live_write window_ticks must exceed rollback_after_ticks")
    if not 1 <= cfg.max_pending_transactions <= cfg.ledger_capacity_per_subject:
        raise ValueError("subject_vm live_write max_pending_transactions exceeds ledger capacity")
    if not 1 <= cfg.max_applied_targets_per_window <= 65535:
        raise ValueError("subject_vm live_write max_applied_targets_per_window must be in [1, 65535]")
    if not 0.0 < cfg.max_abs_delta_per_window <= 64.0:
        raise ValueError("subject_vm live_write max_abs_delta_per_window must be in (0, 64]")
    costs = (cfg.commit_base_cost_units, cfg.commit_per_target_cost_units, cfg.rollback_base_cost_units, cfg.rollback_per_target_cost_units)
    if any(not 0 <= int(value) <= 1_000_000 for value in costs):
        raise ValueError("subject_vm live_write counted costs must be in [0, 1000000]")


def _validate_evaluation(
    cfg: SubjectVMEvaluationConfig, *, live_write: SubjectVMLiveWriteConfig
) -> None:
    if cfg.schema != SUBJECT_VM_EVALUATION_SCHEMA or not cfg.enabled:
        raise ValueError(
            f"Stage-3C-5 subject_vm requires enabled evaluation schema {SUBJECT_VM_EVALUATION_SCHEMA!r}"
        )
    if not 1 <= cfg.capacity_per_subject <= 64:
        raise ValueError("subject_vm evaluation capacity_per_subject must be in [1, 64]")
    if not 1 <= cfg.observation_ticks < live_write.rollback_after_ticks:
        raise ValueError(
            "subject_vm evaluation observation_ticks must be in [1, rollback_after_ticks)"
        )
    if cfg.control_horizon_ticks != live_write.rollback_after_ticks:
        raise ValueError(
            "subject_vm evaluation control_horizon_ticks must equal rollback_after_ticks"
        )
    if not 0.0 < cfg.fact_clip <= 1_000_000.0:
        raise ValueError("subject_vm evaluation fact_clip must be in (0, 1000000]")
    costs = (cfg.registration_cost_units, cfg.per_observation_cost_units)
    if any(not 0 <= int(value) <= 1_000_000 for value in costs):
        raise ValueError("subject_vm evaluation counted costs must be in [0, 1000000]")


def _validate_topology_evolution(cfg: SubjectVMTopologyEvolutionConfig, *, subject_vm: SubjectVMConfig) -> None:
    if cfg.schema != SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA or not cfg.enabled:
        raise ValueError("enabled subject_vm topology evolution requires the approved SG-06A schema")
    for name in (
        "mutation_probability", "node_expression_probability", "node_operator_probability",
        "node_phase_probability", "node_period_probability", "node_bias_probability",
        "node_input_probability", "node_input_presence_probability", "node_trace_probability", "node_output_probability",
        "node_modulation_probability", "node_structured_operation_field_readout_probability",
        "node_retention_probability",
        "edge_expression_probability", "edge_routing_probability", "edge_parameter_probability",
    ):
        value = float(getattr(cfg, name))
        if not 0.0 <= value <= 1.0:
            raise ValueError(f"subject_vm topology evolution {name} must be in [0, 1]")
    input_address_schema = str(cfg.node_input_address_mutation_schema)
    if input_address_schema not in {
        SUBJECT_VM_INPUT_ADDRESS_MUTATION_LEGACY_FLAT_SCHEMA,
        SUBJECT_VM_INPUT_ADDRESS_MUTATION_SCHEMA_TREE_SCHEMA,
        SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA,
    }:
        raise ValueError("subject_vm topology node input address mutation schema is unsupported")
    input_disable_probability = float(cfg.node_input_disable_probability)
    if not 0.0 <= input_disable_probability <= 1.0:
        raise ValueError("subject_vm topology node input disable probability must be in [0, 1]")
    input_presence_probability = float(cfg.node_input_presence_probability)
    if input_address_schema in {
        SUBJECT_VM_INPUT_ADDRESS_MUTATION_LEGACY_FLAT_SCHEMA,
        SUBJECT_VM_INPUT_ADDRESS_MUTATION_SCHEMA_TREE_SCHEMA,
    } and input_presence_probability != 0.0:
        raise ValueError("legacy-flat/tree-q subject_vm input mutation requires node_input_presence_probability=0")
    if input_address_schema == SUBJECT_VM_INPUT_ADDRESS_MUTATION_LEGACY_FLAT_SCHEMA and input_disable_probability != 0.0:
        raise ValueError("legacy-flat subject_vm input mutation requires node_input_disable_probability=0")
    if input_address_schema == SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA and input_disable_probability != 0.0:
        raise ValueError("operation-factorized subject_vm input mutation requires node_input_disable_probability=0")
    if float(cfg.node_trace_probability) > 0.0:
        if not subject_vm.trace_enabled or int(subject_vm.trace.token_width) <= 0:
            raise ValueError("subject_vm topology node trace mutation requires an enabled trace token surface")
    if float(cfg.node_structured_operation_field_readout_probability) > 0.0:
        if not subject_vm.structured_operation_field_readout.enabled:
            raise ValueError(
                "subject_vm topology structured-field coefficient mutation requires enabled structured operation field readout"
            )
    period_probability = float(cfg.node_period_probability)
    if period_probability > 0.0:
        if not 2 <= int(cfg.max_activation_period) <= 65535:
            raise ValueError("subject_vm topology max_activation_period must be in [2, 65535] when node period mutation is enabled")
    elif int(cfg.max_activation_period) != 0:
        raise ValueError("disabled subject_vm node period mutation requires max_activation_period=0")
    bias_probability = float(cfg.node_bias_probability)
    if bias_probability > 0.0:
        if not 0.0 < float(cfg.bias_mutation_std) <= 64.0:
            raise ValueError("subject_vm topology bias_mutation_std must be in (0, 64]")
        if not -64.0 <= float(cfg.bias_min) < float(cfg.bias_max) <= 64.0:
            raise ValueError("subject_vm topology bias bounds must be ordered in [-64, 64]")
    elif (
        float(cfg.bias_mutation_std) != 0.0
        or float(cfg.bias_min) != 0.0
        or float(cfg.bias_max) != 0.0
    ):
        raise ValueError("disabled subject_vm node bias mutation requires zero bias parameters")
    retention_probability = float(cfg.node_retention_probability)
    if retention_probability > 0.0:
        if not 0.0 < float(cfg.retention_mutation_std) <= 1.0:
            raise ValueError("subject_vm topology retention_mutation_std must be in (0, 1]")
        if not 0.0 <= float(cfg.retention_min) < float(cfg.retention_max) <= 1.0:
            raise ValueError("subject_vm topology retention bounds must satisfy 0 <= min < max <= 1")
    elif (
        float(cfg.retention_mutation_std) != 0.0
        or float(cfg.retention_min) != 0.0
        or float(cfg.retention_max) != 0.0
    ):
        raise ValueError("disabled subject_vm retention mutation requires zero retention parameters")
    if not 0.0 < float(cfg.gate_mutation_std) <= 64.0:
        raise ValueError("subject_vm topology evolution gate_mutation_std must be in (0, 64]")
    if not -64.0 <= float(cfg.gate_min) < float(cfg.gate_max) <= 64.0:
        raise ValueError("subject_vm topology evolution gate bounds must be ordered in [-64, 64]")
    if not 0.0 < float(cfg.bandwidth_mutation_std) <= 64.0:
        raise ValueError("subject_vm topology evolution bandwidth_mutation_std must be in (0, 64]")
    if not 0.0 < float(cfg.bandwidth_min) < float(cfg.bandwidth_max) <= 64.0:
        raise ValueError("subject_vm topology bandwidth bounds must satisfy 0 < min < max <= 64")
    if not 0 <= int(cfg.max_activation_phase) <= 255:
        raise ValueError("subject_vm topology max_activation_phase must be in [0, 255]")
    if not 1 <= int(cfg.max_expressed_nodes) <= int(subject_vm.total_node_capacity):
        raise ValueError("subject_vm topology max_expressed_nodes exceeds node capacity")
    if not 0 <= int(cfg.max_expressed_edges) <= int(subject_vm.total_edge_capacity):
        raise ValueError("subject_vm topology max_expressed_edges exceeds edge capacity")
    if int(cfg.max_expressed_edges) > 0 and int(cfg.max_expressed_nodes) < 1:
        raise ValueError("subject_vm topology edges require positive node bound")
    for name in ("birth_mutation_base_cost_units", "birth_mutation_per_field_cost_units"):
        value = int(getattr(cfg, name))
        if not 0 <= value <= 1_000_000:
            raise ValueError(f"subject_vm topology {name} must be in [0, 1000000]")
    physical = cfg.physical_cost
    if physical.enabled:
        if physical.schema != SUBJECT_VM_TOPOLOGY_PHYSICAL_COST_SCHEMA:
            raise ValueError("enabled subject_vm topology physical cost requires approved schema")
        if not 0 <= int(physical.active_node_cost_units) <= 1_000_000:
            raise ValueError("subject_vm topology active_node_cost_units must be in [0, 1000000]")
        if not 0 <= int(physical.active_edge_cost_units) <= 1_000_000:
            raise ValueError("subject_vm topology active_edge_cost_units must be in [0, 1000000]")
        if not (physical.active_node_cost_units or physical.active_edge_cost_units):
            raise ValueError("subject_vm topology physical cost must price nodes or edges")
        if not 0.0 < float(physical.energy_per_cost_unit) <= 1.0:
            raise ValueError("subject_vm topology energy_per_cost_unit must be in (0, 1]")
    elif physical != SubjectVMTopologyPhysicalCostConfig():
        raise ValueError("disabled subject_vm topology physical cost requires exact defaults")


def _validate_founder_initialization(
    cfg: SubjectVMFounderInitializationConfig, *, subject_vm: SubjectVMConfig
) -> None:
    if cfg.schema != SUBJECT_VM_FOUNDER_INITIALIZATION_SCHEMA or not cfg.enabled:
        raise ValueError("enabled SubjectVM founder initialization requires the approved schema")
    if not subject_vm.inherit_structure_on_birth:
        raise ValueError("SubjectVM founder initialization requires structural heredity")
    if not subject_vm.topology_evolution.enabled:
        raise ValueError("SubjectVM founder initialization requires enabled topology evolution")
    if float(subject_vm.topology_evolution.node_expression_probability) <= 0.0:
        raise ValueError("SubjectVM founder initialization requires positive node-expression proposal supply")


def _validate_disabled_founder_initialization(
    cfg: SubjectVMFounderInitializationConfig,
) -> None:
    if cfg != SubjectVMFounderInitializationConfig():
        raise ValueError("disabled SubjectVM founder initialization requires exact defaults")


def _validate_disabled_topology_evolution(cfg: SubjectVMTopologyEvolutionConfig) -> None:
    if cfg != SubjectVMTopologyEvolutionConfig():
        raise ValueError("disabled subject_vm topology evolution requires exact defaults")


def _validate_node_local_mutation_linkage(
    cfg: SubjectVMNodeLocalMutationLinkageConfig, *, subject_vm: SubjectVMConfig
) -> None:
    if cfg.schema != SUBJECT_VM_NODE_LOCAL_MUTATION_LINKAGE_SCHEMA or not cfg.enabled:
        raise ValueError("enabled subject_vm node-local mutation linkage requires the approved NGLK schema")
    if not subject_vm.inherit_structure_on_birth:
        raise ValueError("subject_vm node-local mutation linkage requires structural inheritance on birth")
    if not subject_vm.activation_enabled:
        raise ValueError("subject_vm node-local mutation linkage requires active graph execution")
    if (
        subject_vm.topology_evolution.enabled
        and float(subject_vm.topology_evolution.node_expression_probability) != 0.0
    ):
        raise ValueError("subject_vm node-local mutation linkage requires node_expression_probability=0")


def _validate_disabled_node_local_mutation_linkage(
    cfg: SubjectVMNodeLocalMutationLinkageConfig,
) -> None:
    if cfg != SubjectVMNodeLocalMutationLinkageConfig():
        raise ValueError("disabled subject_vm node-local mutation linkage requires exact defaults")


def _validate_genome_organization_mutation(
    cfg: SubjectVMGenomeOrganizationMutationConfig, *, plane_name: str
) -> None:
    probability = float(cfg.mutation_probability)
    if cfg.enabled:
        if not 0.0 <= probability <= 1.0:
            raise ValueError(f"subject_vm genome_organization {plane_name} mutation_probability must be in [0, 1]")
    elif cfg != SubjectVMGenomeOrganizationMutationConfig():
        raise ValueError(f"disabled subject_vm genome_organization {plane_name} mutation requires exact defaults")


def _validate_genome_organization_plane(
    cfg: SubjectVMGenomeOrganizationPlaneConfig, *, plane_name: str
) -> None:
    if not cfg.enabled:
        if cfg != SubjectVMGenomeOrganizationPlaneConfig():
            raise ValueError(f"disabled subject_vm genome_organization {plane_name} plane requires exact defaults")
        return
    _validate_genome_organization_mutation(cfg.mutation, plane_name=plane_name)


def _validate_genome_organization(
    cfg: SubjectVMGenomeOrganizationConfig, *, subject_vm: SubjectVMConfig
) -> None:
    if cfg.schema != SUBJECT_VM_GENOME_ORGANIZATION_SCHEMA or not cfg.enabled:
        raise ValueError("enabled subject_vm genome_organization requires the approved schema")
    if not subject_vm.inherit_structure_on_birth:
        raise ValueError("subject_vm genome_organization requires structural inheritance on birth")
    if not subject_vm.activation_enabled:
        raise ValueError("subject_vm genome_organization requires active graph execution")
    if not (cfg.linkage.enabled or cfg.ownership.enabled):
        raise ValueError("subject_vm genome_organization requires linkage or ownership plane")
    _validate_genome_organization_plane(cfg.linkage, plane_name="linkage")
    _validate_genome_organization_plane(cfg.ownership, plane_name="ownership")


def _validate_disabled_genome_organization(cfg: SubjectVMGenomeOrganizationConfig) -> None:
    if cfg != SubjectVMGenomeOrganizationConfig():
        raise ValueError("disabled subject_vm genome_organization requires exact defaults")


def _validate_feedback_ingress(cfg: SubjectVMFeedbackIngressConfig) -> None:
    if cfg.schema != SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA or not cfg.enabled:
        raise ValueError("enabled subject_vm feedback ingress requires the approved schema")
    if not 0.0 < float(cfg.fact_clip) <= 1_000_000.0:
        raise ValueError("subject_vm feedback ingress fact_clip must be in (0, 1000000]")
    if not 1 <= int(cfg.max_ingress_paths) <= 64:
        raise ValueError("subject_vm feedback ingress max_ingress_paths must be in [1, 64]")
    if not 0 <= int(cfg.interaction_event_slots) <= 64:
        raise ValueError("subject_vm feedback ingress interaction_event_slots must be in [0, 64]")
    if cfg.interaction_event_routing_schema not in {
        SUBJECT_VM_INTERACTION_EVENT_ROUTING_POSITIONAL_SCHEMA,
        SUBJECT_VM_INTERACTION_EVENT_ROUTING_PERMUTATION_INVARIANT_SUM_SCHEMA,
    }:
        raise ValueError("subject_vm feedback ingress interaction_event_routing_schema is unsupported")
    if int(cfg.interaction_event_slots) == 0 and cfg.interaction_event_routing_schema != SUBJECT_VM_INTERACTION_EVENT_ROUTING_POSITIONAL_SCHEMA:
        raise ValueError("interaction event routing mode requires interaction_event_slots")
    if not 0 <= int(cfg.knowledge_response_slots) <= 64:
        raise ValueError("subject_vm feedback ingress knowledge_response_slots must be in [0, 64]")
    if int(cfg.knowledge_response_slots) > 0:
        if cfg.knowledge_response_schema != SUBJECT_VM_KNOWLEDGE_RESPONSE_INGRESS_SCHEMA:
            raise ValueError("knowledge response ingress slots require approved schema")
        if not 0.0 < float(cfg.knowledge_outcome_clip) <= 1_000_000.0:
            raise ValueError("knowledge response ingress outcome clip must be in (0, 1000000]")
    elif (
        cfg.knowledge_response_schema != SUBJECT_VM_KNOWLEDGE_RESPONSE_INGRESS_DISABLED_SCHEMA
        or float(cfg.knowledge_outcome_clip) != 0.0
    ):
        raise ValueError("disabled knowledge response ingress requires exact defaults")
    if subject_vm_prediction_error_ingress_enabled(cfg):
        if not 0.0 < float(cfg.prediction_error_clip) <= 1_000_000.0:
            raise ValueError("prediction error ingress clip must be in (0, 1000000]")
    elif (
        cfg.prediction_error_schema != SUBJECT_VM_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA
        or float(cfg.prediction_error_clip) != 0.0
    ):
        raise ValueError("disabled prediction error ingress requires exact defaults")
    if subject_vm_recalled_prediction_error_ingress_enabled(cfg):
        if not 0.0 < float(cfg.recalled_prediction_error_clip) <= 1_000_000.0:
            raise ValueError("recalled prediction error ingress clip must be in (0, 1000000]")
    elif (
        cfg.recalled_prediction_error_schema
        != SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA
        or float(cfg.recalled_prediction_error_clip) != 0.0
    ):
        raise ValueError("disabled recalled prediction error ingress requires exact defaults")
    if subject_vm_candidate_residual_ingress_enabled(cfg):
        if not 0.0 < float(cfg.candidate_residual_clip) <= 1_000_000.0:
            raise ValueError("candidate residual ingress clip must be in (0, 1000000]")
    elif (
        cfg.candidate_residual_schema
        != SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_DISABLED_SCHEMA
        or float(cfg.candidate_residual_clip) != 0.0
    ):
        raise ValueError("disabled candidate residual ingress requires exact defaults")
    evolution = cfg.evolution
    if evolution.enabled:
        if evolution.schema != SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA:
            raise ValueError("enabled feedback ingress evolution requires approved schema")
        for name in ("mutation_probability", "port_mutation_probability", "gate_mutation_probability"):
            value = float(getattr(evolution, name))
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"subject_vm feedback ingress {name} must be in [0, 1]")
        if not 0.0 < evolution.gate_mutation_std <= 64.0:
            raise ValueError("feedback ingress gate_mutation_std must be in (0, 64]")
        if not -64.0 <= evolution.gate_min < evolution.gate_max <= 64.0:
            raise ValueError("feedback ingress gate bounds must be ordered in [-64, 64]")
    elif evolution != SubjectVMFeedbackIngressEvolutionConfig():
        raise ValueError("disabled feedback ingress evolution requires exact defaults")
    physical = cfg.physical_cost
    if physical.enabled:
        if physical.schema != SUBJECT_VM_FEEDBACK_INGRESS_PHYSICAL_COST_SCHEMA:
            raise ValueError("enabled feedback ingress physical cost requires approved schema")
        if not 1 <= physical.active_path_cost_units <= 1_000_000:
            raise ValueError("feedback ingress active_path_cost_units must be in [1, 1000000]")
        if not 0.0 < physical.energy_per_cost_unit <= 1.0:
            raise ValueError("feedback ingress energy_per_cost_unit must be in (0, 1]")
    elif physical != SubjectVMFeedbackIngressPhysicalCostConfig():
        raise ValueError("disabled feedback ingress physical cost requires exact defaults")


def _validate_disabled_feedback_ingress(cfg: SubjectVMFeedbackIngressConfig) -> None:
    if cfg != SubjectVMFeedbackIngressConfig():
        raise ValueError("disabled subject_vm feedback ingress requires exact defaults")


def _validate_feedback_plasticity(cfg: SubjectVMFeedbackPlasticityConfig) -> None:
    if cfg.schema != SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA or not cfg.enabled:
        raise ValueError("enabled subject_vm feedback plasticity requires approved schema")
    if not 0.0 < float(cfg.modulation_clip) <= 64.0:
        raise ValueError("subject_vm feedback plasticity modulation_clip must be in (0, 64]")
    if cfg.modulation_readout_schema not in {
        SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA,
        SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_FACT_CAUSAL_SCHEMA,
        SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    }:
        raise ValueError("subject_vm feedback plasticity modulation_readout_schema is unsupported")
    if not 0.0 < float(cfg.step_scale) <= 1.0:
        raise ValueError("subject_vm feedback plasticity step_scale must be in (0, 1]")
    for name in ("node_bias_delta_clip", "edge_forward_gate_delta_clip", "max_l1_delta_per_tick"):
        value = float(getattr(cfg, name))
        if not 0.0 < value <= 64.0:
            raise ValueError(f"subject_vm feedback plasticity {name} must be in (0, 64]")
    for name in ("node_bias_bound", "edge_forward_gate_bound"):
        value = float(getattr(cfg, name))
        if not 0.0 < value <= 64.0:
            raise ValueError(f"subject_vm feedback plasticity {name} must be in (0, 64]")
    if cfg.eligibility_source_schema not in {
        SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_LOCAL_SCHEMA,
        SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA,
    }:
        raise ValueError("subject_vm feedback plasticity eligibility_source_schema is unsupported")
    if cfg.emission_carrier_lifecycle_schema not in {
        SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_DISABLED_SCHEMA,
        SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA,
    }:
        raise ValueError("subject_vm emission carrier lifecycle schema is unsupported")
    if cfg.emission_carrier_lifecycle_schema == SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA:
        if not cfg.emission_credit_binding_enabled:
            raise ValueError(
                "emission carrier lifecycle requires emission credit binding"
            )
        if not cfg.emission_carrier_consumption_enabled:
            raise ValueError(
                "emission carrier lifecycle requires emission carrier consumption"
            )
    evolution = cfg.evolution
    if evolution.enabled:
        if evolution.schema != SUBJECT_VM_FEEDBACK_PLASTICITY_EVOLUTION_SCHEMA:
            raise ValueError("enabled feedback plasticity evolution requires approved schema")
        for name in ("mutation_probability", "node_eligibility_probability", "edge_eligibility_probability", "disable_probability"):
            value = float(getattr(evolution, name))
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"subject_vm feedback plasticity {name} must be in [0, 1]")
        if not 0.0 < float(evolution.gate_mutation_std) <= 64.0:
            raise ValueError("feedback plasticity gate_mutation_std must be in (0, 64]")
        if not -64.0 <= float(evolution.gate_min) < float(evolution.gate_max) <= 64.0:
            raise ValueError("feedback plasticity gate bounds must be ordered in [-64, 64]")
    elif evolution != SubjectVMFeedbackPlasticityEvolutionConfig():
        raise ValueError("disabled feedback plasticity evolution requires exact defaults")
    physical = cfg.physical_cost
    if physical.enabled:
        if physical.schema != SUBJECT_VM_FEEDBACK_PLASTICITY_PHYSICAL_COST_SCHEMA:
            raise ValueError("enabled feedback plasticity physical cost requires approved schema")
        if not 0 <= int(physical.update_base_cost_units) <= 1_000_000:
            raise ValueError("feedback plasticity update_base_cost_units must be in [0, 1000000]")
        if not 1 <= int(physical.per_updated_target_cost_units) <= 1_000_000:
            raise ValueError("feedback plasticity per_updated_target_cost_units must be in [1, 1000000]")
        if not 0.0 < float(physical.energy_per_cost_unit) <= 1.0:
            raise ValueError("feedback plasticity energy_per_cost_unit must be in (0, 1]")
    elif physical != SubjectVMFeedbackPlasticityPhysicalCostConfig():
        raise ValueError("disabled feedback plasticity physical cost requires exact defaults")


def _validate_disabled_feedback_plasticity(cfg: SubjectVMFeedbackPlasticityConfig) -> None:
    if cfg != SubjectVMFeedbackPlasticityConfig():
        raise ValueError("disabled subject_vm feedback plasticity requires exact defaults")


def _validate_interaction_event_reception(cfg: SubjectVMInteractionEventReceptionConfig) -> None:
    if cfg.schema != SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SCHEMA or not cfg.enabled:
        raise ValueError("enabled interaction event reception requires the approved schema")
    if not 1 <= int(cfg.capacity_per_subject) <= 64:
        raise ValueError("interaction event reception capacity_per_subject must be in [1,64]")
    if not 1 <= int(cfg.retention_ticks) <= 65535:
        raise ValueError("interaction event reception retention_ticks must be in [1,65535]")
    if cfg.carrier_schema not in {
        SUBJECT_VM_INTERACTION_EVENT_RECEPTION_LEGACY_CARRIER_SCHEMA,
        SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SIGNED_CARRIER_SCHEMA,
    }:
        raise ValueError("interaction event reception carrier_schema is not approved")


def _validate_disabled_interaction_event_reception(cfg: SubjectVMInteractionEventReceptionConfig) -> None:
    if cfg != SubjectVMInteractionEventReceptionConfig():
        raise ValueError("disabled interaction event reception requires exact defaults")


def _validate_signal_projection(cfg: SubjectVMSignalProjectionConfig) -> None:
    if cfg.schema != SUBJECT_VM_SIGNAL_PROJECTION_SCHEMA or not cfg.enabled:
        raise ValueError("enabled subject_vm signal projection requires the approved schema")
    if cfg.carrier_width != 3:
        raise ValueError("subject_vm signal projection carrier_width must be exactly 3")
    if not 0.0 < cfg.output_clip <= 64.0:
        raise ValueError("subject_vm signal projection output_clip must be in (0, 64]")
    if not 1 <= cfg.max_active_paths <= 64:
        raise ValueError("subject_vm signal projection max_active_paths must be in [1, 64]")
    evolution = cfg.evolution
    if evolution.enabled:
        if evolution.schema != SUBJECT_VM_SIGNAL_PROJECTION_EVOLUTION_SCHEMA:
            raise ValueError("enabled signal projection evolution requires approved schema")
        for name in ("mutation_probability", "port_mutation_probability", "gate_mutation_probability"):
            value = float(getattr(evolution, name))
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"subject_vm signal projection {name} must be in [0, 1]")
        if not 0.0 < evolution.gate_mutation_std <= 64.0:
            raise ValueError("signal projection gate_mutation_std must be in (0, 64]")
        if not -64.0 <= evolution.gate_min < evolution.gate_max <= 64.0:
            raise ValueError("signal projection gate bounds must be ordered in [-64, 64]")
    elif evolution != SubjectVMSignalProjectionEvolutionConfig():
        raise ValueError("disabled signal projection evolution requires exact defaults")
    physical = cfg.physical_cost
    if physical.enabled:
        if physical.schema != SUBJECT_VM_SIGNAL_PROJECTION_PHYSICAL_COST_SCHEMA:
            raise ValueError("enabled signal projection physical cost requires approved schema")
        if not 1 <= physical.active_path_cost_units <= 1_000_000:
            raise ValueError("signal projection active_path_cost_units must be in [1, 1000000]")
        if not 0.0 < physical.energy_per_cost_unit <= 1.0:
            raise ValueError("signal projection energy_per_cost_unit must be in (0, 1]")
    elif physical != SubjectVMSignalProjectionPhysicalCostConfig():
        raise ValueError("disabled signal projection physical cost requires exact defaults")


def _validate_disabled_signal_projection(cfg: SubjectVMSignalProjectionConfig) -> None:
    if cfg != SubjectVMSignalProjectionConfig():
        raise ValueError("disabled subject_vm signal projection requires exact defaults")


def _validate_epistemic_readback(cfg: SubjectVMEpistemicReadbackConfig, *, node_capacity: int) -> None:
    if cfg.schema != SUBJECT_VM_EPISTEMIC_READBACK_SCHEMA or not cfg.enabled:
        raise ValueError("enabled subject_vm epistemic readback requires the approved schema")
    if cfg.query_width != 24 or cfg.query_clip != 8.0:
        raise ValueError("epistemic readback requires the fixed24D clip-8 packet basis")
    if cfg.request_threshold != 0.5 or cfg.similarity_threshold != 0.8:
        raise ValueError("epistemic readback requires frozen0.5 request and0.8 similarity thresholds")
    if not 1 <= cfg.max_query_paths <= node_capacity or not 1 <= cfg.max_request_paths <= node_capacity:
        raise ValueError("epistemic readback path bounds must fit current SubjectVM node capacity")
    evolution = cfg.evolution
    if evolution.enabled:
        if evolution.schema != SUBJECT_VM_EPISTEMIC_READBACK_EVOLUTION_SCHEMA:
            raise ValueError("enabled epistemic readback evolution requires approved schema")
        for name in ("mutation_probability", "port_mutation_probability", "query_gate_mutation_probability", "request_gate_mutation_probability"):
            value = float(getattr(evolution, name))
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"subject_vm epistemic readback {name} must be in [0,1]")
        if not 0.0 < evolution.gate_mutation_std <= 64.0:
            raise ValueError("epistemic readback gate_mutation_std must be in (0,64]")
        if not -64.0 <= evolution.gate_min < evolution.gate_max <= 64.0:
            raise ValueError("epistemic readback gate bounds must be ordered in [-64,64]")
    elif evolution != SubjectVMEpistemicReadbackEvolutionConfig():
        raise ValueError("disabled epistemic readback evolution requires exact defaults")
    physical = cfg.physical_cost
    if not physical.enabled or physical.schema != SUBJECT_VM_EPISTEMIC_READBACK_PHYSICAL_COST_SCHEMA:
        raise ValueError("enabled epistemic readback requires the approved physical-cost contract")
    if (physical.projection_path_cost_units, physical.search_copy_cost_units, physical.read_base_cost_units, physical.read_per_coordinate_cost_units, physical.ingress_cost_units) != (2, 1, 2, 1, 3):
        raise ValueError("epistemic readback physical cost units differ from admitted design")
    if physical.energy_per_cost_unit != 7.8125e-6:
        raise ValueError("epistemic readback physical energy scale differs from admitted design")


def _validate_disabled_epistemic_readback(cfg: SubjectVMEpistemicReadbackConfig) -> None:
    if cfg != SubjectVMEpistemicReadbackConfig():
        raise ValueError("disabled subject_vm epistemic readback requires exact defaults")


def _validate_signal_target_projection(cfg: SubjectVMSignalTargetProjectionConfig) -> None:
    if cfg.schema != SUBJECT_VM_SIGNAL_TARGET_PROJECTION_SCHEMA or not cfg.enabled:
        raise ValueError("enabled subject_vm signal target projection requires the approved schema")
    if not 1 <= cfg.target_width <= 16:
        raise ValueError("subject_vm signal target projection target_width must be in [1, 16]")
    if not 0.0 < cfg.score_clip <= 64.0:
        raise ValueError("subject_vm signal target projection score_clip must be in (0, 64]")
    if not 1 <= cfg.max_active_paths <= 64:
        raise ValueError("subject_vm signal target projection max_active_paths must be in [1, 64]")
    evolution = cfg.evolution
    if evolution.enabled:
        if evolution.schema != SUBJECT_VM_SIGNAL_TARGET_PROJECTION_EVOLUTION_SCHEMA:
            raise ValueError("enabled signal target projection evolution requires approved schema")
        for name in ("mutation_probability", "port_mutation_probability", "gate_mutation_probability"):
            value = float(getattr(evolution, name))
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"subject_vm signal target projection {name} must be in [0, 1]")
        if not 0.0 < evolution.gate_mutation_std <= 64.0:
            raise ValueError("signal target projection gate_mutation_std must be in (0, 64]")
        if not -64.0 <= evolution.gate_min < evolution.gate_max <= 64.0:
            raise ValueError("signal target projection gate bounds must be ordered in [-64, 64]")
    elif evolution != SubjectVMSignalTargetProjectionEvolutionConfig():
        raise ValueError("disabled signal target projection evolution requires exact defaults")
    physical = cfg.physical_cost
    if physical.enabled:
        if physical.schema != SUBJECT_VM_SIGNAL_TARGET_PROJECTION_PHYSICAL_COST_SCHEMA:
            raise ValueError("enabled signal target projection physical cost requires approved schema")
        if not 1 <= physical.active_path_cost_units <= 1_000_000:
            raise ValueError("signal target projection active_path_cost_units must be in [1, 1000000]")
        if not 0.0 < physical.energy_per_cost_unit <= 1.0:
            raise ValueError("signal target projection energy_per_cost_unit must be in (0, 1]")
    elif physical != SubjectVMSignalTargetProjectionPhysicalCostConfig():
        raise ValueError("disabled signal target projection physical cost requires exact defaults")


def _validate_disabled_signal_target_projection(cfg: SubjectVMSignalTargetProjectionConfig) -> None:
    if cfg != SubjectVMSignalTargetProjectionConfig():
        raise ValueError("disabled subject_vm signal target projection requires exact defaults")


def _validate_structured_operation_field_readout(
    cfg: SubjectVMStructuredOperationFieldReadoutConfig, *, subject_vm: SubjectVMConfig
) -> None:
    if (
        cfg.schema != SUBJECT_VM_STRUCTURED_OPERATION_FIELD_READOUT_SCHEMA
        or not cfg.enabled
    ):
        raise ValueError(
            "enabled structured operation field readout requires the approved schema"
        )
    if not np.isfinite(cfg.scalar_clip) or not 0.0 < float(cfg.scalar_clip) <= 64.0:
        raise ValueError("structured operation field scalar_clip must be in (0, 64]")
    if not subject_vm.entity_relation_working_set_enabled:
        raise ValueError(
            "structured operation field readout requires entity/relation working-set facts"
        )
    if not 1 <= int(subject_vm.activation.entity_reference_capacity) <= 5:
        raise ValueError(
            "structured operation field readout entity reference capacity must be in [1, 5]"
        )
    if (
        subject_vm.eligibility.policy_decision_schema
        != SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA
    ):
        raise ValueError(
            "structured operation field readout requires sampled-policy causal ancestry eligibility"
        )


def _validate_disabled_structured_operation_field_readout(
    cfg: SubjectVMStructuredOperationFieldReadoutConfig,
) -> None:
    if cfg != SubjectVMStructuredOperationFieldReadoutConfig():
        raise ValueError(
            "disabled structured operation field readout requires exact defaults"
        )


def _validate_prediction(cfg: SubjectVMPredictionConfig) -> None:
    if cfg.schema != SUBJECT_VM_PREDICTION_SCHEMA or not cfg.enabled:
        raise ValueError("enabled subject_vm prediction requires the P1 prediction schema")
    if cfg.max_active_paths <= 0:
        raise ValueError("subject_vm prediction max_active_paths must be positive")
    for name, value in (("prediction_clip", cfg.prediction_clip), ("error_clip", cfg.error_clip), ("learned_delta_clip", cfg.learned_delta_clip)):
        if not np.isfinite(value) or float(value) <= 0.0:
            raise ValueError(f"subject_vm prediction {name} must be positive and finite")
    if not np.isfinite(cfg.learning_rate) or not 0.0 < float(cfg.learning_rate) <= 1.0:
        raise ValueError("subject_vm prediction learning_rate must be in (0, 1]")
    if cfg.edge_write_enabled:
        if not np.isfinite(cfg.edge_learning_rate) or not 0.0 < float(cfg.edge_learning_rate) <= 1.0:
            raise ValueError("subject_vm prediction edge_learning_rate must be in (0, 1]")
        if not np.isfinite(cfg.edge_learned_delta_clip) or float(cfg.edge_learned_delta_clip) <= 0.0:
            raise ValueError("subject_vm prediction edge_learned_delta_clip must be positive and finite")
        if int(cfg.max_edge_write_paths) <= 0:
            raise ValueError("subject_vm prediction max_edge_write_paths must be positive when edge writes are enabled")
    elif (float(cfg.edge_learning_rate) != 0.0 or float(cfg.edge_learned_delta_clip) != 0.0 or int(cfg.max_edge_write_paths) != 0):
        raise ValueError("disabled subject_vm prediction edge writes require zero edge-learning parameters")
    if cfg.candidate_projection_enabled and not cfg.action_conditioning_enabled:
        raise ValueError("subject_vm prediction candidate projection requires Action conditioning")
    if cfg.action_conditioned_shared_write_enabled and not cfg.action_conditioning_enabled:
        raise ValueError("subject_vm prediction Action-conditioned shared writes require Action conditioning")
    if cfg.action_conditioned_shared_write_enabled and not cfg.edge_write_enabled:
        raise ValueError("subject_vm prediction Action-conditioned shared writes require edge writes")
    if cfg.action_binding_write_enabled and not cfg.action_conditioning_enabled:
        raise ValueError("subject_vm prediction Action-binding writes require Action conditioning")
    if cfg.action_binding_write_enabled and not cfg.edge_write_enabled:
        raise ValueError("subject_vm prediction Action-binding writes require edge writes")


def _validate_disabled_prediction(cfg: SubjectVMPredictionConfig) -> None:
    if cfg != SubjectVMPredictionConfig():
        raise ValueError("disabled subject_vm prediction requires exact disabled defaults")


def validate_subject_vm_config(cfg: SubjectVMConfig) -> None:
    """Validate the frozen Stage-1 through Stage-3C-5 contracts."""
    if cfg.enabled:
        if cfg.founder_initialization.enabled:
            _validate_founder_initialization(cfg.founder_initialization, subject_vm=cfg)
        else:
            _validate_disabled_founder_initialization(cfg.founder_initialization)
        if cfg.topology_evolution.enabled:
            if not cfg.activation_enabled:
                raise ValueError("subject_vm topology evolution requires active graph execution")
            _validate_topology_evolution(cfg.topology_evolution, subject_vm=cfg)
        else:
            _validate_disabled_topology_evolution(cfg.topology_evolution)
        if cfg.node_local_mutation_linkage.enabled:
            _validate_node_local_mutation_linkage(
                cfg.node_local_mutation_linkage, subject_vm=cfg
            )
        else:
            _validate_disabled_node_local_mutation_linkage(
                cfg.node_local_mutation_linkage
            )
        if cfg.genome_organization.enabled:
            _validate_genome_organization(cfg.genome_organization, subject_vm=cfg)
        else:
            _validate_disabled_genome_organization(cfg.genome_organization)
        if cfg.feedback_ingress.enabled:
            _validate_feedback_ingress(cfg.feedback_ingress)
            if not cfg.activation_enabled:
                raise ValueError("subject_vm feedback ingress requires active graph execution")
            if subject_vm_prediction_error_ingress_enabled(cfg.feedback_ingress) and not cfg.prediction.enabled:
                raise ValueError("prediction error ingress requires enabled neutral prediction owner")
            if subject_vm_recalled_prediction_error_ingress_enabled(cfg.feedback_ingress):
                if not cfg.prediction.enabled:
                    raise ValueError("recalled prediction error ingress requires enabled neutral prediction owner")
                if not cfg.thought_event_recall_enabled:
                    raise ValueError("recalled prediction error ingress requires Shared ThoughtEvent recall")
        else:
            _validate_disabled_feedback_ingress(cfg.feedback_ingress)
        if cfg.feedback_plasticity.enabled:
            _validate_feedback_plasticity(cfg.feedback_plasticity)
            if not cfg.feedback_ingress.enabled:
                raise ValueError("feedback plasticity requires feedback ingress")
            if not cfg.eligibility_enabled:
                raise ValueError("feedback plasticity requires local eligibility")
            if (
                cfg.feedback_plasticity.eligibility_source_schema
                == SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA
                and cfg.eligibility.policy_decision_schema
                not in {
                    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA,
                    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
                }
            ):
                raise ValueError(
                    "policy-decision feedback plasticity requires sampled-policy eligibility"
                )
        else:
            _validate_disabled_feedback_plasticity(cfg.feedback_plasticity)
        if cfg.interaction_event_reception.enabled:
            _validate_interaction_event_reception(cfg.interaction_event_reception)
        else:
            _validate_disabled_interaction_event_reception(cfg.interaction_event_reception)
        interaction_slots = int(cfg.feedback_ingress.interaction_event_slots)
        if interaction_slots:
            if not cfg.feedback_ingress.enabled or not cfg.interaction_event_reception.enabled:
                raise ValueError(
                    "interaction feedback slots require enabled feedback ingress and interaction reception"
                )
            if interaction_slots != int(cfg.interaction_event_reception.capacity_per_subject):
                raise ValueError(
                    "interaction feedback slots must equal reception capacity to avoid hidden event selection"
                )
        if cfg.signal_projection.enabled:
            _validate_signal_projection(cfg.signal_projection)
            if not cfg.activation_enabled:
                raise ValueError("signal projection requires active Subject VM graph execution")
        else:
            _validate_disabled_signal_projection(cfg.signal_projection)
        if cfg.epistemic_readback.enabled:
            _validate_epistemic_readback(cfg.epistemic_readback, node_capacity=cfg.total_node_capacity)
            if not cfg.activation_enabled or not cfg.trace_enabled:
                raise ValueError("epistemic readback requires active SubjectVM graph and ThoughtToken trace")
            if not subject_vm_epistemic_ingress_enabled(cfg.activation):
                raise ValueError("epistemic readback requires the existing25D epistemic ingress")
            micro = cfg.thought_event.recall.cognitive_microstep
            if (
                not micro.enabled
                or micro.schema != SUBJECT_VM_COGNITIVE_MICROSTEP_ORDERED_BUDGET_SCHEMA
                or int(micro.max_microsteps) != 2
            ):
                raise ValueError("epistemic readback requires the frozen ordered max2 cognition scheduler")
        else:
            _validate_disabled_epistemic_readback(cfg.epistemic_readback)
        if cfg.signal_target_projection.enabled:
            _validate_signal_target_projection(cfg.signal_target_projection)
            if not cfg.activation_enabled:
                raise ValueError("signal target projection requires active Subject VM graph execution")
        else:
            _validate_disabled_signal_target_projection(cfg.signal_target_projection)
        if cfg.structured_operation_field_readout.enabled:
            _validate_structured_operation_field_readout(
                cfg.structured_operation_field_readout, subject_vm=cfg
            )
        else:
            _validate_disabled_structured_operation_field_readout(
                cfg.structured_operation_field_readout
            )
        if cfg.prediction.enabled:
            _validate_prediction(cfg.prediction)
            if not cfg.activation_enabled:
                raise ValueError("prediction requires active Subject VM graph execution")
        else:
            _validate_disabled_prediction(cfg.prediction)
        if cfg.schema not in {
            SUBJECT_VM_STAGE1_SCHEMA,
            SUBJECT_VM_STAGE2_SCHEMA,
            SUBJECT_VM_STAGE3_SCHEMA,
            SUBJECT_VM_STAGE3B_SCHEMA,
            SUBJECT_VM_STAGE3B2_SCHEMA,
            SUBJECT_VM_STAGE3B3_SCHEMA,
            SUBJECT_VM_STAGE3C1_SCHEMA,
            SUBJECT_VM_STAGE3C2_SCHEMA,
            SUBJECT_VM_STAGE3C3_SCHEMA,
            SUBJECT_VM_STAGE3C4_SCHEMA,
            SUBJECT_VM_STAGE3C5_SCHEMA,
        }:
            raise ValueError("enabled subject_vm requires a supported stage schema")
        if tuple(region.name for region in cfg.regions) != SUBJECT_VM_REGION_NAMES:
            raise ValueError(
                "enabled subject_vm regions must match the frozen four-region order"
            )
        if cfg.node_state_width <= 0 or cfg.node_state_width > 64:
            raise ValueError("enabled subject_vm.node_state_width must be in [1, 64]")
        for region in cfg.regions:
            if region.node_capacity <= 0:
                raise ValueError(
                    f"subject_vm region {region.name!r} needs positive node_capacity"
                )
            if region.edge_capacity < 0:
                raise ValueError(
                    f"subject_vm region {region.name!r} edge_capacity cannot be negative"
                )
            if region.update_period <= 0 or region.update_period > 65535:
                raise ValueError(
                    f"subject_vm region {region.name!r} update_period must be in [1, 65535]"
                )
        if cfg.total_node_capacity > 65535:
            raise ValueError("subject_vm total node capacity cannot exceed 65535")
        if cfg.total_edge_capacity > 65535:
            raise ValueError("subject_vm total edge capacity cannot exceed 65535")

        if cfg.schema == SUBJECT_VM_STAGE1_SCHEMA:
            _validate_disabled_activation(cfg.activation)
            _validate_disabled_trace(cfg.trace)
            _validate_disabled_eligibility(cfg.eligibility)
            _validate_disabled_association(cfg.association)
            _validate_disabled_modulation(cfg.modulation)
            _validate_disabled_target_binding(cfg.target_binding)
            _validate_disabled_update_safety(cfg.update_safety)
            _validate_disabled_transaction(cfg.transaction)
            _validate_disabled_live_write(cfg.live_write)
            _validate_disabled_evaluation(cfg.evaluation)
            _validate_thought_event_extension(cfg)
            return

        _validate_activation(cfg.activation)
        _validate_entity_relation_working_set(cfg)
        if cfg.schema == SUBJECT_VM_STAGE2_SCHEMA:
            _validate_disabled_trace(cfg.trace)
            _validate_disabled_eligibility(cfg.eligibility)
            _validate_disabled_association(cfg.association)
            _validate_disabled_modulation(cfg.modulation)
            _validate_disabled_target_binding(cfg.target_binding)
            _validate_disabled_update_safety(cfg.update_safety)
            _validate_disabled_transaction(cfg.transaction)
            _validate_disabled_live_write(cfg.live_write)
            _validate_disabled_evaluation(cfg.evaluation)
            _validate_thought_event_extension(cfg)
            return

        _validate_trace(cfg.trace)
        if cfg.schema == SUBJECT_VM_STAGE3_SCHEMA:
            _validate_disabled_eligibility(cfg.eligibility)
            _validate_disabled_association(cfg.association)
            _validate_disabled_modulation(cfg.modulation)
            _validate_disabled_target_binding(cfg.target_binding)
            _validate_disabled_update_safety(cfg.update_safety)
            _validate_disabled_transaction(cfg.transaction)
            _validate_disabled_live_write(cfg.live_write)
            _validate_disabled_evaluation(cfg.evaluation)
            _validate_thought_event_extension(cfg)
            return

        _validate_eligibility(cfg.eligibility)
        if cfg.schema == SUBJECT_VM_STAGE3B_SCHEMA:
            _validate_disabled_association(cfg.association)
            _validate_disabled_modulation(cfg.modulation)
            _validate_disabled_target_binding(cfg.target_binding)
            _validate_disabled_update_safety(cfg.update_safety)
            _validate_disabled_transaction(cfg.transaction)
            _validate_disabled_live_write(cfg.live_write)
            _validate_disabled_evaluation(cfg.evaluation)
            _validate_thought_event_extension(cfg)
            return

        _validate_association(
            cfg.association,
            trace=cfg.trace,
            eligibility=cfg.eligibility,
        )
        if cfg.schema == SUBJECT_VM_STAGE3B2_SCHEMA:
            _validate_disabled_modulation(cfg.modulation)
            _validate_disabled_target_binding(cfg.target_binding)
            _validate_disabled_update_safety(cfg.update_safety)
            _validate_disabled_transaction(cfg.transaction)
            _validate_disabled_live_write(cfg.live_write)
            _validate_disabled_evaluation(cfg.evaluation)
            _validate_thought_event_extension(cfg)
            return

        _validate_modulation(
            cfg.modulation,
            trace=cfg.trace,
            association=cfg.association,
        )
        if cfg.schema == SUBJECT_VM_STAGE3B3_SCHEMA:
            _validate_disabled_target_binding(cfg.target_binding)
            _validate_disabled_update_safety(cfg.update_safety)
            _validate_disabled_transaction(cfg.transaction)
            _validate_disabled_live_write(cfg.live_write)
            _validate_disabled_evaluation(cfg.evaluation)
            _validate_thought_event_extension(cfg)
            return

        _validate_target_binding(cfg.target_binding, eligibility=cfg.eligibility)
        if cfg.schema == SUBJECT_VM_STAGE3C1_SCHEMA:
            _validate_disabled_update_safety(cfg.update_safety)
            _validate_disabled_transaction(cfg.transaction)
            _validate_disabled_live_write(cfg.live_write)
            _validate_disabled_evaluation(cfg.evaluation)
        elif cfg.schema == SUBJECT_VM_STAGE3C2_SCHEMA:
            _validate_update_safety(cfg.update_safety)
            _validate_disabled_transaction(cfg.transaction)
            _validate_disabled_live_write(cfg.live_write)
            _validate_disabled_evaluation(cfg.evaluation)
        elif cfg.schema == SUBJECT_VM_STAGE3C3_SCHEMA:
            _validate_update_safety(cfg.update_safety)
            _validate_transaction(cfg.transaction)
            _validate_disabled_live_write(cfg.live_write)
            _validate_disabled_evaluation(cfg.evaluation)
        elif cfg.schema == SUBJECT_VM_STAGE3C4_SCHEMA:
            _validate_update_safety(cfg.update_safety)
            _validate_transaction(cfg.transaction)
            _validate_live_write(cfg.live_write, trace=cfg.trace)
            _validate_disabled_evaluation(cfg.evaluation)
        else:
            _validate_update_safety(cfg.update_safety)
            _validate_transaction(cfg.transaction)
            _validate_live_write(cfg.live_write, trace=cfg.trace)
            _validate_evaluation(cfg.evaluation, live_write=cfg.live_write)
        _validate_thought_event_extension(cfg)
        return

    if cfg.schema != SUBJECT_VM_DISABLED_SCHEMA:
        raise ValueError("disabled subject_vm requires schema 'disabled'")
    if cfg.node_state_width != 0 or cfg.regions:
        raise ValueError(
            "disabled subject_vm requires zero state width and no region reservations"
        )
    if not cfg.inherit_structure_on_birth:
        raise ValueError(
            "disabled subject_vm must retain the canonical inheritance default"
        )
    _validate_disabled_activation(cfg.activation)
    _validate_disabled_trace(cfg.trace)
    _validate_disabled_eligibility(cfg.eligibility)
    _validate_disabled_association(cfg.association)
    _validate_disabled_modulation(cfg.modulation)
    _validate_disabled_target_binding(cfg.target_binding)
    _validate_disabled_update_safety(cfg.update_safety)
    _validate_disabled_transaction(cfg.transaction)
    _validate_disabled_live_write(cfg.live_write)
    _validate_disabled_evaluation(cfg.evaluation)
    _validate_disabled_thought_event(cfg.thought_event)
    _validate_disabled_founder_initialization(cfg.founder_initialization)
    _validate_disabled_topology_evolution(cfg.topology_evolution)
    _validate_disabled_node_local_mutation_linkage(cfg.node_local_mutation_linkage)
    _validate_disabled_genome_organization(cfg.genome_organization)
    _validate_disabled_feedback_ingress(cfg.feedback_ingress)
    _validate_disabled_feedback_plasticity(cfg.feedback_plasticity)
    _validate_disabled_interaction_event_reception(cfg.interaction_event_reception)
    _validate_disabled_signal_projection(cfg.signal_projection)
    _validate_disabled_epistemic_readback(cfg.epistemic_readback)
    _validate_disabled_signal_target_projection(cfg.signal_target_projection)
    _validate_disabled_structured_operation_field_readout(
        cfg.structured_operation_field_readout
    )
    _validate_disabled_prediction(cfg.prediction)


def _disabled_activation_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema") == SUBJECT_VM_ACTIVATION_DISABLED_SCHEMA
        and value.get("input_port_schema") == SUBJECT_VM_ACTIVATION_DISABLED_SCHEMA
        and value.get("output_port_schema") == SUBJECT_VM_ACTIVATION_DISABLED_SCHEMA
        and float(value.get("activation_clip", 0.0)) == 0.0
        and float(value.get("output_clip", 0.0)) == 0.0
        and int(value.get("entity_reference_capacity", 0)) == 0
        and int(value.get("relation_reference_capacity", 0)) == 0
        and int(value.get("reference_retention_ticks", 0)) == 0
        and int(value.get("objective_item_capacity", 0)) == 0
        and tuple(value.get("entity_reference_token_ports", ())) == ()
        and tuple(value.get("relation_reference_token_ports", ())) == ()
        and tuple(value.get("objective_item_reference_token_ports", ())) == ()
        and not bool(value.get("pre_mask_candidate_evaluation_enabled", False))
    )


def _disabled_trace_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema") == SUBJECT_VM_TRACE_DISABLED_SCHEMA
        and value.get("event_schema") == SUBJECT_VM_TRACE_DISABLED_SCHEMA
        and int(value.get("token_width", 0)) == 0
        and float(value.get("token_clip", 0.0)) == 0.0
        and int(value.get("capacity_per_subject", 0)) == 0
        and int(value.get("retention_ticks", 0)) == 0
    )


def _disabled_eligibility_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema") == SUBJECT_VM_ELIGIBILITY_DISABLED_SCHEMA
        and float(value.get("decay", 0.0)) == 0.0
        and float(value.get("clip", 0.0)) == 0.0
        and int(value.get("max_age_ticks", 0)) == 0
        and value.get("temporal_basis_schema", SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_SCALAR_SCHEMA) == SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_SCALAR_SCHEMA
        and float(value.get("temporal_mix_clip", 0.0)) == 0.0
        and value.get("policy_decision_schema", SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_DISABLED_SCHEMA) == SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_DISABLED_SCHEMA
        and value.get(
            "canonical_decision_ancestry_carrier_schema",
            SUBJECT_VM_CANONICAL_DECISION_ANCESTRY_CARRIER_DISABLED_SCHEMA,
        ) == SUBJECT_VM_CANONICAL_DECISION_ANCESTRY_CARRIER_DISABLED_SCHEMA
    )


def _disabled_association_fact_read_physical_cost_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema") == SUBJECT_VM_ASSOCIATION_FACT_COST_DISABLED_SCHEMA
        and value.get("enabled") is False
        and int(value.get("extra_reference_base_cost_units", 0)) == 0
        and int(value.get("extra_reference_per_coordinate_cost_units", 0)) == 0
        and float(value.get("energy_per_cost_unit", 0.0)) == 0.0
    )


def _disabled_association_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema") == SUBJECT_VM_ASSOCIATION_DISABLED_SCHEMA
        and int(value.get("request_token_port", -1)) == -1
        and float(value.get("request_threshold", 0.0)) == 0.0
        and float(value.get("similarity_threshold", 0.0)) == 0.0
        and int(value.get("min_delay_ticks", 0)) == 0
        and int(value.get("max_delay_ticks", 0)) == 0
        and _disabled_association_fact_read_physical_cost_payload(
            value.get("fact_read_physical_cost")
        )
    )


def _disabled_modulation_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema") == SUBJECT_VM_MODULATION_DISABLED_SCHEMA
        and int(value.get("request_token_port", -1)) == -1
        and float(value.get("request_threshold", 0.0)) == 0.0
        and int(value.get("fact_weight_start_port", -1)) == -1
        and int(value.get("target_weight_start_port", -1)) == -1
        and float(value.get("proposal_clip", 0.0)) == 0.0
    )


def _disabled_target_binding_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema") == SUBJECT_VM_TARGET_BINDING_DISABLED_SCHEMA
        and float(value.get("min_abs_eligibility", 0.0)) == 0.0
    )


def _disabled_update_safety_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema") == SUBJECT_VM_UPDATE_SAFETY_DISABLED_SCHEMA
        and float(value.get("step_scale", 0.0)) == 0.0
        and float(value.get("min_abs_delta", 0.0)) == 0.0
        and tuple(value.get("family_delta_clip", ())) == ()
        and float(value.get("event_l1_budget", 0.0)) == 0.0
        and tuple(value.get("parameter_lower_bounds", ())) == ()
        and tuple(value.get("parameter_upper_bounds", ())) == ()
    )


def _disabled_transaction_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema") == SUBJECT_VM_TRANSACTION_DISABLED_SCHEMA
        and int(value.get("max_targets_per_event", 0)) == 0
        and int(value.get("base_cost_units", 0)) == 0
        and int(value.get("per_target_cost_units", 0)) == 0
    )


def _disabled_live_write_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema") == SUBJECT_VM_LIVE_WRITE_DISABLED_SCHEMA
        and value.get("enabled") is False
        and int(value.get("ledger_capacity_per_subject", 0)) == 0
        and int(value.get("rollback_after_ticks", 0)) == 0
        and int(value.get("window_ticks", 0)) == 0
        and int(value.get("max_pending_transactions", 0)) == 0
        and int(value.get("max_applied_targets_per_window", 0)) == 0
        and float(value.get("max_abs_delta_per_window", 0.0)) == 0.0
        and int(value.get("commit_base_cost_units", 0)) == 0
        and int(value.get("commit_per_target_cost_units", 0)) == 0
        and int(value.get("rollback_base_cost_units", 0)) == 0
        and int(value.get("rollback_per_target_cost_units", 0)) == 0
    )


def _disabled_evaluation_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema") == SUBJECT_VM_EVALUATION_DISABLED_SCHEMA
        and value.get("enabled") is False
        and int(value.get("capacity_per_subject", 0)) == 0
        and int(value.get("observation_ticks", 0)) == 0
        and int(value.get("control_horizon_ticks", 0)) == 0
        and float(value.get("fact_clip", 0.0)) == 0.0
        and int(value.get("registration_cost_units", 0)) == 0
        and int(value.get("per_observation_cost_units", 0)) == 0
    )


def _disabled_recall_physical_cost_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema") == SUBJECT_VM_RECALL_PHYSICAL_COST_DISABLED_SCHEMA
        and value.get("enabled") is False
        and float(value.get("energy_per_cost_unit", 0.0)) == 0.0
        and value.get("include_structure_maintenance", False) is False
        and value.get("include_search", False) is False
        and value.get("include_read", False) is False
        and value.get("include_ingress", False) is False
    )


def _disabled_recall_structure_cost_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema") == SUBJECT_VM_RECALL_STRUCTURE_COST_DISABLED_SCHEMA
        and value.get("enabled") is False
        and int(value.get("active_path_base_cost_units", 0)) == 0
        and int(value.get("ingress_coordinate_cost_units", 0)) == 0
        and float(value.get("gate_quantum", 0.0)) == 0.0
        and int(value.get("gate_quantum_cost_units", 0)) == 0
        and int(value.get("routed_edge_base_cost_units", 0)) == 0
        and float(value.get("edge_gate_quantum", 0.0)) == 0.0
        and int(value.get("edge_gate_quantum_cost_units", 0)) == 0
        and float(value.get("bandwidth_quantum", 0.0)) == 0.0
        and int(value.get("bandwidth_quantum_cost_units", 0)) == 0
        and int(value.get("cross_region_edge_cost_units", 0)) == 0
        and int(value.get("neutralized_path_cost_units", 0)) == 0
        and int(value.get("neutralized_edge_cost_units", 0)) == 0
        and _disabled_recall_physical_cost_payload(value.get("physical_coupling"))
    )


def _disabled_recall_structure_evolution_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema") == SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_DISABLED_SCHEMA
        and value.get("enabled") is False
        and float(value.get("mutation_probability", 0.0)) == 0.0
        and float(value.get("port_mutation_probability", 0.0)) == 0.0
        and float(value.get("gate_mutation_probability", 0.0)) == 0.0
        and float(value.get("routing_mutation_probability", 0.0)) == 0.0
        and float(value.get("gate_mutation_std", 0.0)) == 0.0
        and float(value.get("gate_min", 0.0)) == 0.0
        and float(value.get("gate_max", 0.0)) == 0.0
        and int(value.get("birth_mutation_base_cost_units", 0)) == 0
        and int(value.get("birth_mutation_per_field_cost_units", 0)) == 0
        and int(value.get("maintenance_per_active_path_tick_cost_units", 0)) == 0
        and int(value.get("maintenance_per_routed_edge_tick_cost_units", 0)) == 0
        and _disabled_recall_structure_cost_payload(value.get("phenotype_cost"))
    )


def _disabled_recall_request_emission_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema") == SUBJECT_VM_RECALL_REQUEST_EMISSION_DISABLED_SCHEMA
        and value.get("enabled") is False
        and int(value.get("request_token_port", -1)) == -1
        and float(value.get("request_threshold", 0.0)) == 0.0
        and tuple(value.get("query_token_ports", ())) == ()
    )


def _disabled_recall_request_carry_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema") == SUBJECT_VM_RECALL_REQUEST_CARRY_DISABLED_SCHEMA
        and value.get("enabled") is False
        and int(value.get("max_age_ticks", 0)) == 0
        and value.get("exclude_source_event") is False
        and int(value.get("exclusion_history_capacity", 0)) == 0
        and int(value.get("exclusion_history_cost_units", 0)) == 0
    )


def _disabled_cognitive_microstep_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema", SUBJECT_VM_COGNITIVE_MICROSTEP_DISABLED_SCHEMA)
        == SUBJECT_VM_COGNITIVE_MICROSTEP_DISABLED_SCHEMA
        and value.get("enabled") is False
        and int(value.get("max_microsteps", 0)) == 0
        and value.get("exclude_previous_recalled_event") is False
        and value.get("intermediate_thought_event_schema", SUBJECT_VM_INTERMEDIATE_THOUGHT_EVENT_DISABLED_SCHEMA) == SUBJECT_VM_INTERMEDIATE_THOUGHT_EVENT_DISABLED_SCHEMA
        and value.get("persist_intermediate_thought_events") is False
    )


def _disabled_thought_event_recall_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema") == SUBJECT_VM_THOUGHT_EVENT_RECALL_DISABLED_SCHEMA
        and value.get("enabled") is False
        and value.get("content_mode", "identity") == "identity"
        and int(value.get("min_age_ticks", 0)) == 0
        and int(value.get("max_ingress_paths", 0)) == 0
        and float(value.get("query_similarity_threshold", 0.0)) == 0.0
        and int(value.get("search_per_slot_cost_units", 0)) == 0
        and int(value.get("read_base_cost_units", 0)) == 0
        and int(value.get("read_per_coordinate_cost_units", 0)) == 0
        and int(value.get("ingress_per_path_cost_units", 0)) == 0
        and _disabled_recall_request_emission_payload(value.get("request_emission"))
        and _disabled_recall_request_carry_payload(value.get("request_carry"))
        and _disabled_cognitive_microstep_payload(value.get("cognitive_microstep"))
        and _disabled_recall_structure_evolution_payload(value.get("structure_evolution"))
    )


def _disabled_thought_event_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema") == SUBJECT_VM_THOUGHT_EVENT_DISABLED_SCHEMA
        and value.get("enabled") is False
        and int(value.get("capacity_per_subject", 0)) == 0
        and int(value.get("max_parent_count", 0)) == 0
        and int(value.get("retention_ticks", 0)) == 0
        and int(value.get("emission_base_cost_units", 0)) == 0
        and int(value.get("emission_per_coordinate_cost_units", 0)) == 0
        and int(value.get("parent_link_cost_units", 0)) == 0
        and int(value.get("retention_per_event_tick_cost_units", 0)) == 0
        and _disabled_thought_event_recall_payload(value.get("recall"))
    )


def _disabled_founder_initialization_payload(value: Any) -> bool:
    if value is None:
        return True
    return (
        isinstance(value, Mapping)
        and value.get("schema") == SUBJECT_VM_FOUNDER_INITIALIZATION_DISABLED_SCHEMA
        and value.get("enabled") is False
    )


def _disabled_topology_physical_cost_payload(value: Any) -> bool:
    if value is None:
        return True
    return (
        isinstance(value, Mapping)
        and value.get("schema") == SUBJECT_VM_TOPOLOGY_PHYSICAL_COST_DISABLED_SCHEMA
        and value.get("enabled") is False
        and int(value.get("active_node_cost_units", 0)) == 0
        and int(value.get("active_edge_cost_units", 0)) == 0
        and float(value.get("energy_per_cost_unit", 0.0)) == 0.0
    )


def _disabled_topology_evolution_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    return (
        value.get("schema") == SUBJECT_VM_TOPOLOGY_EVOLUTION_DISABLED_SCHEMA
        and value.get("enabled") is False
        and float(value.get("mutation_probability", 0.0)) == 0.0
        and float(value.get("node_expression_probability", 0.0)) == 0.0
        and float(value.get("node_operator_probability", 0.0)) == 0.0
        and float(value.get("node_phase_probability", 0.0)) == 0.0
        and float(value.get("node_period_probability", 0.0)) == 0.0
        and int(value.get("max_activation_period", 0)) == 0
        and float(value.get("node_bias_probability", 0.0)) == 0.0
        and float(value.get("bias_mutation_std", 0.0)) == 0.0
        and float(value.get("bias_min", 0.0)) == 0.0
        and float(value.get("bias_max", 0.0)) == 0.0
        and float(value.get("node_input_probability", 0.0)) == 0.0
        and float(value.get("node_trace_probability", 0.0)) == 0.0
        and float(value.get("node_output_probability", 0.0)) == 0.0
        and float(value.get("node_modulation_probability", 0.0)) == 0.0
        and float(value.get("node_structured_operation_field_readout_probability", 0.0)) == 0.0
        and float(value.get("node_retention_probability", 0.0)) == 0.0
        and float(value.get("retention_mutation_std", 0.0)) == 0.0
        and float(value.get("retention_min", 0.0)) == 0.0
        and float(value.get("retention_max", 0.0)) == 0.0
        and float(value.get("edge_expression_probability", 0.0)) == 0.0
        and float(value.get("edge_routing_probability", 0.0)) == 0.0
        and float(value.get("edge_parameter_probability", 0.0)) == 0.0
        and float(value.get("gate_mutation_std", 0.0)) == 0.0
        and float(value.get("gate_min", 0.0)) == 0.0
        and float(value.get("gate_max", 0.0)) == 0.0
        and float(value.get("bandwidth_mutation_std", 0.0)) == 0.0
        and float(value.get("bandwidth_min", 0.0)) == 0.0
        and float(value.get("bandwidth_max", 0.0)) == 0.0
        and int(value.get("max_activation_phase", 0)) == 0
        and int(value.get("max_expressed_nodes", 0)) == 0
        and int(value.get("max_expressed_edges", 0)) == 0
        and int(value.get("birth_mutation_base_cost_units", 0)) == 0
        and int(value.get("birth_mutation_per_field_cost_units", 0)) == 0
        and _disabled_topology_physical_cost_payload(value.get("physical_cost"))
    )


def _disabled_node_local_mutation_linkage_payload(value: Any) -> bool:
    if value is None:
        return True
    return (
        isinstance(value, Mapping)
        and value.get("schema") == SUBJECT_VM_NODE_LOCAL_MUTATION_LINKAGE_DISABLED_SCHEMA
        and value.get("enabled") is False
    )


def _disabled_genome_organization_mutation_payload(value: Any) -> bool:
    if value is None:
        return True
    return (
        isinstance(value, Mapping)
        and value.get("enabled") is False
        and float(value.get("mutation_probability", 0.0)) == 0.0
    )


def _disabled_genome_organization_plane_payload(value: Any) -> bool:
    if value is None:
        return True
    return (
        isinstance(value, Mapping)
        and value.get("enabled") is False
        and _disabled_genome_organization_mutation_payload(value.get("mutation"))
    )


def _disabled_genome_organization_payload(value: Any) -> bool:
    if value is None:
        return True
    return (
        isinstance(value, Mapping)
        and value.get("schema") == SUBJECT_VM_GENOME_ORGANIZATION_DISABLED_SCHEMA
        and value.get("enabled") is False
        and _disabled_genome_organization_plane_payload(value.get("linkage"))
        and _disabled_genome_organization_plane_payload(value.get("ownership"))
    )


def _disabled_feedback_ingress_evolution_payload(value: Any) -> bool:
    if value is None:
        return True
    return (
        isinstance(value, Mapping)
        and value.get("schema") == SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_DISABLED_SCHEMA
        and value.get("enabled") is False
        and float(value.get("mutation_probability", 0.0)) == 0.0
        and float(value.get("port_mutation_probability", 0.0)) == 0.0
        and float(value.get("gate_mutation_probability", 0.0)) == 0.0
        and float(value.get("gate_mutation_std", 0.0)) == 0.0
        and float(value.get("gate_min", 0.0)) == 0.0
        and float(value.get("gate_max", 0.0)) == 0.0
    )


def _disabled_feedback_ingress_physical_cost_payload(value: Any) -> bool:
    if value is None:
        return True
    return (
        isinstance(value, Mapping)
        and value.get("schema") == SUBJECT_VM_FEEDBACK_INGRESS_PHYSICAL_COST_DISABLED_SCHEMA
        and value.get("enabled") is False
        and int(value.get("active_path_cost_units", 0)) == 0
        and float(value.get("energy_per_cost_unit", 0.0)) == 0.0
    )


def _disabled_feedback_ingress_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    evolution = value.get("evolution")
    physical = value.get("physical_cost")
    evolution_disabled = evolution is None or (
        isinstance(evolution, Mapping)
        and evolution.get("schema") == SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_DISABLED_SCHEMA
        and evolution.get("enabled") is False
        and float(evolution.get("mutation_probability", 0.0)) == 0.0
        and float(evolution.get("port_mutation_probability", 0.0)) == 0.0
        and float(evolution.get("gate_mutation_probability", 0.0)) == 0.0
        and float(evolution.get("gate_mutation_std", 0.0)) == 0.0
        and float(evolution.get("gate_min", 0.0)) == 0.0
        and float(evolution.get("gate_max", 0.0)) == 0.0
    )
    physical_disabled = physical is None or (
        isinstance(physical, Mapping)
        and physical.get("schema") == SUBJECT_VM_FEEDBACK_INGRESS_PHYSICAL_COST_DISABLED_SCHEMA
        and physical.get("enabled") is False
        and int(physical.get("active_path_cost_units", 0)) == 0
        and float(physical.get("energy_per_cost_unit", 0.0)) == 0.0
    )
    return (
        value.get("schema") == SUBJECT_VM_FEEDBACK_INGRESS_DISABLED_SCHEMA
        and value.get("enabled") is False
        and float(value.get("fact_clip", 0.0)) == 0.0
        and int(value.get("max_ingress_paths", 0)) == 0
        and int(value.get("interaction_event_slots", 0)) == 0
        and value.get("knowledge_response_schema", SUBJECT_VM_KNOWLEDGE_RESPONSE_INGRESS_DISABLED_SCHEMA) == SUBJECT_VM_KNOWLEDGE_RESPONSE_INGRESS_DISABLED_SCHEMA
        and int(value.get("knowledge_response_slots", 0)) == 0
        and float(value.get("knowledge_outcome_clip", 0.0)) == 0.0
        and value.get("prediction_error_schema", SUBJECT_VM_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA) == SUBJECT_VM_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA
        and float(value.get("prediction_error_clip", 0.0)) == 0.0
        and value.get("recalled_prediction_error_schema", SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA) == SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA
        and float(value.get("recalled_prediction_error_clip", 0.0)) == 0.0
        and evolution_disabled
        and physical_disabled
    )


def _disabled_feedback_plasticity_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    evolution = value.get("evolution")
    evolution_disabled = evolution is None or (
        isinstance(evolution, Mapping)
        and evolution.get("schema") == SUBJECT_VM_FEEDBACK_PLASTICITY_EVOLUTION_DISABLED_SCHEMA
        and evolution.get("enabled") is False
        and float(evolution.get("mutation_probability", 0.0)) == 0.0
        and float(evolution.get("node_eligibility_probability", 0.0)) == 0.0
        and float(evolution.get("edge_eligibility_probability", 0.0)) == 0.0
        and float(evolution.get("disable_probability", 0.0)) == 0.0
        and float(evolution.get("gate_mutation_std", 0.0)) == 0.0
        and float(evolution.get("gate_min", 0.0)) == 0.0
        and float(evolution.get("gate_max", 0.0)) == 0.0
    )
    physical = value.get("physical_cost")
    physical_disabled = physical is None or (
        isinstance(physical, Mapping)
        and physical.get("schema") == SUBJECT_VM_FEEDBACK_PLASTICITY_PHYSICAL_COST_DISABLED_SCHEMA
        and physical.get("enabled") is False
        and int(physical.get("update_base_cost_units", 0)) == 0
        and int(physical.get("per_updated_target_cost_units", 0)) == 0
        and float(physical.get("energy_per_cost_unit", 0.0)) == 0.0
    )
    return (
        value.get("schema") == SUBJECT_VM_FEEDBACK_PLASTICITY_DISABLED_SCHEMA
        and value.get("enabled") is False
        and float(value.get("modulation_clip", 0.0)) == 0.0
        and value.get("modulation_readout_schema", SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA) == SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA
        and float(value.get("step_scale", 0.0)) == 0.0
        and float(value.get("node_bias_delta_clip", 0.0)) == 0.0
        and float(value.get("edge_forward_gate_delta_clip", 0.0)) == 0.0
        and float(value.get("node_bias_bound", 0.0)) == 0.0
        and float(value.get("edge_forward_gate_bound", 0.0)) == 0.0
        and float(value.get("max_l1_delta_per_tick", 0.0)) == 0.0
        and value.get("eligibility_source_schema", SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_LOCAL_SCHEMA) == SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_LOCAL_SCHEMA
        and value.get(
            "emission_carrier_lifecycle_schema",
            SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_DISABLED_SCHEMA,
        )
        == SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_DISABLED_SCHEMA
        and evolution_disabled
        and physical_disabled
    )


def _disabled_interaction_event_reception_payload(value: Any) -> bool:
    if value is None:
        return True
    return (
        isinstance(value, Mapping)
        and value.get("schema") == SUBJECT_VM_INTERACTION_EVENT_RECEPTION_DISABLED_SCHEMA
        and value.get("enabled") is False
        and int(value.get("capacity_per_subject", 0)) == 0
        and int(value.get("retention_ticks", 0)) == 0
    )


def _disabled_signal_projection_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    evolution = value.get("evolution")
    physical = value.get("physical_cost")
    evolution_disabled = evolution is None or (
        isinstance(evolution, Mapping)
        and evolution.get("schema") == SUBJECT_VM_SIGNAL_PROJECTION_EVOLUTION_DISABLED_SCHEMA
        and evolution.get("enabled") is False
        and float(evolution.get("mutation_probability", 0.0)) == 0.0
        and float(evolution.get("port_mutation_probability", 0.0)) == 0.0
        and float(evolution.get("gate_mutation_probability", 0.0)) == 0.0
        and float(evolution.get("gate_mutation_std", 0.0)) == 0.0
        and float(evolution.get("gate_min", 0.0)) == 0.0
        and float(evolution.get("gate_max", 0.0)) == 0.0
    )
    physical_disabled = physical is None or (
        isinstance(physical, Mapping)
        and physical.get("schema") == SUBJECT_VM_SIGNAL_PROJECTION_PHYSICAL_COST_DISABLED_SCHEMA
        and physical.get("enabled") is False
        and int(physical.get("active_path_cost_units", 0)) == 0
        and float(physical.get("energy_per_cost_unit", 0.0)) == 0.0
    )
    return (
        value.get("schema") == SUBJECT_VM_SIGNAL_PROJECTION_DISABLED_SCHEMA
        and value.get("enabled") is False
        and int(value.get("carrier_width", 0)) == 0
        and float(value.get("output_clip", 0.0)) == 0.0
        and int(value.get("max_active_paths", 0)) == 0
        and evolution_disabled
        and physical_disabled
    )


def _disabled_epistemic_readback_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    evolution = value.get("evolution")
    physical = value.get("physical_cost")
    evolution_disabled = evolution is None or (
        isinstance(evolution, Mapping)
        and evolution.get("schema") == SUBJECT_VM_EPISTEMIC_READBACK_EVOLUTION_DISABLED_SCHEMA
        and evolution.get("enabled") is False
        and all(float(evolution.get(name, 0.0)) == 0.0 for name in ("mutation_probability", "port_mutation_probability", "query_gate_mutation_probability", "request_gate_mutation_probability", "gate_mutation_std", "gate_min", "gate_max"))
    )
    physical_disabled = physical is None or (
        isinstance(physical, Mapping)
        and physical.get("schema") == SUBJECT_VM_EPISTEMIC_READBACK_PHYSICAL_COST_DISABLED_SCHEMA
        and physical.get("enabled") is False
        and all(int(physical.get(name, 0)) == 0 for name in ("projection_path_cost_units", "search_copy_cost_units", "read_base_cost_units", "read_per_coordinate_cost_units", "ingress_cost_units"))
        and float(physical.get("energy_per_cost_unit", 0.0)) == 0.0
    )
    return (
        value.get("schema") == SUBJECT_VM_EPISTEMIC_READBACK_DISABLED_SCHEMA
        and value.get("enabled") is False
        and int(value.get("query_width", 0)) == 0
        and float(value.get("query_clip", 0.0)) == 0.0
        and float(value.get("request_threshold", 0.0)) == 0.0
        and float(value.get("similarity_threshold", 0.0)) == 0.0
        and int(value.get("max_query_paths", 0)) == 0
        and int(value.get("max_request_paths", 0)) == 0
        and evolution_disabled and physical_disabled
    )


def _disabled_signal_target_projection_payload(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, Mapping):
        return False
    evolution = value.get("evolution")
    physical = value.get("physical_cost")
    evolution_disabled = evolution is None or (
        isinstance(evolution, Mapping)
        and evolution.get("schema")
        == SUBJECT_VM_SIGNAL_TARGET_PROJECTION_EVOLUTION_DISABLED_SCHEMA
        and evolution.get("enabled") is False
        and float(evolution.get("mutation_probability", 0.0)) == 0.0
        and float(evolution.get("port_mutation_probability", 0.0)) == 0.0
        and float(evolution.get("gate_mutation_probability", 0.0)) == 0.0
        and float(evolution.get("gate_mutation_std", 0.0)) == 0.0
        and float(evolution.get("gate_min", 0.0)) == 0.0
        and float(evolution.get("gate_max", 0.0)) == 0.0
    )
    physical_disabled = physical is None or (
        isinstance(physical, Mapping)
        and physical.get("schema")
        == SUBJECT_VM_SIGNAL_TARGET_PROJECTION_PHYSICAL_COST_DISABLED_SCHEMA
        and physical.get("enabled") is False
        and int(physical.get("active_path_cost_units", 0)) == 0
        and float(physical.get("energy_per_cost_unit", 0.0)) == 0.0
    )
    return (
        value.get("schema") == SUBJECT_VM_SIGNAL_TARGET_PROJECTION_DISABLED_SCHEMA
        and value.get("enabled") is False
        and int(value.get("target_width", 0)) == 0
        and float(value.get("score_clip", 0.0)) == 0.0
        and int(value.get("max_active_paths", 0)) == 0
        and evolution_disabled
        and physical_disabled
    )


def _disabled_structured_operation_field_readout_payload(value: Any) -> bool:
    if value is None:
        return True
    return (
        isinstance(value, Mapping)
        and value.get("schema")
        == SUBJECT_VM_STRUCTURED_OPERATION_FIELD_READOUT_DISABLED_SCHEMA
        and value.get("enabled") is False
        and float(value.get("scalar_clip", 0.0)) == 0.0
    )


def _disabled_prediction_payload(value: Any) -> bool:
    if value is None:
        return True
    return (
        isinstance(value, Mapping)
        and value.get("schema") == SUBJECT_VM_PREDICTION_DISABLED_SCHEMA
        and value.get("enabled") is False
        and int(value.get("max_active_paths", 0)) == 0
        and float(value.get("prediction_clip", 0.0)) == 0.0
        and float(value.get("error_clip", 0.0)) == 0.0
        and float(value.get("learning_rate", 0.0)) == 0.0
        and float(value.get("learned_delta_clip", 0.0)) == 0.0
        and value.get("write_enabled") is False
        and value.get("edge_write_enabled", False) is False
        and float(value.get("edge_learning_rate", 0.0)) == 0.0
        and float(value.get("edge_learned_delta_clip", 0.0)) == 0.0
        and int(value.get("max_edge_write_paths", 0)) == 0
        and value.get("action_conditioning_enabled", False) is False
        and value.get("candidate_projection_enabled", False) is False
        and value.get("action_conditioned_shared_write_enabled", False) is False
        and value.get("action_binding_write_enabled", False) is False
    )


def strip_disabled_subject_vm_section(payload: dict[str, Any]) -> dict[str, Any]:
    """Remove exact inert extensions without changing frozen identities."""
    section = payload.get("subject_vm")
    if not isinstance(section, Mapping):
        return payload
    if isinstance(section, dict):
        activation_section = section.get("activation")
        if isinstance(activation_section, dict):
            epistemic_section = activation_section.get("epistemic_ingress")
            if (
                isinstance(epistemic_section, Mapping)
                and epistemic_section.get(
                    "schema", SUBJECT_VM_EPISTEMIC_INGRESS_DISABLED_SCHEMA
                ) == SUBJECT_VM_EPISTEMIC_INGRESS_DISABLED_SCHEMA
                and epistemic_section.get("enabled", False) is False
            ):
                activation_section.pop("epistemic_ingress", None)
        if (
            isinstance(activation_section, dict)
            and activation_section.get(
                "input_port_schema", SUBJECT_VM_ACTIVATION_DISABLED_SCHEMA
            )
            not in {
                SUBJECT_VM_ENTITY_RELATION_WORKING_SET_INPUT_PORT_SCHEMA,
                SUBJECT_VM_ENTITY_RELATION_CANDIDATE_RESULT_INPUT_PORT_SCHEMA,
                SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
                SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
                SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_RESULT_INPUT_PORT_SCHEMA,
                SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_ADDRESS_INPUT_PORT_SCHEMA,
                SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_ANCESTRY_INPUT_PORT_SCHEMA,
                SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_INPUT_PORT_SCHEMA,
                SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_RELATION_CONTEXT_INPUT_PORT_SCHEMA,
                SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_INPUT_PORT_SCHEMA,
                SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA,
            }
            and int(activation_section.get("entity_reference_capacity", 0)) == 0
            and int(activation_section.get("relation_reference_capacity", 0)) == 0
            and int(activation_section.get("reference_retention_ticks", 0)) == 0
            and tuple(activation_section.get("entity_reference_token_ports", ()))
            == ()
            and tuple(activation_section.get("relation_reference_token_ports", ()))
            == ()
            and tuple(activation_section.get("objective_item_reference_token_ports", ()))
            == ()
        ):
            activation_section.pop("entity_reference_capacity", None)
            activation_section.pop("relation_reference_capacity", None)
            activation_section.pop("reference_retention_ticks", None)
            activation_section.pop("objective_item_capacity", None)
            activation_section.pop("entity_reference_token_ports", None)
            activation_section.pop("relation_reference_token_ports", None)
            activation_section.pop("objective_item_reference_token_ports", None)
            activation_section.pop("candidate_action_token_ports", None)
            activation_section.pop("candidate_argument_token_ports", None)
            if not activation_section.get("pre_mask_candidate_evaluation_enabled", False):
                activation_section.pop("pre_mask_candidate_evaluation_enabled", None)
            if not activation_section.get("emission_credit_capture_enabled", False):
                activation_section.pop("emission_credit_capture_enabled", None)
            if not activation_section.get("trajectory_recording_enabled", False):
                activation_section.pop("trajectory_recording_enabled", None)
    if isinstance(section, dict) and _disabled_trace_payload(section.get("trace")):
        section.pop("trace", None)
    if isinstance(section, dict):
        eligibility_section = section.get("eligibility")
        if isinstance(eligibility_section, dict) and eligibility_section.get(
            "temporal_basis_schema", SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_SCALAR_SCHEMA
        ) == SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_SCALAR_SCHEMA:
            eligibility_section.pop("temporal_basis_schema", None)
            eligibility_section.pop("temporal_mix_clip", None)
        if isinstance(eligibility_section, dict) and eligibility_section.get(
            "policy_decision_schema", SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_DISABLED_SCHEMA
        ) == SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_DISABLED_SCHEMA:
            eligibility_section.pop("policy_decision_schema", None)
        if isinstance(eligibility_section, dict) and eligibility_section.get(
            "canonical_decision_ancestry_carrier_schema",
            SUBJECT_VM_CANONICAL_DECISION_ANCESTRY_CARRIER_DISABLED_SCHEMA,
        ) == SUBJECT_VM_CANONICAL_DECISION_ANCESTRY_CARRIER_DISABLED_SCHEMA:
            eligibility_section.pop("canonical_decision_ancestry_carrier_schema", None)
    if isinstance(section, dict) and _disabled_eligibility_payload(
        section.get("eligibility")
    ):
        section.pop("eligibility", None)
    if isinstance(section, dict):
        association_section = section.get("association")
        if isinstance(association_section, dict) and (
            _disabled_association_fact_read_physical_cost_payload(
                association_section.get("fact_read_physical_cost")
            )
        ):
            association_section.pop("fact_read_physical_cost", None)
    if isinstance(section, dict) and _disabled_association_payload(
        section.get("association")
    ):
        section.pop("association", None)
    if isinstance(section, dict) and _disabled_modulation_payload(
        section.get("modulation")
    ):
        section.pop("modulation", None)
    if isinstance(section, dict) and _disabled_target_binding_payload(
        section.get("target_binding")
    ):
        section.pop("target_binding", None)
    if isinstance(section, dict) and _disabled_update_safety_payload(
        section.get("update_safety")
    ):
        section.pop("update_safety", None)
    if isinstance(section, dict) and _disabled_transaction_payload(
        section.get("transaction")
    ):
        section.pop("transaction", None)
    if isinstance(section, dict) and _disabled_live_write_payload(
        section.get("live_write")
    ):
        section.pop("live_write", None)
    if isinstance(section, dict) and _disabled_evaluation_payload(
        section.get("evaluation")
    ):
        section.pop("evaluation", None)
    if isinstance(section, dict):
        thought_event_section = section.get("thought_event")
        if isinstance(thought_event_section, dict):
            recall_section = thought_event_section.get("recall")
            if isinstance(recall_section, dict) and _disabled_recall_structure_evolution_payload(
                recall_section.get("structure_evolution")
            ):
                recall_section.pop("structure_evolution", None)
            if isinstance(recall_section, dict) and _disabled_recall_request_emission_payload(
                recall_section.get("request_emission")
            ):
                recall_section.pop("request_emission", None)
            if isinstance(recall_section, dict) and _disabled_recall_request_carry_payload(
                recall_section.get("request_carry")
            ):
                recall_section.pop("request_carry", None)
            if isinstance(recall_section, dict) and _disabled_cognitive_microstep_payload(
                recall_section.get("cognitive_microstep")
            ):
                recall_section.pop("cognitive_microstep", None)
            if not recall_section.get("auto_ingest_selected_provenance", False):
                recall_section.pop("auto_ingest_selected_provenance", None)
            if int(recall_section.get("multi_evidence_max_results", 0)) == 0:
                recall_section.pop("multi_evidence_max_results", None)
            if _disabled_thought_event_recall_payload(recall_section):
                thought_event_section.pop("recall", None)
    if isinstance(section, dict) and _disabled_thought_event_payload(
        section.get("thought_event")
    ):
        section.pop("thought_event", None)
    if isinstance(section, dict) and _disabled_founder_initialization_payload(
        section.get("founder_initialization")
    ):
        section.pop("founder_initialization", None)
    if isinstance(section, dict):
        topology_section = section.get("topology_evolution")
        if isinstance(topology_section, dict) and float(
            topology_section.get("node_modulation_probability", 0.0)
        ) == 0.0:
            topology_section.pop("node_modulation_probability", None)
        if isinstance(topology_section, dict) and float(
            topology_section.get("node_trace_probability", 0.0)
        ) == 0.0:
            topology_section.pop("node_trace_probability", None)
        if isinstance(topology_section, dict) and float(
            topology_section.get("node_input_presence_probability", 0.0)
        ) == 0.0:
            topology_section.pop("node_input_presence_probability", None)
        if (
            isinstance(topology_section, dict)
            and topology_section.get(
                "node_input_address_mutation_schema",
                SUBJECT_VM_INPUT_ADDRESS_MUTATION_LEGACY_FLAT_SCHEMA,
            ) == SUBJECT_VM_INPUT_ADDRESS_MUTATION_LEGACY_FLAT_SCHEMA
            and float(topology_section.get("node_input_disable_probability", 0.0)) == 0.0
        ):
            topology_section.pop("node_input_address_mutation_schema", None)
            topology_section.pop("node_input_disable_probability", None)
        if (
            isinstance(topology_section, dict)
            and float(topology_section.get("node_period_probability", 0.0)) == 0.0
            and int(topology_section.get("max_activation_period", 0)) == 0
        ):
            topology_section.pop("node_period_probability", None)
            topology_section.pop("max_activation_period", None)
        if (
            isinstance(topology_section, dict)
            and float(topology_section.get("node_bias_probability", 0.0)) == 0.0
            and float(topology_section.get("bias_mutation_std", 0.0)) == 0.0
            and float(topology_section.get("bias_min", 0.0)) == 0.0
            and float(topology_section.get("bias_max", 0.0)) == 0.0
        ):
            topology_section.pop("node_bias_probability", None)
            topology_section.pop("bias_mutation_std", None)
            topology_section.pop("bias_min", None)
            topology_section.pop("bias_max", None)
        if (
            isinstance(topology_section, dict)
            and float(topology_section.get("node_retention_probability", 0.0)) == 0.0
            and float(topology_section.get("retention_mutation_std", 0.0)) == 0.0
            and float(topology_section.get("retention_min", 0.0)) == 0.0
            and float(topology_section.get("retention_max", 0.0)) == 0.0
        ):
            topology_section.pop("node_retention_probability", None)
            topology_section.pop("retention_mutation_std", None)
            topology_section.pop("retention_min", None)
            topology_section.pop("retention_max", None)
    if isinstance(section, dict) and _disabled_topology_evolution_payload(
        section.get("topology_evolution")
    ):
        section.pop("topology_evolution", None)
    if isinstance(section, dict) and _disabled_node_local_mutation_linkage_payload(
        section.get("node_local_mutation_linkage")
    ):
        section.pop("node_local_mutation_linkage", None)
    if isinstance(section, dict) and _disabled_genome_organization_payload(
        section.get("genome_organization")
    ):
        section.pop("genome_organization", None)
    if isinstance(section, dict):
        feedback_section = section.get("feedback_ingress")
        if isinstance(feedback_section, dict):
            if int(feedback_section.get("interaction_event_slots", 0)) == 0:
                feedback_section.pop("interaction_event_slots", None)
                feedback_section.pop("interaction_event_routing_schema", None)
            elif feedback_section.get("interaction_event_routing_schema", SUBJECT_VM_INTERACTION_EVENT_ROUTING_POSITIONAL_SCHEMA) == SUBJECT_VM_INTERACTION_EVENT_ROUTING_POSITIONAL_SCHEMA:
                feedback_section.pop("interaction_event_routing_schema", None)
            if int(feedback_section.get("knowledge_response_slots", 0)) == 0:
                feedback_section.pop("knowledge_response_slots", None)
                feedback_section.pop("knowledge_response_schema", None)
                feedback_section.pop("knowledge_outcome_clip", None)
            if feedback_section.get("prediction_error_schema", SUBJECT_VM_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA) == SUBJECT_VM_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA:
                feedback_section.pop("prediction_error_schema", None)
                feedback_section.pop("prediction_error_clip", None)
            if feedback_section.get("recalled_prediction_error_schema", SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA) == SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA:
                feedback_section.pop("recalled_prediction_error_schema", None)
                feedback_section.pop("recalled_prediction_error_clip", None)
            if feedback_section.get("candidate_residual_schema", SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_DISABLED_SCHEMA) == SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_DISABLED_SCHEMA:
                feedback_section.pop("candidate_residual_schema", None)
                feedback_section.pop("candidate_residual_clip", None)
            if _disabled_feedback_ingress_evolution_payload(feedback_section.get("evolution")):
                feedback_section.pop("evolution", None)
            if _disabled_feedback_ingress_physical_cost_payload(feedback_section.get("physical_cost")):
                feedback_section.pop("physical_cost", None)
    if isinstance(section, dict) and _disabled_feedback_ingress_payload(
        section.get("feedback_ingress")
    ):
        section.pop("feedback_ingress", None)
    if isinstance(section, dict):
        plasticity_section = section.get("feedback_plasticity")
        if isinstance(plasticity_section, dict) and plasticity_section.get(
            "eligibility_source_schema", SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_LOCAL_SCHEMA
        ) == SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_LOCAL_SCHEMA:
            plasticity_section.pop("eligibility_source_schema", None)
        if isinstance(plasticity_section, dict) and plasticity_section.get(
            "modulation_readout_schema", SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA
        ) == SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA:
            plasticity_section.pop("modulation_readout_schema", None)
        if isinstance(plasticity_section, dict) and not plasticity_section.get(
            "emission_carrier_consumption_enabled", False
        ):
            plasticity_section.pop("emission_carrier_consumption_enabled", None)
        if isinstance(plasticity_section, dict) and not plasticity_section.get(
            "emission_credit_binding_enabled", False
        ):
            plasticity_section.pop("emission_credit_binding_enabled", None)
        if isinstance(plasticity_section, dict) and plasticity_section.get(
            "emission_carrier_lifecycle_schema",
            SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_DISABLED_SCHEMA,
        ) == SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_DISABLED_SCHEMA:
            plasticity_section.pop("emission_carrier_lifecycle_schema", None)
    if isinstance(section, dict) and _disabled_feedback_plasticity_payload(
        section.get("feedback_plasticity")
    ):
        section.pop("feedback_plasticity", None)
    if isinstance(section, dict):
        reception_section = section.get("interaction_event_reception")
        if (
            isinstance(reception_section, dict)
            and reception_section.get("carrier_schema", SUBJECT_VM_INTERACTION_EVENT_RECEPTION_LEGACY_CARRIER_SCHEMA)
            == SUBJECT_VM_INTERACTION_EVENT_RECEPTION_LEGACY_CARRIER_SCHEMA
        ):
            reception_section.pop("carrier_schema", None)
    if isinstance(section, dict) and _disabled_interaction_event_reception_payload(
        section.get("interaction_event_reception")
    ):
        section.pop("interaction_event_reception", None)
    if isinstance(section, dict) and _disabled_signal_projection_payload(
        section.get("signal_projection")
    ):
        section.pop("signal_projection", None)
    if isinstance(section, dict) and _disabled_epistemic_readback_payload(
        section.get("epistemic_readback")
    ):
        section.pop("epistemic_readback", None)
    if isinstance(section, dict) and _disabled_signal_target_projection_payload(
        section.get("signal_target_projection")
    ):
        section.pop("signal_target_projection", None)
    if isinstance(section, dict) and _disabled_structured_operation_field_readout_payload(
        section.get("structured_operation_field_readout")
    ):
        section.pop("structured_operation_field_readout", None)
    if isinstance(section, dict) and _disabled_prediction_payload(section.get("prediction")):
        section.pop("prediction", None)
    if (
        section.get("enabled") is False
        and section.get("schema") == SUBJECT_VM_DISABLED_SCHEMA
        and int(section.get("node_state_width", 0)) == 0
        and section.get("inherit_structure_on_birth") is True
        and tuple(section.get("regions", ())) == ()
        and _disabled_activation_payload(section.get("activation"))
    ):
        payload.pop("subject_vm", None)
    return payload


__all__ = [
    "FORBIDDEN_COGNITIVE_FIELDS",
    "SUBJECT_VM_ACTIVATION_DISABLED_SCHEMA",
    "SUBJECT_VM_ASSOCIATION_DISABLED_SCHEMA",
    "SUBJECT_VM_ASSOCIATION_FACT_COST_DISABLED_SCHEMA",
    "SUBJECT_VM_ASSOCIATION_FACT_COST_SCHEMA",
    "SUBJECT_VM_ASSOCIATION_SCHEMA",
    "SUBJECT_VM_ACTIVATION_SCHEMA",
    "SUBJECT_VM_DISABLED_SCHEMA",
    "SUBJECT_VM_ELIGIBILITY_DISABLED_SCHEMA",
    "SUBJECT_VM_ELIGIBILITY_SCHEMA",
    "SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_SCALAR_SCHEMA",
    "SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA",
    "SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_DISABLED_SCHEMA",
    "SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA",
    "SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA",
    "SUBJECT_VM_CANONICAL_DECISION_ANCESTRY_CARRIER_DISABLED_SCHEMA",
    "SUBJECT_VM_CANONICAL_DECISION_ANCESTRY_CARRIER_SCHEMA",
    "SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA",
    "SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_FACT_CAUSAL_SCHEMA",
    "SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA",
    "SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_LOCAL_SCHEMA",
    "SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA",
    "SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_DISABLED_SCHEMA",
    "SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA",
    "SUBJECT_VM_TOPOLOGY_EVOLUTION_DISABLED_SCHEMA",
    "SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA",
    "SUBJECT_VM_FOUNDER_INITIALIZATION_DISABLED_SCHEMA",
    "SUBJECT_VM_FOUNDER_INITIALIZATION_SCHEMA",
    "SUBJECT_VM_INPUT_ADDRESS_MUTATION_LEGACY_FLAT_SCHEMA",
    "SUBJECT_VM_INPUT_ADDRESS_MUTATION_SCHEMA_TREE_SCHEMA",
    "SUBJECT_VM_INPUT_ADDRESS_MUTATION_OPERATIONS_SCHEMA",
    "SUBJECT_VM_NODE_LOCAL_MUTATION_LINKAGE_DISABLED_SCHEMA",
    "SUBJECT_VM_NODE_LOCAL_MUTATION_LINKAGE_SCHEMA",
    "SUBJECT_VM_GENOME_ORGANIZATION_DISABLED_SCHEMA",
    "SUBJECT_VM_GENOME_ORGANIZATION_SCHEMA",
    "SUBJECT_VM_TOPOLOGY_PHYSICAL_COST_DISABLED_SCHEMA",
    "SUBJECT_VM_TOPOLOGY_PHYSICAL_COST_SCHEMA",
    "SubjectVMTopologyEvolutionConfig",
    "SubjectVMNodeLocalMutationLinkageConfig",
    "SubjectVMTopologyPhysicalCostConfig",
    "SUBJECT_VM_FEEDBACK_INGRESS_DISABLED_SCHEMA",
    "SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA",
    "SUBJECT_VM_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA",
    "SUBJECT_VM_PREDICTION_ERROR_INGRESS_SCHEMA",
    "SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA",
    "SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_SCHEMA",
    "SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_DISABLED_SCHEMA",
    "SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA",
    "SUBJECT_VM_FEEDBACK_INGRESS_PHYSICAL_COST_DISABLED_SCHEMA",
    "SUBJECT_VM_FEEDBACK_INGRESS_PHYSICAL_COST_SCHEMA",
    "SUBJECT_VM_INTERACTION_EVENT_ROUTING_POSITIONAL_SCHEMA",
    "SUBJECT_VM_INTERACTION_EVENT_ROUTING_PERMUTATION_INVARIANT_SUM_SCHEMA",
    "SUBJECT_VM_FEEDBACK_ACTION_WIDTH",
    "SUBJECT_VM_FEEDBACK_EVENT_WIDTH",
    "SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH",
    "SUBJECT_VM_KNOWLEDGE_RESPONSE_INGRESS_DISABLED_SCHEMA",
    "SUBJECT_VM_KNOWLEDGE_RESPONSE_INGRESS_SCHEMA",
    "SUBJECT_VM_KNOWLEDGE_RESPONSE_CONTEXT_BITS",
    "SUBJECT_VM_KNOWLEDGE_RESPONSE_OUTCOME_WIDTH",
    "SUBJECT_VM_KNOWLEDGE_RESPONSE_CARRIER_WIDTH",
    "SUBJECT_VM_BASE_INPUT_PORT_WIDTH",
    "SUBJECT_VM_ENTITY_REFERENCE_FEATURE_WIDTH",
    "SUBJECT_VM_CANDIDATE_RESULT_FEATURE_WIDTH",
    "SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH",
    "SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_WIDTH",
    "SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_POSITION_COUNT",
    "SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_WIDTH",
    "SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_SLOT_COUNT",
    "SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURES_PER_SLOT",
    "SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURE_WIDTH",
    "SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_FEATURE_WIDTH",
    "SUBJECT_VM_ENTITY_RELATION_WORKING_SET_INPUT_PORT_SCHEMA",
    "SUBJECT_VM_ENTITY_RELATION_CANDIDATE_RESULT_INPUT_PORT_SCHEMA",
    "SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA",
    "SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA",
    "SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_RESULT_INPUT_PORT_SCHEMA",
    "SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_ADDRESS_INPUT_PORT_SCHEMA",
    "SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_ANCESTRY_INPUT_PORT_SCHEMA",
    "SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_INPUT_PORT_SCHEMA",
    "SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_RELATION_CONTEXT_INPUT_PORT_SCHEMA",
    "SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_INPUT_PORT_SCHEMA",
    "SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_SOURCE_RECALL_MATCH_INPUT_PORT_SCHEMA",
    "SUBJECT_VM_INPUT_PORT_SCHEMA",
    "SUBJECT_VM_EPISTEMIC_INGRESS_DISABLED_SCHEMA",
    "SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA",
    "SUBJECT_VM_EPISTEMIC_INGRESS_WIDTH",
    "SUBJECT_VM_MODULATION_DISABLED_SCHEMA",
    "SUBJECT_VM_MODULATION_FACT_WIDTH",
    "SUBJECT_VM_MODULATION_SCHEMA",
    "SUBJECT_VM_MODULATION_TARGET_NAMES",
    "SUBJECT_VM_MODULATION_TARGET_WIDTH",
    "SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA",
    "SUBJECT_VM_OUTPUT_PORT_SCHEMA",
    "SUBJECT_VM_REGION_NAMES",
    "SUBJECT_VM_STAGE1_SCHEMA",
    "SUBJECT_VM_STAGE2_SCHEMA",
    "SUBJECT_VM_STAGE3_SCHEMA",
    "SUBJECT_VM_STAGE3B_SCHEMA",
    "SUBJECT_VM_STAGE3B2_SCHEMA",
    "SUBJECT_VM_STAGE3B3_SCHEMA",
    "SUBJECT_VM_STAGE3C1_SCHEMA",
    "SUBJECT_VM_STAGE3C2_SCHEMA",
    "SUBJECT_VM_STAGE3C3_SCHEMA",
    "SUBJECT_VM_STAGE3C4_SCHEMA",
    "SUBJECT_VM_STAGE3C5_SCHEMA",
    "SUBJECT_VM_TARGET_BINDING_DISABLED_SCHEMA",
    "SUBJECT_VM_TARGET_BINDING_SCHEMA",
    "SUBJECT_VM_UPDATE_SAFETY_DISABLED_SCHEMA",
    "SUBJECT_VM_UPDATE_SAFETY_SCHEMA",
    "SUBJECT_VM_TRANSACTION_DISABLED_SCHEMA",
    "SUBJECT_VM_TRANSACTION_SCHEMA",
    "SUBJECT_VM_LIVE_WRITE_DISABLED_SCHEMA",
    "SUBJECT_VM_LIVE_WRITE_SCHEMA",
    "SUBJECT_VM_EVALUATION_DISABLED_SCHEMA",
    "SUBJECT_VM_EVALUATION_SCHEMA",
    "SUBJECT_VM_TRACE_DISABLED_SCHEMA",
    "SUBJECT_VM_TRACE_SCHEMA",
    "SUBJECT_VM_THOUGHT_EVENT_DISABLED_SCHEMA",
    "SUBJECT_VM_THOUGHT_EVENT_SCHEMA",
    "SUBJECT_VM_THOUGHT_EVENT_RECALL_DISABLED_SCHEMA",
    "SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA",
    "SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_SCHEMA",
    "SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_MULTI_INGRESS_SCHEMA",
    "SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA",
    "SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA",
    "SUBJECT_VM_RECALL_REQUEST_EMISSION_DISABLED_SCHEMA",
    "SUBJECT_VM_RECALL_REQUEST_EMISSION_GRAPH_TOKEN_SCHEMA",
    "SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA",
    "SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_ADDRESSED_OPERATION_SCHEMA",
    "SUBJECT_VM_RECALL_REQUEST_CARRY_DISABLED_SCHEMA",
    "SUBJECT_VM_RECALL_REQUEST_CARRY_NEXT_ACTIVATION_SCHEMA",
    "SUBJECT_VM_RECALL_REQUEST_CARRY_EVIDENCE_LIFECYCLE_SCHEMA",
    "SUBJECT_VM_RECALL_EXCLUSION_HISTORY_MAX_CAPACITY",
    "SUBJECT_VM_COGNITIVE_MICROSTEP_DISABLED_SCHEMA",
    "SUBJECT_VM_COGNITIVE_MICROSTEP_SCHEMA",
    "SUBJECT_VM_COGNITIVE_MICROSTEP_ORDERED_BUDGET_SCHEMA",
    "SUBJECT_VM_INTERMEDIATE_THOUGHT_EVENT_DISABLED_SCHEMA",
    "SUBJECT_VM_INTERMEDIATE_THOUGHT_EVENT_SCHEMA",
    "SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_DISABLED_SCHEMA",
    "SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_SCHEMA",
    "SUBJECT_VM_RECALL_STRUCTURE_COST_DISABLED_SCHEMA",
    "SUBJECT_VM_RECALL_STRUCTURE_COST_SCHEMA",
    "SUBJECT_VM_RECALL_PHYSICAL_COST_DISABLED_SCHEMA",
    "SUBJECT_VM_RECALL_PHYSICAL_COST_SCHEMA",
    "SUBJECT_VM_SIGNAL_PROJECTION_DISABLED_SCHEMA",
    "SUBJECT_VM_SIGNAL_PROJECTION_SCHEMA",
    "SUBJECT_VM_SIGNAL_PROJECTION_EVOLUTION_DISABLED_SCHEMA",
    "SUBJECT_VM_SIGNAL_PROJECTION_EVOLUTION_SCHEMA",
    "SUBJECT_VM_SIGNAL_PROJECTION_PHYSICAL_COST_DISABLED_SCHEMA",
    "SUBJECT_VM_SIGNAL_PROJECTION_PHYSICAL_COST_SCHEMA",
    "SUBJECT_VM_EPISTEMIC_READBACK_DISABLED_SCHEMA",
    "SUBJECT_VM_EPISTEMIC_READBACK_SCHEMA",
    "SUBJECT_VM_EPISTEMIC_READBACK_EVOLUTION_DISABLED_SCHEMA",
    "SUBJECT_VM_EPISTEMIC_READBACK_EVOLUTION_SCHEMA",
    "SUBJECT_VM_EPISTEMIC_READBACK_PHYSICAL_COST_DISABLED_SCHEMA",
    "SUBJECT_VM_EPISTEMIC_READBACK_PHYSICAL_COST_SCHEMA",
    "SUBJECT_VM_SIGNAL_TARGET_PROJECTION_DISABLED_SCHEMA",
    "SUBJECT_VM_SIGNAL_TARGET_PROJECTION_SCHEMA",
    "SUBJECT_VM_SIGNAL_TARGET_PROJECTION_EVOLUTION_DISABLED_SCHEMA",
    "SUBJECT_VM_SIGNAL_TARGET_PROJECTION_EVOLUTION_SCHEMA",
    "SUBJECT_VM_SIGNAL_TARGET_PROJECTION_PHYSICAL_COST_DISABLED_SCHEMA",
    "SUBJECT_VM_SIGNAL_TARGET_PROJECTION_PHYSICAL_COST_SCHEMA",
    "SUBJECT_VM_STRUCTURED_OPERATION_FIELD_READOUT_DISABLED_SCHEMA",
    "SUBJECT_VM_STRUCTURED_OPERATION_FIELD_READOUT_SCHEMA",
    "SUBJECT_VM_STRUCTURED_OPERATION_FIELD_ENUM_WIDTH",
    "SUBJECT_VM_STRUCTURED_OPERATION_FIELD_REFERENCE_WIDTH",
    "SUBJECT_VM_STRUCTURED_OPERATION_FIELD_COEFFICIENT_WIDTH",
    "SUBJECT_VM_PREDICTION_DISABLED_SCHEMA",
    "SUBJECT_VM_PREDICTION_SCHEMA",
    "SUBJECT_VM_THOUGHT_EVENT_RECALL_CONTENT_MODES",
    "SubjectVMEpistemicIngressConfig",
    "SubjectVMActivationConfig",
    "SubjectVMAssociationConfig",
    "SubjectVMAssociationFactReadPhysicalCostConfig",
    "SubjectVMConfig",
    "SubjectVMFounderInitializationConfig",
    "SubjectVMGenomeOrganizationConfig",
    "SubjectVMGenomeOrganizationPlaneConfig",
    "SubjectVMGenomeOrganizationMutationConfig",
    "SubjectVMPredictionConfig",
    "SubjectVMStructuredOperationFieldReadoutConfig",
    "SubjectVMModulationConfig",
    "SubjectVMEligibilityConfig",
    "SubjectVMRegionConfig",
    "SubjectVMTargetBindingConfig",
    "SubjectVMUpdateSafetyConfig",
    "SubjectVMTransactionConfig",
    "SubjectVMLiveWriteConfig",
    "SubjectVMEvaluationConfig",
    "SubjectVMFeedbackIngressConfig",
    "subject_vm_feedback_event_width",
    "subject_vm_entity_relation_working_set_enabled",
    "subject_vm_candidate_result_input_enabled",
    "subject_vm_objective_item_input_enabled",
    "subject_vm_objective_item_feedback_input_enabled",
    "subject_vm_objective_item_target_address_input_enabled",
    "subject_vm_objective_item_parent_address_input_enabled",
    "subject_vm_objective_item_candidate_context_input_enabled",
    "subject_vm_base_input_port_width",
    "subject_vm_epistemic_ingress_enabled",
    "subject_vm_input_port_width",
    "subject_vm_recall_input_width",
    "subject_vm_prediction_error_feedback_start",
    "subject_vm_prediction_error_ingress_enabled",
    "subject_vm_recalled_prediction_error_feedback_start",
    "subject_vm_recalled_prediction_error_ingress_enabled",
    "SubjectVMFeedbackIngressEvolutionConfig",
    "SubjectVMFeedbackIngressPhysicalCostConfig",
    "SubjectVMTraceConfig",
    "SubjectVMThoughtEventConfig",
    "SubjectVMThoughtEventRecallConfig",
    "SubjectVMRecallRequestEmissionConfig",
    "SubjectVMRecallRequestCarryConfig",
    "SubjectVMCognitiveMicrostepConfig",
    "SubjectVMRecallStructureEvolutionConfig",
    "SubjectVMRecallStructureCostConfig",
    "SubjectVMRecallPhysicalCostConfig",
    "SubjectVMSignalProjectionConfig",
    "SubjectVMSignalProjectionEvolutionConfig",
    "SubjectVMSignalProjectionPhysicalCostConfig",
    "SubjectVMEpistemicReadbackConfig",
    "SubjectVMEpistemicReadbackEvolutionConfig",
    "SubjectVMEpistemicReadbackPhysicalCostConfig",
    "SubjectVMSignalTargetProjectionConfig",
    "SubjectVMSignalTargetProjectionEvolutionConfig",
    "SubjectVMSignalTargetProjectionPhysicalCostConfig",
    "load_subject_vm_config",
    "strip_disabled_subject_vm_section",
    "validate_subject_vm_config",
]
