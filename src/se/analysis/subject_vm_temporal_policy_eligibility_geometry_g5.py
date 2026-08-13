"""Assessment for SG-11G5 corrected temporal policy-eligibility geometry audit."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from se.experiments.subject_vm_short_paired_study import _sha256_file, _write_json

ASSESSMENT_SCHEMA = "se-subject-vm-temporal-policy-eligibility-geometry-g5-assessment-v1"


def assess(report: dict[str, Any], target: dict[str, Any]) -> dict[str, Any]:
    q = dict(target["qualification"])
    rows: list[dict[str, Any]] = []
    for record in report["records"]:
        scheme_rows: dict[str, Any] = {}
        source_forward = True
        source_corrected_dominance = True
        source_dual_separation = True
        for name, payload in record["schemes"].items():
            probe = payload["geometry_probe"]
            forward_ok = bool(
                float(payload["post_forward"]["correct_probability_mean"]) >= float(q["minimum_forward_post_correct_probability"])
                and float(payload["forward_gain"]) >= float(q["minimum_forward_learning_gain"])
            )
            corrected_dominance = bool(
                float(probe["corrected_history_to_terminal_ratio"]) > float(q["minimum_corrected_history_to_terminal_ratio"])
                and float(probe["corrected_history_dominance_fraction"]) >= float(q["minimum_corrected_history_dominance_fraction"])
            )
            dual_separation = bool(
                float(probe["fast_to_slow_history_abs_ratio"]) < float(probe["fast_to_slow_terminal_abs_ratio"])
                and float(probe["unit_dual_history_to_terminal_ratio"]) < float(probe["corrected_history_to_terminal_ratio"])
                and (float(probe["fast_to_slow_terminal_abs_ratio"]) - float(probe["fast_to_slow_history_abs_ratio"]))
                >= float(q["minimum_fast_basis_recency_ratio_gap"])
                and bool(probe["subject_temporal_mix_is_zero"])
                and bool(probe["observer_only_no_subject_write"])
            )
            causal_boundary = bool(
                float(probe["preactivation_to_decision_decay_abs_mean"]) > 0.0
                and not bool(probe["terminal_flag_or_response_window_consumer"])
                and not bool(probe["outcome_or_feedback_consumer"])
                and not bool(probe["thought_event_or_causal_winner_consumer"])
            )
            source_forward = bool(source_forward and forward_ok)
            source_corrected_dominance = bool(source_corrected_dominance and corrected_dominance and causal_boundary)
            source_dual_separation = bool(source_dual_separation and dual_separation and causal_boundary)
            scheme_rows[name] = {
                "forward_ok": forward_ok,
                "corrected_history_dominance": corrected_dominance,
                "dual_recency_separation": dual_separation,
                "causal_boundary_valid": causal_boundary,
                "forward_gain": float(payload["forward_gain"]),
                "post_forward": float(payload["post_forward"]["correct_probability_mean"]),
                "legacy_history_to_terminal_ratio": float(probe["legacy_history_to_terminal_ratio"]),
                "corrected_history_to_terminal_ratio": float(probe["corrected_history_to_terminal_ratio"]),
                "corrected_history_dominance_fraction": float(probe["corrected_history_dominance_fraction"]),
                "fast_to_slow_history_abs_ratio": float(probe["fast_to_slow_history_abs_ratio"]),
                "fast_to_slow_terminal_abs_ratio": float(probe["fast_to_slow_terminal_abs_ratio"]),
                "fast_basis_recency_ratio_gap": float(probe["fast_to_slow_terminal_abs_ratio"] - probe["fast_to_slow_history_abs_ratio"]),
                "unit_dual_history_to_terminal_ratio": float(probe["unit_dual_history_to_terminal_ratio"]),
                "hidden_expected_action_match_fraction": float(probe["hidden_expected_action_match_fraction"]),
                "hidden_sampled_probability_mean": float(probe["hidden_sampled_probability_mean"]),
                "terminal_sampled_probability_mean": float(probe["terminal_sampled_probability_mean"]),
            }
        subject_isolation = bool(
            not record["subject_path_uses_terminal_selector"]
            and not record["subject_path_uses_latest_selector_for_credit"]
            and not record["subject_path_uses_outcome_identity_for_credit"]
            and not record["subject_path_uses_a7_or_causal_resolver"]
            and record["subject_path_temporal_mix_fixed_zero"]
            and not record["observer_counterfactual_writes_back"]
            and record["replays_g4_intact_rng_identity"]
        )
        rows.append({
            "seed": int(record["seed"]),
            "forward_source_qualified": bool(source_forward and subject_isolation),
            "corrected_history_dominance_source_qualified": bool(source_corrected_dominance and subject_isolation),
            "existing_dual_basis_recency_separation_source_qualified": bool(source_dual_separation and subject_isolation),
            "subject_path_isolation": subject_isolation,
            "schemes": scheme_rows,
        })

    required = int(q["required_qualified_sources"])
    forward_count = sum(int(row["forward_source_qualified"]) for row in rows)
    dominance_count = sum(int(row["corrected_history_dominance_source_qualified"]) for row in rows)
    dual_count = sum(int(row["existing_dual_basis_recency_separation_source_qualified"]) for row in rows)
    if forward_count >= required and dominance_count >= required and dual_count >= required:
        status = "QUALIFIED-CORRECTED-CUMULATIVE-HISTORY-DOMINANCE-WITH-EXISTING-DUAL-BASIS-RECENCY-SEPARATION"
    elif forward_count >= required and dominance_count < required:
        status = "G4-HISTORY-DOMINANCE-LOCALIZATION-NOT-QUALIFIED-AFTER-CAUSAL-BOUNDARY-CORRECTION"
    elif forward_count >= required:
        status = "CORRECTED-HISTORY-DOMINANCE-OBSERVED-DUAL-BASIS-SEPARATION-NOT-QUALIFIED"
    else:
        status = "G5-FORWARD-SOURCE-HEALTH-NOT-QUALIFIED"
    return {
        "schema": ASSESSMENT_SCHEMA,
        "status": status,
        "source_count": len(rows),
        "required_qualified_sources": required,
        "forward_qualified_source_count": int(forward_count),
        "corrected_history_dominance_source_count": int(dominance_count),
        "dual_basis_recency_separation_source_count": int(dual_count),
        "source_results": rows,
        "target_file_sha256": target.get("target_file_sha256"),
        "study_file_sha256": None,
        "authorized_claims": [
            "terminal sampled-policy eligibility must be decomposed after activation decay and before the terminal commit",
            "observer-only dual slow/fast traces can diagnose recency separation while subject temporal mix remains zero",
        ],
        "forbidden_claims": [
            "the observer unit dual combination is an authorized subject-side credit rule",
            "latest or terminal Action selection is authorized",
            "G5 establishes reversal adaptation",
            "dual-timescale eligibility is sufficient for autonomous attribution or general reinforcement learning",
        ],
        "next_stage": (
            "test one graph-owned role-neutral temporal-mix candidate under the unchanged reversal task, without terminal/latest selection or decay retuning"
            if status == "QUALIFIED-CORRECTED-CUMULATIVE-HISTORY-DOMINANCE-WITH-EXISTING-DUAL-BASIS-RECENCY-SEPARATION"
            else (
                "do not promote cumulative-history dominance as the single G4 root cause; pair the frozen G4 reversal panel with corrected G5 geometry and distinguish effective reversed-Action exposure/policy confidence from thought-period Action accumulation before changing shared runtime"
                if forward_count >= required and dual_count >= required
                else "reopen the SG-11 root-cause class indicated by the failed diagnostic gate before changing shared runtime"
            )
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    report_path = Path(args.report).resolve()
    target_path = Path(args.target).resolve()
    report = json.loads(report_path.read_text(encoding="utf-8"))
    target = json.loads(target_path.read_text(encoding="utf-8"))
    target = dict(target)
    target["target_file_sha256"] = _sha256_file(target_path)
    result = assess(report, target)
    result["study_file_sha256"] = _sha256_file(report_path)
    _write_json(Path(args.output).resolve(), result)
    print(json.dumps({"status": result["status"], "dominance": result["corrected_history_dominance_source_count"], "dual": result["dual_basis_recency_separation_source_count"]}, indent=2))


if __name__ == "__main__":
    main()
