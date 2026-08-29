"""Run exactly one frozen Selection-qualification arm; no scientific assessment."""
from __future__ import annotations

import argparse
from dataclasses import replace
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(STUDY))

import se.subject_vm.runtime as runtime_module
from se.cfg import load_config, validate_config
from se.runtime.sim import Simulation

from contract import (
    ARM_SCHEMA, CONDITIONS, INITIAL_ENTITIES, MAX_ENTITIES, PANEL_SEEDS, PANEL_TICKS,
    THOUGHT_EVENT_CAPACITY, THOUGHT_EVENT_RETENTION_TICKS, verify_target,
)

BASE_PATH = PROJECT / "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py"
SPEC = importlib.util.spec_from_file_location("selection_natural_base", BASE_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("could not load natural trajectory observer")
BASE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BASE)


def _sha_arrays(chunks: list[bytes]) -> str:
    return hashlib.sha256(b"".join(chunks)).hexdigest()


def _world_identity(sim: Simulation) -> str:
    e = sim.entities
    chunks = []
    for name in ("entity_id", "lineage_id", "alive", "x", "y", "energy", "integrity", "fertility", "generation", "genotype"):
        chunks.append(np.asarray(getattr(e, name)).tobytes())
    return _sha_arrays(chunks)


def _structure_hash(storage: Any, row: int) -> str:
    return _sha_arrays([np.asarray(getattr(storage, name)[int(row)]).tobytes() for name in storage.structural_array_names()])


def _structure_snapshot(storage: Any, rows: np.ndarray) -> dict[str, np.ndarray]:
    return {name: np.asarray(getattr(storage, name)[rows]).copy() for name in storage.structural_array_names()}


def _pairings(lineages: list[int]) -> list[list[int]]:
    ordered = sorted(int(x) for x in lineages)
    if len(ordered) != INITIAL_ENTITIES or len(ordered) % 2:
        raise RuntimeError("selection qualification requires exactly 24 founder lineages")
    return [[ordered[i], ordered[i + 1]] for i in range(0, len(ordered), 2)]


def _apply_pair_swap(storage: Any, rows_by_lineage: dict[int, int], pairings: list[list[int]]) -> None:
    rows = np.asarray([rows_by_lineage[l] for pair in pairings for l in pair], dtype=np.int32)
    snap = _structure_snapshot(storage, rows)
    perm = np.arange(rows.size, dtype=np.int32)
    perm[0::2], perm[1::2] = np.arange(1, rows.size, 2), np.arange(0, rows.size, 2)
    for name, values in snap.items():
        getattr(storage, name)[rows] = values[perm]
    storage.validate_internal()


def _learned_l1(storage: Any, row: int) -> float:
    return float(
        np.sum(np.abs(storage.node_learned_bias_delta[int(row)]), dtype=np.float64)
        + np.sum(np.abs(storage.edge_learned_forward_gate_delta[int(row)]), dtype=np.float64)
    )


def _inc(d: dict[str, int], key: int, value: int = 1) -> None:
    k = str(int(key)); d[k] = d.get(k, 0) + int(value)


def run_arm(*, target: Path, result_root: Path, seed: int, condition: str) -> dict[str, Any]:
    verify_target(project=PROJECT, target=target)
    if seed not in PANEL_SEEDS or condition not in CONDITIONS:
        raise ValueError("seed/condition outside frozen panel")
    if result_root.name != "subject_vm_shared_world_selection_qualification_v1":
        raise ValueError("output root must end with frozen result subdir")
    final_dir = result_root / f"seed_{seed}__{condition}"
    partial_dir = result_root / f"_partial_seed_{seed}__{condition}"
    if final_dir.exists() or partial_dir.exists():
        raise FileExistsError("arm already exists; no resume/rerun")
    result_root.mkdir(parents=True, exist_ok=True)
    partial_dir.mkdir()

    mapping, mechanism = condition.split("__", 1)
    base = load_config("configs/mvp_small.json")
    subject = BASE.subject_vm_config()
    subject = replace(
        subject,
        inherit_structure_on_birth=(mechanism != "structural_inheritance_cut"),
        thought_event=replace(
            subject.thought_event,
            capacity_per_subject=THOUGHT_EVENT_CAPACITY,
            retention_ticks=THOUGHT_EVENT_RETENTION_TICKS,
        ),
    )
    cfg = replace(
        base,
        world=replace(base.world, initial_entities=INITIAL_ENTITIES, max_entities=MAX_ENTITIES),
        run=replace(base.run, seed=int(seed), ticks=PANEL_TICKS, metrics_period=PANEL_TICKS + 1, checkpoint_period=PANEL_TICKS + 1),
        subject_vm=subject,
    )
    validate_config(cfg)
    sim = Simulation(cfg, partial_dir / "run", backend="cpu")
    initial_rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    world_identity_sha256 = _world_identity(sim)
    natural_initializer_sha256 = BASE.randomize_graph_structure(sim.subject_vm, initial_rows, seed=int(seed))
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("selection qualification requires SubjectVM storage")
    founder_lineages = [int(x) for x in np.asarray(sim.entities.lineage_id[initial_rows], dtype=np.uint64).tolist()]
    founder_entities = [int(x) for x in np.asarray(sim.entities.entity_id[initial_rows], dtype=np.uint64).tolist()]
    rows_by_lineage = {int(sim.entities.lineage_id[r]): int(r) for r in initial_rows.tolist()}
    pairings = _pairings(founder_lineages)
    original_structure_by_lineage = {str(l): _structure_hash(storage, rows_by_lineage[l]) for l in sorted(rows_by_lineage)}
    if mapping == "pair_swap":
        _apply_pair_swap(storage, rows_by_lineage, pairings)
    structure_by_lineage = {str(l): _structure_hash(storage, rows_by_lineage[l]) for l in sorted(rows_by_lineage)}
    structure_multiset_sha256 = hashlib.sha256("\n".join(sorted(structure_by_lineage.values())).encode()).hexdigest()
    original_structure_multiset_sha256 = hashlib.sha256("\n".join(sorted(original_structure_by_lineage.values())).encode()).hexdigest()
    if structure_multiset_sha256 != original_structure_multiset_sha256:
        raise RuntimeError("structure recoding changed structure multiset")

    accepted_births: dict[str, int] = {}
    descendant_parent_births: dict[str, int] = {}
    first_descendant_tick: dict[str, int] = {}
    first_learning_tick: dict[str, int] = {}
    parent_child_identity_checks: list[bool] = []
    learned_reset_checks: list[bool] = []
    structural_copy_checks: list[bool] = []
    structural_cut_changed = 0
    total_deaths = 0
    original_execute = runtime_module.execute_activation
    if mechanism == "feedback_plasticity_write_cut":
        def cut_execute(*args: Any, **kwargs: Any) -> Any:
            kwargs["enable_feedback_plasticity_writes"] = False
            return original_execute(*args, **kwargs)
        runtime_module.execute_activation = cut_execute
    try:
        for _ in range(PANEL_TICKS):
            e = sim.entities
            pre = {
                int(e.entity_id[row]): {
                    "lineage": int(e.lineage_id[row]), "generation": int(e.generation[row]),
                    "structure": _structure_hash(storage, int(row)), "subject": int(e.primary_subject_id[row]),
                }
                for row in np.flatnonzero(e.alive).tolist()
            }
            sim.step()
            e = sim.entities
            tick = int(sim.tick)
            for row in np.flatnonzero(e.alive).tolist():
                lineage = int(e.lineage_id[row])
                if _learned_l1(storage, int(row)) > 0.0 and str(lineage) not in first_learning_tick:
                    first_learning_tick[str(lineage)] = tick
            allocation = sim.last_birth_allocation
            if allocation is not None and allocation.size:
                req = allocation.requests
                for i, child_row_raw in enumerate(np.asarray(allocation.slots, dtype=np.int32).tolist()):
                    child_row = int(child_row_raw)
                    parent_id = int(req.parent_entity_ids[i])
                    parent = pre.get(parent_id)
                    if parent is None:
                        parent_child_identity_checks.append(False); continue
                    lineage = int(e.lineage_id[child_row])
                    _inc(accepted_births, lineage)
                    if int(parent["generation"]) >= 1:
                        _inc(descendant_parent_births, lineage)
                        first_descendant_tick.setdefault(str(lineage), tick)
                    child_structure = _structure_hash(storage, child_row)
                    same_structure = child_structure == str(parent["structure"])
                    structural_copy_checks.append(same_structure)
                    if not same_structure:
                        structural_cut_changed += 1
                    parent_child_identity_checks.append(
                        lineage == int(parent["lineage"])
                        and int(e.generation[child_row]) == int(parent["generation"]) + 1
                        and int(e.entity_id[child_row]) == int(allocation.offspring_entity_ids[i])
                    )
                    learned_reset_checks.append(_learned_l1(storage, child_row) == 0.0)
            death_plan = sim.last_death_events
            total_deaths += 0 if death_plan is None else int(death_plan.entity_indices.size)
    finally:
        runtime_module.execute_activation = original_execute

    active = np.flatnonzero(sim.entities.alive).astype(np.int32)
    final_alive: dict[str, int] = {}
    for lineage in np.asarray(sim.entities.lineage_id[active], dtype=np.uint64).tolist():
        _inc(final_alive, int(lineage))
    accounting = sim.subject_vm.feedback_plasticity_accounting
    birth_count = sum(accepted_births.values())
    report = {
        "schema": ARM_SCHEMA, "seed": int(seed), "condition": condition, "mapping": mapping, "mechanism": mechanism,
        "ticks_recorded": PANEL_TICKS, "world_identity_sha256": world_identity_sha256,
        "natural_initializer_sha256": natural_initializer_sha256,
        "founder_entities": founder_entities, "founder_lineages": sorted(founder_lineages), "founder_pairings": pairings,
        "original_structure_by_lineage": original_structure_by_lineage, "structure_by_lineage": structure_by_lineage,
        "structure_multiset_sha256": structure_multiset_sha256,
        "accepted_births_by_lineage": dict(sorted(accepted_births.items(), key=lambda x: int(x[0]))),
        "descendant_parent_births_by_lineage": dict(sorted(descendant_parent_births.items(), key=lambda x: int(x[0]))),
        "first_descendant_parent_birth_tick_by_lineage": dict(sorted(first_descendant_tick.items(), key=lambda x: int(x[0]))),
        "first_nonzero_learned_state_tick_by_lineage": dict(sorted(first_learning_tick.items(), key=lambda x: int(x[0]))),
        "final_alive_by_lineage": dict(sorted(final_alive.items(), key=lambda x: int(x[0]))),
        "birth_count": birth_count, "death_count": total_deaths,
        "parent_child_identity_all": all(parent_child_identity_checks), "parent_child_identity_checks": len(parent_child_identity_checks),
        "newborn_acquired_delta_zero_all": all(learned_reset_checks), "newborn_acquired_delta_checks": len(learned_reset_checks),
        "structural_parent_copy_all": all(structural_copy_checks), "structural_parent_copy_checks": len(structural_copy_checks),
        "structural_cut_changed_count": int(structural_cut_changed),
        "inherit_structure_on_birth": bool(subject.inherit_structure_on_birth),
        "cumulative_updated_nodes": int(accounting.updated_nodes), "cumulative_updated_edges": int(accounting.updated_edges),
        "cumulative_updated_targets": int(accounting.updated_nodes + accounting.updated_edges),
        "cumulative_applied_l1_delta": float(accounting.total_applied_l1_delta),
        "observer_lineage_or_structure_feedback": False, "designer_fitness_or_reward": False,
    }
    (partial_dir / "observation_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    partial_dir.rename(final_dir)
    return {"seed": seed, "condition": condition, "status": "raw_arm_complete_assessment_not_run"}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--target", required=True, type=Path); p.add_argument("--output-root", required=True, type=Path)
    p.add_argument("--seed", required=True, type=int); p.add_argument("--condition", required=True, choices=CONDITIONS)
    a = p.parse_args()
    print(json.dumps(run_arm(target=a.target.resolve(), result_root=a.output_root.resolve(), seed=int(a.seed), condition=str(a.condition)), ensure_ascii=False))

if __name__ == "__main__":
    main()
