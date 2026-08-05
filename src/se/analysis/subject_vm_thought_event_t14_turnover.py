"""Assess T14 shared-source turnover qualification under physical recall cost."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t14_turnover import (
    ARMS,
    T14_RECORD_SCHEMA,
    T14_STUDY_SCHEMA,
)

T14_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t14-turnover-assessment-v1"

CHECKPOINT_CONTRACT = {
    121: (96, 0.75, 0.20, 0.10, 0.10, 0.90),
    241: (96, 0.75, 0.50, 0.25, 0.30, 0.70),
    361: (96, 0.75, 0.75, 0.35, 0.45, 0.60),
    481: (96, 0.75, 0.85, 0.40, 0.65, 0.50),
}


def _q(values: list[float]) -> dict[str, float]:
    x = np.asarray(values, dtype=np.float64)
    return {"min": float(np.min(x)), "median": float(np.median(x)), "max": float(np.max(x))}


def _health(record: dict[str, Any]) -> tuple[bool, list[dict[str, Any]]]:
    checks: list[dict[str, Any]] = []
    passed = True
    for metrics in record["checkpoint_records"]:
        tick = int(metrics["tick"])
        minimum_alive, minimum_fraction, minimum_births, minimum_descendants, minimum_generation, maximum_founder = CHECKPOINT_CONTRACT[tick]
        item = {
            "tick": tick,
            "alive_count_met": int(metrics["alive"]) >= minimum_alive,
            "alive_fraction_met": float(metrics["alive_fraction_to_initial"]) >= minimum_fraction,
            "birth_turnover_met": float(metrics["cumulative_births_per_initial"]) >= minimum_births,
            "living_descendants_met": float(metrics["living_descendants_per_initial"]) >= minimum_descendants,
            "mean_generation_met": float(metrics["mean_generation"]) >= minimum_generation,
            "founder_fraction_met": float(metrics["founder_alive_fraction"]) <= maximum_founder,
        }
        item["ready"] = all(value for key, value in item.items() if key not in {"tick", "ready"})
        passed &= bool(item["ready"])
        checks.append(item)
    return passed, checks


def _seed(record: dict[str, Any]) -> dict[str, Any]:
    if record.get("schema") != T14_RECORD_SCHEMA:
        raise ValueError("unsupported T14 record schema")
    unsigned = dict(record)
    expected = unsigned.pop("record_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T14 seed record checksum mismatch")
    arms = record["arms"]
    if set(arms) != set(ARMS):
        raise ValueError("T14 arm set mismatch")
    health = {}
    health_checks = {}
    for arm, value in arms.items():
        health[arm], health_checks[arm] = _health(value)
    identity = arms["physical-identity"]
    zero = arms["zero-content-equal-cost-control"]
    matched = arms["no-recall-cost-matched-control"]
    equal_cost_controls = (
        identity["physical_cost_units_total"] == zero["physical_cost_units_total"] == matched["physical_cost_units_total"]
        and abs(identity["physical_energy_total"] - zero["physical_energy_total"]) <= 1e-12
        and abs(identity["physical_energy_total"] - matched["physical_energy_total"]) <= 1e-12
    )
    world_state_identity = (
        identity["state_sha256"] == zero["state_sha256"] == matched["state_sha256"]
        and identity["action_counts"] == zero["action_counts"] == matched["action_counts"]
    )
    no_recall_parentless = int(matched["thought_event_parent_links_total"]) == 0
    identity_has_links = int(identity["thought_event_parent_links_total"]) > 0
    accounting = arms["accounting-only"]
    physical_difference = (
        identity["state_sha256"] != accounting["state_sha256"]
        and float(identity["physical_energy_total"]) > 0.0
        and float(accounting["physical_energy_total"]) == 0.0
    )
    final = {arm: value["final_metrics"] for arm, value in arms.items()}
    return {
        "seed": int(record["seed"]),
        "shared_checkpoint_sha256": record["shared_checkpoint_sha256"],
        "health_ready_by_arm": health,
        "health_checks_by_arm": health_checks,
        "all_arms_turnover_ready": all(health.values()),
        "equal_cost_controls_exact": equal_cost_controls,
        "equal_cost_world_state_exact": world_state_identity,
        "identity_has_recall_parent_links": identity_has_links,
        "no_recall_control_has_no_parent_links": no_recall_parentless,
        "physical_coupling_changes_world_state_vs_accounting": physical_difference,
        "final_metrics_by_arm": final,
        "physical_energy_total": float(identity["physical_energy_total"]),
    }


def assess(study_report: str | Path, *, output: str | Path, summary_output: str | Path | None = None) -> dict[str, Any]:
    path = Path(study_report).expanduser().resolve()
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("schema") != T14_STUDY_SCHEMA:
        raise ValueError("unsupported T14 study schema")
    unsigned = dict(report)
    expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T14 study checksum mismatch")
    per_seed = [_seed(record) for record in report["seed_records"]]
    ready_seed_count = sum(int(item["all_arms_turnover_ready"]) for item in per_seed)
    control_contract = all(
        item["equal_cost_controls_exact"]
        and item["equal_cost_world_state_exact"]
        and item["identity_has_recall_parent_links"]
        and item["no_recall_control_has_no_parent_links"]
        for item in per_seed
    )
    physical_difference = all(item["physical_coupling_changes_world_state_vs_accounting"] for item in per_seed)
    passed = ready_seed_count == 3 and control_contract and physical_difference
    status = (
        "qualified-shared-source-multigeneration-turnover-under-value-free-physical-recall-cost"
        if passed
        else "t14-turnover-qualification-failed"
    )
    physical_final_alive = [float(item["final_metrics_by_arm"]["physical-identity"]["alive"]) for item in per_seed]
    physical_births = [float(item["final_metrics_by_arm"]["physical-identity"]["cumulative_births_per_initial"]) for item in per_seed]
    physical_generation = [float(item["final_metrics_by_arm"]["physical-identity"]["mean_generation"]) for item in per_seed]
    founder_fraction = [float(item["final_metrics_by_arm"]["physical-identity"]["founder_alive_fraction"]) for item in per_seed]
    assessment: dict[str, Any] = {
        "schema": T14_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "study_report": path.name,
        "study_sha256": expected,
        "seed_count": len(per_seed),
        "seeds": [item["seed"] for item in per_seed],
        "passed": passed,
        "status": status,
        "turnover_contract": {
            "required_ready_seed_count": 3,
            "ready_seed_count": ready_seed_count,
            "all_arms_ready_in_all_seeds": ready_seed_count == 3,
            "real_births_and_deaths_used": True,
            "shared_source_checkpoint_per_seed": True,
            "mutation_after_branch": False,
            "equal_cost_content_and_no_recall_controls_exact": control_contract,
            "physical_cost_changes_world_state_vs_accounting": physical_difference,
        },
        "physical_arm_observed_ranges": {
            "final_alive": _q(physical_final_alive),
            "cumulative_births_per_initial": _q(physical_births),
            "mean_generation": _q(physical_generation),
            "founder_alive_fraction": _q(founder_fraction),
            "physical_energy_total": _q([item["physical_energy_total"] for item in per_seed]),
        },
        "per_seed": per_seed,
        "authorized_claims": [
            "the frozen D1-N turnover substrate remains healthy when T12 recall cost is settled as physical energy",
            "equal-cost zero-content and no-recall controls isolate the physical debit from recalled content",
            "physical cost changes demographic/world trajectories relative to accounting-only under shared source checkpoints",
        ],
        "forbidden_claims": [
            "natural selection preferred a recall structure",
            "demographic difference is cognitive value or ecological adaptation",
            "recall content improved fitness",
            "multi-head, retention, language or semantic memory qualification",
        ],
        "next_stage": (
            "T15 shared-source lineage-frequency and cost-mediated selection audit with phenotype-balanced founders, "
            "physical on/off, equal-cost content controls and pre-registered cross-seed effect criteria"
            if passed else
            "repair or rescale the physical recall-cost coupling until the shared-source turnover health gate is satisfied"
        ),
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    _write_json(Path(output), assessment)
    if summary_output is not None:
        text = (
            "# ThoughtEvent T14 物理 recall 成本下的真实周转资格\n\n"
            f"状态：`{status}`\n\n"
            f"通过健康门槛的 source：`{ready_seed_count}/3`。"
            "本研究使用真实 Simulation birth/death，而非人工完整替换；等成本 zero-content 与 no-recall control 用于分离物理扣除和 recalled content。"
            "即使通过，也只资格化周转底物，不构成自然选择或认知价值证据。\n"
        )
        Path(summary_output).write_text(text, encoding="utf-8")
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
