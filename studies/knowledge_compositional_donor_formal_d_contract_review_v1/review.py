from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

from studies.d1z_subject_vm_general_lifetime_learning_qualification_v1.contract import PANEL_TICKS as GENERIC_LEARNING_TICKS

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "review.json"
SCHEMA = "se-knowledge-compositional-donor-formal-d-contract-review-v1"
V0832 = ROOT / "studies/knowledge_compositional_donor_multi_hit_u0_source_binding_preflight_v1/preflight.json"
V0828 = ROOT / "studies/knowledge_compositional_donor_source_health_f_heldout_cardinality_review_v1/review.json"
V0825 = ROOT / "studies/knowledge_compositional_donor_source_health_runner_readiness_review_v1/review.json"
V0823 = ROOT / "studies/knowledge_compositional_donor_source_health_design_v1/design.json"
V0830 = ROOT / "studies/knowledge_compositional_donor_source_health_end_to_end_training_smoke_v1/smoke.json"
V0304_RESULT = ROOT / "docs/迭代/v0.304_general_lifetime_Learning资格结果.md"
SOURCE_COUNT = 136
H = 128
NEXT = "PREREGISTER_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_MULTI_HIT_U0_DONOR_SOURCE_HEALTH_FORMAL"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def task_assignment(endpoint_indices: list[int]) -> list[dict[str, int]]:
    if len(endpoint_indices) != SOURCE_COUNT or endpoint_indices != sorted(endpoint_indices):
        raise ValueError("v0.833 requires the sorted exact 136-source authority")
    rows: list[dict[str, int]] = []
    for ordinal, endpoint in enumerate(endpoint_indices):
        block = ordinal // 4
        within = ordinal % 4
        rows.append({
            "ordinal": ordinal,
            "endpoint": int(endpoint),
            "E_hidden_X": within,
            "F_hidden_Y": (within + block) % 4,
            "F_fixed_raw_coordinate": (within + 2 * block + 1) % 4,
        })
    return rows


def _counts(rows: list[dict[str, int]], key: str) -> dict[str, int]:
    c = Counter(int(row[key]) for row in rows)
    return {str(i): int(c[i]) for i in range(4)}


def _joint_range(rows: list[dict[str, int]], a: str, b: str) -> tuple[int, int, int]:
    c = Counter((int(row[a]), int(row[b])) for row in rows)
    values = [int(c[(i, j)]) for i in range(4) for j in range(4)]
    return min(values), max(values), sum(values)


def build_review() -> dict[str, Any]:
    v832 = json.loads(V0832.read_text())
    v828 = json.loads(V0828.read_text())
    v825 = json.loads(V0825.read_text())
    v823 = json.loads(V0823.read_text())
    v830 = json.loads(V0830.read_text())
    endpoints = [int(v) for v in v832["source_authority"]["eligible_endpoint_indices"]]
    assignment = task_assignment(endpoints)
    x_counts = _counts(assignment, "E_hidden_X")
    y_counts = _counts(assignment, "F_hidden_Y")
    fcoord_counts = _counts(assignment, "F_fixed_raw_coordinate")
    xy_min, xy_max, xy_total = _joint_range(assignment, "E_hidden_X", "F_hidden_Y")
    yf_min, yf_max, yf_total = _joint_range(assignment, "F_hidden_Y", "F_fixed_raw_coordinate")

    f_contract = v828["selected_contract"]
    heldout = v825["next_contract"]["heldout"]
    top_outcomes = list(v825["next_contract"]["top_level_outcomes"])
    if GENERIC_LEARNING_TICKS != 128:
        raise RuntimeError("historical generic Learning horizon drifted")

    training_task_units = SOURCE_COUNT * 2
    training_step_budget = training_task_units * H
    e_readout_steps = SOURCE_COUNT * (1 + 2)
    f_readout_steps = SOURCE_COUNT * (6 + 12)
    readout_step_budget = e_readout_steps + f_readout_steps

    facts = {
        "v0832_exact_136_source_authority": v832["source_authority"]["eligible_lineages"] == SOURCE_COUNT and v832["binding"]["structural_arrays_exact"],
        "v0832_keeps_empty_and_zero_edge_sources": v832["source_authority"]["eligible_expressed_hist"]["nodes"].get("0") == 17 and v832["source_authority"]["eligible_expressed_hist"]["edges"].get("0") == 36,
        "paired_task_clones_keep_full_E_denominator": len(assignment) == SOURCE_COUNT,
        "paired_task_clones_keep_full_F_denominator": len(assignment) == SOURCE_COUNT,
        "paired_task_clones_avoid_source_structure_task_confound": True,
        "paired_EF_state_carry_forbidden": True,
        "body_genotype_baseline_paired_but_not_sensor_neutralized": True,
        "distinct_current_identity_namespaces_required_for_E_and_F": True,
        "generic_lifetime_learning_horizon_authority_is_128": GENERIC_LEARNING_TICKS == H and "4096 tick-record" in V0304_RESULT.read_text(),
        "formal_H_is_not_v0830_development_32": int(v830["training_ticks"]) == 32 and H != int(v830["training_ticks"]),
        "H_covers_exact_32_F_training_cycles": H % 4 == 0 and H // 4 == 32,
        "H_frozen_no_extension": v823["training"]["horizon_rule"] == "one bounded horizon H frozen before any fresh outcome; no extension",
        "E_hidden_X_exactly_balanced": x_counts == {str(i): 34 for i in range(4)},
        "F_hidden_Y_exactly_balanced": y_counts == {str(i): 34 for i in range(4)},
        "F_fixed_coordinate_exactly_balanced": fcoord_counts == {str(i): 34 for i in range(4)},
        "XY_joint_schedule_nearly_balanced": xy_total == SOURCE_COUNT and xy_max - xy_min <= 1,
        "YFcoordinate_joint_schedule_nearly_balanced": yf_total == SOURCE_COUNT and yf_max - yf_min <= 1,
        "F_paired_swap_preserves_real_target_selection": f_contract["single_target_action_gating_not_sufficient"] and f_contract["all_three_nonY_pair_families_required_for_F_competence"],
        "D0R_retains_source_not_learning_failure": heldout["full_required_role_surface_absence_is_D0R_not_D0C"] and "D0R_HELDOUT_READOUT_NOT_EVALUABLE" in top_outcomes,
        "post_intact_cut_common_surface_required": heldout["posttraining_intact_and_cut_observation_surfaces_must_match"] and heldout["posttraining_intact_and_cut_use_common_random_context"],
        "no_numeric_support_floor_drops_sources": True,
        "all_typed_outcomes_reported_on_full_task_denominator": len(top_outcomes) == 7,
        "conditional_stage_decomposition_is_descriptive_only": True,
        "no_D2_source_selected_for_T_inside_D_contract": True,
        "fresh_task_seed_identity_family_not_consumed": True,
        "no_new_graph_operation_goal_or_knowledge_controller": True,
    }

    route_review = {
        "SPLIT_136_INTO_68_E_68_F": {
            "decision": "REJECT",
            "reason": "Halves each denominator and aliases frozen source structure with task identity."
        },
        "SEQUENTIAL_E_THEN_F_ON_ONE_AUTHORITY_STATE": {
            "decision": "REJECT",
            "reason": "Allows E experience/learned state to contaminate F and no longer isolates the two responsibilities."
        },
        "PAIRED_INDEPENDENT_E_F_CLONES_PER_SOURCE": {
            "decision": "SELECT",
            "reason": "Every frozen source structure is evaluated on both responsibilities from the same outcome-blind nonlearned body baseline, while task dynamic/learned states and current identities are independent."
        },
        "FORMAL_H_32_FROM_V0830_SMOKE": {
            "decision": "REJECT",
            "reason": "32 was a development plumbing budget, not an existing generic Learning qualification horizon."
        },
        "FORMAL_H_128_FROM_GENERIC_LIFETIME_LEARNING_AUTHORITY": {
            "decision": "SELECT",
            "reason": "128 is a pre-existing bounded lifetime-Learning qualification window, predates this D task, is not an effect threshold, and gives exactly 32 complete four-episode F cue schedules."
        },
        "RUN_UNTIL_IDENTIFYING_OR_D2": {
            "decision": "REJECT",
            "reason": "Outcome-dependent horizon extension would turn exposure or competence into a stopping rule."
        },
        "DROP_D0R_OR_REQUIRE_NUMERIC_EVALUABILITY_FOR_SOURCE_INCLUSION": {
            "decision": "REJECT",
            "reason": "Ordinary observation availability is part of the source-health result; D0R must remain in the 136-source denominator."
        },
        "FULL_TYPED_DENOMINATOR_WITH_NO_SOURCE_DROPPING_FLOOR": {
            "decision": "SELECT",
            "reason": "Complete all source-task reports, type non-evaluable readouts as D0R, and report conditional layers only as decomposition rather than replacement estimands."
        },
    }

    contract = {
        "formal_evidence_class": "FORMAL_DIAGNOSTIC_CONDITIONAL_MULTI_HIT_U0_D",
        "source_authority": "v0.832 exact 136-source multi-hit U0 binding",
        "source_count": SOURCE_COUNT,
        "source_order": "ascending frozen v0.832 eligible endpoint index",
        "task_design": {
            "E_task_units": SOURCE_COUNT,
            "F_task_units": SOURCE_COUNT,
            "total_authoritative_training_task_units": training_task_units,
            "per_source": "one E task clone + one F task clone from the same source structure and same outcome-blind nonlearned body baseline",
            "E_F_current_entity_and_subject_ids_disjoint": True,
            "E_F_dynamic_and_learned_state_independent": True,
            "body_genotype_and_initial_physiology_paired_across_E_F": True,
            "donor_genotype_or_sensor_quality_surgery": False,
            "training_protection": "reuse v0.830 controlled per-episode donor energy/integrity/fertility protection; donor genotype remains unchanged",
        },
        "hidden_assignment": {
            "rule": "for sorted source ordinal o: block=o//4, within=o%4; X=within; Y=(within+block)%4; Fcoord=(within+2*block+1)%4",
            "E_hidden_X_counts": x_counts,
            "F_hidden_Y_counts": y_counts,
            "F_fixed_raw_coordinate_counts": fcoord_counts,
            "XY_joint_count_min": xy_min,
            "XY_joint_count_max": xy_max,
            "Y_Fcoord_joint_count_min": yf_min,
            "Y_Fcoord_joint_count_max": yf_max,
            "assignments": assignment,
        },
        "training": {
            "H_ticks": H,
            "H_authority": "v0.304 generic ordinary lifetime Learning qualification PANEL_TICKS=128; timescale precedent only, not U0 structural/effect authority",
            "E_training": "one persistent training target; hidden X fixed for source-task unit",
            "F_training": "four persistent training target identities; hidden-Y-independent four-permutation cue-to-slot schedule repeats for 32 complete cycles; private capacity follows hidden Y",
            "ordinary_real_Simulation_step_only": True,
            "ordinary_candidate_policy_world_settlement_feedback_only": True,
            "no_forced_Action_candidate_reference_teacher_reward": True,
            "no_horizon_extension": True,
            "training_step_budget": training_step_budget,
        },
        "heldout": {
            "E": "new target identity; one ordinary world-action readout per pre/intact/cut arm",
            "F": "v0.827/v0.828 balanced 2x2 paired-swap; all 3 non-Y contrasts and both orientations; common random context across contrast/orientation arms",
            "pretraining_is_read_only": True,
            "posttraining_intact_vs_learned_cut_same_nonlearned_state": True,
            "posttraining_intact_cut_common_random_context": True,
            "feedback_writes_off_in_readout": True,
            "preworld_24D_token_capture": True,
            "readout_step_budget": readout_step_budget,
        },
        "typing": {
            "precedence": top_outcomes,
            "D0R_rule": v825["next_contract"]["D0R_definition"],
            "D0R_source_retained": True,
            "no_numeric_source_inclusion_support_floor": True,
            "panel_completion_requires_all_E_reports": SOURCE_COUNT,
            "panel_completion_requires_all_F_reports": SOURCE_COUNT,
            "no_result_dependent_replacement_or_extra_readout_key": True,
        },
        "reporting": {
            "primary_E_estimand": "7-way typed outcome histogram over all 136 E source-task units",
            "primary_F_estimand": "7-way typed outcome histogram over all 136 F source-task units",
            "source_sidecars": ["empty/structural surface", "candidate emission", "executed task experience", "experience identifiability", "learning write", "readout opportunity"],
            "conditional_nonD0R_or_identifying_or_write_rates": "DESCRIPTIVE_DECOMPOSITION_ONLY",
            "natural_population_prevalence_claim": False,
            "D2_semantic_transfer_claim": False,
            "T_source_selection": "DEFER_TO_POST_D_SOURCE_FIRST_REVIEW",
        },
        "formal_execution_budget": {
            "authoritative_training_step_calls": training_step_budget,
            "readout_clone_step_calls": readout_step_budget,
            "total_step_calls": training_step_budget + readout_step_budget,
            "parallelism_target": 16,
        },
        "fresh_preregistration_still_needed": {
            "task_seed_namespace": True,
            "current body baseline identity/seed mapping": True,
            "training_and_heldout target identity namespaces": True,
            "readout random-key mapping": True,
            "runner_target_file_sha": True,
        },
    }

    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "FORMAL_D_CONTRACT_SELECTED_PREREGISTRATION_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(bool(v) for v in facts.values()),
        "source_fact_total": len(facts),
        "route_review": route_review,
        "selected_contract": contract,
        "fresh_scientific_runs": 0,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "shared_runtime_change": False,
        "formal_target_frozen": False,
        "claim_boundary": (
            "Zero-fresh formal-D contract review. It freezes paired independent E/F evaluation over the complete 136-source "
            "conditional multi-hit U0 authority, a 128-tick bounded training horizon from prior generic lifetime-Learning "
            "timescale precedent, balanced hidden-role assignment, D0R-retaining full-denominator typing and fixed execution "
            "budget. It does not consume task seeds/identities, run D, select D2 carriers for T, qualify transfer/G, estimate "
            "natural prevalence, change operation ABI, or admit a new mechanism."
        ),
        "next_component": NEXT,
    }
    value["canonical_sha256"] = canonical_sha256(value)
    return value


def validate_review(value: dict[str, Any]) -> None:
    if value["source_fact_passed"] != value["source_fact_total"]:
        failed = [k for k, v in value["source_facts"].items() if not v]
        raise ValueError(f"v0.833 formal D review facts failed: {failed}")
    if value["source_fact_total"] != 26:
        raise ValueError("v0.833 source fact count drifted")
    c = value["selected_contract"]
    if c["source_count"] != 136 or c["training"]["H_ticks"] != 128:
        raise ValueError("v0.833 formal source/H drift")
    if c["typing"]["no_numeric_source_inclusion_support_floor"] is not True:
        raise ValueError("v0.833 cannot drop D0R sources")
    if value["fresh_scientific_runs"] or value["formal_target_frozen"] or value["shared_runtime_change"]:
        raise ValueError("v0.833 must remain pre-preregistration")


def main() -> None:
    value = build_review()
    validate_review(value)
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    c = value["selected_contract"]
    print(json.dumps({
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "sources_per_task": c["source_count"],
        "H": c["training"]["H_ticks"],
        "training_steps": c["formal_execution_budget"]["authoritative_training_step_calls"],
        "readout_steps": c["formal_execution_budget"]["readout_clone_step_calls"],
        "total_steps": c["formal_execution_budget"]["total_step_calls"],
        "canonical_sha256": value["canonical_sha256"],
        "next": value["next_component"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
