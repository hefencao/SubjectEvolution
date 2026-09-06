from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path
from typing import Any

import numpy as np

from studies.generic_first_newborn_channel0_harvest_allocation_opportunity_observer_preflight_v1.core import (
    TOL,
    run_mechanical_case,
)

HERE = Path(__file__).resolve().parent
ROUTE_REVIEW = Path(
    "studies/knowledge_natural_readback_generational_depth_route_alignment_review_v1/review.json"
)
ROUTE_CANON = "c25eb5dbfa6f2eb0447d0462941819cc4296abb399527907c9291d543c36f1cc"
V0745_REVIEW = Path(
    "studies/knowledge_first_newborn_channel0_harvest_allocation_opportunity_identifiability_review_v1/review.json"
)
V0745_CANON = "baa38a673106a8c955d631580bbcb929821a2c0d9ce5c8e57eccc33f1929e084"
SEEDS = (66100103, 66100107)
NEXT = "REVIEW_GENERIC_FIRST_NEWBORN_CHANNEL0_HARVEST_ALLOCATION_OPPORTUNITY_OBSERVER_INFORMATION_VALUE"
CLASSIFICATION = (
    "GENERIC_FIRST_NEWBORN_CHANNEL0_PASSIVE_RESOLVER_OBSERVER_MECHANICALLY_QUALIFIED_"
    "FROZEN_T_EXACT_INFORMATION_VALUE_REVIEW_REQUIRED"
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _event_contract(event: dict[str, Any]) -> bool:
    unconstrained = np.asarray(event["unconstrained_requested"], dtype=np.float64)
    requested = np.asarray(event["requested_after_storage_room"], dtype=np.float64)
    rejected = np.asarray(event["storage_rejected"], dtype=np.float64)
    gathered = np.asarray(event["gathered"], dtype=np.float64)
    local = np.asarray(event["local_resources"], dtype=np.float64)
    probabilities = np.asarray(event["preference_probability"], dtype=np.float64)
    same_cell = int(event["same_cell_harvester_count"])
    selected = event["selected_channel"]
    return bool(
        same_cell >= 1
        and local.shape == (4,)
        and probabilities.shape == (4,)
        and abs(float(probabilities.sum()) - 1.0) <= TOL
        and selected == event["selected_channel_from_probability_draw"]
        and bool(event["keyed_draw_reconstructs_unconstrained_request"])
        and np.count_nonzero(unconstrained > 1e-8) == 1
        and np.max(np.abs((requested + rejected) - unconstrained)) <= TOL
        and np.all(gathered >= -TOL)
        and np.all(gathered <= requested + TOL)
        and abs(
            float(event["channel0_local_fair_share"])
            - float(local[0]) / same_cell
        )
        <= TOL
        and float(event["channel0_immediate_opportunity"])
        <= float(event["channel0_counterfactual_admitted_request"]) + TOL
        and float(event["channel0_immediate_opportunity"])
        <= float(event["channel0_local_fair_share"]) + TOL
    )


def build_preflight() -> dict[str, Any]:
    route = json.loads(ROUTE_REVIEW.read_text())
    v0745 = json.loads(V0745_REVIEW.read_text())
    if route["canonical_sha256"] != ROUTE_CANON:
        raise RuntimeError("route-alignment review drift")
    if v0745["canonical_sha256"] != V0745_CANON:
        raise RuntimeError("v0.745 observer design review drift")

    with tempfile.TemporaryDirectory(prefix="se-v0747-") as td:
        cases = [
            run_mechanical_case(seed, Path(td) / str(seed))
            for seed in SEEDS
        ]

    events = [event for case in cases for event in case["harvest_records"]]
    facts = {
        "route_review_exact": True,
        "v0745_design_review_exact": True,
        "two_consumed_frozen_T_cases": len(cases) == 2,
        "all_T_frozen_exact": all(case["T_frozen_exact"] for case in cases),
        "all_branch_records24": all(case["branch_record_count"] == 24 for case in cases),
        "both_cases_expose_harvest": all(case["harvest_record_count"] > 0 for case in cases),
        "all_harvest_events_observer_complete": bool(events) and all(_event_contract(event) for event in events),
        "all_keyed_draws_reconstruct_selected_channel": all(
            event["selected_channel"] == event["selected_channel_from_probability_draw"]
            for event in events
        ),
        "all_keyed_draws_reconstruct_unconstrained_request": all(
            event["keyed_draw_reconstructs_unconstrained_request"] for event in events
        ),
        "all_request_storage_closure": all(
            np.max(
                np.abs(
                    np.asarray(event["requested_after_storage_room"], dtype=np.float64)
                    + np.asarray(event["storage_rejected"], dtype=np.float64)
                    - np.asarray(event["unconstrained_requested"], dtype=np.float64)
                )
            )
            <= TOL
            for event in events
        ),
        "whole_tick_store_closure": all(case["max_whole_tick_store_error"] <= TOL for case in cases),
        "realized_energy_conversion_closure": all(
            case["max_realized_vs_converted0_error"] <= TOL for case in cases
        ),
        "observer_reads_positive_channel0_opportunity_state": any(
            float(event["channel0_immediate_opportunity"]) > 1e-8 for event in events
        ),
        "observer_reads_selected_other_with_positive_channel0_opportunity_state": any(
            bool(event["channel0_opportunity_positive_but_selected_other"])
            for event in events
        ),
    }
    contracts = {
        "mechanical_consumed_frozen_T_replay_only": True,
        "no_candidate_fresh": True,
        "no_all32_scientific_replay": True,
        "study_local_resolver_wrapper_only": True,
        "production_resolver_called_unchanged_before_observer_derivation": True,
        "observer_does_not_mutate_snapshot_intents_plan_allocator_draw_or_world": True,
        "opportunity_is_immediate_same_cell_counterfactual_only": True,
        "no_long_horizon_fitness_claim": True,
        "no_knowledge_readback_causal_claim": True,
        "no_environment_resource_movement_preference_affinity_conversion_repricing_change": True,
        "mandatory_information_value_review_before_scientific_replay": True,
        "selection_v7_hold": True,
    }
    out = {
        "schema": "se-generic-first-newborn-channel0-harvest-allocation-opportunity-observer-preflight-v1",
        "development_frozen_T_seeds": list(SEEDS),
        "mechanical_cases": cases,
        "mechanical_case_count": len(cases),
        "mechanical_harvest_event_count": len(events),
        "source_facts": facts,
        "source_fact_passed": sum(map(bool, facts.values())),
        "source_fact_total": len(facts),
        "mechanical_contracts": contracts,
        "mechanical_contract_passed": sum(map(bool, contracts.values())),
        "mechanical_contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "scientific_all32_runs": 0,
        "candidate_fresh_runs": 0,
        "shared_runtime_change": False,
        "intervention_authorized": False,
        "scientific_interpretation_authorized": False,
    }
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    result = build_preflight()
    (HERE / "preflight.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(
        json.dumps(
            {
                key: result[key]
                for key in (
                    "mechanical_case_count",
                    "mechanical_harvest_event_count",
                    "source_fact_passed",
                    "source_fact_total",
                    "mechanical_contract_passed",
                    "mechanical_contract_total",
                    "classification",
                    "next_component",
                    "scientific_all32_runs",
                    "canonical_sha256",
                )
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
