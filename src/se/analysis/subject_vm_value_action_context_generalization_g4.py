"""Assessment for SG-11G4 Subject-Graph action/context generalization boundary."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from se.experiments.subject_vm_short_paired_study import _sha256_file, _write_json

ASSESSMENT_SCHEMA = "se-subject-vm-value-action-context-generalization-g4-assessment-v1"


def _scheme_checks(payload: dict[str, Any], q: dict[str, Any]) -> tuple[dict[str, bool], dict[str, bool]]:
    intact = payload["intact"]
    cut = payload["write-cut"]
    forward = {
        "intact_post": float(intact["post_forward"]["correct_probability_mean"]) >= float(q["minimum_forward_post_correct_probability"]),
        "intact_gain": float(intact["forward_gain"]) >= float(q["minimum_forward_learning_gain"]),
        "write_cut_zero": abs(float(cut["forward_gain"])) <= float(q["write_cut_gain_abs_max"]),
        "eight_action_surface": bool(intact["all_eight_actions_remain_in_policy_space"] and cut["all_eight_actions_remain_in_policy_space"]),
    }
    reversal = {
        "reversed_post": float(intact["post_reversed"]["correct_probability_mean"]) >= float(q["minimum_reversed_post_correct_probability"]),
        "reversal_gain": float(intact["reversal_gain"]) >= float(q["minimum_reversal_learning_gain"]),
        "old_mapping_suppressed": float(intact["forward_after_reversal"]["correct_probability_mean"]) <= float(q["maximum_old_mapping_probability_after_reversal"]),
        "write_cut_zero": abs(float(cut["reversal_gain"])) <= float(q["write_cut_gain_abs_max"]),
    }
    return forward, reversal


def assess(report: dict[str, Any], target: dict[str, Any]) -> dict[str, Any]:
    q = dict(target["qualification"])
    rows: list[dict[str, Any]] = []
    for record in report["records"]:
        scheme_results: dict[str, Any] = {}
        forward_all = True
        reversal_all = True
        diagnostics: dict[str, Any] = {}
        for name, payload in record["schemes"].items():
            forward, reversal = _scheme_checks(payload, q)
            forward_ok = bool(all(forward.values()))
            reversal_ok = bool(all(reversal.values()))
            forward_all = bool(forward_all and forward_ok)
            reversal_all = bool(reversal_all and reversal_ok)
            intact = payload["intact"]
            scheme_results[name] = {
                "forward_qualified": forward_ok,
                "reversal_qualified": reversal_ok,
                "forward_checks": forward,
                "reversal_checks": reversal,
                "forward_gain": float(intact["forward_gain"]),
                "post_forward": float(intact["post_forward"]["correct_probability_mean"]),
                "reversal_gain": float(intact["reversal_gain"]),
                "post_reversed": float(intact["post_reversed"]["correct_probability_mean"]),
                "old_mapping_after_reversal": float(intact["forward_after_reversal"]["correct_probability_mean"]),
            }
            diagnostics[name] = intact.get("eligibility_history_probe")
        no_oracle = bool(
            not record["subject_path_uses_scalar_reward"]
            and not record["subject_path_uses_attribution_selector"]
            and not record["subject_path_uses_a7_or_causal_resolver"]
            and not record["subject_path_uses_candidate_credit_field"]
            and not record["subject_path_uses_bespoke_write"]
            and record["g3_selected_positive_value_direction_is_component_input"]
        )
        rows.append({
            "seed": int(record["seed"]),
            "forward_action_recoding_qualified": bool(forward_all and no_oracle),
            "reversal_adaptation_qualified": bool(reversal_all and no_oracle),
            "no_oracle_subject_path": no_oracle,
            "schemes": scheme_results,
            "eligibility_history_diagnostics": diagnostics,
        })
    required = int(q["required_qualified_sources"])
    forward_count = sum(int(r["forward_action_recoding_qualified"]) for r in rows)
    reversal_count = sum(int(r["reversal_adaptation_qualified"]) for r in rows)
    forward_pass = bool(forward_count >= required)
    reversal_pass = bool(reversal_count >= required)
    if forward_pass and reversal_pass:
        status = "QUALIFIED-ACTION-RECODING-AND-REVERSAL-ADAPTATION"
    elif forward_pass:
        status = "QUALIFIED-STATIC-ACTION-RECODING-GENERALIZATION-REVERSAL-ADAPTATION-NOT-QUALIFIED"
    else:
        status = "ACTION-RECODING-GENERALIZATION-NOT-QUALIFIED"
    return {
        "schema": ASSESSMENT_SCHEMA,
        "status": status,
        "source_count": len(rows),
        "forward_qualified_source_count": int(forward_count),
        "reversal_qualified_source_count": int(reversal_count),
        "required_qualified_sources": required,
        "source_results": rows,
        "target_file_sha256": target.get("target_file_sha256"),
        "study_file_sha256": None,
        "interpretation": (
            "Forward action-recoding and reversal adaptation are independent capability claims. "
            "The eligibility-history probe is observer-only descriptive evidence and is not a qualification gate. "
            "A forward-only qualification does not establish dynamic/context-reversal learning or a general value system."
        ),
    }


def main() -> None:
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--report", required=True); p.add_argument("--target", required=True); p.add_argument("--output", required=True)
    a = p.parse_args()
    report_path = Path(a.report).resolve(); target_path = Path(a.target).resolve()
    report = json.loads(report_path.read_text(encoding="utf-8")); target = json.loads(target_path.read_text(encoding="utf-8"))
    target = dict(target); target["target_file_sha256"] = _sha256_file(target_path)
    result = assess(report, target); result["study_file_sha256"] = _sha256_file(report_path)
    _write_json(Path(a.output).resolve(), result)
    print(json.dumps({"status": result["status"], "forward": result["forward_qualified_source_count"], "reversal": result["reversal_qualified_source_count"]}, indent=2))


if __name__ == "__main__":
    main()
