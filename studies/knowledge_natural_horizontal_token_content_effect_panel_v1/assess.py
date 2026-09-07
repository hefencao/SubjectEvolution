from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

from studies.knowledge_natural_horizontal_token_content_effect_panel_v1.closeout_raw import (
    build_closeout,
)
from studies.knowledge_natural_horizontal_token_content_effect_panel_v1.contract import (
    BREADTH_FLOOR,
    RAW_SCHEMA,
    RESULT_ROOT,
    SEEDS,
    SOURCE_COUNT,
    TARGET_PATH,
    canonical_sha256,
    verify_target,
)

HERE = Path(__file__).resolve().parent
RAW_CLOSEOUT = HERE / "raw_closeout.json"
ASSESSMENT = HERE / "assessment.json"
SCHEMA = "se-knowledge-natural-horizontal-token-content-effect-assessment-v1"
NEXT = "REVIEW_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_CONTENT_ACTIVATION_ZERO_ATTRIBUTION_SOURCE_FIRST"
EXPECTED_TARGET = "bfcaae08cd6d951124c9e0febd2e9963aa67ab0a2b2fbfe945ea82f5b4f7c8a4"
EXPECTED_RAW = "a1834042f38cd3e60b35442522c8351cd6f068a6f779e1a5c97eb5fe2b18e8d6"
EXPECTED_CLOSEOUT = "5af9dd24fa399fdd96065f52d9dd695502f87915b2783add21bcf6782953eca6"
EXPECTED_MANIFEST = "84b0568e96f6fd5c54f118be59cc69ae7cf1deb3a1eadc3dbc8edb4db7d836e5"


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def wilson95(success: int, total: int) -> list[float] | None:
    if total <= 0:
        return None
    z = 1.959963984540054
    p = success / total
    den = 1.0 + z * z / total
    center = (p + z * z / (2.0 * total)) / den
    half = z * math.sqrt(
        p * (1.0 - p) / total + z * z / (4.0 * total * total)
    ) / den
    return [float(max(0.0, center - half)), float(min(1.0, center + half))]


def _positive(value: Any) -> bool:
    return value is not None and float(value) > 0.0


def _seed_records(raw: dict[str, Any]) -> list[dict[str, Any]]:
    rows = raw.get("seed_records")
    if not isinstance(rows, list) or len(rows) != SOURCE_COUNT:
        raise RuntimeError("assessment requires exactly32 raw seed records")
    if tuple(sorted(int(row["seed"]) for row in rows)) != SEEDS:
        raise RuntimeError("assessment seed identity drift")
    return sorted(rows, key=lambda row: int(row["seed"]))


def _classify(source_support: int, evaluable_support: int, effect_support: int) -> tuple[str, bool]:
    if source_support < BREADTH_FLOOR:
        return "TOKEN_SOURCE_BREADTH_REGRESSION", False
    if evaluable_support < BREADTH_FLOOR:
        return "TOKEN_EFFECT_FOLLOWUP_OPPORTUNITY_INSUFFICIENT", False
    if effect_support == 0:
        return "ZERO", True
    if effect_support < BREADTH_FLOOR:
        return "SPARSE", True
    return "BROAD", True


def build_assessment() -> dict[str, Any]:
    frozen_closeout = json.loads(RAW_CLOSEOUT.read_text())
    rebuilt_closeout = build_closeout()
    if rebuilt_closeout != frozen_closeout:
        raise RuntimeError("raw closeout drift before assessment")
    if frozen_closeout.get("canonical_sha256") != EXPECTED_CLOSEOUT:
        raise RuntimeError("raw closeout canonical identity drift")
    if frozen_closeout.get("target_sha256") != EXPECTED_TARGET:
        raise RuntimeError("assessment target identity drift")
    if frozen_closeout.get("raw_canonical_sha256") != EXPECTED_RAW:
        raise RuntimeError("assessment raw identity drift")
    if frozen_closeout.get("seed_manifest_sha256") != EXPECTED_MANIFEST:
        raise RuntimeError("assessment seed manifest drift")
    if frozen_closeout.get("formal_invocation_count") != 1:
        raise RuntimeError("fresh76900 formal invocation count drift")
    if frozen_closeout.get("zero_sparse_broad_classification_performed") is not False:
        raise RuntimeError("raw closeout already classified effect breadth")
    if frozen_closeout.get("raw_science_interpreted") is not False:
        raise RuntimeError("raw closeout already interpreted science")

    verified = verify_target(TARGET_PATH, require_result_roots_absent=False)
    if verified["target_sha256"] != EXPECTED_TARGET:
        raise RuntimeError("frozen target verify drift")
    target = json.loads(TARGET_PATH.read_text())
    raw_path = RESULT_ROOT / "raw.json"
    raw = json.loads(raw_path.read_text())
    if raw.get("schema") != RAW_SCHEMA or raw.get("canonical_sha256") != EXPECTED_RAW:
        raise RuntimeError("immutable raw identity drift")
    if file_sha256(raw_path) != frozen_closeout["raw_file_sha256"]:
        raise RuntimeError("immutable raw file SHA drift")
    if raw.get("scientific_assessment_performed") is not False:
        raise RuntimeError("raw payload claims prior assessment")
    if raw.get("zero_sparse_broad_classification_performed") is not False:
        raise RuntimeError("raw payload contains forbidden prior classification")

    rows = _seed_records(raw)
    all_events = [event for row in rows for event in row["events"]]
    source_support = sum(bool(row["seed_source_support"]) for row in rows)
    evaluable_support = sum(bool(row["seed_evaluable_support"]) for row in rows)
    effect_support = sum(bool(row["seed_effect_support"]) for row in rows)
    if source_support != int(raw["seed_source_support_count"]):
        raise RuntimeError("source support aggregate drift")
    if evaluable_support != int(raw["seed_evaluable_support_count"]):
        raise RuntimeError("evaluable support aggregate drift")
    if effect_support != int(raw["seed_effect_support_count"]):
        raise RuntimeError("effect support aggregate drift")

    classification, breadth_interpretable = _classify(
        source_support, evaluable_support, effect_support
    )
    source_gate_passed = source_support >= BREADTH_FLOOR
    followup_gate_passed = evaluable_support >= BREADTH_FLOOR

    content_active_events = sum(bool(event["content_active"]) for event in all_events)
    direct_nonzero_events = sum(
        int(event["direct_nonzero_input_contribution_count"]) > 0 for event in all_events
    )
    token_source_delta_events = sum(
        _positive(event["source_same_world_non_direct_max_delta"]) for event in all_events
    )
    token_followup_delta_events = sum(
        _positive(event["primary_non_direct_max_delta"]) for event in all_events
    )
    token_source_action_events = sum(
        _positive(event["source_action_potential_max_delta"]) for event in all_events
    )
    token_followup_action_events = sum(
        _positive(event["followup_action_potential_max_delta"]) for event in all_events
    )
    all_ingress_source_events = sum(
        _positive(event["source_all_ingress_non_direct_max_delta"]) for event in all_events
    )
    all_ingress_followup_events = sum(
        _positive(event["followup_all_ingress_non_direct_max_delta"]) for event in all_events
    )

    def seed_support(predicate: Any) -> list[int]:
        return [
            int(row["seed"])
            for row in rows
            if any(predicate(event) for event in row["events"])
        ]

    content_active_seeds = seed_support(lambda event: bool(event["content_active"]))
    direct_nonzero_seeds = seed_support(
        lambda event: int(event["direct_nonzero_input_contribution_count"]) > 0
    )
    token_source_delta_seeds = seed_support(
        lambda event: _positive(event["source_same_world_non_direct_max_delta"])
    )
    token_followup_delta_seeds = seed_support(
        lambda event: _positive(event["primary_non_direct_max_delta"])
    )
    all_ingress_source_seeds = seed_support(
        lambda event: _positive(event["source_all_ingress_non_direct_max_delta"])
    )
    all_ingress_followup_seeds = seed_support(
        lambda event: _positive(event["followup_all_ingress_non_direct_max_delta"])
    )

    event_integrity = {
        "all_live_replay_exact": all(bool(event["live_replay_exact"]) for event in all_events),
        "all_actual_sequence_exact": all(
            bool(event["actual_sequence_exact"]) for event in all_events
        ),
        "all_followup_boundary_exact": all(
            bool(event["boundary_state_chain_exact"]) for event in all_events
        ),
        "all_token_sources_have_direct_token_node": all(
            int(event["direct_token_node_count"]) > 0 for event in all_events
        ),
        "all_token_sources_have_same_boundary_internal_capture": all(
            int(event["internal_microstep_capture_count"]) > 0 for event in all_events
        ),
        "all_events_evaluable": len(all_events) == int(raw["evaluable_event_count"]),
        "no_right_censor": int(raw["right_censored_event_count"]) == 0,
    }

    diagnostics = {
        "token_source_event_count": len(all_events),
        "evaluable_event_count": int(raw["evaluable_event_count"]),
        "right_censored_event_count": int(raw["right_censored_event_count"]),
        "positive_primary_event_count": int(raw["positive_event_count"]),
        "content_active_event_count": content_active_events,
        "content_active_seed_count": len(content_active_seeds),
        "content_active_seeds": content_active_seeds,
        "direct_nonzero_input_contribution_event_count": direct_nonzero_events,
        "direct_nonzero_input_contribution_seed_count": len(direct_nonzero_seeds),
        "token_source_same_world_non_direct_positive_event_count": token_source_delta_events,
        "token_source_same_world_non_direct_positive_seed_count": len(token_source_delta_seeds),
        "token_followup_non_direct_positive_event_count": token_followup_delta_events,
        "token_followup_non_direct_positive_seed_count": len(token_followup_delta_seeds),
        "token_source_action_positive_event_count": token_source_action_events,
        "token_followup_action_positive_event_count": token_followup_action_events,
        "all_ingress_source_non_direct_positive_event_count": all_ingress_source_events,
        "all_ingress_source_non_direct_positive_seed_count": len(all_ingress_source_seeds),
        "all_ingress_source_non_direct_positive_seeds": all_ingress_source_seeds,
        "all_ingress_followup_non_direct_positive_event_count": all_ingress_followup_events,
        "all_ingress_followup_non_direct_positive_seed_count": len(all_ingress_followup_seeds),
        "all_ingress_followup_non_direct_positive_seeds": all_ingress_followup_seeds,
        "event_multiplicity_is_independent_n": False,
    }

    uncertainty = {
        "seed_source_support_wilson95": wilson95(source_support, SOURCE_COUNT),
        "seed_evaluable_support_wilson95": wilson95(evaluable_support, SOURCE_COUNT),
        "seed_effect_support_all32_wilson95": wilson95(effect_support, SOURCE_COUNT),
        "seed_effect_support_conditional_evaluable_wilson95": wilson95(
            effect_support, evaluable_support
        ),
        "content_active_seed_support_wilson95": wilson95(
            len(content_active_seeds), SOURCE_COUNT
        ),
        "event_zero_45_wilson95_diagnostic_only_not_independent": wilson95(
            int(raw["positive_event_count"]), int(raw["evaluable_event_count"])
        ),
    }

    contracts = {
        "raw_closeout_exact": rebuilt_closeout == frozen_closeout,
        "target_exact": verified["target_sha256"] == EXPECTED_TARGET,
        "raw_exact": raw["canonical_sha256"] == EXPECTED_RAW,
        "manifest_exact": frozen_closeout["seed_manifest_sha256"] == EXPECTED_MANIFEST,
        "all32_independent_seed_units": int(raw["independent_unit_count"]) == SOURCE_COUNT,
        "breadth_floor_exact8": int(target["breadth_floor"]) == BREADTH_FLOOR == 8,
        "classification_owned_by_assessment": target["classification_contract"][
            "classification_owned_by_independent_assessment_not_raw_runner"
        ] is True,
        "source_gate_applied_first": source_gate_passed,
        "followup_gate_applied_second": source_gate_passed and followup_gate_passed,
        "effect_breadth_interpretable_only_after_gates": breadth_interpretable,
        "event_counts_not_independent": target["classification_contract"][
            "event_counts_are_not_independent_n"
        ] is True,
        "all_event_integrity_exact": all(event_integrity.values()),
        "fresh_family_never_rerun": frozen_closeout["formal_invocation_count"] == 1,
        "raw_not_modified": True,
        "utility_fitness_selection_v7_hold": (
            raw["selection_qualification"] is False and raw["V7_authorized"] is False
        ),
    }

    localization = (
        "ADDRESSED_TOKEN_CONTENT_ACTIVATION_ABSENT_WITH_PRESENCE_ALL_INGRESS_SUPPORT"
        if content_active_events == 0 and all_ingress_source_events > 0
        else "TOKEN_CONTENT_EFFECT_BREADTH_RESULT_WITHOUT_ZERO_ACTIVATION_LOCALIZATION"
    )
    overall = f"NATURAL_TOKEN_CONTENT_EFFECT_{classification}_{localization}"

    out: dict[str, Any] = {
        "schema": SCHEMA,
        "assessor_source_sha256": file_sha256(Path(__file__)),
        "target_sha256": EXPECTED_TARGET,
        "raw_canonical_sha256": EXPECTED_RAW,
        "raw_file_sha256": file_sha256(raw_path),
        "raw_closeout_canonical_sha256": EXPECTED_CLOSEOUT,
        "seed_manifest_sha256": EXPECTED_MANIFEST,
        "assessment_contracts": contracts,
        "assessment_contract_passed": sum(map(bool, contracts.values())),
        "assessment_contract_total": len(contracts),
        "source_count": SOURCE_COUNT,
        "breadth_floor": BREADTH_FLOOR,
        "source_gate": {
            "support": source_support,
            "denominator": SOURCE_COUNT,
            "threshold": BREADTH_FLOOR,
            "passed": source_gate_passed,
        },
        "followup_gate": {
            "support": evaluable_support,
            "denominator": SOURCE_COUNT,
            "threshold": BREADTH_FLOOR,
            "passed": followup_gate_passed,
        },
        "effect_breadth": {
            "support": effect_support,
            "denominator": SOURCE_COUNT,
            "classification": classification,
            "classification_interpretable": breadth_interpretable,
        },
        "uncertainty": uncertainty,
        "event_integrity": event_integrity,
        "diagnostics": diagnostics,
        "localization": localization,
        "classification": overall,
        "interpretation_boundary": {
            "natural_token_source_breadth_qualified": source_gate_passed,
            "immediate_followup_opportunity_qualified": followup_gate_passed,
            "natural_token_content_effect_breadth": classification,
            "natural_token_content_causal_penetration_qualified": classification == "BROAD",
            "addressed_nonzero_token_content_activation_observed": content_active_events > 0,
            "nonzero_token_content_transfer_sensitivity_identified": content_active_events > 0,
            "zero_effect_is_dose_zero_dominated": classification == "ZERO" and content_active_events == 0,
            "presence_all_ingress_non_direct_support_observed": all_ingress_source_events > 0,
            "presence_all_ingress_next_world_support_observed": all_ingress_followup_events > 0,
            "utility_qualified": False,
            "fitness_effect_qualified": False,
            "semantic_correctness_qualified": False,
            "selection_qualification": False,
            "V7_authorized": False,
        },
        "scientific_conclusion": (
            "The preregistered source and followup gates pass, so the all32 seed-level token-content "
            "effect breadth is formally ZERO. However, every admitted natural token-source event has "
            "zero addressed token input value and zero direct token input contribution; therefore the "
            "ZERO result is localized upstream to addressed token-content activation/opportunity and "
            "does not identify the response of the graph to naturally delivered nonzero token content. "
            "The positive all-ingress support with token content inactive shows that packet presence "
            "can still causally penetrate the graph in a minority of seeds."
        ),
        "next_component": NEXT,
        "formal_assessment_invocation_count": 1,
        "simulation_runs": 0,
        "fresh_scientific_reruns": 0,
        "raw_modified": False,
        "shared_runtime_change": False,
        "utility_qualified": False,
        "fitness_effect_qualified": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    if ASSESSMENT.exists():
        raise FileExistsError("assessment already exists; formal assessment is write-once")
    out = build_assessment()
    ASSESSMENT.write_text(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(
        json.dumps(
            {
                "contracts": f"{out['assessment_contract_passed']}/{out['assessment_contract_total']}",
                "source_gate": out["source_gate"],
                "followup_gate": out["followup_gate"],
                "effect_breadth": out["effect_breadth"],
                "diagnostics": out["diagnostics"],
                "localization": out["localization"],
                "classification": out["classification"],
                "next_component": out["next_component"],
                "canonical_sha256": out["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
