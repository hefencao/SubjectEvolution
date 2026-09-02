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
from se.runtime.reproduction_pairing import apply_reproduction_genetic_exchange
from se.runtime.sim import Simulation
import se.runtime.sim as sim_module
from se.subject_vm.storage import SubjectVMStorage


def _natural_module():
    path = PROJECT / "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py"
    spec = importlib.util.spec_from_file_location("heritable_contrast_supply_natural", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load frozen natural SubjectVM source")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _build_config(seed: int):
    base = load_config(PROJECT / "configs/mvp_small.json")
    natural = _natural_module()
    subject_cfg = replace(
        natural.subject_vm_config(),
        thought_event=replace(
            natural.subject_vm_config().thought_event,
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
        raise ValueError("contrast-supply runtime must keep genetic exchange disabled")
    if not cfg.world.periodic or (cfg.world.grid_x, cfg.world.grid_y) != (64, 64):
        raise ValueError("contrast-supply natural geometry drift")
    return cfg


def _periodic_chebyshev_distance(a: int, b: int, grid_x: int, grid_y: int) -> int:
    ax, ay = int(a) % int(grid_x), int(a) // int(grid_x)
    bx, by = int(b) % int(grid_x), int(b) // int(grid_x)
    dx = min(abs(ax - bx), int(grid_x) - abs(ax - bx))
    dy = min(abs(ay - by), int(grid_y) - abs(ay - by))
    return int(max(dx, dy))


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
    """Read direct contrast only after production prospective parentage exists.

    A production reciprocal pair appears twice in sparse parentage because both
    already-accepted actors keep one birth.  This function validates that
    reciprocal two-row representation and returns one event per stable pair.
    """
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
        key = (
            int(a_entities[index]), int(a_subjects[index]),
            int(b_entities[index]), int(b_subjects[index]),
        )
        groups.setdefault(key, []).append(index)

    cell_by_row = {
        int(row): int(cell)
        for row, cell in zip(
            np.asarray(active_indices, dtype=np.int32).tolist(),
            np.asarray(active_cells, dtype=np.int32).tolist(),
            strict=True,
        )
    }
    events: list[dict[str, Any]] = []
    for key, indices in sorted(groups.items()):
        if len(indices) != 2:
            raise RuntimeError("canonical reciprocal parent pair must own exactly two sparse birth overrides")
        i0, i1 = indices
        if int(a_rows[i0]) != int(a_rows[i1]) or int(b_rows[i0]) != int(b_rows[i1]):
            raise RuntimeError("reciprocal parentage rows disagree on parent dense rows")
        if len({int(request_rows[i0]), int(request_rows[i1])}) != 2:
            raise RuntimeError("reciprocal pair must map to two distinct accepted birth requests")
        req = np.asarray([request_rows[i0], request_rows[i1]], dtype=np.int32)
        a_e, a_s, b_e, b_s = key
        if set(int(value) for value in accepted_entities[req].tolist()) != {a_e, b_e}:
            raise RuntimeError("reciprocal pair overrides do not belong to both accepted parent actors")
        if set(int(value) for value in accepted_subjects[req].tolist()) != {a_s, b_s}:
            raise RuntimeError("reciprocal pair subject overrides do not belong to both accepted parent actors")
        a_row, b_row = int(a_rows[i0]), int(b_rows[i0])
        if int(world_entity_ids[a_row]) != a_e or int(world_entity_ids[b_row]) != b_e:
            raise RuntimeError("prospective parent entity identity is stale")
        if int(world_subject_ids[a_row]) != a_s or int(world_subject_ids[b_row]) != b_s:
            raise RuntimeError("prospective parent subject identity is stale")

        left = np.asarray(genotype[a_row])
        right = np.asarray(genotype[b_row])
        if left.shape != right.shape:
            raise RuntimeError("BODY genotype parent shapes disagree")
        body_diff = int(np.count_nonzero(left != right))
        body_width = int(left.size)

        svm_diff = 0
        svm_width = 0
        for name in SubjectVMStorage.structural_array_names():
            values = np.asarray(structural_arrays[name])
            x = np.asarray(values[a_row])
            y = np.asarray(values[b_row])
            if x.shape != y.shape:
                raise RuntimeError(f"SubjectVM structural parent shapes disagree: {name}")
            svm_diff += int(np.count_nonzero(x != y))
            svm_width += int(x.size)

        if a_row not in cell_by_row or b_row not in cell_by_row:
            raise RuntimeError("prospective parent missing from resolver cell snapshot")
        distance = _periodic_chebyshev_distance(
            cell_by_row[a_row], cell_by_row[b_row], grid_x, grid_y
        )
        if distance > 1:
            raise RuntimeError("production prospective reciprocal pair exceeds radius-1 locality")
        events.append({
            "tick": int(prospective.tick),
            "parent_a_row": a_row,
            "parent_b_row": b_row,
            "parent_a_entity_id": a_e,
            "parent_b_entity_id": b_e,
            "parent_a_subject_id": a_s,
            "parent_b_subject_id": b_s,
            "birth_request_indices": sorted([int(request_rows[i0]), int(request_rows[i1])]),
            "body_differing_locus_count": body_diff,
            "body_genotype_width": body_width,
            "subject_vm_structural_differing_element_count": svm_diff,
            "subject_vm_structural_width": svm_width,
            "any_direct_heritable_contrast": bool(body_diff > 0 or svm_diff > 0),
            "same_legacy_lineage_descriptive": bool(int(lineage_id[a_row]) == int(lineage_id[b_row])),
            "parent_generations_descriptive": [int(generation[a_row]), int(generation[b_row])],
            "periodic_chebyshev_cell_distance_descriptive": distance,
        })
    return events


@contextmanager
def _prospective_contrast_observer(simulation: Simulation) -> Iterator[list[dict[str, Any]]]:
    original = sim_module.prepare_birth_requests
    calls: list[dict[str, Any]] = []

    def wrapper(sim: Simulation, requests: Any, snapshot: Any):
        if sim is not simulation:
            return original(sim, requests, snapshot)
        disabled = original(sim, requests, snapshot)
        if disabled is not requests:
            raise RuntimeError("disabled natural source did not preserve exact BirthRequestPlan object")
        prospective = apply_reproduction_genetic_exchange(
            requests,
            schema=PAIRING_ENABLED_SCHEMA,
            active_indices=snapshot.active,
            active_cells=snapshot.cells,
            entity_ids=snapshot.entity_id,
            subject_ids=snapshot.primary_subject_id,
            run_seed=sim.cfg.run.seed,
            grid_x=sim.cfg.world.grid_x,
            grid_y=sim.cfg.world.grid_y,
            periodic=sim.cfg.world.periodic,
        )
        storage = sim.subject_vm.storage
        if storage is None:
            raise RuntimeError("natural contrast-supply baseline requires SubjectVM storage")
        pair_events = _measure_plan_contrast(
            prospective=prospective,
            accepted_parent_entity_ids=requests.parent_entity_ids,
            accepted_parent_subject_ids=requests.parent_subject_ids,
            genotype=sim.entities.genotype,
            lineage_id=sim.entities.lineage_id,
            generation=sim.entities.generation,
            world_entity_ids=sim.entities.entity_id,
            world_subject_ids=sim.entities.primary_subject_id,
            active_indices=snapshot.active,
            active_cells=snapshot.cells,
            structural_arrays={
                name: getattr(storage, name)
                for name in SubjectVMStorage.structural_array_names()
            },
            grid_x=sim.cfg.world.grid_x,
            grid_y=sim.cfg.world.grid_y,
        )
        calls.append({
            "tick": int(requests.tick),
            "accepted_actor_count": int(requests.size),
            "pair_events": pair_events,
        })
        # Critical observer-only contract: discard prospective sidecar.
        return requests

    sim_module.prepare_birth_requests = wrapper
    try:
        yield calls
    finally:
        sim_module.prepare_birth_requests = original


def run_seed(*, target: Path, result_root: Path, seed: int) -> dict[str, Any]:
    info = verify_target(target)
    if int(seed) not in SEEDS:
        raise ValueError("seed is outside frozen 407xxx panel")
    if not result_root.is_dir():
        raise FileNotFoundError("panel result root must already exist")
    partial = result_root / f"_partial_seed_{seed}"
    final = result_root / f"seed_{seed}"
    if partial.exists() or final.exists():
        raise FileExistsError("seed result already exists; no rerun/overwrite")
    partial.mkdir()
    cfg = _build_config(seed)
    sim = Simulation(cfg, partial / "world", backend="cpu")
    natural = _natural_module()
    initial = np.flatnonzero(sim.entities.alive).astype(np.int32)
    graph_sha = natural.randomize_graph_structure(sim.subject_vm, initial, seed=int(seed))

    accepted_actor_ticks = 0
    ticks_with_accepted_actor = 0
    ticks_with_pair = 0
    pair_events: list[dict[str, Any]] = []
    for expected_tick in range(TICKS):
        if int(sim.tick) != expected_tick:
            raise RuntimeError("natural contrast-supply tick drift")
        with _prospective_contrast_observer(sim) as calls:
            sim.step()
        if len(calls) != 1:
            raise RuntimeError("prepare_birth_requests observer must be called exactly once per world step")
        observed = calls[0]
        accepted = int(observed["accepted_actor_count"])
        events = list(observed["pair_events"])
        accepted_actor_ticks += accepted
        ticks_with_accepted_actor += int(accepted > 0)
        ticks_with_pair += int(bool(events))
        for event in events:
            if event["body_genotype_width"] != EXPECTED_BODY_GENOTYPE_WIDTH:
                raise RuntimeError("BODY genotype width drift")
            if event["subject_vm_structural_width"] != EXPECTED_SUBJECT_VM_STRUCTURAL_WIDTH:
                raise RuntimeError("SubjectVM structural heredity width drift")
            pair_events.append(event)
        allocation = sim.last_birth_allocation
        if allocation is not None and allocation.requests.genetic_parentage is not None:
            raise RuntimeError("observer-only supply audit leaked prospective parentage into runtime")

    record: dict[str, Any] = {
        "schema": SEED_RESULT_SCHEMA,
        "target_sha256": info["target_sha256"],
        "seed": int(seed),
        "ticks": TICKS,
        "graph_initializer_sha256": graph_sha,
        "runtime_reproduction_genetic_exchange_schema": str(cfg.entities.reproduction_genetic_exchange_schema),
        "runtime_genetic_parentage_writes": 0,
        "accepted_reproduction_actor_ticks": int(accepted_actor_ticks),
        "ticks_with_accepted_reproduction_actor": int(ticks_with_accepted_actor),
        "canonical_pair_event_count": len(pair_events),
        "ticks_with_at_least_one_canonical_pair": int(ticks_with_pair),
        "pair_events": pair_events,
        "runner_scientific_assessment_performed": False,
        "selection_qualification": False,
        "V7_authorized": False,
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
    workers = len(SEEDS) if max_workers == 0 else max_workers
    pending = list(SEEDS)
    active: dict[int, tuple[subprocess.Popen[Any], Any, Any]] = {}
    completed: list[int] = []
    failure: tuple[int, int] | None = None
    script = Path(__file__).resolve()
    try:
        while pending or active:
            while pending and len(active) < workers and failure is None:
                seed = pending.pop(0)
                out = (log_dir / f"seed_{seed}.stdout.log").open("w")
                err = (log_dir / f"seed_{seed}.stderr.log").open("w")
                proc = subprocess.Popen(
                    [sys.executable, str(script), "run-seed", "--target", str(target), "--result-root", str(result_root), "--seed", str(seed)],
                    cwd=PROJECT,
                    stdout=out,
                    stderr=err,
                    start_new_session=True,
                )
                active[seed] = (proc, out, err)
            finished: list[int] = []
            for seed, (proc, out, err) in list(active.items()):
                rc = proc.poll()
                if rc is None:
                    continue
                out.close(); err.close(); finished.append(seed)
                if rc != 0 and failure is None:
                    failure = (seed, int(rc))
                elif rc == 0:
                    completed.append(seed)
            for seed in finished:
                active.pop(seed, None)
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
            if pending or active:
                time.sleep(0.2)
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
        "schema": EXECUTION_SCHEMA,
        "target_sha256": info["target_sha256"],
        "requested_max_workers": int(max_workers),
        "resolved_max_workers": int(workers),
        "completed_source_count": len(completed),
        "expected_source_count": len(SEEDS),
        "partial_source_count": 0,
        "scientific_assessment_performed": False,
        "automatic_resume_rerun_overwrite": False,
    }
    (result_root / "execution.json").write_text(json.dumps(execution, ensure_ascii=False, indent=2) + "\n")
    return execution


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    seed_parser = sub.add_parser("run-seed")
    seed_parser.add_argument("--target", required=True, type=Path)
    seed_parser.add_argument("--result-root", required=True, type=Path)
    seed_parser.add_argument("--seed", required=True, type=int)
    panel_parser = sub.add_parser("run-panel")
    panel_parser.add_argument("--target", required=True, type=Path)
    panel_parser.add_argument("--result-root", type=Path, default=RESULT_ROOT)
    panel_parser.add_argument("--log-dir", required=True, type=Path)
    panel_parser.add_argument("--max-workers", required=True, type=int, choices=(0, 16))
    args = parser.parse_args()
    if args.command == "run-seed":
        record = run_seed(target=args.target.resolve(), result_root=args.result_root.resolve(), seed=int(args.seed))
        print(json.dumps({"seed": record["seed"], "record_sha256": record["record_sha256"]}, ensure_ascii=False))
        return
    result = _launch_panel(target=args.target.resolve(), result_root=args.result_root.resolve(), log_dir=args.log_dir.resolve(), max_workers=int(args.max_workers))
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
