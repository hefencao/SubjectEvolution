"""Run the frozen v0.272 lifecycle-safe structural-inheritance panel."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from dataclasses import replace
from pathlib import Path
import sys
from typing import Any

import numpy as np


PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "src"))

from se.cfg import load_config, validate_config
from se.runtime.sim import Simulation

from contract import (
    ARM_SCHEMA,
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


BASE_PATH = PROJECT / "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py"
BASE_SPEC = importlib.util.spec_from_file_location(
    "natural_trajectory_base_for_lifecycle_safe_structural_inheritance", BASE_PATH
)
if BASE_SPEC is None or BASE_SPEC.loader is None:
    raise RuntimeError("could not load the frozen natural trajectory observer")
BASE = importlib.util.module_from_spec(BASE_SPEC)
BASE_SPEC.loader.exec_module(BASE)


def _row_hash(storage: Any, row: int) -> str:
    digest = hashlib.sha256()
    for name in storage.structural_array_names():
        digest.update(np.asarray(getattr(storage, name)[int(row)]).tobytes())
    return digest.hexdigest()


def _initial_state_hash(simulation: Simulation) -> str:
    entities = simulation.entities
    digest = hashlib.sha256()
    for name in (
        "entity_id", "alive", "x", "y", "energy", "integrity", "fertility",
        "generation", "lineage_id", "genotype",
    ):
        digest.update(np.asarray(getattr(entities, name)).tobytes())
    return digest.hexdigest()


def _lineage_counts(entities: Any, rows: np.ndarray) -> dict[str, int]:
    counts: dict[str, int] = {}
    for value in np.asarray(entities.lineage_id[rows], dtype=np.uint64).tolist():
        key = str(int(value))
        counts[key] = counts.get(key, 0) + 1
    return dict(sorted(counts.items(), key=lambda item: int(item[0])))


def _candidate_count(simulation: Simulation) -> int:
    candidates = simulation.subject_vm.last_emitted_action_candidates
    if candidates is None:
        return 0
    return int(candidates.normalized().rows.size)


def _run_condition(*, seed: int, condition: str, output_root: Path) -> dict[str, Any]:
    if condition not in CONDITIONS:
        raise ValueError(condition)
    base = load_config("configs/mvp_small.json")
    subject_cfg = BASE.subject_vm_config()
    thought_event = replace(
        subject_cfg.thought_event,
        capacity_per_subject=THOUGHT_EVENT_CAPACITY,
        retention_ticks=THOUGHT_EVENT_RETENTION_TICKS,
    )
    subject_cfg = replace(subject_cfg, thought_event=thought_event)
    if condition == "structural_inheritance_cut":
        subject_cfg = replace(subject_cfg, inherit_structure_on_birth=False)
    if int(subject_cfg.thought_event.capacity_per_subject) != THOUGHT_EVENT_CAPACITY:
        raise RuntimeError("lifecycle-safe ThoughtEvent capacity preflight mismatch")
    if int(subject_cfg.thought_event.retention_ticks) != THOUGHT_EVENT_RETENTION_TICKS:
        raise RuntimeError("lifecycle-safe ThoughtEvent retention preflight mismatch")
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
        subject_vm=subject_cfg,
    )
    validate_config(cfg)
    simulation = Simulation(cfg, output_root / "run", backend="cpu")
    initial_rows = np.flatnonzero(simulation.entities.alive).astype(np.int32)
    graph_hash = BASE.randomize_graph_structure(
        simulation.subject_vm, initial_rows, seed=int(seed)
    )
    initial_state_hash = _initial_state_hash(simulation)
    births = 0
    deaths = 0
    accepted_births_by_lineage: dict[str, int] = {}
    structural_parent_copy_checks: list[bool] = []
    structural_cut_checks: list[bool] = []
    learned_delta_checks: list[bool] = []
    identity_checks: list[bool] = []
    tick_records: list[dict[str, Any]] = []
    for _ in range(PANEL_TICKS):
        entities = simulation.entities
        storage = simulation.subject_vm.storage
        if storage is None:
            raise RuntimeError("structural-inheritance audit requires SubjectVM storage")
        parent_snapshot = {
            int(entities.entity_id[row]): {
                "structural_hash": _row_hash(storage, int(row)),
                "generation": int(entities.generation[row]),
                "lineage_id": int(entities.lineage_id[row]),
            }
            for row in np.flatnonzero(entities.alive).tolist()
        }
        simulation.step()
        allocation = simulation.last_birth_allocation
        tick_births = 0
        if allocation is not None and allocation.size:
            requests = allocation.requests
            tick_births = int(allocation.size)
            births += tick_births
            for index, child_row_value in enumerate(
                np.asarray(allocation.slots, dtype=np.int32).tolist()
            ):
                child_row = int(child_row_value)
                parent_id = int(requests.parent_entity_ids[index])
                child_id = int(entities.entity_id[child_row])
                parent = parent_snapshot.get(parent_id)
                identity_checks.append(
                    parent is not None
                    and child_id == int(allocation.offspring_entity_ids[index])
                    and int(entities.lineage_id[child_row]) == int(parent["lineage_id"])
                    and int(entities.generation[child_row]) == int(parent["generation"]) + 1
                )
                child_hash = _row_hash(storage, child_row)
                if condition == "intact":
                    structural_parent_copy_checks.append(
                        parent is not None and child_hash == str(parent["structural_hash"])
                    )
                else:
                    structural_cut_checks.append(
                        parent is not None and child_hash != str(parent["structural_hash"])
                    )
                learned_delta_checks.append(
                    float(np.sum(np.abs(storage.node_learned_bias_delta[child_row]), dtype=np.float64)) == 0.0
                    and float(np.sum(np.abs(storage.edge_learned_forward_gate_delta[child_row]), dtype=np.float64)) == 0.0
                )
                lineage_key = str(int(entities.lineage_id[child_row]))
                accepted_births_by_lineage[lineage_key] = (
                    accepted_births_by_lineage.get(lineage_key, 0) + 1
                )
        death_plan = simulation.last_death_events
        tick_deaths = 0 if death_plan is None else int(death_plan.entity_indices.size)
        deaths += tick_deaths
        active = np.flatnonzero(entities.alive).astype(np.int32)
        accounting = simulation.subject_vm.feedback_plasticity_accounting
        tick_records.append(
            {
                "tick": int(simulation.tick),
                "active_count": int(active.size),
                "births": tick_births,
                "deaths": tick_deaths,
                "candidate_emissions": _candidate_count(simulation),
                "max_generation": int(np.max(entities.generation[active])) if active.size else 0,
                "updated_nodes": int(accounting.updated_nodes),
                "updated_edges": int(accounting.updated_edges),
                "applied_l1_delta": float(accounting.total_applied_l1_delta),
            }
        )
    active = np.flatnonzero(entities.alive).astype(np.int32)
    final_lineage_alive = _lineage_counts(entities, active)
    generation_counts: dict[str, int] = {}
    for value in np.asarray(entities.generation[active], dtype=np.uint32).tolist():
        key = str(int(value))
        generation_counts[key] = generation_counts.get(key, 0) + 1
    accounting = simulation.subject_vm.feedback_plasticity_accounting
    report = {
        "schema": ARM_SCHEMA,
        "seed": int(seed),
        "condition": condition,
        "graph_initializer_sha256": graph_hash,
        "initial_state_sha256": initial_state_hash,
        "initial_entity_count": int(initial_rows.size),
        "ticks_recorded": PANEL_TICKS,
        "lifecycle_safe_execution": True,
        "thought_event_capacity_per_subject": THOUGHT_EVENT_CAPACITY,
        "thought_event_retention_ticks": THOUGHT_EVENT_RETENTION_TICKS,
        "capacity_basis": "retention_ticks_plus_one_final_event_per_world_tick_plus_fixed_headroom",
        "births": births,
        "deaths": deaths,
        "final_alive": int(active.size),
        "max_generation": int(np.max(entities.generation[active])) if active.size else 0,
        "final_lineage_alive": final_lineage_alive,
        "accepted_births_by_lineage": dict(
            sorted(accepted_births_by_lineage.items(), key=lambda item: int(item[0]))
        ),
        "final_generation_counts": dict(
            sorted(generation_counts.items(), key=lambda item: int(item[0]))
        ),
        "structural_parent_copy_all": bool(structural_parent_copy_checks)
        and all(structural_parent_copy_checks),
        "structural_parent_copy_checks": len(structural_parent_copy_checks),
        "structural_cut_all_changed": bool(structural_cut_checks)
        and all(structural_cut_checks),
        "structural_cut_exercised": bool(structural_cut_checks),
        "structural_cut_checks": len(structural_cut_checks),
        "newborn_acquired_delta_zero_all": bool(learned_delta_checks)
        and all(learned_delta_checks),
        "newborn_acquired_delta_checks": len(learned_delta_checks),
        "parent_child_identity_all": bool(identity_checks) and all(identity_checks),
        "parent_child_identity_checks": len(identity_checks),
        "updated_nodes": int(accounting.updated_nodes),
        "updated_edges": int(accounting.updated_edges),
        "applied_l1_delta": float(accounting.total_applied_l1_delta),
        "inherit_structure_on_birth": condition == "intact",
        "e6_lifecycle_enabled": False,
        "observer_accounting_feed_back": False,
        "candidate_selection_or_ranking": False,
        "tick_records": tick_records,
    }
    output_root.mkdir(parents=True, exist_ok=True)
    (output_root / "arm_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def run_panel(
    *, target: Path, output_root: Path, max_workers: int = 1, overwrite: bool = False
) -> dict[str, Any]:
    target_info = verify_target(project=PROJECT, target=target)
    panel_path = output_root / "panel_report.json"
    if panel_path.exists() and not overwrite:
        raise FileExistsError(panel_path)
    if int(max_workers) < 1:
        raise ValueError("max_workers must be positive")
    pairs: list[dict[str, Any]] = []
    for seed in PANEL_SEEDS:
        arms: dict[str, dict[str, Any]] = {}
        for condition in CONDITIONS:
            arm_root = output_root / f"seed_{seed}" / condition
            arms[condition] = _run_condition(
                seed=int(seed), condition=condition, output_root=arm_root
            )
        pairs.append(assess_pair(arms[CONDITIONS[0]], arms[CONDITIONS[1]]))
    report = assemble_panel(pairs)
    report["target_sha256"] = target_info["target_sha256"]
    report["max_workers_metadata"] = int(max_workers)
    report["output_root_policy"] = "project-external"
    report["panel_report_sha256"] = canonical_sha256(report)
    output_root.mkdir(parents=True, exist_ok=True)
    output_root.joinpath("panel_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--max-workers", type=int, default=1)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_panel(
        target=args.target.resolve(),
        output_root=args.output_root.resolve(),
        max_workers=int(args.max_workers),
        overwrite=bool(args.overwrite),
    )
    print(
        json.dumps(
            {
                "study_id": report["study_id"],
                "target_sha256": report["target_sha256"],
                "status": report["status"],
                "lifecycle_safe_execution_source_count": report[
                    "lifecycle_safe_execution_source_count"
                ],
                "cross_generation_opportunity_source_count": report[
                    "cross_generation_opportunity_source_count"
                ],
                "cut_effective_source_count": report["cut_effective_source_count"],
                "identified_source_count": report[
                    "natural_inherited_structure_cross_generation_consequence_identified_source_count"
                ],
                "panel_report_sha256": report["panel_report_sha256"],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
