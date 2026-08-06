"""Assess SG-04 multi-history fact-read physical-cost turnover health."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_sg04_multi_history_turnover_health import (
    ARMS,
    RECORD_SCHEMA,
    SCHEMA,
)
from .subject_vm_thought_event_t14_turnover import _health

ASSESSMENT_SCHEMA = "se-subject-vm-sg04-multi-history-turnover-health-assessment-v1"


def _q(values: list[float]) -> dict[str, float]:
    x = np.asarray(values, dtype=np.float64)
    return {"min": float(np.min(x)), "median": float(np.median(x)), "max": float(np.max(x))}


def _seed(record: dict[str, Any]) -> dict[str, Any]:
    if record.get("schema") != RECORD_SCHEMA:
        raise ValueError("unsupported SG-04 turnover seed record")
    unsigned = dict(record); expected = unsigned.pop("record_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("SG-04 turnover seed checksum mismatch")
    arms = record["arms"]
    if set(arms) != set(ARMS):
        raise ValueError("SG-04 turnover arm set mismatch")
    health = {name: _health(value)[0] for name, value in arms.items()}
    checks = {name: _health(value)[1] for name, value in arms.items()}
    top1, count, physical, control = (arms[name] for name in ARMS)
    def formula_exact(value: dict[str, Any]) -> bool:
        references = int(value["association_extra_references_total"])
        coordinates = int(value["association_extra_coordinates_total"])
        units = int(value["association_physical_cost_units_total"])
        energy = float(value["association_physical_energy_total"])
        return (
            coordinates == references * 21
            and units == references * 22
            and abs(energy - units * 0.0000078125) <= 1e-8
        )

    count_contract = (
        int(top1["association_extra_references_total"]) == 0
        and int(count["association_extra_references_total"]) > 0
        and int(physical["association_extra_references_total"]) > 0
        and int(control["association_extra_references_total"]) > 0
        and all(formula_exact(value) for value in (top1, count, physical, control))
        and int(physical["association_extra_references_total"]) == int(control["association_extra_references_total"])
        and int(physical["association_physical_cost_units_total"]) == int(control["association_physical_cost_units_total"])
    )
    equal_cost_control = (
        physical["state_sha256"] == control["state_sha256"]
        and physical["action_counts"] == control["action_counts"]
        and int(control["modulation_proposed_retained"]) == 0
        and int(physical["modulation_proposed_retained"]) > 0
    )
    physical_effect = (
        physical["state_sha256"] != count["state_sha256"]
        and float(physical["association_physical_energy_total"]) > 0.0
    )
    return {
        "seed": int(record["seed"]),
        "health_ready_by_arm": health,
        "health_checks_by_arm": checks,
        "all_arms_turnover_ready": all(health.values()),
        "cost_count_contract_exact": count_contract,
        "equal_cost_no_modulation_world_exact": equal_cost_control,
        "physical_debit_changes_world_vs_count_only": physical_effect,
        "final_metrics_by_arm": {name: value["final_metrics"] for name, value in arms.items()},
        "physical_energy_total": float(physical["association_physical_energy_total"]),
        "extra_references_total": int(physical["association_extra_references_total"]),
    }


def assess(study_report: str | Path, *, output: str | Path, summary_output: str | Path | None = None) -> dict[str, Any]:
    path = Path(study_report).resolve()
    report = json.loads(path.read_text())
    if report.get("schema") != SCHEMA:
        raise ValueError("unsupported SG-04 turnover study schema")
    unsigned = dict(report); expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("SG-04 turnover study checksum mismatch")
    per_seed = [_seed(item) for item in report["seed_records"]]
    ready = sum(int(item["all_arms_turnover_ready"]) for item in per_seed)
    counts = all(item["cost_count_contract_exact"] for item in per_seed)
    controls = all(item["equal_cost_no_modulation_world_exact"] for item in per_seed)
    physical_effect = all(item["physical_debit_changes_world_vs_count_only"] for item in per_seed)
    passed = ready == 3 and counts and controls and physical_effect
    status = (
        "qualified-multi-history-fact-read-physical-debit-turnover-health-current-equal-fact-semantics"
        if passed else "sg04-multi-history-fact-read-turnover-health-not-qualified"
    )
    assessment = {
        "schema": ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": passed,
        "status": status,
        "study_sha256": expected,
        "seed_count": len(per_seed),
        "seeds": [item["seed"] for item in per_seed],
        "turnover_contract": {
            "required_ready_seed_count": 3,
            "ready_seed_count": ready,
            "all_arms_ready_in_all_sources": ready == 3,
            "cost_count_contract_exact": counts,
            "equal_cost_no_modulation_control_exact": controls,
            "physical_debit_changes_world_vs_count_only": physical_effect,
            "real_birth_death_turnover": True,
            "shared_source_checkpoint_per_seed": True,
            "mutation_after_branch": False,
        },
        "physical_arm_ranges": {
            "final_alive": _q([float(x["final_metrics_by_arm"]["top2-physical"]["alive"]) for x in per_seed]),
            "cumulative_births_per_initial": _q([float(x["final_metrics_by_arm"]["top2-physical"]["cumulative_births_per_initial"]) for x in per_seed]),
            "mean_generation": _q([float(x["final_metrics_by_arm"]["top2-physical"]["mean_generation"]) for x in per_seed]),
            "founder_alive_fraction": _q([float(x["final_metrics_by_arm"]["top2-physical"]["founder_alive_fraction"]) for x in per_seed]),
            "extra_references_total": _q([float(x["extra_references_total"]) for x in per_seed]),
            "physical_energy_total": _q([x["physical_energy_total"] for x in per_seed]),
        },
        "per_seed": per_seed,
        "authorized_claims": [
            "the frozen 22-unit extra-history fact-read debit remains turnover-healthy in the three T18 independent sources under the current equal-fact top-2 runtime semantics",
            "the equal-cost no-modulation control isolates the physical debit from modulation content",
        ],
        "forbidden_claims": [
            "equal-fact normalization is scientifically selected or superior",
            "runtime top-2 or multi-head is authorized",
            "turnover health is fitness, cognitive value, retention value or natural selection",
        ],
        "next_stage": (
            "Independently qualify normalization placement without selecting from prior outcomes; runtime top-2 remains disabled."
            if passed else
            "Do not reduce the frozen debit after observation; redesign the preregistered turnover substrate or return to top-1."
        ),
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    _write_json(Path(output), assessment)
    if summary_output:
        Path(summary_output).write_text(
            "# SG-04 multi-history 物理读取成本长程周转资格\n\n"
            f"状态：`{status}`；通过 source：`{ready}/3`。\n",
            encoding="utf-8",
        )
    return assessment


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--study-report", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--summary-output")
    a = p.parse_args()
    result = assess(a.study_report, output=a.output, summary_output=a.summary_output)
    print(json.dumps({"passed": result["passed"], "status": result["status"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
