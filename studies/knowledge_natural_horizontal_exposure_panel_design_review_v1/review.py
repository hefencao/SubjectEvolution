from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from se.experiments import catalytic_feedback_network_incubation_f1 as f1

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
NEXT = "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_NATURAL_IMMEDIATE_HORIZONTAL_EPISTEMIC_EXPOSURE_PANEL_PIPELINE"
CLASSIFICATION = (
    "FULL_F1_SEED_TRAJECTORY_LAYERED_HORIZONTAL_EXPOSURE_ESTIMAND_SELECTED_"
    "NONFRESH_PIPELINE_PREFLIGHT_NEXT"
)
SOURCE_COUNT = 32
PHASE_STEPS = 64 * 3
BREADTH_FLOOR = 8


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def load(path: str) -> dict[str, Any]:
    return json.loads((ROOT / path).read_text())


def evidence(evidence_ledger: dict[str, Any], evidence_id: str) -> dict[str, Any]:
    return next(x for x in evidence_ledger["evidence"] if x["id"] == evidence_id)


def build_review() -> dict[str, Any]:
    ev = load("state/evidence_ledger.json")
    v0755 = load("studies/knowledge_natural_immediate_horizontal_flow_observer_preflight_v1/preflight.json")
    v0757 = load("studies/knowledge_epistemic_address_profile_composition_preflight_v1/preflight.json")
    v0632 = evidence(ev, "EVID-SUBJECT-KNOWLEDGE-POST-86D-IMMEDIATE-PACKET-CAUSAL-PANEL-ASSESSMENT")
    v0648 = load("studies/knowledge_epistemic_readback_runtime_request_panel_preregistration_review_v1/review.json")

    p = f1.Parameters()
    source_facts = {
        "v0755_passive_funnel_observer_mechanically_qualified": v0755["mechanical_contract_passed"]
        == v0755["mechanical_contract_total"]
        == 19,
        "v0755_observer_exact_record_parity": bool(v0755["natural_development"]["exact_record_parity"]),
        "v0757_address_profile_composition_qualified": v0757["mechanical_contract_passed"]
        == v0757["mechanical_contract_total"]
        == 26,
        "v0757_shared_runtime_unchanged": v0757["shared_runtime_change"] is False,
        "v0757_later_readback_remains_out": v0757["mechanical_contracts"]["later_readback_disabled"] is True,
        "controlled_immediate_graph_penetration_robust": (
            v0632["findings"]["classification"] == "ROBUST"
            and v0632["findings"]["presence_support"] == 15
            and v0632["findings"]["token_support"] == 16
            and v0632["findings"]["token_content_support"] == 16
        ),
        "exact_f1_harness_is64_cycles_three_phases": p.cycles == 64
        and (p.response_ticks, p.contest_ticks, p.access_ticks) == (1, 1, 1),
        "exact_f1_phase_horizon_is192": p.cycles * 3 == PHASE_STEPS,
        "existing_source_breadth_precedent_is8_of32": (
            v0648["contracts"]["panel_shape"] == "two_panels_of_32_world_seeds"
            and v0648["contracts"]["source_availability_floor_per_32_seed_panel"] == 8
        ),
        "fresh_identity_not_selected_in_review": True,
    }

    candidates = {
        "first_positive_packet_or_coexposure_source": {
            "decision": "REJECT",
            "reason": "Selects the source from the outcome being estimated and destroys unconditional prevalence.",
        },
        "first_epistemic_address_newborn_source": {
            "decision": "REJECT",
            "reason": "Conditions away the natural address-supply margin and answers a conditional receiver question instead of whole-flow natural exposure.",
        },
        "full_exact_f1_seed_trajectory": {
            "decision": "SELECT",
            "reason": "Seed identity and fixed192-step horizon are outcome-independent; one source contains every sender/transport/receiver/address layer without post-selection.",
        },
    }

    layers = [
        {
            "id": "L0_ACTIVE",
            "source_measure": "source trajectory executed exact192 F1 phase steps",
            "event_measure": "active entity-ticks",
            "denominator": "all 32 frozen sources",
        },
        {
            "id": "L1_PENDING_TOKEN",
            "source_measure": "at least one current pending ThoughtToken emission",
            "event_measure": "pending-token emitting rows",
            "denominator": "all 32 frozen sources; event rate also reported per active entity-tick",
        },
        {
            "id": "L2_SIGNAL_TARGET",
            "source_measure": "at least one ordinary SIGNAL actor with a valid direct target",
            "event_measure": "valid-target SIGNAL actor-events presented to packet freeze",
            "denominator": "all 32 frozen sources; conditional event rate from L1/eligible SIGNAL context reported separately",
        },
        {
            "id": "L3_PACKET_FROZEN",
            "source_measure": "at least one epistemic packet sidecar frozen",
            "event_measure": "packet-present frozen sidecars",
            "denominator": "all 32 frozen sources; conditional rate per L2 event",
        },
        {
            "id": "L4_PHYSICAL_DELIVERY",
            "source_measure": "at least one physically delivered SignalEvent carrying an epistemic packet",
            "event_measure": "delivered packet sidecars after ordinary information loss/noise/delay",
            "denominator": "all 32 frozen sources; conditional rate per L3 frozen packet",
        },
        {
            "id": "L5_RECEIVER_COMMIT",
            "source_measure": "at least one receiver packet commit / immediate ingress",
            "event_measure": "committed packet admissions and ingress-present receiver rows",
            "denominator": "all 32 frozen sources; conditional rate per L4 delivered packet",
        },
        {
            "id": "L6_ADDRESS_SUPPLY",
            "source_measure": "at least one active entity-tick with a nonzero-gated epistemic input address",
            "event_measure": "active addressed entity-ticks, split presence vs token-address families",
            "denominator": "all 32 frozen sources; event rate per active entity-tick",
        },
        {
            "id": "L7_RECEIVER_COEXPOSURE",
            "source_measure": "at least one graph activation where immediate ingress is present on a receiver that has a nonzero-gated epistemic input address",
            "event_measure": "ingress-present + epistemic-address receiver entity-ticks, with stable receiver entity/subject identity",
            "denominator": "all 32 frozen sources; conditional alignment rate per L5 ingress event and contextual rate against L6 address supply both reported",
        },
    ]

    classification = {
        "BROAD": f"L7 source support >= {BREADTH_FLOOR}/{SOURCE_COUNT}",
        "SPARSE": f"L7 source support in 1..{BREADTH_FLOOR - 1}/{SOURCE_COUNT}",
        "ZERO": f"L7 source support = 0/{SOURCE_COUNT}",
        "INVALID": "frozen source/config/horizon/observer parity or layer-accounting identity fails",
        "bottleneck_attribution": {
            "SENDER_LIMITED": f"L3 packet-frozen source support < {BREADTH_FLOOR}/{SOURCE_COUNT}",
            "TRANSPORT_OR_ADMISSION_LIMITED": f"L3 >= {BREADTH_FLOOR}/{SOURCE_COUNT} but L5 receiver-commit support < {BREADTH_FLOOR}/{SOURCE_COUNT}",
            "ADDRESS_SUPPLY_LIMITED": f"L5 >= {BREADTH_FLOOR}/{SOURCE_COUNT} but L6 address-supply support < {BREADTH_FLOOR}/{SOURCE_COUNT}",
            "RECIPIENT_ALIGNMENT_LIMITED": f"L5 and L6 each >= {BREADTH_FLOOR}/{SOURCE_COUNT} but L7 < {BREADTH_FLOOR}/{SOURCE_COUNT}",
            "NO_BREADTH_BOTTLENECK": f"L3,L5,L6,L7 each >= {BREADTH_FLOOR}/{SOURCE_COUNT}",
        },
        "note": "Breadth floor is a source-health interpretation threshold, not a run-validity minimum and never triggers seed replacement or horizon extension.",
    }

    apparatus_requirements = {
        "exact_f1_run_arm_intact_harness": True,
        "full_192_phase_steps_no_early_positive_stop": True,
        "knowledge_on_standing_profile_from_v0757": True,
        "knowledge_on_ecological_profile_from_v0757": True,
        "packet_information_physics_exact_v0757": True,
        "later_readback_disabled": True,
        "study_local_observer_only": True,
        "observer_calls_each_production_owner_once": True,
        "record_stable_sender_receiver_entity_subject_ids": True,
        "record_per_tick_layer_counts_not_only_totals": True,
        "record_presence_vs_token_address_family": True,
        "record_global_address_supply_separately_from_receiver_alignment": True,
        "baseline_vs_observed_exact_record_parity_on_nonfresh_development_seed": True,
        "source_absent_or_zero_layer_is_valid_not_rescued": True,
        "no_fresh_identity_in_pipeline_preflight": True,
    }

    no_rescue = [
        "no seed replacement after any layer outcome",
        "no source-pool extension after any layer outcome",
        "no run-until-positive",
        "no horizon extension beyond exact192 phase steps",
        "no mutation-rate change",
        "no preplanted epistemic address",
        "no forced SIGNAL or receiver target",
        "no later readback",
        "no utility/fitness/Selection/V7 gate",
    ]

    contracts = {
        "one_seed_trajectory_is_one_independent_source": True,
        "source_count_fixed32": SOURCE_COUNT == 32,
        "horizon_fixed192_before_outcome": PHASE_STEPS == 192,
        "all32_is_primary_unconditional_denominator": True,
        "conditional_layer_rates_never_replace_all32_source_rates": True,
        "zero_at_any_layer_remains_observable_result": True,
        "global_address_supply_separate_from_receiver_coexposure": True,
        "coexposure_requires_same_graph_activation_receiver_identity": True,
        "presence_token_address_families_reported_separately": True,
        "classification_has_zero_sparse_broad_without_validity_floor": True,
        "breadth_floor_does_not_trigger_rescue": True,
        "fresh_identity_selection_deferred_until_pipeline_preflight": True,
        "simulation_runs_zero": True,
        "fresh_scientific_runs_zero": True,
        "shared_runtime_change_false": True,
        "utility_selection_v7_hold": True,
    }

    out = {
        "schema": "se-knowledge-natural-horizontal-exposure-panel-design-review-v1",
        "source_facts": source_facts,
        "source_fact_passed": sum(map(bool, source_facts.values())),
        "source_fact_total": len(source_facts),
        "candidate_designs": candidates,
        "selected_source_unit": "FULL_EXACT_F1_SEED_TRAJECTORY",
        "source_count": SOURCE_COUNT,
        "phase_steps_per_source": PHASE_STEPS,
        "maximum_world_step_budget": SOURCE_COUNT * PHASE_STEPS,
        "breadth_floor": BREADTH_FLOOR,
        "layer_contract": layers,
        "classification_contract": classification,
        "apparatus_requirements": apparatus_requirements,
        "no_rescue": no_rescue,
        "contracts": contracts,
        "contract_passed": sum(map(bool, contracts.values())),
        "contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "fresh_identity_selected": False,
        "fresh_execution_authorized": False,
        "simulation_runs": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "new_mechanism_admitted": False,
        "selection_v7_authorized": False,
    }
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    result = build_review()
    (HERE / "review.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(
        json.dumps(
            {
                "source_facts": f"{result['source_fact_passed']}/{result['source_fact_total']}",
                "contracts": f"{result['contract_passed']}/{result['contract_total']}",
                "selected_source_unit": result["selected_source_unit"],
                "source_count": result["source_count"],
                "phase_steps_per_source": result["phase_steps_per_source"],
                "maximum_world_step_budget": result["maximum_world_step_budget"],
                "classification": result["classification"],
                "next_component": result["next_component"],
                "canonical_sha256": result["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
