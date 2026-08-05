"""Assess T20 dense temporal onset and stability of lineage-frequency response."""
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
)
from ..experiments.subject_vm_thought_event_t20_temporal_stability import (
    HEALTH_CHECKPOINTS,
    MINIMUM_TERMINAL_SUPPORT_POINTS,
    OBSERVATION_TICKS,
    T20_RECORD_SCHEMA,
    T20_STUDY_SCHEMA,
)
from .subject_vm_thought_event_t14_turnover import _health

T20_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t20-temporal-stability-assessment-v1"


def _q(values: list[float]) -> dict[str, float]:
    x = np.asarray(values, dtype=np.float64)
    return {"min": float(np.min(x)), "median": float(np.median(x)), "max": float(np.max(x))}


def _slope(costs: dict[str, int], frequencies: dict[str, float]) -> float:
    x = np.asarray([float(costs[name]) for name in PHENOTYPES], dtype=np.float64)
    y = np.asarray([float(frequencies[name]) for name in PHENOTYPES], dtype=np.float64)
    x = x - np.mean(x)
    denominator = float(np.sum(x * x))
    return 0.0 if denominator == 0.0 else float(np.sum(x * (y - np.mean(y))) / denominator)


def _terminal_true_count(values: list[bool]) -> int:
    count = 0
    for value in reversed(values):
        if not value:
            break
        count += 1
    return count


def _longest_true_count(values: list[bool]) -> int:
    best = 0
    current = 0
    for value in values:
        current = current + 1 if value else 0
        best = max(best, current)
    return best


def _first_tick(ticks: list[int], values: list[bool]) -> int | None:
    for tick, value in zip(ticks, values, strict=True):
        if value:
            return int(tick)
    return None


def _phase(branch_tick: int | None) -> str | None:
    if branch_tick is None:
        return None
    if branch_tick <= 160:
        return "early"
    if branch_tick <= 320:
        return "middle"
    return "late"


def _seed(record: dict[str, Any]) -> dict[str, Any]:
    if record.get("schema") != T20_RECORD_SCHEMA:
        raise ValueError("unsupported T20 seed record schema")
    unsigned = dict(record)
    expected = unsigned.pop("record_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T20 seed record checksum mismatch")
    arms = record["arms"]
    if set(arms) != set(ARMS):
        raise ValueError("T20 arm set mismatch")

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
        and int(audit["reference_units_total"])
        == int(audit["settled_units_total"])
        == int(physical["physical_cost_units_total"])
        and int(audit["maximum_per_row_unit_spread"]) <= 1
        and int(audit["ticks"]) == 480
    )

    costs = {k: int(v) for k, v in record["source_profile"]["phenotype_structure_cost_units"].items()}
    strict_cost_order = costs["disabled"] < costs["low"] < costs["medium"] < costs["high-cross-region"]
    initial_balance = all(
        len(record["source_profile"]["rows_by_phenotype"][name]) == 32
        for name in PHENOTYPES
    )

    observations = {
        arm: {int(item["branch_tick"]): item for item in value["observation_records"]}
        for arm, value in arms.items()
    }
    for arm, by_tick in observations.items():
        if tuple(sorted(by_tick)) != OBSERVATION_TICKS:
            raise ValueError(f"T20 observation schedule mismatch for {arm}")

    trajectory: list[dict[str, Any]] = []
    complete_support: list[bool] = []
    equalized_support: list[bool] = []
    accounting_support: list[bool] = []
    for branch_tick in OBSERVATION_TICKS:
        p = observations["physical-heterogeneous"][branch_tick]
        e = observations["physical-equalized-total-cost-control"][branch_tick]
        a = observations["accounting-only"][branch_tick]
        mean_vs_a = float(p["mean_founder_structure_cost_units"]) - float(a["mean_founder_structure_cost_units"])
        mean_vs_e = float(p["mean_founder_structure_cost_units"]) - float(e["mean_founder_structure_cost_units"])
        low_vs_a = float(p["low_cost_combined_frequency"]) - float(a["low_cost_combined_frequency"])
        low_vs_e = float(p["low_cost_combined_frequency"]) - float(e["low_cost_combined_frequency"])
        freq_vs_a = {
            name: float(p["phenotype_frequencies"][name]) - float(a["phenotype_frequencies"][name])
            for name in PHENOTYPES
        }
        freq_vs_e = {
            name: float(p["phenotype_frequencies"][name]) - float(e["phenotype_frequencies"][name])
            for name in PHENOTYPES
        }
        slope_a = _slope(costs, freq_vs_a)
        slope_e = _slope(costs, freq_vs_e)
        support_a = mean_vs_a < 0.0 and low_vs_a > 0.0 and slope_a < 0.0
        support_e = mean_vs_e < 0.0 and low_vs_e > 0.0 and slope_e < 0.0
        complete = support_a and support_e
        accounting_support.append(bool(support_a))
        equalized_support.append(bool(support_e))
        complete_support.append(bool(complete))
        trajectory.append({
            "branch_tick": int(branch_tick),
            "simulation_tick": int(p["tick"]),
            "physical_mean_cost_minus_accounting": mean_vs_a,
            "physical_mean_cost_minus_equalized": mean_vs_e,
            "physical_low_frequency_minus_accounting": low_vs_a,
            "physical_low_frequency_minus_equalized": low_vs_e,
            "cost_response_slope_vs_accounting": slope_a,
            "cost_response_slope_vs_equalized": slope_e,
            "direction_vs_accounting": bool(support_a),
            "direction_vs_equalized": bool(support_e),
            "complete_direction": bool(complete),
            "physical_alive": int(p["alive"]),
            "physical_births_per_initial": float(p["cumulative_births_per_initial"]),
            "physical_mean_generation": float(p["mean_generation"]),
            "physical_founder_alive_fraction": float(p["founder_alive_fraction"]),
        })

    onset = _first_tick(list(OBSERVATION_TICKS), complete_support)
    terminal_points = _terminal_true_count(complete_support)
    longest_points = _longest_true_count(complete_support)
    reversals = sum(
        int(previous and not current)
        for previous, current in zip(complete_support, complete_support[1:])
    )
    post_onset_non_support = 0
    if onset is not None:
        start = list(OBSERVATION_TICKS).index(onset)
        post_onset_non_support = sum(int(not value) for value in complete_support[start + 1 :])
    stable = terminal_points >= MINIMUM_TERMINAL_SUPPORT_POINTS

    return {
        "seed": int(record["seed"]),
        "shared_checkpoint_sha256": record["shared_checkpoint_sha256"],
        "health_ready_by_arm": health,
        "health_checks_by_arm": health_checks,
        "all_arms_turnover_ready": all(health.values()),
        "content_and_no_recall_controls_exact": content_controls_exact,
        "equal_total_cost_control_exact": equal_total_exact,
        "initial_phenotype_balance_exact": initial_balance,
        "phenotype_structure_cost_order_strict": strict_cost_order,
        "phenotype_structure_cost_units": costs,
        "trajectory": trajectory,
        "first_complete_direction_branch_tick": onset,
        "first_complete_direction_phase": _phase(onset),
        "terminal_consecutive_support_points": terminal_points,
        "terminal_support_span_ticks": max(0, (terminal_points - 1) * 40),
        "longest_consecutive_support_points": longest_points,
        "complete_direction_reversal_count": reversals,
        "post_onset_non_support_point_count": post_onset_non_support,
        "final_complete_direction": bool(complete_support[-1]),
        "terminal_stability_contract_met": stable,
        "accounting_direction_points": sum(int(value) for value in accounting_support),
        "equalized_direction_points": sum(int(value) for value in equalized_support),
        "complete_direction_points": sum(int(value) for value in complete_support),
    }


def assess(
    study_report: str | Path,
    *,
    output: str | Path,
    summary_output: str | Path | None = None,
) -> dict[str, Any]:
    path = Path(study_report).expanduser().resolve()
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("schema") != T20_STUDY_SCHEMA:
        raise ValueError("unsupported T20 study schema")
    unsigned = dict(report)
    expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T20 study checksum mismatch")
    per_seed = [_seed(record) for record in report["seed_records"]]

    turnover_ready = all(item["all_arms_turnover_ready"] for item in per_seed)
    controls_exact = all(
        item["content_and_no_recall_controls_exact"]
        and item["equal_total_cost_control_exact"]
        and item["initial_phenotype_balance_exact"]
        and item["phenotype_structure_cost_order_strict"]
        for item in per_seed
    )
    final_direction_seed_count = sum(int(item["final_complete_direction"]) for item in per_seed)
    stable_seed_count = sum(int(item["terminal_stability_contract_met"]) for item in per_seed)
    temporal_stability_qualified = bool(
        turnover_ready
        and controls_exact
        and final_direction_seed_count == len(per_seed)
        and stable_seed_count == len(per_seed)
    )
    passed = temporal_stability_qualified
    status = (
        "qualified-temporally-stable-physical-cost-mediated-lineage-frequency-response"
        if passed
        else "t20-temporal-stability-not-qualified"
    )

    onset_values = [
        int(item["first_complete_direction_branch_tick"])
        for item in per_seed
        if item["first_complete_direction_branch_tick"] is not None
    ]
    assessment: dict[str, Any] = {
        "schema": T20_ASSESSMENT_SCHEMA,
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
            "dense_observations_are_read_only": True,
            "health_checkpoints": list(HEALTH_CHECKPOINTS),
        },
        "temporal_stability": {
            "observation_ticks": list(OBSERVATION_TICKS),
            "observation_interval_ticks": 40,
            "minimum_terminal_support_points": MINIMUM_TERMINAL_SUPPORT_POINTS,
            "minimum_terminal_support_span_ticks": (MINIMUM_TERMINAL_SUPPORT_POINTS - 1) * 40,
            "final_complete_direction_seed_count": final_direction_seed_count,
            "terminal_stability_seed_count": stable_seed_count,
            "terminal_stability_required_seed_count": len(per_seed),
            "first_complete_direction_tick_range": (
                _q([float(value) for value in onset_values]) if onset_values else None
            ),
            "temporal_stability_qualified": temporal_stability_qualified,
            "natural_selection_claim_authorized": False,
            "ecological_fitness_claim_authorized": False,
            "cognitive_advantage_claim_authorized": False,
        },
        "per_seed": per_seed,
        "authorized_claims": [
            "dense read-only observations locate the onset, reversal and terminal persistence of the experimental physical-cost-mediated demographic direction",
            "the trajectory is separated from recalled content and equal total population debit under shared-source controls",
            "a temporally stable response requires a pre-registered terminal 120-tick support window in every source",
        ],
        "forbidden_claims": [
            "natural selection discovered a useful recall structure",
            "a terminal or transient frequency direction is cognitive value or ecological adaptation",
            "lineage-frequency trajectory proves semantic memory, reasoning or language",
            "early opposing observations may be deleted or ignored after seeing the final state",
        ],
        "next_stage": (
            "T21 replicate the temporally stable lineage-frequency response on new sources before ecological-selection wording"
            if passed
            else
            "T21 audit source-specific turnover phase and demographic noise underlying the missing terminal stability without changing the safe scale, sources or health gate"
        ),
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    _write_json(Path(output), assessment)
    if summary_output is not None:
        lines = [
            "# ThoughtEvent T20 成本介导谱系频率时序稳定性审计",
            "",
            f"- 状态：`{status}`",
            f"- 期末方向完整 source：`{final_direction_seed_count}/{len(per_seed)}`",
            f"- 满足期末连续 120 tick 稳定窗口的 source：`{stable_seed_count}/{len(per_seed)}`",
            "",
            "密集观察只用于定位出现时点、反转与连续窗口；不授权自然选择、适应度或认知价值解释。",
            "",
        ]
        Path(summary_output).write_text("\n".join(lines), encoding="utf-8")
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
