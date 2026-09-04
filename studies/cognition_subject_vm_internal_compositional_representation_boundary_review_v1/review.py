from __future__ import annotations

from collections import defaultdict
import hashlib
import inspect
import json
from pathlib import Path

from se.execution import RESOURCE_CHANNELS
from se.knowledge.system import KnowledgeSystem
from se.subject_vm import config as c
from se.subject_vm.entity_relation_working_set import SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH
from se.subject_vm.input_address_mutation import subject_vm_input_port_descriptors
from se.subject_vm.profiles import unified_subject_vm_capability_config

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
SCHEMA = "se-cognition-subject-vm-internal-compositional-representation-boundary-review-v1"
CLASSIFICATION = (
    "SEMANTIC_INGRESS_CAPACITY_DRIFT_CONFIRMED_ARGUMENT_ABI_MOSTLY_UNREACHABLE_"
    "TRACE_CONSUMER_FIXED_SEMANTIC_SATURATION_CONFIRMED_LEGACY_KNOWLEDGE_SHORTCUTS_"
    "NOT_ADMISSIBLE_UNIFIED_INFORMATION_BOUNDARY_MIGRATION_NEXT"
)
NEXT_P0 = "REVIEW_UNIFIED_SUBJECT_INFORMATION_REPRESENTATION_BOUNDARY_MIGRATION_SOURCE_FIRST"
KNOWLEDGE_REENTRY = "REVIEW_UNIFIED_SUBJECT_GRAPH_STRUCTURED_KNOWLEDGE_PROPAGATION_ADMISSION"

SOURCES = (
    "src/se/subject_vm/config.py",
    "src/se/subject_vm/ports.py",
    "src/se/subject_vm/entity_relation_working_set.py",
    "src/se/subject_vm/action_candidate.py",
    "src/se/runtime/subject_vm_activation.py",
    "src/se/execution.py",
    "src/se/subject_vm/input_address_mutation.py",
    "src/se/subject_vm/profiles.py",
    "src/se/cfg.py",
    "src/se/subject_vm/feedback_ingress.py",
    "src/se/subject_vm/ownership.py",
    "src/se/knowledge/system.py",
    "src/se/information.py",
    "docs/PROJECT_GOVERNANCE.md",
    "docs/alignment/DEEP_PREDICTION_RECALL_LATENT_ALIGNMENT.md",
    "docs/alignment/SUBJECT_GRAPH_UNIFIED_CAPABILITY_AUTHORITY.md",
    "docs/alignment/SUBJECT_GENOME_DEVELOPMENT_AUTHORITY.md",
    "docs/迭代/v0.252_实体ObjectiveItem候选上下文绑定治理.md",
    "docs/迭代/v0.553_generic_subject_vm_input_address_encoding_evolvability_search_geometry_source-first审查.md",
    "docs/迭代/v0.554_generic_subject_vm_schema_factorized_input_address_sampler机械预检.md",
    "docs/迭代/v0.565_generic_subject_vm_input_binding_operation_ecological_source_health预注册.md",
    "docs/迭代/v0.592_generic_subject_vm_operation_token_trace_projection_search_geometry_source-first审查.md",
    "docs/迭代/v0.466_horizontal_exchange_emergence_single_parent_knowledge_priority_source-first审查.md",
)


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: object) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def require(text: str, *needles: str) -> None:
    missing = [needle for needle in needles if needle not in text]
    if missing:
        raise RuntimeError(f"authority/source drift: {missing}")


def _tree_probability_mass() -> dict[str, float | int]:
    cfg = unified_subject_vm_capability_config().activation
    descriptors = subject_vm_input_port_descriptors(cfg)
    children: dict[tuple[str, ...], set[str]] = defaultdict(set)
    for descriptor in descriptors:
        prefix: tuple[str, ...] = ()
        for component in descriptor.path:
            children[prefix].add(component)
            prefix = prefix + (component,)

    def probability(path: tuple[str, ...]) -> float:
        prefix: tuple[str, ...] = ()
        result = 1.0
        for component in path:
            result /= len(children[prefix])
            prefix = prefix + (component,)
        return result

    candidate_argument_mass = 0.0
    reachable_argument_mass = 0.0
    unreachable_argument_mass = 0.0
    candidate_argument_count = 0
    reachable_argument_count = 0
    for descriptor in descriptors:
        path = descriptor.path
        if "candidate-argument" not in path:
            continue
        candidate_argument_count += 1
        mass = probability(path)
        candidate_argument_mass += mass
        index = path.index("candidate-argument")
        argument = path[index + 1]
        reachable = False
        if argument == "argument-0":
            if path[index + 2] == "value":
                reachable = True
            elif path[index + 2] == "coordinate" and path[index + 3] in {
                "coordinate-0",
                "coordinate-1",
                "coordinate-2",
            }:
                reachable = True
        if reachable:
            reachable_argument_count += 1
            reachable_argument_mass += mass
        else:
            unreachable_argument_mass += mass
    return {
        "candidate_argument_leaf_count": candidate_argument_count,
        "reachable_candidate_argument_leaf_count": reachable_argument_count,
        "unreachable_candidate_argument_leaf_count": candidate_argument_count
        - reachable_argument_count,
        "candidate_argument_mass": candidate_argument_mass,
        "reachable_candidate_argument_mass": reachable_argument_mass,
        "unreachable_candidate_argument_mass": unreachable_argument_mass,
    }


def build_review() -> dict[str, object]:
    source_text = {path: (PROJECT / path).read_text(encoding="utf-8") for path in SOURCES}
    require(
        source_text["src/se/subject_vm/config.py"],
        "SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_SLOT_COUNT = 8",
        "SUBJECT_VM_KNOWLEDGE_RESPONSE_CONTEXT_BITS = 32",
        "SUBJECT_VM_KNOWLEDGE_RESPONSE_CARRIER_WIDTH",
        "The token is a continuous graph-produced readout.",
    )
    require(
        source_text["src/se/subject_vm/action_candidate.py"],
        "if positive_actions.size > 1:",
        "if positive_args.size > 1:",
    )
    require(
        source_text["src/se/runtime/subject_vm_activation.py"],
        "coordinates = np.full(argument_width, -1, dtype=np.int16)",
        "source_coordinates = np.asarray(",
    )
    require(
        source_text["src/se/execution.py"],
        "if active.size != 1:",
        "(channels < 0)",
        "(channels > RESOURCE_CHANNELS)",
    )
    require(
        source_text["docs/PROJECT_GOVERNANCE.md"],
        "声明容量必须等于执行容量",
        "不得保留\"基因可变但表型不可见\"的中性漂移面",
    )
    require(
        source_text["docs/alignment/DEEP_PREDICTION_RECALL_LATENT_ALIGNMENT.md"],
        "unresolved intermediate state 如果存在，应首先作为 Subject Graph 产生并由 graph state/ThoughtEvent 维持的 latent content 解释",
        "暴露更多 sidecar",
    )
    require(
        source_text["docs/alignment/SUBJECT_GRAPH_UNIFIED_CAPABILITY_AUTHORITY.md"],
        "属于 structural sidecar/lifecycle/provenance",
        "进入 neural float 的内容必须有独立的中性 schema 和 exact owner binding",
    )
    require(
        source_text["docs/迭代/v0.252_实体ObjectiveItem候选上下文绑定治理.md"],
        "Action one-hot (bounded route vocabulary)",
        "per-argument coordinate one-hot + clipped argument value",
    )
    require(
        source_text["docs/迭代/v0.553_generic_subject_vm_input_address_encoding_evolvability_search_geometry_source-first审查.md"],
        "current input width=462",
        "candidate-argument",
        "288/462",
        "320/462",
    )
    require(
        source_text["docs/迭代/v0.592_generic_subject_vm_operation_token_trace_projection_search_geometry_source-first审查.md"],
        "consumer ABI当前使用22个坐标",
        "另有2个未占用坐标",
    )
    require(
        source_text["docs/迭代/v0.466_horizontal_exchange_emergence_single_parent_knowledge_priority_source-first审查.md"],
        "genetic search 的横向组合",
        "lifetime discovery 的横向复用",
        "REVIEW_UNIFIED_SUBJECT_GRAPH_STRUCTURED_KNOWLEDGE_PROPAGATION_ADMISSION",
        "不新建第二 cognition network",
    )
    require(
        source_text["src/se/cfg.py"],
        "subject_vm knowledge response ingress forbids legacy knowledge policy influence",
        "subject_vm knowledge response ingress must expose all physically possible holder copies",
    )
    require(
        source_text["src/se/subject_vm/ownership.py"],
        "active Subject VM is the sole optional action-routing owner",
        "knowledge-policy-residual",
    )
    require(
        source_text["src/se/subject_vm/feedback_ingress.py"],
        "for bit in range(SUBJECT_VM_KNOWLEDGE_RESPONSE_CONTEXT_BITS)",
        "action_start + int(knowledge_actions[copy_row])",
    )

    cfg = unified_subject_vm_capability_config()
    activation = cfg.activation
    input_width = c.subject_vm_input_port_width(activation)
    objective_items = int(activation.objective_item_capacity)
    argument_slots = int(c.SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_SLOT_COUNT)
    argument_features_per_slot = int(c.SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURES_PER_SLOT)
    argument_width_per_item = argument_slots * argument_features_per_slot
    candidate_argument_total = objective_items * argument_width_per_item
    emitted_argument_coordinates = len(tuple(activation.candidate_argument_token_ports))
    potentially_nonzero_per_item = emitted_argument_coordinates + 1
    potentially_nonzero_total = objective_items * potentially_nonzero_per_item
    structurally_zero_total = candidate_argument_total - potentially_nonzero_total
    world_share_coordinates = int(RESOURCE_CHANNELS) + 1

    base_width = int(c.SUBJECT_VM_BASE_INPUT_PORT_WIDTH)
    entity_width = int(activation.entity_reference_capacity) * int(c.SUBJECT_VM_ENTITY_REFERENCE_FEATURE_WIDTH)
    relation_width = int(activation.relation_reference_capacity) * (
        2 + 2 * int(activation.entity_reference_capacity)
    )
    item_base = objective_items * int(c.SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH)
    item_feedback = objective_items * int(c.SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_WIDTH)
    item_target = objective_items * int(activation.entity_reference_capacity)
    item_parent = objective_items * objective_items
    item_action = objective_items * int(c.SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_WIDTH)
    item_relation = objective_items * int(activation.relation_reference_capacity)
    item_source_recall = objective_items * int(c.SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_POSITION_COUNT)
    derived_item_echo_width = item_target + item_parent + item_action + candidate_argument_total + item_relation + item_source_recall
    objective_item_total = item_base + item_feedback + derived_item_echo_width
    if base_width + entity_width + relation_width + objective_item_total != input_width:
        raise RuntimeError("462D current ingress decomposition drifted")

    trace_width = int(cfg.trace.token_width)
    query_ports = tuple(int(value) for value in cfg.thought_event.recall.request_emission.query_token_ports)
    fixed_consumer_ports = set(
        tuple(activation.entity_reference_token_ports)
        + tuple(activation.relation_reference_token_ports)
        + tuple(activation.objective_item_reference_token_ports)
        + tuple(activation.candidate_action_token_ports)
        + tuple(activation.candidate_argument_token_ports)
        + query_ports
    )
    if any(port < 0 or port >= trace_width for port in fixed_consumer_ports):
        raise RuntimeError("fixed operation consumer port outside trace width")

    tree_mass = _tree_probability_mass()
    legacy_flat_denominator = input_width + 1  # active ports plus disabled state
    plan_source = inspect.getsource(KnowledgeSystem.plan_transfers)
    if "channel_loss" not in plan_source or "classification_error" not in plan_source:
        raise RuntimeError("legacy knowledge transfer channel semantics drifted")

    knowledge_carrier_width = int(c.SUBJECT_VM_KNOWLEDGE_RESPONSE_CARRIER_WIDTH)
    if knowledge_carrier_width != 45:
        raise RuntimeError("knowledge response carrier width drifted")

    review: dict[str, object] = {
        "schema": SCHEMA,
        "classification": CLASSIFICATION,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "fresh_family_selected": False,
        "current_ingress": {
            "total_width": input_width,
            "base_width": base_width,
            "entity_reference_width": entity_width,
            "relation_reference_width": relation_width,
            "objective_item_total_width": objective_item_total,
            "objective_item_base_width": item_base,
            "objective_item_feedback_width": item_feedback,
            "objective_item_target_address_width": item_target,
            "objective_item_parent_address_width": item_parent,
            "objective_item_action_width": item_action,
            "objective_item_argument_width": candidate_argument_total,
            "objective_item_relation_address_width": item_relation,
            "objective_item_source_recall_match_width": item_source_recall,
            "derived_objective_item_echo_width": derived_item_echo_width,
            "derived_objective_item_echo_fraction": derived_item_echo_width / input_width,
        },
        "candidate_argument_capacity_audit": {
            "objective_item_capacity": objective_items,
            "declared_argument_slots_per_item": argument_slots,
            "declared_coordinate_width_per_slot": argument_slots,
            "declared_argument_features_per_slot": argument_features_per_slot,
            "declared_neural_argument_width": candidate_argument_total,
            "current_graph_emission_argument_coordinates": emitted_argument_coordinates,
            "current_graph_emission_max_arguments_per_candidate": 1,
            "ordinary_share_valid_argument_coordinates": world_share_coordinates,
            "ordinary_share_unreachable_from_graph_coordinates": list(
                range(emitted_argument_coordinates, world_share_coordinates)
            ),
            "storage_argument_slots": int(SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH),
            "potentially_nonzero_neural_argument_dimensions": potentially_nonzero_total,
            "structurally_unreachable_neural_argument_dimensions": structurally_zero_total,
            "structurally_unreachable_fraction": structurally_zero_total / candidate_argument_total,
            "legacy_flat_unreachable_argument_proposal_mass": structurally_zero_total
            / legacy_flat_denominator,
            "schema_factorized_tree": tree_mass,
            "capacity_contract_violation_class": "PRODUCER_DECLARED_NEURAL_ABI_AND_ACTUATOR_CAPACITY_MISMATCH",
        },
        "trace_consumer_audit": {
            "continuous_trace_width": trace_width,
            "fixed_consumer_semantic_port_count": len(fixed_consumer_ports),
            "fixed_consumer_fraction": len(fixed_consumer_ports) / trace_width,
            "fixed_consumer_ports": sorted(fixed_consumer_ports),
            "spare_ports": sorted(set(range(trace_width)) - fixed_consumer_ports),
            "mutation_sampler_semantic_blind": True,
            "consumer_interpretation_semantic_blind": False,
            "reclassification": "CONTINUOUS_CARRIER_WITH_FIXED_OPERATION_CODEBOOK_NOT_GENERAL_SEMANTIC_FREE_LATENT",
        },
        "knowledge_reentry_audit": {
            "legacy_knowledge_storage_content_verification_cost_plane_exists": True,
            "role_neutral_signal_event_transport_exists": True,
            "legacy_knowledge_transfer_reuses_signal_event_transport": False,
            "legacy_knowledge_transfer_has_own_channel_loss_and_corruption": True,
            "subject_vm_knowledge_response_carrier_width_per_copy": knowledge_carrier_width,
            "knowledge_response_context_bits": int(c.SUBJECT_VM_KNOWLEDGE_RESPONSE_CONTEXT_BITS),
            "knowledge_response_action_onehot_width": int(c.SUBJECT_VM_FEEDBACK_ACTION_WIDTH),
            "knowledge_response_outcome_width": int(c.SUBJECT_VM_KNOWLEDGE_RESPONSE_OUTCOME_WIDTH),
            "knowledge_response_requires_all_physically_possible_copies": True,
            "legacy_knowledge_action_residual_forbidden_with_active_subject_vm": True,
            "legacy_latent_router_is_not_admitted_as_second_cognition_owner": True,
            "existing_knowledge_response_ingress_admitted_as_natural_unified_route": False,
        },
        "route_drift_chain": [
            "REAL_IDENTIFIABILITY_SEAM",
            "FIXED_STRUCTURAL_ONEHOT_NEURAL_ABI",
            "INPUT_WIDTH_AND_SPARSE_SEARCH_GEOMETRY_EXPANSION",
            "SCHEMA_FACTORIZED_MUTATION_PRIOR",
            "ASSISTED_HOST_LINKAGE_AND_FIXED_SCAFFOLD_DIAGNOSTICS",
        ],
        "alignment_conclusions": {
            "stable_identity_and_provenance_remain_sidecars": True,
            "graph_generated_intermediate_state_should_prefer_graph_state_thought_event_latent": True,
            "more_sidecar_exposure_is_not_deeper_cognition": True,
            "declared_capacity_must_match_executed_capacity": True,
            "do_not_add_new_semantic_coordinate_or_second_cognition_network": True,
        },
        "direction_reorder": [
            {
                "priority": 0,
                "id": NEXT_P0,
                "purpose": "Freeze a minimal unified information interface and compatibility/migration plan: physical/objective evidence may cross owner boundaries; stable identities stay sidecars; graph-derived candidate/parent/relation/source-match composition must not be reflexively re-expanded as fixed neural code; actuator parameter capacity must be complete.",
            },
            {
                "priority": 1,
                "id": KNOWLEDGE_REENTRY,
                "purpose": "Re-enter v0.466 structured knowledge as a near-term emergence axis after the representation boundary is frozen. Reuse knowledge content/storage/verification/cost, physical SignalEvent transport, and Subject Graph/ThoughtEvent cognition; legacy knowledge transport and knowledge-to-action residual remain controls, not the natural unified route.",
            },
            {
                "priority": 2,
                "id": "REVIEW_ORDINARY_ECOLOGICAL_SELECTION_GRADIENT_WITH_HORIZONTAL_INFORMATION_EXTERNALITIES",
                "purpose": "Re-evaluate ecological consequence/selection gradients after a legitimate horizontal information path exists, because useful partial cognition may benefit other entities and need not have stable isolated-individual fitness sign.",
            },
            {
                "priority": 3,
                "id": "REVIEW_REMAINING_HEREDITARY_COMPOSITION_OR_OWNERSHIP_BOTTLENECK_AFTER_INFORMATION_RECOVERY",
                "purpose": "Use existing two-parent/recombination substrate as an optional treatment; admit no new linkage/duplication/ownership mechanism unless U0 representation, horizontal knowledge and ordinary gradients still leave a hereditary composition bottleneck.",
            },
        ],
        "mechanism_dispositions": {
            "shrink_288d_immediately": "DEFER_TO_COMPATIBILITY_MIGRATION_REVIEW_NOT_DIRECT_PATCH",
            "new_semantic_binder_or_coordinate": "REJECT",
            "legacy_knowledge_policy_residual": "CONTROL_ONLY_SECOND_ACTION_OWNER_FORBIDDEN",
            "legacy_knowledge_latent_router": "REPRESENTATION_REFERENCE_OR_CONTROL_ONLY_NOT_SECOND_COGNITION_OWNER",
            "legacy_knowledge_transfer_channel": "CONTROL_ONLY_DO_NOT_PROMOTE_OVER_SIGNAL_EVENT_TRANSPORT",
            "knowledge_response_45d_per_copy_bus": "COMPONENT_EXISTS_BUT_NOT_NATURAL_UNIFIED_ROUTE",
            "two_parent_fixed_locus_recombination": "EXISTING_OPTIONAL_SUBSTRATE_NO_NEW_HEREDITY_ENGINEERING_PRIORITY",
            "birth_compiled_ownership": "LONG_TERM_HYPOTHESIS_DEFER",
        },
        "decision": {
            "fresh_science_authorized": False,
            "shared_runtime_repair_authorized": False,
            "selection_qualification": False,
            "V7_authorized": False,
            "next_p0": NEXT_P0,
            "knowledge_reentry_after_representation_boundary": KNOWLEDGE_REENTRY,
        },
        "source_identity": [
            {"path": path, "sha256": file_sha(PROJECT / path)} for path in SOURCES
        ],
    }
    review["canonical_sha256"] = canonical_sha(review)
    return review


def main() -> None:
    review = build_review()
    (STUDY / "review.json").write_text(
        json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "classification": review["classification"],
                "canonical_sha256": review["canonical_sha256"],
            }
        )
    )


if __name__ == "__main__":
    main()
