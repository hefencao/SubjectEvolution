"""Assess preregistered SG-11G0 graph-native delayed-learning evidence."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

ASSESSMENT_SCHEMA = "se-subject-vm-unified-graph-delayed-learning-g0-assessment-v1"
TARGET_SCHEMA = "se-subject-vm-unified-graph-delayed-learning-g0-target-v1"
STUDY_SCHEMA = "se-subject-vm-unified-graph-delayed-learning-g0-study-v1"
ARMS = (
    "intact",
    "plasticity-write-cut-equal-update",
    "zero-recall-content",
    "feedback-holder-shuffle",
)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def assess(target_path: str | Path, study_path: str | Path) -> dict[str, Any]:
    target_path = Path(target_path).resolve()
    study_path = Path(study_path).resolve()
    target = json.loads(target_path.read_text(encoding="utf-8"))
    study = json.loads(study_path.read_text(encoding="utf-8"))
    if target.get("schema") != TARGET_SCHEMA or target.get("status") != "PREREGISTERED":
        raise ValueError("SG-11G0 assessment requires a preregistered target")
    if study.get("schema") != STUDY_SCHEMA:
        raise ValueError("SG-11G0 assessment received incompatible study report")
    identity = study.get("preregistered_target", {})
    if identity.get("target_file_sha256") != _sha256_file(target_path):
        raise ValueError("SG-11G0 study report is not bound to the supplied target")
    expected_seeds = tuple(int(v) for v in target["formal_seeds"])
    hidden_horizons = tuple(int(v) for v in target["parameters"]["hidden_ticks"])
    q = target["qualification"]
    records = study.get("records", [])
    by_key: dict[tuple[int, int, str], dict[str, Any]] = {}
    for record in records:
        key = (int(record["seed"]), int(record["hidden_ticks"]), str(record["arm"]))
        if key in by_key:
            raise ValueError(f"duplicate SG-11G0 formal record: {key}")
        by_key[key] = record
    expected_keys = {
        (seed, hidden, arm)
        for seed in expected_seeds
        for hidden in hidden_horizons
        for arm in ARMS
    }
    if set(by_key) != expected_keys:
        missing = sorted(expected_keys - set(by_key))
        extra = sorted(set(by_key) - expected_keys)
        raise ValueError(f"SG-11G0 formal record set mismatch: missing={missing[:4]} extra={extra[:4]}")

    source_assessments: list[dict[str, Any]] = []
    qualified_sources = 0
    for seed in expected_seeds:
        horizon_rows: list[dict[str, Any]] = []
        source_ok = True
        for hidden in hidden_horizons:
            arm = {name: by_key[(seed, hidden, name)] for name in ARMS}
            intact = arm["intact"]
            cut = arm["plasticity-write-cut-equal-update"]
            zero = arm["zero-recall-content"]
            shuffle = arm["feedback-holder-shuffle"]
            pre_exact = all(
                abs(float(rec["pre"]["correct_probability_mean"]) - float(q["pre_correct_probability_expected"]))
                <= float(q["pre_probability_abs_tolerance"])
                for rec in arm.values()
            )
            accounting_exact = all(
                int(rec["terminal_recall_rows"]) == int(q["expected_terminal_recall_rows_per_arm"])
                and int(rec["feedback_routed_rows"]) == int(q["expected_feedback_routed_rows_per_arm"])
                and int(rec["plasticity_updated_targets"]) == int(q["expected_updated_targets_per_arm"])
                and int(rec["plasticity_cost_units"]) == int(q["expected_plasticity_cost_units_per_arm"])
                and abs(float(rec["plasticity_accounted_energy_cost"]) - float(q["expected_accounted_energy_cost_per_arm"]))
                <= float(q["accounted_energy_abs_tolerance"])
                for rec in arm.values()
            )
            subject_path_clean = all(
                rec["subject_path_uses_attribution_selector"] is False
                and rec["subject_path_uses_a7_or_causal_resolver"] is False
                and rec["subject_path_uses_candidate_credit_field"] is False
                and rec["root_thought_is_graph_produced"] is True
                and rec["current_cue_removed_before_terminal_decision"] is True
                and rec["node_state_cleared_between_hidden_activations"] is True
                and rec["all_eight_actions_remain_in_policy_space"] is True
                and rec["fixed_feedback_sign_is_component_fixture_not_evolved_value"] is True
                for rec in arm.values()
            )
            intact_behavior = (
                float(intact["post"]["correct_probability_mean"]) >= float(q["intact_post_correct_probability_min"])
                and float(intact["learning_gain"]) >= float(q["intact_learning_gain_min"])
            )
            correspondence = (
                float(intact["learning_gain"]) - float(shuffle["learning_gain"])
                >= float(q["intact_minus_holder_shuffle_learning_gain_min"])
            )
            cut_collapse = abs(float(cut["learning_gain"])) <= float(q["write_cut_learning_gain_abs_max"])
            recall_collapse = abs(float(zero["learning_gain"])) <= float(q["zero_recall_learning_gain_abs_max"])
            horizon_ok = all((pre_exact, accounting_exact, subject_path_clean, intact_behavior, correspondence, cut_collapse, recall_collapse))
            source_ok = source_ok and horizon_ok
            horizon_rows.append({
                "hidden_ticks": hidden,
                "qualified": horizon_ok,
                "pre_probability_exact": pre_exact,
                "accounting_exact": accounting_exact,
                "subject_path_clean": subject_path_clean,
                "intact_behavior": intact_behavior,
                "feedback_holder_correspondence": correspondence,
                "write_cut_collapse": cut_collapse,
                "zero_recall_collapse": recall_collapse,
                "intact_pre": float(intact["pre"]["correct_probability_mean"]),
                "intact_post": float(intact["post"]["correct_probability_mean"]),
                "intact_gain": float(intact["learning_gain"]),
                "holder_shuffle_gain": float(shuffle["learning_gain"]),
                "intact_minus_holder_shuffle_gain": float(intact["learning_gain"] - shuffle["learning_gain"]),
            })
        if source_ok:
            qualified_sources += 1
        source_assessments.append({"seed": seed, "qualified": source_ok, "horizons": horizon_rows})

    qualified = qualified_sources >= int(q["minimum_qualified_sources"])
    status = (
        "QUALIFIED-CONTROLLED-POST-VALUE-GRAPH-NATIVE-DELAYED-LEARNING-PREREQUISITE"
        if qualified else
        "NOT-QUALIFIED-CONTROLLED-POST-VALUE-GRAPH-NATIVE-DELAYED-LEARNING-PREREQUISITE"
    )
    return {
        "schema": ASSESSMENT_SCHEMA,
        "status": status,
        "qualified": qualified,
        "qualified_sources": qualified_sources,
        "required_qualified_sources": int(q["minimum_qualified_sources"]),
        "formal_source_count": len(expected_seeds),
        "target_file": target_path.name,
        "target_file_sha256": _sha256_file(target_path),
        "study_file": study_path.name,
        "study_file_sha256": _sha256_file(study_path),
        "study_sha256": study["study_sha256"],
        "source_assessments": source_assessments,
        "claim_scope": target["claim_scope"],
        "autonomous_attribution_qualified": False,
        "evolved_value_qualified": False,
        "reinforcement_learning_qualified": False,
        "single_recall_general_sufficiency_qualified": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True)
    parser.add_argument("--study", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    result = assess(args.target, args.study)
    _write_json(Path(args.output).resolve(), result)
    print(json.dumps({"status": result["status"], "qualified_sources": result["qualified_sources"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
