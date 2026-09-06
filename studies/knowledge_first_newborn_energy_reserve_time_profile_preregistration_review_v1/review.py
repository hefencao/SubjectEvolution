from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from studies.knowledge_first_newborn_energy_reserve_time_profile_panel_v1.contract import (
    MAX_WORKERS,
    PANEL_SEEDS,
    RESULT_ROOT,
    TARGET_PATH,
    TARGET_SCHEMA,
    canonical_sha256,
    file_sha256,
)

PROJECT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
INFO = Path(
    "studies/knowledge_first_newborn_energy_reserve_time_profile_information_value_review_v1/review.json"
)
PIPE = Path(
    "studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1/development_runner_preflight.json"
)
AUDIT = Path(
    "studies/knowledge_first_newborn_energy_reserve_time_profile_information_value_review_v1/fresh_identity_audit.json"
)
INFO_SHA = "492507270a33d81edb9be9a011bae51ac91cd61450af31fb1257e63bc920ba9d"
PIPE_SHA = "b019c06f184cd505c75109989513249ca5046cf0486b7f9372c0ef91cfd8dc56"
AUDIT_SHA = "a73d25ec16e746e7d519fa143ac10bc227e4fd9d2662d3f51c12c16954f9ddc0"
BASELINE_REF = "c8628130d47adedd081eebf4f444c3eed9ca7647"
CLASSIFICATION = (
    "FRESH65700_FIRST_NEWBORN_RESERVE_TIME_PROFILE_PREREGISTERED_"
    "SINGLE_USE_FORMAL_EXECUTION_NEXT"
)
NEXT = (
    "EXECUTE_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_"
    "ENERGY_RESERVE_TIME_PROFILE_PANEL"
)

PRIMARY_CLASSES = (
    "GROSS_INCOME_INSUFFICIENT",
    "GROSS_SUFFICIENT_NEVER_TRANSIENT_READY",
    "TRANSIENT_READY_NOT_POLICY_READY",
    "POLICY_READY",
)
TIMING_FIELDS = (
    "gross_income_reaches_birth_to_requirement_gap_any",
    "transient_requirement_crossing_any",
    "policy_requirement_crossing_any",
    "transient_ready_not_policy_ready_any",
    "prepolicy_packet_readiness_loss_any",
    "postincome_transient_ready_lost_before_next_policy_any",
)
OWNER_KEYS = (
    "metabolism_effective_outflow",
    "packet_receive_effective",
    "object_interaction_effective",
    "custody_transition_effective",
    "contained_maintenance_effective",
    "share_effective_outflow",
    "signal_effective",
    "central_effective",
    "physiology_effective",
    "association_effective",
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def source_paths() -> tuple[str, ...]:
    return (
        "docs/迭代/v0.701_post_repair_natural_epistemic_readback_first_newborn_energy_reserve_time_profile_observer机械预检.md",
        "docs/迭代/v0.702_post_repair_natural_epistemic_readback_first_newborn_energy_reserve_time_profile_information_value重审.md",
        "docs/迭代/v0.703_post_repair_natural_epistemic_readback_first_newborn_energy_reserve_time_profile_panel_pipeline机械预检.md",
        "studies/knowledge_first_newborn_energy_reserve_time_profile_observer_preflight_v1/preflight.py",
        "studies/knowledge_first_newborn_energy_reserve_time_profile_observer_preflight_v1/preflight.json",
        "studies/knowledge_first_newborn_energy_reserve_time_profile_information_value_review_v1/review.json",
        "studies/knowledge_first_newborn_energy_reserve_time_profile_information_value_review_v1/fresh_identity_audit.json",
        "studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1/core.py",
        "studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1/run_panel.py",
        "studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1/contract.py",
        "studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1/formal_entrypoint.py",
        "studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1/development_runner_preflight.json",
        "src/se/experiments/catalytic_feedback_network_incubation_f1.py",
        "src/se/runtime/sim.py",
        "src/se/runtime/resource_metabolism.py",
        "src/se/knowledge/epistemic.py",
        "src/se/runtime/signalling.py",
        "src/se/env/object_custody.py",
        "src/se/runtime/subject_object_interaction.py",
        "src/se/runtime/subject_object_custody_action_runtime.py",
        "src/se/runtime/share_settlement.py",
        "src/se/runtime/functional_execution.py",
        "src/se/runtime/physiology.py",
        "src/se/runtime/subject_vm_association_cost.py",
        "src/se/policy.py",
        "pyproject.toml",
    )


def build_target() -> dict[str, Any]:
    info = json.loads(INFO.read_text())
    pipe = json.loads(PIPE.read_text())
    audit = json.loads(AUDIT.read_text())
    if info["canonical_sha256"] != INFO_SHA:
        raise RuntimeError("v0.702 information-value identity drift")
    if pipe["canonical_sha256"] != PIPE_SHA:
        raise RuntimeError("v0.703 pipeline identity drift")
    if file_sha256(AUDIT) != AUDIT_SHA:
        raise RuntimeError("fresh65700 audit file identity drift")
    if audit["candidate_family"] != "65700xxx":
        raise RuntimeError("fresh65700 family drift")
    if any(
        int(audit[key]) != 0
        for key in (
            "current_repo_and_results_exact_integer_token_hits",
            "git_history_exact_integer_token_hits",
            "filename_exact_token_hits",
        )
    ):
        raise RuntimeError("fresh65700 pre-design identity is not clean")
    if RESULT_ROOT.exists():
        raise RuntimeError("single-use time-profile result root exists before target freeze")

    identity = [
        {"path": path, "sha256": file_sha256(PROJECT / path)}
        for path in source_paths()
    ]
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": "SUBJECT-KNOWLEDGE-FIRST-NEWBORN-ENERGY-RESERVE-TIME-PROFILE-PANEL-V1",
        "evidence_class": "PREREGISTRATION",
        "parent_experiment_id": (
            "REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_"
            "ENERGY_RESERVE_TIME_PROFILE_PREREGISTRATION"
        ),
        "runtime_version": "0.290.0",
        "baseline_ref": BASELINE_REF,
        "panels": {name: list(seeds) for name, seeds in PANEL_SEEDS.items()},
        "independent_source_unit": "world_seed",
        "independent_source_count": 64,
        "arm": "intact-lifetime-plasticity",
        "source_contract": {
            "total_phase_horizon": 192,
            "candidate": "first ordinary newborn after completed phase step",
            "within_tick_tie_break": "lowest newborn stable entity_id",
            "source_selection_outcome_blind": True,
            "source_absence_retained": True,
            "source_absence_estimands_na": True,
            "source_absence_seed_replacement": False,
        },
        "primary_reserve_classification": {
            "requirement": 1.8,
            "classification_order": [
                "POLICY_READY",
                "TRANSIENT_READY_NOT_POLICY_READY",
                "GROSS_SUFFICIENT_NEVER_TRANSIENT_READY",
                "GROSS_INCOME_INSUFFICIENT",
            ],
            "classes": list(PRIMARY_CLASSES),
            "gross_sufficient": (
                "tracked_positive_energy_income >= birth_to_requirement_gap"
            ),
            "transient_ready": "max_any_stage_energy >= 1.8",
            "policy_ready": "max_policy_visible_energy >= 1.8",
        },
        "estimands": {
            "source_prevalence_denominator": "source_present_worlds_only",
            "primary_class_prevalence": True,
            "conditional_primary_class_distribution": "gross_income_sufficient_source_subset",
            "empty_conditional_subset": "typed_na",
            "timing_fields": list(TIMING_FIELDS),
            "owner_any_fields": [f"{key}_any" for key in OWNER_KEYS],
            "owner_total_fields": list(OWNER_KEYS),
            "continuous_support": [
                "birth_energy",
                "birth_to_requirement_gap",
                "tracked_positive_energy_income",
                "lifetime_effective_total_outflow",
                "max_policy_visible_energy",
                "max_any_stage_energy",
                "max_stage_minus_policy_visible_energy",
                "positive_income_tick_count",
                "maximum_postincome_peak_to_next_policy_loss",
                "death_phase",
                "death_cause",
            ],
            "per_tick_records_persisted": True,
            "old_lifetime_flow_primary_again": False,
            "support_floor": None,
            "zero_positive_execution_valid": True,
        },
        "runner_apparatus": {
            "core_path": "studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1/core.py",
            "runner_path": "studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1/run_panel.py",
            "contract_path": "studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1/contract.py",
            "formal_entrypoint_path": "studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1/formal_entrypoint.py",
            "development_preflight_path": "studies/knowledge_first_newborn_energy_reserve_time_profile_panel_v1/development_runner_preflight.json",
            "development_preflight_canonical_sha256": PIPE_SHA,
            "development_contracts_complete": (
                pipe["mechanical_contract_passed"]
                == pipe["mechanical_contract_total"]
                == 23
            ),
            "canonical_v0701_observer_composed": True,
            "typed_source_absence_exact192_zero_birth_only": True,
        },
        "freshness_authority": {
            "audit_path": str(AUDIT),
            "audit_file_sha256": AUDIT_SHA,
            "audit_scope": "pre-design exact-token audit at v0.701 canonical",
            "candidate_family": "65700xxx",
            "candidate_seed_width_digits": 8,
            "current_repo_and_results_exact_integer_token_hits": 0,
            "git_history_exact_integer_token_hits": 0,
            "filename_exact_token_hits": 0,
        },
        "execution_contract": {
            "single_cli_invocation": True,
            "runner_flag": "--run-panel",
            "max_workers": MAX_WORKERS,
            "single_use_result_root": str(RESULT_ROOT),
            "result_root_absent_at_freeze": True,
            "partial_to_final_atomic_per_seed": True,
            "automatic_resume_rerun_overwrite": False,
            "no_seed_replacement": True,
            "no_horizon_extension": True,
            "no_adaptive_sample_extension": True,
            "no_parameter_tuning": True,
            "fresh_execution_before_prereg_commit": False,
        },
        "assessment_boundary": {
            "raw_execution_scientific_assessment": False,
            "separate_raw_closeout_required": True,
            "separate_assessor_required": True,
            "source_availability_reported_separately": True,
            "panelwise_and_aggregate_prevalence": True,
            "wilson95_for_source_level_prevalence": True,
            "conditional_subset_empty_is_na": True,
            "owner_prevalence_descriptive_not_causal": True,
            "timing_prevalence_descriptive_not_intervention": True,
            "energy_readback_environment_intervention_authorized": False,
            "selection_qualification": False,
            "V7_authorized": False,
        },
        "source_identity": identity,
        "source_identity_count": len(identity),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def build_review(target: dict[str, Any]) -> dict[str, Any]:
    info = json.loads(INFO.read_text())
    pipe = json.loads(PIPE.read_text())
    audit = json.loads(AUDIT.read_text())
    facts = {
        "information_value_review_exact": info["canonical_sha256"] == INFO_SHA,
        "pipeline_preflight_exact": pipe["canonical_sha256"] == PIPE_SHA,
        "pipeline_contracts23of23": pipe["mechanical_contract_passed"] == pipe["mechanical_contract_total"] == 23,
        "freshness_audit_file_exact": file_sha256(AUDIT) == AUDIT_SHA,
        "freshness_current_hits_zero": audit["current_repo_and_results_exact_integer_token_hits"] == 0,
        "freshness_history_hits_zero": audit["git_history_exact_integer_token_hits"] == 0,
        "freshness_filename_hits_zero": audit["filename_exact_token_hits"] == 0,
        "candidate_family_exact": target["freshness_authority"]["candidate_family"] == "65700xxx",
        "fixed64_exact": target["independent_source_count"] == 64,
        "two_panels32_exact": all(len(seeds) == 32 for seeds in target["panels"].values()),
        "single_use_root_absent": not RESULT_ROOT.exists(),
        "target_source_identity_nonempty": target["source_identity_count"] == len(source_paths()),
        "target_source_identity_all_current": all(
            (PROJECT / item["path"]).is_file()
            and file_sha256(PROJECT / item["path"]) == item["sha256"]
            for item in target["source_identity"]
        ),
    }
    contracts = {
        "target_exact192": target["source_contract"]["total_phase_horizon"] == 192,
        "target_first_newborn_outcome_blind": target["source_contract"]["source_selection_outcome_blind"],
        "source_absence_typed_na": target["source_contract"]["source_absence_estimands_na"],
        "source_absence_not_replaced": not target["source_contract"]["source_absence_seed_replacement"],
        "four_primary_classes_frozen": tuple(target["primary_reserve_classification"]["classes"]) == PRIMARY_CLASSES,
        "timing_fields_frozen": tuple(target["estimands"]["timing_fields"]) == TIMING_FIELDS,
        "owner_fields_frozen": tuple(target["estimands"]["owner_total_fields"]) == OWNER_KEYS,
        "per_tick_raw_required": target["estimands"]["per_tick_records_persisted"],
        "old_lifetime_flow_not_primary_again": not target["estimands"]["old_lifetime_flow_primary_again"],
        "empty_conditional_subset_na": target["estimands"]["empty_conditional_subset"] == "typed_na",
        "no_support_floor": target["estimands"]["support_floor"] is None,
        "zero_positive_valid": target["estimands"]["zero_positive_execution_valid"],
        "pipeline_pinned": target["runner_apparatus"]["development_preflight_canonical_sha256"] == PIPE_SHA,
        "canonical_v0701_observer_composed": target["runner_apparatus"]["canonical_v0701_observer_composed"],
        "max_workers16": target["execution_contract"]["max_workers"] == 16,
        "single_cli_invocation": target["execution_contract"]["single_cli_invocation"],
        "no_resume_rerun_overwrite": not target["execution_contract"]["automatic_resume_rerun_overwrite"],
        "no_seed_replacement": target["execution_contract"]["no_seed_replacement"],
        "no_horizon_extension": target["execution_contract"]["no_horizon_extension"],
        "no_adaptive_sample_extension": target["execution_contract"]["no_adaptive_sample_extension"],
        "no_parameter_tuning": target["execution_contract"]["no_parameter_tuning"],
        "raw_assessment_separate": not target["assessment_boundary"]["raw_execution_scientific_assessment"],
        "panelwise_and_aggregate_required": target["assessment_boundary"]["panelwise_and_aggregate_prevalence"],
        "owner_not_causal": target["assessment_boundary"]["owner_prevalence_descriptive_not_causal"],
        "intervention_not_authorized": not target["assessment_boundary"]["energy_readback_environment_intervention_authorized"],
        "fresh_execution_deferred_until_canonical_prereg": not target["execution_contract"]["fresh_execution_before_prereg_commit"],
    }
    result = {
        "schema": "se-first-newborn-energy-reserve-time-profile-preregistration-review-v1",
        "source_facts": facts,
        "source_fact_passed": sum(bool(v) for v in facts.values()),
        "source_fact_total": len(facts),
        "target_canonical_sha256": target["canonical_sha256"],
        "target_source_identity_count": target["source_identity_count"],
        "review_contracts": contracts,
        "review_contract_passed": sum(bool(v) for v in contracts.values()),
        "review_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "fresh_scientific_runs": 0,
        "candidate_fresh_jobs_executed": 0,
        "shared_runtime_change": False,
    }
    result["canonical_sha256"] = canon(result)
    return result


def main() -> None:
    target = build_target()
    TARGET_PATH.write_text(json.dumps(target, ensure_ascii=False, indent=2) + "\n")
    review = build_review(target)
    (HERE / "review.json").write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "source_fact_passed": review["source_fact_passed"],
        "source_fact_total": review["source_fact_total"],
        "review_contract_passed": review["review_contract_passed"],
        "review_contract_total": review["review_contract_total"],
        "target_canonical_sha256": review["target_canonical_sha256"],
        "target_source_identity_count": review["target_source_identity_count"],
        "classification": review["classification"],
        "next_component": review["next_component"],
        "canonical_sha256": review["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
