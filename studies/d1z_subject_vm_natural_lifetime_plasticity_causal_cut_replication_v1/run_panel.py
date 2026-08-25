"""Run the v0.275 fresh-seed natural lifetime plasticity causal-cut replication."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np


PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import se.subject_vm.runtime as runtime_module

from contract import (
    CONDITIONS,
    PANEL_SEEDS,
    PANEL_TICKS,
    THOUGHT_EVENT_CAPACITY,
    THOUGHT_EVENT_RETENTION_TICKS,
    assemble_panel,
    assess_pair,
    canonical_sha256,
    verify_target,
)


BASE_PATH = (
    PROJECT
    / "studies"
    / "d1z_subject_vm_natural_trajectory_observation_v1"
    / "run_observation.py"
)
BASE_SPEC = importlib.util.spec_from_file_location(
    "subject_vm_natural_trajectory_for_causal_cut_replication", BASE_PATH
)
if BASE_SPEC is None or BASE_SPEC.loader is None:
    raise RuntimeError("could not load the frozen natural trajectory observer")
BASE = importlib.util.module_from_spec(BASE_SPEC)
BASE_SPEC.loader.exec_module(BASE)
BASE_RECORD_TICK = BASE.record_tick
BASE_SUBJECT_VM_CONFIG = BASE.subject_vm_config


def _lifecycle_safe_subject_vm_config() -> Any:
    """Preregistered lifecycle-safe ThoughtEvent preflight (v0.232 contract).

    The base observer defaults to capacity 12, which is the documented
    insufficient capacity that fails closed on active causal ancestry; fresh
    seeds cannot be assumed to avoid that boundary.  No pair result had been
    observed when this override was preregistered.
    """

    from dataclasses import replace

    cfg = BASE_SUBJECT_VM_CONFIG()
    cfg = replace(
        cfg,
        thought_event=replace(
            cfg.thought_event,
            capacity_per_subject=THOUGHT_EVENT_CAPACITY,
            retention_ticks=THOUGHT_EVENT_RETENTION_TICKS,
        ),
    )
    if int(cfg.thought_event.capacity_per_subject) != THOUGHT_EVENT_CAPACITY:
        raise RuntimeError("causal-cut replication capacity preflight mismatch")
    if int(cfg.thought_event.retention_ticks) != THOUGHT_EVENT_RETENTION_TICKS:
        raise RuntimeError("causal-cut replication retention preflight mismatch")
    return cfg


def _candidate_signature(
    simulation: Any, candidate_rows: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Add proposer identity to the base observer's row-local candidate record."""

    entity_ids = np.asarray(simulation.entities.entity_id, dtype=np.uint64)
    signature: list[dict[str, Any]] = []
    for candidate in candidate_rows:
        row = int(candidate["row"])
        proposer_entity_id = (
            0
            if row < 0 or row >= entity_ids.size
            else int(entity_ids[row])
        )
        signature.append(
            {
                "proposer_entity_id": proposer_entity_id,
                "row": row,
                "action_id": int(candidate["action_id"]),
                "target_entity_id": int(candidate["target_entity_id"]),
                "argument_coordinates": [
                    int(value) for value in candidate["argument_coordinates"]
                ],
                "cognition_ordinal": int(candidate["cognition_ordinal"]),
                "ordinary_route": candidate["ordinary_route"],
                "world_success": candidate["world_success"],
            }
        )
    signature.sort(
        key=lambda item: (
            int(item["proposer_entity_id"]),
            int(item["row"]),
            int(item["cognition_ordinal"]),
            int(item["action_id"]),
            int(item["target_entity_id"]),
            tuple(item["argument_coordinates"]),
        )
    )
    return signature


def _record_tick(simulation: Any, *, condition: str) -> dict[str, Any]:
    record = BASE_RECORD_TICK(simulation)
    runtime = simulation.subject_vm
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("causal-cut replication panel requires SubjectVM storage")
    active_rows = np.flatnonzero(simulation.entities.alive).astype(np.int32)
    accounting = runtime.feedback_plasticity_accounting
    record["lifetime_audit"] = {
        "condition": condition,
        "active_entity_ids": [
            int(value) for value in simulation.entities.entity_id[active_rows].tolist()
        ],
        "candidate_signature": _candidate_signature(
            simulation, list(record.get("candidate_emissions", ()))
        ),
        "cumulative_updated_nodes": int(accounting.updated_nodes),
        "cumulative_updated_edges": int(accounting.updated_edges),
        "cumulative_applied_l1_delta": float(accounting.total_applied_l1_delta),
        "cumulative_routed_feedback_rows": int(accounting.routed_feedback_rows),
        "cumulative_modulated_rows": int(accounting.modulated_rows),
        "learned_node_l1_active": float(
            np.sum(
                np.abs(storage.node_learned_bias_delta[active_rows]),
                dtype=np.float64,
            )
        ),
        "learned_edge_l1_active": float(
            np.sum(
                np.abs(storage.edge_learned_forward_gate_delta[active_rows]),
                dtype=np.float64,
            )
        ),
        "feedback_plasticity_write_cut": condition == "feedback_plasticity_cut",
    }
    return record


def run_condition(
    *,
    seed: int,
    condition: str,
    output_root: Path,
) -> dict[str, Any]:
    if condition not in CONDITIONS:
        raise ValueError(f"unknown causal-cut replication condition: {condition}")
    original_execute = runtime_module.execute_activation
    original_record = BASE.record_tick
    BASE.subject_vm_config = _lifecycle_safe_subject_vm_config

    def record_tick(simulation: Any) -> dict[str, Any]:
        return _record_tick(simulation, condition=condition)

    BASE.record_tick = record_tick
    if condition == "feedback_plasticity_cut":

        def cut_execute(*args: Any, **kwargs: Any) -> Any:
            kwargs["enable_feedback_plasticity_writes"] = False
            return original_execute(*args, **kwargs)

        runtime_module.execute_activation = cut_execute
    try:
        report = BASE.run_observation(
            output_root=output_root,
            seed=int(seed),
            ticks=PANEL_TICKS,
        )
    finally:
        BASE.record_tick = original_record
        BASE.subject_vm_config = BASE_SUBJECT_VM_CONFIG
        runtime_module.execute_activation = original_execute
    report["condition"] = condition
    report["feedback_plasticity_write_cut"] = condition == "feedback_plasticity_cut"
    report["lifecycle_safe_execution"] = True
    report["thought_event_capacity_per_subject"] = THOUGHT_EVENT_CAPACITY
    report["thought_event_retention_ticks"] = THOUGHT_EVENT_RETENTION_TICKS
    (output_root / "observation_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return report


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def run_panel(
    *,
    target: Path,
    output_root: Path,
    overwrite: bool = False,
) -> dict[str, Any]:
    target_info = verify_target(project=PROJECT, target=target)
    panel_path = output_root / "panel_report.json"
    if panel_path.exists() and not overwrite:
        raise FileExistsError(panel_path)
    output_root.mkdir(parents=True, exist_ok=True)
    pairs: list[dict[str, Any]] = []
    for seed in PANEL_SEEDS:
        reports: dict[str, dict[str, Any]] = {}
        for condition in CONDITIONS:
            condition_root = output_root / f"seed_{seed}" / condition
            condition_root.mkdir(parents=True, exist_ok=True)
            reports[condition] = run_condition(
                seed=int(seed),
                condition=condition,
                output_root=condition_root,
            )
        pair = assess_pair(
            reports["intact"],
            reports["feedback_plasticity_cut"],
        )
        pair["intact_report_sha256"] = _file_sha256(
            output_root
            / f"seed_{seed}"
            / "intact"
            / "observation_report.json"
        )
        pair["cut_report_sha256"] = _file_sha256(
            output_root
            / f"seed_{seed}"
            / "feedback_plasticity_cut"
            / "observation_report.json"
        )
        pairs.append(pair)
    report = assemble_panel(pairs)
    report["target_sha256"] = target_info["target_sha256"]
    report["output_root_policy"] = "project-external"
    unsigned = dict(report)
    report["panel_report_sha256"] = canonical_sha256(unsigned)
    panel_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_panel(
        target=args.target.resolve(),
        output_root=args.output_root.resolve(),
        overwrite=bool(args.overwrite),
    )
    print(
        json.dumps(
            {
                "study_id": report["study_id"],
                "target_sha256": report["target_sha256"],
                "status": report["status"],
                "intact_update_source_count": report[
                    "intact_update_source_count"
                ],
                "trajectory_divergence_source_count": report[
                    "trajectory_divergence_source_count"
                ],
                "replicated_source_count": report[
                    "causal_cut_replicated_source_count"
                ],
                "panel_report_sha256": report["panel_report_sha256"],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
