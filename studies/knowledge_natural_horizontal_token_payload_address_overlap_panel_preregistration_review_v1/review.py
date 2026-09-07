from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1 import (
    contract as pipeline_contract,
)

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
OUT = HERE / "review.json"

V0774 = PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_overlap_information_value_review_v1/review.json"
V0775 = PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1/preflight.json"
V0762 = PROJECT / "studies/knowledge_natural_horizontal_exposure_panel_v1/assessment.json"
V0771 = PROJECT / "studies/knowledge_natural_horizontal_token_content_effect_panel_v1/assessment.json"
V0773 = PROJECT / "studies/knowledge_natural_horizontal_token_payload_address_overlap_observer_preflight_v1/preflight.json"

EXPECTED = {
    "v0774": "49f334dbf323f6c2fdb34666bcbbe1febcbc2566027114f9e5f8938961f29d49",
    "v0775": "00e45b3458efb14d75fafafad099e643876e8b57cbb97ed73cf947715a40939b",
    "v0762": "9a1f8b5094e12b2765318f4b8171bd127adf396372d5ecbf042e3d8b38e8bc41",
    "v0771": "2496def9c12a319d84b6501e0b547efb6e6bc4d4fbd5972371dfb988597eabca",
    "v0773": "4fd7d465b0b03c3171306601ae317269777799ac6dc12780fe2e3c5a67a62ef7",
}

SCHEMA = "se-knowledge-natural-horizontal-token-payload-address-overlap-panel-preregistration-review-v1"
NEXT = "REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_PAYLOAD_ADDRESS_OVERLAP_TARGET_FREEZE"
CLASSIFICATION = (
    "FRESH32_EXACT192_JOINT_TOKEN_PAYLOAD_ADDRESS_OVERLAP_PREREGISTRATION_CONTRACT_"
    "FROZEN_TARGET_FREEZE_REVIEW_NEXT"
)


def canon(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def _canonical_exact(record: dict[str, Any], expected: str) -> bool:
    return record.get("canonical_sha256") == expected


def build_review() -> dict[str, Any]:
    v774 = _load(V0774)
    v775 = _load(V0775)
    v762 = _load(V0762)
    v771 = _load(V0771)
    v773 = _load(V0773)

    source_facts = {
        "v0774_exact": _canonical_exact(v774, EXPECTED["v0774"]),
        "v0775_exact": _canonical_exact(v775, EXPECTED["v0775"]),
        "v0762_exact": _canonical_exact(v762, EXPECTED["v0762"]),
        "v0771_exact": _canonical_exact(v771, EXPECTED["v0771"]),
        "v0773_exact": _canonical_exact(v773, EXPECTED["v0773"]),
        "prior_fresh760_token_source_23_of32": v762["family_support"]["L7_token_coexposure"] == 23,
        "prior_fresh76900_token_source_24_of32": v771["source_gate"]["support"] == 24
        and v771["source_gate"]["denominator"] == 32,
        "fresh76900_addressed_content_zero": v771["diagnostics"]["content_active_seed_count"] == 0
        and v771["diagnostics"]["content_active_event_count"] == 0,
        "v0773_quantization_loss_observed": v773["natural_summary"][
            "quantization_lost_nonzero_coordinate_count"
        ]
        == 10
        and v773["natural_summary"]["sender_nonzero_but_frozen_fully_zero_packet_count"] == 5,
        "v0774_information_value_positive": v774["architecture_options"]["H_fresh32_joint_overlap"].startswith("SELECT_"),
        "v0775_actual_pipeline30_of30": v775["contract_passed"] == v775["contract_total"] == 30,
        "v0775_historical_source_absence_valid": v775["development_worker"]["ingress_event_count"] == 9
        and v775["development_worker"]["token_address_source_event_count"] == 0,
        "v0775_actual_worker_process_isolated": v775["development_worker"]["distinct_python_worker_verified"] is True,
        "v0775_raw_has_no_classification": v775["contracts"]["raw_runner_performs_no_zero_sparse_broad"] is True
        and v775["contracts"]["raw_runner_performs_no_scientific_assessment"] is True,
        "pipeline_contract32_exact192": pipeline_contract.FUTURE_FORMAL_SOURCE_COUNT == 32
        and pipeline_contract.PHASE_STEPS_PER_SOURCE == 192,
        "pipeline_breadth_floor8": pipeline_contract.BREADTH_FLOOR == 8,
        "pipeline_workers16_allowed": 16 in pipeline_contract.MAX_WORKERS_ALLOWED,
        "fresh_identity_still_unselected": v774["sample_size_review"]["planning_only_not_preregistration"] is True
        and v775["fresh_identity_selected"] is False,
        "consumed_prior_families_not_rerun": v775["contracts"]["fresh760_and_fresh76900_reruns_zero"] is True,
        "shared_runtime_still_unchanged": v775["shared_runtime_change"] is False,
    }

    stage_contract = {
        "S0_token_address_source": "seed has >=1 natural receiver ingress event whose receiver has >=1 expressed nonzero-gated token-coordinate address on ports87..110",
        "S1_sender_float_nonzero": "within S0 source events, >=1 same physical packet has any nonzero sender float ThoughtToken coordinate",
        "S2_sender_float_address_overlap": "within S0 source events, >=1 same physical packet has sender-float nonzero support intersecting receiver token-address support",
        "S3_quantized_payload_address_overlap": "within S0 source events, >=1 same physical packet retains quantized nonzero support intersecting receiver token-address support",
        "parallel_quantized_payload_nonzero": "within S0 source events, >=1 same physical packet has any quantized nonzero payload coordinate, regardless of receiver address",
        "nonexclusive_quantization_erasure": "within S0 source events, >=1 sender/address-overlap coordinate is absent after quantization; may coexist with S3 when another addressed coordinate survives",
    }

    exclusive_deepest_stage = {
        "NO_TOKEN_ADDRESS_SOURCE": "S0=false",
        "TOKEN_ADDRESS_SOURCE_SENDER_FLOAT_ZERO": "S0=true and S1=false",
        "SENDER_FLOAT_NONZERO_ADDRESS_DISJOINT": "S1=true and S2=false",
        "SENDER_ADDRESS_OVERLAP_ALL_ERASED_BEFORE_QUANTIZED_OVERLAP": "S2=true and S3=false",
        "QUANTIZED_PAYLOAD_ADDRESS_OVERLAP_PRESENT": "S3=true",
    }

    contracts = {
        "independent_unit_is_full_world_seed": True,
        "all32_unconditional_denominator": True,
        "source_count_exact32": pipeline_contract.FUTURE_FORMAL_SOURCE_COUNT == 32,
        "horizon_exact192": pipeline_contract.PHASE_STEPS_PER_SOURCE == 192,
        "maximum_world_steps_exact6144": pipeline_contract.FUTURE_FORMAL_SOURCE_COUNT
        * pipeline_contract.PHASE_STEPS_PER_SOURCE
        == 6144,
        "max_workers16": 16 in pipeline_contract.MAX_WORKERS_ALLOWED,
        "source_gate_is_token_address_only": True,
        "source_gate_does_not_require_sender_nonzero": True,
        "source_gate_does_not_require_overlap_or_effect": True,
        "source_gate_threshold_reuses8_of32": pipeline_contract.BREADTH_FLOOR == 8,
        "source_gate_failure_withholds_primary_breadth": True,
        "primary_is_seed_quantized_payload_address_overlap": True,
        "primary_uses_all32_denominator_after_source_gate": True,
        "primary_zero_is0_of32": True,
        "primary_sparse_is1_to7_of32": True,
        "primary_broad_is8plus_of32": True,
        "event_multiplicity_not_independent_n": True,
        "stage_chain_s3_implies_s2_implies_s1_implies_s0": True,
        "quantized_payload_nonzero_is_parallel_diagnostic": True,
        "quantization_erasure_is_nonexclusive_with_s3": True,
        "exclusive_deepest_stage_is_exhaustive": len(exclusive_deepest_stage) == 5,
        "raw_runner_facts_only": True,
        "independent_assessor_owns_gate_and_classification": True,
        "freshness_audit_precedes_target_freeze": True,
        "freshness_audit_must_exclude_consumed760_and76900": True,
        "freshness_audit_must_scan_current_other_worktree_external_results_git_history_and_filenames": True,
        "future_target_freezes_repo_relative_source_sha": True,
        "future_result_and_log_roots_absent_at_freeze": True,
        "no_seed_replacement": True,
        "no_source_pool_or_horizon_extension": True,
        "no_run_until_positive": True,
        "no_forced_signal_receiver_token_or_address": True,
        "no_quantization_trace_address_packet_rate_rescue": True,
        "zero_or_sparse_routes_to_source_first_attribution_not_intervention": True,
        "broad_routes_to_effect_information_value_review_not_utility": True,
        "fresh_identity_not_selected_in_review": True,
        "simulation_runs_zero": True,
        "fresh_scientific_runs_zero": True,
        "shared_runtime_change_false": True,
        "utility_semantics_fitness_selection_v7_hold": True,
    }

    assessment_order = [
        "verify target/source/raw/seed canonical identities and all32 exact192 completion",
        "compute S0 token-address source seed support over all32",
        "if S0 <8/32 classify TOKEN_ADDRESS_SOURCE_BREADTH_REGRESSION and withhold primary overlap breadth",
        "otherwise compute S1/S2/S3 and parallel quantized-payload/quantization-erasure seed supports",
        "classify primary S3 breadth on all32: ZERO=0, SPARSE=1..7, BROAD>=8",
        "assign each seed exactly one exclusive deepest-stage category while separately retaining nonexclusive quantization-erasure diagnostics",
        "report Wilson95 seed-level uncertainty; event counts remain intensity diagnostics only",
        "route ZERO/SPARSE to source-first stage attribution review and BROAD to token-content effect information-value review",
    ]

    out: dict[str, Any] = {
        "schema": SCHEMA,
        "parent_canonical_sha256": {
            "v0774_information_value": EXPECTED["v0774"],
            "v0775_pipeline": EXPECTED["v0775"],
            "v0762_fresh760_exposure": EXPECTED["v0762"],
            "v0771_fresh76900_effect": EXPECTED["v0771"],
            "v0773_overlap_observer": EXPECTED["v0773"],
        },
        "source_facts": source_facts,
        "source_fact_passed": sum(map(bool, source_facts.values())),
        "source_fact_total": len(source_facts),
        "future_design": {
            "source_count": 32,
            "phase_steps_per_source": 192,
            "maximum_world_steps": 6144,
            "max_workers": 16,
            "independent_unit": "FULL_EXACT_F1_WORLD_SEED_TRAJECTORY",
            "breadth_floor": 8,
            "fresh_identity_selected": False,
        },
        "stage_contract": stage_contract,
        "exclusive_deepest_stage": exclusive_deepest_stage,
        "source_gate": {
            "metric": "token_address_source_seed_count",
            "denominator": 32,
            "threshold": 8,
            "failure_classification": "TOKEN_ADDRESS_SOURCE_BREADTH_REGRESSION",
            "failure_withholds_primary_breadth": True,
        },
        "primary_breadth": {
            "metric": "quantized_payload_address_overlap_seed_count",
            "denominator": 32,
            "classification_after_source_gate": {
                "ZERO": "0/32",
                "SPARSE": "1..7/32",
                "BROAD": ">=8/32",
            },
        },
        "assessment_order": assessment_order,
        "contracts": contracts,
        "contract_passed": sum(map(bool, contracts.values())),
        "contract_total": len(contracts),
        "freshness_contract": {
            "selection_deferred_to_target_freeze_review": True,
            "exclude_consumed_families": ["760xxx", "76900xxx"],
            "historical_development_seed_not_candidate": 755001,
            "required_scan_surfaces": [
                "current canonical worktree",
                "other persistent worktrees",
                "external result/log roots",
                "Git history",
                "filenames",
            ],
            "candidate_outcome_reads_before_freeze": 0,
        },
        "outcome_routing": {
            "SOURCE_GATE_FAIL": "SOURCE_FIRST_TOKEN_ADDRESS_SUPPLY_REGRESSION_REVIEW",
            "ZERO_OR_SPARSE": "SOURCE_FIRST_SENDER_SUPPORT_COORDINATE_OVERLAP_QUANTIZATION_ATTRIBUTION_REVIEW",
            "BROAD": "REVIEW_NATURAL_TOKEN_CONTENT_CAUSAL_EFFECT_INFORMATION_VALUE",
        },
        "classification": CLASSIFICATION,
        "next_component": NEXT,
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_identity_selected": False,
        "fresh_scientific_runs": 0,
        "consumed_760_reruns": 0,
        "consumed_76900_reruns": 0,
        "shared_runtime_change": False,
        "new_mechanism_admitted": False,
        "utility_qualified": False,
        "semantic_correctness_qualified": False,
        "fitness_effect_qualified": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    out["canonical_sha256"] = canon(out)
    return out


def main() -> None:
    value = build_review()
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(
        json.dumps(
            {
                "source_facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
                "contracts": f"{value['contract_passed']}/{value['contract_total']}",
                "future_design": value["future_design"],
                "source_gate": value["source_gate"],
                "primary_breadth": value["primary_breadth"],
                "exclusive_deepest_stage": value["exclusive_deepest_stage"],
                "classification": value["classification"],
                "next_component": value["next_component"],
                "canonical_sha256": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
