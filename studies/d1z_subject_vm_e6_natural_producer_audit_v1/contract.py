"""Frozen contract and structural audit helpers for natural E6 exposure."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np


STUDY_ID = "SUBJECT-NN-E6-NATURAL-PRODUCER-AUDIT"
TARGET_SCHEMA = "se-subject-vm-e6-natural-producer-audit-target-v1"
REPORT_SCHEMA = "se-subject-vm-e6-natural-producer-audit-report-v1"
OPERATION_AUDIT_SCHEMA = "se-subject-vm-e6-natural-producer-operation-audit-v1"
BASE_STUDY_ID = "SUBJECT-NN-E6-NATURAL-EXPOSURE"
PANEL_SEEDS = tuple(range(91001, 91009))
PANEL_TICKS = 64
ACTION_PORTS = (8, 9, 10, 11, 12, 13, 14, 15)
ARGUMENT_PORTS = (16, 17, 18)


def canonical_sha256(value: Any) -> str:
    payload = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def target_source_paths() -> tuple[str, ...]:
    return (
        "docs/迭代/v0.264_E6自然联合context_producer审计.md",
        "studies/d1z_subject_vm_e6_natural_producer_audit_v1/README.md",
        "studies/d1z_subject_vm_e6_natural_producer_audit_v1/contract.py",
        "studies/d1z_subject_vm_e6_natural_producer_audit_v1/run_diagnostic.py",
        "studies/d1z_subject_vm_e6_natural_producer_audit_v1/study.json",
        "studies/d1z_subject_vm_e6_natural_producer_audit_v1/test_contract.py",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/study.json",
        "studies/d1z_subject_vm_e6_natural_exposure_v1/target.json",
    )


def build_target(*, project: Path) -> dict[str, Any]:
    source_identity = [
        {"path": path, "sha256": file_sha256(project / path)}
        for path in target_source_paths()
    ]
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "DEVELOPMENT_PROBE",
        "base_study_id": BASE_STUDY_ID,
        "panel": {
            "seeds": list(PANEL_SEEDS),
            "ticks_per_source": PANEL_TICKS,
            "same_panel_as": "SUBJECT-NN-E6-NATURAL-EXPOSURE",
        },
        "source_identity": source_identity,
        "configuration_contract": {
            "role_neutral_random_substrate": True,
            "pre_mask_candidate_evaluation_enabled": True,
            "entity_relation_working_set_enabled": True,
            "emission_credit_capture_enabled": True,
            "emission_credit_binding_enabled": True,
            "emission_carrier_consumption_enabled": True,
            "emission_carrier_lifecycle_schema": (
                "bounded-per-match-emission-credit-lifecycle-v1"
            ),
            "raw_operation_observer_only": True,
            "observer_accounting_feed_back": False,
            "candidate_selection_or_ranking": False,
            "cross_operation_join": False,
            "natural_capability_qualification": False,
            "catalytic_qualification": False,
        },
        "structural_groups": {
            "entity_reference": "runtime-resolved stable entity sidecar, not a semantic label",
            "action_ports": list(ACTION_PORTS),
            "argument_ports": list(ARGUMENT_PORTS),
            "joint_definition": (
                "one emitted operation row with a bound entity sidecar, exactly one positive "
                "Action port, and exactly one positive argument port"
            ),
        },
        "interpretation_contract": {
            "joint_positive": (
                "natural structural co-exposure exists; proceed only to a separate E6 "
                "exposure/consumption contract, not catalytic selection"
            ),
            "joint_zero_with_entity_argument_positive": (
                "natural producer/co-exposure boundary remains unresolved; supplied route "
                "support does not justify a new shared-runtime owner"
            ),
            "joint_zero_with_exact_shape_positive": (
                "review row-local transport/candidate reconciliation before interpreting "
                "the result as a producer gap"
            ),
        },
        "claim_boundary": (
            "recording-only natural operation-level producer/exposure audit; no natural "
            "E6 learning, Goal/value, candidate comparison/selection, lifecycle selection "
            "or catalytic qualification"
        ),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    if not target.is_file():
        raise FileNotFoundError(target)
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("natural producer target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {key: value for key, value in payload.items() if key != "canonical_sha256"}
    if not isinstance(canonical, str) or canonical_sha256(unsigned) != canonical:
        raise ValueError("natural producer target canonical identity mismatch")
    panel = payload.get("panel", {})
    if tuple(int(value) for value in panel.get("seeds", ())) != PANEL_SEEDS:
        raise ValueError("natural producer target seed panel mismatch")
    if int(panel.get("ticks_per_source", -1)) != PANEL_TICKS:
        raise ValueError("natural producer target tick panel mismatch")
    for entry in payload.get("source_identity", ()):
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            raise ValueError("natural producer source identity entry is invalid")
        source = project / entry["path"]
        if not source.is_file() or file_sha256(source) != entry.get("sha256"):
            raise ValueError(
                f"natural producer source identity mismatch: {entry.get('path')}"
            )
    return {
        "target_sha256": canonical,
        "panel_seeds": list(PANEL_SEEDS),
        "panel_ticks": PANEL_TICKS,
    }


def classify_operation_rows(
    *,
    emitted: Any,
    entity_bound: Any,
    action_positive_counts: Any,
    argument_positive_counts: Any,
) -> dict[str, Any]:
    """Count only same-row structural co-occurrence; never joins rows."""

    emitted_mask = np.asarray(emitted, dtype=bool)
    entity_mask = np.asarray(entity_bound, dtype=bool)
    action_counts = np.asarray(action_positive_counts, dtype=np.int32)
    argument_counts = np.asarray(argument_positive_counts, dtype=np.int32)
    shape = emitted_mask.shape
    if any(value.shape != shape for value in (entity_mask, action_counts, argument_counts)):
        raise ValueError("operation audit arrays must share one row shape")
    if np.any(action_counts < 0) or np.any(argument_counts < 0):
        raise ValueError("operation audit positive counts cannot be negative")

    emitted_entity = emitted_mask & entity_mask
    exact_action = action_counts == 1
    zero_or_one_argument = argument_counts <= 1
    exact_argument = argument_counts == 1
    emitted_exact_shape = emitted_mask & exact_action & exact_argument
    emitted_joint = emitted_entity & exact_action & exact_argument
    emitted_entity_argument = emitted_entity & (argument_counts >= 1)
    emitted_entity_candidate_shape = (
        emitted_entity & exact_action & zero_or_one_argument
    )
    histogram: dict[str, int] = {}
    for index in np.flatnonzero(emitted_mask).tolist():
        key = (
            f"entity={int(entity_mask[index])},"
            f"action={int(action_counts[index])},"
            f"argument={int(argument_counts[index])}"
        )
        histogram[key] = histogram.get(key, 0) + 1
    return {
        "rows_seen": int(emitted_mask.size),
        "emitted_rows": int(np.count_nonzero(emitted_mask)),
        "emitted_entity_reference_bound_rows": int(np.count_nonzero(emitted_entity)),
        "emitted_entity_argument_rows": int(np.count_nonzero(emitted_entity_argument)),
        "emitted_entity_exact_one_action_zero_or_one_argument_rows": int(
            np.count_nonzero(emitted_entity_candidate_shape)
        ),
        "emitted_exact_one_action_exactly_one_argument_rows": int(
            np.count_nonzero(emitted_exact_shape)
        ),
        "emitted_entity_exact_one_action_exactly_one_argument_rows": int(
            np.count_nonzero(emitted_joint)
        ),
        "structural_positive_histogram": histogram,
    }


def summarize_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate per-tick audits and enforce exact candidate-row reconciliation."""

    total: dict[str, int] = {
        "ticks": 0,
        "operation_present_ticks": 0,
        "rows_seen": 0,
        "emitted_rows": 0,
        "emitted_entity_reference_bound_rows": 0,
        "emitted_entity_argument_rows": 0,
        "emitted_entity_exact_one_action_zero_or_one_argument_rows": 0,
        "emitted_exact_one_action_exactly_one_argument_rows": 0,
        "emitted_entity_exact_one_action_exactly_one_argument_rows": 0,
        "candidate_rows": 0,
        "candidate_rows_with_entity_argument": 0,
    }
    histogram: dict[str, int] = {}
    reconciliation_failures = 0
    for record in records:
        total["ticks"] += 1
        audit = record.get("producer_audit")
        if not isinstance(audit, dict) or audit.get("schema") != OPERATION_AUDIT_SCHEMA:
            raise ValueError("missing or invalid per-tick producer audit")
        if bool(audit.get("operation_present")):
            total["operation_present_ticks"] += 1
        for key in (
            "rows_seen",
            "emitted_rows",
            "emitted_entity_reference_bound_rows",
            "emitted_entity_argument_rows",
            "emitted_entity_exact_one_action_zero_or_one_argument_rows",
            "emitted_exact_one_action_exactly_one_argument_rows",
            "emitted_entity_exact_one_action_exactly_one_argument_rows",
        ):
            total[key] += int(audit.get(key, 0))
        for key, value in dict(audit.get("structural_positive_histogram", {})).items():
            histogram[str(key)] = histogram.get(str(key), 0) + int(value)
        candidate_rows = list(record.get("candidate_emissions", ()))
        total["candidate_rows"] += len(candidate_rows)
        total["candidate_rows_with_entity_argument"] += sum(
            int(item.get("target_entity_id", 0)) != 0
            and any(int(value) >= 0 for value in item.get("argument_coordinates", ()))
            for item in candidate_rows
        )
        if not bool(audit.get("candidate_keys_reconciled", False)):
            reconciliation_failures += 1
    total["candidate_key_reconciliation_failures"] = reconciliation_failures
    total["structural_positive_histogram"] = histogram
    total["recording_only"] = True
    total["observer_accounting_feed_back"] = False
    total["candidate_selection_or_ranking"] = False
    total["natural_capability_qualification"] = False
    total["catalytic_qualification"] = False
    return total


__all__ = [
    "ACTION_PORTS",
    "ARGUMENT_PORTS",
    "BASE_STUDY_ID",
    "OPERATION_AUDIT_SCHEMA",
    "PANEL_SEEDS",
    "PANEL_TICKS",
    "REPORT_SCHEMA",
    "STUDY_ID",
    "TARGET_SCHEMA",
    "build_target",
    "canonical_sha256",
    "classify_operation_rows",
    "file_sha256",
    "summarize_records",
    "target_source_paths",
    "verify_target",
]
