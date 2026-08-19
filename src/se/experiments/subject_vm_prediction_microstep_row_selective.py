"""PRED-MR0: row-selective bounded cognitive microstep execution.

This study does not add cognitive depth.  It tightens the already-qualified MS0
scheduler so only rows whose QE0 request remains active execute an internal
activation.  Rows that stop keep their previous final activation metadata and
action potentials exactly.  Compute cost is therefore audited by extra
activation-row count rather than whole-batch wall time.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any
import hashlib
import json

import numpy as np

from . import subject_vm_prediction_query_emission as qe0
from . import subject_vm_prediction_bounded_cognitive_microstep as ms0
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-MR0"
TARGET_SCHEMA = "se-subject-vm-pred-mr0-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-mr0-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-mr0-development-report-v1"
DIAGNOSTIC_SEED_FAMILY = "719xx"
DEVELOPMENT_SEEDS = (72001, 72002, 72003, 72004)


@dataclass(frozen=True)
class Parameters:
    subjects: int = 16
    request_counts: tuple[int, ...] = (4, 8, 16)
    max_microsteps: int = 1

    def validate(self) -> None:
        if self.subjects != 16:
            raise ValueError("PRED-MR0 subject count changed")
        if self.request_counts != (4, 8, 16):
            raise ValueError("PRED-MR0 request density panel changed")
        if self.max_microsteps != 1:
            raise ValueError("PRED-MR0 microstep budget changed")


def _request_rows(seed: int, *, subjects: int, count: int) -> np.ndarray:
    rng = np.random.default_rng(int(seed) * 1009 + int(count))
    return np.sort(rng.choice(np.arange(subjects, dtype=np.int32), size=count, replace=False)).astype(np.int32)


def _run_density(*, seed: int, request_count: int) -> dict[str, Any]:
    p = qe0.Parameters(); p.validate()
    rows = np.arange(p.subjects, dtype=np.int32)
    requesting = _request_rows(seed, subjects=p.subjects, count=int(request_count))
    request_mask = np.zeros(p.subjects, dtype=bool); request_mask[requesting] = True
    stopped = rows[~request_mask]

    base = qe0._runtime(p)
    fixture = qe0._fixture(base, int(seed), p)
    assert base.storage is not None
    # Initial LRQ0 selection remains identical for all rows.  Only the historical
    # error -> QE0 emission path is disabled on stopped rows, so this assay
    # isolates scheduler row selection rather than memory selection.
    base.storage.node_feedback_gate[stopped, 0] = np.float32(0.0)
    base.storage.validate_internal()

    enabled = ms0._enable_ms0(base.clone(), max_microsteps=1, carry=True)
    disabled = ms0._enable_carry_only(base.clone())
    initial_enabled = qe0._initial_request(fixture, p, source="neutral-predictor")
    initial_disabled = qe0._initial_request(fixture, p, source="neutral-predictor")
    ms0._stage_initial_request(enabled, initial_enabled, tick=p.activation_tick, rows=rows)
    ms0._stage_initial_request(disabled, initial_disabled, tick=p.activation_tick, rows=rows)

    sim_enabled = ms0._simulation(enabled, p)
    sim_disabled = ms0._simulation(disabled, p)
    before_calls = int(enabled.activation_accounting.activation_calls)
    potentials_enabled = ms0.adapter.subject_vm_action_potentials(
        sim_enabled, rows, np.full(p.subjects, 5.0, np.float32),
        np.zeros((p.subjects, 4), np.float32), ms0._information(p.subjects),
    )
    potentials_disabled = ms0.adapter.subject_vm_action_potentials(
        sim_disabled, rows, np.full(p.subjects, 5.0, np.float32),
        np.zeros((p.subjects, 4), np.float32), ms0._information(p.subjects),
    )
    if potentials_enabled is None or potentials_disabled is None:
        raise RuntimeError("PRED-MR0 requires SubjectVM action potentials")
    trace = dict(enabled.last_cognitive_microstep_trace or {})
    if enabled._pending_thought_tokens is None or disabled._pending_thought_tokens is None:
        raise RuntimeError("PRED-MR0 requires pending final thought tokens")
    if enabled._pending_thought_event_recall is None or disabled._pending_thought_event_recall is None:
        raise RuntimeError("PRED-MR0 requires pending recall lineage")
    enabled_selection, _ = enabled._pending_thought_event_recall
    disabled_selection, _ = disabled._pending_thought_event_recall

    return {
        "request_count": int(request_count),
        "requesting_rows": requesting.astype(int).tolist(),
        "stopped_rows": stopped.astype(int).tolist(),
        "activation_call_delta": int(enabled.activation_accounting.activation_calls) - before_calls,
        "executed_microsteps": int(trace.get("executed_microsteps", 0)),
        "requested_rows_by_step": list(trace.get("requested_rows_by_step", ())),
        "executed_rows_by_step": list(trace.get("executed_rows_by_step", ())),
        "extra_activation_row_count": int(trace.get("extra_activation_row_count", 0)),
        "enabled_final_event_ids": np.asarray(enabled_selection.event_ids, np.uint64).astype(int).tolist(),
        "disabled_final_event_ids": np.asarray(disabled_selection.event_ids, np.uint64).astype(int).tolist(),
        "expected_match_ids": fixture["match_ids"].astype(int).tolist(),
        "expected_target_ids": fixture["target_ids"].astype(int).tolist(),
        "stopped_potentials_exact": bool(np.array_equal(potentials_enabled[stopped], potentials_disabled[stopped])),
        "stopped_tokens_exact": bool(np.array_equal(enabled._pending_thought_tokens.tokens[stopped], disabled._pending_thought_tokens.tokens[stopped])),
        "requesting_potentials_changed_any": bool(np.any(potentials_enabled[requesting] != potentials_disabled[requesting])),
        "internal_learning_writes_zero": int(trace.get("internal_eligibility_write_steps", 0)) == 0 and int(trace.get("internal_feedback_plasticity_steps", 0)) == 0,
        "tick_unchanged": int(sim_enabled.tick) == int(p.activation_tick),
    }


def assess_record(record: dict[str, Any]) -> dict[str, Any]:
    gates: dict[str, bool] = {}
    total_requested = 0
    total_extra_rows = 0
    for item in record["densities"]:
        requesting = np.asarray(item["requesting_rows"], np.int32)
        stopped = np.asarray(item["stopped_rows"], np.int32)
        enabled_ids = np.asarray(item["enabled_final_event_ids"], np.uint64)
        disabled_ids = np.asarray(item["disabled_final_event_ids"], np.uint64)
        match = np.asarray(item["expected_match_ids"], np.uint64)
        target = np.asarray(item["expected_target_ids"], np.uint64)
        count = int(item["request_count"])
        prefix = f"density_{count}"
        gates[f"{prefix}_only_requested_rows_execute"] = item["executed_rows_by_step"] == [count] and int(item["extra_activation_row_count"]) == count
        gates[f"{prefix}_requesting_rows_reach_target"] = bool(np.array_equal(enabled_ids[requesting], target[requesting]))
        gates[f"{prefix}_stopped_rows_keep_initial_parent"] = bool(np.array_equal(enabled_ids[stopped], match[stopped]))
        gates[f"{prefix}_disabled_all_keep_initial_parent"] = bool(np.array_equal(disabled_ids, match))
        gates[f"{prefix}_stopped_rows_byte_exact"] = bool(item["stopped_potentials_exact"] and item["stopped_tokens_exact"])
        gates[f"{prefix}_same_tick_no_learning_writes"] = bool(item["tick_unchanged"] and item["internal_learning_writes_zero"])
        total_requested += count
        total_extra_rows += int(item["extra_activation_row_count"])
    gates["extra_activation_rows_scale_exactly_with_requests"] = total_extra_rows == total_requested
    ok = bool(all(gates.values()))
    return {"gates": gates, "supported": ok, "status": "SUPPORTED" if ok else "NOT_SUPPORTED"}


def run_record(*, project: Path, seed: int, target_sha256: str, output_root: Path) -> dict[str, Any]:
    del project, output_root
    params = Parameters(); params.validate()
    record: dict[str, Any] = {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "target_sha256": str(target_sha256),
        "seed": int(seed),
        "parameters": {**asdict(params), "request_counts": list(params.request_counts)},
        "densities": [_run_density(seed=int(seed), request_count=count) for count in params.request_counts],
    }
    record["assessment"] = assess_record(record)
    record["record_sha256"] = _canonical_sha256({k: v for k, v in record.items() if k != "record_sha256"})
    return record


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


SOURCE_IDENTITY_PATHS = (
    "src/se/subject_vm/runtime.py",
    "src/se/subject_vm/recall_request.py",
    "src/se/runtime/subject_vm_activation.py",
    "src/se/experiments/subject_vm_prediction_bounded_cognitive_microstep.py",
    "src/se/experiments/subject_vm_prediction_microstep_row_selective.py",
    "tests/test_subject_vm_pred_ms0_bounded_cognitive_microstep.py",
    "tests/test_subject_vm_pred_mr0_row_selective_microstep_experiment.py",
    "studies/d1z_subject_vm_prediction_microstep_row_selective_pmr0_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_microstep_row_selective_pmr0_v1/independent_assessment.py",
    "studies/d1z_subject_vm_prediction_microstep_row_selective_pmr0_v1/LOCAL_RUN_COMMANDS.md",
    "docs/results/PRED_MR0_ROW_SELECTIVE_MICROSTEP_OWNER_AUDIT.md",
    "docs/迭代/v0.193_PRED_MR0_微步逐主体选择性执行.md",
)


def target_payload() -> dict[str, Any]:
    params = Parameters(); params.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "diagnostic_seed_family_excluded": DIAGNOSTIC_SEED_FAMILY,
        "parameters": {**asdict(params), "request_counts": list(params.request_counts)},
        "stop_conditions": [
            "Stop if row-selective execution requires a new cognitive owner, planner/Q/value/memory/world-model or changes MS0 query/stop semantics.",
            "Stop if non-requesting rows change action potentials, pending ThoughtEvent token, or final recall lineage relative to microstep-disabled control.",
            "Stop if extra activation-row count does not equal the rows that actually request the internal step.",
            "Stop if mixed-row execution repeats internal learning writes or advances world tick.",
            "Do not infer learned microstep usage, intermediate ThoughtEvent persistence or policy superiority from scheduler row selection.",
        ],
        "support_conditions": [
            "At request counts 4/8/16 of 16, only requested rows execute the internal activation and exactly those rows reach the frozen QE0 target memory.",
            "Non-requesting rows preserve microstep-disabled action potentials and pending ThoughtEvent tokens byte-exact and retain the initial matching-failure recall lineage.",
            "Extra activation-row count is exactly the sum of requesting rows across the density panel; no internal learning writes or world-tick advance occur.",
            "Independent raw-only assessor reproduces all frozen gates on fresh seeds.",
        ],
        "claim_boundary": "row-selective execution/cost semantics for already-qualified bounded MS0; not new cognitive depth, learned usage, intermediate ThoughtEvent persistence, planning or value",
        "formal_evidence": False,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    doc = target_payload()
    doc["source_identity"] = [{"path": path, "sha256": _sha(project / path)} for path in SOURCE_IDENTITY_PATHS]
    doc["canonical_sha256"] = _canonical_sha256(doc)
    _write_json(output, doc)
    return {"status": "WRITTEN", "target_sha256": doc["canonical_sha256"], "source_count": len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    doc = json.loads(target.read_text(encoding="utf-8"))
    canonical = str(doc.get("canonical_sha256", ""))
    body = {k: v for k, v in doc.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("PRED-MR0 canonical SHA mismatch")
    for key, value in target_payload().items():
        if doc.get(key) != value:
            raise ValueError(f"PRED-MR0 frozen target field changed: {key}")
    identities = doc.get("source_identity", [])
    if [item.get("path") for item in identities] != list(SOURCE_IDENTITY_PATHS):
        raise ValueError("PRED-MR0 source identity path set changed")
    for item in identities:
        if _sha(project / item["path"]) != item["sha256"]:
            raise ValueError(f"PRED-MR0 frozen source changed: {item['path']}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(identities)}


def assemble(*, project: Path, target: Path, raw_root: Path, output: Path) -> dict[str, Any]:
    verification = verify_target(project=project, target=target)
    records = []
    for seed in DEVELOPMENT_SEEDS:
        record = json.loads((raw_root / f"seed_{seed}.json").read_text(encoding="utf-8"))
        digest = record.pop("record_sha256")
        if _canonical_sha256(record) != digest:
            raise ValueError(f"PRED-MR0 record SHA mismatch seed {seed}")
        record["record_sha256"] = digest
        if record["target_sha256"] != verification["target_sha256"]:
            raise ValueError("PRED-MR0 target identity mismatch")
        records.append(record)
    report = {
        "schema": REPORT_SCHEMA,
        "stage": STAGE,
        "target_sha256": verification["target_sha256"],
        "source_count": len(records),
        "supported_source_count": sum(bool(r["assessment"]["supported"]) for r in records),
        "all_supported": all(bool(r["assessment"]["supported"]) for r in records),
        "statuses": {str(r["seed"]): r["assessment"]["status"] for r in records},
        "record_sha256": {str(r["seed"]): r["record_sha256"] for r in records},
        "claim_boundary": target_payload()["claim_boundary"],
    }
    _write_json(output, report)
    return report
