"""Assess T17 independent-source recall-cost boundary replication."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t17_independent_source_replication import (
    PHYSICAL_ARMS,
    POSITIVE_SCALES,
    T17_RECORD_SCHEMA,
    T17_STUDY_SCHEMA,
    scale_key,
)
from .subject_vm_thought_event_t14_turnover import _health

T17_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t17-independent-source-replication-assessment-v1"


def _q(values: list[float]) -> dict[str, float]:
    x = np.asarray(values, dtype=np.float64)
    return {"min": float(np.min(x)), "median": float(np.median(x)), "max": float(np.max(x))}


def _seed(record: dict[str, Any]) -> dict[str, Any]:
    if record.get("schema") != T17_RECORD_SCHEMA:
        raise ValueError("unsupported T17 seed record schema")
    unsigned = dict(record)
    expected = unsigned.pop("record_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T17 seed record checksum mismatch")

    accounting_ready, accounting_checks = _health(record["accounting_only"])
    scales: dict[str, Any] = {}
    for scale in POSITIVE_SCALES:
        key = scale_key(scale)
        entry = record["scale_records"][key]
        arms = entry["arms"]
        if set(arms) != set(PHYSICAL_ARMS):
            raise ValueError("T17 physical arm set mismatch")
        health = {}
        checks = {}
        for arm, value in arms.items():
            health[arm], checks[arm] = _health(value)
        identity = arms["physical-identity"]
        zero = arms["zero-content-equal-cost-control"]
        matched = arms["no-recall-cost-matched-control"]
        equal_cost = (
            identity["physical_cost_units_total"] == zero["physical_cost_units_total"] == matched["physical_cost_units_total"]
            and abs(float(identity["physical_energy_total"]) - float(zero["physical_energy_total"])) <= 1e-12
            and abs(float(identity["physical_energy_total"]) - float(matched["physical_energy_total"])) <= 1e-12
        )
        equal_world = (
            identity["state_sha256"] == zero["state_sha256"] == matched["state_sha256"]
            and identity["action_counts"] == zero["action_counts"] == matched["action_counts"]
        )
        controls = (
            equal_cost
            and equal_world
            and int(identity["thought_event_parent_links_total"]) > 0
            and int(matched["thought_event_parent_links_total"]) == 0
        )
        scales[key] = {
            "energy_per_cost_unit": float(scale),
            "health_ready_by_arm": health,
            "health_checks_by_arm": checks,
            "all_physical_arms_ready": all(health.values()),
            "equal_cost_controls_exact": equal_cost,
            "equal_cost_world_state_exact": equal_world,
            "control_contract_passed": controls,
            "physical_energy_total": float(identity["physical_energy_total"]),
            "final_metrics_by_arm": {arm: value["final_metrics"] for arm, value in arms.items()},
        }
    return {
        "seed": int(record["seed"]),
        "shared_checkpoint_sha256": record["shared_checkpoint_sha256"],
        "accounting_ready": accounting_ready,
        "accounting_health_checks": accounting_checks,
        "scales": scales,
    }


def assess(study_report: str | Path, *, output: str | Path, summary_output: str | Path | None = None) -> dict[str, Any]:
    path = Path(study_report).expanduser().resolve()
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("schema") != T17_STUDY_SCHEMA:
        raise ValueError("unsupported T17 study schema")
    unsigned = dict(report)
    expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T17 study checksum mismatch")

    per_seed = [_seed(record) for record in report["seed_records"]]
    baseline_ready = all(item["accounting_ready"] for item in per_seed)
    scale_summaries: list[dict[str, Any]] = []
    prefix_ready = baseline_ready
    highest_safe = 0.0 if baseline_ready else None
    first_failed: float | None = None
    all_controls = True

    for scale in POSITIVE_SCALES:
        key = scale_key(scale)
        ready_count = sum(int(item["scales"][key]["all_physical_arms_ready"]) for item in per_seed)
        controls = all(item["scales"][key]["control_contract_passed"] for item in per_seed)
        all_controls &= controls
        scale_ready = ready_count == 3 and controls
        prefix_ready = prefix_ready and scale_ready
        if prefix_ready:
            highest_safe = float(scale)
        elif first_failed is None:
            first_failed = float(scale)
        final_alive = [float(item["scales"][key]["final_metrics_by_arm"]["physical-identity"]["alive"]) for item in per_seed]
        births = [float(item["scales"][key]["final_metrics_by_arm"]["physical-identity"]["cumulative_births_per_initial"]) for item in per_seed]
        scale_summaries.append({
            "energy_per_cost_unit": float(scale),
            "ready_seed_count": ready_count,
            "all_three_sources_ready": ready_count == 3,
            "all_lower_scales_and_this_ready": prefix_ready,
            "control_contract_passed": controls,
            "final_alive": _q(final_alive),
            "cumulative_births_per_initial": _q(births),
            "physical_energy_total": _q([float(item["scales"][key]["physical_energy_total"]) for item in per_seed]),
        })

    safe_scale = POSITIVE_SCALES[0]
    higher_scale = POSITIVE_SCALES[1]
    ready_by_scale = {
        float(item["energy_per_cost_unit"]): int(item["ready_seed_count"])
        for item in scale_summaries
    }
    safe_scale_replicated = ready_by_scale[safe_scale] == 3
    higher_failure_replicated = ready_by_scale[higher_scale] < 3
    boundary_found = safe_scale_replicated and higher_failure_replicated
    passed = bool(baseline_ready and all_controls and boundary_found)
    status = (
        "qualified-independent-source-replication-of-recall-cost-boundary"
        if passed else
        "t17-independent-source-safe-scale-replication-failed-higher-failure-replicated"
        if baseline_ready and all_controls and higher_failure_replicated else
        "t17-independent-source-boundary-replication-contract-failed"
    )
    assessment: dict[str, Any] = {
        "schema": T17_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "study_report": path.name,
        "study_sha256": expected,
        "seed_count": len(per_seed),
        "seeds": [item["seed"] for item in per_seed],
        "passed": passed,
        "status": status,
        "qualification": {
            "accounting_baseline_ready_3_of_3": baseline_ready,
            "all_equal_cost_control_contracts_passed": all_controls,
            "highest_tested_turnover_safe_scale": highest_safe,
            "first_higher_failed_scale": first_failed,
            "boundary_found_within_preregistered_panel": boundary_found,
            "independent_source_panel": True,
            "t16_safe_scale": safe_scale,
            "t16_safe_scale_ready_seed_count": ready_by_scale[safe_scale],
            "t16_safe_scale_replicated_3_of_3": safe_scale_replicated,
            "t16_first_higher_failed_scale": higher_scale,
            "t16_higher_scale_ready_seed_count": ready_by_scale[higher_scale],
            "t16_higher_failure_replicated": higher_failure_replicated,
            "scale_zero_is_accounting_only_baseline": True,
            "health_thresholds_changed_after_observation": False,
            "scale_added_after_observation": False,
            "seed_replacement_after_observation": False,
        },
        "scale_summaries": scale_summaries,
        "per_seed": per_seed,
        "authorized_claims": [
            "the highest pre-registered scale whose physical and equal-cost controls satisfy the frozen T14 health gate in all three shared sources",
            "the first tested higher scale that fails the same frozen gate",
            "the physical debit remains separable from recalled content through zero-content and no-recall equal-cost controls",
        ],
        "forbidden_claims": [
            "the qualified scale is biologically optimal or universally safe",
            "natural selection preferred a recall structure",
            "turnover health is cognitive value or ecological adaptation",
            "unmeasured intermediate scales are qualified",
        ],
        "next_stage": (
            "T18 shared-source cost-mediated lineage-frequency audit with preregistered phenotype classes and equal-cost controls"
            if passed else
            "T18 pre-register a lower independent-source scale panel below 0.000015625 without changing the frozen T14 health gate"
        ),
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    _write_json(Path(output), assessment)
    if summary_output is not None:
        Path(summary_output).write_text(
            "# ThoughtEvent T17 独立 source 成本边界复现\n\n"
            f"状态：`{status}`\n\n"
            f"T16 安全点 `{safe_scale}` 合格 source：{ready_by_scale[safe_scale]}/3；"
            f"更高点 `{higher_scale}` 合格 source：{ready_by_scale[higher_scale]}/3。"
            "该结论只适用于新的独立 source 13801～13803、480 tick 和 T14 健康门槛，不构成自然选择或认知价值证据。\n",
            encoding="utf-8",
        )
    return assessment


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    result = assess(args.study_report, output=args.output, summary_output=args.summary_output)
    print(json.dumps({"passed": result["passed"], "status": result["status"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
