"""Raw-only assessor for frozen natural epistemic readback structural supply."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from studies.knowledge_epistemic_readback_natural_structural_supply_v1.contract import (
    PANEL_SEEDS,
    RESULT_ROOT,
    TARGET_SCHEMA,
    canonical_sha256,
)

STUDY = Path(__file__).resolve().parent
TARGET = STUDY / "target.json"
ASSESSMENT_SCHEMA = "se-natural-epistemic-readback-structural-supply-assessment-v1"
NEXT_READY = "REVIEW_POST_86D_NATURAL_EPISTEMIC_READBACK_RUNTIME_REQUEST_QUALIFICATION_SOURCE_FIRST"
NEXT_NOT_READY = "REVIEW_POST_86D_NATURAL_EPISTEMIC_READBACK_STRUCTURAL_SUPPLY_BREADTH_ATTRIBUTION_SOURCE_FIRST"


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _verify_payload_canonical(payload: dict[str, Any]) -> bool:
    recorded = payload.get("canonical_sha256")
    unsigned = {k: v for k, v in payload.items() if k != "canonical_sha256"}
    return isinstance(recorded, str) and recorded == canonical_sha256(unsigned)


def assess(*, target_path: Path = TARGET, result_root: Path = RESULT_ROOT) -> dict[str, Any]:
    target = _load(target_path)
    if target.get("schema") != TARGET_SCHEMA:
        raise ValueError("target schema drift")
    recorded_target_sha = target.get("canonical_sha256")
    target_unsigned = {k: v for k, v in target.items() if k != "canonical_sha256"}
    if recorded_target_sha != canonical_sha256(target_unsigned):
        raise ValueError("target canonical drift")

    status = _load(result_root / "status.json")
    panel_payloads = {panel: _load(result_root / f"{panel}.json") for panel in PANEL_SEEDS}
    validity_checks: dict[str, bool] = {
        "status_complete": bool(status.get("complete")),
        "status_target_sha_exact": status.get("target_sha256") == recorded_target_sha,
        "panel_set_exact": set(status.get("panels", {})) == set(PANEL_SEEDS),
    }
    panel_results: dict[str, Any] = {}
    fixed_births = 0
    aggregate_support = 0
    aggregate_joint = 0
    first_joint = {"1": 0, "2": 0, "3": 0, "none": 0}
    generation_counts = {
        str(g): {"descendants": 0, "query_positive": 0, "request_positive": 0, "joint_positive": 0, "readback_mutated_births": 0}
        for g in range(1, 4)
    }

    for panel, expected_seeds in PANEL_SEEDS.items():
        payload = panel_payloads[panel]
        records = payload.get("source_records", [])
        expected_descendants_per_generation = len(expected_seeds) * int(target["founder_rows_per_seed"]) * int(target["trajectories_per_founder"])
        expected_trajectories_per_seed = int(target["founder_rows_per_seed"]) * int(target["trajectories_per_founder"])
        pchecks = {
            "canonical_exact": _verify_payload_canonical(payload),
            "panel_identity_exact": payload.get("panel") == panel,
            "independent_source_count_exact": int(payload.get("independent_source_count", -1)) == len(expected_seeds),
            "source_seed_set_exact": [int(r["seed"]) for r in records] == list(expected_seeds),
            "source_trajectory_count_exact": len(records) == len(expected_seeds) and all(int(r["trajectory_count"]) == expected_trajectories_per_seed for r in records),
            "all_trajectories_executed": bool(payload.get("all_trajectories_executed")),
            "world_or_fitness_outcome_unused": payload.get("world_or_fitness_outcome_used") is False,
            "selection_parent_choice_unused": payload.get("selection_parent_choice_used") is False,
            "simulation_runs_zero": int(payload.get("simulation_runs", -1)) == 0,
            "simulation_step_calls_zero": int(payload.get("simulation_step_calls", -1)) == 0,
            "generation_descendants_exact": all(int(payload["generation_counts"][str(g)]["descendants"]) == expected_descendants_per_generation for g in range(1, 4)),
            "first_joint_partition_exact": sum(int(payload["first_joint_generation_counts"][k]) for k in ("1", "2", "3", "none")) == expected_descendants_per_generation,
            "joint_count_reconstructs": int(payload.get("total_joint_descendants", -1)) == sum(int(payload["generation_counts"][str(g)]["joint_positive"]) for g in range(1, 4)),
            "status_panel_canonical_exact": status.get("panels", {}).get(panel, {}).get("canonical_sha256") == payload.get("canonical_sha256"),
            "status_panel_support_exact": int(status.get("panels", {}).get(panel, {}).get("source_support_count", -1)) == int(payload.get("source_support_count", -2)),
            "status_panel_joint_exact": int(status.get("panels", {}).get(panel, {}).get("total_joint_descendants", -1)) == int(payload.get("total_joint_descendants", -2)),
        }
        validity_checks.update({f"{panel}_{k}": bool(v) for k, v in pchecks.items()})
        support = int(payload["source_support_count"])
        joint = int(payload["total_joint_descendants"])
        aggregate_support += support
        aggregate_joint += joint
        fixed_births += expected_descendants_per_generation * 3
        for k in first_joint:
            first_joint[k] += int(payload["first_joint_generation_counts"][k])
        for g in range(1, 4):
            for k in generation_counts[str(g)]:
                generation_counts[str(g)][k] += int(payload["generation_counts"][str(g)][k])
        panel_results[panel] = {
            "source_support_count": support,
            "source_support_fraction": float(payload["source_support_fraction"]),
            "total_joint_descendants": joint,
            "raw_canonical_sha256": payload["canonical_sha256"],
            "raw_file_sha256": file_sha256(result_root / f"{panel}.json"),
        }

    validity_checks["fixed_birth_budget_exact"] = fixed_births == int(target["total_fixed_births"])
    validity = all(validity_checks.values())
    floor = int(target["estimands"]["downstream_runtime_request_readiness_floor_per_32_source_panel"])
    minimum_positive = int(target["estimands"]["minimum_positive_required_for_valid_execution"])
    supply_observed = aggregate_joint > 0
    breadth_ready = validity and supply_observed and all(int(panel_results[p]["source_support_count"]) >= floor for p in PANEL_SEEDS)
    if not validity:
        classification = "INVALID_RAW_STRUCTURAL_SUPPLY_ASSESSMENT"
        next_component = None
    elif not supply_observed:
        classification = "ZERO_STRUCTURAL_SUPPLY_WITHIN_FROZEN_BUDGET"
        next_component = NEXT_NOT_READY
    elif breadth_ready:
        classification = "STRUCTURAL_SUPPLY_OBSERVED_BOTH_PANELS_DOWNSTREAM_BREADTH_READY"
        next_component = NEXT_READY
    else:
        classification = "STRUCTURAL_SUPPLY_OBSERVED_DOWNSTREAM_BREADTH_NOT_READY"
        next_component = NEXT_NOT_READY

    result = {
        "schema": ASSESSMENT_SCHEMA,
        "target_canonical_sha256": recorded_target_sha,
        "validity": validity,
        "validity_checks": validity_checks,
        "minimum_positive_required_for_valid_execution": minimum_positive,
        "downstream_source_support_floor_per_panel": floor,
        "panel_results": panel_results,
        "aggregate_source_support_count": aggregate_support,
        "aggregate_independent_source_count": sum(len(v) for v in PANEL_SEEDS.values()),
        "aggregate_total_joint_descendants": aggregate_joint,
        "generation_counts": generation_counts,
        "first_joint_generation_counts": first_joint,
        "fixed_births_assessed": fixed_births,
        "structural_supply_observed": bool(supply_observed),
        "downstream_runtime_request_breadth_ready": bool(breadth_ready),
        "classification": classification,
        "next_component": next_component,
        "raw_rerun_performed": False,
        "runtime_request_qualification": False,
        "older_content_opportunity_qualification": False,
        "content_hit_qualification": False,
        "knowledge_utility_qualification": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    result["canonical_sha256"] = canonical_sha256(result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=Path, default=TARGET)
    parser.add_argument("--result-root", type=Path, default=RESULT_ROOT)
    parser.add_argument("--output", type=Path, default=RESULT_ROOT / "assessment.json")
    args = parser.parse_args()
    if args.output.exists():
        raise RuntimeError(f"assessment output already exists: {args.output}")
    result = assess(target_path=args.target, result_root=args.result_root)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("validity", "classification", "aggregate_source_support_count", "aggregate_total_joint_descendants", "downstream_runtime_request_breadth_ready", "canonical_sha256")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
