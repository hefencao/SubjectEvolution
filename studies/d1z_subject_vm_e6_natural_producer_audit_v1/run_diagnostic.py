"""Run the frozen recording-only natural operation producer audit."""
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
    "subject_vm_natural_trajectory_observation_for_producer_audit", BASE_PATH
)
if _SPEC is None or _SPEC.loader is None:
    raise RuntimeError("could not load the frozen natural trajectory observer")
_BASE = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_BASE)
_BASE_SUBJECT_VM_CONFIG = _BASE.subject_vm_config
_BASE_RECORD_TICK = _BASE.record_tick


def subject_vm_config():
    """Reuse the natural observer and enable only the existing E6 lifecycle."""

    base = _BASE_SUBJECT_VM_CONFIG()
    plasticity = replace(
        base.feedback_plasticity,
        emission_carrier_consumption_enabled=True,
        emission_credit_binding_enabled=True,
        emission_carrier_lifecycle_schema=SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA,
    )
    return replace(base, feedback_plasticity=plasticity)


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
    operation_rows = []
    for index in np.flatnonzero(emitted).tolist():
        operation_rows.append(
            {
                "row": int(normalized.rows[index]),
                "cognition_ordinal": int(normalized.cognition_ordinals[index]),
                "entity_reference_bound": bool(entity_bound[index]),
                "entity_reference_entity_id": int(entity_ids[index]),
                "action_positive_count": int(action_counts[index]),
                "argument_positive_count": int(argument_counts[index]),
                "exact_one_action": bool(action_counts[index] == 1),
                "exactly_one_argument": bool(argument_counts[index] == 1),
            }
        )
    return {
        "schema": OPERATION_AUDIT_SCHEMA,
        "operation_present": True,
        "tick": int(normalized.tick),
        **counts,
        "candidate_keys_reconciled": candidate_keys.issubset(operation_keys),
        "candidate_rows": len(candidate_emissions),
        "candidate_rows_with_entity_argument": sum(
            int(item.get("target_entity_id", 0)) != 0
            and any(int(value) >= 0 for value in item.get("argument_coordinates", ()))
            for item in candidate_emissions
        ),
        "operation_rows": operation_rows,
    }


def record_tick(simulation: Any) -> dict[str, Any]:
    """Capture existing observer fields plus a non-interfering raw-operation audit."""

    record = _BASE_RECORD_TICK(simulation)
    record["producer_audit"] = _operation_audit(
        simulation, list(record.get("candidate_emissions", ()))
    )
    return record


def run_observation(
    *, output_root: str | Path, seed: int, ticks: int, target: str | Path
) -> dict[str, Any]:
    if int(seed) not in PANEL_SEEDS:
        raise ValueError(f"natural producer seed must be one of {PANEL_SEEDS}")
    if int(ticks) != PANEL_TICKS:
        raise ValueError(f"natural producer ticks are frozen at {PANEL_TICKS}")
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
    report["configuration_contract"] = {
        "raw_operation_observer_only": True,
        "observer_accounting_feed_back": False,
        "candidate_selection_or_ranking": False,
        "cross_operation_join": False,
        "natural_capability_qualification": False,
        "catalytic_qualification": False,
    }
    report["claim_boundary"] = (
        "recording-only natural operation-level producer/exposure audit; structural "
        "joint counts do not qualify natural E6 learning, Goal/value, candidate "
        "comparison/selection, lifecycle selection or catalytic capability"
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
    parser.add_argument("--ticks", type=int, default=PANEL_TICKS)
    args = parser.parse_args()
    report = run_observation(
        output_root=args.output_root,
        seed=int(args.seed),
        ticks=int(args.ticks),
        target=args.target,
    )
    print(
        json.dumps(
            {
                "study_id": STUDY_ID,
                "seed": int(args.seed),
                "target_sha256": report["target_sha256"],
                "producer_audit": report["producer_audit"],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
