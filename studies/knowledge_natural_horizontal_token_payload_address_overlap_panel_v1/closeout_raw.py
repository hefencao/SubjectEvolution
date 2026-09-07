from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from studies.knowledge_natural_horizontal_token_payload_address_overlap_panel_pipeline_preflight_v1.contract import (
    EXECUTION_SCHEMA,
    FRESH_IDENTITY_KIND,
    NATURAL_FIXTURE_KIND,
    PHASE_STEPS_PER_SOURCE,
    RAW_SCHEMA,
    SEED_SCHEMA,
    canonical_sha256,
    file_sha256,
    validate_seed_record,
    verify_target,
)

HERE = Path(__file__).resolve().parent
TARGET_PATH = HERE / "target.json"
OUT = HERE / "raw_closeout.json"
SCHEMA = "se-knowledge-natural-horizontal-token-payload-address-overlap-raw-closeout-v1"
SEED_RESULT_SCHEMA = "se-knowledge-natural-horizontal-token-payload-address-overlap-worker-result-v1"
NEXT = "ASSESS_UNIFIED_SUBJECT_GRAPH_NATURAL_HORIZONTAL_TOKEN_PAYLOAD_ADDRESS_OVERLAP_PANEL"
SOURCE_COUNT = 32
MAX_WORKERS = 16


def _verify_frozen_sha(record: dict[str, Any], field: str, label: str) -> str:
    body = dict(record)
    frozen = str(body.pop(field, ""))
    if not frozen or canonical_sha256(body) != frozen:
        raise RuntimeError(f"{label} canonical drift")
    return frozen


def _harness_exact(harness: dict[str, Any]) -> bool:
    return bool(
        harness.get("all_width111") is True
        and harness.get("all_operations") is True
        and harness.get("all_presence065") is True
        and harness.get("all_readback_disabled") is True
        and harness.get("standing_call_count") == 1
        and harness.get("ecological_call_count") == 1
        and harness.get("standing_owner_values") == [0.75]
        and harness.get("ecological_owner_values") == [0.01]
    )


def _stage_counts(records: list[dict[str, Any]]) -> dict[str, int]:
    return {
        "token_address_source_seed_count": sum(
            bool(r["token_address_ingress_any"]) for r in records
        ),
        "sender_float_nonzero_source_seed_count": sum(
            bool(r["same_packet_sender_float_nonzero_any"]) for r in records
        ),
        "sender_float_address_overlap_seed_count": sum(
            bool(r["same_packet_sender_float_address_overlap_any"]) for r in records
        ),
        "quantized_payload_nonzero_source_seed_count": sum(
            bool(r["same_packet_quantized_payload_nonzero_any"]) for r in records
        ),
        "quantized_payload_address_overlap_seed_count": sum(
            bool(r["same_packet_quantized_payload_address_overlap_any"]) for r in records
        ),
        "quantization_erased_address_overlap_seed_count": sum(
            bool(r["same_packet_quantization_erased_address_overlap_any"]) for r in records
        ),
    }


def build_closeout() -> dict[str, Any]:
    target = verify_target(TARGET_PATH, require_output_absent=False)
    target_sha = str(target["canonical_sha256"])
    seeds = [int(seed) for seed in target["seeds"]]
    result_root = Path(target["result_root"]).resolve()
    log_root = Path(target["log_root"]).resolve()
    if target["identity_kind"] != FRESH_IDENTITY_KIND or not target["fresh_identity_selected"]:
        raise RuntimeError("fresh77000 target identity drift")
    if len(seeds) != SOURCE_COUNT or int(target["phase_steps_per_source"]) != PHASE_STEPS_PER_SOURCE:
        raise RuntimeError("fresh77000 frozen scale drift")
    if int(target["maximum_total_world_steps"]) != SOURCE_COUNT * PHASE_STEPS_PER_SOURCE:
        raise RuntimeError("fresh77000 frozen world-step budget drift")
    if not result_root.is_dir() or not log_root.is_dir():
        raise RuntimeError("fresh77000 formal raw/log roots are incomplete")

    partials = sorted(result_root.glob("_partial_seed_*"))
    if partials:
        raise RuntimeError("fresh77000 raw root contains partial seed directories")
    final_dirs = sorted(path for path in result_root.glob("seed_*") if path.is_dir())
    if len(final_dirs) != SOURCE_COUNT:
        raise RuntimeError("fresh77000 raw root does not contain exactly32 final seed dirs")

    raw_path = result_root / "raw.json"
    execution_path = result_root / "execution.json"
    if not raw_path.is_file() or not execution_path.is_file():
        raise RuntimeError("fresh77000 top-level raw/execution artifacts missing")
    raw = json.loads(raw_path.read_text())
    execution = json.loads(execution_path.read_text())
    if raw.get("schema") != RAW_SCHEMA:
        raise RuntimeError("fresh77000 raw schema drift")
    raw_sha = _verify_frozen_sha(raw, "canonical_sha256", "fresh77000 raw")
    expected_raw = {
        "target_sha256": target_sha,
        "identity_kind": FRESH_IDENTITY_KIND,
        "fixture_kind": NATURAL_FIXTURE_KIND,
        "source_count": SOURCE_COUNT,
        "world_steps_per_source": PHASE_STEPS_PER_SOURCE,
        "total_world_steps": SOURCE_COUNT * PHASE_STEPS_PER_SOURCE,
        "independent_unit_count": SOURCE_COUNT,
        "scientific_assessment_performed": False,
        "zero_sparse_broad_classification_performed": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    for key, expected in expected_raw.items():
        if raw.get(key) != expected:
            raise RuntimeError(f"fresh77000 raw metadata drift: {key}")

    if execution.get("schema") != EXECUTION_SCHEMA:
        raise RuntimeError("fresh77000 execution schema drift")
    execution_sha = _verify_frozen_sha(execution, "canonical_sha256", "fresh77000 execution")
    expected_execution = {
        "target_sha256": target_sha,
        "identity_kind": FRESH_IDENTITY_KIND,
        "source_count": SOURCE_COUNT,
        "max_workers_requested": MAX_WORKERS,
        "max_workers_resolved": MAX_WORKERS,
        "top_level_raw_invocation_count": 1,
        "raw_file_sha256": file_sha256(raw_path),
        "raw_canonical_sha256": raw_sha,
        "scientific_assessment_performed": False,
        "zero_sparse_broad_classification_performed": False,
        "automatic_rerun_or_resume": False,
    }
    for key, expected in expected_execution.items():
        if execution.get(key) != expected:
            raise RuntimeError(f"fresh77000 execution metadata drift: {key}")
    if [int(seed) for seed in execution.get("completed_seeds", ())] != seeds:
        raise RuntimeError("fresh77000 execution completed seed identity drift")
    worker_pids = [int(pid) for pid in execution.get("worker_pids", ())]
    if len(worker_pids) != SOURCE_COUNT or len(set(worker_pids)) != SOURCE_COUNT:
        raise RuntimeError("fresh77000 worker process identity drift")

    raw_seed_records = raw.get("seed_records")
    if not isinstance(raw_seed_records, list) or len(raw_seed_records) != SOURCE_COUNT:
        raise RuntimeError("fresh77000 raw seed-record list drift")
    raw_by_seed = {int(record.get("seed", -1)): record for record in raw_seed_records}
    if sorted(raw_by_seed) != seeds:
        raise RuntimeError("fresh77000 raw seed identities drift")

    seed_manifest: list[dict[str, Any]] = []
    event_identity: set[tuple[int, int]] = set()
    for seed in seeds:
        final = result_root / f"seed_{seed}"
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
        if seed_result.get("identity_kind") != FRESH_IDENTITY_KIND:
            raise RuntimeError(f"seed {seed} fresh identity-kind drift")
        if seed_result.get("fixture_kind") != NATURAL_FIXTURE_KIND:
            raise RuntimeError(f"seed {seed} fixture-kind drift")
        if int(seed_result.get("world_steps", -1)) != PHASE_STEPS_PER_SOURCE:
            raise RuntimeError(f"seed {seed} horizon drift")
        flags = {
            "fixed_window_complete": True,
            "scientific_assessment_performed": False,
            "zero_sparse_broad_classification_performed": False,
            "seed_replacement_used": False,
            "window_extension_used": False,
            "forced_token_or_address_used": False,
            "fresh_identity": True,
            "selection_qualification": False,
            "V7_authorized": False,
        }
        for key, expected in flags.items():
            if seed_result.get(key) != expected:
                raise RuntimeError(f"seed {seed} mechanical flag drift: {key}")
        if not _harness_exact(dict(seed_result.get("harness", {}))):
            raise RuntimeError(f"seed {seed} exact Knowledge-ON harness drift")
        result_sha = _verify_frozen_sha(seed_result, "record_sha256", f"seed {seed} result")
        aggregate = seed_result.get("seed_record")
        if not isinstance(aggregate, dict) or aggregate != raw_by_seed[seed]:
            raise RuntimeError(f"seed {seed} raw aggregate mismatch")
        if aggregate.get("schema") != SEED_SCHEMA:
            raise RuntimeError(f"seed {seed} aggregate schema drift")
        validate_seed_record(aggregate)
        if int(aggregate["independent_unit_count"]) != 1:
            raise RuntimeError(f"seed {seed} independent-unit drift")
        for event in aggregate["events"]:
            identity = (seed, int(event["physical_signal_event_id"]))
            if identity in event_identity:
                raise RuntimeError("fresh77000 duplicate seed/physical-event identity")
            event_identity.add(identity)
        f1_record = json.loads(f1_path.read_text())
        f1_sha = canonical_sha256(f1_record)
        if f1_sha != seed_result.get("f1_record_sha256"):
            raise RuntimeError(f"seed {seed} F1 record digest drift")
        seed_manifest.append(
            {
                "seed": seed,
                "seed_result_sha256": result_sha,
                "seed_result_file_sha256": file_sha256(seed_result_path),
                "aggregate_record_sha256": aggregate["record_sha256"],
                "f1_record_sha256": f1_sha,
                "f1_record_file_sha256": file_sha256(f1_path),
                "ingress_event_count": int(aggregate["ingress_event_count"]),
                "token_address_source_event_count": int(
                    aggregate["token_address_source_event_count"]
                ),
                "token_address_ingress_any": bool(aggregate["token_address_ingress_any"]),
                "sender_float_nonzero_any": bool(
                    aggregate["same_packet_sender_float_nonzero_any"]
                ),
                "sender_float_address_overlap_any": bool(
                    aggregate["same_packet_sender_float_address_overlap_any"]
                ),
                "quantized_payload_nonzero_any": bool(
                    aggregate["same_packet_quantized_payload_nonzero_any"]
                ),
                "quantized_payload_address_overlap_any": bool(
                    aggregate["same_packet_quantized_payload_address_overlap_any"]
                ),
                "quantization_erased_address_overlap_any": bool(
                    aggregate["same_packet_quantization_erased_address_overlap_any"]
                ),
            }
        )

    records = [raw_by_seed[seed] for seed in seeds]
    reconstructed = _stage_counts(records)
    reconstructed.update(
        {
            "ingress_event_count": sum(int(r["ingress_event_count"]) for r in records),
            "token_address_source_event_count": sum(
                int(r["token_address_source_event_count"]) for r in records
            ),
        }
    )
    for key, expected in reconstructed.items():
        if raw.get(key) != expected:
            raise RuntimeError(f"fresh77000 raw aggregate count drift: {key}")

    # Mechanical monotonicity/typing only; no scientific breadth classification here.
    for record in records:
        s0 = bool(record["token_address_ingress_any"])
        s1 = bool(record["same_packet_sender_float_nonzero_any"])
        s2 = bool(record["same_packet_sender_float_address_overlap_any"])
        q1 = bool(record["same_packet_quantized_payload_nonzero_any"])
        s3 = bool(record["same_packet_quantized_payload_address_overlap_any"])
        qe = bool(record["same_packet_quantization_erased_address_overlap_any"])
        if s1 and not s0:
            raise RuntimeError("fresh77000 sender-nonzero without token-address source")
        if q1 and not s1:
            raise RuntimeError("fresh77000 quantized support without sender-float support")
        if s2 and not s1:
            raise RuntimeError("fresh77000 sender/address overlap without sender support")
        if s3 and not (s2 and q1):
            raise RuntimeError("fresh77000 quantized/address overlap stage drift")
        if qe and not s2:
            raise RuntimeError("fresh77000 quantization-erased/address overlap stage drift")

    stdout_logs = sorted(log_root.glob("seed_*.stdout.log"))
    stderr_logs = sorted(log_root.glob("seed_*.stderr.log"))
    if len(stdout_logs) != SOURCE_COUNT or len(stderr_logs) != SOURCE_COUNT:
        raise RuntimeError("fresh77000 child log count drift")
    nonempty_stderr = [path.name for path in stderr_logs if path.stat().st_size != 0]
    if nonempty_stderr:
        raise RuntimeError(f"fresh77000 child stderr nonempty: {nonempty_stderr}")

    out: dict[str, Any] = {
        "schema": SCHEMA,
        "target_canonical_sha256": target_sha,
        "target_file_sha256": file_sha256(TARGET_PATH),
        "target_source_identity_count": len(target["source_identity"]),
        "raw_canonical_sha256": raw_sha,
        "raw_file_sha256": file_sha256(raw_path),
        "execution_canonical_sha256": execution_sha,
        "execution_file_sha256": file_sha256(execution_path),
        "source_count": SOURCE_COUNT,
        "completed_source_count": SOURCE_COUNT,
        "partial_source_count": 0,
        "world_steps_per_source": PHASE_STEPS_PER_SOURCE,
        "world_steps_observed": SOURCE_COUNT * PHASE_STEPS_PER_SOURCE,
        "world_step_budget": SOURCE_COUNT * PHASE_STEPS_PER_SOURCE,
        "independent_unit_count": SOURCE_COUNT,
        "requested_max_workers": MAX_WORKERS,
        "resolved_max_workers": MAX_WORKERS,
        "seed_manifest": seed_manifest,
        "seed_manifest_sha256": canonical_sha256(seed_manifest),
        "stdout_log_count": len(stdout_logs),
        "stderr_log_count": len(stderr_logs),
        "nonempty_stderr_log_count": 0,
        "formal_invocation_count": 1,
        "automatic_rerun_or_resume": False,
        "raw_fact_counts": reconstructed,
        "raw_stage_monotonicity_valid": True,
        "external_raw_payload_modified_during_closeout": False,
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
                "classification_performed": value["zero_sparse_broad_classification_performed"],
                "next_component": value["next_component"],
                "canonical_sha256": value["canonical_sha256"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
