from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from se.subject_vm.profiles import unified_subject_vm_capability_config
import se.subject_vm.config as vmcfg
from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import canonical_sha256

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "review.json"
NEXT = "DESIGN_GENERIC_SUBJECT_VM_GRAPH_OWNED_STRUCTURED_OPERATION_FIELD_READOUT"

CANONICAL = {
    "v0604": (
        ROOT / "studies/cognition_subject_vm_internal_compositional_representation_boundary_review_v1/review.json",
        "a3b0d5fda68a8d6f121611e9ce4908092252dc9d3720d3d290a4a4d99c135328",
    ),
    "v0605": (
        ROOT / "studies/cognition_unified_information_boundary_migration_review_v1/review.json",
        "28fdf13b983ea55be18e37b9a332b317b34c978353e5b25c6ac78d8d4f307104",
    ),
    "v0965": (
        ROOT / "studies/knowledge_split_axis_donor_vocabulary_supply_design_v1/design.json",
        "4eda4f627d7c441329b35070a2aa8ce1467f29b0a83d5d42b062b51dadfa5df0",
    ),
}
SOURCE_SHA = {
    "src/se/subject_vm/action_candidate.py": "d99a09e6537473bc9cc1a3f7219c1ba66226aca44f0650a68c51a226832227b5",
    "src/se/subject_vm/activation.py": "0ab35fd523f201bccd8946066612d2b417bb8f655a1140108d56b9c8c8450183",
    "src/se/policy.py": "18044dd34f8433a16474557578929eaf17e8865f867d6e2b5c07d36f77e71b8c",
    "src/se/intents.py": "8db61890cac3f04c37b835cb79569d7a3480a54c416aca398461929121dbfdfc",
    "src/se/subject_vm/entity_relation_working_set.py": "35f1d099bdf531c7160a51d031b2af45e52367a57bbcab7787bb9f7743fb5283",
    "src/se/subject_vm/target_projection.py": "afdb398c50ce998a28e1534cf97f87300062d9da07cc16f6d516f6322a7b342b",
    "src/se/subjects/object_interaction_intent.py": "f8268574d2a575fab4a0f337d847e983a92ab40aa93a017216feb6050abc31f8",
    "src/se/runtime/subject_vm_activation.py": "561f60e9f7369b25eba5d670409c79f0d18627f7b5b2af791e239c1839137786",
    "src/se/runtime/simulation_step_support.py": "9dbb326604247a90d17c59ded5b18596792013562b4e28ef85e52bd8f51e5348",
    "src/se/subject_vm/profiles.py": "f7e689f4f1b43c6096167a97f4901a68e523466cc81d88f38735745c339df3f1",
}


def _load_exact(path: Path, expected: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    body = dict(value)
    got = body.pop("canonical_sha256", None)
    if got != expected or canonical_sha256(body) != expected:
        raise RuntimeError(f"canonical drift: {path}")
    return value


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _text(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def build_review() -> dict[str, Any]:
    history = {name: _load_exact(path, sha) for name, (path, sha) in CANONICAL.items()}
    for relative, expected in SOURCE_SHA.items():
        got = _sha(ROOT / relative)
        if got != expected:
            raise RuntimeError(f"source drift: {relative}: {got}")

    cfg = unified_subject_vm_capability_config()
    activation = cfg.activation
    action_candidate = _text("src/se/subject_vm/action_candidate.py")
    activation_source = _text("src/se/subject_vm/activation.py")
    policy = _text("src/se/policy.py")
    intents = _text("src/se/intents.py")
    working_set = _text("src/se/subject_vm/entity_relation_working_set.py")
    target_projection = _text("src/se/subject_vm/target_projection.py")
    object_intent = _text("src/se/subjects/object_interaction_intent.py")
    runtime_activation = _text("src/se/runtime/subject_vm_activation.py")
    sim_support = _text("src/se/runtime/simulation_step_support.py")
    v0522 = _text("docs/迭代/v0.522_role-neutral_current-observed_entity_targeted_move_social_owner_admission_source-first审查.md")

    facts = {
        "historical_artifacts_exact": len(history) == 3,
        "source_hashes_exact": all(_sha(ROOT / p) == s for p, s in SOURCE_SHA.items()),
        "v0965_axis_supply_unqualified": history["v0965"]["decision"]["axis_complete_source_qualified"] is False,
        "v0965_reopens_representation_review": history["v0965"]["decision"]["representation_review_reopened"] is True,
        "v0604_fixed_operation_codebook_debt": history["v0604"]["trace_consumer_audit"]["reclassification"] == "CONTINUOUS_CARRIER_WITH_FIXED_OPERATION_CODEBOOK_NOT_GENERAL_SEMANTIC_FREE_LATENT",
        "v0605_phase_b_open": "separated" in history["v0605"]["migration_architecture"]["phase_b_open_question"],
        "current_input_fact_only_86d": activation.input_port_schema == "objective-entity-relation-objective-item-feedback-input-ports-v1" and vmcfg.subject_vm_input_port_width(activation) == 86,
        "current_trace_width24": int(cfg.trace.token_width) == 24,
        "current_candidate_action_ports8": tuple(activation.candidate_action_token_ports) == tuple(range(8, 16)),
        "current_candidate_argument_ports5": tuple(activation.candidate_argument_token_ports) == (16, 17, 18, 22, 23),
        "ordinary_graph_outputs_are_additive_continuous_potentials": "potentials[batch_index, port] += contribution" in activation_source,
        "ordinary_subject_vm_potentials_add_to_policy_logits": "logits = logits + subject_vm_logits" in policy,
        "ordinary_action_uses_generic_categorical_sampler": "categorical_from_logits(" in policy and "temperature=self.cfg.policy.temperature" in policy,
        "ordinary_action_physical_mask_is_runtime_owned": "mask[:, Action.SHARE] = partner_exists > 0" in policy,
        "candidate_action_requires_exact_one_positive": "positive_actions = np.flatnonzero" in action_candidate and "ambiguous_action_rows" in action_candidate,
        "candidate_argument_multi_positive_drops": "if positive_args.size > 1:" in action_candidate and "accounting.ambiguous_argument_rows += 1" in action_candidate,
        "candidate_action_not_final_action_selector": "The existing sampled Action remains the arbitration authority" in intents,
        "candidate_route_requires_policy_action_match": "if candidate_action != int(policy_intents.action[position]):" in intents,
        "candidate_action_still_needed_for_pre_mask_objective_fact": "if action == int(Action.REPRODUCE):" in runtime_activation and "if action != int(Action.SHARE):" in runtime_activation,
        "candidate_residual_is_value_neutral": "The residual is ``supply - demand``" in action_candidate and "feasible = residuals >= 0.0" in action_candidate,
        "objective_item_persists_action_and_arguments": "self.objective_item_action_id[row, slot]" in working_set and "self.objective_item_argument_coordinate[row, slot] = coordinates[index]" in working_set,
        "objective_item_candidate_context_not_graph_visible_current": vmcfg.subject_vm_objective_item_candidate_context_input_enabled(activation) is False,
        "objective_item_feedback_is_graph_visible_current": vmcfg.subject_vm_objective_item_feedback_input_enabled(activation) is True,
        "objective_item_continuation_auto_carries_target_only": "objective_item_target_entity_ids" in action_candidate and "objective_item_argument_coordinates" not in action_candidate[action_candidate.index("def derive_action_candidates"):action_candidate.index("__all__ =")],
        "signal_target_projection_currently_disabled": cfg.signal_target_projection.enabled is False,
        "signal_target_projection_is_sparse_port_score": "storage.node_target_port[row]>=0" in target_projection and "scores[bi,port]+=" in target_projection,
        "signal_target_projection_uses_runtime_argmax": "np.argmax(masked,axis=1)" in target_projection,
        "object_intent_has_shared_slot_categorical_scorer": "picked, prob, _ = categorical_from_logits" in object_intent,
        "object_intent_has_channel_categorical_scorer": "ch,cp,_=categorical_from_logits" in object_intent,
        "object_intent_is_external_inherited_policy_owner": "subject_object_intent_gene_start" in object_intent and "genotype" in object_intent,
        "historical_owner_rule_rejects_duplicate_inherited_target_selector": "再造一套 inherited partner selector会重复 target-selection owner" in v0522,
        "legacy_partner_selector_is_fixed_first_not_evolvable": "This named seam is intentionally *not* an evolvable selector yet" in policy,
        "world_settlement_candidate_feedback_keeps_action_parameter_provenance": "action_ids=action_ids" in sim_support and "argument_coordinates=argument_coordinates.copy()" in sim_support,
        "zero_simulation": True,
        "zero_world_steps": True,
        "no_shared_runtime_change": True,
    }

    owner_audit = {
        "ORDINARY_ACTION_POLICY": {
            "existing": True,
            "graph_owned_continuous_evidence": True,
            "generic_categorical_discretization": True,
            "physical_mask": True,
            "covers_structured_target_or_argument_fields": False,
            "decision": "POSITIVE_ARCHITECTURE_PATTERN_NOT_DIRECT_FIELD_OWNER",
        },
        "CURRENT_EXACT_OPERATION_TOKEN": {
            "existing": True,
            "pre_mask_hypothetical_action_identity": True,
            "final_action_authority": False,
            "dynamic_parameter_choice_without_literal_ports": False,
            "decision": "PRESERVE_AS_LEGACY_CONTROL_BUT_NOT_ACCEPT_AS_ONLY_LONG_TERM_REPRESENTATION",
        },
        "OBJECTIVE_ITEM": {
            "existing": True,
            "persists_action_target_argument_outcome": True,
            "current_graph_reads_candidate_context": False,
            "creates_first_parameter_exploration": False,
            "solves_identity_permuted_target_role": False,
            "decision": "REUSE_PROVENANCE_MEMORY_NOT_SELECTION_OWNER",
        },
        "SIGNAL_TARGET_PROJECTION": {
            "existing": True,
            "current_profile_enabled": False,
            "graph_scores_slots": True,
            "one_port_per_node_sparse_geometry": True,
            "signal_specific": True,
            "decision": "MECHANICAL_PATTERN_ONLY_NOT_GENERAL_ACTION_PARAMETER_OWNER",
        },
        "SUBJECT_OBJECT_INTENT_SCORER": {
            "existing": True,
            "shared_slot_and_channel_scorer": True,
            "subject_graph_owner": False,
            "lifetime_learning_owner": False,
            "decision": "MECHANICAL_PATTERN_ONLY_REUSE_WOULD_DUPLICATE_COGNITION_OWNER",
        },
        "FIXED_FIRST_PARTNER": {
            "existing": True,
            "evolvable": False,
            "graph_owned": False,
            "decision": "NOT_SOLUTION",
        },
    }

    route_comparison = {
        "R0_KEEP_LITERAL_CODEBOOK_AND_SEARCH_MORE": {
            "decision": "REJECT",
            "reason": "v0.965 deep U0 and favorable random mixing already make same-geometry source searching low information value",
        },
        "R1_DROP_CANDIDATE_ACTION_AND_BIND_ONLY_AFTER_POLICY_SAMPLE": {
            "decision": "REJECT_AS_COMPLETE_SOLUTION",
            "reason": "candidate Action is redundant for final arbitration but still carries pre-mask hypothetical objective-fact identity; removing it alone also leaves four-way argument/target choice unresolved",
        },
        "R2_REUSE_OBJECTIVE_ITEM_ARGUMENT_DIRECTLY": {
            "decision": "PARTIAL_ONLY",
            "reason": "the item already persists parameter provenance, but current 86D graph does not receive candidate-context echo, and item continuation cannot create first exploration or identity-permuted role selection",
        },
        "R3_GENERALIZE_SIGNAL_TARGET_SPARSE_PORT_PROJECTION": {
            "decision": "REJECT_AS_COMPLETE_SOLUTION",
            "reason": "it remains one-port-per-node and therefore retains the same preformed-alternative geometry; it is also a disabled SIGNAL-specific physical owner",
        },
        "R4_REUSE_SUBJECT_OBJECT_INHERITED_SCORER": {
            "decision": "REJECT",
            "reason": "it is a separate inherited policy owner without SubjectGraph lifetime Learning; prior architecture explicitly rejects duplicating target-selection cognition this way",
        },
        "R5_SCALAR_INDEX_QUANTIZATION": {
            "decision": "REJECT",
            "reason": "mapping one scalar to a categorical coordinate would impose arbitrary ordinal geometry and make nearby numeric values an unjustified semantic prior",
        },
        "R6_GRAPH_OWNED_STRUCTURED_OPERATION_FIELD_READOUT": {
            "decision": "ADMIT_DESIGN_ONLY",
            "reason": "a general final-actuator readout can reuse the accepted continuous-evidence-to-discrete-choice pattern while keeping physical field masks/addresses explicit, without requiring internal task-entry one-hot codewords; exact representation, learning/credit and cost remain to be designed",
        },
    }

    contracts = {
        "final_sampled_action_remains_existing_policy_authority": True,
        "structured_field_readout_cannot_resample_or_override_action": True,
        "physical_field_vocabulary_may_be_fixed_at_actuator_boundary": True,
        "internal_thought_representation_must_not_require_one_literal_channel_per_physical_choice": True,
        "runtime_may_mask_physically_invalid_options_but_not_rank_semantic_utility": True,
        "field_choice_scores_must_be_graph_owned": True,
        "categorical_draw_must_use_existing_counter_based_random_owner_or_equivalent_exact_identity": True,
        "target_choice_must_be_equivariant_to_working_set_slot_permutation": True,
        "raw_channel_choice_must_not_encode_hidden_X_or_historical_success": True,
        "continuous_argument_value_requires_separate_explicit_contract": True,
        "objective_item_and_relation_sidecars_remain_provenance_not_selector": True,
        "pre_mask_hypothetical_candidate_evaluation_must_not_be_silently_broken": True,
        "legacy_exact_codebook_must_remain_available_as_control_until_replacement_qualified": True,
        "do_not_restore_candidate_context_derived_echo_to_86d_input": True,
        "do_not_reuse_subject_object_policy_as_second_cognition_network": True,
        "do_not_promote_signal_target_projection_as_general_owner": True,
        "no_runtime_argmax_or_topk_can_supply_semantic_winner_without_graph_scores": True,
        "first_design_must_compare_dense_field_heads_low_rank_latent_readout_and_option_conditioned_shared_scorer": True,
        "first_design_must_include_learning_credit_and_exploration_not_only_forward_decode": True,
        "knowledge_packet_semantics_must_be_reviewed_if_24d_trace_stops_being_operation_codebook": True,
        "no_shared_runtime_implementation_in_this_review": True,
        "H128_transfer_G_selection_remain_hold": True,
    }

    value: dict[str, Any] = {
        "schema": "se-cognition-operation-codebook-dynamic-parameter-choice-review-v1",
        "status": "GENERAL_FIXED_OPERATION_CODEBOOK_GAP_SUPPORTED_EXISTING_OWNERS_PARTIAL_GRAPH_OWNED_STRUCTURED_OPERATION_FIELD_READOUT_DESIGN_ADMITTED",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "owner_audit": owner_audit,
        "route_comparison": route_comparison,
        "architecture_findings": {
            "necessary_boundary": "final physical Action/target/argument addressing is discrete and may expose fixed actuator field identities/masks",
            "unnecessary_assumption_under_review": "internal cognition must first express exact-positive fixed semantic token ports for every parameter alternative",
            "ordinary_action_precedent": "SubjectGraph contributes continuous additive Action potentials; existing policy owns masked categorical physical Action sampling",
            "candidate_action_duality": "candidate Action is not final Action authority but remains meaningful for optional pre-mask hypothetical objective-fact evaluation",
            "memory_boundary": "ObjectiveItem stores action/target/argument/outcome provenance but current 86D input intentionally does not re-expose candidate-context echo",
            "missing_owner": "no current unified-SubjectGraph owner converts a role-neutral internal state into dynamically selectable bounded target/argument field choices without literal per-choice trace/output ports",
        },
        "decision": {
            "mechanism_admission": "DESIGN_ONLY",
            "selected_next": NEXT,
            "shared_runtime_change_authorized": False,
            "fresh_simulation_authorized": False,
            "legacy_codebook_removed": False,
            "H128_authorized": False,
        },
        "claim_boundary": "Zero-Simulation source/architecture review. It supports a general representation gap: current structured parameter choices depend on a fixed exact-positive operation codebook even though ordinary Action already uses graph-owned continuous evidence plus a generic discrete physical selector. Existing ObjectiveItem, signal-target projection, fixed-first partner and subject-object scorer each cover only part of the problem and do not provide a unified graph-owned dynamic field owner. This review admits only a design comparison for a general structured operation-field readout; it does not select a decoder architecture, alter runtime, qualify E/F Learning, or authorize transfer/G/Selection.",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "next_component": NEXT,
    }
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def validate_review(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        raise RuntimeError([k for k, ok in value["source_facts"].items() if not ok])
    if value["review_contract_passed"] != value["review_contract_total"]:
        raise RuntimeError([k for k, ok in value["review_contracts"].items() if not ok])
    if value["simulation_runs"] or value["simulation_step_calls"] or value["fresh_scientific_runs"]:
        raise RuntimeError("v0.966 must remain zero Simulation/fresh")
    if value["shared_runtime_change"]:
        raise RuntimeError("v0.966 must not change shared runtime")


def main() -> None:
    value = build_review()
    validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['review_contract_passed']}/{value['review_contract_total']}",
        "selected": value["decision"]["selected_next"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
