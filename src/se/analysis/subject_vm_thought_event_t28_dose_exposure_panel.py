"""Assessment for T28 bounded REPRODUCE-row dose/exposure panel."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t28_dose_exposure_panel import (
    BASELINE_ARMS,
    DOSE_ARMS,
    DOSE_PANEL,
    T28_RECORD_SCHEMA,
    T28_STUDY_SCHEMA,
)
from .subject_vm_thought_event_t14_turnover import _health

T28_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t28-dose-exposure-panel-assessment-v1"


def _observation_map(arm: dict[str, Any]) -> dict[int, dict[str, Any]]:
    return {int(item["branch_tick"]): item for item in arm["observations"]}


def _health_ready(arm: dict[str, Any]) -> tuple[bool, list[dict[str, Any]]]:
    return _health({"checkpoint_records": arm["checkpoint_records"]})


def _range(values: list[float]) -> dict[str, float]:
    x = np.asarray(values, dtype=np.float64)
    return {
        "minimum": float(np.min(x)),
        "median": float(np.median(x)),
        "maximum": float(np.max(x)),
    }


def _baseline(record: dict[str, Any]) -> dict[str, Any]:
    arms = record["baseline_arms"]
    if set(arms) != set(BASELINE_ARMS):
        raise ValueError("T28 baseline arm set mismatch")
    no = arms["no-intervention"]
    sham = arms["sham-zero-dose"]
    no_ready, no_checks = _health_ready(no)
    sham_ready, sham_checks = _health_ready(sham)
    no_obs = _observation_map(no)
    sham_obs = _observation_map(sham)
    schedule_exact = tuple(sorted(no_obs)) == tuple(sorted(sham_obs))
    exact = bool(
        schedule_exact
        and no["state_sha256"] == sham["state_sha256"]
        and no["action_counts"] == sham["action_counts"]
        and no["physical_cost_units_total"] == sham["physical_cost_units_total"]
        and abs(float(no["physical_energy_total"]) - float(sham["physical_energy_total"])) <= 1e-12
        and all(
            no_obs[tick]["world_state_sha256"] == sham_obs[tick]["world_state_sha256"]
            and no_obs[tick]["action_counts_since_branch"] == sham_obs[tick]["action_counts_since_branch"]
            for tick in no_obs
        )
    )
    sham_audit = sham["intervention_audit"]
    runtime_exact = bool(
        sham_audit["row_restored_exactly"]
        and sham_audit["non_target_policy_exact"]
        and sham_audit["only_reproduce_row_touched"]
        and int(sham_audit["same_state_action_change_count"]) == 0
        and float(sham_audit["configured_delta_l2"]) == 0.0
    )
    return {
        "health_ready": bool(no_ready and sham_ready),
        "health_checks": {
            "no-intervention": no_checks,
            "sham-zero-dose": sham_checks,
        },
        "no_intervention_and_sham_exact": exact,
        "sham_runtime_exact": runtime_exact,
        "no_observations": no_obs,
    }


def _dose(
    record: dict[str, Any],
    dose_record: dict[str, Any],
    baseline: dict[str, Any],
) -> dict[str, Any]:
    requested = float(dose_record["requested_dose_l2"])
    arms = dose_record["arms"]
    if set(arms) != set(DOSE_ARMS):
        raise ValueError("T28 dose arm set mismatch")
    targeted = arms["bounded-donor-direction"]
    equal = arms["equal-dose-orthogonal-control"]
    targeted_ready, targeted_checks = _health_ready(targeted)
    equal_ready, equal_checks = _health_ready(equal)
    target_audit = targeted["intervention_audit"]
    equal_audit = equal["intervention_audit"]
    dose_exact = bool(
        abs(float(targeted["requested_dose_l2"]) - requested) <= 1e-12
        and abs(float(equal["requested_dose_l2"]) - requested) <= 1e-12
        and abs(float(targeted["realized_dose_l2"]) - requested) <= 1e-6
        and abs(float(equal["realized_dose_l2"]) - requested) <= 1e-6
        and abs(float(targeted["realized_dose_l2"]) - float(equal["realized_dose_l2"])) <= 1e-7
        and abs(float(targeted["donor_equal_dose_cosine"])) <= 1e-6
        and abs(float(target_audit["configured_delta_l2"]) - float(equal_audit["configured_delta_l2"])) <= 1e-7
    )
    intervention_exact = bool(
        target_audit["row_restored_exactly"]
        and equal_audit["row_restored_exactly"]
        and target_audit["non_target_policy_exact"]
        and equal_audit["non_target_policy_exact"]
        and target_audit["only_reproduce_row_touched"]
        and equal_audit["only_reproduce_row_touched"]
        and targeted["freeze_genotype"]
        and equal["freeze_genotype"]
        and targeted["transient_policy_time_only"]
        and equal["transient_policy_time_only"]
    )
    reachable = bool(
        int(target_audit["target_lineage_entity_exposures"]) > 0
        and int(equal_audit["target_lineage_entity_exposures"]) > 0
        and int(target_audit["target_reproduction_eligible_exposures"]) > 0
        and int(equal_audit["target_reproduction_eligible_exposures"]) > 0
        and float(target_audit["mean_absolute_probability_shift"]) > 0.0
        and float(equal_audit["mean_absolute_probability_shift"]) > 0.0
    )
    no_obs = baseline["no_observations"]
    targeted_obs = _observation_map(targeted)
    equal_obs = _observation_map(equal)
    if tuple(sorted(targeted_obs)) != tuple(sorted(no_obs)) or tuple(sorted(equal_obs)) != tuple(sorted(no_obs)):
        raise ValueError("T28 dose observation schedule mismatch")
    target_divergence_ticks = [
        tick for tick in sorted(no_obs)
        if targeted_obs[tick]["world_state_sha256"] != no_obs[tick]["world_state_sha256"]
    ]
    equal_divergence_ticks = [
        tick for tick in sorted(no_obs)
        if equal_obs[tick]["world_state_sha256"] != no_obs[tick]["world_state_sha256"]
    ]
    target_changes = int(target_audit["same_state_action_change_count"])
    equal_changes = int(equal_audit["same_state_action_change_count"])
    target_eligible = int(target_audit["target_reproduction_eligible_exposures"])
    equal_eligible = int(equal_audit["target_reproduction_eligible_exposures"])
    return {
        "seed": int(record["seed"]),
        "source_panel": record["source_panel"],
        "selected_group": record["target"]["selected_group"],
        "requested_dose_l2": requested,
        "realized_dose_l2": float(targeted["realized_dose_l2"]),
        "all_dose_arms_turnover_ready": bool(targeted_ready and equal_ready),
        "health_checks_by_arm": {
            "bounded-donor-direction": targeted_checks,
            "equal-dose-orthogonal-control": equal_checks,
        },
        "equal_l2_dose_exact": dose_exact,
        "intervention_runtime_exact": intervention_exact,
        "target_lineage_reachable": reachable,
        "targeted_same_state_action_change_count": target_changes,
        "equal_dose_same_state_action_change_count": equal_changes,
        "targeted_same_state_action_changed": target_changes > 0,
        "equal_dose_same_state_action_changed": equal_changes > 0,
        "targeted_action_crossing_rate": float(target_changes / target_eligible) if target_eligible else 0.0,
        "equal_dose_action_crossing_rate": float(equal_changes / equal_eligible) if equal_eligible else 0.0,
        "targeted_world_trajectory_diverged": bool(target_divergence_ticks),
        "equal_dose_world_trajectory_diverged": bool(equal_divergence_ticks),
        "targeted_first_divergence_branch_tick": int(target_divergence_ticks[0]) if target_divergence_ticks else None,
        "equal_dose_first_divergence_branch_tick": int(equal_divergence_ticks[0]) if equal_divergence_ticks else None,
        "donor_direction_probability_response_exceeds_equal_dose": bool(
            float(target_audit["mean_absolute_probability_shift"])
            > float(equal_audit["mean_absolute_probability_shift"]) + 1e-15
        ),
        "donor_direction_action_change_exceeds_equal_dose": target_changes > equal_changes,
        "targeted_intervention_audit": target_audit,
        "equal_dose_intervention_audit": equal_audit,
        "targeted_final_state_sha256": targeted["state_sha256"],
        "equal_dose_final_state_sha256": equal["state_sha256"],
    }


def _seed(record: dict[str, Any]) -> dict[str, Any]:
    if record.get("schema") != T28_RECORD_SCHEMA:
        raise ValueError("unsupported T28 seed record schema")
    unsigned = dict(record)
    expected = unsigned.pop("record_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T28 seed record checksum mismatch")
    baseline = _baseline(record)
    dose_records = record["dose_records"]
    if tuple(float(item["requested_dose_l2"]) for item in dose_records) != DOSE_PANEL:
        raise ValueError("T28 seed dose panel mismatch")
    return {
        "seed": int(record["seed"]),
        "source_panel": record["source_panel"],
        "selected_group": record["target"]["selected_group"],
        "anchor_lineage_id": int(record["target"]["anchor_lineage_id"]),
        "strategy_donor_lineage_id": int(record["target"]["strategy_donor_lineage_id"]),
        "baseline_health_ready": baseline["health_ready"],
        "no_intervention_and_sham_exact": baseline["no_intervention_and_sham_exact"],
        "sham_runtime_exact": baseline["sham_runtime_exact"],
        "dose_results": [
            _dose(record, item, baseline) for item in dose_records
        ],
    }


def assess(
    study_report: str | Path,
    *,
    target_registry: str | Path,
    output: str | Path,
    summary_output: str | Path | None = None,
) -> dict[str, Any]:
    path = Path(study_report).expanduser().resolve()
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("schema") != T28_STUDY_SCHEMA:
        raise ValueError("unsupported T28 study schema")
    if report.get("project_version") != __version__:
        raise ValueError("T28 study project version mismatch")
    unsigned = dict(report)
    expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T28 study checksum mismatch")
    registry_path = Path(target_registry).expanduser().resolve()
    if report["target_registry_sha256"] != hashlib.sha256(registry_path.read_bytes()).hexdigest():
        raise ValueError("T28 target registry file checksum mismatch")
    per_seed = [_seed(record) for record in report["seed_records"]]
    required = report["qualification_thresholds"]
    baseline_health_count = sum(int(item["baseline_health_ready"]) for item in per_seed)
    baseline_control_count = sum(int(
        item["no_intervention_and_sham_exact"] and item["sham_runtime_exact"]
    ) for item in per_seed)

    dose_summaries: list[dict[str, Any]] = []
    for index, dose in enumerate(DOSE_PANEL):
        values = [item["dose_results"][index] for item in per_seed]
        health_count = sum(int(v["all_dose_arms_turnover_ready"]) for v in values)
        exact_count = sum(int(v["equal_l2_dose_exact"] and v["intervention_runtime_exact"]) for v in values)
        reachable_count = sum(int(v["target_lineage_reachable"]) for v in values)
        action_count = sum(int(v["targeted_same_state_action_changed"]) for v in values)
        equal_action_count = sum(int(v["equal_dose_same_state_action_changed"]) for v in values)
        world_count = sum(int(v["targeted_world_trajectory_diverged"]) for v in values)
        equal_world_count = sum(int(v["equal_dose_world_trajectory_diverged"]) for v in values)
        probability_dominance_count = sum(int(v["donor_direction_probability_response_exceeds_equal_dose"]) for v in values)
        action_dominance_count = sum(int(v["donor_direction_action_change_exceeds_equal_dose"]) for v in values)
        preconditions = bool(
            baseline_health_count == len(per_seed)
            and baseline_control_count == int(required["required_control_exact_seed_count"])
            and health_count == len(per_seed)
            and exact_count == len(per_seed)
            and reachable_count == int(required["required_reachable_seed_count"])
        )
        bridge = bool(
            preconditions
            and action_count >= int(required["required_same_state_action_change_seed_count"])
            and world_count >= int(required["required_world_trajectory_divergence_seed_count"])
        )
        direction_specific = bool(
            bridge
            and probability_dominance_count >= int(required["required_donor_direction_probability_dominance_seed_count"])
            and action_dominance_count >= int(required["required_donor_direction_action_dominance_seed_count"])
        )
        target_shifts = [float(v["targeted_intervention_audit"]["mean_absolute_probability_shift"]) for v in values]
        equal_shifts = [float(v["equal_dose_intervention_audit"]["mean_absolute_probability_shift"]) for v in values]
        target_crossings = [int(v["targeted_same_state_action_change_count"]) for v in values]
        equal_crossings = [int(v["equal_dose_same_state_action_change_count"]) for v in values]
        dose_summaries.append({
            "requested_dose_l2": float(dose),
            "health_ready_seed_count": health_count,
            "control_exact_seed_count": exact_count,
            "target_reachable_seed_count": reachable_count,
            "targeted_action_crossing_seed_count": action_count,
            "equal_dose_action_crossing_seed_count": equal_action_count,
            "targeted_world_divergence_seed_count": world_count,
            "equal_dose_world_divergence_seed_count": equal_world_count,
            "donor_direction_probability_dominance_seed_count": probability_dominance_count,
            "donor_direction_action_dominance_seed_count": action_dominance_count,
            "bridge_qualified": bridge,
            "direction_specificity_qualified": direction_specific,
            "targeted_probability_shift_range": _range(target_shifts),
            "equal_dose_probability_shift_range": _range(equal_shifts),
            "targeted_action_crossing_count_range": _range([float(v) for v in target_crossings]),
            "equal_dose_action_crossing_count_range": _range([float(v) for v in equal_crossings]),
            "per_seed": values,
        })

    qualified = [item for item in dose_summaries if item["bridge_qualified"]]
    lowest = qualified[0] if qualified else None
    passed = lowest is not None
    direction_specific = bool(lowest and lowest["direction_specificity_qualified"])
    if baseline_health_count != len(per_seed) or baseline_control_count != len(per_seed):
        status = "t28-dose-panel-baseline-precondition-failed"
    elif not passed:
        status = "t28-no-bounded-dose-qualified-categorical-world-bridge"
    elif direction_specific:
        status = "qualified-bounded-reproduce-row-dose-boundary-direction-specific"
    else:
        status = "qualified-bounded-reproduce-row-dose-boundary-dose-generic"
    lowest_dose = float(lowest["requested_dose_l2"]) if lowest else None
    lower_failed = [
        float(item["requested_dose_l2"])
        for item in dose_summaries
        if lowest_dose is not None and float(item["requested_dose_l2"]) < lowest_dose and not item["bridge_qualified"]
    ]
    assessment: dict[str, Any] = {
        "schema": T28_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "study_report": path.name,
        "study_sha256": expected,
        "target_registry": registry_path.name,
        "target_registry_sha256": report["target_registry_sha256"],
        "seed_count": len(per_seed),
        "seeds": [item["seed"] for item in per_seed],
        "source_panels": report["source_panels"],
        "passed": passed,
        "status": status,
        "baseline_contract": {
            "health_ready_seed_count": baseline_health_count,
            "control_exact_seed_count": baseline_control_count,
            "no_intervention_sham_exact_in_all_sources": baseline_control_count == len(per_seed),
        },
        "dose_panel_contract": {
            "dose_panel_l2": list(DOSE_PANEL),
            "global_feasible_l2_lower_bound": report["global_feasible_l2_lower_bound"],
            "lowest_qualified_bridge_dose_l2": lowest_dose,
            "lower_failed_doses_l2": lower_failed,
            "direction_specificity_at_lowest_qualified_dose": direction_specific,
            "dose_added_after_outcomes": False,
            "intervention_window_ticks": 120,
            "followup_window_ticks": 0,
        },
        "dose_summaries": dose_summaries,
        "per_seed": per_seed,
        "authorized_claims": (
            [
                "the lowest preregistered bounded REPRODUCE-row dose marked qualified changes same-state sampled actions and reaches world trajectories in the frozen source majority",
                "the qualified donor direction exceeds the equal-L2 orthogonal control under both probability and action-crossing criteria",
                "the intervention remains transient, non-inherited and confined to one strategy row",
            ]
            if direction_specific
            else [
                "the lowest preregistered bounded REPRODUCE-row dose marked qualified changes same-state sampled actions and reaches world trajectories in the frozen source majority",
                "the world bridge is dose-qualified but donor-direction specificity over the equal-L2 orthogonal control is not qualified",
                "the intervention remains transient, non-inherited and confined to one strategy row",
            ]
            if passed
            else [
                "the complete preregistered bounded dose panel and exact controls were measured",
                "only dose-level crossing and divergence indicators marked true are supported",
            ]
        ),
        "forbidden_claims": [
            "the qualified dose is an evolved mutation or inherited trait",
            "categorical action crossing establishes natural selection or ecological fitness",
            "REPRODUCE-row crossing is subjective reproductive intent or cognitive value",
            "120 ticks establish persistent demographic advantage",
            "a higher untested dose may be inferred from the observed panel",
        ],
        "next_stage": (
            "T29 run the frozen qualified dose in a 480-tick local washout and persistence replication with unchanged targets and controls"
            if passed
            else
            "T29 audit exact categorical draw margins and bounded crossing feasibility before any new pulse or intervention design; do not append doses to the frozen T28 panel"
        ),
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    _write_json(Path(output), assessment)
    if summary_output is not None:
        lines = [
            "# ThoughtEvent T28 有界 REPRODUCE-row 剂量/暴露资格面板",
            "",
            f"状态：`{status}`",
            "",
        ]
        for item in dose_summaries:
            lines.append(
                f"- L2 `{item['requested_dose_l2']}`：action crossing "
                f"`{item['targeted_action_crossing_seed_count']}/6`，world divergence "
                f"`{item['targeted_world_divergence_seed_count']}/6`，"
                f"bridge=`{item['bridge_qualified']}`。"
            )
        lines.extend([
            "",
            "该结果只资格化冻结剂量下的 action/world bridge；不构成遗传、自然选择、适应度或认知意图证据。",
            "",
        ])
        Path(summary_output).write_text("\n".join(lines), encoding="utf-8")
    return assessment


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--target-registry", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    result = assess(
        args.study_report,
        target_registry=args.target_registry,
        output=args.output,
        summary_output=args.summary_output,
    )
    print(json.dumps({"passed": result["passed"], "status": result["status"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
