"""Assessment for T27 bounded REPRODUCE-row world-trajectory bridge."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t27_bounded_strategy_world_bridge import (
    ARMS,
    HEALTH_CHECKPOINTS,
    T27_RECORD_SCHEMA,
    T27_STUDY_SCHEMA,
)
from .subject_vm_thought_event_t14_turnover import _health

T27_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t27-bounded-strategy-world-bridge-assessment-v1"


def _observation_map(arm: dict[str, Any]) -> dict[int, dict[str, Any]]:
    return {int(item["branch_tick"]): item for item in arm["observations"]}


def _health_ready(arm: dict[str, Any]) -> tuple[bool, list[dict[str, Any]]]:
    return _health({"checkpoint_records": arm["checkpoint_records"]})


def _delta(left: list[int], right: list[int]) -> list[int]:
    return [int(a) - int(b) for a, b in zip(left, right, strict=True)]


def _seed(record: dict[str, Any]) -> dict[str, Any]:
    if record.get("schema") != T27_RECORD_SCHEMA:
        raise ValueError("unsupported T27 seed record schema")
    unsigned = dict(record)
    expected = unsigned.pop("record_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T27 seed record checksum mismatch")
    arms = record["arms"]
    if set(arms) != set(ARMS):
        raise ValueError("T27 arm set mismatch")
    no = arms["no-intervention"]
    sham = arms["sham-zero-dose"]
    targeted = arms["bounded-donor-direction"]
    equal = arms["equal-dose-orthogonal-control"]
    health: dict[str, bool] = {}
    health_checks: dict[str, list[dict[str, Any]]] = {}
    for arm, value in arms.items():
        health[arm], health_checks[arm] = _health_ready(value)
    no_obs = _observation_map(no)
    sham_obs = _observation_map(sham)
    targeted_obs = _observation_map(targeted)
    equal_obs = _observation_map(equal)
    if tuple(sorted(no_obs)) != tuple(sorted(sham_obs)):
        raise ValueError("T27 no/sham observation schedule mismatch")
    no_sham_exact = bool(
        no["state_sha256"] == sham["state_sha256"]
        and no["action_counts"] == sham["action_counts"]
        and no["physical_cost_units_total"] == sham["physical_cost_units_total"]
        and abs(float(no["physical_energy_total"]) - float(sham["physical_energy_total"])) <= 1e-12
        and all(
            no_obs[tick]["world_state_sha256"] == sham_obs[tick]["world_state_sha256"]
            and no_obs[tick]["action_counts_since_branch"] == sham_obs[tick]["action_counts_since_branch"]
            for tick in no_obs
        )
    )
    target_audit = targeted["intervention_audit"]
    equal_audit = equal["intervention_audit"]
    dose_exact = bool(
        0.0 < float(targeted["realized_dose_l2"]) <= 0.08 + 1e-8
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
        and int(target_audit["target_reproduction_eligible_exposures"]) > 0
        and int(equal_audit["target_lineage_entity_exposures"]) > 0
        and int(equal_audit["target_reproduction_eligible_exposures"]) > 0
        and float(target_audit["mean_absolute_probability_shift"]) > 0.0
        and float(equal_audit["mean_absolute_probability_shift"]) > 0.0
    )
    targeted_action_change = int(target_audit["same_state_action_change_count"]) > 0
    equal_action_change = int(equal_audit["same_state_action_change_count"]) > 0
    targeted_divergence_ticks = [
        tick
        for tick in sorted(no_obs)
        if targeted_obs[tick]["world_state_sha256"] != no_obs[tick]["world_state_sha256"]
    ]
    equal_divergence_ticks = [
        tick
        for tick in sorted(no_obs)
        if equal_obs[tick]["world_state_sha256"] != no_obs[tick]["world_state_sha256"]
    ]
    targeted_world_divergence = bool(targeted_divergence_ticks)
    equal_world_divergence = bool(equal_divergence_ticks)
    donor_probability_dominates = bool(
        float(target_audit["mean_absolute_probability_shift"])
        > float(equal_audit["mean_absolute_probability_shift"]) + 1e-15
    )
    donor_action_change_dominates = bool(
        int(target_audit["same_state_action_change_count"])
        > int(equal_audit["same_state_action_change_count"])
    )
    final_tick = max(no_obs)
    no_final = no_obs[final_tick]
    targeted_final = targeted_obs[final_tick]
    equal_final = equal_obs[final_tick]
    return {
        "seed": int(record["seed"]),
        "source_panel": record["source_panel"],
        "selected_group": record["target"]["selected_group"],
        "anchor_lineage_id": int(record["target"]["anchor_lineage_id"]),
        "strategy_donor_lineage_id": int(record["target"]["strategy_donor_lineage_id"]),
        "all_arms_turnover_ready": all(health.values()),
        "health_ready_by_arm": health,
        "health_checks_by_arm": health_checks,
        "no_intervention_and_sham_exact": no_sham_exact,
        "equal_l2_dose_exact": dose_exact,
        "intervention_runtime_exact": intervention_exact,
        "target_lineage_reachable": reachable,
        "targeted_same_state_action_changed": targeted_action_change,
        "equal_dose_same_state_action_changed": equal_action_change,
        "targeted_world_trajectory_diverged": targeted_world_divergence,
        "equal_dose_world_trajectory_diverged": equal_world_divergence,
        "targeted_first_divergence_branch_tick": (
            int(targeted_divergence_ticks[0]) if targeted_divergence_ticks else None
        ),
        "equal_dose_first_divergence_branch_tick": (
            int(equal_divergence_ticks[0]) if equal_divergence_ticks else None
        ),
        "donor_direction_probability_response_exceeds_equal_dose": donor_probability_dominates,
        "donor_direction_action_change_exceeds_equal_dose": donor_action_change_dominates,
        "realized_dose_l2": float(targeted["realized_dose_l2"]),
        "targeted_intervention_audit": target_audit,
        "equal_dose_intervention_audit": equal_audit,
        "final_world_effect_vs_no_intervention": {
            "targeted_alive_delta": int(targeted_final["alive"]) - int(no_final["alive"]),
            "equal_dose_alive_delta": int(equal_final["alive"]) - int(no_final["alive"]),
            "targeted_birth_delta": int(targeted_final["births_total"]) - int(no_final["births_total"]),
            "equal_dose_birth_delta": int(equal_final["births_total"]) - int(no_final["births_total"]),
            "targeted_death_delta": int(targeted_final["deaths_total"]) - int(no_final["deaths_total"]),
            "equal_dose_death_delta": int(equal_final["deaths_total"]) - int(no_final["deaths_total"]),
            "targeted_action_count_delta": _delta(
                targeted_final["action_counts_since_branch"],
                no_final["action_counts_since_branch"],
            ),
            "equal_dose_action_count_delta": _delta(
                equal_final["action_counts_since_branch"],
                no_final["action_counts_since_branch"],
            ),
            "targeted_target_lineage_alive_delta": int(targeted_final["target_lineage"]["alive"])
            - int(no_final["target_lineage"]["alive"]),
            "equal_dose_target_lineage_alive_delta": int(equal_final["target_lineage"]["alive"])
            - int(no_final["target_lineage"]["alive"]),
        },
    }


def _range(values: list[float]) -> dict[str, float]:
    x = np.asarray(values, dtype=np.float64)
    return {
        "minimum": float(np.min(x)),
        "median": float(np.median(x)),
        "maximum": float(np.max(x)),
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
    if report.get("schema") != T27_STUDY_SCHEMA:
        raise ValueError("unsupported T27 study schema")
    if report.get("project_version") != __version__:
        raise ValueError("T27 study project version mismatch")
    unsigned = dict(report)
    expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T27 study checksum mismatch")
    registry_path = Path(target_registry).expanduser().resolve()
    if report["target_registry_sha256"] != __import__("hashlib").sha256(registry_path.read_bytes()).hexdigest():
        raise ValueError("T27 target registry file checksum mismatch")
    per_seed = [_seed(record) for record in report["seed_records"]]
    required = report["qualification_thresholds"]
    health_count = sum(int(item["all_arms_turnover_ready"]) for item in per_seed)
    control_count = sum(
        int(
            item["no_intervention_and_sham_exact"]
            and item["equal_l2_dose_exact"]
            and item["intervention_runtime_exact"]
        )
        for item in per_seed
    )
    reachable_count = sum(int(item["target_lineage_reachable"]) for item in per_seed)
    action_change_count = sum(int(item["targeted_same_state_action_changed"]) for item in per_seed)
    world_divergence_count = sum(int(item["targeted_world_trajectory_diverged"]) for item in per_seed)
    probability_dominance_count = sum(
        int(item["donor_direction_probability_response_exceeds_equal_dose"])
        for item in per_seed
    )
    action_dominance_count = sum(
        int(item["donor_direction_action_change_exceeds_equal_dose"])
        for item in per_seed
    )
    preconditions = bool(
        health_count == len(per_seed)
        and control_count == int(required["required_control_exact_seed_count"])
        and reachable_count == int(required["required_reachable_seed_count"])
    )
    bridge = bool(
        preconditions
        and action_change_count >= int(required["required_same_state_action_change_seed_count"])
        and world_divergence_count >= int(required["required_world_trajectory_divergence_seed_count"])
    )
    direction_specific = bool(
        bridge
        and probability_dominance_count
        >= int(required["required_donor_direction_probability_dominance_seed_count"])
    )
    passed = bridge
    if not preconditions:
        status = "t27-bounded-strategy-world-bridge-precondition-failed"
    elif not bridge:
        status = "t27-bounded-strategy-probability-response-did-not-bridge-world-trajectory"
    elif direction_specific:
        status = "qualified-bounded-reproduce-row-world-trajectory-bridge-direction-specific"
    else:
        status = "qualified-bounded-reproduce-row-world-trajectory-bridge-dose-generic"
    target_shifts = [
        float(item["targeted_intervention_audit"]["mean_absolute_probability_shift"])
        for item in per_seed
    ]
    equal_shifts = [
        float(item["equal_dose_intervention_audit"]["mean_absolute_probability_shift"])
        for item in per_seed
    ]
    assessment: dict[str, Any] = {
        "schema": T27_ASSESSMENT_SCHEMA,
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
        "turnover_and_control_contract": {
            "all_arms_ready_seed_count": health_count,
            "control_exact_seed_count": control_count,
            "target_reachable_seed_count": reachable_count,
            "no_intervention_sham_exact_in_all_sources": control_count == len(per_seed),
            "equal_l2_orthogonal_control_used": True,
            "genotype_writeback": False,
            "offspring_inheritance": False,
            "physical_recall_cost_scale": report["physical_recall_cost_scale"],
        },
        "world_trajectory_bridge": {
            "same_state_action_change_seed_count": action_change_count,
            "world_trajectory_divergence_seed_count": world_divergence_count,
            "donor_direction_probability_dominance_seed_count": probability_dominance_count,
            "donor_direction_action_change_dominance_seed_count": action_dominance_count,
            "bridge_qualified": bridge,
            "direction_specificity_qualified": direction_specific,
            "targeted_probability_shift_range": _range(target_shifts),
            "equal_dose_probability_shift_range": _range(equal_shifts),
            "intervention_window_ticks": 120,
            "followup_window_ticks": 120,
        },
        "per_seed": per_seed,
        "authorized_claims": (
            [
                "a bounded transient REPRODUCE-row intervention changes same-state sampled actions and reaches world trajectories in the pre-registered majority of shared sources",
                "the donor direction produces a larger direct probability response than the equal-L2 orthogonal control in the pre-registered majority of sources",
                "the intervention is confined to one strategy action row and is restored before lifecycle inheritance",
            ]
            if direction_specific
            else [
                "a bounded transient REPRODUCE-row intervention changes same-state sampled actions and reaches world trajectories in the pre-registered majority of shared sources",
                "world-trajectory bridging is qualified but donor-direction specificity over an equal-L2 orthogonal perturbation is not qualified",
                "the intervention is confined to one strategy action row and is restored before lifecycle inheritance",
            ]
            if bridge
            else [
                "bounded REPRODUCE-row probability responses and their exact shared-source controls were measured",
                "only source-level bridge indicators marked true in the assessment are supported",
            ]
        ),
        "forbidden_claims": [
            "the bounded transient intervention is an inherited mutation or evolved trait",
            "world-trajectory divergence establishes natural selection or ecological fitness",
            "REPRODUCE-row response is subjective reproductive intent or cognitive value",
            "240 ticks establish stable long-horizon demographic advantage",
            "the donor strategy is universally better across sources",
        ],
        "next_stage": (
            "T28 run a frozen 480-tick local long-horizon replication of the qualified T27 bridge with the same targets, dose and controls, reporting persistence after intervention washout"
            if bridge
            else
            "T28 pre-register a dose or exposure qualification panel without changing the T27 source panel, targets or equal-dose control after observing the failed bridge boundary"
        ),
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    _write_json(Path(output), assessment)
    if summary_output is not None:
        text = (
            "# ThoughtEvent T27 有界 REPRODUCE-row 世界轨迹桥接\n\n"
            f"状态：`{status}`\n\n"
            f"同状态 action 改变 source：`{action_change_count}/{len(per_seed)}`；"
            f"world trajectory divergence source：`{world_divergence_count}/{len(per_seed)}`；"
            f"donor-direction probability dominance：`{probability_dominance_count}/{len(per_seed)}`。\n\n"
            "该结论只描述瞬时单行策略干预是否进入实际 action/world；不构成遗传、自然选择、适应度或认知意图证据。\n"
        )
        Path(summary_output).write_text(text, encoding="utf-8")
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
