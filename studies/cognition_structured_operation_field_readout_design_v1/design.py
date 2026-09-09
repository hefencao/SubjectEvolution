"""Source-first design for a graph-owned structured operation-field readout.

No Simulation is run here.  The artifact freezes architecture ownership,
symmetry, learning-credit, transition, and cost contracts before any shared
runtime implementation.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from se.subject_vm.config import (
    SUBJECT_VM_ENTITY_REFERENCE_FEATURE_WIDTH,
    subject_vm_input_port_width,
    subject_vm_objective_item_candidate_context_input_enabled,
)
from se.subject_vm.profiles import unified_subject_vm_capability_config

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = "se-cognition-structured-operation-field-readout-design-v1"
PARENT_SHA = "704aabe30f215a054fc264199e9bebeea67e5ff0ec3939a7683253cb51ca0791"

SOURCES = (
    "src/se/subject_vm/action_candidate.py",
    "src/se/subject_vm/activation.py",
    "src/se/subject_vm/policy_decision_eligibility.py",
    "src/se/subject_vm/feedback_plasticity.py",
    "src/se/subject_vm/entity_relation_working_set.py",
    "src/se/subject_vm/target_projection.py",
    "src/se/subjects/object_interaction_intent.py",
    "src/se/policy.py",
    "src/se/intents.py",
    "src/se/subject_vm/profiles.py",
    "docs/迭代/v0.966_operation_codebook_dynamic_parameter_choice_representation_source-first审查.md",
    "docs/迭代/v0.820_compositional_horizontal_knowledge_transfer_qualification设计.md",
    "docs/alignment/SUBJECT_GRAPH_UNIFIED_CAPABILITY_AUTHORITY.md",
)


def _sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def _text(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def _canonical(value: dict) -> str:
    payload = dict(value)
    payload.pop("canonical_sha256", None)
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def build_design() -> dict:
    cfg = unified_subject_vm_capability_config()
    action_candidate = _text("src/se/subject_vm/action_candidate.py")
    activation = _text("src/se/subject_vm/activation.py")
    policy = _text("src/se/policy.py")
    eligibility = _text("src/se/subject_vm/policy_decision_eligibility.py")
    feedback = _text("src/se/subject_vm/feedback_plasticity.py")
    target_projection = _text("src/se/subject_vm/target_projection.py")
    object_intent = _text("src/se/subjects/object_interaction_intent.py")
    v0820 = _text("docs/迭代/v0.820_compositional_horizontal_knowledge_transfer_qualification设计.md")
    v0966 = _text("docs/迭代/v0.966_operation_codebook_dynamic_parameter_choice_representation_source-first审查.md")

    node_capacity = sum(int(region.node_capacity) for region in cfg.regions)
    entity_width = int(cfg.activation.entity_reference_capacity)
    argument_width = len(tuple(cfg.activation.candidate_argument_token_ports))

    facts = {
        "parent_review_exact": PARENT_SHA in json.loads(
            (ROOT / "studies/cognition_operation_codebook_dynamic_parameter_choice_review_v1/review.json").read_text()
        ).get("canonical_sha256", ""),
        "current_input_is_86d": subject_vm_input_port_width(cfg.activation) == 86,
        "candidate_context_echo_off": not subject_vm_objective_item_candidate_context_input_enabled(cfg.activation),
        "current_node_capacity_is_16": node_capacity == 16,
        "current_entity_reference_capacity_is_5": entity_width == 5,
        "current_argument_coordinate_count_is_5": argument_width == 5,
        "candidate_action_exact_positive": "positive_actions.size > 1" in action_candidate and "positive_actions.size == 0" in action_candidate,
        "candidate_argument_ambiguity_drop": "positive_args.size > 1" in action_candidate and "ambiguous_argument_rows" in action_candidate,
        "ordinary_action_is_additive_graph_potential": "potentials[batch_index, port] += contribution" in activation,
        "ordinary_action_uses_categorical_sampler": "categorical_from_logits(" in policy,
        "ordinary_action_has_physical_mask": "mask = xp.ones_like(logits, dtype=bool)" in policy,
        "sampled_action_score_function_eligibility_exists": "scores = -probs / float(temperature)" in eligibility and "scores[np.arange" in eligibility,
        "causal_trace_backprop_exists": "node_value_adjoint" in eligibility and "edge_source_derivative" in eligibility,
        "feedback_plasticity_can_consume_policy_eligibility": "node_policy_prior" in feedback and "edge_policy_prior" in feedback,
        "target_projection_is_slot_specific_sparse_port": "node_target_port" in target_projection and "np.argmax(masked" in target_projection,
        "object_intent_has_shared_slot_scorer": "slot_features" in object_intent and "slot_weights[target_rows,None,:]" in object_intent,
        "object_intent_has_shared_channel_categorical": "channel_logits" in object_intent and "draw_index=2" in object_intent,
        "ef_requires_four_raw_and_four_target_alternatives": "rows = 4 个 target roles" in v0820 and "columns = 4 个 raw-resource arguments" in v0820,
        "f_requires_identity_and_slot_reassignment": "F→G 必须重新分配 concrete entity ID、slot order、position" in v0820,
        "g_hidden_pair_must_not_leak_preaction": "hidden pair可从pre-action candidate residual直接读出" in v0820,
        "v0966_admits_design_only": "STRUCTURED OPERATION-FIELD READOUT DESIGN ADMITTED" in v0966,
        "zero_simulation": True,
        "zero_world_steps": True,
        "no_shared_runtime_change": True,
    }

    alternatives = {
        "A_DENSE_PER_FIELD_HEADS": {
            "general_form": "score[field_option] = sum_n h[n] * W[field_option,n]",
            "host_per_option_required": False,
            "fixed_enum_fields": "GOOD",
            "dynamic_reference_permutation_equivariance": "FAIL_UNLESS_WEIGHTS_ARE_TIED_OR_DESCRIPTOR_CONDITIONED",
            "storage_scaling": "O(node_capacity * option_count)",
            "runtime_scaling": "O(batch * node_capacity * option_count)",
            "learning_credit": "CAN_REUSE_CATEGORICAL_SCORE_FUNCTION_AND_CAUSAL_TRACE",
            "decision": "KEEP_AS_FIXED_ENUM_SPECIAL_CASE_NOT_GENERAL_REFERENCE_SOLUTION",
        },
        "B_LOW_RANK_LATENT_TO_FIELD": {
            "general_form": "q = U(h); score = E(option) dot q",
            "host_per_option_required": False,
            "fixed_enum_fields": "GOOD_IF_OPTION_EMBEDDINGS_DISTINCT",
            "dynamic_reference_permutation_equivariance": "ONLY_IF_OPTION_EMBEDDING_IS_DESCRIPTOR_DERIVED_NOT_SLOT_INDEXED",
            "storage_scaling": "O(node_capacity * rank + option_descriptor_width * rank)",
            "runtime_scaling": "O(batch * (node_capacity + option_count) * rank)",
            "risk": "RANK_AND_OPTION_EMBEDDING_GEOMETRY_BECOME_NEW_LOGICAL_PRIOR_OR_BOTTLENECK",
            "decision": "DEFER_AS_PARITY_PROVEN_COMPRESSION_NOT_FIRST_SEMANTIC_AUTHORITY",
        },
        "C_OPTION_CONDITIONED_SHARED_SCORER": {
            "general_form": "query = sum_n h[n] * W[n,:]; score[i] = descriptor[i,:] dot query",
            "host_per_option_required": False,
            "fixed_enum_fields": "ENUM_DESCRIPTOR_CAN_BE_PHYSICAL_IDENTITY_BASIS",
            "dynamic_reference_permutation_equivariance": "PASS_WHEN_DESCRIPTOR_ROWS_PERMUTE_WITH_OPTIONS_AND_HAVE_NO_SLOT_ID",
            "storage_scaling": "O(node_capacity * descriptor_width)",
            "runtime_scaling": "O(batch * descriptor_width * (node_capacity + option_count))",
            "learning_credit": "EXACT_CATEGORICAL_SCORE_GRADIENT_TO_QUERY_THEN_EXISTING_CAUSAL_TRACE",
            "decision": "SELECT_GENERAL_REFERENCE_FORM_AND_UNIFY_ENUM_AS_TYPED_DESCRIPTOR_SPECIAL_CASE",
        },
    }

    selected = {
        "name": "GRAPH_OWNED_TYPED_DESCRIPTOR_FIELD_READOUT_V1",
        "core_equation": {
            "graph_query": "q_f = sum over expressed nodes h_n * W_f[n,:]",
            "categorical_scores": "s_i = descriptor_f(i) dot q_f",
            "masked_distribution": "p = categorical(softmax(s / temperature), physical_valid_mask)",
            "field_eligibility": "dlogp_dq = descriptor^T * (onehot(sample)-p) / temperature",
        },
        "field_kinds": {
            "ENUM": {
                "use": "fixed physical categorical coordinates such as SHARE energy/raw-resource coordinate",
                "descriptor": "canonical physical identity basis only plus optional already-observable neutral pre-action facts",
                "symmetry": "physical coordinate identity is stable ABI; no hidden X/Y or success preference",
                "why_not_literal_ports": "all physical options exist in the final readout surface without requiring separate expressed node hosts",
            },
            "REFERENCE": {
                "use": "dynamic working-set references such as entity target",
                "descriptor": "per-option neutral pre-action facts/cues already authorized by observation/working-set; stable ID remains structural sidecar and slot index is excluded",
                "symmetry": "permuting option rows and sidecars permutes scores/probabilities/selected reference; no slot-specific parameters",
                "failure_semantics": "fact-symmetric options remain score-symmetric absent graph/context evidence; runtime cannot break ties semantically",
            },
            "SCALAR": {
                "use": "continuous payload such as signed SHARE amount",
                "descriptor": "separate graph-owned bounded value projection, optionally conditioned on selected option descriptor",
                "symmetry": "value is not used to encode categorical coordinate identity",
                "failure_semantics": "nonfinite/out-of-range fails or clips only by explicit physical actuator bounds",
            },
        },
        "ownership": {
            "score_parameters": "SubjectVM graph readout structural parameters associated with stable node loci, inherited/evolved task-blind",
            "runtime": "physical field schema, descriptor construction from already-authorized pre-action facts, validity mask, counter-based sampling, sidecar materialization",
            "runtime_forbidden": "utility ranking, hidden X/Y, hidden receiver-room matrix, outcome/history success, stable-ID numeric embedding, slot-specific semantic weights",
            "action_authority": "ordinary sampled Action remains unchanged and is sampled before structured fields",
            "objective_item": "provenance/outcome memory only; candidate-context echo remains off",
        },
        "timing": [
            "ordinary SubjectGraph activation computes graph state and Action potentials",
            "existing policy samples canonical Action",
            "physical Action schema exposes only fields required by that sampled Action",
            "structured field readout scores/samples required categorical fields and materializes stable sidecars",
            "continuous payload is emitted separately",
            "ordinary intent/world settlement executes",
            "field-decision eligibility and existing graph feedback plasticity provide delayed causal Learning",
        ],
        "learning_credit": {
            "categorical": "reuse sampled-policy score-function mathematics; compute one field-local mark component per sampled field",
            "backprop": "initialize current-tick node-state adjoints from dlogp/dq and reuse existing activation causal trace to mutable node-bias/edge-gate loci",
            "storage": "field components may be observer-separated then add into existing policy-decision eligibility carrier; no new persistent per-field eligibility tensor is required for the first design",
            "joint_fields": "joint log-probability credit is the sum of field score-function components; target and argument remain separately observable/cuttable before accumulation",
            "continuous": "value projection exposes an explicit local derivative/clip derivative so ordinary graph-owned modulation can update causal graph parameters without a designer target value",
            "readout_weights_first_phase": "heritable/evolvable structural readout coefficients are not a new lifetime optimizer state; first Learning writes remain existing node/edge learned deltas",
        },
        "exploration": {
            "owner": "existing counter-based categorical sampling discipline with an independent field draw identity",
            "zero_score_behavior": "uniform over physically valid options; this is neutral exploration, not semantic preference",
            "independence": "field draws must not perturb the already committed ordinary Action draw or depend on candidate outcome",
        },
        "pre_mask_hypothetical_evaluation": {
            "phase1": "SPLIT_FROM_FINAL_ACTUATION",
            "legacy_route": "keep current exact operation-codebook candidate/pre-mask evaluator unchanged as explicit control during replacement qualification",
            "new_readout": "parameterizes the actually sampled Action after policy; it does not pretend to solve hypothetical multi-candidate cognition",
            "future": "only if pre-mask hypothetical evaluation remains independently necessary after final-field Learning qualification, design a separate graph-owned hypothetical-query surface",
        },
        "thought_token_and_knowledge": {
            "readout_input": "current graph node state, not 24D operation-token coordinates",
            "packet_bytes": "unchanged 24D ThoughtToken/epistemic content in this design",
            "selected_field_identity": "structural intent/event/ObjectiveItem sidecar, not injected into ThoughtToken fixed coordinates",
            "migration": "legacy trace codebook remains control; successful field-readout qualification may later authorize a separate compatibility migration that retires Action/argument consumer roles from ThoughtToken without changing packet content semantics in this unit",
        },
        "performance": {
            "semantic_reference": "full descriptor-conditioned form first; no semantic low-rank compression before parity",
            "vectorization": "q via batched contraction over node state and readout coefficients; scores via batched descriptor-query contraction; no Python per-option graph reruns",
            "hot_path_graph_reruns_per_field_option": 0,
            "cost_owner": "content/outcome-independent counted work based on expressed readout contributors, descriptor width and physically valid option count; physical energy coupling remains separately configurable",
            "low_rank": "allowed later only as a backend/storage optimization with exact/declared approximation contract and no new semantic authority",
        },
    }

    contracts = {
        "compare_all_three_required_architectures": all(k in alternatives for k in ("A_DENSE_PER_FIELD_HEADS", "B_LOW_RANK_LATENT_TO_FIELD", "C_OPTION_CONDITIONED_SHARED_SCORER")),
        "do_not_force_same_symmetry_on_enum_and_reference": selected["field_kinds"]["ENUM"]["symmetry"] != selected["field_kinds"]["REFERENCE"]["symmetry"],
        "ordinary_action_sample_remains_authority": "ordinary sampled Action remains unchanged" in selected["ownership"]["action_authority"],
        "field_readout_after_action_sample": selected["timing"][1].startswith("existing policy samples") and "sampled Action" in selected["timing"][2],
        "fixed_enum_identity_is_physical_not_hidden_task": "hidden X/Y" in selected["field_kinds"]["ENUM"]["symmetry"],
        "reference_excludes_slot_index": "slot index is excluded" in selected["field_kinds"]["REFERENCE"]["descriptor"],
        "reference_excludes_numeric_stable_id": "stable ID remains structural sidecar" in selected["field_kinds"]["REFERENCE"]["descriptor"],
        "reference_permutation_equivariant": "permuting option rows" in selected["field_kinds"]["REFERENCE"]["symmetry"],
        "hidden_settlement_matrix_forbidden": "hidden receiver-room matrix" in selected["ownership"]["runtime_forbidden"],
        "semantic_runtime_ranking_forbidden": "utility ranking" in selected["ownership"]["runtime_forbidden"],
        "continuous_value_separate_from_coordinate": "not used to encode categorical coordinate identity" in selected["field_kinds"]["SCALAR"]["symmetry"],
        "neutral_uniform_exploration_defined": "uniform over physically valid options" in selected["exploration"]["zero_score_behavior"],
        "counter_based_draw_identity_required": "counter-based" in selected["exploration"]["owner"],
        "action_rng_independence_required": "must not perturb" in selected["exploration"]["independence"],
        "categorical_credit_has_exact_score_gradient": "score-function" in selected["learning_credit"]["categorical"],
        "credit_reuses_existing_causal_trace": "existing activation causal trace" in selected["learning_credit"]["backprop"],
        "no_new_persistent_field_eligibility_tensor_required": "no new persistent per-field eligibility tensor" in selected["learning_credit"]["storage"],
        "joint_target_argument_credit_remains_separable_for_observer": "separately observable/cuttable" in selected["learning_credit"]["joint_fields"],
        "readout_weights_not_new_lifetime_optimizer": "not a new lifetime optimizer state" in selected["learning_credit"]["readout_weights_first_phase"],
        "pre_mask_route_explicitly_split_not_broken": selected["pre_mask_hypothetical_evaluation"]["phase1"] == "SPLIT_FROM_FINAL_ACTUATION",
        "legacy_codebook_kept_as_control": "unchanged as explicit control" in selected["pre_mask_hypothetical_evaluation"]["legacy_route"],
        "thought_token_not_used_as_field_codebook": "not 24D operation-token coordinates" in selected["thought_token_and_knowledge"]["readout_input"],
        "knowledge_packet_bytes_unchanged": "unchanged 24D" in selected["thought_token_and_knowledge"]["packet_bytes"],
        "selected_field_identity_stays_sidecar": "sidecar" in selected["thought_token_and_knowledge"]["selected_field_identity"],
        "no_per_option_graph_reruns": selected["performance"]["hot_path_graph_reruns_per_field_option"] == 0,
        "low_rank_is_optimization_not_semantic_default": "backend/storage optimization" in selected["performance"]["low_rank"],
        "no_shared_runtime_implementation": True,
        "H128_transfer_G_selection_hold": True,
    }

    value = {
        "schema": SCHEMA,
        "status": "TYPED_DESCRIPTOR_STRUCTURED_FIELD_READOUT_SELECTED_OPTION_CONDITIONED_REFERENCE_SCORER_FIXED_ENUM_HEAD_AND_SEPARATE_SCALAR_WITH_EXISTING_CAUSAL_LEARNING_CREDIT_PREFLIGHT_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(bool(v) for v in facts.values()),
        "source_fact_total": len(facts),
        "architecture_alternatives": alternatives,
        "selected_design": selected,
        "design_contracts": contracts,
        "design_contract_passed": sum(bool(v) for v in contracts.values()),
        "design_contract_total": len(contracts),
        "current_bounds": {
            "node_capacity": node_capacity,
            "entity_reference_capacity": entity_width,
            "argument_coordinate_count": argument_width,
            "entity_reference_feature_width": int(SUBJECT_VM_ENTITY_REFERENCE_FEATURE_WIDTH),
            "input_width": subject_vm_input_port_width(cfg.activation),
        },
        "source_identity": [{"path": p, "sha256": _sha(p)} for p in SOURCES],
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "mechanism_admission": "DESIGN_SELECTED_MECHANICAL_PREFLIGHT_ONLY",
        "next_component": "PREFLIGHT_GENERIC_SUBJECT_VM_GRAPH_OWNED_STRUCTURED_OPERATION_FIELD_READOUT",
        "claim_boundary": "Zero-Simulation architecture design. It selects a typed descriptor-conditioned final-actuator readout: fixed physical enum coordinates may use a complete dense categorical output surface, dynamic references must use a slot-permutation-equivariant shared scorer over already-authorized neutral descriptors, and continuous values use a separate bounded projection. The design reuses existing categorical score-function/causal-trace Learning credit and explicitly splits final actuation from the legacy pre-mask hypothetical codebook. It does not implement runtime, choose task answers, add observation facts, qualify E/F Learning, or authorize transfer/G/Selection.",
    }
    value["canonical_sha256"] = _canonical(value)
    return value


def validate_design(value: dict) -> None:
    if not all(value["source_facts"].values()):
        raise RuntimeError([k for k, ok in value["source_facts"].items() if not ok])
    if not all(value["design_contracts"].values()):
        raise RuntimeError([k for k, ok in value["design_contracts"].items() if not ok])
    if value["simulation_runs"] or value["simulation_step_calls"] or value["fresh_scientific_runs"]:
        raise RuntimeError("design must remain zero-Simulation")
    if value["shared_runtime_change"]:
        raise RuntimeError("design cannot modify shared runtime")
    if value["canonical_sha256"] != _canonical(value):
        raise RuntimeError("canonical hash drift")


def main() -> None:
    value = build_design()
    validate_design(value)
    out = Path(__file__).with_name("design.json")
    out.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['design_contract_passed']}/{value['design_contract_total']}",
        "selected": value["selected_design"]["name"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
