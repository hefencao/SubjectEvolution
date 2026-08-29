"""Run one frozen seed pair and write raw arm reports only."""
from __future__ import annotations

import argparse
from dataclasses import replace
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
from typing import Any

import numpy as np

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(STUDY))

import se.subject_vm.runtime as runtime_module
from contract import (
    CONDITIONS,
    PANEL_SEEDS,
    PANEL_TICKS,
    THOUGHT_EVENT_CAPACITY,
    THOUGHT_EVENT_RETENTION_TICKS,
    verify_target,
)

BASE_PATH = PROJECT / "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py"
BASE_SPEC = importlib.util.spec_from_file_location("general_lifetime_learning_base_observer", BASE_PATH)
if BASE_SPEC is None or BASE_SPEC.loader is None:
    raise RuntimeError("could not load natural trajectory observer")
BASE = importlib.util.module_from_spec(BASE_SPEC)
BASE_SPEC.loader.exec_module(BASE)


def _lifecycle_safe_subject_vm_config() -> Any:
    cfg = BASE.subject_vm_config()
    cfg = replace(
        cfg,
        thought_event=replace(
            cfg.thought_event,
            capacity_per_subject=THOUGHT_EVENT_CAPACITY,
            retention_ticks=THOUGHT_EVENT_RETENTION_TICKS,
        ),
    )
    if cfg.feedback_plasticity.emission_credit_binding_enabled:
        raise RuntimeError("general lifetime qualification requires E6 binding disabled")
    if cfg.feedback_plasticity.emission_carrier_consumption_enabled:
        raise RuntimeError("general lifetime qualification requires E6 consumption disabled")
    return cfg


def _learned_state(storage: Any, row: int) -> dict[str, Any]:
    node = np.asarray(storage.node_learned_bias_delta[row], dtype=np.float32)
    edge = np.asarray(storage.edge_learned_forward_gate_delta[row], dtype=np.float32)
    digest = hashlib.sha256()
    digest.update(node.tobytes(order="C")); digest.update(edge.tobytes(order="C"))
    return {
        "row": int(row),
        "owner_entity_id": int(storage.owner_entity_id[row]),
        "owner_subject_id": int(storage.owner_subject_id[row]),
        "learned_state_sha256": digest.hexdigest(),
        "learned_l1": float(np.sum(np.abs(node), dtype=np.float64) + np.sum(np.abs(edge), dtype=np.float64)),
        "learned_node_nonzero": int(np.count_nonzero(node)),
        "learned_edge_nonzero": int(np.count_nonzero(edge)),
    }


def _owner_states(simulation: Any) -> list[dict[str, Any]]:
    storage = simulation.subject_vm.storage
    if storage is None:
        raise RuntimeError("general lifetime qualification requires SubjectVM storage")
    rows = np.flatnonzero(storage.occupied).astype(np.int32)
    values = [_learned_state(storage, int(row)) for row in rows.tolist()]
    values.sort(key=lambda item: (item["owner_entity_id"], item["owner_subject_id"]))
    return values


def _ordinary_actions_and_signature(simulation: Any) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    intents = simulation.last_intents
    resolutions = simulation.last_resolutions
    if intents is None:
        return [], []
    count = int(np.asarray(intents.intent_id).size)
    subjects = getattr(intents, "proposer_subject_id", None)
    kinds = getattr(intents, "controller_kind", None)
    target_ids = getattr(intents, "target_entity_id", None)
    arg_coords = getattr(intents, "argument_coordinates", None)
    arg_values = getattr(intents, "argument_values", None)
    if subjects is None:
        subjects_arr = np.zeros(count, dtype=np.uint64)
    else:
        subjects_arr = np.asarray(subjects, dtype=np.uint64)
    kinds_arr = np.zeros(count, dtype=np.uint8) if kinds is None else np.asarray(kinds, dtype=np.uint8)
    entity_ids = np.asarray(intents.carrier_id, dtype=np.uint64)
    actions = np.asarray(intents.action, dtype=np.int16)
    event_ids = np.asarray(intents.intent_id, dtype=np.uint64)
    target_index = np.asarray(intents.target_index, dtype=np.int32)
    direction_x = np.asarray(intents.direction_x, dtype=np.int8)
    direction_y = np.asarray(intents.direction_y, dtype=np.int8)
    target_arr = np.zeros(count, dtype=np.uint64) if target_ids is None else np.asarray(target_ids, dtype=np.uint64)
    success = np.zeros(count, dtype=bool) if resolutions is None else np.asarray(resolutions.success, dtype=bool)
    failure = np.zeros(count, dtype=np.uint8) if resolutions is None else np.asarray(resolutions.failure_reason, dtype=np.uint8)
    resource = np.zeros(count, dtype=np.float64) if resolutions is None else np.asarray(resolutions.resource_delta, dtype=np.float64)
    internal = np.zeros(count, dtype=np.float64) if resolutions is None else np.asarray(resolutions.internal_resource_delta, dtype=np.float64)
    energy = np.zeros(count, dtype=np.float64) if resolutions is None else np.asarray(resolutions.energy_cost, dtype=np.float64)
    ordinary: list[dict[str, Any]] = []
    full: list[dict[str, Any]] = []
    for i in range(count):
        owner = {
            "owner_entity_id": int(entity_ids[i]),
            "owner_subject_id": int(subjects_arr[i]),
            "action": int(actions[i]),
        }
        ordinary.append(owner)
        full.append({
            **owner,
            "intent_id": int(event_ids[i]),
            "controller_kind": int(kinds_arr[i]),
            "target_index": int(target_index[i]),
            "target_entity_id": int(target_arr[i]),
            "direction_x": int(direction_x[i]),
            "direction_y": int(direction_y[i]),
            "argument_coordinates": None if arg_coords is None else np.asarray(arg_coords)[i].tolist(),
            "argument_values": None if arg_values is None else np.asarray(arg_values)[i].tolist(),
            "success": bool(success[i]),
            "failure_reason": int(failure[i]),
            "resource_delta": np.asarray(resource[i], dtype=np.float64).tolist(),
            "internal_resource_delta": np.asarray(internal[i], dtype=np.float64).tolist(),
            "energy_cost": float(energy[i]),
        })
    key = lambda item: (item["owner_entity_id"], item["owner_subject_id"], item["intent_id"] if "intent_id" in item else 0)
    ordinary.sort(key=lambda item: (item["owner_entity_id"], item["owner_subject_id"]))
    full.sort(key=key)
    return ordinary, full


def _run_condition(*, seed: int, condition: str, output_root: Path) -> dict[str, Any]:
    if condition not in CONDITIONS:
        raise ValueError(f"unknown condition: {condition}")
    base = BASE.load_config("configs/mvp_small.json")
    subject = _lifecycle_safe_subject_vm_config()
    cfg = replace(
        base,
        world=replace(base.world, initial_entities=24, max_entities=64),
        run=replace(
            base.run,
            seed=int(seed),
            ticks=PANEL_TICKS,
            metrics_period=PANEL_TICKS + 1,
            checkpoint_period=PANEL_TICKS + 1,
        ),
        subject_vm=subject,
    )
    BASE.validate_config(cfg)
    output_root.mkdir(parents=True, exist_ok=False)
    simulation = BASE.Simulation(cfg, output_root / "run", backend="cpu")
    initial = np.flatnonzero(simulation.entities.alive).astype(np.int32)
    graph_hash = BASE.randomize_graph_structure(simulation.subject_vm, initial, seed=int(seed))
    original_execute = runtime_module.execute_activation
    if condition == "feedback_plasticity_write_cut":
        def cut_execute(*args: Any, **kwargs: Any) -> Any:
            kwargs["enable_feedback_plasticity_writes"] = False
            return original_execute(*args, **kwargs)
        runtime_module.execute_activation = cut_execute
    records: list[dict[str, Any]] = []
    try:
        for _ in range(PANEL_TICKS):
            pre = _owner_states(simulation)
            simulation.step()
            record = BASE.record_tick(simulation)
            post = _owner_states(simulation)
            ordinary_actions, ordinary_world_signature = _ordinary_actions_and_signature(simulation)
            accounting = simulation.subject_vm.feedback_plasticity_accounting
            record["learning_qualification_audit"] = {
                "condition": condition,
                "pre_owner_states": pre,
                "post_owner_states": post,
                "ordinary_actions": ordinary_actions,
                "ordinary_world_signature": ordinary_world_signature,
                "cumulative_updated_nodes": int(accounting.updated_nodes),
                "cumulative_updated_edges": int(accounting.updated_edges),
                "cumulative_updated_targets": int(accounting.updated_nodes + accounting.updated_edges),
                "cumulative_applied_l1_delta": float(accounting.total_applied_l1_delta),
                "feedback_plasticity_write_cut": condition == "feedback_plasticity_write_cut",
            }
            records.append(record)
    finally:
        runtime_module.execute_activation = original_execute
    report = BASE.summarize_records(records, seed=int(seed), graph_hash=graph_hash)
    report["tick_records"] = records
    report["condition"] = condition
    report["feedback_plasticity_write_cut"] = condition == "feedback_plasticity_write_cut"
    report["lifecycle_safe_execution"] = True
    report["thought_event_capacity_per_subject"] = THOUGHT_EVENT_CAPACITY
    report["thought_event_retention_ticks"] = THOUGHT_EVENT_RETENTION_TICKS
    report["parameters"] = {"ticks": PANEL_TICKS}
    (output_root / "observation_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def run_seed_pair(*, target: Path, output_root: Path, seed: int) -> dict[str, Any]:
    verify_target(project=PROJECT, target=target)
    if seed not in PANEL_SEEDS:
        raise ValueError("seed is not in frozen panel")
    output_root.mkdir(parents=True, exist_ok=True)
    final_dir = output_root / f"seed_{seed}"
    partial_dir = output_root / f"_partial_seed_{seed}"
    if final_dir.exists() or partial_dir.exists():
        raise FileExistsError("seed pair output already exists; no resume/rerun")
    partial_dir.mkdir()
    try:
        for condition in CONDITIONS:
            _run_condition(seed=seed, condition=condition, output_root=partial_dir / condition)
        manifest = {
            "seed": seed,
            "conditions": list(CONDITIONS),
            "arm_reports": [f"{condition}/observation_report.json" for condition in CONDITIONS],
            "scientific_assessment_performed": False,
        }
        (partial_dir / "pair_manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        partial_dir.rename(final_dir)
    except Exception:
        raise
    return {"seed": seed, "status": "raw_pair_complete_assessment_not_run", "final_dir": str(final_dir)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--output-root", required=True, type=Path)
    parser.add_argument("--seed", required=True, type=int)
    args = parser.parse_args()
    result = run_seed_pair(target=args.target.resolve(), output_root=args.output_root.resolve(), seed=int(args.seed))
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
