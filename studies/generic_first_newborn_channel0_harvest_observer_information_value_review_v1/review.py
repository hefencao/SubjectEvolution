from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PREFLIGHT = Path(
    "studies/generic_first_newborn_channel0_harvest_allocation_opportunity_observer_preflight_v1/preflight.json"
)
PREFLIGHT_CANON = "036e637f2ee2eb5455fe0f08d4607e9281bbb57780ad0152c2962247b12cda3c"
ROUTE = Path(
    "studies/knowledge_natural_readback_generational_depth_route_alignment_review_v1/review.json"
)
ROUTE_CANON = "c25eb5dbfa6f2eb0447d0462941819cc4296abb399527907c9291d543c36f1cc"
ASSESS = Path(
    "studies/knowledge_first_newborn_post_conversion_resource_replenishment_panel_v1_assessment/assessment.json"
)
ASSESS_CANON = "4a85f425470fef21253fdc7106b4457fb6ff334cfb5f1450a0c53391c687b54f"
SOURCE_TARGET = Path(
    "studies/knowledge_first_newborn_post_conversion_resource_replenishment_panel_v1/target.json"
)
SOURCE_TARGET_CANON = "e11b4ce9e2bef64c1df3d5aea889df19ed4c5268622236952303ba9a1b6e4d22"
NEXT = "PREFLIGHT_GENERIC_FIRST_NEWBORN_CHANNEL0_HARVEST_ALLOCATION_OPPORTUNITY_OBSERVER_PANEL"
CLASSIFICATION = (
    "ONE_BOUNDED_ALL32_FROZEN_T_PASSIVE_REPLAY_HIGH_INFORMATION_VALUE_"
    "NO_FRESH_NO_INTERVENTION_POST_ASSESSMENT_ROUTE_STOP_REQUIRED"
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def build_review() -> dict[str, Any]:
    preflight = json.loads(PREFLIGHT.read_text())
    route = json.loads(ROUTE.read_text())
    assessment = json.loads(ASSESS.read_text())
    target = json.loads(SOURCE_TARGET.read_text())

    facts = {
        "route_review_exact": route["canonical_sha256"] == ROUTE_CANON,
        "mechanical_preflight_exact": preflight["canonical_sha256"] == PREFLIGHT_CANON,
        "replenishment_assessment_exact": assessment["canonical_sha256"] == ASSESS_CANON,
        "existing_source_target_exact": target["canonical_sha256"] == SOURCE_TARGET_CANON,
        "existing_target_is_outcome_independent_all32": target["source_count"] == 32
        and "all32 outcome-independent" in target["cohort_contract"]["cohort"],
        "harvest_action_and_resolver_already_pass": assessment["all32"]["source_any_harvest"] == 32
        and assessment["all32"]["harvest_selected_total"]
        == assessment["all32"]["harvest_success_total"]
        == 122,
        "channel0_composition_is_materially_unresolved": assessment["harvest_event_composition"]["channel0_positive_events"] == 36
        and assessment["harvest_event_composition"]["other_channels_only_events"] == 86,
        "observer_is_mechanically_qualified": preflight["source_fact_passed"]
        == preflight["source_fact_total"]
        and preflight["mechanical_contract_passed"]
        == preflight["mechanical_contract_total"],
        "observer_all32_distribution_still_unread": preflight["scientific_all32_runs"] == 0,
        "no_new_fresh_needed": True,
    }

    decision_branches = {
        "A_current_cell_opportunity_sparse": {
            "readout": "other-channel HARVEST events frequently have channel0_immediate_opportunity<=1e-8 or very small fair-share",
            "next_review": "SOURCE_REVIEW_GENERIC_FIRST_NEWBORN_RESOURCE_SPATIAL_OPPORTUNITY_AND_AGGREGATE_MOVEMENT_ARCHITECTURE",
            "not_authorized": "do not increase channel0 density or sensing radius from the result",
        },
        "B_opportunity_present_contextual_probability_low": {
            "readout": "channel0 opportunity is present but effective p0 remains low relative to its inherited-affinity baseline / available energy-bearing opportunity",
            "next_review": "SOURCE_REVIEW_GENERIC_FIRST_NEWBORN_CONTEXTUAL_HARVEST_PREFERENCE_ARCHITECTURE",
            "not_authorized": "do not reweight preference or inject energy reward from the result",
        },
        "C_probability_supports_channel0_realized_sampling_matches": {
            "readout": "opportunity and p0 are present and realized channel0 selections track the sum of per-event p0; exclusive stochastic allocation is behaving as specified",
            "next_review": "MECHANISM_ADMISSION_REVIEW_GENERIC_FIRST_NEWBORN_EXCLUSIVE_HARVEST_ALLOCATION_VS_BODY_ENERGY_REQUIREMENT",
            "not_authorized": "do not replace stochastic exclusive allocation directly",
        },
        "D_storage_room_binds": {
            "readout": "counterfactual channel0 request is materially clipped by raw_harvest_storage_room0",
            "next_review": "SOURCE_REVIEW_GENERIC_FIRST_NEWBORN_CHANNEL0_STORAGE_ROOM_AND_ASSIMILATION_CAPACITY_ARCHITECTURE",
            "not_authorized": "do not increase capacity or affinity directly",
        },
    }

    options = {
        "A_run_one_all32_passive_replay": {
            "decision": "SELECT",
            "why": "low incremental cost, no fresh, exact existing cohort, and the readout maps the unresolved86 events into mutually different source/mechanism reviews rather than merely adding precision",
        },
        "B_pause_generic_lifecycle_now_return_to_unified_cognition": {
            "decision": "DEFER_UNTIL_ONE_REPLAY_ASSESSMENT",
            "why": "route drift is already corrected, but the generic0/64 descendant bottleneck is project-wide and one already-qualified replay can close a material owner-localization confound without opening intervention",
        },
        "C_enter_generic_mechanism_admission_now": {
            "decision": "REJECT_PREMATURE_OWNER_NOT_LOCALIZED",
            "why": "environment/movement opportunity, contextual preference, exclusive sampling and storage remain observationally mixed at population level",
        },
        "D_continue_attribution_after_replay_automatically": {
            "decision": "REJECT_HARD_STOP_AFTER_ASSESSMENT",
            "why": "the route review exists specifically to prevent an unbounded physiology/resource funnel",
        },
    }

    prereg = {
        "cohort": "reuse exact existing outcome-independent32 frozen-T source identities; no replacement, extension or new fresh",
        "arm": "T_ONLY_CONVERSION_CAP_REMOVAL exact frozen reconstruction with passive resolver observer",
        "primary_event_denominator": "all real source HARVEST events in the same24-step frozen T follow-up; retain all32 source reporting",
        "primary_readouts": [
            "channel0_immediate_opportunity positive/zero and distribution",
            "same-cell channel0 fair-share distribution",
            "effective channel0 preference probability p0",
            "inherited-affinity baseline channel0 probability and contextual p0 delta",
            "sum(p0) expected channel0 selections vs realized selected_channel0",
            "selected-other events with positive channel0 opportunity",
            "channel0 counterfactual request clipped by storage room",
            "actual gathered channel0 positive",
        ],
        "group_reporting": [
            "all32",
            "P1/P2",
            "gross-insufficient25 support",
            "gross-sufficient5 support",
        ],
        "interpretation_boundary": "descriptive/attribution readout only; no environment, movement, preference, affinity, conversion, pricing, Knowledge, Selection or V7 intervention",
        "post_assessment_hard_stop": "assessment may choose only one source/mechanism review branch or pause generic lifecycle; no automatic deeper observer panel",
    }

    contracts = {
        "zero_simulation_information_value_review": True,
        "existing32_identity_only": True,
        "no_new_fresh": True,
        "no_seed_replacement": True,
        "no_horizon_extension": True,
        "no_environment_or_policy_intervention": True,
        "scientific_replay_not_yet_run": True,
        "mechanism_admission_not_yet_authorized": True,
        "knowledge_readback_not_reopened_by_this_replay": True,
        "post_assessment_hard_stop_required": True,
        "selection_v7_hold": True,
    }

    out = {
        "schema": "se-generic-first-newborn-channel0-harvest-observer-information-value-review-v1",
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "decision_branches": decision_branches,
        "options": options,
        "selected_replay_contract": prereg,
        "review_contracts": contracts,
        "review_contract_passed": sum(map(bool, contracts.values())),
        "review_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 0,
        "scientific_replay_runs": 0,
        "candidate_fresh_runs": 0,
        "shared_runtime_change": False,
        "intervention_authorized": False,
    }
    out["canonical_sha256"] = canon(out)
    return out


if __name__ == "__main__":
    result = build_review()
    Path(__file__).with_name("review.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    )
    print(
        json.dumps(
            {k: result[k] for k in (
                "source_fact_passed", "source_fact_total",
                "review_contract_passed", "review_contract_total",
                "classification", "next_component", "canonical_sha256",
            )},
            ensure_ascii=False,
            indent=2,
        )
    )
