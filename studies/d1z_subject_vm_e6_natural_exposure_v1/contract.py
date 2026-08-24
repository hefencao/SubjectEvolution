"""Frozen contract for the recording-only natural E6 exposure probe."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


STUDY_ID = "SUBJECT-NN-E6-NATURAL-EXPOSURE"
TARGET_SCHEMA = "se-subject-vm-e6-natural-exposure-target-v1"
REPORT_SCHEMA = "se-subject-vm-e6-natural-exposure-report-v1"
BASE_STUDY_ID = "SUBJECT-NN-WORLD-INTENT-NATURAL-OBSERVATION"
PANEL_SEEDS = tuple(range(91001, 91009))
PANEL_TICKS = 64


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
        "docs/迭代/v0.262_E6自然evaluation_context暴露recording-only探针.md",
        "studies/d1z_subject_vm_e6_natural_exposure_v1/contract.py",
        "studies/d1z_subject_vm_e6_natural_exposure_v1/run_probe.py",
        "studies/d1z_subject_vm_e6_natural_exposure_v1/study.json",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py",
        "studies/d1z_subject_vm_natural_trajectory_observation_v1/study.json",
    )


def build_target(*, project: Path) -> dict[str, Any]:
    identities = [
        {"path": path, "sha256": file_sha256(project / path)}
        for path in target_source_paths()
    ]
    unsigned = {
        "schema": TARGET_SCHEMA,
        "study_id": STUDY_ID,
        "evidence_class": "DEVELOPMENT_PROBE",
        "base_study_id": BASE_STUDY_ID,
        "panel_seeds": list(PANEL_SEEDS),
        "panel_ticks": PANEL_TICKS,
        "source_identity": identities,
        "configuration_contract": {
            "pre_mask_candidate_evaluation_enabled": True,
            "entity_relation_working_set_enabled": True,
            "emission_credit_capture_enabled": True,
            "emission_credit_binding_enabled": True,
            "emission_carrier_consumption_enabled": True,
            "emission_carrier_lifecycle_schema": (
                "bounded-per-match-emission-credit-lifecycle-v1"
            ),
            "observer_accounting_feed_back": False,
            "candidate_selection_or_ranking": False,
        },
        "claim_boundary": (
            "recording-only natural exposure/transport observation; no natural E6 "
            "learning, Goal/value, candidate comparison/selection, lifecycle selection "
            "or catalytic qualification"
        ),
    }
    return {**unsigned, "canonical_sha256": canonical_sha256(unsigned)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    if not target.is_file():
        raise FileNotFoundError(target)
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("schema") != TARGET_SCHEMA or payload.get("study_id") != STUDY_ID:
        raise ValueError("natural E6 target schema/study mismatch")
    canonical = payload.get("canonical_sha256")
    unsigned = {key: value for key, value in payload.items() if key != "canonical_sha256"}
    if not isinstance(canonical, str) or canonical_sha256(unsigned) != canonical:
        raise ValueError("natural E6 target canonical identity mismatch")
    if tuple(int(value) for value in payload.get("panel_seeds", ())) != PANEL_SEEDS:
        raise ValueError("natural E6 target seed panel mismatch")
    if int(payload.get("panel_ticks", -1)) != PANEL_TICKS:
        raise ValueError("natural E6 target tick panel mismatch")
    for entry in payload.get("source_identity", ()):
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            raise ValueError("natural E6 source identity entry is invalid")
        source = project / entry["path"]
        if not source.is_file() or file_sha256(source) != entry.get("sha256"):
            raise ValueError(f"natural E6 source identity mismatch: {entry.get('path')}")
    return {
        "target_sha256": canonical,
        "panel_seeds": list(PANEL_SEEDS),
        "panel_ticks": PANEL_TICKS,
    }
