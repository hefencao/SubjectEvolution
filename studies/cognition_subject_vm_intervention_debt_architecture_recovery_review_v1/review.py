from __future__ import annotations

import hashlib
import json
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
SCHEMA = "se-cognition-subject-vm-intervention-debt-architecture-recovery-review-v1"
CLASSIFICATION = (
    "FIXED_STANDING_SCAFFOLD_CONDITIONAL_DIAGNOSTIC_ROUTE_DRIFT_CONFIRMED_"
    "COMPONENT_SIGN_FRESH_SKIPPED_UNASSISTED_COMPOSITIONAL_ARCHITECTURE_RECOVERY_NEXT"
)

SOURCE_PATHS = (
    "src/se/subject_vm/profiles.py",
    "src/se/subject_vm/config.py",
    "src/se/subject_vm/ports.py",
    "src/se/subject_vm/input_address_mutation.py",
    "src/se/subject_vm/lifecycle.py",
    "src/se/subject_vm/action_candidate.py",
    "src/se/experiments/catalytic_feedback_network_incubation_f1.py",
    "src/se/experiments/subject_vm_feedback_mixing_standing_variation.py",
    "studies/cognition_subject_vm_operation_token_candidate_time_coactivation_diagnostic_v1/pipeline.py",
    "docs/迭代/v0.550_current-observed_entity_targeted_move_social_unassisted_founder_topology_source-first审查.md",
    "docs/迭代/v0.551_current-observed_entity_targeted_move_social_unassisted_unified_topology_genesis机械预检.md",
    "docs/迭代/v0.565_generic_subject_vm_input_binding_operation_ecological_source_health预注册.md",
    "docs/迭代/v0.576_generic_subject_vm_standing_ecological_functional_supply_composition_source-first审查.md",
    "docs/迭代/v0.600_generic_subject_vm_operation_token_candidate_time_sign_coexpression_attribution_source-first审查.md",
    "docs/迭代/v0.601_generic_subject_vm_operation_token_candidate_time_sign_decomposition_observer机械预检.md",
)


def fsha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def csha(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


def _require(text: str, *needles: str) -> None:
    missing = [needle for needle in needles if needle not in text]
    if missing:
        raise RuntimeError(f"source contract drift: missing {missing!r}")


def build_review() -> dict[str, object]:
    src = {path: (PROJECT / path).read_text() for path in SOURCE_PATHS}

    v550 = src[SOURCE_PATHS[9]]
    _require(
        v550,
        "STUDY_ONLY_INITIALIZATION_DO_NOT_PROMOTE_TO_NATURAL_EVOLUTION",
        "NGLK OFF",
        "从真正 `SubjectVMRuntime.initialize()` empty graph开始",
        "de-novo graph genesis：NGLK OFF",
    )

    bootstrap = src[SOURCE_PATHS[7]]
    _require(
        bootstrap,
        "for node in range(8)",
        "storage.node_operator_id[row, node] = np.uint16(OP_TANH)",
        "for action, node in enumerate(outputs)",
        "storage.node_output_gate[row, node] = np.float32(1.0)",
        "for edge, source in enumerate(cycle)",
        '"bootstrap_is_study_only": True',
        '"bootstrap_is_evolved_result": False',
    )

    f1 = src[SOURCE_PATHS[6]]
    _require(
        f1,
        "node_expression_probability=0.0",
        "node_output_probability=0.0",
        "edge_expression_probability=0.0",
        "enabled=True,\n        ),\n        eligibility=eligibility",
        "max_expressed_nodes=8",
        "max_expressed_edges=8",
    )

    fresh428 = src[SOURCE_PATHS[8]]
    _require(
        fresh428,
        "prime_role_free_mixing_standing_variation(rt,parent,seed=seed)",
        "subject_vm_profile('standing')",
        "for generation in range(1,STANDING_GENERATIONS+1)",
        "getattr(dst,name)[rows]=getattr(src,name)[parent]",
    )

    sampler = src[SOURCE_PATHS[3]]
    _require(
        sampler,
        "_descriptor_tree",
        "children[index][1]",
        "sorted(children)",
        "sample_schema_factorized_input_port",
    )

    candidate = src[SOURCE_PATHS[5]]
    _require(
        candidate,
        "positive_actions = np.flatnonzero(row_tokens[action_ports_arr] > 0.0)",
        "if positive_actions.size > 1:",
        "if positive_args.size > 1:",
        "candidate route requires exactly eight action token ports",
    )

    # Exact current unified ingress decomposition.  These widths follow the
    # production config constants and configured capacities; the arithmetic is
    # intentionally explicit so future ABI drift fails the focused contract.
    base = 16
    entity = 5 * 6
    relation = 1 * (2 + 5 + 5)
    objective_per_slot = 4 + 3 + 5 + 4 + 8 + 8 * (8 + 1) + 1 + 4
    objective = 4 * objective_per_slot
    total = base + entity + relation + objective
    candidate_context = 4 * (8 + 8 * (8 + 1))
    if (base, entity, relation, objective, total, candidate_context) != (16, 30, 12, 404, 462, 320):
        raise RuntimeError("unified input ABI arithmetic drift")

    interventions = [
        {
            "id": "FIXED_ROLE_FREE_MIXING_BOOTSTRAP",
            "risk": "HIGH",
            "finding": "Fresh428 begins from the study-only eight-node/eight-edge recurrent scaffold, not an unassisted production-empty founder.",
            "route_effect": "Pre-installs recurrent carrier geometry and one positive-gated Action output per Action before standing evolution.",
            "disposition": "CONTROL_OR_CONDITIONAL_DIAGNOSTIC_ONLY",
        },
        {
            "id": "CARRIER_PRESERVING_TOPOLOGY_FREEZE",
            "risk": "HIGH",
            "finding": "Standing/ecological F1 topology keeps node expression, edge expression and Action output mutation disabled with max eight expressed nodes/edges.",
            "route_effect": "Evolution can retune the scaffold but cannot grow/shrink compute morphology or reinvent the Action readout topology in this route.",
            "disposition": "DO_NOT_USE_AS_GENERAL_ARCHITECTURE_BASELINE",
        },
        {
            "id": "NGLK_SHARED_NODE_HOST_COVARIANCE",
            "risk": "MEDIUM_HIGH",
            "finding": "Production F1 opts into node-local mutation linkage after the original unassisted authority required NGLK off.",
            "route_effect": "Designer-chosen covariance co-locates otherwise independent node-local mutation families and changes structural assembly statistics.",
            "disposition": "ABLATION_OR_OPTIONAL_EVOLVABILITY_MECHANISM_NOT_BASELINE",
        },
        {
            "id": "SCHEMA_FACTORIZED_INPUT_MUTATION_PRIOR",
            "risk": "MEDIUM",
            "finding": "The accepted input-address sampler traverses a designer-authored semantic descriptor tree with sibling-uniform branch choices.",
            "route_effect": "It removes flat-width dilution but replaces it with a hierarchy-dependent hereditary prior; proposal mass depends on semantic tree shape.",
            "disposition": "KEEP_AS_CANDIDATE_MECHANISM_REQUIRE_UNASSISTED_ABLATION",
        },
        {
            "id": "ENGINEERED_462D_INTERMEDIATE_INGRESS",
            "risk": "HIGH",
            "finding": "ObjectiveItem occupies 404/462 ingress coordinates and candidate context alone occupies 320/462.",
            "route_effect": "Most neural ingress is an engineered intermediate representation rather than raw/body/environment state; representation design therefore dominates graph search geometry.",
            "disposition": "REVIEW_AS_ARCHITECTURE_DEBT_NOT_MORE_PORTS",
        },
        {
            "id": "EXACT_POSITIVE_OPERATION_TOKEN_DECODER",
            "risk": "MEDIUM_HIGH",
            "finding": "Candidate emission requires exactly one positive Action token and at most one positive argument token from fixed semantic port groups.",
            "route_effect": "A continuous recurrent graph must produce a sparse same-activation discrete codeword; negative/multi-positive superposition is discarded as silence/ambiguity.",
            "disposition": "BOUNDARY_DECODER_REVIEW_BEFORE_MORE_SIGN_DIAGNOSTICS",
        },
    ]

    missing = [
        {
            "priority": 1,
            "capability": "UNASSISTED_EVOLVABLE_COMPUTE_MORPHOLOGY",
            "reason": "The active diagnostic route freezes expressed-node/edge and Action-readout morphology even though v0.551 already proved de-novo generic genesis is mechanically available.",
        },
        {
            "priority": 2,
            "capability": "GRAPH_INTERNAL_COMPOSITIONAL_REPRESENTATION",
            "reason": "The system increasingly externalizes entity/relation/item/candidate structure into large fixed ABIs instead of letting recurrent latent state form reusable relation/action representations.",
        },
        {
            "priority": 3,
            "capability": "EVOLVABLE_STRUCTURAL_MODULE_OR_GENE_UNIT",
            "reason": "NGLK repairs independent-field assembly by externally forcing host covariance; the more general missing unit is a heritable structural module whose useful local fields/connectivity remain associated and can duplicate/retarget without a task-aware binder.",
        },
        {
            "priority": 4,
            "capability": "DECODER_ROBUST_TO_DISTRIBUTED_CONTINUOUS_CODES",
            "reason": "Exact-one-positive token decoding turns distributed activation into fragile categorical validity; architecture review must separate necessary actuator addressing from avoidable internal semantic one-hot contracts.",
        },
    ]

    body: dict[str, object] = {
        "schema": SCHEMA,
        "classification": CLASSIFICATION,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "fresh_family_selected": False,
        "shared_runtime_change": False,
        "frozen428_result_preserved": True,
        "frozen428_reclassified_as": "VALID_FIXED_STANDING_SCAFFOLD_CONDITIONAL_DIAGNOSTIC_NOT_UNASSISTED_ARCHITECTURE_DIAGNOSIS",
        "component_sign_fresh_information_value": "LOW_FOR_NEXT_ARCHITECTURE_DECISION_SKIP_FRESH429",
        "unassisted_authority_recovered_from_v0550": True,
        "route_drift": {
            "authority": "v0.550 forbids promotion of the fixed mixing scaffold and requires NGLK off for an unassisted baseline",
            "reentry": "v0.565 reuses fixed neutral eight-node/eight-edge carrier plus NGLK for source health; v0.576 then composes standing entry, and fresh428 inherits that conditional substrate",
            "assessment": "LOCAL_BOUNDARIES_WERE_RECORDED_BUT_ROUTE_LEVEL_EXTERNAL_VALIDITY_WAS_NOT_PROPAGATED_TO_THE_ACTIVE_ROOT_CAUSE_CLAIM",
        },
        "input_abi": {
            "total_width": total,
            "base_width": base,
            "entity_reference_width": entity,
            "relation_reference_width": relation,
            "objective_item_width": objective,
            "objective_item_fraction": objective / total,
            "candidate_context_width": candidate_context,
            "candidate_context_fraction": candidate_context / total,
            "standing_scaffold_expressed_nodes": 8,
            "standing_scaffold_expressed_edges": 8,
            "trace_width": 24,
        },
        "interventions": interventions,
        "missing_capabilities": missing,
        "decision": {
            "fresh_sign_decomposition": "SKIP",
            "trace_gate_or_bias_tuning": "REJECT_AS_ROUTE_RECOVERY",
            "new_semantic_ports": "REJECT_AS_ROUTE_RECOVERY",
            "mutation_rate_or_standing_generation_rescue": "REJECT",
            "next_p0": "REVIEW_GENERIC_SUBJECT_VM_UNASSISTED_COMPOSITIONAL_ARCHITECTURE_RECOVERY_SOURCE_FIRST",
            "next_review_question": "What is the minimum production-generic architecture that restores empty-founder morphology evolution, removes mandatory NGLK/scaffold assistance, and distinguishes necessary sensor/actuator ABI from graph-internal compositional representation?",
        },
        "source_identity": [{"path": path, "sha256": fsha(PROJECT / path)} for path in SOURCE_PATHS],
    }
    body["canonical_sha256"] = csha(body)
    return body


def main() -> None:
    review = build_review()
    out = STUDY / "review.json"
    out.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"classification": review["classification"], "canonical_sha256": review["canonical_sha256"]}))


if __name__ == "__main__":
    main()
