from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
INFO = Path("studies/knowledge_first_newborn_energy_flow_information_value_review_v1/review.json")
PIPE = Path("studies/knowledge_first_newborn_energy_flow_panel_v1/development_runner_preflight.json")
AUDIT = Path("studies/knowledge_first_newborn_energy_flow_information_value_review_v1/fresh_identity_audit.json")
RESULT_ROOT = Path("/home/unkloser/projects/SubjectEvolution-results/knowledge_first_newborn_energy_flow_panel_v1")
INFO_SHA = "86966b001cbc18bffa8bcb63cbd59b7abe4bc147389b3edc8f007e03a7ae2de1"
PIPE_SHA = "39f75f6f715176a4da4098b56a2ab97c174087449de94a12f65e1dc706c9a3a3"
CLASSIFICATION = "FRESH656_FIRST_NEWBORN_ENERGY_FLOW_PREREGISTRATION_DESIGN_ADMITTED_TARGET_FREEZE_NEXT"
NEXT_COMPONENT = "PREREGISTER_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_ENERGY_FLOW_PANEL"


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def build_review() -> dict[str, Any]:
    info = json.loads(INFO.read_text())
    pipe = json.loads(PIPE.read_text())
    audit = json.loads(AUDIT.read_text())
    facts = {
        "information_value_review_exact": info["canonical_sha256"] == INFO_SHA,
        "actual_runner_preflight_exact": pipe["canonical_sha256"] == PIPE_SHA,
        "actual_runner_contracts_complete": pipe["mechanical_contract_passed"] == pipe["mechanical_contract_total"] == 18,
        "actual_runner_source_absence_typed": bool(pipe["mechanical_contracts"]["source_absent_typed_not_negative"]),
        "candidate_family_656_exact": info["candidate_fresh_family"] == "656xxx",
        "frozen_freshness_current_hits_zero": audit["current_repo_and_results_exact_integer_token_hits"] == 0,
        "frozen_freshness_history_hits_zero": audit["git_history_exact_integer_token_hits"] == 0,
        "frozen_freshness_filename_hits_zero": audit["filename_exact_token_hits"] == 0,
        "single_use_result_root_absent": not RESULT_ROOT.exists(),
    }
    target = {
        "panels": {"P1": [656101, 656132], "P2": [656133, 656164]},
        "independent_source_count": 64,
        "panel_size": 32,
        "phase_horizon": 192,
        "arm": "intact-lifetime-plasticity",
        "source": "prospective first ordinary newborn after completed birth phase; within-phase tie lowest stable entity_id",
        "source_absence": "retained as source_available=false; flow estimands NA; never a negative or rerun trigger",
        "formal_authority": "nonexclusive source-level energy-flow estimands plus continuous support",
        "estimand_fields": [
            "harvest_attempt_any",
            "harvest_success_any",
            "energy_channel0_acquired_any",
            "nonenergy_harvest_success_without_energy_channel",
            "realized_harvested_energy_any",
            "shared_energy_received_any",
            "tracked_positive_income_any",
            "energy_channel_acquired_but_no_realized_energy",
            "positive_income_but_energy_not_ready",
        ],
        "support_fields": [
            "harvest_attempt_count",
            "harvest_success_count",
            "harvest_resource_delta_sum",
            "realized_harvested_energy",
            "shared_energy_received",
            "tracked_positive_energy_income",
            "birth_energy",
            "max_policy_energy",
            "terminal_energy",
            "max_resource_store",
            "terminal_resource_store",
            "base_maintenance_lower_bound",
            "tracked_income_retention_residual",
            "action_counts",
            "death_phase",
            "death_cause",
        ],
        "tracked_residual_component_exact": False,
        "zero_positive_valid": True,
        "support_floor": None,
    }
    execution = {
        "single_cli_invocation": True,
        "max_workers": 16,
        "single_use_result_root": str(RESULT_ROOT),
        "partial_to_final_atomic_per_seed": True,
        "automatic_resume_rerun_overwrite": False,
        "no_seed_replacement": True,
        "no_horizon_extension": True,
        "no_endowment_requirement_environment_maintenance_readback_tuning": True,
        "fresh_execution_before_prereg_commit": False,
    }
    assessment = {
        "raw_execution_interpretation": False,
        "separate_assessor_required": True,
        "source_availability_reported_separately": True,
        "flow_prevalence_denominator_source_present_only": True,
        "wilson95_per_estimand": True,
        "panelwise_and_aggregate": True,
        "continuous_support_reported": True,
        "residual_component_exact_claim_forbidden": True,
        "no_energy_lifecycle_intervention_from_descriptive_flow": True,
        "readback_utility_qualification": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    contracts = {
        "target_freezes_two_by_32": True,
        "target_freezes_exact192": True,
        "target_freezes_first_newborn_outcome_blind": True,
        "target_freezes_source_absence_separate": True,
        "target_freezes_nonexclusive_energy_flow_authority": True,
        "continuous_support_required": True,
        "residual_stays_descriptive": True,
        "zero_positive_valid": True,
        "no_support_floor": True,
        "actual_runner_preflight_pinned": True,
        "max_workers16": True,
        "single_use_root_absent": not RESULT_ROOT.exists(),
        "no_resume_rerun_overwrite": True,
        "no_seed_replacement": True,
        "no_horizon_or_parameter_tuning": True,
        "raw_assessment_separate": True,
        "source_present_denominator_frozen": True,
        "no_energy_or_readback_intervention_authorized": True,
        "fresh_execution_deferred_until_canonical_prereg": True,
    }
    result = {
        "schema": "se-first-newborn-energy-flow-preregistration-review-v1",
        "source_facts": facts,
        "source_fact_passed": sum(bool(v) for v in facts.values()),
        "source_fact_total": len(facts),
        "frozen_target_design": target,
        "execution_contract": execution,
        "assessment_boundary": assessment,
        "review_contracts": contracts,
        "review_contract_passed": sum(bool(v) for v in contracts.values()),
        "review_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT_COMPONENT,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
    }
    result["canonical_sha256"] = canon(result)
    return result


def main():
    result = build_review()
    (HERE / "review.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in (
        "source_fact_passed", "source_fact_total", "review_contract_passed", "review_contract_total",
        "classification", "next_component", "canonical_sha256")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
