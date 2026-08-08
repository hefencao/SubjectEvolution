"""Assess COMM-C8e directional selection on preregistered role-free communication capacity."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_communication_c8d_role_free_lineage_frequency import ARMS, STUDY_SCHEMA, load_target
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from .subject_vm_communication_c8d_role_free_lineage_frequency import _tv, _valid

ASSESSMENT_SCHEMA = "se-subject-vm-communication-c8e-role-free-capacity-selection-assessment-v1"


def _score_by_lineage(source: dict[str, Any], target: dict[str, Any]) -> tuple[dict[str, float], dict[int, int]]:
    contract = target["selection_contract"]["communication_capacity_score"]
    axes = list(contract["axes"])
    weights = [float(v) for v in contract["weights"]]
    mapping = source["source_profile"]["founder_lineage_to_structure"]
    scores: dict[str, float] = {}
    classes: dict[int, int] = {}
    for lineage, record in mapping.items():
        score = float(sum(weight * int(bool(record[axis])) for axis, weight in zip(axes, weights)))
        scores[str(lineage)] = score
        cls = int(round(score))
        classes[cls] = classes.get(cls, 0) + 1
    return scores, classes


def _weighted_score(lineage_counts: dict[str, int], scores: dict[str, float]) -> float:
    total = int(sum(int(v) for v in lineage_counts.values()))
    if total <= 0:
        return 0.0
    missing = sorted(set(str(k) for k in lineage_counts) - set(scores))
    if missing:
        raise ValueError(f"C8e living lineage missing preregistered source score: {missing[:3]}")
    return float(sum(int(count) * scores[str(lineage)] for lineage, count in lineage_counts.items()) / total)


def assess(study_report: str | Path, target_path: str | Path) -> dict[str, Any]:
    path = Path(study_report).resolve()
    study = json.loads(path.read_text(encoding="utf-8"))
    target = load_target(target_path)
    if "selection_contract" not in target or "selection_gate" not in target:
        raise ValueError("C8e selection target required")
    if study.get("schema") != STUDY_SCHEMA:
        raise ValueError("unsupported C8e study schema")
    unsigned = dict(study)
    study_sha = str(unsigned.pop("study_sha256", ""))
    if study_sha != _canonical_sha256(unsigned):
        raise ValueError("C8e study checksum mismatch")
    if study.get("target_registry_sha256") != target["registry_sha256"]:
        raise ValueError("C8e study/target mismatch")

    expected_seeds = [int(v) for v in target["seed_panel"]]
    sources = {int(x["seed"]): x for x in study["source_records"]}
    branches = {(int(x["seed"]), x["arm"]): x for x in study["branch_records"]}
    if set(sources) != set(expected_seeds) or set(branches) != {(s, a) for s in expected_seeds for a in ARMS}:
        raise ValueError("C8e panel incomplete")

    epsilon = float(target["selection_gate"]["positive_shift_epsilon"])
    min_classes = int(target["selection_gate"]["minimum_distinct_capacity_score_classes_per_source"])
    per_seed: list[dict[str, Any]] = []
    for seed in expected_seeds:
        source = sources[seed]
        intact = branches[(seed, ARMS[0])]
        cut = branches[(seed, ARMS[1])]
        if intact["source_record_sha256"] != source["source_record_sha256"] or cut["source_record_sha256"] != source["source_record_sha256"]:
            raise ValueError("C8e paired source identity drift")
        scores, classes = _score_by_lineage(source, target)
        source_score_valid = len(classes) >= min_classes
        points = []
        for im, cm in zip(intact["checkpoint_records"], cut["checkpoint_records"]):
            if int(im["tick"]) != int(cm["tick"]):
                raise ValueError("C8e checkpoint tick drift")
            intact_score = _weighted_score(im["lineage_counts"], scores)
            cut_score = _weighted_score(cm["lineage_counts"], scores)
            shift = float(intact_score - cut_score)
            axes = {
                name: float(im["axis_alive_frequencies"][name]) - float(cm["axis_alive_frequencies"][name])
                for name in target["selection_contract"]["communication_capacity_score"]["axes"]
            }
            points.append({
                "tick": int(im["tick"]),
                "lineage_total_variation": _tv(im["lineage_counts"], cm["lineage_counts"]),
                "capacity_score_mean_intact": intact_score,
                "capacity_score_mean_cut": cut_score,
                "capacity_score_intact_minus_cut": shift,
                "positive_capacity_shift": shift > epsilon,
                "structural_axis_frequency_intact_minus_cut_descriptive": axes,
            })

        final_i = intact["final_metrics"]
        final_c = cut["final_metrics"]
        health_i = _valid(final_i, target)
        health_c = _valid(final_c, target)
        exposure = {
            "intact_received_direct_positive": int(final_i["received_direct_events"]) > 0,
            "transport_cut_received_direct_zero": int(final_c["received_direct_events"]) == 0,
            "transport_cut_cleared_pending_positive": int(final_c["transport_cut_pending_messages_cleared"]) > 0,
            "intact_signal_projection_energy_positive": float(final_i["signal_projection_energy"]) > 0.0,
            "cut_signal_projection_energy_positive": float(final_c["signal_projection_energy"]) > 0.0,
            "intact_target_projection_energy_positive": float(final_i["target_projection_energy"]) > 0.0,
            "cut_target_projection_energy_positive": float(final_c["target_projection_energy"]) > 0.0,
            "transport_cut_flag_exact": bool(cut["study_only_transport_cut"]) and not bool(intact["study_only_transport_cut"]),
            "no_roles_rewards_or_random_stream_change": not intact["sender_receiver_roles_assigned"] and not cut["sender_receiver_roles_assigned"] and not intact["communication_reward_or_value_added"] and not cut["communication_reward_or_value_added"] and not intact["random_stream_modified"] and not cut["random_stream_modified"],
        }
        positive_count = sum(int(p["positive_capacity_shift"]) for p in points)
        nonzero_tv_count = sum(int(float(p["lineage_total_variation"]) > 0.0) for p in points)
        per_seed.append({
            "seed": seed,
            "source_record_sha256": source["source_record_sha256"],
            "capacity_score_source_class_counts": {str(k): int(v) for k, v in sorted(classes.items())},
            "source_capacity_variation_valid": source_score_valid,
            "health_intact": health_i,
            "health_cut": health_c,
            "both_arms_valid": all(health_i.values()) and all(health_c.values()),
            "exposure_contract": exposure,
            "exposure_valid": all(exposure.values()),
            "checkpoint_response": points,
            "final_lineage_total_variation": float(points[-1]["lineage_total_variation"]),
            "nonzero_lineage_tv_checkpoint_count": nonzero_tv_count,
            "final_capacity_shift": float(points[-1]["capacity_score_intact_minus_cut"]),
            "positive_capacity_shift_checkpoint_count": positive_count,
            "positive_final_capacity_shift": bool(points[-1]["positive_capacity_shift"]),
            "repeated_positive_capacity_shift": positive_count >= 2,
        })

    all_valid = all(x["source_capacity_variation_valid"] and x["both_arms_valid"] and x["exposure_valid"] for x in per_seed)
    lineage_gate = target["lineage_response_gate"]
    final_tv_count = sum(int(x["final_lineage_total_variation"] > 0.0) for x in per_seed)
    repeated_tv_count = sum(int(x["nonzero_lineage_tv_checkpoint_count"] >= 2) for x in per_seed)
    demographic_response = final_tv_count >= int(lineage_gate["minimum_sources_with_nonzero_final_lineage_total_variation"]) and repeated_tv_count >= int(lineage_gate["minimum_sources_with_nonzero_lineage_total_variation_at_two_or_more_checkpoints"])

    selection_gate = target["selection_gate"]
    final_positive = sum(int(x["positive_final_capacity_shift"]) for x in per_seed)
    repeated_positive = sum(int(x["repeated_positive_capacity_shift"]) for x in per_seed)
    directional_selection = final_positive >= int(selection_gate["minimum_sources_with_positive_final_capacity_shift"]) and repeated_positive >= int(selection_gate["minimum_sources_with_positive_capacity_shift_at_two_or_more_checkpoints"])
    boundary = not study["sender_receiver_roles_assigned"] and not study["communication_reward_or_value_added"] and not study["response_conditioned_lineage_selection_used"] and not study["natural_selection_claim_authorized"] and not study["language_claim_authorized"]
    passed = bool(all_valid and demographic_response and directional_selection and boundary)

    result: dict[str, Any] = {
        "schema": ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": passed,
        "status": "qualified-c8e-bounded-role-free-communication-capacity-selection" if passed else "c8e-role-free-communication-capacity-selection-not-qualified",
        "target_registry_sha256": target["registry_sha256"],
        "study_sha256": study_sha,
        "seed_count": len(per_seed),
        "transport_and_turnover_contract": {
            "all_sources_and_arms_valid": all_valid,
            "shared_source_pairing_exact": True,
            "transport_cut_delivery_only": True,
            "same_causal_and_turnover_contract_as_independent_c8d_replication": True,
        },
        "demographic_response": {
            "final_nonzero_source_count": final_tv_count,
            "repeated_nonzero_source_count": repeated_tv_count,
            "qualified": demographic_response,
        },
        "directional_capacity_selection": {
            "score_schema": target["selection_contract"]["communication_capacity_score"]["schema"],
            "uses_all_registered_axes_equal_weight": True,
            "response_selected_axis_or_weight": False,
            "final_positive_source_count": final_positive,
            "required_final_positive_source_count": int(selection_gate["minimum_sources_with_positive_final_capacity_shift"]),
            "repeated_positive_source_count": repeated_positive,
            "required_repeated_positive_source_count": int(selection_gate["minimum_sources_with_positive_capacity_shift_at_two_or_more_checkpoints"]),
            "final_capacity_shifts": [x["final_capacity_shift"] for x in per_seed],
            "median_final_capacity_shift": float(np.median([x["final_capacity_shift"] for x in per_seed])),
            "bounded_natural_selection_claim_authorized": passed,
            "general_fitness_claim_authorized": False,
        },
        "per_seed": per_seed,
        "authorized_claims": [
            "under the frozen C8e turnover world, direct-message transport favors founder lineages with a higher preregistered role-free communication-capacity score relative to the delivery-only transport cut",
            "the result supports a bounded natural-selection statement for pre-existing communication-associated standing variation under this C8e contract",
        ] if passed else [],
        "forbidden_claims": [
            "general communication fitness advantage",
            "communication evolved de novo from an empty Subject Graph",
            "language evolved",
            "any individual structural axis was selected based on post-result axis inspection",
            "communication is universally favored by natural selection outside the frozen C8e world",
        ],
        "next_stage": "close bounded standing-variation selection evidence and return to the de-novo communication reachability/capability gap" if passed else "diagnose the preregistered directional selection failure without selecting a favorable axis, direction, threshold, seed or horizon after observation",
    }
    result["assessment_sha256"] = _canonical_sha256(result)
    return result


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--study-report", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--summary-output")
    a = p.parse_args()
    result = assess(a.study_report, a.target)
    _write_json(Path(a.output), result)
    if a.summary_output:
        Path(a.summary_output).write_text(
            "# COMM-C8e role-free communication-capacity selection audit\n\n"
            f"- status: `{result['status']}`\n"
            f"- passed: `{str(result['passed']).lower()}`\n"
            f"- bounded natural-selection claim: `{str(result['directional_capacity_selection']['bounded_natural_selection_claim_authorized']).lower()}`\n",
            encoding="utf-8",
        )
    print(json.dumps({"passed": result["passed"], "status": result["status"], "assessment_sha256": result["assessment_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
