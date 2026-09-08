from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from studies.knowledge_compositional_donor_multi_hit_u0_formal_v1 import contract

HERE = Path(__file__).resolve().parent
OUT = HERE / "raw_closeout.json"
SCHEMA = "se-knowledge-compositional-donor-multi-hit-u0-formal-raw-closeout-v1"
INVOCATION_SCHEMA = "se-knowledge-compositional-donor-multi-hit-u0-formal-invocation-v1"
NEXT = contract.ASSESS_EXPERIMENT_ID


def _verify_canonical(record: dict[str, Any], *, label: str) -> str:
    body = dict(record)
    frozen = str(body.pop("canonical_sha256", ""))
    if not frozen or contract.canonical_sha256(body) != frozen:
        raise RuntimeError(f"{label} canonical drift")
    return frozen


def _raw_readout_keys(raw: dict[str, Any]) -> list[str]:
    out: list[str] = []
    for field in ("pretraining_readout", "posttraining_readout"):
        records = raw.get(field)
        if not isinstance(records, list):
            raise RuntimeError(f"raw {field} must be a list")
        for record in records:
            key = record.get("readout_key")
            if not isinstance(key, str) or not key:
                raise RuntimeError("raw readout key missing")
            out.append(key)
    return out


def build_closeout() -> dict[str, Any]:
    target_summary = contract.verify_target(require_result_root_absent=False)
    target = json.loads(contract.TARGET.read_text())
    root = contract.RESULT_ROOT
    if not root.is_dir():
        raise RuntimeError("formal result root missing")

    invocation_path = root / "INVOCATION.json"
    panel_path = root / "raw_panel.json"
    invalid_path = root / "EXECUTION_INVALID.json"
    if not invocation_path.is_file() or not panel_path.is_file():
        raise RuntimeError("formal top-level raw artifacts incomplete")
    if invalid_path.exists():
        raise RuntimeError("formal execution is explicitly invalid; do not close as complete raw")

    invocation = json.loads(invocation_path.read_text())
    expected_invocation = {
        "schema": INVOCATION_SCHEMA,
        "git_head": "453b29539955498ba26808b30d4f25dbfd270ff7",
        "target_sha256": contract.file_sha256(contract.TARGET),
        "target_canonical_sha256": target["canonical_sha256"],
        "max_workers": contract.MAX_WORKERS,
        "single_use_namespace_consumed_on_root_creation": True,
        "resume_retry_replacement_forbidden": True,
        "scientific_assessment_performed": False,
    }
    if invocation != expected_invocation:
        raise RuntimeError("formal invocation identity/contract drift")

    panel = json.loads(panel_path.read_text())
    panel_canonical = _verify_canonical(panel, label="formal raw panel")
    expected_panel = {
        "schema": contract.PANEL_SCHEMA,
        "status": "FINAL_RAW_PANEL_COMPLETE_UNASSESSED",
        "git_head": expected_invocation["git_head"],
        "target_canonical_sha256": target["canonical_sha256"],
        "target_file_sha256": contract.file_sha256(contract.TARGET),
        "unit_count": 2 * contract.SOURCE_COUNT,
        "E_unit_count": contract.SOURCE_COUNT,
        "F_unit_count": contract.SOURCE_COUNT,
        "logical_task_step_calls": contract.TOTAL_STEP_BUDGET,
        "expected_logical_task_step_calls": contract.TOTAL_STEP_BUDGET,
        "scientific_assessment_performed": False,
        "result_root_consumed": True,
        "resume_retry_replacement_forbidden": True,
    }
    for key, expected in expected_panel.items():
        if panel.get(key) != expected:
            raise RuntimeError(f"formal raw panel metadata drift: {key}")

    partials = sorted(p for p in root.rglob("*") if p.is_file() and ".partial" in p.name)
    if partials:
        raise RuntimeError("formal result root contains partial artifacts")

    finals = panel.get("finals")
    if not isinstance(finals, list) or len(finals) != 2 * contract.SOURCE_COUNT:
        raise RuntimeError("formal final pointer count drift")
    raw_dir = root / "raw"
    raw_files = sorted(raw_dir.glob("*.json")) if raw_dir.is_dir() else []
    if len(raw_files) != 2 * contract.SOURCE_COUNT:
        raise RuntimeError("formal raw unit file count drift")
    if (root / "invalid").exists() and any((root / "invalid").glob("*.json")):
        raise RuntimeError("formal invalid unit artifacts present")

    expected_units = {
        (int(unit["source_ordinal"]), str(unit["task"])): unit
        for unit in contract.task_units()
    }
    if len(expected_units) != 2 * contract.SOURCE_COUNT:
        raise RuntimeError("frozen task unit schedule is not unique")

    seen: set[tuple[int, str]] = set()
    raw_manifest: list[dict[str, Any]] = []
    readout_key_count = 0
    for pointer in finals:
        ident = (int(pointer.get("source_ordinal", -1)), str(pointer.get("task", "")))
        if ident in seen or ident not in expected_units:
            raise RuntimeError(f"formal final pointer identity drift: {ident}")
        seen.add(ident)
        unit = expected_units[ident]
        if int(pointer.get("task_seed", -1)) != int(unit["task_seed"]):
            raise RuntimeError(f"formal pointer task seed drift: {ident}")
        raw_path = Path(str(pointer.get("path", "")))
        if raw_path.parent != raw_dir or not raw_path.is_file():
            raise RuntimeError(f"formal pointer path drift/missing: {ident}")
        raw_file_sha = contract.file_sha256(raw_path)
        if raw_file_sha != pointer.get("sha256"):
            raise RuntimeError(f"formal raw file SHA drift: {ident}")

        raw = json.loads(raw_path.read_text())
        raw_canonical = _verify_canonical(raw, label=f"formal raw unit {ident}")
        exact_fields = {
            "schema": contract.RAW_UNIT_SCHEMA,
            "status": "FINAL_RAW_COMPLETE",
            "source_ordinal": unit["source_ordinal"],
            "source_endpoint": unit["source_endpoint"],
            "task": unit["task"],
            "task_seed": unit["task_seed"],
            "identity_namespace": unit["identity_namespace"],
            "identity_layout": unit["identity_layout"],
            "hidden_assignment": unit["hidden_assignment"],
            "body_baseline_ordinal": unit["body_baseline_ordinal"],
            "authoritative_training_step_calls": contract.H,
            "readout_clone_step_calls": contract.E_READOUT_PER_SOURCE if ident[1] == "E" else contract.F_READOUT_PER_SOURCE,
            "logical_task_step_calls": contract.H + (contract.E_READOUT_PER_SOURCE if ident[1] == "E" else contract.F_READOUT_PER_SOURCE),
            "scientific_assessment_performed": False,
        }
        for key, expected in exact_fields.items():
            if raw.get(key) != expected:
                raise RuntimeError(f"formal raw unit metadata drift {ident}: {key}")
        training_records = raw.get("training_records")
        if not isinstance(training_records, list) or len(training_records) != contract.H:
            raise RuntimeError(f"formal raw training record count drift: {ident}")
        expected_pre = 1 if ident[1] == "E" else 6
        expected_post = 2 if ident[1] == "E" else 12
        if len(raw.get("pretraining_readout", [])) != expected_pre or len(raw.get("posttraining_readout", [])) != expected_post:
            raise RuntimeError(f"formal raw readout record count drift: {ident}")
        keys = _raw_readout_keys(raw)
        if keys != unit["readout_keys"]:
            raise RuntimeError(f"formal raw readout-key schedule drift: {ident}")
        readout_key_count += len(keys)
        raw_manifest.append(
            {
                "source_ordinal": ident[0],
                "task": ident[1],
                "task_seed": int(unit["task_seed"]),
                "path": str(raw_path.relative_to(root)),
                "file_sha256": raw_file_sha,
                "canonical_sha256": raw_canonical,
                "logical_task_step_calls": int(raw["logical_task_step_calls"]),
            }
        )

    if seen != set(expected_units):
        raise RuntimeError("formal raw final denominator incomplete")
    if readout_key_count != contract.READOUT_STEP_BUDGET:
        raise RuntimeError("formal raw readout key count drift")
    observed_steps = sum(int(item["logical_task_step_calls"]) for item in raw_manifest)
    if observed_steps != contract.TOTAL_STEP_BUDGET:
        raise RuntimeError("formal raw logical step sum drift")

    raw_manifest.sort(key=lambda item: (item["source_ordinal"], item["task"]))
    value: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "RAW_COMPLETE_272_OF_272_IMMUTABLE_UNASSESSED",
        "target_canonical_sha256": target_summary["canonical_sha256"],
        "target_file_sha256": contract.file_sha256(contract.TARGET),
        "invocation_file_sha256": contract.file_sha256(invocation_path),
        "raw_panel_canonical_sha256": panel_canonical,
        "raw_panel_file_sha256": contract.file_sha256(panel_path),
        "raw_unit_manifest_sha256": contract.canonical_sha256(raw_manifest),
        "source_count": contract.SOURCE_COUNT,
        "completed_unit_count": len(raw_manifest),
        "E_unit_count": sum(item["task"] == "E" for item in raw_manifest),
        "F_unit_count": sum(item["task"] == "F" for item in raw_manifest),
        "partial_artifact_count": 0,
        "invalid_unit_count": 0,
        "formal_invocation_count": 1,
        "max_workers": contract.MAX_WORKERS,
        "training_step_calls": contract.TRAINING_STEP_BUDGET,
        "readout_step_calls": readout_key_count,
        "logical_task_step_calls": observed_steps,
        "result_root_consumed": True,
        "fresh_namespace_permanently_consumed": True,
        "resume_retry_replacement_forbidden": True,
        "all_final_pointer_sha_valid": True,
        "all_raw_unit_canonical_sha_valid": True,
        "raw_unit_identity_schedule_exact": True,
        "readout_key_schedule_exact": True,
        "scientific_assessment_performed": False,
        "scientific_distribution_aggregated": False,
        "D_classification_performed": False,
        "external_raw_payload_modified_during_closeout": False,
        "shared_runtime_change": False,
        "next_component": NEXT,
    }
    value["canonical_sha256"] = contract.canonical_sha256(value)
    return value


def main() -> None:
    value = build_closeout()
    OUT.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(value, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
