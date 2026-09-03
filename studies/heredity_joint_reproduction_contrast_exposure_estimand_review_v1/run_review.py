from __future__ import annotations

import argparse
import collections
import hashlib
import json
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[2]
PARENT = PROJECT / "studies/heredity_spatial_mixing_mechanism_admission_review_v1/review.json"
V3_TARGET = PROJECT / "studies/heredity_joint_reproduction_descendant_ancestry_fitness_v3_formal/target.json"
V3_RESULT = PROJECT / "studies/heredity_joint_reproduction_descendant_ancestry_fitness_v3_formal/result_summary.json"
EXPRESSION = PROJECT / "studies/heredity_joint_reproduction_expression_leverage_review_v1/review.json"
SELECTION_MEDIATION_DOC = PROJECT / "docs/迭代/v0.311_Selection_joint_mediation_owner_source-first审查.md"
SELECTION_MEDIATION_RUNNER = PROJECT / "studies/d1z_subject_vm_selection_joint_mediation_2x2_v1/run_probe.py"
SELECTION_MEDIATION_CONTRACT = PROJECT / "studies/d1z_subject_vm_selection_joint_mediation_2x2_v1/contract.py"

EXPECTED = {
    "parent_file": "c3ca74977603d93c79f1dc956ea9630e97d3d87c46ffcdb2c126f73c1e3399b1",
    "parent_canonical": "91d342a92a5a5c4d56ce2b60e61883343a5f6047df18e214a2e3ed8a280c0e99",
    "v3_target_file": "b44d3df8a2d45342cd6af154a696d423b1e7c746f3189451f45c8e96fd06ba59",
    "v3_target_canonical": "8fd01b8fa9771b1066be1a92aa8562448372c19b905d6e9186b2bb873798217a",
    "v3_result_file": "c409e52d18c24a408f00ada3fbb2f0d47ded588456a0e80147649aace9cbf3ae",
    "v3_result_canonical": "1aa9c10922a75f71d0d7dd647fbbd4c9c92b12a56ca4fb4dfd50f0b4b476fa54",
    "expression_file": "7aaf3a87aa079d3be91b8ea35692474d597020962039d464fbbff411996236f3",
    "expression_canonical": "c2ba51d4916fdf2ee7a031a37236ad97a002db20cb6b5d2ca24feb2ff6db8be8",
    "selection_mediation_doc_file": "30224e332735b7350d2275bde28de118987e9e32d1d92383a1bc400551541c0b",
    "selection_mediation_runner_file": "0df0c07f94014a6c8eec68bc76420816aab119a09e8bf23e0ac45e379a644a7f",
    "selection_mediation_contract_file": "216227e658531e530c38982c4962df7f2346bfbf7ee11400a389fdd009c1e1a4",
}

CLASSIFICATION = (
    "FIRST_ARBITRARY_JOINT_EXPOSURE_CAUSAL_FULL_TRANSACTION_EFFECT_IDENTIFIABLE_"
    "RECOMBINATION_SPECIFIC_EFFECT_UNDERIDENTIFIED_SUBJECTVM_STRUCTURAL_NEUTRALIZATION_PREFLIGHT_NEXT"
)
NEXT = "PREFLIGHT_JOINT_REPRODUCTION_SUBJECTVM_STRUCTURAL_NEUTRALIZATION_CUT"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _verify_frozen_identity() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]:
    for key, path in (
        ("parent_file", PARENT),
        ("v3_target_file", V3_TARGET),
        ("v3_result_file", V3_RESULT),
        ("expression_file", EXPRESSION),
        ("selection_mediation_doc_file", SELECTION_MEDIATION_DOC),
        ("selection_mediation_runner_file", SELECTION_MEDIATION_RUNNER),
        ("selection_mediation_contract_file", SELECTION_MEDIATION_CONTRACT),
    ):
        actual = sha(path)
        if actual != EXPECTED[key]:
            raise ValueError(f"frozen identity drift: {key}: {actual}")
    parent = json.loads(PARENT.read_text())
    target = json.loads(V3_TARGET.read_text())
    result = json.loads(V3_RESULT.read_text())
    expression = json.loads(EXPRESSION.read_text())
    if parent["review_canonical_sha256"] != EXPECTED["parent_canonical"]:
        raise ValueError("parent review canonical drift")
    if target["canonical_sha256"] != EXPECTED["v3_target_canonical"]:
        raise ValueError("v3 target canonical drift")
    if result["summary_sha256"] != EXPECTED["v3_result_canonical"]:
        raise ValueError("v3 result canonical drift")
    if expression["review_canonical_sha256"] != EXPECTED["expression_canonical"]:
        raise ValueError("expression review canonical drift")
    return parent, target, result, expression


def _assert_source_contracts() -> None:
    transaction = (PROJECT / "src/se/runtime/reproduction_transaction.py").read_text()
    lifecycle = (PROJECT / "src/se/evolution/lifecycle.py").read_text()
    state = (PROJECT / "src/se/runtime/state.py").read_text()
    heredity = (PROJECT / "src/se/runtime/birth_heredity.py").read_text()
    natural = (PROJECT / "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py").read_text()
    mediation_runner = SELECTION_MEDIATION_RUNNER.read_text()
    required = {
        "transaction": [
            "events.append((rank, (first, second), carrier))",
            "accepted_events = events[:free_slots]",
            "joint = canonical_joint_reproduction_participation_plan(",
            "parentage = canonical_genetic_parentage_plan(",
        ],
        "lifecycle": [
            "joint reproduction participation requires two-parent genetic parentage",
            "joint reproduction participation must align exactly with genetic parentage rows",
        ],
        "state": [
            "joint reproduction participation requires genetic parentage",
            "joint reproduction participants differ from genetic parentage",
        ],
        "heredity": [
            "simulation.subject_vm.inherit_recombined_births(",
            "simulation.subject_vm.inherit_births(",
        ],
        "natural": [
            "def subject_vm_config() -> SubjectVMConfig:",
            "return SubjectVMConfig(",
            "feedback_plasticity=SubjectVMFeedbackPlasticityConfig(",
        ],
        "mediation_runner": [
            "def _snapshot(storage:Any,rows:np.ndarray)->dict[str,np.ndarray]:return {n:np.asarray(getattr(storage,n)[rows]).copy() for n in storage.structural_array_names()}",
            "def _apply_structure(storage:Any,row:int,panel:dict[str,np.ndarray],index:int)->None:",
            "_apply_structure(storage,cr,panel_snapshot,ri);storage.validate_internal();replacement_count+=1",
            "neutral_replacement_nonstructural_unchanged_all",
            "neutral_replacement_before_next_activation_all",
        ],
    }
    sources = {
        "transaction": transaction,
        "lifecycle": lifecycle,
        "state": state,
        "heredity": heredity,
        "natural": natural,
        "mediation_runner": mediation_runner,
    }
    for label, tokens in required.items():
        for token in tokens:
            if token not in sources[label]:
                raise ValueError(f"source contract drift: {label}: {token}")


def _landmark_contrast_summary(expression: dict[str, Any]) -> dict[str, Any]:
    rows = expression["per_exposed_source"]
    body = [int(row["body_differing_locus_count"]) for row in rows]
    structural = [int(row["subject_vm_structural_differing_element_count"]) for row in rows]
    primary = [float(row["primary_delta"]) for row in rows]
    body_hist = dict(sorted(collections.Counter(body).items()))
    return {
        "effective_exposure_source_count": len(rows),
        "subject_vm_structural_difference_zero_source_count": sum(value == 0 for value in structural),
        "subject_vm_structural_width": int(rows[0]["subject_vm_structural_width"]),
        "body_differing_locus_histogram": {str(key): int(value) for key, value in body_hist.items()},
        "primary_delta_positive_source_count": sum(value > 0 for value in primary),
        "primary_delta_negative_source_count": sum(value < 0 for value in primary),
        "primary_delta_zero_source_count": sum(value == 0 for value in primary),
        "primary_delta_sum": float(sum(primary)),
        "all_32_zero_fill_primary_delta_mean_descriptive": float(sum(primary) / 32.0),
    }


def build_review() -> dict[str, Any]:
    parent, target, result, expression = _verify_frozen_identity()
    _assert_source_contracts()
    contrast = _landmark_contrast_summary(expression)

    unsigned: dict[str, Any] = {
        "schema": "subjectevolution-joint-reproduction-contrast-exposure-estimand-identifiability-review-v1",
        "evidence_class": "SOURCE_FIRST_ESTIMAND_REVIEW",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_sources_executed": 0,
        "result_root_writes": 0,
        "formal_reassessment_performed": False,
        "frozen_identity": {
            "parent_review_file_sha256": EXPECTED["parent_file"],
            "parent_review_canonical_sha256": EXPECTED["parent_canonical"],
            "v3_target_file_sha256": EXPECTED["v3_target_file"],
            "v3_target_canonical_sha256": EXPECTED["v3_target_canonical"],
            "v3_result_file_sha256": EXPECTED["v3_result_file"],
            "v3_result_canonical_sha256": EXPECTED["v3_result_canonical"],
            "expression_review_file_sha256": EXPECTED["expression_file"],
            "expression_review_canonical_sha256": EXPECTED["expression_canonical"],
            "neutral_replacement_precedent_doc_sha256": EXPECTED["selection_mediation_doc_file"],
            "neutral_replacement_precedent_runner_sha256": EXPECTED["selection_mediation_runner_file"],
            "neutral_replacement_precedent_contract_sha256": EXPECTED["selection_mediation_contract_file"],
        },
        "existing_v3_estimand_contract": {
            "source_count": int(result["source_count"]),
            "effective_exposure_source_count": int(result["effective_exposure_source_count"]),
            "common_prehistory_is_independent_transaction": target["common_prehistory_contract"]["runtime_transaction_schema"] == "independent-birth-v1",
            "first_effective_exposure_is_production_joint_plan_based": target["common_prehistory_contract"]["effective_exposure_definition"],
            "landmark_cohort_filters_by_hidden_contrast": False,
            "primary_is_conditional_on_effective_exposure": True,
            "primary_interprets_full_joint_transaction": bool(target["estimands"]["primary_conditional_causal"]["interprets_full_joint_transaction"]),
            "primary_does_not_isolate_recombination": bool(target["estimands"]["primary_conditional_causal"]["does_not_isolate_recombination_from_capacity_cost_or_carrier"]),
            "all_source_itt_is_secondary_only": True,
            "all_source_itt_fields": list(target["estimands"]["secondary_all_source_itt"]["fields"]),
            "no_exposure_source_delta": float(target["estimands"]["secondary_all_source_itt"]["unexposed_source_delta"]),
        },
        "frozen_v3_result_context": {
            "formal_direction": result["direction_status"],
            "positive_descendant_ancestry_effect_qualified": bool(result["interpretation"]["positive_descendant_ancestry_effect_qualified"]),
            "secondary_all_source_itt": result["secondary_all_source_itt"],
            "first_landmark_contrast": contrast,
            "interpretation": "The first production-arbitrary accepted joint event is a valid pre-treatment exposure anchor, but its landmark parent contrast was almost entirely near-clonal. That limits what the full-transaction ancestry effect says about recombination-specific utility; it does not invalidate the causal branch itself.",
        },
        "identifiability_distinctions": {
            "first_arbitrary_event_conditional_effect": {
                "status": "IDENTIFIABLE_FULL_TRANSACTION_CONDITIONAL_EFFECT",
                "treatment_rule": "first prospective production joint plan with an accepted joint event, independent of hidden contrast",
                "strength": "same tick-start state and pre-transaction candidate order; excellent event-level causal alignment",
                "limit": "conditions the target population on natural exposure and attributes any effect to the entire joint transaction, not recombination content specifically",
            },
            "first_hidden_contrast_event": {
                "status": "REJECT_ORACLE_TREATMENT_SELECTION",
                "reason": "waiting for a genotype/SubjectVM-different pair makes observer heredity decide treatment timing/event and changes the production mechanism being evaluated",
            },
            "observer_only_pre_treatment_contrast_effect_modifier": {
                "status": "ADMIT_DIAGNOSTIC_ONLY",
                "rule": "measure landmark BODY/SubjectVM contrast at the already production-selected tick-start cohort; report continuously or in preregistered sidecar summaries without dropping/replacing sources or changing treatment",
                "qualification_owner": False,
            },
            "whole_transaction_outcome_independent_itt": {
                "status": "IDENTIFIABLE_BUT_COARSE",
                "rule": "all predeclared sources enter; a source with no prospective joint event contributes exact zero treatment delta rather than being replaced or extended",
                "strength": "answers effect of the joint policy over the frozen source distribution without post-treatment sample censoring",
                "limit": "still mixes event grouping, acting-parent settlement, carrier, BODY recombination and SubjectVM structural recombination",
            },
        },
        "recombination_specific_gap": {
            "status": "UNDERIDENTIFIED_BY_I_VS_J_ONLY",
            "why_trivial_parentage_drop_is_invalid": "production lifecycle requires joint_participation and two-parent genetic_parentage to align exactly; removing parentage would be an invalid transaction, not a clean hereditary cut",
            "minimum_staged_target": "isolate SubjectVM two-parent structural composition first while preserving BODY recombination and every joint transaction owner",
        },
        "subject_vm_structural_neutralization_candidate": {
            "status": "SOURCE_SUPPORTED_CANDIDATE_REQUIRES_SEPARATE_MECHANICAL_PREFLIGHT",
            "arm_name": "joint-subjectvm-structural-neutralization",
            "production_matching_and_capacity": "exact joint arm production path",
            "acting_participants": "exact joint arm",
            "energy_fertility_and_one_child_settlement": "exact joint arm",
            "offspring_endowment": "exact joint arm weighted endowment",
            "body_genotype_recombination": "intact exact joint arm",
            "genetic_parentage_and_ancestry": "intact exact joint arm two-parent sidecars",
            "compatibility_carrier": "intact production role-neutral carrier",
            "cut_surface": "SubjectVMStorage.structural_array_names only for every committed joint newborn in the cut arm",
            "replacement_source": "the production-selected compatibility carrier's pre-birth SubjectVM structural row",
            "timing": "after production birth commit and before that newborn's next SubjectVM activation",
            "singleton_births": "unchanged",
            "subjectvm_nonstructural_dynamic_and_acquired_state": "must remain byte-exact across intact-vs-cut immediately before structural replacement except for recombination accounting diagnostics that do not feed policy",
            "hidden_genotype_or_structure_read_for_selection": False,
            "reason_role_neutral": "the carrier already exists as a stateless production compatibility owner and is not chosen from genotype/lineage/fitness/outcome",
            "precedent": "v0.311 Selection joint-mediation used a study-local post-birth/pre-next-activation structural-array replacement while preserving nonstructural state; this supports feasibility but does not substitute for a joint-birth-specific preflight",
            "mechanical_preflight_required": [
                "intact J and J-SH0 are exact through joint birth commit at the first cut event",
                "newborn entity ID/slot/position/energy/BODY genotype/parentage/ancestry and both acting-parent debits are exact before replacement",
                "only structural_array_names change after replacement; entity and behavior-relevant nonstructural SubjectVM state stay exact",
                "replacement uses snapshotted compatibility-carrier structure and validates storage before next activation",
                "every later joint newborn in J-SH0 receives the same cut rule; singletons do not",
                "checkpoint/clone/replay of the study-local cut must be explicit before fresh preregistration",
            ],
        },
        "candidate_future_three_arm_estimands": {
            "status": "DESIGN_FAMILY_ONLY_NOT_YET_PREREGISTERED",
            "arms": {
                "I": "independent-birth-v1",
                "J": "intact local-reciprocal-joint-birth-v1",
                "J_SH0": "intact joint transaction with study-local SubjectVM structural-composition cut on every joint newborn",
            },
            "all_source_rule": "Every preregistered source belongs to every source-level contrast. If the common untreated prehistory reaches no prospective accepted joint event by the frozen window, every contrast for that source is exactly 0; no replacement, extension, or run-until-contrast.",
            "full_joint_effect": "D_full = J - I",
            "subjectvm_structural_composition_contribution": "D_SG = J - J_SH0",
            "remaining_joint_plus_body_effect": "D_remaining = J_SH0 - I",
            "identity": "D_full = D_SG + D_remaining on the same source-level endpoint",
            "primary_population_candidate": "mean source-level delta across all preregistered sources, including structural-zero no-exposure sources",
            "secondary_exposed_candidate": "conditional effect among common-prehistory effective-exposure sources, explicitly secondary and not a source-selection rule",
            "contrast_modifier": "pre-treatment landmark BODY/SubjectVM contrast remains observer-only; it may explain heterogeneity but cannot censor or select the primary sample",
            "post_branch_contrast": "after arms diverge, later contrast is a post-treatment mediator and cannot define primary strata",
            "numeric_budget_or_direction_gate_frozen_here": False,
        },
        "option_review": {
            "repeat_first_arbitrary_I_vs_J": {
                "status": "REJECT_AS_INSUFFICIENT_NEXT_DESIGN",
                "reason": "already executed and causally valid for the full transaction; repeating it does not resolve recombination-specific underidentification",
            },
            "wait_for_first_structurally_different_joint_event": {
                "status": "REJECT_HIDDEN_ORACLE_EXPOSURE",
            },
            "whole_transaction_tick0_itt_only": {
                "status": "HOLD_VALID_BUT_COARSER_AND_MORE_EXPENSIVE",
                "reason": "valid for policy-level effect, but gives up the existing exact common-prehistory/event anchor and still cannot isolate hereditary composition",
            },
            "three_arm_common_prehistory_with_subjectvm_cut": {
                "status": "ADMIT_DESIGN_FAMILY_AFTER_MECHANICAL_PREFLIGHT",
            },
            "body_plus_subjectvm_full_heredity_cut_now": {
                "status": "HOLD_HIGHER_INTERVENTION_DEBT",
                "reason": "BODY replacement would interact with genotype-derived morphology/capacity/development and birth-time mutation semantics; isolate SubjectVM structural composition first",
            },
        },
        "decision": {
            "classification": CLASSIFICATION,
            "first_arbitrary_event_causal_validity_retained": True,
            "first_arbitrary_event_is_recombination_specific_proxy": False,
            "hidden_contrast_treatment_selection_authorized": False,
            "observer_only_contrast_modifier_authorized": True,
            "all_source_zero_no_exposure_inclusion_required_for_future_primary": True,
            "subjectvm_structural_neutralization_cut_scientifically_admitted": False,
            "subjectvm_structural_neutralization_mechanical_preflight_admitted_next": True,
            "runtime_change_authorized": False,
            "new_scientific_execution_authorized": False,
            "fresh_preregistration_authorized": False,
            "selection_qualification": False,
            "V7_authorized": False,
            "next_component": NEXT,
            "claim_boundary": "The existing first-arbitrary production joint exposure is causally valid for the full joint transaction, but it does not identify recombination-specific utility and its frozen landmarks carried almost no SubjectVM structural contrast. Hidden-contrast event selection is rejected. The next admissible step is only a nonfresh mechanical preflight of a study-local SubjectVM structural-composition cut that preserves all joint transaction and BODY heredity semantics. No fresh panel, effect gate, mechanism/ecology change, Selection or V7 is authorized.",
        },
    }
    return {**unsigned, "review_canonical_sha256": canonical(unsigned)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    review = build_review()
    args.output.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n")
    print(
        json.dumps(
            {
                "classification": review["decision"]["classification"],
                "next_component": review["decision"]["next_component"],
                "review_canonical_sha256": review["review_canonical_sha256"],
                "file_sha256": sha(args.output),
                "simulation_step_calls": review["simulation_step_calls"],
                "fresh_preregistration_authorized": review["decision"]["fresh_preregistration_authorized"],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
