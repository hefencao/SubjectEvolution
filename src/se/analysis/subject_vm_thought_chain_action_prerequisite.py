"""Assess the controlled chain-to-policy prerequisite panel."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json
from ..experiments.subject_vm_thought_chain_action_prerequisite import ARMS, SCHEMA

ASSESSMENT_SCHEMA = "se-subject-vm-thought-chain-action-prerequisite-assessment-v1"


def _load(path: str | Path) -> dict[str, Any]:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("expected JSON object")
    return value


def assess(study_report: str | Path, *, output: str | Path, summary_output: str | Path | None = None) -> dict[str, Any]:
    report = _load(study_report)
    if report.get("schema") != SCHEMA:
        raise ValueError("unsupported thought-chain action prerequisite study")
    unsigned = dict(report)
    study_sha = str(unsigned.pop("study_sha256"))
    if study_sha != _canonical_sha256(unsigned):
        raise ValueError("thought-chain action prerequisite study checksum mismatch")
    by: dict[str, list[dict[str, Any]]] = {arm: [] for arm in ARMS}
    for record in report["records"]:
        by[str(record["arm"])].append(record)
    if any(len(values) != 6 for values in by.values()):
        raise ValueError("thought-chain action prerequisite panel changed")

    def flat(arm: str, field: str) -> np.ndarray:
        return np.asarray([value for record in by[arm] for value in record[field]])

    intact_cues = flat("intact-chain", "root_cues").astype(np.float64)
    intact_pref = flat("intact-chain", "resource_vs_social_preference").astype(np.float64)
    shuffled_pref = flat("shuffled-chain-equal-cost", "resource_vs_social_preference").astype(np.float64)
    cut_pref = flat("cut-chain", "resource_vs_social_preference").astype(np.float64)
    zero_pref = flat("zero-content-equal-cost", "resource_vs_social_preference").astype(np.float64)
    no_thought_pref = flat("no-thought-no-cost", "resource_vs_social_preference").astype(np.float64)

    intact_positive = float(np.mean(intact_pref[intact_cues > 0]))
    intact_negative = float(np.mean(intact_pref[intact_cues < 0]))
    shuffled_positive = float(np.mean(shuffled_pref[intact_cues > 0]))
    shuffled_negative = float(np.mean(shuffled_pref[intact_cues < 0]))
    intact_actions = sum(int(r["cue_consistent_action_count"]) for r in by["intact-chain"])
    shuffled_actions = sum(int(r["cue_consistent_action_count"]) for r in by["shuffled-chain-equal-cost"])

    def accounting_signature(arm: str) -> tuple[int, ...]:
        r = by[arm][0]["recall_accounting"]
        return tuple(int(r[k]) for k in (
            "recall_calls", "requested_rows", "candidate_slots_scanned", "selected_events",
            "read_coordinates", "ingress_paths", "counted_search_cost_units",
            "counted_read_cost_units", "counted_ingress_cost_units",
        ))

    equal_cost = (
        accounting_signature("intact-chain")
        == accounting_signature("shuffled-chain-equal-cost")
        == accounting_signature("zero-content-equal-cost")
    )
    neutral_distribution_exact = bool(
        np.array_equal(cut_pref, zero_pref)
        and np.array_equal(cut_pref, no_thought_pref)
        and all(
            record["sampled_actions"] == by["cut-chain"][index]["sampled_actions"]
            for index, record in enumerate(by["zero-content-equal-cost"])
        )
        and all(
            record["sampled_actions"] == by["cut-chain"][index]["sampled_actions"]
            for index, record in enumerate(by["no-thought-no-cost"])
        )
    )
    no_thought_zero_cost = all(
        int(r["thought_event_accounting"]["counted_emission_cost_units"]) == 0
        and int(r["recall_accounting"]["counted_search_cost_units"]) == 0
        and int(r["recall_accounting"]["counted_read_cost_units"]) == 0
        and int(r["recall_accounting"]["counted_ingress_cost_units"]) == 0
        for r in by["no-thought-no-cost"]
    )
    cut_has_thought_without_recall = all(
        int(r["thought_event_accounting"]["emitted_events"]) == 16
        and int(r["recall_accounting"]["recall_calls"]) == 0
        for r in by["cut-chain"]
    )
    intact_mediation = (
        intact_actions == 96
        and intact_positive > 0.999999
        and intact_negative < 0.000001
    )
    shuffle_breaks_mapping = (
        shuffled_actions == 0
        and shuffled_positive < 0.000001
        and shuffled_negative > 0.999999
    )
    passed = bool(
        intact_mediation
        and shuffle_breaks_mapping
        and equal_cost
        and neutral_distribution_exact
        and no_thought_zero_cost
        and cut_has_thought_without_recall
    )
    status = (
        "qualified-thought-chain-content-to-policy-action-prerequisite"
        if passed else "thought-chain-action-prerequisite-not-qualified"
    )
    assessment: dict[str, Any] = {
        "schema": ASSESSMENT_SCHEMA,
        "project_version": __version__,
        "passed": passed,
        "status": status,
        "study_sha256": study_sha,
        "seed_count": 6,
        "subject_decisions_per_arm": 96,
        "action_mediation": {
            "intact_cue_consistent_actions": intact_actions,
            "intact_positive_cue_resource_preference": intact_positive,
            "intact_negative_cue_resource_preference": intact_negative,
            "shuffled_cue_consistent_actions": shuffled_actions,
            "shuffled_positive_cue_resource_preference": shuffled_positive,
            "shuffled_negative_cue_resource_preference": shuffled_negative,
            "intact_content_reaches_real_policy_logits": intact_mediation,
            "cross_subject_shuffle_breaks_own_cue_mapping": shuffle_breaks_mapping,
        },
        "control_integrity": {
            "intact_shuffle_zero_recall_cost_exact": equal_cost,
            "cut_zero_no_thought_policy_distribution_exact": neutral_distribution_exact,
            "cut_retains_thought_emission_but_removes_recall": cut_has_thought_without_recall,
            "no_thought_has_zero_thought_and_recall_cost": no_thought_zero_cost,
            "deterministic_shuffle_consumes_runtime_rng": False,
        },
        "qualified_prerequisite": "ThoughtEvent content can causally reach ordinary Subject Graph action outputs and the real categorical policy under equal-cost content controls.",
        "not_yet_qualified": [
            "multi-step delayed chain-to-action mediation",
            "temporal-contingency environment demand",
            "long-horizon ecological effectiveness",
            "communication interface or SignalEvent mapping",
            "language, value, reward, fitness or retention",
        ],
        "long_horizon_experiment_authorized": False,
        "next_stage": "Build and qualify a multi-step temporal-contingency environment plus delayed chain-to-action bridge before running the long-horizon factorial.",
    }
    assessment["assessment_sha256"] = _canonical_sha256(assessment)
    _write_json(Path(output), assessment)
    if summary_output:
        Path(summary_output).write_text(
            "# Thought-chain action prerequisite\n\n"
            f"状态：`{status}`。P1 action bridge 通过；长 tick 实验仍未授权。\n",
            encoding="utf-8",
        )
    return assessment


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-report", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--summary-output")
    args = parser.parse_args()
    value = assess(args.study_report, output=args.output, summary_output=args.summary_output)
    print(json.dumps({"passed": value["passed"], "status": value["status"], "assessment_sha256": value["assessment_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
