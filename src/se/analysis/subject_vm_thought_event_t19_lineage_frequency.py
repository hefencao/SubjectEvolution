"""Assess T19 shared-source physical-cost-mediated lineage-frequency audit."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t19_lineage_frequency import (
    ARMS,
    PHENOTYPES,
    SAFE_SCALE,
    T19_RECORD_SCHEMA,
    T19_STUDY_SCHEMA,
)
from .subject_vm_thought_event_t14_turnover import _health

T19_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t19-lineage-frequency-assessment-v1"


def _q(values: list[float]) -> dict[str, float]:
    x = np.asarray(values, dtype=np.float64)
    return {
        "min": float(np.min(x)),
        "median": float(np.median(x)),
        "max": float(np.max(x)),
    }


def _slope(costs: dict[str, int], frequencies: dict[str, float]) -> float:
    x = np.asarray([float(costs[name]) for name in PHENOTYPES], dtype=np.float64)
    y = np.asarray([float(frequencies[name]) for name in PHENOTYPES], dtype=np.float64)
    x = x - np.mean(x)
    denominator = float(np.sum(x * x))
    return 0.0 if denominator == 0.0 else float(np.sum(x * (y - np.mean(y))) / denominator)


def _seed(record: dict[str, Any]) -> dict[str, Any]:
    if record.get("schema") != T19_RECORD_SCHEMA:
        raise ValueError("unsupported T19 seed record schema")
    unsigned = dict(record)
    expected = unsigned.pop("record_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T19 seed record checksum mismatch")
    arms = record["arms"]
    if set(arms) != set(ARMS):
        raise ValueError("T19 arm set mismatch")
    health: dict[str, bool] = {}
    health_checks: dict[str, Any] = {}
    for arm, value in arms.items():
        health[arm], health_checks[arm] = _health(value)

    accounting = arms["accounting-only"]
    physical = arms["physical-heterogeneous"]
    zero = arms["zero-content-equal-cost-control"]
    no_recall = arms["no-recall-cost-matched-control"]
    equalized = arms["physical-equalized-total-cost-control"]

    content_controls_exact = (
        physical["physical_cost_units_total"]
        == zero["physical_cost_units_total"]
        == no_recall["physical_cost_units_total"]
        and abs(float(physical["physical_energy_total"]) - float(zero["physical_energy_total"])) <= 1e-12
        and abs(float(physical["physical_energy_total"]) - float(no_recall["physical_energy_total"])) <= 1e-12
        and physical["state_sha256"] == zero["state_sha256"] == no_recall["state_sha256"]
        and physical["action_counts"] == zero["action_counts"] == no_recall["action_counts"]
        and int(physical["thought_event_parent_links_total"]) > 0
        and int(no_recall["thought_event_parent_links_total"]) == 0
    )
    audit = equalized["equalized_cost_audit"]
    equal_total_exact = (
        int(equalized["physical_cost_units_total"]) == int(physical["physical_cost_units_total"])
        and abs(float(equalized["physical_energy_total"]) - float(physical["physical_energy_total"])) <= 1e-12
        and int(audit["reference_units_total"]) == int(audit["settled_units_total"])
        == int(physical["physical_cost_units_total"])
        and int(audit["maximum_per_row_unit_spread"]) <= 1
        and int(audit["ticks"]) == 480
    )

    costs = {k: int(v) for k, v in record["source_profile"]["phenotype_structure_cost_units"].items()}
    expected_cost_order = (
        costs["disabled"] < costs["low"] < costs["medium"] < costs["high-cross-region"]
    )
    initial_balance = all(
        len(record["source_profile"]["rows_by_phenotype"][name]) == 32
        for name in PHENOTYPES
    )
    final = {arm: value["final_metrics"] for arm, value in arms.items()}
    mean_cost_diffs = {
        "physical_minus_accounting": float(final["physical-heterogeneous"]["mean_founder_structure_cost_units"])
        - float(final["accounting-only"]["mean_founder_structure_cost_units"]),
        "physical_minus_equalized": float(final["physical-heterogeneous"]["mean_founder_structure_cost_units"])
        - float(final["physical-equalized-total-cost-control"]["mean_founder_structure_cost_units"]),
    }
    low_frequency_diffs = {
        "physical_minus_accounting": float(final["physical-heterogeneous"]["low_cost_combined_frequency"])
        - float(final["accounting-only"]["low_cost_combined_frequency"]),
        "physical_minus_equalized": float(final["physical-heterogeneous"]["low_cost_combined_frequency"])
        - float(final["physical-equalized-total-cost-control"]["low_cost_combined_frequency"]),
    }
    frequency_difference_vs_equalized = {
        name: float(final["physical-heterogeneous"]["phenotype_frequencies"][name])
        - float(final["physical-equalized-total-cost-control"]["phenotype_frequencies"][name])
        for name in PHENOTYPES
    }
    frequency_difference_vs_accounting = {
        name: float(final["physical-heterogeneous"]["phenotype_frequencies"][name])
        - float(final["accounting-only"]["phenotype_frequencies"][name])
        for name in PHENOTYPES
    }
    slope_vs_equalized = _slope(costs, frequency_difference_vs_equalized)
    slope_vs_accounting = _slope(costs, frequency_difference_vs_accounting)

    checkpoint_direction = []
    for index in range(4):
        p = physical["checkpoint_records"][index]
        e = equalized["checkpoint_records"][index]
        a = accounting["checkpoint_records"][index]
        checkpoint_direction.append({
            "tick": int(p["tick"]),
            "physical_mean_cost_minus_accounting": float(p["mean_founder_structure_cost_units"])
            - float(a["mean_founder_structure_cost_units"]),
            "physical_mean_cost_minus_equalized": float(p["mean_founder_structure_cost_units"])
            - float(e["mean_founder_structure_cost_units"]),
            "physical_low_frequency_minus_accounting": float(p["low_cost_combined_frequency"])
            - float(a["low_cost_combined_frequency"]),
            "physical_low_frequency_minus_equalized": float(p["low_cost_combined_frequency"])
            - float(e["low_cost_combined_frequency"]),
        })

    return {
        "seed": int(record["seed"]),
        "shared_checkpoint_sha256": record["shared_checkpoint_sha256"],
        "health_ready_by_arm": health,
        "health_checks_by_arm": health_checks,
        "all_arms_turnover_ready": all(health.values()),
        "content_and_no_recall_controls_exact": content_controls_exact,
        "equal_total_cost_control_exact": equal_total_exact,
        "initial_phenotype_balance_exact": initial_balance,
        "phenotype_structure_cost_order_strict": expected_cost_order,
        "phenotype_structure_cost_units": costs,
        "final_metrics_by_arm": final,
        "mean_cost_differences": mean_cost_diffs,
        "low_cost_frequency_differences": low_frequency_diffs,
        "frequency_difference_vs_equalized": frequency_difference_vs_equalized,
        "frequency_difference_vs_accounting": frequency_difference_vs_accounting,
        "cost_response_slope_vs_equalized": slope_vs_equalized,
        "cost_response_slope_vs_accounting": slope_vs_accounting,
        "checkpoint_direction": checkpoint_direction,
        "physical_energy_total": float(physical["physical_energy_total"]),
        "equalized_energy_total": float(equalized["physical_energy_total"]),
    }


def assess(
    study_report: str | Path,
    *,
    output: str | Path,
    summary_output: str | Path | None = None,
) -> dict[str, Any]:
    path = Path(study_report).expanduser().resolve()
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("schema") != T19_STUDY_SCHEMA:
        raise ValueError("unsupported T19 study schema")
    unsigned = dict(report)
    expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T19 study checksum mismatch")
    per_seed = [_seed(record) for record in report["seed_records"]]

    turnover_ready = all(item["all_arms_turnover_ready"] for item in per_seed)
    controls_exact = all(
        item["content_and_no_recall_controls_exact"]
        and item["equal_total_cost_control_exact"]
        and item["initial_phenotype_balance_exact"]
        and item["phenotype_structure_cost_order_strict"]
        for item in per_seed
    )
    mean_vs_accounting = [item["mean_cost_differences"]["physical_minus_accounting"] for item in per_seed]
    mean_vs_equalized = [item["mean_cost_differences"]["physical_minus_equalized"] for item in per_seed]
    low_vs_accounting = [item["low_cost_frequency_differences"]["physical_minus_accounting"] for item in per_seed]
    low_vs_equalized = [item["low_cost_frequency_differences"]["physical_minus_equalized"] for item in per_seed]
    slopes_accounting = [item["cost_response_slope_vs_accounting"] for item in per_seed]
    slopes_equalized = [item["cost_response_slope_vs_equalized"] for item in per_seed]

    direction_seed_count = sum(
        int(
            item["mean_cost_differences"]["physical_minus_accounting"] < 0.0
            and item["mean_cost_differences"]["physical_minus_equalized"] < 0.0
            and item["low_cost_frequency_differences"]["physical_minus_accounting"] > 0.0
            and item["low_cost_frequency_differences"]["physical_minus_equalized"] > 0.0
            and item["cost_response_slope_vs_accounting"] < 0.0
            and item["cost_response_slope_vs_equalized"] < 0.0
        )
        for item in per_seed
    )
    repeated_checkpoint_support = all(
        sum(
            int(
                point["physical_mean_cost_minus_equalized"] < 0.0
                and point["physical_low_frequency_minus_equalized"] > 0.0
            )
            for point in item["checkpoint_direction"]
        ) >= 2
        for item in per_seed
    )
    response_observed = bool(
        direction_seed_count >= 2
        and float(np.median(mean_vs_accounting)) < 0.0
        and float(np.median(mean_vs_equalized)) < 0.0
        and float(np.median(low_vs_accounting)) > 0.0
        and float(np.median(low_vs_equalized)) > 0.0
        and float(np.median(slopes_accounting)) < 0.0
        and float(np.median(slopes_equalized)) < 0.0
        and repeated_checkpoint_support
    )
    passed = bool(turnover_ready and controls_exact and response_observed)
    status = (
        "qualified-shared-source-physical-cost-mediated-lineage-frequency-response"
        if passed
        else "t19-lineage-frequency-response-not-qualified"
    )

    assessment: dict[str, Any] = {
        "schema": T19_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "study_report": path.name,
        "study_sha256": expected,
        "seed_count": len(per_seed),
        "seeds": [item["seed"] for item in per_seed],
        "passed": passed,
        "status": status,
        "turnover_and_control_contract": {
            "all_arms_ready_in_all_sources": turnover_ready,
            "content_and_no_recall_controls_exact": all(
                item["content_and_no_recall_controls_exact"] for item in per_seed
            ),
            "equal_total_cost_control_exact": all(
                item["equal_total_cost_control_exact"] for item in per_seed
            ),
            "balanced_four_phenotype_founders": all(
                item["initial_phenotype_balance_exact"] for item in per_seed
            ),
            "strict_cost_order": all(
                item["phenotype_structure_cost_order_strict"] for item in per_seed
            ),
            "replicated_safe_scale": SAFE_SCALE,
            "branch_mutation_enabled": False,
        },
        "lineage_frequency_response": {
            "direction_complete_seed_count": direction_seed_count,
            "required_direction_seed_count": 2,
            "repeated_checkpoint_support_in_every_seed": repeated_checkpoint_support,
            "final_mean_structure_cost_physical_minus_accounting": _q(mean_vs_accounting),
            "final_mean_structure_cost_physical_minus_equalized": _q(mean_vs_equalized),
            "final_low_cost_frequency_physical_minus_accounting": _q(low_vs_accounting),
            "final_low_cost_frequency_physical_minus_equalized": _q(low_vs_equalized),
            "cost_response_slope_vs_accounting": _q(slopes_accounting),
            "cost_response_slope_vs_equalized": _q(slopes_equalized),
            "experimental_physical_cost_mediated_response_observed": response_observed,
            "natural_selection_claim_authorized": False,
            "ecological_fitness_claim_authorized": False,
            "cognitive_advantage_claim_authorized": False,
        },
        "per_seed": per_seed,
        "authorized_claims": [
            "phenotype-balanced founder lineages can show a reproducible frequency response under the replicated safe physical recall-cost scale",
            "the response can be separated from recalled content and from equal total population debit using shared-source controls",
            "the measured response is an experimental physical-cost-mediated demographic effect",
        ],
        "forbidden_claims": [
            "natural selection discovered a useful recall structure",
            "lower physical cost is cognitive value or ecological adaptation",
            "lineage-frequency change proves semantic memory, reasoning or language",
            "the safe scale or observed response is universal across environments",
        ],
        "next_stage": (
            "T20 replicate the T19 lineage-frequency response on new independent sources before any ecological selection wording"
            if passed
            else
            "T20 diagnose the missing or source-specific lineage-frequency response without changing the frozen safe scale or health gate"
        ),
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    _write_json(Path(output), assessment)
    if summary_output is not None:
        Path(summary_output).write_text(
            "# ThoughtEvent T19 共享 source 成本介导谱系频率审计\n\n"
            f"状态：`{status}`\n\n"
            f"满足完整方向合同的 source：`{direction_seed_count}/3`。"
            "本研究只审计冻结安全尺度下的实验性物理成本介导人口响应；"
            "不授权自然选择、适应度或认知价值解释。\n",
            encoding="utf-8",
        )
    return assessment


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    result = assess(
        args.study_report,
        output=args.output,
        summary_output=args.summary_output,
    )
    print(json.dumps({"passed": result["passed"], "status": result["status"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
