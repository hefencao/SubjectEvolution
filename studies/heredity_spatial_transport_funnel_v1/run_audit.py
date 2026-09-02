from __future__ import annotations

import argparse
from contextlib import contextmanager
from dataclasses import replace
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
from typing import Any, Iterator

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(STUDY))

from contract import (
    EXECUTION_SCHEMA,
    EXPECTED_BODY_GENOTYPE_WIDTH,
    EXPECTED_SUBJECT_VM_STRUCTURAL_WIDTH,
    PAIRING_DISABLED_SCHEMA,
    PAIRING_ENABLED_SCHEMA,
    RESULT_ROOT,
    SEEDS,
    SEED_RESULT_SCHEMA,
    TICKS,
    canonical_sha256,
    verify_target,
)
from se.cfg import load_config, validate_config
from se.evolution.lifecycle import genetic_parentage_request_indices
from se.env.spatial import SpatialIndex
from se.runtime.reproduction_pairing import apply_reproduction_genetic_exchange
from se.runtime.sim import Simulation
import se.runtime.sim as sim_module
from se.subject_vm.storage import SubjectVMStorage


def _natural_module():
    path = PROJECT / "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py"
    spec = importlib.util.spec_from_file_location("heritable_transport_funnel_natural", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load frozen natural SubjectVM source")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _build_config(seed: int):
    base = load_config(PROJECT / "configs/mvp_small.json")
    natural = _natural_module()
    base_subject = natural.subject_vm_config()
    subject_cfg = replace(
        base_subject,
        thought_event=replace(
            base_subject.thought_event,
            capacity_per_subject=64,
            retention_ticks=48,
        ),
    )
    cfg = replace(
        base,
        world=replace(base.world, initial_entities=24, max_entities=64),
        run=replace(
            base.run,
            seed=int(seed),
            ticks=TICKS,
            metrics_period=TICKS + 1,
            checkpoint_period=TICKS + 1,
        ),
        subject_vm=subject_cfg,
    )
    validate_config(cfg)
    if cfg.entities.reproduction_genetic_exchange_schema != PAIRING_DISABLED_SCHEMA:
        raise ValueError("transport funnel runtime must keep genetic exchange disabled")
    if not cfg.world.periodic or (cfg.world.grid_x, cfg.world.grid_y) != (64, 64):
        raise ValueError("transport funnel natural geometry drift")
    return cfg


def _periodic_axis_delta(after: np.ndarray, before: np.ndarray, span: float) -> np.ndarray:
    raw = np.asarray(after, dtype=np.float64) - np.asarray(before, dtype=np.float64)
    half = float(span) / 2.0
    return ((raw + half) % float(span)) - half


def _periodic_euclidean_displacement(
    before_x: np.ndarray,
    before_y: np.ndarray,
    after_x: np.ndarray,
    after_y: np.ndarray,
    *,
    width: float,
    height: float,
) -> np.ndarray:
    dx = _periodic_axis_delta(after_x, before_x, width)
    dy = _periodic_axis_delta(after_y, before_y, height)
    return np.sqrt(dx * dx + dy * dy)


def _periodic_chebyshev_distance(a: int, b: int, grid_x: int, grid_y: int) -> int:
    ax, ay = int(a) % int(grid_x), int(a) // int(grid_x)
    bx, by = int(b) % int(grid_x), int(b) // int(grid_x)
    dx = min(abs(ax - bx), int(grid_x) - abs(ax - bx))
    dy = min(abs(ay - by), int(grid_y) - abs(ay - by))
    return int(max(dx, dy))


def _radius1_unordered_counts(
    rows: np.ndarray,
    cells: np.ndarray,
    lineage_id: np.ndarray,
    *,
    grid_x: int,
    grid_y: int,
) -> dict[str, int]:
    """Count all radius-1 unordered pairs; lineage is descriptive only."""
    rows = np.asarray(rows, dtype=np.int32)
    cells = np.asarray(cells, dtype=np.int32)
    if rows.ndim != 1 or cells.ndim != 1 or rows.size != cells.size:
        raise ValueError("rows/cells must be aligned one-dimensional arrays")
    total = same = cross = 0
    for i in range(rows.size):
        for j in range(i + 1, rows.size):
            if _periodic_chebyshev_distance(int(cells[i]), int(cells[j]), grid_x, grid_y) > 1:
                continue
            total += 1
            if int(lineage_id[int(rows[i])]) == int(lineage_id[int(rows[j])]):
                same += 1
            else:
                cross += 1
    if total != same + cross:
        raise AssertionError("radius-1 descriptive lineage partition mismatch")
    return {"total": total, "same": same, "cross": cross}


def _accepted_parent_edge_counts(
    *,
    requests: Any,
    active_rows: np.ndarray,
    active_cells: np.ndarray,
    world_entity_ids: np.ndarray,
    world_subject_ids: np.ndarray,
    lineage_id: np.ndarray,
    grid_x: int,
    grid_y: int,
) -> dict[str, int]:
    """Count every local accepted-reproducer edge before production hash-greedy matching."""
    parents = np.asarray(requests.parent_indices, dtype=np.int32)
    entities = np.asarray(requests.parent_entity_ids, dtype=np.uint64)
    subjects = np.asarray(requests.parent_subject_ids, dtype=np.uint64)
    active = np.asarray(active_rows, dtype=np.int32)
    cells = np.asarray(active_cells, dtype=np.int32)
    if len({parents.size, entities.size, subjects.size}) != 1:
        raise ValueError("accepted reproduction request arrays are not aligned")
    if np.unique(parents).size != parents.size or np.unique(entities).size != entities.size:
        raise ValueError("accepted reproduction parents must be unique")
    if parents.size and not np.array_equal(np.asarray(world_entity_ids)[parents], entities):
        raise ValueError("accepted parent entity IDs are stale")
    if parents.size and not np.array_equal(np.asarray(world_subject_ids)[parents], subjects):
        raise ValueError("accepted parent subject IDs are stale")
    cell_by_row = {int(row): int(cell) for row, cell in zip(active.tolist(), cells.tolist(), strict=True)}
    parent_cells = np.empty(parents.size, dtype=np.int32)
    for i, parent in enumerate(parents.tolist()):
        if int(parent) not in cell_by_row:
            raise ValueError("accepted parent missing from resolver snapshot")
        parent_cells[i] = np.int32(cell_by_row[int(parent)])
    return _radius1_unordered_counts(
        parents, parent_cells, lineage_id, grid_x=grid_x, grid_y=grid_y
    )


def _measure_plan_contrast(
    *,
    prospective: Any,
    accepted_parent_entity_ids: np.ndarray,
    accepted_parent_subject_ids: np.ndarray,
    genotype: np.ndarray,
    lineage_id: np.ndarray,
    generation: np.ndarray,
    world_entity_ids: np.ndarray,
    world_subject_ids: np.ndarray,
    active_indices: np.ndarray,
    active_cells: np.ndarray,
    structural_arrays: dict[str, np.ndarray],
    grid_x: int,
    grid_y: int,
) -> list[dict[str, Any]]:
    plan = prospective.genetic_parentage
    if plan is None:
        return []
    expected_birth_count = int(np.asarray(accepted_parent_entity_ids).size)
    request_rows = genetic_parentage_request_indices(plan, expected_birth_count=expected_birth_count)
    a_rows = np.asarray(plan.parent_a_indices, dtype=np.int32)
    b_rows = np.asarray(plan.parent_b_indices, dtype=np.int32)
    a_entities = np.asarray(plan.parent_a_entity_ids, dtype=np.uint64)
    b_entities = np.asarray(plan.parent_b_entity_ids, dtype=np.uint64)
    a_subjects = np.asarray(plan.parent_a_subject_ids, dtype=np.uint64)
    b_subjects = np.asarray(plan.parent_b_subject_ids, dtype=np.uint64)
    accepted_entities = np.asarray(accepted_parent_entity_ids, dtype=np.uint64)
    accepted_subjects = np.asarray(accepted_parent_subject_ids, dtype=np.uint64)
    groups: dict[tuple[int, int, int, int], list[int]] = {}
    for index in range(plan.size):
        key = (int(a_entities[index]), int(a_subjects[index]), int(b_entities[index]), int(b_subjects[index]))
        groups.setdefault(key, []).append(index)
    cell_by_row = {
        int(row): int(cell)
        for row, cell in zip(np.asarray(active_indices).tolist(), np.asarray(active_cells).tolist(), strict=True)
    }
    events: list[dict[str, Any]] = []
    for key, indices in sorted(groups.items()):
        if len(indices) != 2:
            raise RuntimeError("canonical reciprocal parent pair must own exactly two sparse birth overrides")
        i0, i1 = indices
        if int(a_rows[i0]) != int(a_rows[i1]) or int(b_rows[i0]) != int(b_rows[i1]):
            raise RuntimeError("reciprocal parentage rows disagree")
        if len({int(request_rows[i0]), int(request_rows[i1])}) != 2:
            raise RuntimeError("reciprocal pair must bind two accepted birth requests")
        req = np.asarray([request_rows[i0], request_rows[i1]], dtype=np.int32)
        a_e, a_s, b_e, b_s = key
        if set(int(v) for v in accepted_entities[req].tolist()) != {a_e, b_e}:
            raise RuntimeError("reciprocal pair does not bind both accepted parent actors")
        if set(int(v) for v in accepted_subjects[req].tolist()) != {a_s, b_s}:
            raise RuntimeError("reciprocal pair subject identity mismatch")
        a_row, b_row = int(a_rows[i0]), int(b_rows[i0])
        if int(world_entity_ids[a_row]) != a_e or int(world_entity_ids[b_row]) != b_e:
            raise RuntimeError("prospective parent entity identity stale")
        if int(world_subject_ids[a_row]) != a_s or int(world_subject_ids[b_row]) != b_s:
            raise RuntimeError("prospective parent subject identity stale")
        left = np.asarray(genotype[a_row]); right = np.asarray(genotype[b_row])
        if left.shape != right.shape:
            raise RuntimeError("BODY parent shapes disagree")
        body_diff = int(np.count_nonzero(left != right)); body_width = int(left.size)
        svm_diff = 0; svm_width = 0
        for name in SubjectVMStorage.structural_array_names():
            values = np.asarray(structural_arrays[name]); x = np.asarray(values[a_row]); y = np.asarray(values[b_row])
            if x.shape != y.shape:
                raise RuntimeError(f"SubjectVM parent shapes disagree: {name}")
            svm_diff += int(np.count_nonzero(x != y)); svm_width += int(x.size)
        distance = _periodic_chebyshev_distance(cell_by_row[a_row], cell_by_row[b_row], grid_x, grid_y)
        if distance > 1:
            raise RuntimeError("canonical pair exceeds radius-1 locality")
        same = bool(int(lineage_id[a_row]) == int(lineage_id[b_row]))
        events.append({
            "tick": int(prospective.tick),
            "parent_a_entity_id": a_e, "parent_b_entity_id": b_e,
            "parent_a_subject_id": a_s, "parent_b_subject_id": b_s,
            "birth_request_indices": sorted([int(request_rows[i0]), int(request_rows[i1])]),
            "body_differing_locus_count": body_diff, "body_genotype_width": body_width,
            "subject_vm_structural_differing_element_count": svm_diff, "subject_vm_structural_width": svm_width,
            "any_direct_heritable_contrast": bool(body_diff > 0 or svm_diff > 0),
            "same_legacy_lineage_descriptive": same,
            "parent_generations_descriptive": [int(generation[a_row]), int(generation[b_row])],
            "periodic_chebyshev_cell_distance_descriptive": distance,
        })
    return events


@contextmanager
def _transport_funnel_observer(simulation: Simulation) -> Iterator[list[dict[str, Any]]]:
    original = sim_module.prepare_birth_requests
    calls: list[dict[str, Any]] = []

    def wrapper(sim: Simulation, requests: Any, snapshot: Any):
        if sim is not simulation:
            return original(sim, requests, snapshot)
        disabled = original(sim, requests, snapshot)
        if disabled is not requests:
            raise RuntimeError("disabled natural source did not preserve exact BirthRequestPlan object")
        active = np.asarray(snapshot.active, dtype=np.int32).copy()
        cells = np.asarray(snapshot.cells, dtype=np.int32).copy()
        living = _radius1_unordered_counts(
            active, cells, sim.entities.lineage_id,
            grid_x=sim.cfg.world.grid_x, grid_y=sim.cfg.world.grid_y,
        )
        accepted_edges = _accepted_parent_edge_counts(
            requests=requests, active_rows=active, active_cells=cells,
            world_entity_ids=snapshot.entity_id, world_subject_ids=snapshot.primary_subject_id,
            lineage_id=sim.entities.lineage_id,
            grid_x=sim.cfg.world.grid_x, grid_y=sim.cfg.world.grid_y,
        )
        prospective = apply_reproduction_genetic_exchange(
            requests, schema=PAIRING_ENABLED_SCHEMA,
            active_indices=active, active_cells=cells,
            entity_ids=snapshot.entity_id, subject_ids=snapshot.primary_subject_id,
            run_seed=sim.cfg.run.seed, grid_x=sim.cfg.world.grid_x,
            grid_y=sim.cfg.world.grid_y, periodic=sim.cfg.world.periodic,
        )
        storage = sim.subject_vm.storage
        if storage is None:
            raise RuntimeError("transport funnel baseline requires SubjectVM storage")
        pair_events = _measure_plan_contrast(
            prospective=prospective,
            accepted_parent_entity_ids=requests.parent_entity_ids,
            accepted_parent_subject_ids=requests.parent_subject_ids,
            genotype=sim.entities.genotype, lineage_id=sim.entities.lineage_id,
            generation=sim.entities.generation, world_entity_ids=sim.entities.entity_id,
            world_subject_ids=sim.entities.primary_subject_id,
            active_indices=active, active_cells=cells,
            structural_arrays={name: getattr(storage, name) for name in SubjectVMStorage.structural_array_names()},
            grid_x=sim.cfg.world.grid_x, grid_y=sim.cfg.world.grid_y,
        )
        canonical_same = sum(bool(e["same_legacy_lineage_descriptive"]) for e in pair_events)
        calls.append({
            "tick": int(requests.tick),
            "active_rows": active,
            "active_cells": cells,
            "active_entity_ids": np.asarray(snapshot.entity_id, dtype=np.uint64)[active].copy(),
            "living_contact": living,
            "accepted_actor_count": int(requests.size),
            "accepted_edge": accepted_edges,
            "pair_events": pair_events,
            "canonical_same": int(canonical_same),
            "canonical_cross": int(len(pair_events) - canonical_same),
        })
        return requests

    sim_module.prepare_birth_requests = wrapper
    try:
        yield calls
    finally:
        sim_module.prepare_birth_requests = original


def _cell_ids(index: SpatialIndex, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    return np.asarray(index.cell_ids(x, y), dtype=np.int32)


def run_seed(*, target: Path, result_root: Path, seed: int) -> dict[str, Any]:
    info = verify_target(target)
    if int(seed) not in SEEDS:
        raise ValueError("seed is outside frozen 408xxx panel")
    if not result_root.is_dir():
        raise FileNotFoundError("panel result root must already exist")
    partial = result_root / f"_partial_seed_{seed}"; final = result_root / f"seed_{seed}"
    if partial.exists() or final.exists():
        raise FileExistsError("seed result already exists; no rerun/overwrite")
    partial.mkdir()
    cfg = _build_config(seed)
    sim = Simulation(cfg, partial / "world", backend="cpu")
    natural = _natural_module()
    initial = np.flatnonzero(sim.entities.alive).astype(np.int32)
    graph_sha = natural.randomize_graph_structure(sim.subject_vm, initial, seed=int(seed))
    spatial = SpatialIndex(
        grid_x=cfg.world.grid_x, grid_y=cfg.world.grid_y,
        width=cfg.world.width, height=cfg.world.height,
        periodic=cfg.world.periodic, backend="cpu",
    )

    tick_rows: list[dict[str, Any]] = []
    pair_events: list[dict[str, Any]] = []
    movement_displacements: list[float] = []
    birth_displacements: list[float] = []
    birth_cell_offsets: list[int] = []
    persistent_entity_ticks = movement_count = movement_cell_transition_count = 0
    birth_event_count = 0
    contact_total = contact_same = contact_cross = 0
    accepted_edge_total = accepted_edge_same = accepted_edge_cross = 0
    canonical_total = canonical_same = canonical_cross = 0
    accepted_actor_ticks = 0

    for expected_tick in range(TICKS):
        if int(sim.tick) != expected_tick:
            raise RuntimeError("transport funnel tick drift")
        pre_rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
        pre_entities = sim.entities.entity_id[pre_rows].copy()
        pre_x = sim.entities.x[pre_rows].astype(np.float64, copy=True)
        pre_y = sim.entities.y[pre_rows].astype(np.float64, copy=True)
        with _transport_funnel_observer(sim) as calls:
            sim.step()
        if len(calls) != 1:
            raise RuntimeError("prepare_birth_requests observer must be called exactly once per world step")
        observed = calls[0]
        if int(observed["tick"]) != expected_tick:
            raise RuntimeError("observer tick mismatch")
        if not np.array_equal(observed["active_rows"], pre_rows) or not np.array_equal(observed["active_entity_ids"], pre_entities):
            raise RuntimeError("tick-start observer active identity drift")

        # Existing rows: source audit pins all x/y mutation to ordinary movement.
        post_x = sim.entities.x[pre_rows].astype(np.float64, copy=False)
        post_y = sim.entities.y[pre_rows].astype(np.float64, copy=False)
        displacement = _periodic_euclidean_displacement(
            pre_x, pre_y, post_x, post_y, width=cfg.world.width, height=cfg.world.height
        )
        moved = displacement > 1.0e-12
        movement_displacements.extend(float(v) for v in displacement[moved].tolist())
        pre_cells = np.asarray(observed["active_cells"], dtype=np.int32)
        post_cells = _cell_ids(spatial, post_x, post_y)
        cell_changed = moved & (post_cells != pre_cells)
        persistent_entity_ticks += int(pre_rows.size)
        moved_this_tick = int(np.count_nonzero(moved))
        movement_count += moved_this_tick
        movement_cell_transition_count += int(np.count_nonzero(cell_changed))

        allocation = sim.last_birth_allocation
        births_this_tick = 0
        if allocation is not None and allocation.size:
            if allocation.requests.genetic_parentage is not None:
                raise RuntimeError("observer-only transport audit leaked prospective parentage into runtime")
            parents = np.asarray(allocation.requests.parent_indices, dtype=np.int32)
            children = np.asarray(allocation.slots, dtype=np.int32)
            if parents.size != children.size:
                raise RuntimeError("birth allocation parent/child size mismatch")
            child_dist = _periodic_euclidean_displacement(
                sim.entities.x[parents], sim.entities.y[parents],
                sim.entities.x[children], sim.entities.y[children],
                width=cfg.world.width, height=cfg.world.height,
            )
            parent_cells = _cell_ids(spatial, sim.entities.x[parents], sim.entities.y[parents])
            child_cells = _cell_ids(spatial, sim.entities.x[children], sim.entities.y[children])
            offsets = [
                _periodic_chebyshev_distance(int(a), int(b), cfg.world.grid_x, cfg.world.grid_y)
                for a, b in zip(parent_cells.tolist(), child_cells.tolist(), strict=True)
            ]
            birth_displacements.extend(float(v) for v in child_dist.tolist())
            birth_cell_offsets.extend(int(v) for v in offsets)
            births_this_tick = int(children.size)
            birth_event_count += births_this_tick
        elif allocation is not None and allocation.requests.genetic_parentage is not None:
            raise RuntimeError("empty observer-only allocation leaked genetic parentage")

        living = observed["living_contact"]; accepted = observed["accepted_edge"]
        events = list(observed["pair_events"])
        for event in events:
            if int(event["body_genotype_width"]) != EXPECTED_BODY_GENOTYPE_WIDTH:
                raise RuntimeError("BODY genotype width drift")
            if int(event["subject_vm_structural_width"]) != EXPECTED_SUBJECT_VM_STRUCTURAL_WIDTH:
                raise RuntimeError("SubjectVM structural width drift")
            pair_events.append(event)
        contact_total += int(living["total"]); contact_same += int(living["same"]); contact_cross += int(living["cross"])
        accepted_edge_total += int(accepted["total"]); accepted_edge_same += int(accepted["same"]); accepted_edge_cross += int(accepted["cross"])
        canonical_total += len(events); canonical_same += int(observed["canonical_same"]); canonical_cross += int(observed["canonical_cross"])
        accepted_actor_ticks += int(observed["accepted_actor_count"])
        tick_rows.append({
            "tick": expected_tick,
            "active_count": int(pre_rows.size),
            "realized_existing_entity_movement_count": moved_this_tick,
            "movement_cell_transition_count": int(np.count_nonzero(cell_changed)),
            "birth_count": births_this_tick,
            "radius1_living_contact_count": int(living["total"]),
            "radius1_living_same_lineage_count_descriptive": int(living["same"]),
            "radius1_living_cross_lineage_count_descriptive": int(living["cross"]),
            "accepted_reproduction_actor_count": int(observed["accepted_actor_count"]),
            "local_accepted_reproducer_edge_count": int(accepted["total"]),
            "local_accepted_reproducer_same_lineage_edge_count_descriptive": int(accepted["same"]),
            "local_accepted_reproducer_cross_lineage_edge_count_descriptive": int(accepted["cross"]),
            "canonical_pair_count": len(events),
            "canonical_same_lineage_pair_count_descriptive": int(observed["canonical_same"]),
            "canonical_cross_lineage_pair_count_descriptive": int(observed["canonical_cross"]),
        })

    if contact_total != contact_same + contact_cross:
        raise RuntimeError("contact aggregate partition mismatch")
    if accepted_edge_total != accepted_edge_same + accepted_edge_cross:
        raise RuntimeError("accepted edge aggregate partition mismatch")
    if canonical_total != canonical_same + canonical_cross or canonical_total != len(pair_events):
        raise RuntimeError("canonical pair aggregate partition mismatch")
    record: dict[str, Any] = {
        "schema": SEED_RESULT_SCHEMA,
        "target_sha256": info["target_sha256"], "seed": int(seed), "ticks": TICKS,
        "graph_initializer_sha256": graph_sha,
        "runtime_reproduction_genetic_exchange_schema": str(cfg.entities.reproduction_genetic_exchange_schema),
        "runtime_genetic_parentage_writes": 0,
        "persistent_existing_entity_ticks": persistent_entity_ticks,
        "realized_existing_entity_movement_count": movement_count,
        "movement_cell_transition_count": movement_cell_transition_count,
        "movement_displacement_world": movement_displacements,
        "birth_event_count": birth_event_count,
        "birth_displacement_world": birth_displacements,
        "birth_cell_offset_chebyshev": birth_cell_offsets,
        "radius1_living_contact_count": contact_total,
        "radius1_living_same_lineage_count_descriptive": contact_same,
        "radius1_living_cross_lineage_count_descriptive": contact_cross,
        "accepted_reproduction_actor_ticks": accepted_actor_ticks,
        "local_accepted_reproducer_edge_count": accepted_edge_total,
        "local_accepted_reproducer_same_lineage_edge_count_descriptive": accepted_edge_same,
        "local_accepted_reproducer_cross_lineage_edge_count_descriptive": accepted_edge_cross,
        "canonical_pair_event_count": canonical_total,
        "canonical_same_lineage_pair_count_descriptive": canonical_same,
        "canonical_cross_lineage_pair_count_descriptive": canonical_cross,
        "pair_events": pair_events,
        "funnel_tick_rows": tick_rows,
        "runner_scientific_assessment_performed": False,
        "selection_qualification": False, "V7_authorized": False,
    }
    record["record_sha256"] = canonical_sha256(record)
    (partial / "seed_result.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    partial.rename(final)
    return record


def _launch_panel(*, target: Path, result_root: Path, log_dir: Path, max_workers: int) -> dict[str, Any]:
    info = verify_target(target)
    if max_workers not in (0, 16):
        raise ValueError("max-workers must be 0 or 16")
    if result_root.exists():
        raise FileExistsError("formal result root already exists; no rerun/overwrite")
    result_root.mkdir(parents=True)
    log_dir.mkdir(parents=True, exist_ok=True)
    workers = min(len(SEEDS), 16) if max_workers == 0 else max_workers
    pending = list(SEEDS); active: dict[int, tuple[subprocess.Popen[Any], Any, Any]] = {}; completed: list[int] = []
    failure: tuple[int, int] | None = None; script = Path(__file__).resolve()
    try:
        while pending or active:
            while pending and len(active) < workers and failure is None:
                seed = pending.pop(0)
                out = (log_dir / f"seed_{seed}.stdout.log").open("w"); err = (log_dir / f"seed_{seed}.stderr.log").open("w")
                proc = subprocess.Popen(
                    [sys.executable, str(script), "run-seed", "--target", str(target), "--result-root", str(result_root), "--seed", str(seed)],
                    cwd=PROJECT, stdout=out, stderr=err, start_new_session=True,
                )
                active[seed] = (proc, out, err)
            finished: list[int] = []
            for seed, (proc, out, err) in list(active.items()):
                rc = proc.poll()
                if rc is None: continue
                out.close(); err.close(); finished.append(seed)
                if rc != 0 and failure is None: failure = (seed, int(rc))
                elif rc == 0: completed.append(seed)
            for seed in finished: active.pop(seed, None)
            if failure is not None:
                for proc, _, _ in active.values():
                    if proc.poll() is None:
                        try: os.killpg(proc.pid, signal.SIGTERM)
                        except ProcessLookupError: pass
                for proc, out, err in active.values():
                    try: proc.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        try: os.killpg(proc.pid, signal.SIGKILL)
                        except ProcessLookupError: pass
                        proc.wait()
                    if not out.closed: out.close()
                    if not err.closed: err.close()
                active.clear(); break
            if pending or active: time.sleep(0.2)
    finally:
        for proc, out, err in active.values():
            if proc.poll() is None:
                try: os.killpg(proc.pid, signal.SIGTERM)
                except ProcessLookupError: pass
            if not out.closed: out.close()
            if not err.closed: err.close()
    if failure is not None:
        raise RuntimeError(f"seed {failure[0]} failed rc={failure[1]}; panel halted; no automatic rerun")
    finals = [result_root / f"seed_{seed}" / "seed_result.json" for seed in SEEDS]
    partials = list(result_root.glob("_partial_seed_*"))
    if len(completed) != len(SEEDS) or partials or not all(path.is_file() for path in finals):
        raise RuntimeError("mechanical panel completeness gate failed; assessment forbidden")
    execution = {
        "schema": EXECUTION_SCHEMA, "target_sha256": info["target_sha256"],
        "requested_max_workers": int(max_workers), "resolved_max_workers": int(workers),
        "completed_source_count": len(completed), "expected_source_count": len(SEEDS),
        "partial_source_count": 0, "scientific_assessment_performed": False,
        "automatic_resume_rerun_overwrite": False,
    }
    (result_root / "execution.json").write_text(json.dumps(execution, ensure_ascii=False, indent=2) + "\n")
    return execution


def main() -> None:
    parser = argparse.ArgumentParser(); sub = parser.add_subparsers(dest="command", required=True)
    seed_parser = sub.add_parser("run-seed"); seed_parser.add_argument("--target", required=True, type=Path); seed_parser.add_argument("--result-root", required=True, type=Path); seed_parser.add_argument("--seed", required=True, type=int)
    panel_parser = sub.add_parser("run-panel"); panel_parser.add_argument("--target", required=True, type=Path); panel_parser.add_argument("--result-root", type=Path, default=RESULT_ROOT); panel_parser.add_argument("--log-dir", required=True, type=Path); panel_parser.add_argument("--max-workers", required=True, type=int, choices=(0, 16))
    args = parser.parse_args()
    if args.command == "run-seed":
        record = run_seed(target=args.target.resolve(), result_root=args.result_root.resolve(), seed=int(args.seed))
        print(json.dumps({"seed": record["seed"], "record_sha256": record["record_sha256"]}, ensure_ascii=False)); return
    result = _launch_panel(target=args.target.resolve(), result_root=args.result_root.resolve(), log_dir=args.log_dir.resolve(), max_workers=int(args.max_workers))
    print(json.dumps(result, ensure_ascii=False))

if __name__ == "__main__": main()
