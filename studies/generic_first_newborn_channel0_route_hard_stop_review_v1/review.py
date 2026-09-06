from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

ASSESSMENT = Path(
    "studies/heredity_first_newborn_channel0_harvest_observer_panel_assessment_v1/assessment.json"
)
INFO_REVIEW = Path(
    "studies/generic_first_newborn_channel0_harvest_observer_information_value_review_v1/review.json"
)
ROUTE_REVIEW = Path(
    "studies/knowledge_natural_readback_generational_depth_route_alignment_review_v1/review.json"
)
ASSESSMENT_CANON = "600085b34197a7293c7e049e53a9b632343135cbcab2ae28fae77144aacfd336"
INFO_REVIEW_CANON = "4a10b9001d492fc63083ea9607b11c1c399f033401c64cf5daac94a459e41fa9"
ROUTE_REVIEW_CANON = "c25eb5dbfa6f2eb0447d0462941819cc4296abb399527907c9291d543c36f1cc"
TOTAL_REQUEST = 0.78
NEXT = "REVIEW_UNIFIED_SUBJECT_GRAPH_KNOWLEDGE_REENTRY_AFTER_GENERIC_LIFECYCLE_SPLIT"
CLASSIFICATION = (
    "POST_ASSESSMENT_HARD_STOP_GENERIC_LIFECYCLE_PAUSED_"
    "OPPORTUNITY_QUANTITY_AND_EXCLUSIVE_ALLOCATION_BOTH_REMAIN_"
    "UNIFIED_COGNITION_KNOWLEDGE_REENTRY_NEXT"
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def build_review() -> dict[str, Any]:
    assessment = json.loads(ASSESSMENT.read_text())
    info = json.loads(INFO_REVIEW.read_text())
    route = json.loads(ROUTE_REVIEW.read_text())
    if assessment.get("canonical_sha256") != ASSESSMENT_CANON:
        raise RuntimeError("assessment drift")
    if info.get("canonical_sha256") != INFO_REVIEW_CANON:
        raise RuntimeError("information-value review drift")
    if route.get("canonical_sha256") != ROUTE_REVIEW_CANON:
        raise RuntimeError("route-alignment review drift")

    all32 = assessment["all32"]
    opportunity_median = float(all32["channel0_immediate_opportunity"]["median"])
    baseline_mean = float(all32["inherited_baseline_p0"]["mean"])
    delta_mean = float(all32["contextual_delta_p0"]["mean"])
    relative_context_shift = abs(delta_mean) / baseline_mean

    facts = {
        "assessment_exact": True,
        "v0748_hard_stop_exact": True,
        "v0746_route_split_exact": True,
        "channel0_present_all122": all32["channel0_opportunity_positive_events"] == 122
        and all32["channel0_opportunity_zero_events"] == 0,
        "storage_clip_zero122": all32["channel0_storage_clipped_events"] == 0,
        "contextual_mean_shift_under_one_tenth_percent_of_baseline": relative_context_shift < 0.001,
        "contextual_delta_median_zero": float(all32["contextual_delta_p0"]["median"]) == 0.0,
        "keyed_sampling_exact": bool(all32["all_keyed_reconstruction_exact"]),
        "all32_sampling_difference_within_two_descriptive_sd": abs(
            float(all32["sampling_standardized_difference"])
        ) < 2.0,
        "gross_insufficient25_sampling_near_expected": abs(
            float(
                assessment["support_strata"]["gross_insufficient25"][
                    "sampling_standardized_difference"
                ]
            )
        ) < 1.0,
        "opportunity_median_is_small_fraction_of_full_request": opportunity_median / TOTAL_REQUEST < 0.05,
        "gross_strata_support_only": True,
        "simulation_runs_zero": True,
        "new_observer_runs_zero": True,
    }

    branches = {
        "A_current_cell_opportunity": {
            "decision": "PARTIAL_REMAINING_QUANTITY_CONSTRAINT_NOT_ABSENCE",
            "evidence": {
                "positive_events": all32["channel0_opportunity_positive_events"],
                "zero_events": all32["channel0_opportunity_zero_events"],
                "median_immediate_opportunity": opportunity_median,
                "median_fraction_of_full_request": opportunity_median / TOTAL_REQUEST,
            },
            "boundary": "Current-cell channel0 absence is rejected, but typical fair-share amount remains small. Resolving whether spatial/resource quantity is the dominant carrier bottleneck requires a new counterfactual or intervention and is not authorized by this hard-stop review.",
        },
        "B_contextual_preference": {
            "decision": "NOT_PRIMARY",
            "evidence": {
                "effective_p0_mean": all32["effective_p0"]["mean"],
                "inherited_baseline_p0_mean": baseline_mean,
                "contextual_delta_mean": delta_mean,
                "contextual_delta_median": all32["contextual_delta_p0"]["median"],
                "relative_abs_mean_shift": relative_context_shift,
            },
            "boundary": "Contextual modules do alter p0 event-by-event, but the aggregate shift is tiny and centered at zero; no preference intervention is admitted.",
        },
        "C_exclusive_allocation": {
            "decision": "REAL_AND_ARCHITECTURALLY_RELEVANT_NOT_ISOLATED_AS_SOLE_CAUSE",
            "evidence": {
                "expected_selected0": all32["expected_selected0_sum_p0"],
                "realized_selected0": all32["realized_selected0"],
                "sampling_standardized_difference": all32[
                    "sampling_standardized_difference"
                ],
                "selected_other_with_positive_opportunity": all32[
                    "selected_other_with_positive_channel0_opportunity"
                ],
            },
            "boundary": "The resolver is following inherited/general preference plus keyed exclusive single-channel sampling. Whether exclusivity is misaligned with body energy requirements cannot be isolated from the remaining opportunity-quantity constraint without a new mechanism/counterfactual study.",
        },
        "D_storage_room": {
            "decision": "REJECT_CURRENT_EVENT_LEVEL",
            "evidence": {
                "clipped_events": all32["channel0_storage_clipped_events"],
                "counterfactual_admitted_min": all32[
                    "channel0_counterfactual_admitted_request"
                ]["min"],
            },
            "boundary": "No storage-room intervention is admitted.",
        },
    }

    options = {
        "choose_A_now": "REJECT_REQUIRES_NEW_SPATIAL_OR_RESOURCE_COUNTERFACTUAL",
        "choose_B_now": "REJECT_CONTEXTUAL_EFFECT_TOO_SMALL_TO_BE_PRIMARY",
        "choose_C_now": "REJECT_AS_SOLE_CAUSE_OPPORTUNITY_QUANTITY_REMAINS_MIXED",
        "choose_D_now": "REJECT_ZERO_CLIPPING",
        "add_another_observer": "REJECT_BY_V0748_POST_ASSESSMENT_HARD_STOP",
        "pause_generic_lifecycle_and_return_to_unified_cognition_knowledge": "SELECT",
    }

    contracts = {
        "zero_simulation": True,
        "zero_new_observer": True,
        "no_new_threshold_rescue": True,
        "gross_support_not_promoted_to_primary": True,
        "no_A_intervention": True,
        "no_B_intervention": True,
        "no_C_intervention": True,
        "no_D_intervention": True,
        "no_deeper_observer_panel": True,
        "generic_lifecycle_paused": True,
        "knowledge_maturation_specific_path_remains_parked": True,
        "broader_unified_cognition_knowledge_reentry_allowed": True,
        "selection_v7_hold": True,
    }

    out = {
        "schema": "se-generic-first-newborn-channel0-route-hard-stop-review-v1",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "branch_disposition": branches,
        "options": options,
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 0,
        "new_observer_runs": 0,
        "intervention_authorized": False,
    }
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    review = build_review()
    Path(__file__).with_name("review.json").write_text(
        json.dumps(review, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(
        json.dumps(
            {
                key: review[key]
                for key in (
                    "source_fact_passed",
                    "source_fact_total",
                    "review_contract_passed",
                    "review_contract_total",
                    "branch_disposition",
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
