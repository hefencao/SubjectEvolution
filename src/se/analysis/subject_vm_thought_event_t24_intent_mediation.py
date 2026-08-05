"""Assessment for T24 eligible-state and reproduction-intent mediation."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_eligible_policy_mediation import OBSERVER_SCHEMA
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t19_lineage_frequency import ARMS, PHENOTYPES, SAFE_SCALE
from ..experiments.subject_vm_thought_event_t23_exposure_normalized_hazards import T21_PANEL, T22_PANEL
from ..experiments.subject_vm_thought_event_t24_intent_mediation import (
    T24_RECORD_SCHEMA,
    T24_STUDY_SCHEMA,
)
from .subject_vm_thought_event_t14_turnover import _health
from .subject_vm_thought_event_t21_demographic_contributions import HIGH, LOW, _controls

T24_ASSESSMENT_SCHEMA = "se-subject-vm-thought-event-t24-intent-mediation-assessment-v1"

_STATE_FIELDS = (
    "beginning_energy",
    "policy_energy",
    "energy_requirement",
    "policy_energy_margin_ratio",
    "beginning_fertility",
    "policy_fertility_feature",
    "age",
    "generation",
    "local_resource",
    "scarcity",
    "resource_store_total",
    "reproduction_probability",
    "reproduction_logit_margin",
)
_CELL_VALUE_FIELDS = {
    "count",
    "reproduction_probability_sum",
    "policy_selected_reproduce_count",
    "final_intent_reproduce_count",
}


def _sum_phenotype(observer: dict[str, Any], names: tuple[str, ...]) -> dict[str, Any]:
    result = {
        "eligible_count": 0,
        "beginning_eligible_count": 0,
        "beginning_to_policy_lost_count": 0,
        "beginning_to_policy_gained_count": 0,
        "policy_selected_reproduce_count": 0,
        "final_intent_reproduce_count": 0,
        "reproduction_probability_sum": 0.0,
        "reproduction_probability_squared_sum": 0.0,
        "state_sum": {name: 0.0 for name in _STATE_FIELDS},
        "state_squared_sum": {name: 0.0 for name in _STATE_FIELDS},
    }
    for phenotype in names:
        source = observer["by_phenotype"][phenotype]
        for key in (
            "eligible_count",
            "beginning_eligible_count",
            "beginning_to_policy_lost_count",
            "beginning_to_policy_gained_count",
            "policy_selected_reproduce_count",
            "final_intent_reproduce_count",
        ):
            result[key] += int(source[key])
        for key in (
            "reproduction_probability_sum",
            "reproduction_probability_squared_sum",
        ):
            result[key] += float(source[key])
        for field in _STATE_FIELDS:
            result["state_sum"][field] += float(source["state_sum"][field])
            result["state_squared_sum"][field] += float(
                source["state_squared_sum"][field]
            )
    return result


def _mean_and_sd(total: float, squared: float, count: int) -> dict[str, float]:
    if count <= 0:
        raise ValueError("T24 formal eligible-state denominator must be positive")
    mean = float(total / count)
    variance = max(float(squared / count - mean * mean), 0.0)
    return {"mean": mean, "sd": float(np.sqrt(variance))}


def _group_summary(observer: dict[str, Any], names: tuple[str, ...]) -> dict[str, Any]:
    value = _sum_phenotype(observer, names)
    count = int(value["eligible_count"])
    result = {
        "eligible_count": count,
        "policy_selected_reproduce_count": int(
            value["policy_selected_reproduce_count"]
        ),
        "final_intent_reproduce_count": int(value["final_intent_reproduce_count"]),
        "policy_selected_reproduce_rate": float(
            value["policy_selected_reproduce_count"] / count
        ),
        "final_intent_reproduce_rate": float(
            value["final_intent_reproduce_count"] / count
        ),
        "mean_reproduction_probability": float(
            value["reproduction_probability_sum"] / count
        ),
        "state": {},
    }
    for field in _STATE_FIELDS:
        result["state"][field] = _mean_and_sd(
            value["state_sum"][field],
            value["state_squared_sum"][field],
            count,
        )
    return result


def _cell_map(
    observer: dict[str, Any],
    field: str,
    names: tuple[str, ...],
) -> dict[tuple[Any, ...], tuple[int, float, int]]:
    result: dict[tuple[Any, ...], tuple[int, float, int]] = {}
    for item in observer[field]:
        if item["phenotype"] not in names:
            continue
        key = tuple(
            item[name]
            for name in sorted(set(item) - _CELL_VALUE_FIELDS)
        )
        result[key] = (
            int(item["count"]),
            float(item["reproduction_probability_sum"]),
            int(item["final_intent_reproduce_count"]),
        )
    return result


def _decompose_cells(
    physical: dict[tuple[Any, ...], tuple[int, float, int]],
    equalized: dict[tuple[Any, ...], tuple[int, float, int]],
) -> dict[str, Any]:
    np_total = sum(value[0] for value in physical.values())
    ne_total = sum(value[0] for value in equalized.values())
    if np_total <= 0 or ne_total <= 0:
        raise ValueError("T24 formal cell decomposition requires eligible exposure")
    common = set(physical) & set(equalized)
    physical_only = set(physical) - common
    equalized_only = set(equalized) - common
    composition = 0.0
    within = 0.0
    for key in common:
        np_cell, sp_cell, _ = physical[key]
        ne_cell, se_cell, _ = equalized[key]
        wp = np_cell / np_total
        we = ne_cell / ne_total
        qp = sp_cell / np_cell
        qe = se_cell / ne_cell
        composition += (wp - we) * qe
        within += wp * (qp - qe)
    exclusive = sum(
        physical[key][1] / np_total for key in physical_only
    ) - sum(equalized[key][1] / ne_total for key in equalized_only)
    physical_mean = sum(value[1] for value in physical.values()) / np_total
    equalized_mean = sum(value[1] for value in equalized.values()) / ne_total
    total = physical_mean - equalized_mean
    residual = total - composition - within - exclusive
    return {
        "physical_eligible_count": int(np_total),
        "equalized_eligible_count": int(ne_total),
        "physical_mean_probability": float(physical_mean),
        "equalized_mean_probability": float(equalized_mean),
        "total_probability_difference": float(total),
        "common_composition_component": float(composition),
        "within_common_cell_propensity_component": float(within),
        "exclusive_support_component": float(exclusive),
        "reconstruction_residual": float(residual),
        "common_cell_count": len(common),
        "physical_common_exposure_fraction": float(
            sum(physical[key][0] for key in common) / np_total
        ),
        "equalized_common_exposure_fraction": float(
            sum(equalized[key][0] for key in common) / ne_total
        ),
        "physical_only_cell_count": len(physical_only),
        "equalized_only_cell_count": len(equalized_only),
    }


def _observer_exact(observer: dict[str, Any]) -> bool:
    if observer.get("schema") != OBSERVER_SCHEMA:
        return False
    exact = observer["exactness"]
    return bool(
        observer["observed_ticks"] == 480
        and exact["active_alignment_exact"]
        and exact["policy_reproduction_mask_is_authoritative"]
        and exact["policy_selected_matches_final_intent"]
        and exact["finite_probability_payload"]
        and float(exact["maximum_selected_probability_error"]) <= 1e-6
        and float(exact["maximum_probability_row_sum_error"]) <= 1e-12
    )


def _observer_controls_exact(arms: dict[str, Any]) -> bool:
    keys = (
        "physical-heterogeneous",
        "zero-content-equal-cost-control",
        "no-recall-cost-matched-control",
    )
    values = [arms[key]["eligible_policy_observer"] for key in keys]
    return all(value == values[0] for value in values[1:])


def _intent_split(physical: dict[str, Any], equalized: dict[str, Any]) -> dict[str, float]:
    intent_difference = (
        physical["final_intent_reproduce_rate"]
        - equalized["final_intent_reproduce_rate"]
    )
    probability_difference = (
        physical["mean_reproduction_probability"]
        - equalized["mean_reproduction_probability"]
    )
    sampling = intent_difference - probability_difference
    return {
        "intent_rate_difference": float(intent_difference),
        "mean_probability_difference": float(probability_difference),
        "categorical_sampling_residual_difference": float(sampling),
        "reconstruction_residual": float(
            intent_difference - probability_difference - sampling
        ),
    }


def _dominant_component(
    decomposition: dict[str, Any], intent_split: dict[str, float]
) -> str:
    values = {
        "common_state_lineage_composition": abs(
            float(decomposition["common_composition_component"])
        ),
        "within_registered_lineage_state_propensity": abs(
            float(decomposition["within_common_cell_propensity_component"])
        ),
        "exclusive_state_support": abs(
            float(decomposition["exclusive_support_component"])
        ),
        "categorical_sampling_residual": abs(
            float(intent_split["categorical_sampling_residual_difference"])
        ),
    }
    if max(values.values(), default=0.0) <= 1e-15:
        return "none"
    return max(values, key=lambda key: (values[key], key))


def _seed(record: dict[str, Any]) -> dict[str, Any]:
    if record.get("schema") != T24_RECORD_SCHEMA:
        raise ValueError("unsupported T24 seed record schema")
    unsigned = dict(record)
    expected = unsigned.pop("record_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T24 seed record checksum mismatch")
    arms = record["arms"]
    if set(arms) != set(ARMS):
        raise ValueError("T24 arm set mismatch")
    health = {arm: _health(value)[0] for arm, value in arms.items()}
    content_exact, equal_total_exact = _controls(arms)
    observer_exact = all(
        _observer_exact(value["eligible_policy_observer"])
        for value in arms.values()
    )
    observer_controls_exact = _observer_controls_exact(arms)
    physical_observer = arms["physical-heterogeneous"]["eligible_policy_observer"]
    equalized_observer = arms["physical-equalized-total-cost-control"][
        "eligible_policy_observer"
    ]
    groups: dict[str, Any] = {}
    for label, names in (("low", LOW), ("high", HIGH)):
        physical_summary = _group_summary(physical_observer, names)
        equalized_summary = _group_summary(equalized_observer, names)
        lineage = _decompose_cells(
            _cell_map(physical_observer, "lineage_cells", names),
            _cell_map(equalized_observer, "lineage_cells", names),
        )
        state = _decompose_cells(
            _cell_map(physical_observer, "state_cells", names),
            _cell_map(equalized_observer, "state_cells", names),
        )
        lineage_state = _decompose_cells(
            _cell_map(physical_observer, "lineage_state_cells", names),
            _cell_map(equalized_observer, "lineage_state_cells", names),
        )
        split = _intent_split(physical_summary, equalized_summary)
        state_differences = {
            field: float(
                physical_summary["state"][field]["mean"]
                - equalized_summary["state"][field]["mean"]
            )
            for field in _STATE_FIELDS
        }
        groups[label] = {
            "physical": physical_summary,
            "equalized": equalized_summary,
            "state_mean_differences": state_differences,
            "intent_probability_split": split,
            "lineage_decomposition": lineage,
            "coarse_state_decomposition": state,
            "lineage_state_decomposition": lineage_state,
            "dominant_registered_component": _dominant_component(
                lineage_state, split
            ),
        }
    exactness = physical_observer["exactness"]
    return {
        "seed": int(record["seed"]),
        "source_panel": record["source_panel"],
        "shared_checkpoint_sha256": record["shared_checkpoint_sha256"],
        "all_arms_turnover_ready": all(health.values()),
        "health_ready_by_arm": health,
        "content_and_no_recall_controls_exact": content_exact,
        "equal_total_cost_control_exact": equal_total_exact,
        "eligible_policy_observer_exact": observer_exact,
        "policy_observer_content_controls_exact": observer_controls_exact,
        "dedicated_reproduction_cooldown_state_available": bool(
            physical_observer["dedicated_reproduction_cooldown_state_available"]
        ),
        "subject_vm_logit_nonzero_count": int(
            exactness["subject_vm_logit_nonzero_count"]
        ),
        "knowledge_logit_nonzero_count": int(
            exactness["knowledge_logit_nonzero_count"]
        ),
        "groups": groups,
    }


def assess(
    study_report: str | Path,
    *,
    output: str | Path,
    summary_output: str | Path | None = None,
) -> dict[str, Any]:
    report_path = Path(study_report).expanduser().resolve()
    report = json.loads(report_path.read_text(encoding="utf-8"))
    if report.get("schema") != T24_STUDY_SCHEMA:
        raise ValueError("unsupported T24 study report schema")
    if report.get("project_version") != __version__:
        raise ValueError("T24 study project version mismatch")
    unsigned = dict(report)
    expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T24 study report checksum mismatch")
    per_seed = [_seed(record) for record in report["seed_records"]]
    if tuple(item["seed"] for item in per_seed) != T21_PANEL + T22_PANEL:
        raise ValueError("T24 source panel ordering changed")

    controls_ready = all(
        item["all_arms_turnover_ready"]
        and item["content_and_no_recall_controls_exact"]
        and item["equal_total_cost_control_exact"]
        for item in per_seed
    )
    observer_ready = all(
        item["eligible_policy_observer_exact"]
        and item["policy_observer_content_controls_exact"]
        for item in per_seed
    )
    all_decompositions = [
        item["groups"][group]["lineage_state_decomposition"]
        for item in per_seed
        for group in ("low", "high")
    ]
    maximum_residual = max(
        abs(float(value["reconstruction_residual"]))
        for value in all_decompositions
    )
    minimum_common_physical = min(
        float(value["physical_common_exposure_fraction"])
        for value in all_decompositions
    )
    minimum_common_equalized = min(
        float(value["equalized_common_exposure_fraction"])
        for value in all_decompositions
    )
    common_support_ready = (
        minimum_common_physical >= 0.25 and minimum_common_equalized >= 0.25
    )
    passed = bool(
        controls_ready
        and observer_ready
        and maximum_residual <= 1e-12
        and common_support_ready
    )

    dominant = Counter(
        item["groups"][group]["dominant_registered_component"]
        for item in per_seed
        for group in ("low", "high")
    )
    probability_direction_matches_intent = sum(
        int(
            np.sign(
                item["groups"][group]["intent_probability_split"][
                    "mean_probability_difference"
                ]
            )
            == np.sign(
                item["groups"][group]["intent_probability_split"][
                    "intent_rate_difference"
                ]
            )
        )
        for item in per_seed
        for group in ("low", "high")
    )
    probability_larger_than_sampling = sum(
        int(
            abs(
                item["groups"][group]["intent_probability_split"][
                    "mean_probability_difference"
                ]
            )
            >= abs(
                item["groups"][group]["intent_probability_split"][
                    "categorical_sampling_residual_difference"
                ]
            )
        )
        for item in per_seed
        for group in ("low", "high")
    )
    subject_vm_logits_nonzero = sum(
        item["subject_vm_logit_nonzero_count"] for item in per_seed
    )
    knowledge_logits_nonzero = sum(
        item["knowledge_logit_nonzero_count"] for item in per_seed
    )
    status = (
        "qualified-eligible-state-and-reproduction-propensity-mediation-audit"
        if passed
        else "t24-eligible-state-mediation-not-qualified"
    )
    assessment: dict[str, Any] = {
        "schema": T24_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "study_report": report_path.name,
        "study_sha256": report["study_sha256"],
        "seed_count": len(per_seed),
        "seeds": [item["seed"] for item in per_seed],
        "source_panels": report["source_panels"],
        "passed": passed,
        "status": status,
        "turnover_and_control_contract": {
            "all_arms_ready_in_all_sources": controls_ready,
            "content_and_no_recall_controls_exact": all(
                item["content_and_no_recall_controls_exact"] for item in per_seed
            ),
            "policy_observer_content_controls_exact": all(
                item["policy_observer_content_controls_exact"] for item in per_seed
            ),
            "equal_total_cost_control_exact": all(
                item["equal_total_cost_control_exact"] for item in per_seed
            ),
            "replicated_safe_scale": SAFE_SCALE,
            "branch_mutation_enabled": False,
        },
        "policy_probability_observer_contract": {
            "full_masked_reproduction_probability_recorded": True,
            "sampled_body_action_recorded": True,
            "final_intent_recorded": True,
            "observer_exact_in_all_arms": observer_ready,
            "dedicated_reproduction_cooldown_state_available": False,
            "subject_vm_logit_nonzero_count": int(subject_vm_logits_nonzero),
            "knowledge_logit_nonzero_count": int(knowledge_logits_nonzero),
        },
        "registered_mediation_contract": {
            "lineage_cells_recorded": True,
            "coarse_state_cells_recorded": True,
            "lineage_state_cells_recorded": True,
            "minimum_lineage_state_common_support_required": 0.25,
            "minimum_physical_common_support_observed": minimum_common_physical,
            "minimum_equalized_common_support_observed": minimum_common_equalized,
            "maximum_decomposition_reconstruction_residual": maximum_residual,
            "common_support_ready": common_support_ready,
            "coarse_strata_are_not_exact_causal_state_matching": True,
        },
        "cross_panel_mediation_result": {
            "seed_group_count": len(per_seed) * 2,
            "dominant_component_counts": dict(sorted(dominant.items())),
            "probability_direction_matches_sampled_intent_count": int(
                probability_direction_matches_intent
            ),
            "probability_component_at_least_sampling_residual_count": int(
                probability_larger_than_sampling
            ),
        },
        "per_seed": per_seed,
        "authorized_claims": [
            "full masked reproduction probability is reconstructed without changing runtime decisions",
            "sampled action residual is separated from mean policy probability difference",
            "lineage exposure, registered coarse eligible-state composition, within-cell propensity and exclusive support are reported separately",
            "the current runtime has no dedicated reproduction cooldown state",
        ],
        "forbidden_claims": [
            "REPRODUCE intent is a cognitive desire, preference or semantic intention",
            "coarse-stratum decomposition establishes causal mediation or natural selection",
            "physical recall phenotypes have universal ecological fitness or cognitive value",
            "unregistered state bins, source panels, safe scale, controls or horizon may be changed after inspecting T24 results",
        ],
        "next_stage": (
            "T25 audit the dominant T24 component with exact registered state intervention or matched-state replay under unchanged panels and controls"
            if passed
            else
            "T25 repair full-probability or common-support accounting without changing panels, scale, controls, horizon or bins"
        ),
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    _write_json(Path(output), assessment)
    if summary_output is not None:
        lines = [
            "# ThoughtEvent T24 eligible-state 与 reproduction propensity 中介审计",
            "",
            f"- 状态：`{status}`",
            f"- observer/control 精确：`{observer_ready and controls_ready}`",
            f"- 最低 lineage-state common support：`{min(minimum_common_physical, minimum_common_equalized):.6f}`",
            f"- dominant components：`{dict(sorted(dominant.items()))}`",
            f"- P(REPRODUCE) 与 sampled intent 同方向：`{probability_direction_matches_intent}/{len(per_seed) * 2}`",
            "",
            "该结果只分解可观测状态、lineage composition、完整 action probability 与 sampled action；不授权自然选择、认知意图或适应度解释。",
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
