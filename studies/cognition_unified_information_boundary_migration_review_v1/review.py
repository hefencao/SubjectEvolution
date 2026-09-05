from __future__ import annotations

from dataclasses import replace
import hashlib
import inspect
import json
from pathlib import Path

from se.execution import RESOURCE_CHANNELS
from se.subject_vm.config import (
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURE_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH,
    SUBJECT_VM_ENTITY_REFERENCE_FEATURE_WIDTH,
    subject_vm_input_port_width,
    validate_subject_vm_config,
)
from se.subject_vm.entity_relation_working_set import bind_operation_references
from se.subject_vm.ports import SUBJECT_VM_INPUT_PORTS, subject_vm_input_port_names
from se.subject_vm.profiles import unified_subject_vm_capability_config
from se.subject_vm.recall_request import SubjectVMCognitionOperationBatch, SubjectVMThoughtEventRecallRequest
from se.subject_vm.thought_event import SubjectVMThoughtEventArena

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
SCHEMA = "se-cognition-unified-information-boundary-migration-review-v1"
CLASSIFICATION = (
    "EXISTING_86D_FACT_ONLY_SCHEMA_QUALIFIED_AS_MIGRATION_BASELINE_"
    "376D_DERIVED_JOIN_ECHO_RETIREMENT_SUPPORTED_ITEM_SOURCE_EXACT_RECALL_SEAM_MISSING_"
    "FIVE_COORDINATE_ACTUATOR_COMPLETION_CONFIG_VALID_TRACE_CODEBOOK_FULLY_SATURATED_"
    "KNOWLEDGE_ACCELERATOR_NOT_GENETIC_SELECTION_PREREQUISITE_PREFLIGHT_NEXT"
)
NEXT_P0 = "PREFLIGHT_SUBJECT_VM_FACT_ONLY_ITEM_SOURCE_ADDRESSED_RECALL_MIGRATION"
GENETIC_BASELINE = "REVIEW_UNASSISTED_LONG_HORIZON_GENETIC_SELECTION_TREND_BASELINE"
KNOWLEDGE_AXIS = "REVIEW_UNIFIED_SUBJECT_GRAPH_STRUCTURED_KNOWLEDGE_PROPAGATION_ADMISSION"

SOURCES = (
    "src/se/subject_vm/profiles.py",
    "src/se/subject_vm/config.py",
    "src/se/subject_vm/ports.py",
    "src/se/subject_vm/entity_relation_working_set.py",
    "src/se/subject_vm/recall_request.py",
    "src/se/subject_vm/thought_event.py",
    "src/se/subject_vm/runtime.py",
    "src/se/execution.py",
    "docs/alignment/SUBJECT_GRAPH_UNIFIED_CAPABILITY_AUTHORITY.md",
    "docs/alignment/DEEP_PREDICTION_RECALL_LATENT_ALIGNMENT.md",
    "docs/KNOWLEDGE_ARCHITECTURE.md",
    "docs/迭代/v0.465_production_f1_intervention_debt_substrate_gradient_scale_source-first审查.md",
    "docs/迭代/v0.466_horizontal_exchange_emergence_single_parent_knowledge_priority_source-first审查.md",
    "docs/迭代/v0.604_generic_subject_vm_semantic_ingress_capacity_and_horizontal_knowledge_realign_source-first审查.md",
)


def fsha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def csha(value: object) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def req(text: str, *needles: str) -> None:
    missing = [needle for needle in needles if needle not in text]
    if missing:
        raise RuntimeError(f"authority/source drift: {missing}")


def build_review() -> dict[str, object]:
    text = {p: (PROJECT / p).read_text(encoding="utf-8") for p in SOURCES}
    req(
        text["src/se/subject_vm/profiles.py"],
        "candidate_argument_token_ports=(16, 17, 18)",
        "objective_item_reference_token_ports=(6, 7, 19, 21)",
        "query_token_ports=(20,)",
    )
    req(
        text["src/se/subject_vm/entity_relation_working_set.py"],
        "item_target_ids[bound_items] = normalized_view.objective_item_target_entity_ids",
        "self.objective_item_source_event_id",
        "The parent item is an exact structural handle supplied by the",
    )
    req(
        text["src/se/subject_vm/recall_request.py"],
        "address_entity_ids",
        "address_relation_event_ids",
        "objective_item_reference_ids",
    )
    req(
        text["src/se/subject_vm/thought_event.py"],
        "Structural addresses are an explicit provenance intersection",
        "self.event_entity_tags",
        "self.event_relation_ids",
    )
    req(
        text["src/se/subject_vm/runtime.py"],
        "_bind_committed_objective_item_sources",
        "Preserve explicit world target and relation provenance as bounded",
    )
    req(
        text["docs/KNOWLEDGE_ARCHITECTURE.md"],
        "legacy control",
        "knowledge OFF",
        "Subject Graph / ThoughtEvent / recall",
    )
    req(
        text["docs/迭代/v0.465_production_f1_intervention_debt_substrate_gradient_scale_source-first审查.md"],
        "环境/selection gradient稳定性不足",
        "当前 clonal ecological scale不足",
    )
    req(
        text["docs/迭代/v0.466_horizontal_exchange_emergence_single_parent_knowledge_priority_source-first审查.md"],
        "genetic search 的横向组合",
        "lifetime discovery 的横向复用",
    )
    req(
        text["docs/迭代/v0.604_generic_subject_vm_semantic_ingress_capacity_and_horizontal_knowledge_realign_source-first审查.md"],
        "376/462 = 81.385%",
        "272/288 = 94.444%",
        "22/24 = 91.667%",
    )

    cfg = unified_subject_vm_capability_config()
    current = cfg.activation
    current_width = subject_vm_input_port_width(current)

    fact_activation = replace(
        current,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
    )
    fact_cfg = replace(cfg, activation=fact_activation)
    validate_subject_vm_config(fact_cfg)
    fact_width = subject_vm_input_port_width(fact_activation)
    fact_names = subject_vm_input_port_names(fact_activation)

    derived_needles = (
        "target-reference",
        "parent-reference",
        "candidate-action",
        "candidate-argument",
        "relation-reference-slot",
        "source-recall-position",
    )
    derived_counts = {needle: sum(needle in name for name in fact_names) for needle in derived_needles}
    if any(derived_counts.values()):
        raise RuntimeError(f"fact-only schema unexpectedly exposes derived joins: {derived_counts}")

    base_width = len(SUBJECT_VM_INPUT_PORTS)
    entity_width = int(fact_activation.entity_reference_capacity) * int(SUBJECT_VM_ENTITY_REFERENCE_FEATURE_WIDTH)
    relation_width = int(fact_activation.relation_reference_capacity) * (
        2 + 2 * int(fact_activation.entity_reference_capacity)
    )
    item_base_width = int(fact_activation.objective_item_capacity) * int(SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH)
    item_feedback_width = int(fact_activation.objective_item_capacity) * int(
        SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_WIDTH
    )
    if base_width + entity_width + relation_width + item_base_width + item_feedback_width != fact_width:
        raise RuntimeError("86D fact-only decomposition drifted")

    echo_width = current_width - fact_width
    target_width = int(current.entity_reference_capacity) * int(current.objective_item_capacity)
    parent_width = int(current.objective_item_capacity) ** 2
    candidate_action_width = int(current.objective_item_capacity) * int(
        SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_WIDTH
    )
    candidate_argument_width = int(current.objective_item_capacity) * int(
        SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURE_WIDTH
    )
    relation_context_width = int(current.objective_item_capacity) * int(current.relation_reference_capacity)
    source_recall_width = int(current.objective_item_capacity) * 4
    if sum(
        (
            target_width,
            parent_width,
            candidate_action_width,
            candidate_argument_width,
            relation_context_width,
            source_recall_width,
        )
    ) != echo_width:
        raise RuntimeError("derived echo decomposition drifted")

    completed_arg_ports = (16, 17, 18, 22, 23)
    completed_activation = replace(
        fact_activation,
        candidate_argument_token_ports=completed_arg_ports,
    )
    completed_cfg = replace(cfg, activation=completed_activation)
    validate_subject_vm_config(completed_cfg)
    fixed_ports = set(
        completed_activation.entity_reference_token_ports
        + completed_activation.relation_reference_token_ports
        + completed_activation.objective_item_reference_token_ports
        + completed_activation.candidate_action_token_ports
        + completed_activation.candidate_argument_token_ports
        + cfg.thought_event.recall.request_emission.query_token_ports
    )

    recall_fields = set(SubjectVMThoughtEventRecallRequest.__dataclass_fields__)
    operation_fields = set(SubjectVMCognitionOperationBatch.__dataclass_fields__)
    exact_event_address_fields = {
        name for name in recall_fields if "address" in name and "event" in name
    }
    # relation event address exists, but there is no generic exact ThoughtEvent ID include-address.
    generic_event_address_exists = any(
        name in recall_fields
        for name in ("address_event_ids", "address_thought_event_ids", "required_event_ids")
    )
    if generic_event_address_exists:
        raise RuntimeError("exact ThoughtEvent address seam already exists; review is stale")
    if "objective_item_reference_ids" not in operation_fields:
        raise RuntimeError("operation lost ObjectiveItem exact sidecar")

    as_recall_source = inspect.getsource(SubjectVMCognitionOperationBatch.as_recall_request)
    if "objective_item_reference_ids" in as_recall_source:
        raise RuntimeError("ObjectiveItem reference is already propagated into Shared Recall")
    select_source = inspect.getsource(SubjectVMThoughtEventArena.select_latent_token_query_prior)
    if "address_entity_ids" not in select_source or "address_relation_event_ids" not in select_source:
        raise RuntimeError("existing addressed recall owner drifted")

    result: dict[str, object] = {
        "schema": SCHEMA,
        "classification": CLASSIFICATION,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "fresh_family_selected": False,
        "input_migration": {
            "current_width": current_width,
            "existing_fact_only_schema": SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
            "fact_only_width": fact_width,
            "new_input_schema_required": False,
            "retained_fact_surface": {
                "base": base_width,
                "entity_working_set": entity_width,
                "relation_working_set": relation_width,
                "objective_item_facts": item_base_width,
                "objective_item_world_feedback": item_feedback_width,
            },
            "retired_derived_echo_width": echo_width,
            "retired_derived_echo_fraction_of_current": echo_width / current_width,
            "retired_families": {
                "item_target_join": target_width,
                "item_parent_join": parent_width,
                "item_candidate_action_echo": candidate_action_width,
                "item_candidate_argument_echo": candidate_argument_width,
                "item_relation_join": relation_context_width,
                "item_source_recall_equality_join": source_recall_width,
            },
            "fact_only_derived_join_name_counts": derived_counts,
        },
        "existing_sidecar_reuse": {
            "graph_can_emit_objective_item_reference": True,
            "item_reference_resolves_exact_stable_item_id": True,
            "item_reference_can_restore_item_target_sidecar": True,
            "objective_item_source_thought_event_id_is_already_bound_after_exact_commit": True,
            "thought_event_retains_original_graph_token": True,
            "thought_event_retains_target_and_relation_provenance_sidecars": True,
            "selected_recall_can_reingest_target_relation_provenance": True,
        },
        "missing_seam": {
            "id": "OBJECTIVE_ITEM_SOURCE_EXACT_THOUGHT_EVENT_ADDRESSED_RECALL",
            "operation_has_objective_item_reference_sidecar": True,
            "recall_request_has_generic_exact_event_include_address": generic_event_address_exists,
            "current_structural_recall_addresses": sorted(exact_event_address_fields),
            "current_operation_to_recall_drops_objective_item_reference": True,
            "required_semantics": "When the graph emits exactly one live ObjectiveItem reference, resolve that item's already-bound source ThoughtEvent ID as a structural include-address; Shared Recall must return only that exact strict-prior event or fail closed if missing/stale/evicted. The event ID never enters neural float or similarity scoring.",
        },
        "actuator_capacity_completion": {
            "current_argument_port_count": len(current.candidate_argument_token_ports),
            "ordinary_share_coordinate_count": int(RESOURCE_CHANNELS) + 1,
            "current_unreachable_share_coordinates": list(
                range(len(current.candidate_argument_token_ports), int(RESOURCE_CHANNELS) + 1)
            ),
            "existing_spare_trace_ports": [22, 23],
            "candidate_argument_ports_migration": list(completed_arg_ports),
            "migration_config_valid_without_trace_width_growth": True,
            "trace_width": int(cfg.trace.token_width),
            "fixed_consumer_port_count_after_completion": len(fixed_ports),
            "spare_trace_ports_after_completion": sorted(
                set(range(int(cfg.trace.token_width))) - fixed_ports
            ),
            "interpretation": "LOW_COST_COMPLETE_OPERATION_CODEBOOK_BASELINE_NOT_SEMANTIC_FREE_LATENT_QUALIFICATION",
        },
        "migration_architecture": {
            "phase_a": [
                "REUSE_EXISTING_86D_FACT_ONLY_INPUT_SCHEMA",
                "KEEP_STABLE_IDENTITY_PROVENANCE_AS_SIDECARS",
                "ADD_OBJECTIVE_ITEM_SOURCE_EXACT_EVENT_ADDRESSED_RECALL",
                "COMPLETE_SHARE_ARGUMENT_OUTPUT_3_TO_5_USING_EXISTING_SPARE_TRACE_PORTS",
            ],
            "phase_a_does_not": [
                "DELETE_OBJECTIVE_ITEM_OWNER_OR_CHECKPOINT_STATE",
                "DELETE_LEGACY_462D_SCHEMA",
                "CLAIM_24D_OPERATION_TOKEN_IS_GENERAL_SEMANTIC_FREE_LATENT",
                "ADD_SEMANTIC_BINDER_OR_SECOND_MEMORY",
            ],
            "phase_b_open_question": "Whether ThoughtEvent latent memory should later be separated from the fully saturated physical/candidate operation codebook remains an independent architecture question. Phase A must not pre-answer it.",
        },
        "evolution_and_knowledge_ordering": {
            "knowledge_is_required_for_baseline_genetic_selection_trend": False,
            "knowledge_role": "ACCELERATOR_AND_HORIZONTAL_DISCOVERY_REUSE_AXIS",
            "knowledge_on_still_requires_genetic_evolution": True,
            "knowledge_on_can_coevolve_storage_routing_verification_and_accumulated_content": True,
            "knowledge_off_baseline_requirement": "Under sufficiently long stationary/recurrent ordinary ecology, heritable variation must be able to produce a non-neutral population/ancestry response without any inter-entity structured-knowledge route. Absence of knowledge is not an admissible explanation for a complete absence of long-horizon genetic selection response.",
            "trend_not_required_to_be": "A monotonic positive sign for one designer-chosen cognition metric across every source/world.",
            "trend_should_be_measured_as": [
                "HERITABLE_VARIANT_TO_ORDINARY_REPRODUCTIVE_CONSEQUENCE_ASSOCIATION",
                "DESCENDANT_OR_ANCESTRY_MASS_ENRICHMENT_BEYOND_NEUTRAL_DRIFT",
                "COHORT_LEVEL_ADAPTIVE_RESPONSE_OR_EFFICIENCY_CHANGE_ACROSS_GENERATIONS",
                "PERSISTENCE_UNDER_KNOWLEDGE_OFF_CONTROL",
            ],
            "knowledge_on_later_contrast_should_measure": [
                "TIME_TO_ADAPTIVE_RESPONSE",
                "SAMPLE_EFFICIENCY_OF_DISCOVERY_REUSE",
                "RETENTION_AND_RECOMBINATION_OF_LIFETIME_DISCOVERIES",
                "COEVOLUTION_OF_SENDER_RECEIVER_STORAGE_ROUTING_VERIFICATION",
            ],
        },
        "direction": {
            "next_p0": NEXT_P0,
            "after_migration_genetic_baseline": GENETIC_BASELINE,
            "knowledge_axis": KNOWLEDGE_AXIS,
            "knowledge_axis_blocks_genetic_baseline": False,
            "selection_V7_authorized": False,
        },
        "source_identity": [
            {"path": p, "sha256": fsha(PROJECT / p)} for p in SOURCES
        ],
    }
    result["canonical_sha256"] = csha(result)
    return result


def main() -> None:
    data = build_review()
    (STUDY / "review.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"classification": data["classification"], "canonical_sha256": data["canonical_sha256"]}))


if __name__ == "__main__":
    main()
