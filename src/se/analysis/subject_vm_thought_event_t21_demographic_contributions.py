"""Assess T21 phenotype-specific demographic contribution audit."""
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
from ..experiments.subject_vm_thought_event_t20_temporal_stability import OBSERVATION_TICKS
from ..experiments.subject_vm_thought_event_t21_demographic_contributions import (
    T21_RECORD_SCHEMA,
    T21_STUDY_SCHEMA,
)
from .subject_vm_thought_event_t14_turnover import _health
from .subject_vm_thought_event_t20_temporal_stability import _slope

T21_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t21-demographic-contributions-assessment-v1"
LOW = ("disabled", "low")
HIGH = ("medium", "high-cross-region")


def _sum(values: dict[str, int], names: tuple[str, ...]) -> int:
    return sum(int(values[name]) for name in names)


def _q(values: list[float]) -> dict[str, float]:
    x = np.asarray(values, dtype=np.float64)
    return {"min": float(np.min(x)), "median": float(np.median(x)), "max": float(np.max(x))}


def _controls(arms: dict[str, Any]) -> tuple[bool, bool]:
    physical = arms["physical-heterogeneous"]
    zero = arms["zero-content-equal-cost-control"]
    no_recall = arms["no-recall-cost-matched-control"]
    equalized = arms["physical-equalized-total-cost-control"]
    content_exact = (
        physical["physical_cost_units_total"]
        == zero["physical_cost_units_total"]
        == no_recall["physical_cost_units_total"]
        and abs(float(physical["physical_energy_total"]) - float(zero["physical_energy_total"])) <= 1e-12
        and abs(float(physical["physical_energy_total"]) - float(no_recall["physical_energy_total"])) <= 1e-12
        and physical["state_sha256"] == zero["state_sha256"] == no_recall["state_sha256"]
        and physical["action_counts"] == zero["action_counts"] == no_recall["action_counts"]
        and int(physical["thought_event_parent_links_total"]) > 0
        and int(no_recall["thought_event_parent_links_total"]) == 0
        and physical["observation_records"] == zero["observation_records"] == no_recall["observation_records"]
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
    return content_exact, equal_total_exact


def _aggregate(record: dict[str, Any], key: str, names: tuple[str, ...]) -> int:
    return _sum(record[key], names)


def _direction(
    physical: dict[str, Any],
    control: dict[str, Any],
    costs: dict[str, int],
) -> bool:
    mean_delta = float(physical["mean_founder_structure_cost_units"]) - float(control["mean_founder_structure_cost_units"])
    low_delta = float(physical["low_cost_combined_frequency"]) - float(control["low_cost_combined_frequency"])
    freq_delta = {
        name: float(physical["phenotype_frequencies"][name]) - float(control["phenotype_frequencies"][name])
        for name in PHENOTYPES
    }
    return mean_delta < 0.0 and low_delta > 0.0 and _slope(costs, freq_delta) < 0.0


def _flow_delta(
    physical: dict[str, Any],
    control: dict[str, Any],
) -> dict[str, int]:
    p_birth_low = _aggregate(physical, "interval_births_by_phenotype", LOW)
    c_birth_low = _aggregate(control, "interval_births_by_phenotype", LOW)
    p_death_low = _aggregate(physical, "interval_deaths_by_phenotype", LOW)
    c_death_low = _aggregate(control, "interval_deaths_by_phenotype", LOW)
    p_birth_high = _aggregate(physical, "interval_births_by_phenotype", HIGH)
    c_birth_high = _aggregate(control, "interval_births_by_phenotype", HIGH)
    p_death_high = _aggregate(physical, "interval_deaths_by_phenotype", HIGH)
    c_death_high = _aggregate(control, "interval_deaths_by_phenotype", HIGH)
    return {
        "low_birth_advantage": p_birth_low - c_birth_low,
        "low_survival_advantage": c_death_low - p_death_low,
        "high_birth_suppression": c_birth_high - p_birth_high,
        "high_mortality_excess": p_death_high - c_death_high,
        "low_net_growth_advantage": (p_birth_low - p_death_low) - (c_birth_low - c_death_low),
        "high_net_growth_deficit": (c_birth_high - c_death_high) - (p_birth_high - p_death_high),
    }


def _dominant(flow: dict[str, int]) -> str:
    keys = (
        "low_birth_advantage",
        "low_survival_advantage",
        "high_birth_suppression",
        "high_mortality_excess",
    )
    ranked = sorted(keys, key=lambda key: (abs(int(flow[key])), key), reverse=True)
    return ranked[0]


def _seed(
    record: dict[str, Any],
    *,
    expected_schema: str = T21_RECORD_SCHEMA,
) -> dict[str, Any]:
    if record.get("schema") != expected_schema:
        raise ValueError("unsupported demographic seed record schema")
    unsigned = dict(record)
    expected = unsigned.pop("record_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T21 seed record checksum mismatch")
    arms = record["arms"]
    if set(arms) != set(ARMS):
        raise ValueError("T21 arm set mismatch")

    health = {arm: _health(value)[0] for arm, value in arms.items()}
    content_exact, equal_total_exact = _controls(arms)
    costs = {name: int(value) for name, value in record["source_profile"]["phenotype_structure_cost_units"].items()}
    observations = {
        arm: {int(item["branch_tick"]): item for item in value["observation_records"]}
        for arm, value in arms.items()
    }
    for arm, by_tick in observations.items():
        if tuple(sorted(by_tick)) != OBSERVATION_TICKS:
            raise ValueError(f"T21 observation schedule mismatch for {arm}")

    reconstruction_exact = all(
        value.get("lifecycle_identity_reconstruction_exact") is True
        and all(
            all(item["cumulative_population_reconstruction_exact"].values())
            and all(item["interval_population_reconstruction_exact"].values())
            for item in value["observation_records"]
        )
        for value in arms.values()
    )

    trajectory: list[dict[str, Any]] = []
    complete: list[bool] = []
    transition_intervals: list[dict[str, Any]] = []
    previous_complete: bool | None = None
    for tick in OBSERVATION_TICKS:
        p = observations["physical-heterogeneous"][tick]
        a = observations["accounting-only"][tick]
        e = observations["physical-equalized-total-cost-control"][tick]
        support_a = _direction(p, a, costs)
        support_e = _direction(p, e, costs)
        is_complete = bool(support_a and support_e)
        flow_a = _flow_delta(p, a)
        flow_e = _flow_delta(p, e)
        row = {
            "branch_tick": int(tick),
            "complete_direction": is_complete,
            "direction_vs_accounting": support_a,
            "direction_vs_equalized": support_e,
            "flow_vs_accounting": flow_a,
            "flow_vs_equalized": flow_e,
            "dominant_flow_vs_accounting": _dominant(flow_a),
            "dominant_flow_vs_equalized": _dominant(flow_e),
            "physical_low_births": _aggregate(p, "interval_births_by_phenotype", LOW),
            "physical_low_deaths": _aggregate(p, "interval_deaths_by_phenotype", LOW),
            "physical_high_births": _aggregate(p, "interval_births_by_phenotype", HIGH),
            "physical_high_deaths": _aggregate(p, "interval_deaths_by_phenotype", HIGH),
            "physical_low_living_lineages": _aggregate(p, "living_lineages_by_phenotype", LOW),
            "physical_high_living_lineages": _aggregate(p, "living_lineages_by_phenotype", HIGH),
            "physical_low_expanded_lineages": _aggregate(p, "expanded_lineages_by_phenotype", LOW),
            "physical_high_expanded_lineages": _aggregate(p, "expanded_lineages_by_phenotype", HIGH),
            "physical_low_extinct_lineages": _aggregate(p, "extinct_founder_lineages_by_phenotype", LOW),
            "physical_high_extinct_lineages": _aggregate(p, "extinct_founder_lineages_by_phenotype", HIGH),
        }
        if previous_complete is not None and previous_complete != is_complete:
            transition_intervals.append({
                "branch_tick": int(tick),
                "from_complete_direction": previous_complete,
                "to_complete_direction": is_complete,
                "flow_vs_accounting": flow_a,
                "flow_vs_equalized": flow_e,
                "dominant_flow_vs_equalized": _dominant(flow_e),
            })
        previous_complete = is_complete
        complete.append(is_complete)
        trajectory.append(row)

    p_final = observations["physical-heterogeneous"][OBSERVATION_TICKS[-1]]
    a_final = observations["accounting-only"][OBSERVATION_TICKS[-1]]
    e_final = observations["physical-equalized-total-cost-control"][OBSERVATION_TICKS[-1]]
    final_flow_a = {
        "low_birth_advantage": _aggregate(p_final, "cumulative_births_by_phenotype", LOW) - _aggregate(a_final, "cumulative_births_by_phenotype", LOW),
        "low_survival_advantage": _aggregate(a_final, "cumulative_deaths_by_phenotype", LOW) - _aggregate(p_final, "cumulative_deaths_by_phenotype", LOW),
        "high_birth_suppression": _aggregate(a_final, "cumulative_births_by_phenotype", HIGH) - _aggregate(p_final, "cumulative_births_by_phenotype", HIGH),
        "high_mortality_excess": _aggregate(p_final, "cumulative_deaths_by_phenotype", HIGH) - _aggregate(a_final, "cumulative_deaths_by_phenotype", HIGH),
    }
    final_flow_e = {
        "low_birth_advantage": _aggregate(p_final, "cumulative_births_by_phenotype", LOW) - _aggregate(e_final, "cumulative_births_by_phenotype", LOW),
        "low_survival_advantage": _aggregate(e_final, "cumulative_deaths_by_phenotype", LOW) - _aggregate(p_final, "cumulative_deaths_by_phenotype", LOW),
        "high_birth_suppression": _aggregate(e_final, "cumulative_births_by_phenotype", HIGH) - _aggregate(p_final, "cumulative_births_by_phenotype", HIGH),
        "high_mortality_excess": _aggregate(p_final, "cumulative_deaths_by_phenotype", HIGH) - _aggregate(e_final, "cumulative_deaths_by_phenotype", HIGH),
    }
    transitions_explained = all(
        any(int(value) != 0 for value in item["flow_vs_equalized"].values())
        or any(int(value) != 0 for value in item["flow_vs_accounting"].values())
        for item in transition_intervals
    )
    return {
        "seed": int(record["seed"]),
        "shared_checkpoint_sha256": record["shared_checkpoint_sha256"],
        "all_arms_turnover_ready": all(health.values()),
        "health_ready_by_arm": health,
        "content_and_no_recall_controls_exact": content_exact,
        "equal_total_cost_control_exact": equal_total_exact,
        "population_flow_reconstruction_exact": reconstruction_exact,
        "phenotype_structure_cost_units": costs,
        "trajectory": trajectory,
        "complete_direction_transition_count": len(transition_intervals),
        "transition_intervals": transition_intervals,
        "all_transitions_have_observed_demographic_flow_difference": transitions_explained,
        "final_cumulative_flow_vs_accounting": final_flow_a,
        "final_cumulative_flow_vs_equalized": final_flow_e,
        "final_dominant_flow_vs_accounting": _dominant(final_flow_a),
        "final_dominant_flow_vs_equalized": _dominant(final_flow_e),
        "final_lineage_state": {
            "physical_low_living_lineages": _aggregate(p_final, "living_lineages_by_phenotype", LOW),
            "equalized_low_living_lineages": _aggregate(e_final, "living_lineages_by_phenotype", LOW),
            "physical_high_extinct_lineages": _aggregate(p_final, "extinct_founder_lineages_by_phenotype", HIGH),
            "equalized_high_extinct_lineages": _aggregate(e_final, "extinct_founder_lineages_by_phenotype", HIGH),
            "physical_low_expanded_lineages": _aggregate(p_final, "expanded_lineages_by_phenotype", LOW),
            "equalized_low_expanded_lineages": _aggregate(e_final, "expanded_lineages_by_phenotype", LOW),
        },
    }


def assess(
    study_report: str | Path,
    *,
    output: str | Path,
    summary_output: str | Path | None = None,
) -> dict[str, Any]:
    path = Path(study_report).expanduser().resolve()
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("schema") != T21_STUDY_SCHEMA:
        raise ValueError("unsupported T21 study schema")
    unsigned = dict(report)
    expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T21 study checksum mismatch")
    per_seed = [_seed(record) for record in report["seed_records"]]

    turnover_ready = all(item["all_arms_turnover_ready"] for item in per_seed)
    controls_exact = all(
        item["content_and_no_recall_controls_exact"]
        and item["equal_total_cost_control_exact"]
        for item in per_seed
    )
    reconstruction_exact = all(item["population_flow_reconstruction_exact"] for item in per_seed)
    transitions_present = all(item["complete_direction_transition_count"] >= 1 for item in per_seed)
    transitions_explained = all(
        item["all_transitions_have_observed_demographic_flow_difference"] for item in per_seed
    )
    passed = bool(
        turnover_ready
        and controls_exact
        and reconstruction_exact
        and transitions_present
        and transitions_explained
    )
    status = (
        "qualified-phenotype-specific-demographic-flow-decomposition-with-source-dependent-reversal-mechanisms"
        if passed
        else "t21-demographic-contribution-decomposition-not-qualified"
    )

    dominant_a = [item["final_dominant_flow_vs_accounting"] for item in per_seed]
    dominant_e = [item["final_dominant_flow_vs_equalized"] for item in per_seed]
    assessment: dict[str, Any] = {
        "schema": T21_ASSESSMENT_SCHEMA,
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
            "replicated_safe_scale": SAFE_SCALE,
            "branch_mutation_enabled": False,
        },
        "demographic_accounting_contract": {
            "birth_source": "committed BirthAllocationPlan",
            "death_source": "committed DeathEventPlan",
            "population_reconstruction_exact_in_all_arms": reconstruction_exact,
            "founder_and_descendant_deaths_separated": True,
            "lineage_extinction_and_expansion_recorded": True,
            "observation_ticks": list(OBSERVATION_TICKS),
            "all_sources_have_direction_transitions": transitions_present,
            "all_direction_transitions_have_measured_flow_differences": transitions_explained,
        },
        "cross_source_summary": {
            "transition_count_range": _q([
                float(item["complete_direction_transition_count"]) for item in per_seed
            ]),
            "final_dominant_flow_vs_accounting": dominant_a,
            "final_dominant_flow_vs_equalized": dominant_e,
            "one_universal_demographic_mechanism_observed": len(set(dominant_e)) == 1,
        },
        "per_seed": per_seed,
        "authorized_claims": [
            "phenotype-specific births, deaths, founder survival, descendant survival and lineage expansion/extinction are exactly reconstructed from committed lifecycle plans",
            "T20 direction reversals coincide with measured source-specific demographic-flow differences under shared-source controls",
            "the final low-cost direction can be decomposed into birth, survival, high-cost birth suppression and high-cost mortality components",
        ],
        "forbidden_claims": [
            "natural selection discovered a useful recall structure",
            "one demographic component is a universal ecological-fitness mechanism without independent replication",
            "birth/death decomposition establishes cognition, value, reasoning or language",
            "opposing intervals may be removed after inspecting the final state",
        ],
        "next_stage": (
            "T22 audit whether the source-specific birth/survival mechanisms replicate on independent sources before stable selection wording"
            if passed
            else
            "T22 repair demographic observability without changing scale, source, horizon or health gates"
        ),
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    _write_json(Path(output), assessment)
    if summary_output is not None:
        lines = [
            "# ThoughtEvent T21 phenotype-specific 人口流分解审计",
            "",
            f"- 状态：`{status}`",
            f"- 人口恒等式精确重建：`{reconstruction_exact}`",
            f"- 所有方向反转均有实测人口流差异：`{transitions_explained}`",
            f"- 跨 source 单一主导机制：`{len(set(dominant_e)) == 1}`",
            "",
            "该结果只分解 birth/death/survival 与 lineage flow，不授权自然选择、适应度或认知价值解释。",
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
