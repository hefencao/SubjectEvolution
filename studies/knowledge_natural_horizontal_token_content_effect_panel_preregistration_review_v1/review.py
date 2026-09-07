from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
NEXT = "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_CONTENT_EFFECT_PANEL_PIPELINE"
CLASSIFICATION = (
    "FRESH32_EXACT192_NATURAL_TOKEN_CONTENT_EFFECT_PANEL_CONTRACT_SELECTED_"
    "PIPELINE_PREFLIGHT_NEXT"
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def load(path: str) -> dict[str, Any]:
    return json.loads((ROOT / path).read_text())


def evidence(evidence_id: str) -> dict[str, Any]:
    rows = load("state/evidence_ledger.json")["evidence"]
    found = [row for row in rows if row["id"] == evidence_id]
    if len(found) != 1:
        raise RuntimeError(f"expected one evidence row for {evidence_id}")
    return found[0]


def build_review() -> dict[str, Any]:
    exposure = evidence(
        "EVID-SUBJECT-KNOWLEDGE-NATURAL-HORIZONTAL-EXPOSURE-PANEL-ASSESSMENT"
    )["findings"]
    replay = evidence(
        "EVID-SUBJECT-KNOWLEDGE-NATURAL-HORIZONTAL-EFFECT-TRACE-REPLAY-PREFLIGHT"
    )["findings"]
    token_review = evidence(
        "EVID-SUBJECT-KNOWLEDGE-NATURAL-HORIZONTAL-TOKEN-CONTENT-EFFECT-ESTIMAND-REVIEW"
    )["findings"]
    token_preflight = load(
        "studies/knowledge_natural_horizontal_token_content_effect_replay_preflight_v1/preflight.json"
    )
    old_target = load(
        "studies/knowledge_natural_horizontal_exposure_panel_v1/target.json"
    )

    source_facts = {
        "previous_fresh_panel_used32_independent_world_seeds": exposure["source_count"] == 32,
        "previous_fresh_panel_exact192_horizon_was_sufficient_for_token_exposure": (
            exposure["token_coexposure_source_support"] == 23
            and exposure["token_coexposure_events"] == 37
        ),
        "previous_breadth_floor_was8_of32": exposure["breadth_floor"] == 8,
        "natural_union_exposure_remains_broad": exposure["l7_source_support"] == 30,
        "token_address_supply_was32_of32": exposure["token_address_source_support"] == 32,
        "v0764_natural_capture_replay_mechanics_are_exact": (
            replay["mechanical_contract_passed"] == replay["mechanical_contract_total"] == 26
            and replay["baseline_observed_exact"] is True
            and replay["actual_state_chain_exact"] is True
        ),
        "v0765_selected_token_content_not_all_ingress": (
            token_review["selected_estimand"] == "NATURAL_TOKEN_CONTENT_ONLY_CAUSAL_PENETRATION"
            and token_review["union_all_ingress_primary_deferred"] is True
        ),
        "v0766_presence_preserving_replay_is_exact": (
            token_preflight["contract_passed"] == token_preflight["contract_total"] == 25
            and token_preflight["counterfactual_contract"]["live_presence"] == 1.0
            and token_preflight["counterfactual_contract"]["token_cut_presence"] == 1.0
        ),
        "v0766_does_not_qualify_natural_effect": token_preflight[
            "natural_token_content_effect_qualified"
        ] is False,
        "consumed760_family_is_not_reusable": exposure["fresh_scientific_reruns"] == 0,
        "old_target_had_exact6144_world_step_budget": (
            int(old_target["source_count"]) == 32
            and int(old_target["phase_steps_per_source"]) == 192
            and int(old_target["maximum_total_world_steps"]) == 6144
        ),
        "old_target_allowed16_workers": 16 in old_target["runner_contract"]["max_workers_allowed"],
    }

    design = {
        "independent_unit": (
            "one complete fresh exact192 F1 world-seed trajectory; multiple token events inside one seed are correlated observations, not independent samples"
        ),
        "future_source_count": 32,
        "phase_steps_per_source": 192,
        "maximum_world_step_budget": 6144,
        "max_workers": 16,
        "natural_token_source_event": (
            "before effect readout: immediate epistemic ingress present and same active receiver has >=1 expressed nonzero-gated token-coordinate input address on ports87..110"
        ),
        "source_admission_does_not_require_nonzero_content": True,
        "content_active_diagnostic": (
            "event has >=1 directly addressed token coordinate whose actual content value is nonzero; diagnostic only, never source admission"
        ),
        "followup_event": (
            "same stable receiver entity immediate next world activation inside the frozen192-step horizon"
        ),
        "right_censoring": (
            "token source without an immediate-next-world activation is right-censored for effect, not negative; no replacement or horizon extension"
        ),
        "primary_event_effect": (
            "presence-preserving token-content cut produces exact nonzero next-world node-state delta after excluding all nodes directly addressed to token ports87..110"
        ),
        "seed_source_support": "seed has >=1 natural token source event",
        "seed_evaluable_support": "seed has >=1 natural token source event with an uncensored immediate-next-world followup",
        "seed_effect_support": "seed has >=1 evaluable token source event with positive primary_event_effect",
        "per_seed_intensity_support": (
            "for each evaluable seed, positive primary events / evaluable token-source events; summarize across seeds without treating events as independent"
        ),
        "support_only": (
            "same-world non-direct delta, Action-potential delta, direct token contribution, content-active status and all-ingress replay from the same LIVE record"
        ),
        "all_ingress_support_interpretation": (
            "diagnostic only; token-cut versus all-ingress-cut difference is not assumed additive and cannot replace the token-content primary"
        ),
    }

    classification = {
        "preexisting_floor": 8,
        "denominator": 32,
        "gate_source_regression": (
            "if seed_source_support <8/32, classify TOKEN_SOURCE_BREADTH_REGRESSION and withhold token-content effect breadth interpretation"
        ),
        "gate_followup_opportunity": (
            "if seed_evaluable_support <8/32, classify TOKEN_EFFECT_FOLLOWUP_OPPORTUNITY_INSUFFICIENT and withhold token-content effect breadth interpretation"
        ),
        "effect_zero": "seed_effect_support == 0/32",
        "effect_sparse": "1 <= seed_effect_support < 8/32",
        "effect_broad": "seed_effect_support >= 8/32",
        "why_reuse8": (
            "8/32 is the already-frozen natural exposure breadth floor from v0.760/v0.762; reuse avoids a result-driven new threshold"
        ),
        "conditional_metrics_are_support": (
            "source-conditional/evaluable-conditional positive rates and event totals are reported, but do not replace the all32 independent-seed breadth classification"
        ),
    }

    execution_contract = {
        "fresh_identity_selection_in_this_review": False,
        "runner_preflight_before_target_freeze": True,
        "raw_and_assessment_separate": True,
        "process_isolated_sources": True,
        "external_result_root": True,
        "single_authorized_raw_invocation_after_canonical_preregistration": True,
        "source_replacement": False,
        "horizon_extension": False,
        "packet_or_address_rate_tuning": False,
        "effect_positive_source_selection": False,
        "consumed760_rerun": False,
        "shared_runtime_change": False,
    }

    contracts = {
        "fresh_identity_not_selected_in_review": True,
        "independent_unit_is_world_seed_not_event": True,
        "fixed32_source_count_selected": True,
        "exact192_horizon_selected": True,
        "6144_world_step_budget_selected": True,
        "16_worker_ceiling_selected": True,
        "token_source_defined_before_effect": True,
        "presence_only_sources_excluded_from_token_primary": True,
        "nonzero_content_not_used_for_source_admission": True,
        "content_active_is_diagnostic_only": True,
        "right_censoring_separate_from_negative": True,
        "same_stable_entity_immediate_next_world_followup": True,
        "direct_token_nodes_excluded_from_primary": True,
        "packet_presence_preserved_in_primary_cut": True,
        "new_followup_ingress_not_cut": True,
        "action_potential_is_support_not_primary": True,
        "all_ingress_replay_is_support_not_primary": True,
        "all32_seed_breadth_is_primary_aggregation": True,
        "source_regression_gate_precedes_effect_classification": True,
        "followup_opportunity_gate_precedes_effect_classification": True,
        "zero_sparse_broad_bins_frozen_before_fresh": True,
        "breadth_floor_reuses_preexisting8_of32": True,
        "event_multiplicity_not_treated_as_independent_n": True,
        "runner_pipeline_preflight_before_fresh_target": True,
        "raw_assessment_separation_required": True,
        "no_replacement_extension_or_rate_rescue": True,
        "consumed760_reruns_zero": True,
        "simulation_runs_zero": True,
        "fresh_scientific_runs_zero": True,
        "shared_runtime_change_false": True,
        "utility_fitness_selection_v7_hold": True,
    }

    out: dict[str, Any] = {
        "schema": "se-knowledge-natural-horizontal-token-content-effect-panel-preregistration-review-v1",
        "source_facts": source_facts,
        "source_fact_passed": sum(map(bool, source_facts.values())),
        "source_fact_total": len(source_facts),
        "design": design,
        "classification_contract": classification,
        "execution_contract": execution_contract,
        "contracts": contracts,
        "contract_passed": sum(map(bool, contracts.values())),
        "contract_total": len(contracts),
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 0,
        "fresh_scientific_runs": 0,
        "consumed_760_reruns": 0,
        "fresh_identity_selected": False,
        "shared_runtime_change": False,
        "natural_token_content_effect_qualified": False,
        "utility_qualified": False,
        "fitness_effect_qualified": False,
        "selection_v7_authorized": False,
    }
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    value = build_review()
    (HERE / "review.json").write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(
        json.dumps(
            {
                "source_facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['contract_passed']}/{value['contract_total']}",
                "classification_contract": value["classification_contract"],
                "next_component": value["next_component"],
                "canonical_sha256": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
