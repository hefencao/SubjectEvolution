from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from studies.knowledge_epistemic_readback_natural_runtime_request_panel_v2.contract import (
    PANEL_SEEDS,
    RESULT_ROOT,
    TARGET_PATH,
    canonical_sha256,
    file_sha256,
)
from studies.knowledge_epistemic_readback_natural_runtime_request_panel_v2_raw_closeout.closeout import build_closeout

HERE = Path(__file__).resolve().parent
ASSESSMENT_PATH = RESULT_ROOT / "assessment.json"
EXPECTED_TARGET_SHA = "84de079db9fe68064f76591f40e176428bc8b16bf1488fd044a41689fc4e618c"
EXPECTED_RAW_CLOSEOUT_SHA = "37131eec398a25c1c296a7839a71612f5801d40543e68e1491d7cb965ab4b182"
CLASSIFICATION = (
    "SOURCE_AVAILABILITY_BELOW_PREREGISTERED_BREADTH_AND_"
    "ZERO_NEXT_ACTIVATION_RUNTIME_REQUEST_AMONG_AVAILABLE_SOURCES"
)
NEXT_COMPONENT = "REVIEW_POST_REPAIR_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_ZERO_ATTRIBUTION_SOURCE_FIRST"


def sha(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def build_assessment() -> dict[str, Any]:
    target = json.loads(TARGET_PATH.read_text(encoding="utf-8"))
    raw = build_closeout()
    execution = json.loads((RESULT_ROOT / "execution.json").read_text(encoding="utf-8"))
    sources: list[dict[str, Any]] = []
    for panel, seeds in PANEL_SEEDS.items():
        for seed in seeds:
            sources.append(json.loads((RESULT_ROOT / f"source_{panel}_{seed}" / "raw.json").read_text(encoding="utf-8")))

    source_floor = int(target["primary_estimand"]["source_availability_floor_per_panel"])
    request_floor = int(target["primary_estimand"]["runtime_request_floor_per_panel"])
    minimum_positive = int(target["primary_estimand"]["valid_execution_minimum_positive"])
    panel_results: dict[str, Any] = {}
    for panel in PANEL_SEEDS:
        values = [source for source in sources if source["panel"] == panel]
        available = [source for source in values if source["source_available"]]
        source_count = len(available)
        request_count = sum(bool(source["runtime_request_primary"]) for source in values)
        conditional_count = sum(bool(source["runtime_request_primary"]) for source in available)
        panel_results[panel] = {
            "independent_source_count": len(values),
            "source_available_count": source_count,
            "source_available_fraction": source_count / len(values),
            "source_availability_floor": source_floor,
            "source_availability_gate_passed": source_count >= source_floor,
            "runtime_request_primary_count": request_count,
            "runtime_request_primary_fraction_all_sources": request_count / len(values),
            "runtime_request_floor": request_floor,
            "runtime_request_gate_passed": request_count >= request_floor,
            "runtime_request_conditional_count": conditional_count,
            "runtime_request_conditional_denominator": len(available),
            "runtime_request_conditional_fraction": None if not available else conditional_count / len(available),
            "available_source_birth_phase_steps": [int(source["source_birth_phase_step"]) for source in available],
            "available_source_request_values": [
                [float(record["request_value"]) for record in source["focus_records"]]
                for source in available
            ],
            "available_source_query_nonzero_any": sum(
                any(bool(record["quantized_query_nonzero"]) for record in source["focus_records"])
                for source in available
            ),
            "available_source_projection_paid_any": sum(
                any(bool(record["projection_paid"]) for record in source["focus_records"])
                for source in available
            ),
        }

    validity = {
        "target_sha_exact": target["canonical_sha256"] == EXPECTED_TARGET_SHA,
        "raw_closeout_sha_exact": raw["canonical_sha256"] == EXPECTED_RAW_CLOSEOUT_SHA,
        "raw_integrity_complete": raw["source_fact_passed"] == raw["source_fact_total"] == 16,
        "all_64_sources_present": len(sources) == 64,
        "execution_final_64_partial_0": execution["final_count"] == 64 and execution["partial_count"] == 0,
        "no_failures_file": not (RESULT_ROOT / "failures.json").exists(),
        "assessment_not_preexisting": not ASSESSMENT_PATH.exists(),
        "minimum_positive_zero": minimum_positive == 0,
        "source_floor_frozen_8": source_floor == 8,
        "request_floor_frozen_8": request_floor == 8,
        "no_controlled_fixture_sources": all(not source.get("controlled_fixture_used", False) for source in sources),
        "all_source_selection_prospective": all(
            not source["source_selection_uses_future_request"]
            and not source["source_selection_uses_future_hit"]
            and not source["source_selection_uses_fitness_or_action_success"]
            for source in sources
        ),
    }
    all_source_gates = all(value["source_availability_gate_passed"] for value in panel_results.values())
    all_request_gates = all(value["runtime_request_gate_passed"] for value in panel_results.values())
    conditional_zero = all(value["runtime_request_conditional_count"] == 0 for value in panel_results.values())
    result = {
        "schema": "se-natural-epistemic-readback-runtime-request-panel-v2-assessment-v1",
        "target_sha256": target["canonical_sha256"],
        "raw_closeout_sha256": raw["canonical_sha256"],
        "validity_checks": validity,
        "validity_passed": sum(bool(value) for value in validity.values()),
        "validity_total": len(validity),
        "panel_results": panel_results,
        "aggregate_source_available_count": sum(value["source_available_count"] for value in panel_results.values()),
        "aggregate_runtime_request_primary_count": sum(value["runtime_request_primary_count"] for value in panel_results.values()),
        "source_availability_qualification": all_source_gates,
        "runtime_request_qualification": all_source_gates and all_request_gates,
        "runtime_request_gate_raw_passed": all_request_gates,
        "conditional_zero_request_observed": conditional_zero,
        "first_failed_gate": None if all_source_gates else "SOURCE_AVAILABILITY_BREADTH",
        "classification": CLASSIFICATION,
        "interpretation": {
            "source_availability_below_floor_in_both_panels": not all_source_gates,
            "request_support_below_floor_in_both_panels": not all_request_gates,
            "zero_request_among_all_available_sources": conditional_zero,
            "source_gate_precedes_request_gate_for_qualification": True,
            "conditional_zero_is_secondary_attribution_signal_not_independent_qualification": True,
            "do_not_tune_thresholds_or_mutation_from_this_result": True,
            "hit_utility_selection_v7_unqualified": True,
        },
        "fresh_scientific_runs": 0,
        "fresh_rerun": False,
        "scientific_assessment_performed": True,
        "knowledge_utility_qualification": False,
        "selection_qualification": False,
        "V7_authorized": False,
        "next_component": NEXT_COMPONENT,
    }
    result["canonical_sha256"] = sha(result)
    return result


def main() -> None:
    if ASSESSMENT_PATH.exists():
        raise RuntimeError("assessment already exists; rewrite forbidden")
    result = build_assessment()
    ASSESSMENT_PATH.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in (
        "validity_passed", "validity_total", "aggregate_source_available_count",
        "aggregate_runtime_request_primary_count", "source_availability_qualification",
        "runtime_request_qualification", "first_failed_gate", "classification", "next_component", "canonical_sha256"
    )}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
