"""Run the frozen recording-only long-horizon natural joint-exposure panel."""
from __future__ import annotations

import argparse
import importlib.util
import json
from dataclasses import replace
from pathlib import Path
import sys
from typing import Any

import numpy as np


PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "src"))

from se.subject_vm import SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA

from contract import (
    ACTION_PORTS,
    ARGUMENT_PORTS,
    OPERATION_AUDIT_SCHEMA,
    PANEL_SEEDS,
    PANEL_TICKS,
    REPORT_SCHEMA,
    STUDY_ID,
    THOUGHT_EVENT_CAPACITY,
    THOUGHT_EVENT_RETENTION_TICKS,
    classify_operation_rows,
    summarize_records,
    verify_target,
)


BASE_PATH = (
    PROJECT
    / "studies"
    / "d1z_subject_vm_natural_trajectory_observation_v1"
    / "run_observation.py"
)
_SPEC = importlib.util.spec_from_file_location(
    "subject_vm_natural_trajectory_observation_for_joint_long_horizon", BASE_PATH
)
if _SPEC is None or _SPEC.loader is None:
    raise RuntimeError("could not load the frozen natural trajectory observer")
_BASE = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_BASE)
_BASE_SUBJECT_VM_CONFIG = _BASE.subject_vm_config
_BASE_RECORD_TICK = _BASE.record_tick


def subject_vm_config():
    """Natural observer plus governed E6 lifecycle and lifecycle-safe ThoughtEvent."""

    base = _BASE_SUBJECT_VM_CONFIG()
    plasticity = replace(
        base.feedback_plasticity,
        emission_carrier_consumption_enabled=True,
        emission_credit_binding_enabled=True,
        emission_carrier_lifecycle_schema=SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA,
    )
    cfg = replace(
        base,
        feedback_plasticity=plasticity,
        thought_event=replace(
            base.thought_event,
            capacity_per_subject=THOUGHT_EVENT_CAPACITY,
            retention_ticks=THOUGHT_EVENT_RETENTION_TICKS,
        ),
    )
    if int(cfg.thought_event.capacity_per_subject) != THOUGHT_EVENT_CAPACITY:
        raise RuntimeError("joint long-horizon capacity preflight mismatch")
    if int(cfg.thought_event.retention_ticks) != THOUGHT_EVENT_RETENTION_TICKS:
        raise RuntimeError("joint long-horizon retention preflight mismatch")
    return cfg


def _operation_audit(
    simulation: Any, candidate_emissions: list[dict[str, Any]]
) -> dict[str, Any]:
    runtime = simulation.subject_vm
    operation = runtime.last_emitted_cognition_operation
    if operation is None:
        return {
            "schema": OPERATION_AUDIT_SCHEMA,
            "operation_present": False,
            "tick": int(simulation.tick),
            "candidate_keys_reconciled": len(candidate_emissions) == 0,
            "candidate_rows": len(candidate_emissions),
            "structural_positive_histogram": {},
            "operation_rows": [],
        }

    normalized = operation.normalized(
        row_count=int(np.asarray(operation.rows).size),
        token_width=int(np.asarray(operation.operation_tokens).shape[1]),
    )
    tokens = np.asarray(normalized.operation_tokens, dtype=np.float32)
    emitted = np.asarray(normalized.emitted, dtype=bool)
    entity_slots = np.asarray(normalized.entity_reference_slots, dtype=np.int16)
    entity_ids = np.asarray(normalized.entity_reference_entity_ids, dtype=np.uint64)
    entity_invalid = np.asarray(normalized.entity_reference_invalid, dtype=bool)
    entity_bound = (entity_slots >= 0) & (entity_ids != 0) & ~entity_invalid
    action_counts = np.count_nonzero(tokens[:, ACTION_PORTS] > 0.0, axis=1)
    argument_counts = np.count_nonzero(tokens[:, ARGUMENT_PORTS] > 0.0, axis=1)
    counts = classify_operation_rows(
        emitted=emitted,
        entity_bound=entity_bound,
        action_positive_counts=action_counts,
        argument_positive_counts=argument_counts,
    )

    operation_keys = {
        (int(row), int(ordinal))
        for row, ordinal, is_emitted in zip(
            np.asarray(normalized.rows, dtype=np.int32).tolist(),
            np.asarray(normalized.cognition_ordinals, dtype=np.int32).tolist(),
            emitted.tolist(),
        )
        if bool(is_emitted)
    }
    candidate_keys = {
        (int(item["row"]), int(item["cognition_ordinal"]))
        for item in candidate_emissions
    }
    return {
        "schema": OPERATION_AUDIT_SCHEMA,
        "operation_present": True,
        "tick": int(normalized.tick),
        **counts,
        "candidate_keys_reconciled": candidate_keys.issubset(operation_keys),
        "candidate_rows": len(candidate_emissions),
        "operation_rows": [],
    }


def record_tick(simulation: Any) -> dict[str, Any]:
    """Capture existing observer fields plus a non-interfering raw-operation audit."""

    record = _BASE_RECORD_TICK(simulation)
    record["producer_audit"] = _operation_audit(
        simulation, list(record.get("candidate_emissions", ()))
    )
    runtime = simulation.subject_vm
    record["e6_scheduling_accounting_snapshot"] = {
        key: int(value)
        for key, value in dict(runtime.emission_credit_scheduling_accounting).items()
    }
    record["e6_carrier_accounting_snapshot"] = {
        key: int(value)
        for key, value in dict(runtime.emission_carrier_accounting).items()
    }
    return record


def run_observation(
    *, output_root: str | Path, seed: int, ticks: int, target: str | Path
) -> dict[str, Any]:
    if int(seed) not in PANEL_SEEDS:
        raise ValueError(f"joint long-horizon seed must be one of {PANEL_SEEDS}")
    if int(ticks) != PANEL_TICKS:
        raise ValueError(f"joint long-horizon ticks are frozen at {PANEL_TICKS}")
    target_info = verify_target(project=PROJECT, target=Path(target))

    original_config = _BASE.subject_vm_config
    original_record_tick = _BASE.record_tick
    _BASE.subject_vm_config = subject_vm_config
    _BASE.record_tick = record_tick
    try:
        report = _BASE.run_observation(
            output_root=output_root, seed=int(seed), ticks=int(ticks)
        )
    finally:
        _BASE.subject_vm_config = original_config
        _BASE.record_tick = original_record_tick

    records = report.get("tick_records", [])
    report["schema"] = REPORT_SCHEMA
    report["study_id"] = STUDY_ID
    report["recording_only"] = True
    report["target_sha256"] = target_info["target_sha256"]
    report["producer_audit"] = summarize_records(records)

    scheduling: dict[str, int] = {}
    carrier: dict[str, int] = {}
    ordinary_targets = 0
    for record in records:
        for key, value in dict(record.get("e6_scheduling_accounting_snapshot", {})).items():
            scheduling[key] = scheduling.get(key, 0) + int(value)
        for key, value in dict(record.get("e6_carrier_accounting_snapshot", {})).items():
            carrier[key] = carrier.get(key, 0) + int(value)
        ordinary_targets += int(record.get("ordinary_feedback_updated_targets", 0))
    report["e6_scheduling_accounting_totals"] = dict(sorted(scheduling.items()))
    report["e6_carrier_accounting_totals"] = dict(sorted(carrier.items()))
    report["ordinary_feedback_updated_targets_total"] = ordinary_targets

    report["configuration_contract"] = {
        "raw_operation_observer_only": True,
        "observer_accounting_feed_back": False,
        "candidate_selection_or_ranking": False,
        "cross_operation_join": False,
        "e4_join_relaxation": False,
        "thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY,
        "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
        "natural_capability_qualification": False,
        "catalytic_qualification": False,
    }
    report["claim_boundary"] = (
        "recording-only long-horizon natural joint-exposure probe; structural joint "
        "counts do not qualify Exposure-gate closure, natural E6 learning, Goal/value, "
        "candidate comparison/selection, lifecycle selection or catalytic capability"
    )
    output = Path(output_root)
    (output / "observation_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True)
    parser.add_argument("--output-root", required=True)
    parser.add_argument("--seed", type=int, required=True)
    args = parser.parse_args()
    report = run_observation(
        output_root=args.output_root,
        seed=int(args.seed),
        ticks=PANEL_TICKS,
        target=args.target,
    )
    audit = report["producer_audit"]
    print(
        json.dumps(
            {
                "study_id": STUDY_ID,
                "seed": int(args.seed),
                "target_sha256": report["target_sha256"],
                "emitted_rows": audit["emitted_rows"],
                "joint_candidates": audit["candidate_joint_rows"],
                "joint_operations": audit[
                    "emitted_entity_exact_one_action_exactly_one_argument_rows"
                ],
                "first_joint_candidate_tick": audit["first_joint_candidate_tick"],
                "e6_scheduling_matched": report["e6_scheduling_accounting_totals"].get(
                    "matched", 0
                ),
                "e6_staged_rows": report["e6_carrier_accounting_totals"].get(
                    "staged_rows", 0
                ),
                "e6_consumed_rows": report["e6_carrier_accounting_totals"].get(
                    "consumed_rows", 0
                ),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
