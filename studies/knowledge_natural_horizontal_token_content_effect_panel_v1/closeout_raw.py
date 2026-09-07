from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from studies.knowledge_natural_horizontal_token_content_effect_panel_pipeline_preflight_v1.contract import (
    EVENT_SCHEMA,
    NATURAL_FIXTURE_KIND,
    SEED_SCHEMA,
)
from studies.knowledge_natural_horizontal_token_content_effect_panel_v1.contract import (
    EXECUTION_SCHEMA,
    LOG_ROOT,
    MAXIMUM_TOTAL_WORLD_STEPS,
    PHASE_STEPS_PER_SOURCE,
    RAW_SCHEMA,
    RESULT_ROOT,
    SEED_RESULT_SCHEMA,
    SEEDS,
    SOURCE_COUNT,
    TARGET_PATH,
    canonical_sha256,
    verify_target,
)

HERE = Path(__file__).resolve().parent
OUT = HERE / "raw_closeout.json"
SCHEMA = "se-knowledge-natural-horizontal-token-content-effect-raw-closeout-v1"
NEXT = "ASSESS_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_CONTENT_EFFECT_PANEL"


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _verify_frozen_sha(record: dict[str, Any], field: str, label: str) -> str:
    body = dict(record)
    frozen = str(body.pop(field, ""))
    if not frozen or canonical_sha256(body) != frozen:
        raise RuntimeError(f"{label} canonical drift")
    return frozen


def _verify_seed_aggregate(record: dict[str, Any], seed: int) -> dict[str, Any]:
    if record.get("schema") != SEED_SCHEMA:
        raise RuntimeError(f"seed {seed} aggregate schema drift")
    if int(record.get("seed", -1)) != seed:
        raise RuntimeError(f"seed {seed} aggregate identity drift")
    if record.get("fixture_kind") != NATURAL_FIXTURE_KIND:
        raise RuntimeError(f"seed {seed} aggregate fixture kind drift")
    if int(record.get("independent_unit_count", -1)) != 1:
        raise RuntimeError(f"seed {seed} independent-unit drift")
    _verify_frozen_sha(record, "record_sha256", f"seed {seed} aggregate")

    events = record.get("events")
    if not isinstance(events, list):
        raise RuntimeError(f"seed {seed} events are not a list")
    if int(record.get("source_event_count", -1)) != len(events):
        raise RuntimeError(f"seed {seed} source event count drift")
    for event in events:
        if event.get("schema") != EVENT_SCHEMA or event.get("fixture_kind") != NATURAL_FIXTURE_KIND:
            raise RuntimeError(f"seed {seed} event schema/kind drift")
        # Formal v0.769 computes event_sha256 before v0.768 normalize_event()
        # adds the derived right_censored field. Preserve that historical scope
        # explicitly: validate the pre-normalization payload SHA here, while the
        # normalized event is integrity-bound by the seed aggregate record SHA
        # (and subsequently by the top-level raw canonical SHA).
        event_body = dict(event)
        frozen_event_sha = str(event_body.pop("event_sha256", ""))
        derived_right_censored = event_body.pop("right_censored", None)
        if not frozen_event_sha or canonical_sha256(event_body) != frozen_event_sha:
            raise RuntimeError(f"seed {seed} pre-normalization event SHA drift")
        expected_right_censored = event.get("followup_status") == "RIGHT_CENSORED"
        if derived_right_censored is not expected_right_censored:
            raise RuntimeError(f"seed {seed} derived right_censored drift")

    available = [event for event in events if event.get("followup_status") == "AVAILABLE"]
    censored = [event for event in events if event.get("followup_status") == "RIGHT_CENSORED"]
    positive = [event for event in available if event.get("primary_effect_positive") is True]
    if int(record.get("evaluable_event_count", -1)) != len(available):
        raise RuntimeError(f"seed {seed} evaluable event count drift")
    if int(record.get("right_censored_event_count", -1)) != len(censored):
        raise RuntimeError(f"seed {seed} censored event count drift")
    if int(record.get("positive_event_count", -1)) != len(positive):
        raise RuntimeError(f"seed {seed} positive event count drift")
    if bool(record.get("seed_source_support")) != bool(events):
        raise RuntimeError(f"seed {seed} source support drift")
    if bool(record.get("seed_evaluable_support")) != bool(available):
        raise RuntimeError(f"seed {seed} evaluable support drift")
    if bool(record.get("seed_effect_support")) != bool(positive):
        raise RuntimeError(f"seed {seed} effect support drift")
    return {
        "seed": seed,
        "aggregate_record_sha256": record["record_sha256"],
        "source_event_count": len(events),
        "evaluable_event_count": len(available),
        "right_censored_event_count": len(censored),
        "positive_event_count": len(positive),
    }


def build_closeout() -> dict[str, Any]:
    target = verify_target(TARGET_PATH, require_result_roots_absent=False)
    target_sha = str(target["target_sha256"])
    if not RESULT_ROOT.is_dir() or not LOG_ROOT.is_dir():
        raise RuntimeError("fresh76900 formal raw/log roots are incomplete")

    partials = sorted(RESULT_ROOT.glob("_partial_seed_*"))
    if partials:
        raise RuntimeError("fresh76900 raw root contains partial seed directories")
    final_dirs = sorted(path for path in RESULT_ROOT.glob("seed_*") if path.is_dir())
    if len(final_dirs) != SOURCE_COUNT:
        raise RuntimeError("fresh76900 raw root does not contain exactly32 final seed dirs")

    raw_path = RESULT_ROOT / "raw.json"
    execution_path = RESULT_ROOT / "execution.json"
    if not raw_path.is_file() or not execution_path.is_file():
        raise RuntimeError("fresh76900 top-level raw/execution artifacts missing")
    raw = json.loads(raw_path.read_text())
    execution = json.loads(execution_path.read_text())

    if raw.get("schema") != RAW_SCHEMA:
        raise RuntimeError("fresh76900 raw schema drift")
    raw_sha = _verify_frozen_sha(raw, "canonical_sha256", "fresh76900 raw")
    expected_raw = {
        "target_sha256": target_sha,
        "source_count": SOURCE_COUNT,
        "world_steps_per_source": PHASE_STEPS_PER_SOURCE,
        "total_world_steps": MAXIMUM_TOTAL_WORLD_STEPS,
        "independent_unit_count": SOURCE_COUNT,
        "scientific_assessment_performed": False,
        "zero_sparse_broad_classification_performed": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    for key, expected in expected_raw.items():
        if raw.get(key) != expected:
            raise RuntimeError(f"fresh76900 raw metadata drift: {key}")

    if execution.get("schema") != EXECUTION_SCHEMA:
        raise RuntimeError("fresh76900 execution schema drift")
    execution_sha = _verify_frozen_sha(
        execution, "canonical_sha256", "fresh76900 execution"
    )
    expected_execution = {
        "target_sha256": target_sha,
        "source_count": SOURCE_COUNT,
        "max_workers_requested": 16,
        "max_workers_resolved": 16,
        "top_level_raw_invocation_count": 1,
        "raw_file_sha256": file_sha256(raw_path),
        "raw_canonical_sha256": raw_sha,
        "assessment_performed": False,
        "automatic_rerun_or_resume": False,
    }
    for key, expected in expected_execution.items():
        if execution.get(key) != expected:
            raise RuntimeError(f"fresh76900 execution metadata drift: {key}")
    if tuple(execution.get("completed_seeds", ())) != SEEDS:
        raise RuntimeError("fresh76900 execution completed seed identity drift")

    raw_seed_records = raw.get("seed_records")
    if not isinstance(raw_seed_records, list) or len(raw_seed_records) != SOURCE_COUNT:
        raise RuntimeError("fresh76900 raw seed-record list drift")
    raw_by_seed = {int(record.get("seed", -1)): record for record in raw_seed_records}
    if tuple(sorted(raw_by_seed)) != SEEDS:
        raise RuntimeError("fresh76900 raw seed identities drift")

    seed_manifest: list[dict[str, Any]] = []
    all_event_ids: set[tuple[int, int]] = set()
    for seed in SEEDS:
        final = RESULT_ROOT / f"seed_{seed}"
        seed_result_path = final / "seed_result.json"
        f1_path = final / "f1_record.json"
        if not seed_result_path.is_file() or not f1_path.is_file():
            raise RuntimeError(f"seed {seed} final artifacts incomplete")
        seed_result = json.loads(seed_result_path.read_text())
        if seed_result.get("schema") != SEED_RESULT_SCHEMA:
            raise RuntimeError(f"seed {seed} result schema drift")
        if int(seed_result.get("seed", -1)) != seed:
            raise RuntimeError(f"seed {seed} result identity drift")
        if seed_result.get("target_sha256") != target_sha:
            raise RuntimeError(f"seed {seed} target identity drift")
        if seed_result.get("fixture_kind") != NATURAL_FIXTURE_KIND:
            raise RuntimeError(f"seed {seed} result fixture kind drift")
        if int(seed_result.get("world_steps", -1)) != PHASE_STEPS_PER_SOURCE:
            raise RuntimeError(f"seed {seed} horizon drift")
        mechanical_flags = {
            "fixed_window_complete": True,
            "scientific_assessment_performed": False,
            "effect_breadth_classification_performed": False,
            "seed_replacement_used": False,
            "window_extension_used": False,
            "rate_rescue_used": False,
            "consumed_760_rerun": False,
            "selection_qualification": False,
            "V7_authorized": False,
        }
        for key, expected in mechanical_flags.items():
            if seed_result.get(key) != expected:
                raise RuntimeError(f"seed {seed} mechanical flag drift: {key}")
        harness = seed_result.get("harness", {})
        if not (
            harness.get("all_width111") is True
            and harness.get("all_operations") is True
            and harness.get("all_presence065") is True
            and harness.get("all_readback_disabled") is True
            and harness.get("standing_call_count") == 1
            and harness.get("ecological_call_count") == 1
            and harness.get("standing_owner_values") == [0.75]
            and harness.get("ecological_owner_values") == [0.01]
        ):
            raise RuntimeError(f"seed {seed} exact Knowledge-ON harness drift")
        seed_result_sha = _verify_frozen_sha(
            seed_result, "record_sha256", f"seed {seed} result"
        )
        aggregate = seed_result.get("seed_record")
        if aggregate != raw_by_seed[seed]:
            raise RuntimeError(f"seed {seed} raw aggregate mismatch")
        summary = _verify_seed_aggregate(aggregate, seed)
        if int(seed_result.get("token_source_count", -1)) != summary["source_event_count"]:
            raise RuntimeError(f"seed {seed} token source count drift")
        for event in aggregate["events"]:
            identity = (seed, int(event["source_id"]))
            if identity in all_event_ids:
                raise RuntimeError("fresh76900 duplicate seed/source event identity")
            all_event_ids.add(identity)

        f1_record = json.loads(f1_path.read_text())
        f1_sha = canonical_sha256(f1_record)
        if f1_sha != seed_result.get("f1_record_sha256"):
            raise RuntimeError(f"seed {seed} F1 record digest drift")
        seed_manifest.append(
            {
                **summary,
                "seed_result_sha256": seed_result_sha,
                "seed_result_file_sha256": file_sha256(seed_result_path),
                "f1_record_sha256": f1_sha,
                "f1_record_file_sha256": file_sha256(f1_path),
                "seed_status": aggregate["seed_status"],
            }
        )

    # Reconstruct only raw counts. Do not apply the preregistered classification.
    reconstructed = {
        "seed_source_support_count": sum(
            bool(raw_by_seed[seed]["seed_source_support"]) for seed in SEEDS
        ),
        "seed_evaluable_support_count": sum(
            bool(raw_by_seed[seed]["seed_evaluable_support"]) for seed in SEEDS
        ),
        "seed_effect_support_count": sum(
            bool(raw_by_seed[seed]["seed_effect_support"]) for seed in SEEDS
        ),
        "token_source_event_count": sum(
            int(raw_by_seed[seed]["source_event_count"]) for seed in SEEDS
        ),
        "evaluable_event_count": sum(
            int(raw_by_seed[seed]["evaluable_event_count"]) for seed in SEEDS
        ),
        "right_censored_event_count": sum(
            int(raw_by_seed[seed]["right_censored_event_count"]) for seed in SEEDS
        ),
        "positive_event_count": sum(
            int(raw_by_seed[seed]["positive_event_count"]) for seed in SEEDS
        ),
    }
    for key, expected in reconstructed.items():
        if raw.get(key) != expected:
            raise RuntimeError(f"fresh76900 raw aggregate count drift: {key}")

    status_names = (
        "SOURCE_ABSENT",
        "SOURCE_PRESENT_RIGHT_CENSORED_ONLY",
        "EVALUABLE_NO_EFFECT",
        "EVALUABLE_EFFECT_PRESENT",
    )
    reconstructed_status = {
        status: sum(raw_by_seed[seed]["seed_status"] == status for seed in SEEDS)
        for status in status_names
    }
    if raw.get("seed_status_counts") != reconstructed_status:
        raise RuntimeError("fresh76900 seed status count drift")

    stdout_logs = sorted(LOG_ROOT.glob("seed_*.stdout.log"))
    stderr_logs = sorted(LOG_ROOT.glob("seed_*.stderr.log"))
    if len(stdout_logs) != SOURCE_COUNT or len(stderr_logs) != SOURCE_COUNT:
        raise RuntimeError("fresh76900 child log count drift")
    if any(path.stat().st_size != 0 for path in stderr_logs):
        raise RuntimeError("fresh76900 child stderr is nonempty")

    out: dict[str, Any] = {
        "schema": SCHEMA,
        "target_sha256": target_sha,
        "raw_canonical_sha256": raw_sha,
        "raw_file_sha256": file_sha256(raw_path),
        "execution_canonical_sha256": execution_sha,
        "execution_file_sha256": file_sha256(execution_path),
        "source_count": SOURCE_COUNT,
        "completed_source_count": SOURCE_COUNT,
        "partial_source_count": 0,
        "world_steps_observed": MAXIMUM_TOTAL_WORLD_STEPS,
        "world_step_budget": MAXIMUM_TOTAL_WORLD_STEPS,
        "independent_unit_count": SOURCE_COUNT,
        "requested_max_workers": 16,
        "resolved_max_workers": 16,
        "seed_manifest": seed_manifest,
        "seed_manifest_sha256": canonical_sha256(seed_manifest),
        "stdout_log_count": len(stdout_logs),
        "stderr_log_count": len(stderr_logs),
        "nonempty_stderr_log_count": 0,
        "formal_invocation_count": 1,
        "automatic_rerun_or_resume": False,
        "raw_fact_counts": reconstructed,
        "raw_seed_status_counts": reconstructed_status,
        "event_sha_scope": "PRE_NORMALIZATION_BEFORE_DERIVED_RIGHT_CENSORED",
        "event_sha_scope_defect_observed": True,
        "all_event_pre_normalization_sha_valid": True,
        "normalized_event_integrity_authority": "SEED_AGGREGATE_RECORD_SHA_PLUS_TOP_LEVEL_RAW_CANONICAL_SHA",
        "normalized_event_payload_modified_during_closeout": False,
        "scientific_assessment_performed": False,
        "zero_sparse_broad_classification_performed": False,
        "raw_science_interpreted": False,
        "shared_runtime_change": False,
        "next_component": NEXT,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    value = build_closeout()
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(
        json.dumps(
            {
                "completed": f"{value['completed_source_count']}/{value['source_count']}",
                "partial": value["partial_source_count"],
                "world_steps": value["world_steps_observed"],
                "formal_invocation_count": value["formal_invocation_count"],
                "nonempty_stderr": value["nonempty_stderr_log_count"],
                "raw_canonical_sha256": value["raw_canonical_sha256"],
                "execution_canonical_sha256": value["execution_canonical_sha256"],
                "seed_manifest_sha256": value["seed_manifest_sha256"],
                "raw_fact_counts": value["raw_fact_counts"],
                "raw_seed_status_counts": value["raw_seed_status_counts"],
                "classification_performed": value[
                    "zero_sparse_broad_classification_performed"
                ],
                "next_component": value["next_component"],
                "canonical_sha256": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
