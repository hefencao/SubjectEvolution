from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from contract import (
    EXECUTION_SCHEMA,
    LOG_ROOT,
    MAXIMUM_TOTAL_WORLD_STEPS,
    PHASE_STEPS_PER_SOURCE,
    RAW_SCHEMA,
    RESULT_ROOT,
    SEED_RESULT_SCHEMA,
    SEEDS,
    SOURCE_COUNT,
    canonical_sha256,
    verify_target,
)

HERE = Path(__file__).resolve().parent
OUT = HERE / "raw_closeout.json"
SCHEMA = "se-knowledge-natural-horizontal-exposure-raw-closeout-v1"
NEXT = "ASSESS_UNIFIED_SUBJECT_GRAPH_NATURAL_IMMEDIATE_HORIZONTAL_EPISTEMIC_EXPOSURE_PANEL"


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _record_sha(record: dict[str, Any]) -> str:
    body = dict(record)
    frozen = str(body.pop("record_sha256"))
    actual = canonical_sha256(body)
    if actual != frozen:
        raise RuntimeError(f"seed record canonical drift: {record.get('seed')}")
    return frozen


def build_closeout() -> dict[str, Any]:
    target_info = verify_target()
    target_sha = str(target_info["target_sha256"])
    if not RESULT_ROOT.is_dir() or not LOG_ROOT.is_dir():
        raise RuntimeError("formal raw/log roots are incomplete")

    partials = sorted(RESULT_ROOT.glob("_partial_seed_*"))
    if partials:
        raise RuntimeError("formal raw root contains partial seed directories")
    final_dirs = sorted(path for path in RESULT_ROOT.glob("seed_*") if path.is_dir())
    if len(final_dirs) != SOURCE_COUNT:
        raise RuntimeError("formal raw root does not contain exactly 32 final seed directories")

    execution_path = RESULT_ROOT / "execution.json"
    raw_path = RESULT_ROOT / "raw.json"
    execution = json.loads(execution_path.read_text())
    raw = json.loads(raw_path.read_text())

    if execution.get("schema") != EXECUTION_SCHEMA:
        raise RuntimeError("execution schema drift")
    expected_execution = {
        "target_sha256": target_sha,
        "requested_max_workers": 16,
        "resolved_max_workers": 16,
        "completed_source_count": SOURCE_COUNT,
        "expected_source_count": SOURCE_COUNT,
        "partial_source_count": 0,
        "world_steps_observed": MAXIMUM_TOTAL_WORLD_STEPS,
        "world_step_budget": MAXIMUM_TOTAL_WORLD_STEPS,
        "scientific_assessment_performed": False,
        "automatic_resume_rerun_overwrite": False,
    }
    for key, expected in expected_execution.items():
        if execution.get(key) != expected:
            raise RuntimeError(f"execution metadata drift: {key}")

    if raw.get("schema") != RAW_SCHEMA:
        raise RuntimeError("raw schema drift")
    expected_raw = {
        "target_sha256": target_sha,
        "source_count": SOURCE_COUNT,
        "world_steps": MAXIMUM_TOTAL_WORLD_STEPS,
        "requested_max_workers": 16,
        "resolved_max_workers": 16,
        "scientific_assessment_performed": False,
        "breadth_classification_performed": False,
        "bottleneck_classification_performed": False,
        "automatic_resume_rerun_overwrite": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    for key, expected in expected_raw.items():
        if raw.get(key) != expected:
            raise RuntimeError(f"raw metadata drift: {key}")
    raw_frozen_sha = str(raw.get("canonical_sha256", ""))
    raw_body = dict(raw)
    raw_body.pop("canonical_sha256", None)
    if canonical_sha256(raw_body) != raw_frozen_sha:
        raise RuntimeError("raw canonical SHA drift")

    sources = raw.get("sources")
    if not isinstance(sources, list) or len(sources) != SOURCE_COUNT:
        raise RuntimeError("raw source count/list drift")
    by_seed = {int(record.get("seed", -1)): record for record in sources}
    if tuple(sorted(by_seed)) != SEEDS:
        raise RuntimeError("raw source seed identity drift")

    manifest: list[dict[str, Any]] = []
    for seed in SEEDS:
        final = RESULT_ROOT / f"seed_{seed}"
        record_path = final / "seed_result.json"
        observer_path = final / "observer_detail.json"
        f1_path = final / "f1_record.json"
        if not (record_path.is_file() and observer_path.is_file() and f1_path.is_file()):
            raise RuntimeError(f"seed {seed} final artifacts incomplete")
        record = json.loads(record_path.read_text())
        if record != by_seed[seed]:
            raise RuntimeError(f"seed {seed} raw aggregate/seed record mismatch")
        if record.get("schema") != SEED_RESULT_SCHEMA:
            raise RuntimeError(f"seed {seed} result schema drift")
        if record.get("target_sha256") != target_sha or int(record.get("seed", -1)) != seed:
            raise RuntimeError(f"seed {seed} target/identity drift")
        if int(record.get("world_steps", -1)) != PHASE_STEPS_PER_SOURCE:
            raise RuntimeError(f"seed {seed} horizon drift")
        mechanical_flags = {
            "fixed_window_complete": True,
            "seed_replacement_used": False,
            "window_extension_used": False,
            "mutation_rate_rescue_used": False,
            "forced_signal_or_target_used": False,
            "later_readback_enabled": False,
            "scientific_assessment_performed": False,
            "selection_qualification": False,
            "V7_authorized": False,
        }
        for key, expected in mechanical_flags.items():
            if record.get(key) != expected:
                raise RuntimeError(f"seed {seed} mechanical flag drift: {key}")
        harness = record.get("harness", {})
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

        record_sha = _record_sha(record)
        observer = json.loads(observer_path.read_text())
        observer_sha = canonical_sha256(observer)
        if observer_sha != record.get("observer_detail_sha256"):
            raise RuntimeError(f"seed {seed} observer detail digest drift")
        f1_record = json.loads(f1_path.read_text())
        f1_sha = canonical_sha256(f1_record)
        if f1_sha != record.get("f1_record_sha256"):
            raise RuntimeError(f"seed {seed} F1 record digest drift")

        # source_flags and layer_counts are deliberately treated as opaque raw
        # payload in this unit. Their values are interpreted only by the later
        # assessor after this closeout is canonical.
        science_payload_sha = canonical_sha256(
            {
                "source_flags": record.get("source_flags"),
                "layer_counts": record.get("layer_counts"),
            }
        )
        manifest.append(
            {
                "seed": seed,
                "record_sha256": record_sha,
                "observer_detail_sha256": observer_sha,
                "f1_record_sha256": f1_sha,
                "opaque_science_payload_sha256": science_payload_sha,
            }
        )

    stdout_logs = sorted(LOG_ROOT.glob("seed_*.stdout.log"))
    stderr_logs = sorted(LOG_ROOT.glob("seed_*.stderr.log"))
    if len(stdout_logs) != SOURCE_COUNT or len(stderr_logs) != SOURCE_COUNT:
        raise RuntimeError("formal child log count drift")
    if any(path.stat().st_size != 0 for path in stderr_logs):
        raise RuntimeError("formal child stderr is nonempty")

    out: dict[str, Any] = {
        "schema": SCHEMA,
        "target_sha256": target_sha,
        "raw_canonical_sha256": raw_frozen_sha,
        "raw_file_sha256": file_sha256(raw_path),
        "execution_file_sha256": file_sha256(execution_path),
        "source_count": SOURCE_COUNT,
        "completed_source_count": SOURCE_COUNT,
        "partial_source_count": 0,
        "world_steps_observed": MAXIMUM_TOTAL_WORLD_STEPS,
        "world_step_budget": MAXIMUM_TOTAL_WORLD_STEPS,
        "requested_max_workers": 16,
        "resolved_max_workers": 16,
        "seed_manifest": manifest,
        "seed_manifest_sha256": canonical_sha256(manifest),
        "stdout_log_count": len(stdout_logs),
        "stderr_log_count": len(stderr_logs),
        "nonempty_stderr_log_count": 0,
        "formal_invocation_count": 1,
        "automatic_resume_rerun_overwrite": False,
        "scientific_assessment_performed": False,
        "breadth_classification_performed": False,
        "bottleneck_classification_performed": False,
        "science_payload_interpreted": False,
        "shared_runtime_change": False,
        "next_component": NEXT,
    }
    out["canonical_sha256"] = canonical_sha256(out)
    return out


def main() -> None:
    out = build_closeout()
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    summary = {key: out[key] for key in (
        "target_sha256",
        "raw_canonical_sha256",
        "source_count",
        "completed_source_count",
        "partial_source_count",
        "world_steps_observed",
        "world_step_budget",
        "seed_manifest_sha256",
        "nonempty_stderr_log_count",
        "formal_invocation_count",
        "scientific_assessment_performed",
        "science_payload_interpreted",
        "next_component",
        "canonical_sha256",
    )}
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
