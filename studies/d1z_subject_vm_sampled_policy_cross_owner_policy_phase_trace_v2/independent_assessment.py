"""Single-use independent raw-only assessor for bounded multi-tick action divergence trace."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(STUDY))

from contract import (
    PANEL_SCHEMA,
    POST_INTERVENTION_TICKS,
    RAW_SCHEMA,
    RESULT_SUBDIR,
    STUDY_ID,
    TRACE_INVALID_STATUSES,
    WORLD_SEEDS,
    canonical_sha256,
    file_sha256,
    summarize_trace_window,
    verify_target,
)


def _artifact_integrity(trace_window: dict, arm: str) -> str | None:
    records = trace_window.get("records") or []
    artifact = trace_window.get(f"{arm}_sampling_artifact") or {}
    expected = sum(len(record.get(arm) or {}) for record in records)
    if int(artifact.get("event_count", -1)) != expected:
        return f"{arm.upper()}_SAMPLING_EVENT_COUNT_MISMATCH"
    if not records:
        return f"{arm.upper()}_EMPTY_TRACE_RECORDS"
    snapshots = [record.get(arm) or {} for record in records]
    if any(not snapshot for snapshot in snapshots):
        return f"{arm.upper()}_EMPTY_OWNER_SNAPSHOT"
    ticks = []
    for snapshot in snapshots:
        first_owner = next(iter(snapshot.values()))
        ticks.append(int(first_owner["random_context"]["tick"]))
    if artifact.get("first_tick") != ticks[0] or artifact.get("last_tick") != ticks[-1]:
        return f"{arm.upper()}_SAMPLING_TICK_RANGE_MISMATCH"
    return None


def _assess_world(payload: dict) -> dict:
    seed = int(payload["world_seed"])
    raw = str(payload.get("raw_status"))
    base = {"world_seed": seed, "raw_status": raw}
    if raw == "CENSOR_NO_GENERATION1_FIRST_WRITE_OPPORTUNITY":
        return {**base, "status": raw}
    if raw == "INVALID_BRANCH_BOUNDARY":
        return {**base, "status": "INVALID_FAIL_CLOSED", "invalid_reason": "INVALID_BRANCH_BOUNDARY"}
    if raw != "TRACE_WINDOW_COMPLETE_ASSESSMENT_NOT_RUN":
        return {**base, "status": "INVALID_FAIL_CLOSED", "invalid_reason": "UNKNOWN_RAW_STATUS"}

    boundary = payload.get("boundary", {})
    required = (
        "neutral_clone_exact_before_intervention",
        "neutral_intervention_scope_exact",
        "neutral_masked_post_intervention_matches_source",
        "preintent_world_body_equal",
        "future_learning_enabled_both_branches",
        "structure_identity_exact",
    )
    if not all(boundary.get(key) is True for key in required):
        return {**base, "status": "INVALID_FAIL_CLOSED", "invalid_reason": "BRANCH_BOUNDARY_FLAG_FALSE"}

    treated = str(boundary["treated_owner_key"])
    trace_window = payload.get("trace_window") or {}
    if int(trace_window.get("horizon_ticks", -1)) != POST_INTERVENTION_TICKS:
        return {**base, "status": "INVALID_FAIL_CLOSED", "invalid_reason": "TRACE_HORIZON_DRIFT"}
    records = trace_window.get("records") or []
    if int(trace_window.get("executed_post_intervention_ticks", -1)) != len(records):
        return {**base, "status": "INVALID_FAIL_CLOSED", "invalid_reason": "TRACE_EXECUTED_TICK_COUNT_DRIFT"}

    for arm in ("learned", "neutral"):
        reason = _artifact_integrity(trace_window, arm)
        if reason is not None:
            return {**base, "status": "INVALID_FAIL_CLOSED", "invalid_reason": reason}

    explicit_invalid = trace_window.get("window_invalid_reason")
    if explicit_invalid is not None:
        if trace_window.get("stop_reason") != "INVALID_TRACE_CONSISTENCY":
            return {**base, "status": "INVALID_FAIL_CLOSED", "invalid_reason": "INVALID_STOP_REASON_MISMATCH"}
        if explicit_invalid not in set(TRACE_INVALID_STATUSES):
            return {**base, "status": "INVALID_FAIL_CLOSED", "invalid_reason": "UNKNOWN_WINDOW_INVALID_REASON"}
        return {**base, "status": "INVALID_FAIL_CLOSED", "invalid_reason": str(explicit_invalid)}

    summary = summarize_trace_window(records, treated_owner_key=treated)
    if summary["status"] == "INVALID_FAIL_CLOSED":
        return {**base, **summary, "treated_owner_key": treated, "anchor_tick": int(payload["anchor"]["world_tick"])}
    expected_stop = "FIRST_ACTION_DIVERGENCE" if summary["status"] == "COMPLETE_ACTION_DIVERGENCE" else "HORIZON_EXHAUSTED"
    if trace_window.get("stop_reason") != expected_stop:
        return {**base, "status": "INVALID_FAIL_CLOSED", "invalid_reason": "TRACE_STOP_RULE_MISMATCH"}
    return {**base, **summary, "treated_owner_key": treated, "anchor_tick": int(payload["anchor"]["world_tick"])}


def assess(*, target: Path, result_root: Path) -> dict:
    info = verify_target(project=PROJECT, target=target)
    if result_root.name != RESULT_SUBDIR:
        raise ValueError("wrong result root")
    if list(result_root.glob("_partial_*")):
        raise RuntimeError("partials present; assessment forbidden")
    panel_path = result_root / "panel_report.json"
    manifest_path = result_root / "artifact_manifest.json"
    if panel_path.exists() or manifest_path.exists():
        raise FileExistsError("assessment artifacts already exist; no reassessment")

    artifacts = []
    rows = []
    for seed in WORLD_SEEDS:
        root = result_root / f"world_{seed}"
        report = root / "observation_report.json"
        world_manifest = root / "world_manifest.json"
        if not report.is_file() or not world_manifest.is_file():
            raise FileNotFoundError(root)
        manifest = json.loads(world_manifest.read_text(encoding="utf-8"))
        report_sha = file_sha256(report)
        if manifest.get("raw_report_sha256") != report_sha or manifest.get("scientific_assessment_performed") is not False:
            raise RuntimeError(f"world manifest integrity failed: {seed}")
        payload = json.loads(report.read_text(encoding="utf-8"))
        if payload.get("schema") != RAW_SCHEMA or int(payload.get("world_seed", -1)) != seed:
            raise RuntimeError(f"raw schema/seed mismatch: {seed}")
        rows.append(_assess_world(payload))
        artifacts.append({
            "world_seed": seed,
            "report_path": str(report.relative_to(result_root)),
            "report_sha256": report_sha,
            "manifest_path": str(world_manifest.relative_to(result_root)),
            "manifest_sha256": file_sha256(world_manifest),
        })

    invalid = [row for row in rows if row["status"] == "INVALID_FAIL_CLOSED"]
    censored = [row for row in rows if row["status"].startswith("CENSOR_")]
    action = [row for row in rows if row["status"] == "COMPLETE_ACTION_DIVERGENCE"]
    bounded = [row for row in rows if row["status"] == "COMPLETE_NO_ACTION_DIVERGENCE_WITHIN_HORIZON"]
    complete = action + bounded
    action_layer_counts = Counter(row.get("action_divergence_layer") for row in action)
    policy_layer_counts = Counter(row.get("first_policy_layer", "none") for row in complete)
    action_tick_counts = Counter(str(row.get("action_divergence_tick_offset")) for row in action)
    treated = sum(bool(row.get("treated_owner_action_first")) for row in action)
    cross = sum(bool(row.get("cross_owner_action_first")) for row in action)
    mixed = sum(bool(row.get("treated_owner_action_first")) and bool(row.get("cross_owner_action_first")) for row in action)

    artifact_manifest = {
        "schema": "se-subject-vm-bounded-action-trace-artifact-manifest-v2",
        "study_id": STUDY_ID,
        "target_canonical_sha256": info["canonical_sha256"],
        "artifacts": artifacts,
    }
    artifact_manifest["manifest_sha256"] = canonical_sha256(artifact_manifest)
    manifest_path.write_text(json.dumps(artifact_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    panel = {
        "schema": PANEL_SCHEMA,
        "study_id": STUDY_ID,
        "status": "INVALID_FAIL_CLOSED" if invalid else "COMPLETE_DIAGNOSTIC",
        "target_canonical_sha256": info["canonical_sha256"],
        "world_count": len(rows),
        "complete_diagnostic_worlds": len(complete),
        "censored_no_opportunity_worlds": len(censored),
        "invalid_worlds": len(invalid),
        "action_divergence_worlds": len(action),
        "bounded_no_action_divergence_worlds": len(bounded),
        "action_divergence_layer_counts": dict(sorted(action_layer_counts.items())),
        "first_policy_layer_counts": dict(sorted(policy_layer_counts.items())),
        "action_divergence_tick_offset_counts": dict(sorted(action_tick_counts.items(), key=lambda item: int(item[0]))),
        "treated_owner_action_first_worlds": treated,
        "cross_owner_action_first_worlds": cross,
        "mixed_owner_action_first_worlds": mixed,
        "world_results": rows,
        "selection_qualification": False,
        "baseline_promotion_authorized": False,
        "distributed_mediation_claimed": False,
        "latent_ownership_mechanism_admitted": False,
        "correlated_mutation_mechanism_admitted": False,
        "artifact_manifest_sha256": artifact_manifest["manifest_sha256"],
        "claim_boundary": "Bounded Action/intent manifestation diagnostic only; no Selection verdict and no automatic cross-owner mediation claim.",
    }
    panel["panel_report_sha256"] = canonical_sha256(panel)
    panel_path.write_text(json.dumps(panel, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return panel


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--result-root", required=True, type=Path)
    args = parser.parse_args()
    result = assess(target=args.target.resolve(), result_root=args.result_root.resolve())
    keys = (
        "status",
        "complete_diagnostic_worlds",
        "censored_no_opportunity_worlds",
        "invalid_worlds",
        "action_divergence_worlds",
        "bounded_no_action_divergence_worlds",
        "treated_owner_action_first_worlds",
        "cross_owner_action_first_worlds",
        "panel_report_sha256",
    )
    print(json.dumps({key: result[key] for key in keys}, ensure_ascii=False))


if __name__ == "__main__":
    main()
