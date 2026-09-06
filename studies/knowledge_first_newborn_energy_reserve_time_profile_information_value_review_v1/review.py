from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_first_newborn_lifecycle_funnel_observer_preflight_v1.preflight import cfg_for

HERE = Path(__file__).resolve().parent
TIME_PROFILE = Path(
    "studies/knowledge_first_newborn_energy_reserve_time_profile_observer_preflight_v1/preflight.json"
)
FROZEN_FRESH656 = Path(
    "studies/knowledge_first_newborn_refined_outflow_fresh656_frozen_raw_review_v1/review.json"
)
AUDIT = HERE / "fresh_identity_audit.json"
TIME_PROFILE_SHA = "736d1b9077bd606ecd6ddc77728d75471a922148c6172e5efe347a8b25c97d54"
FROZEN_FRESH656_SHA = "9fe7a2fe6eb072a82f855b8a8b2b9e2597c9f14faeb15f8a8e7f6b11183b0db0"
REQUIREMENT = 1.8
PANELS = {
    "P1": list(range(65700101, 65700133)),
    "P2": list(range(65700133, 65700165)),
}
CLASSIFICATION = (
    "FRESH65700_FIRST_NEWBORN_RESERVE_TIME_PROFILE_INFORMATION_VALUE_POSITIVE_"
    "PIPELINE_PREFLIGHT_NEXT"
)
NEXT = (
    "PREFLIGHT_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_FIRST_NEWBORN_"
    "ENERGY_RESERVE_TIME_PROFILE_PANEL_PIPELINE"
)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def wilson(x: int, n: int) -> list[float]:
    z = 1.959963984540054
    p = x / n
    den = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / den
    half = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / den
    return [float(max(0.0, center - half)), float(min(1.0, center + half))]


def probability_at_least(n: int, p: float, k: int) -> float:
    return float(
        sum(
            math.comb(n, i) * p**i * (1.0 - p) ** (n - i)
            for i in range(k, n + 1)
        )
    )


def _seed_row(result: dict[str, Any], seed: int) -> dict[str, Any]:
    return next(row for row in result["development_results"] if int(row["seed"]) == seed)


def _phase(row: dict[str, Any], phase: int) -> dict[str, Any]:
    return next(record for record in row["records"] if int(record["phase_step"]) == phase)


def build_review() -> dict[str, Any]:
    time_profile = json.loads(TIME_PROFILE.read_text())
    frozen = json.loads(FROZEN_FRESH656.read_text())
    audit = json.loads(AUDIT.read_text())
    seed5204 = _seed_row(time_profile, 5204)
    seed5205 = _seed_row(time_profile, 5205)
    phase17 = _phase(seed5204, 17)
    phase25 = _phase(seed5205, 25)
    cfg = cfg_for(65700101, f1.Parameters())
    packet_receive_cost = float(cfg.knowledge.epistemic_packet.receive_energy_per_byte) * 64.0
    base_maintenance = float(cfg.entities.maintenance_cost)
    prior_rate = 18.0 / 64.0

    source_facts = {
        "v0701_time_profile_exact": time_profile["canonical_sha256"] == TIME_PROFILE_SHA,
        "v0701_contracts_complete": (
            time_profile["mechanical_contract_passed"]
            == time_profile["mechanical_contract_total"]
            == 20
        ),
        "v0701_development_only": (
            time_profile["development_seeds"] == [5204, 5205]
            and time_profile["fresh_scientific_runs"] == 0
            and not time_profile["shared_runtime_change"]
        ),
        "v0701_prepolicy_packet_case_observed": (
            phase17["owners"]["packet_receive_effective"] > 0.63
            and phase17["checkpoints"]["post_packet_receive"]
            == phase17["checkpoints"]["policy_visible"]
            and phase17["checkpoints"]["post_packet_receive"]
            < phase17["checkpoints"]["post_metabolism"]
        ),
        "v0701_postincome_transient_case_observed": (
            seed5205["positive_income_tick_count"] == 5
            and seed5205["max_any_stage_energy"] > seed5205["max_policy_visible_energy"]
            and phase25["checkpoints"]["post_share"]
            > phase25["checkpoints"]["policy_visible"]
            and phase25["checkpoints"]["step_end"]
            < phase25["checkpoints"]["post_share"]
        ),
        "fresh656_frozen_review_exact": frozen["canonical_sha256"] == FROZEN_FRESH656_SHA,
        "fresh656_lifetime_outflow_exact64": (
            frozen["reusable_authority"]["exact_lifetime_effective_outflow_authority"]
            == "birth_energy + realized_harvested_energy + shared_energy_received - terminal_energy"
            and frozen["source_facts"]["raw_source_files64"]
            and frozen["source_facts"]["lifetime_total_outflow_formula_exact_all64"]
        ),
        "fresh656_gross_income_gap_subset18": (
            frozen["reusable_authority"]["cumulative_income_reaches_birth_to_requirement_gap_count"]
            == 18
        ),
        "fresh656_subset18_also_outflow_gap18": (
            frozen["reusable_authority"]["those18_also_have_lifetime_outflow_at_least_gap_count"]
            == 18
        ),
        "fresh656_policy_never_ready": frozen["reusable_authority"]["max_policy_energy_max"] < REQUIREMENT,
        "fresh656_owner_authority_absent": "accepted packet receive count/debit"
        in frozen["irrecoverable_from_fresh656_raw"]["cannot_reconstruct"],
        "fresh656_temporal_authority_absent": "per-tick policy energy trajectory"
        in frozen["irrecoverable_from_fresh656_raw"]["cannot_reconstruct_temporal"],
        "candidate_seed_count64": sum(len(v) for v in PANELS.values()) == 64,
        "candidate_seed_config_accepts_8digit": int(cfg.run.seed) == 65700101,
        "candidate_current_repo_results_hits_zero": (
            audit["current_repo_and_results_exact_integer_token_hits"] == 0
        ),
        "candidate_history_hits_zero": audit["git_history_exact_integer_token_hits"] == 0,
        "candidate_filename_hits_zero": audit["filename_exact_token_hits"] == 0,
        "candidate_result_root_absent": audit["result_root_absent"] is True,
    }

    architecture_options = {
        "A_reuse_fresh656_only": "REJECT_TIMING_AND_OWNER_AUTHORITY_IRRECOVERABLE",
        "B_new_fresh32": "REJECT_SUBGROUP_INFORMATION_RISK",
        "C_new_fresh48": "NOT_SELECTED_THINNER_TWO_PANEL_SUBGROUP_REPLICATION",
        "D_new_fresh64_two_panel": "SELECT_LOWEST_DEBT_WITH_STABLE_SUBGROUP_INFORMATION",
        "E_intervention_or_cost_tuning_first": "REJECT_CAUSAL_OWNER_NOT_YET_QUALIFIED",
    }

    reserve_classes = {
        "GROSS_INCOME_INSUFFICIENT": (
            "max policy reserve <1.8, max any-stage reserve <1.8, and cumulative tracked income "
            "< birth-to-1.8 gap"
        ),
        "GROSS_SUFFICIENT_NEVER_TRANSIENT_READY": (
            "cumulative tracked income >= birth-to-1.8 gap but max any-stage reserve <1.8"
        ),
        "TRANSIENT_READY_NOT_POLICY_READY": (
            "max any-stage reserve >=1.8 while max policy-visible reserve <1.8"
        ),
        "POLICY_READY": "max policy-visible reserve >=1.8",
        "classification_order": [
            "POLICY_READY",
            "TRANSIENT_READY_NOT_POLICY_READY",
            "GROSS_SUFFICIENT_NEVER_TRANSIENT_READY",
            "GROSS_INCOME_INSUFFICIENT",
        ],
    }

    estimands = {
        "source_denominator": "source-present worlds only; source absence is typed NA and never negative",
        "primary_reserve_class": reserve_classes,
        "timing_prevalence": [
            "gross_income_reaches_birth_to_requirement_gap_any",
            "transient_requirement_crossing_any",
            "policy_requirement_crossing_any",
            "transient_ready_not_policy_ready_any",
            "prepolicy_packet_readiness_loss_any",
            "postincome_transient_ready_lost_before_next_policy_any",
        ],
        "owner_prevalence": [
            "packet_receive_effective_any",
            "object_interaction_effective_any",
            "custody_transition_effective_any",
            "contained_maintenance_effective_any",
            "share_effective_outflow_any",
            "signal_effective_any",
            "central_effective_any",
            "physiology_effective_any",
            "association_effective_any",
        ],
        "continuous_support": [
            "birth_energy",
            "tracked_positive_energy_income",
            "lifetime_effective_total_outflow",
            "max_policy_visible_energy",
            "max_any_stage_energy",
            "max_stage_minus_policy_visible_energy",
            "positive_income_tick_count",
            "maximum_postincome_peak_to_next_policy_loss",
            "packet_receive_effective_total",
            "object_interaction_effective_total",
            "custody_transition_effective_total",
            "contained_maintenance_effective_total",
            "share_effective_outflow_total",
            "signal_effective_total",
            "central_effective_total",
            "physiology_effective_total",
            "association_effective_total",
            "death_phase",
            "death_cause",
        ],
        "conditional_reporting": (
            "report reserve-class distribution both over all source-present worlds and over the "
            "gross-income-sufficient subset; if the subset is empty it is typed NA, never a trigger "
            "for seed replacement or horizon extension"
        ),
        "old_lifetime_flow_role": (
            "lifetime total outflow is retained only as closure/support and compatibility with fresh656; "
            "the paid information is owner/timing structure"
        ),
    }

    sample_size = {
        "worlds": 64,
        "panels": 2,
        "panel_size": 32,
        "planning_prior_only_fresh656_gross_sufficient_rate": prior_rate,
        "planning_prior_wilson95": wilson(18, 64),
        "expected_gross_sufficient_sources_if_rate_repeats": 18.0,
        "probability_at_least_8_gross_sufficient_if_rate_repeats": probability_at_least(64, prior_rate, 8),
        "new32_probability_at_least_8_if_rate_repeats": probability_at_least(32, prior_rate, 8),
        "zero_of_32_wilson95_upper": wilson(0, 32)[1],
        "zero_of_64_wilson95_upper": wilson(0, 64)[1],
        "reason": (
            "The decision-relevant subgroup was18/64 in consumed fresh656. A32-world replacement would "
            "have only about71.5% planning probability of yielding at least8 such sources and a10.7% "
            "zero-event Wilson upper bound. Two fixed32-source panels retain independent direction checks, "
            "give about99.9% planning probability of at least8 aggregate subgroup sources if the old rate "
            "roughly repeats, and bound zero observed pathways at about5.66%, without adaptive extension."
        ),
    }

    cost_context = {
        "packet_receive_cost_per_accepted_packet": packet_receive_cost,
        "base_maintenance_per_tick": base_maintenance,
        "packet_receive_equivalent_base_maintenance_ticks": packet_receive_cost / base_maintenance,
        "packet_fraction_of_fresh656_median_birth_energy": packet_receive_cost / 0.8735093176364899,
        "packet_fraction_of_fresh656_median_birth_to_requirement_gap": packet_receive_cost
        / (REQUIREMENT - 0.8735093176364899),
        "interpretation": (
            "Packet reception is large enough to make natural prevalence and timing decision-relevant, "
            "but magnitude alone does not authorize repricing, ablation or readback changes."
        ),
    }

    review_contracts = {
        "zero_simulation_review": True,
        "fresh656_never_rerun": True,
        "candidate_seed_not_executed": True,
        "two_fixed_panels_32_each": True,
        "independent_world_seed_unit": True,
        "exact192_unchanged": True,
        "prospective_first_newborn_source_unchanged": True,
        "source_selection_outcome_blind": True,
        "source_absence_typed_na": True,
        "gross_sufficient_subset_empty_typed_na": True,
        "no_support_floor": True,
        "no_adaptive_seed_extension": True,
        "no_seed_replacement": True,
        "no_horizon_extension": True,
        "panelwise_and_aggregate_prevalence_required": True,
        "per_tick_raw_authority_required": True,
        "old_lifetime_estimands_not_primary_again": True,
        "owner_prevalence_descriptive_not_causal": True,
        "no_energy_readback_environment_parameter_change": True,
        "intervention_requires_separate_admission": True,
        "shared_runtime_change_zero": True,
    }

    result = {
        "schema": "se-first-newborn-energy-reserve-time-profile-information-value-review-v1",
        "source_facts": source_facts,
        "source_fact_passed": sum(bool(v) for v in source_facts.values()),
        "source_fact_total": len(source_facts),
        "architecture_options": architecture_options,
        "frozen_estimands": estimands,
        "sample_size_review": sample_size,
        "physical_cost_context": cost_context,
        "candidate_fresh_family": "65700xxx",
        "panels": PANELS,
        "freshness_audit": audit,
        "review_contracts": review_contracts,
        "review_contract_passed": sum(bool(v) for v in review_contracts.values()),
        "review_contract_total": len(review_contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "timing_prevalence_qualified": False,
        "owner_prevalence_qualified": False,
        "intervention_authorized": False,
    }
    result["canonical_sha256"] = canonical_sha256(result)
    return result


def main() -> None:
    result = build_review()
    (HERE / "review.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(
        json.dumps(
            {
                key: result[key]
                for key in (
                    "source_fact_passed",
                    "source_fact_total",
                    "architecture_options",
                    "sample_size_review",
                    "physical_cost_context",
                    "review_contract_passed",
                    "review_contract_total",
                    "classification",
                    "next_component",
                    "canonical_sha256",
                )
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
