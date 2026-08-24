"""Run one frozen, recording-only natural E6 exposure observation.

The runner wraps the existing role-neutral natural trajectory observer.  It only
enables the already-admitted E6 lifecycle configuration and records runtime-owned
accounting as observer sidecars.  It never constructs a residual, selects a
candidate, or feeds an observer result back into the simulation.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, replace
import importlib.util
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "src"))

from se.subject_vm import SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA

from contract import (
    PANEL_SEEDS,
    PANEL_TICKS,
    REPORT_SCHEMA,
    STUDY_ID,
    verify_target,
)


BASE_PATH = (
    PROJECT
    / "studies"
    / "d1z_subject_vm_natural_trajectory_observation_v1"
    / "run_observation.py"
)
_SPEC = importlib.util.spec_from_file_location(
    "subject_vm_natural_trajectory_observation_v1", BASE_PATH
)
if _SPEC is None or _SPEC.loader is None:
    raise RuntimeError("could not load the frozen natural trajectory observer")
_BASE = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_BASE)

_BASE_SUBJECT_VM_CONFIG = _BASE.subject_vm_config
_BASE_RECORD_TICK = _BASE.record_tick
_ACCOUNTING_PREVIOUS: dict[int, dict[str, dict[str, int]]] = {}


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


def _numeric_fields(value: Any) -> dict[str, int | float]:
    if value is None:
        return {}
    data = asdict(value) if hasattr(value, "__dataclass_fields__") else dict(value)
    result: dict[str, int | float] = {}
    for key, item in data.items():
        if isinstance(item, (bool, int, float)):
            result[str(key)] = item
    return result


def _counter_snapshot(simulation: Any) -> dict[str, dict[str, int | float]]:
    runtime = simulation.subject_vm
    return {
        "scheduling": {
            key: int(value)
            for key, value in runtime.emission_credit_scheduling_accounting.items()
        },
        "lifecycle": {
            key: int(value)
            for key, value in runtime.emission_carrier_lifecycle_accounting.items()
        },
        "carrier": {
            key: int(value)
            for key, value in runtime.emission_carrier_accounting.items()
        },
        "ordinary_feedback": _numeric_fields(runtime.feedback_plasticity_accounting),
    }


def _counter_delta(
    current: dict[str, dict[str, int | float]],
    previous: dict[str, dict[str, int | float]],
) -> dict[str, dict[str, int | float]]:
    result: dict[str, dict[str, int | float]] = {}
    for group, fields in current.items():
        prior_fields = previous.get(group, {})
        result[group] = {
            key: value - prior_fields.get(key, 0)
            for key, value in fields.items()
            if isinstance(value, (int, float))
        }
    return result


def record_tick(simulation: Any) -> dict[str, Any]:
    """Reuse all natural provenance records and append E6 accounting only."""

    record = _BASE_RECORD_TICK(simulation)
    current = _counter_snapshot(simulation)
    previous = _ACCOUNTING_PREVIOUS.get(id(simulation), {})
    _ACCOUNTING_PREVIOUS[id(simulation)] = current
    record["e6_probe_accounting"] = {
        "lifecycle_enabled": bool(
            simulation.subject_vm.emission_carrier_lifecycle_enabled
        ),
        "cumulative": current,
        "delta": _counter_delta(current, previous),
        "observer_accounting_feed_back": False,
    }
    return record


def _canonical_sha256(value: Any) -> str:
    payload = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    import hashlib

    return hashlib.sha256(payload).hexdigest()


def _sum_deltas(records: list[dict[str, Any]]) -> dict[str, dict[str, int | float]]:
    total: dict[str, dict[str, int | float]] = {}
    for record in records:
        delta = record.get("e6_probe_accounting", {}).get("delta", {})
        for group, fields in delta.items():
            target = total.setdefault(group, {})
            for key, value in fields.items():
                target[key] = target.get(key, 0) + value
    return total


def run_observation(
    *, output_root: str | Path, seed: int, ticks: int, target: str | Path
) -> dict[str, Any]:
    if int(seed) not in PANEL_SEEDS:
        raise ValueError(f"natural E6 seed must be one of {PANEL_SEEDS}")
    if int(ticks) != PANEL_TICKS:
        raise ValueError(f"natural E6 ticks are frozen at {PANEL_TICKS}")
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
        _ACCOUNTING_PREVIOUS.clear()

    records = report.get("tick_records", [])
    final_accounting = (
        records[-1].get("e6_probe_accounting", {}).get("cumulative", {})
        if records
        else {}
    )
    report["schema"] = REPORT_SCHEMA
    report["study_id"] = STUDY_ID
    report["recording_only"] = True
    report["target_sha256"] = target_info["target_sha256"]
    report["e6_probe"] = {
        "configuration": {
            "pre_mask_candidate_evaluation_enabled": True,
            "entity_relation_working_set_enabled": True,
            "emission_credit_capture_enabled": True,
            "emission_credit_binding_enabled": True,
            "emission_carrier_consumption_enabled": True,
            "emission_carrier_lifecycle_schema": SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA,
        },
        "final_cumulative_accounting": final_accounting,
        "sum_of_per_tick_deltas": _sum_deltas(records),
        "observer_accounting_feed_back": False,
        "candidate_selection_or_ranking": False,
    }
    report["natural_capability_qualification"] = False
    report["goal_or_value_inference_performed"] = False
    report["observer_target_selection_performed"] = False
    report["claim_boundary"] = (
        "recording-only natural evaluation-context and E6 exposure/transport observation; "
        "matched/staged/consumed do not qualify natural learning, Goal/value, candidate "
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
                "e6_probe": report["e6_probe"],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
