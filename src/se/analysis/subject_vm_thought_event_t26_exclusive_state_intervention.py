from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..policy import Action, ParametricPolicy
from ..experiments.subject_vm_exact_state_intervention import (
    intervene,
    payload_state_sha256,
    read_intervention_payloads,
    reproduce_probability_from_payload,
)
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_event_t19_lineage_frequency import SAFE_SCALE
from ..experiments.subject_vm_thought_event_t23_exposure_normalized_hazards import (
    T21_PANEL,
    T22_PANEL,
)
from ..experiments.subject_vm_thought_event_t26_exclusive_state_intervention import (
    T26_RECORD_SCHEMA,
    T26_STUDY_SCHEMA,
    load_target_registry,
)

T26_ASSESSMENT_SCHEMA = (
    "se-subject-vm-thought-event-t26-exclusive-state-intervention-assessment-v1"
)


def _load_payloads(root: Path, arm: dict[str, Any]) -> dict[str, dict[str, Any]]:
    observer = arm["targeted_exact_state_observer"]
    meta = observer["intervention_payload_sidecar"]
    records = read_intervention_payloads(
        root / meta["relative_path"],
        expected_sha256=meta["sha256"],
    )
    result = {str(record["target_id"]): record for record in records}
    if len(result) != len(records):
        raise ValueError("duplicate T26 intervention target payload")
    return result


def _copy_payload(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "features": list(payload["features"]),
        "strategy": [list(row) for row in payload["strategy"]],
        "action_mask": list(payload["action_mask"]),
        "knowledge_logits": list(payload["knowledge_logits"]),
        "subject_vm_logits": list(payload["subject_vm_logits"]),
        "temperature": float(payload["temperature"]),
    }


def _prob(payload: dict[str, Any]) -> float:
    return reproduce_probability_from_payload(payload)


def _feature_effects(base: dict[str, Any], donor: dict[str, Any]) -> dict[str, float]:
    baseline = _prob(base)
    result: dict[str, float] = {}
    for index, name in enumerate(ParametricPolicy.FEATURE_NAMES):
        value = _copy_payload(base)
        value["features"][index] = donor["features"][index]
        result[str(name)] = float(_prob(value) - baseline)
    return result


def _strategy_row_effects(base: dict[str, Any], donor: dict[str, Any]) -> dict[str, float]:
    baseline = _prob(base)
    result: dict[str, float] = {}
    for action in Action:
        value = _copy_payload(base)
        value["strategy"][int(action)] = list(donor["strategy"][int(action)])
        result[action.name.lower()] = float(_prob(value) - baseline)
    return result


def _pair(
    *,
    physical: dict[str, Any],
    equalized: dict[str, Any],
    strategy_donor: dict[str, Any],
    rank: int,
) -> dict[str, Any]:
    for payload in (physical, equalized, strategy_donor):
        if payload_state_sha256(payload) != payload["registered_state_sha256"]:
            raise ValueError("T26 payload state checksum mismatch")
        if abs(_prob(payload) - float(payload["reproduction_probability"])) > 1e-6:
            raise ValueError("T26 payload probability reconstruction mismatch")

    p_physical = _prob(physical)
    p_equalized = _prob(equalized)
    p_strategy_donor = _prob(strategy_donor)
    features_only = intervene(physical, features=equalized)
    mask_only = intervene(physical, action_mask=equalized)
    residuals_only = intervene(physical, residuals=equalized)
    temperature_only = intervene(physical, temperature=equalized)
    nonstrategy = intervene(
        physical,
        features=equalized,
        action_mask=equalized,
        residuals=equalized,
        temperature=equalized,
    )
    cross_strategy = intervene(physical, strategy=strategy_donor)
    same_lineage_full = intervene(
        physical,
        features=equalized,
        strategy=equalized,
        action_mask=equalized,
        residuals=equalized,
        temperature=equalized,
    )
    return {
        "rank": int(rank),
        "physical_state_sha256": physical["registered_state_sha256"],
        "equalized_state_sha256": equalized["registered_state_sha256"],
        "strategy_donor_state_sha256": strategy_donor[
            "registered_state_sha256"
        ],
        "physical_probability": p_physical,
        "equalized_probability": p_equalized,
        "strategy_donor_probability": p_strategy_donor,
        "observed_pair_probability_difference": float(p_physical - p_equalized),
        "same_lineage_strategy_exact": bool(
            np.array_equal(
                np.asarray(physical["strategy"], dtype=np.float32),
                np.asarray(equalized["strategy"], dtype=np.float32),
            )
        ),
        "cross_lineage_strategy_differs": bool(
            not np.array_equal(
                np.asarray(physical["strategy"], dtype=np.float32),
                np.asarray(strategy_donor["strategy"], dtype=np.float32),
            )
        ),
        "intervention_effects": {
            "same_lineage_features_only": float(_prob(features_only) - p_physical),
            "same_lineage_action_mask_only": float(_prob(mask_only) - p_physical),
            "same_lineage_residual_logits_only": float(
                _prob(residuals_only) - p_physical
            ),
            "same_lineage_temperature_only": float(
                _prob(temperature_only) - p_physical
            ),
            "same_lineage_full_nonstrategy_state": float(
                _prob(nonstrategy) - p_physical
            ),
            "cross_lineage_strategy_only": float(
                _prob(cross_strategy) - p_physical
            ),
            "full_same_lineage_registered_state": float(
                _prob(same_lineage_full) - p_physical
            ),
        },
        "feature_swap_effects": _feature_effects(physical, equalized),
        "strategy_action_row_swap_effects": _strategy_row_effects(
            physical, strategy_donor
        ),
        "full_same_lineage_replay_residual": float(
            _prob(same_lineage_full) - p_equalized
        ),
    }


def _summary(values: list[float]) -> dict[str, float]:
    array = np.asarray(values, dtype=np.float64)
    if array.size == 0:
        raise ValueError("T26 summary requires values")
    return {
        "mean": float(np.mean(array)),
        "median": float(np.median(array)),
        "minimum": float(np.min(array)),
        "maximum": float(np.max(array)),
        "mean_absolute": float(np.mean(np.abs(array))),
        "median_absolute": float(np.median(np.abs(array))),
    }


def _group(
    registry_group: dict[str, Any],
    physical_payloads: dict[str, dict[str, Any]],
    equalized_payloads: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    seed = int(registry_group["seed"])
    label = str(registry_group["group"])
    donor = equalized_payloads[
        f"{seed}:{label}:equalized-strategy-donor:rank-1"
    ]
    pair_count = 8
    pairs = [
        _pair(
            physical=physical_payloads[
                f"{seed}:{label}:physical-anchor:rank-{rank}"
            ],
            equalized=equalized_payloads[
                f"{seed}:{label}:equalized-anchor:rank-{rank}"
            ],
            strategy_donor=donor,
            rank=rank,
        )
        for rank in range(1, pair_count + 1)
    ]
    effect_names = tuple(pairs[0]["intervention_effects"])
    effects = {
        name: _summary([
            float(pair["intervention_effects"][name]) for pair in pairs
        ])
        for name in effect_names
    }
    feature_effects = {
        name: _summary([
            float(pair["feature_swap_effects"][name]) for pair in pairs
        ])
        for name in ParametricPolicy.FEATURE_NAMES
    }
    row_effects = {
        action.name.lower(): _summary([
            float(pair["strategy_action_row_swap_effects"][action.name.lower()])
            for pair in pairs
        ])
        for action in Action
    }
    state_magnitude = effects["same_lineage_full_nonstrategy_state"][
        "mean_absolute"
    ]
    strategy_magnitude = effects["cross_lineage_strategy_only"]["mean_absolute"]
    dominant = (
        "same_lineage_state_composition"
        if state_magnitude > strategy_magnitude + 1e-15
        else "cross_lineage_strategy"
        if strategy_magnitude > state_magnitude + 1e-15
        else "tie"
    )
    return {
        "seed": seed,
        "group": label,
        "anchor_lineage_id": int(registry_group["anchor_lineage_id"]),
        "strategy_donor_lineage_id": int(
            registry_group["strategy_donor_lineage_id"]
        ),
        "pair_count": pair_count,
        "all_same_lineage_strategies_exact": all(
            pair["same_lineage_strategy_exact"] for pair in pairs
        ),
        "cross_lineage_strategy_differs_in_any_pair": any(
            pair["cross_lineage_strategy_differs"] for pair in pairs
        ),
        "maximum_full_same_lineage_replay_residual": max(
            abs(float(pair["full_same_lineage_replay_residual"])) for pair in pairs
        ),
        "effect_summaries": effects,
        "feature_swap_summaries": feature_effects,
        "strategy_action_row_swap_summaries": row_effects,
        "dominant_intervention_family": dominant,
        "pairs": pairs,
    }


def _observer_ready(value: dict[str, Any]) -> bool:
    exact = value["exactness"]
    return bool(
        0 < int(value["observed_ticks"]) <= 480
        and exact["active_alignment_exact"]
        and exact["policy_selected_matches_final_intent"]
        and exact["finite_probability_payload"]
        and float(exact["maximum_selected_probability_error"]) <= 1e-6
        and float(exact["maximum_probability_row_sum_error"]) <= 1e-12
        and float(exact["maximum_reconstructed_logit_error"]) <= 1e-6
        and float(exact["maximum_reconstructed_probability_error"]) <= 1e-6
    )


def _seed(
    record: dict[str, Any],
    root: Path,
    registry: dict[str, Any],
) -> dict[str, Any]:
    if record.get("schema") != T26_RECORD_SCHEMA:
        raise ValueError("unsupported T26 seed record schema")
    unsigned = dict(record)
    expected = unsigned.pop("record_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T26 seed record checksum mismatch")
    replay = record["replay_arms"]
    if set(replay) != {
        "physical-heterogeneous",
        "physical-equalized-total-cost-control",
    }:
        raise ValueError("T26 replay arm set mismatch")
    frozen = record["frozen_t25_full_horizon_control_contract"]
    frozen_controls = bool(
        frozen["all_arms_turnover_ready"]
        and frozen["content_and_no_recall_controls_exact"]
        and frozen["equal_total_cost_control_exact"]
        and frozen["exact_observer_ready"]
        and frozen["exact_observer_content_controls_exact"]
    )
    physical = replay["physical-heterogeneous"]
    equalized = replay["physical-equalized-total-cost-control"]
    physical_observer = physical["targeted_exact_state_observer"]
    equalized_observer = equalized["targeted_exact_state_observer"]
    physical_targets = physical_observer["intervention_targets"]
    equalized_targets = equalized_observer["intervention_targets"]
    physical_payloads = _load_payloads(root, physical)
    equalized_payloads = _load_payloads(root, equalized)
    groups = [
        _group(item, physical_payloads, equalized_payloads)
        for item in registry["groups"]
        if int(item["seed"]) == int(record["seed"])
    ]
    return {
        "seed": int(record["seed"]),
        "source_panel": record["source_panel"],
        "replay_shared_checkpoint_sha256": record[
            "replay_shared_checkpoint_sha256"
        ],
        "frozen_t25_full_horizon_controls_ready": frozen_controls,
        "physical_capture_ticks": int(physical["executed_replay_ticks"]),
        "equalized_capture_ticks": int(equalized["executed_replay_ticks"]),
        "physical_targets_all_reached": bool(
            physical_targets["all_targets_reached"]
        ),
        "equalized_targets_all_reached": bool(
            equalized_targets["all_targets_reached"]
        ),
        "target_observers_ready": bool(
            _observer_ready(physical_observer)
            and _observer_ready(equalized_observer)
        ),
        "maximum_payload_probability_error": max(
            float(physical_targets["maximum_payload_probability_error"]),
            float(equalized_targets["maximum_payload_probability_error"]),
        ),
        "maximum_payload_state_hash_error": max(
            int(physical_targets["maximum_payload_state_hash_error"]),
            int(equalized_targets["maximum_payload_state_hash_error"]),
        ),
        "groups": groups,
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
    if report.get("schema") != T26_STUDY_SCHEMA:
        raise ValueError("unsupported T26 study schema")
    if report.get("project_version") != __version__:
        raise ValueError("T26 study project version mismatch")
    unsigned = dict(report)
    expected = unsigned.pop("study_sha256")
    if expected != _canonical_sha256(unsigned):
        raise ValueError("T26 study checksum mismatch")
    registry = load_target_registry(target_registry)
    if report["target_registry_sha256"] != registry["registry_sha256"]:
        raise ValueError("T26 study target registry mismatch")
    per_seed = [
        _seed(record, path.parent, registry) for record in report["seed_records"]
    ]
    if tuple(item["seed"] for item in per_seed) != T21_PANEL + T22_PANEL:
        raise ValueError("T26 source panel ordering changed")

    controls = all(
        item["frozen_t25_full_horizon_controls_ready"] for item in per_seed
    )
    observers = all(item["target_observers_ready"] for item in per_seed)
    targets = all(
        item["physical_targets_all_reached"]
        and item["equalized_targets_all_reached"]
        for item in per_seed
    )
    groups = [group for item in per_seed for group in item["groups"]]
    same_lineage_exact = all(
        group["all_same_lineage_strategies_exact"] for group in groups
    )
    maximum_replay_residual = max(
        float(group["maximum_full_same_lineage_replay_residual"])
        for group in groups
    )
    maximum_payload_probability_error = max(
        float(item["maximum_payload_probability_error"]) for item in per_seed
    )
    maximum_payload_state_hash_error = max(
        int(item["maximum_payload_state_hash_error"]) for item in per_seed
    )
    dominant_counts = Counter(
        str(group["dominant_intervention_family"]) for group in groups
    )
    state_nonzero = sum(
        group["effect_summaries"]["same_lineage_full_nonstrategy_state"][
            "mean_absolute"
        ]
        > 1e-12
        for group in groups
    )
    strategy_nonzero = sum(
        group["effect_summaries"]["cross_lineage_strategy_only"][
            "mean_absolute"
        ]
        > 1e-12
        for group in groups
    )
    passed = bool(
        controls
        and observers
        and targets
        and same_lineage_exact
        and maximum_replay_residual <= 1e-6
        and maximum_payload_probability_error <= 1e-6
        and maximum_payload_state_hash_error == 0
    )
    if passed and dominant_counts.get("same_lineage_state_composition", 0) == len(groups):
        status = (
            "qualified-exclusive-state-policy-function-intervention-"
            "state-composition-dominant"
        )
    elif passed and dominant_counts.get("cross_lineage_strategy", 0) == len(groups):
        status = (
            "qualified-exclusive-state-policy-function-intervention-"
            "strategy-dominant"
        )
    elif passed:
        status = (
            "qualified-exclusive-state-policy-function-intervention-"
            "mixed-component-response"
        )
    else:
        status = "t26-exclusive-state-policy-function-intervention-not-qualified"

    result: dict[str, Any] = {
        "schema": T26_ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "study_report": path.name,
        "study_sha256": report["study_sha256"],
        "target_registry_sha256": registry["registry_sha256"],
        "source_t25_study_sha256": registry["source_study_sha256"],
        "source_t25_assessment_sha256": registry["source_assessment_sha256"],
        "seed_count": len(per_seed),
        "seeds": [item["seed"] for item in per_seed],
        "source_panels": report["source_panels"],
        "passed": passed,
        "status": status,
        "turnover_and_control_contract": {
            "full_horizon_five_arm_controls_reused_from_t25": True,
            "all_arms_ready_in_all_sources": controls,
            "replicated_safe_scale": SAFE_SCALE,
            "branch_mutation_enabled": False,
        },
        "intervention_contract": {
            "read_only_policy_function_intervention": True,
            "world_state_or_action_changed": False,
            "target_selection_uses_intervention_outcomes": False,
            "target_states_must_belong_to_t25_formal_allowed_sets": True,
            "exact_matching_relaxed": False,
            "nearest_neighbor_or_imputation_used": False,
            "all_pre_registered_targets_reached": targets,
            "same_lineage_strategy_exact_in_all_pairs": same_lineage_exact,
            "maximum_full_same_lineage_replay_residual": maximum_replay_residual,
            "maximum_payload_probability_error": maximum_payload_probability_error,
            "maximum_payload_state_hash_error": maximum_payload_state_hash_error,
        },
        "cross_panel_intervention_result": {
            "seed_group_count": len(groups),
            "pair_count": sum(int(group["pair_count"]) for group in groups),
            "dominant_intervention_family_counts": dict(sorted(dominant_counts.items())),
            "same_lineage_state_response_nonzero_group_count": int(state_nonzero),
            "cross_lineage_strategy_response_nonzero_group_count": int(
                strategy_nonzero
            ),
            "maximum_physical_capture_ticks": max(
                int(item["physical_capture_ticks"]) for item in per_seed
            ),
            "maximum_equalized_capture_ticks": max(
                int(item["equalized_capture_ticks"]) for item in per_seed
            ),
        },
        "per_seed": per_seed,
        "authorized_claims": (
            [
                "T25-exclusive exact states are reachable under deterministic replay and their fixed-policy reproduction probabilities can be intervened on without changing world trajectories",
                "same-lineage trajectory-state and cross-lineage inherited-strategy replacements are reported separately",
                "component responses describe the fixed policy function only",
            ]
            if passed
            else [
                "only reached targets and exact payload reconstruction may be reported",
                "failed intervention prerequisites do not test downstream trajectory effects",
            ]
        ),
        "forbidden_claims": [
            "read-only policy-function response establishes a world-level causal effect",
            "exclusive-state intervention establishes natural selection, fitness or cognitive intent",
            "the selected state pairs represent the full population distribution",
            "T26 authorizes reward, value, retention, multi-head or language mechanisms",
        ],
        "next_stage": (
            "T27 pre-register a physically feasible world-trajectory bridge intervention for the dominant T26 policy-state component"
            if passed
            else "T27 repair target reachability or payload identity without changing the T25-derived registry"
        ),
    }
    result["assessment_sha256"] = _canonical_sha256(result)
    _write_json(Path(output), result)
    if summary_output is not None:
        Path(summary_output).write_text(
            "# ThoughtEvent T26 exclusive-state policy-function intervention\n\n"
            f"- 状态：`{status}`\n"
            f"- T25 allowed target 全部可达：`{targets}`\n"
            f"- same-lineage state response 非零组：`{state_nonzero}/{len(groups)}`\n"
            f"- cross-lineage strategy response 非零组：`{strategy_nonzero}/{len(groups)}`\n"
            f"- dominant family：`{dict(sorted(dominant_counts.items()))}`\n\n"
            "该 intervention 只重算固定 policy function，不改变世界轨迹。\n",
            encoding="utf-8",
        )
    return result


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
    print(json.dumps({"passed": result["passed"], "status": result["status"]}))


if __name__ == "__main__":
    main()
