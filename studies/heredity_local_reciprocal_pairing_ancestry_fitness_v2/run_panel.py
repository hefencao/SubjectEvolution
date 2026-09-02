from __future__ import annotations

import argparse
import copy
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from typing import Any, Iterator

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT / "src"))
sys.path.insert(0, str(STUDY))

from contract import (
    EXECUTION_SCHEMA,
    EXPOSURE_WINDOW_STEPS,
    PAIRING_DISABLED_SCHEMA,
    PAIRING_ENABLED_SCHEMA,
    POST_LANDMARK_FOLLOWUP_STEPS,
    RESULT_ROOT,
    SEEDS,
    SEED_RESULT_SCHEMA,
    canonical_sha256,
    verify_target,
)
from se.cfg import load_config, validate_config
from se.analysis.parity import _semantic_leaves
from se.checkpointing import read_checkpoint_bundle
from se.evolution.lifecycle import genetic_parentage_request_indices
from se.runtime.birth_ancestry import BirthAncestryEventBatch, materialize_birth_ancestry_events
from se.runtime.reproduction_pairing import apply_reproduction_genetic_exchange
from se.runtime.sim import Simulation
import se.runtime.sim as sim_module


def _natural_module():
    path = PROJECT / "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py"
    spec = importlib.util.spec_from_file_location("local_reciprocal_ancestry_fitness_natural", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load frozen natural SubjectVM source")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _build_config(seed: int, *, ticks: int):
    base = load_config(PROJECT / "configs/mvp_small.json")
    natural = _natural_module()
    subject_cfg = natural.subject_vm_config()
    subject_cfg = replace(
        subject_cfg,
        thought_event=replace(
            subject_cfg.thought_event,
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
            ticks=int(ticks),
            metrics_period=int(ticks) + 1,
            checkpoint_period=int(ticks) + 1,
        ),
        subject_vm=subject_cfg,
    )
    validate_config(cfg)
    if not cfg.world.periodic or (cfg.world.grid_x, cfg.world.grid_y) != (64, 64):
        raise ValueError("frozen natural reciprocal context geometry drift")
    if cfg.entities.reproduction_genetic_exchange_schema != PAIRING_DISABLED_SCHEMA:
        raise ValueError("common source must begin with genetic exchange disabled")
    return cfg


def _semantic_leaf_exact_report(reference_state: dict[str, Any], candidate_state: dict[str, Any]) -> dict[str, Any]:
    """Compare the shared checkpoint-authoritative semantic surface exactly.

    The semantic surface is owned by ``se.analysis.parity._semantic_leaves``.
    This study adds no field exclusions and uses no numeric tolerance: paths,
    scalar Python types, ndarray dtypes/shapes and values must match exactly
    (with NaN accepted only at the same array positions).
    """

    reference = _semantic_leaves(reference_state)
    candidate = _semantic_leaves(candidate_state)
    reference_names = [name for name, _ in reference]
    candidate_names = [name for name, _ in candidate]
    if reference_names != candidate_names:
        return {
            "passed": False,
            "reason": "semantic-leaf-path-mismatch",
            "reference_leaf_count": len(reference),
            "candidate_leaf_count": len(candidate),
            "reference_only": sorted(set(reference_names) - set(candidate_names))[:32],
            "candidate_only": sorted(set(candidate_names) - set(reference_names))[:32],
        }
    for (name, left), (_, right) in zip(reference, candidate, strict=True):
        if isinstance(left, np.ndarray) or isinstance(right, np.ndarray):
            if not isinstance(left, np.ndarray) or not isinstance(right, np.ndarray):
                return {"passed": False, "reason": "semantic-leaf-array-type-mismatch", "path": name, "semantic_leaf_count": len(reference)}
            if left.dtype != right.dtype:
                return {"passed": False, "reason": "semantic-leaf-dtype-mismatch", "path": name, "reference_dtype": str(left.dtype), "candidate_dtype": str(right.dtype), "semantic_leaf_count": len(reference)}
            if left.shape != right.shape:
                return {"passed": False, "reason": "semantic-leaf-shape-mismatch", "path": name, "reference_shape": list(left.shape), "candidate_shape": list(right.shape), "semantic_leaf_count": len(reference)}
            if not np.array_equal(left, right, equal_nan=True):
                return {"passed": False, "reason": "semantic-leaf-value-mismatch", "path": name, "semantic_leaf_count": len(reference)}
            continue
        if type(left) is not type(right):
            return {"passed": False, "reason": "semantic-leaf-scalar-type-mismatch", "path": name, "reference_type": type(left).__name__, "candidate_type": type(right).__name__, "semantic_leaf_count": len(reference)}
        if isinstance(left, float) and np.isnan(left) and np.isnan(right):
            continue
        if left != right:
            return {"passed": False, "reason": "semantic-leaf-value-mismatch", "path": name, "semantic_leaf_count": len(reference)}
    return {"passed": True, "reason": None, "semantic_leaf_count": len(reference)}


def _physical_allocation_payload(allocation: Any) -> dict[str, Any]:
    req = allocation.requests
    return {
        "tick": int(req.tick),
        "source_rows": np.asarray(req.source_rows, dtype=np.int64).tolist(),
        "parent_indices": np.asarray(req.parent_indices, dtype=np.int64).tolist(),
        "parent_entity_ids": np.asarray(req.parent_entity_ids, dtype=np.uint64).astype(object).tolist(),
        "parent_subject_ids": np.asarray(req.parent_subject_ids, dtype=np.uint64).astype(object).tolist(),
        "capacity_arbitration": str(req.capacity_arbitration),
        "capacity_candidate_count": int(req.capacity_candidate_count),
        "capacity_available_slots": int(req.capacity_available_slots),
        "slots": np.asarray(allocation.slots, dtype=np.int64).tolist(),
        "offspring_entity_ids": np.asarray(allocation.offspring_entity_ids, dtype=np.uint64).astype(object).tolist(),
        "free_pool_version": int(allocation.free_pool_version),
    }


def _parentage_payload(requests: Any) -> dict[str, Any] | None:
    plan = requests.genetic_parentage
    if plan is None:
        return None
    request_rows = genetic_parentage_request_indices(plan, expected_birth_count=requests.size)
    return {
        "request_rows": np.asarray(request_rows, dtype=np.int64).tolist(),
        "parent_a_indices": np.asarray(plan.parent_a_indices, dtype=np.int64).tolist(),
        "parent_b_indices": np.asarray(plan.parent_b_indices, dtype=np.int64).tolist(),
        "parent_a_entity_ids": np.asarray(plan.parent_a_entity_ids, dtype=np.uint64).astype(object).tolist(),
        "parent_b_entity_ids": np.asarray(plan.parent_b_entity_ids, dtype=np.uint64).astype(object).tolist(),
        "parent_a_subject_ids": np.asarray(plan.parent_a_subject_ids, dtype=np.uint64).astype(object).tolist(),
        "parent_b_subject_ids": np.asarray(plan.parent_b_subject_ids, dtype=np.uint64).astype(object).tolist(),
        "schema": str(plan.schema),
    }


@contextmanager
def _prospective_pairing_observer(simulation: Simulation) -> Iterator[dict[str, Any]]:
    original = sim_module.prepare_birth_requests
    observed: dict[str, Any] = {}

    def wrapper(sim: Simulation, requests: Any, snapshot: Any):
        if sim is not simulation:
            return original(sim, requests, snapshot)
        disabled = original(sim, requests, snapshot)
        if disabled is not requests:
            raise RuntimeError("disabled common source did not preserve exact BirthRequestPlan object")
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
        observed["prospective"] = copy.deepcopy(prospective)
        return requests

    sim_module.prepare_birth_requests = wrapper
    try:
        yield observed
    finally:
        sim_module.prepare_birth_requests = original


@contextmanager
def _birth_event_observer(simulation: Simulation) -> Iterator[list[BirthAncestryEventBatch]]:
    original = sim_module.commit_subject_vm_birth_runtime
    observed: list[BirthAncestryEventBatch] = []

    def wrapper(sim: Simulation, allocation: Any, accepted_parents: np.ndarray, newborns: np.ndarray) -> None:
        original(sim, allocation, accepted_parents, newborns)
        if sim is not simulation or not allocation.size:
            return
        child_subject_ids = np.asarray(sim.entities.primary_subject_id[newborns], dtype=np.uint64)
        events = materialize_birth_ancestry_events(allocation, child_subject_ids)
        observed.append(copy.deepcopy(events))
        if sim.cfg.entities.reproduction_genetic_exchange_schema == PAIRING_ENABLED_SCHEMA:
            endpoint = sim.last_birth_ancestry_events
            if (
                endpoint.size != events.size
                or not np.array_equal(endpoint.child_entity_ids, events.child_entity_ids)
                or not np.array_equal(endpoint.child_subject_ids, events.child_subject_ids)
                or not np.array_equal(endpoint.genetic_parent_count, events.genetic_parent_count)
                or not np.array_equal(endpoint.genetic_parent_entity_ids, events.genetic_parent_entity_ids)
                or not np.array_equal(endpoint.genetic_parent_subject_ids, events.genetic_parent_subject_ids)
            ):
                raise RuntimeError("enabled runtime ancestry endpoint disagrees with study-local materializer")

    sim_module.commit_subject_vm_birth_runtime = wrapper
    try:
        yield observed
    finally:
        sim_module.commit_subject_vm_birth_runtime = original


def _restore_branch(checkpoint: Path, output_dir: Path, *, schema: str, final_tick: int) -> tuple[Simulation, dict[str, Any]]:
    metadata, record = read_checkpoint_bundle(checkpoint)
    base_cfg = record["config"]
    cfg = replace(
        base_cfg,
        entities=replace(base_cfg.entities, reproduction_genetic_exchange_schema=str(schema)),
        run=replace(
            base_cfg.run,
            ticks=int(final_tick),
            metrics_period=int(final_tick) + 1,
            checkpoint_period=int(final_tick) + 1,
        ),
    )
    validate_config(cfg)
    branch = Simulation(cfg, output_dir, backend="cpu")
    branch._restore_full_checkpoint_state(record["simulation"])
    branch.checkpoint_lineage = copy.deepcopy(record.get("checkpoint_lineage", []))
    branch.checkpoint_lineage.append({
        "checkpoint": str(checkpoint.resolve()),
        "checkpoint_schema": metadata["schema"],
        "checkpoint_project_version": metadata["project_version"],
        "checkpoint_tick": int(metadata["tick"]),
        "checkpoint_state_sha256": metadata["state_sha256"],
        "study_branch_restore": True,
        "reproduction_genetic_exchange_schema": str(schema),
    })
    return branch, metadata


def _assert_configs_equal_except_exchange(disabled: Simulation, enabled: Simulation) -> None:
    a = copy.deepcopy(disabled.cfg)
    b = copy.deepcopy(enabled.cfg)
    a = replace(a, entities=replace(a.entities, reproduction_genetic_exchange_schema="__MASKED__"))
    b = replace(b, entities=replace(b.entities, reproduction_genetic_exchange_schema="__MASKED__"))
    if a != b:
        raise RuntimeError("branch configs differ outside reproduction_genetic_exchange_schema")


def _initial_credit_map(simulation: Simulation, founder_ids: set[int]) -> dict[int, float]:
    active = np.flatnonzero(simulation.entities.alive).astype(np.int32)
    credits = {int(simulation.entities.entity_id[row]): 0.0 for row in active.tolist()}
    for entity_id in founder_ids:
        credits[int(entity_id)] = 1.0
    return credits


def _apply_ancestry_events(credits: dict[int, float], events: BirthAncestryEventBatch) -> tuple[float, int]:
    weighted_birth_mass = 0.0
    two_parent_births = 0
    for index in range(events.size):
        child = int(events.child_entity_ids[index])
        if child in credits:
            raise RuntimeError("birth ancestry observer encountered duplicate child entity identity")
        count = int(events.genetic_parent_count[index])
        parents = [int(x) for x in events.genetic_parent_entity_ids[index, :count].tolist()]
        if count not in (1, 2) or len(parents) != count or any(parent not in credits for parent in parents):
            raise RuntimeError("birth ancestry observer encountered missing/invalid parent identity")
        child_credit = credits[parents[0]] if count == 1 else 0.5 * (credits[parents[0]] + credits[parents[1]])
        if not 0.0 <= child_credit <= 1.0:
            raise RuntimeError("study-local ancestry credit left [0,1]")
        credits[child] = float(child_credit)
        weighted_birth_mass += float(child_credit)
        two_parent_births += int(count == 2)
    return weighted_birth_mass, two_parent_births


def _living_mass(simulation: Simulation, credits: dict[int, float]) -> float:
    active = np.flatnonzero(simulation.entities.alive).astype(np.int32)
    ids = [int(simulation.entities.entity_id[row]) for row in active.tolist()]
    missing = [entity_id for entity_id in ids if entity_id not in credits]
    if missing:
        raise RuntimeError(f"living entity identities missing ancestry credit: {missing[:4]}")
    return float(sum(credits[entity_id] for entity_id in ids))


def _run_branch(
    branch: Simulation,
    *,
    founder_ids: set[int],
    founder_count: int,
) -> dict[str, Any]:
    credits = _initial_credit_map(branch, founder_ids)
    weighted_birth_mass = 0.0
    two_parent_births = 0
    checkpoints: dict[str, float] = {}
    for relative in range(1, POST_LANDMARK_FOLLOWUP_STEPS + 1):
        with _birth_event_observer(branch) as batches:
            branch.step()
        if len(batches) > 1:
            raise RuntimeError("multiple committed birth batches observed in one step")
        if batches:
            mass, pair_count = _apply_ancestry_events(credits, batches[0])
            weighted_birth_mass += mass
            two_parent_births += pair_count
        if relative in (256, 512, 1024):
            checkpoints[str(relative)] = _living_mass(branch, credits) / founder_count
    return {
        "final_tick": int(branch.tick),
        "final_alive": int(np.count_nonzero(branch.entities.alive)),
        "cumulative_births_per_initial": float(branch.total_births / branch.cfg.world.initial_entities),
        "final_living_genetic_ancestry_mass_per_landmark_founder": _living_mass(branch, credits) / founder_count,
        "post_landmark_cumulative_ancestry_weighted_birth_mass_per_founder": weighted_birth_mass / founder_count,
        "subsequent_two_parent_birth_count": int(two_parent_births),
        "ancestry_mass_per_founder_at_post_landmark_steps": checkpoints,
    }


def run_seed(*, target: Path, result_root: Path, seed: int) -> dict[str, Any]:
    info = verify_target(target)
    if int(seed) not in SEEDS:
        raise ValueError("seed is outside frozen panel")
    final_dir = result_root / f"seed_{seed}"
    partial = result_root / f"_partial_seed_{seed}"
    if final_dir.exists() or partial.exists():
        raise FileExistsError("seed output already exists; no rerun/overwrite")
    partial.mkdir(parents=True)
    try:
        cfg = _build_config(seed, ticks=EXPOSURE_WINDOW_STEPS + POST_LANDMARK_FOLLOWUP_STEPS)
        source = Simulation(cfg, partial / "common_source", backend="cpu")
        natural = _natural_module()
        initial = np.flatnonzero(source.entities.alive).astype(np.int32)
        graph_sha = natural.randomize_graph_structure(source.subject_vm, initial, seed=int(seed))
        rolling = partial / "tick_start.sechk"
        source.save_full_checkpoint(rolling)
        exposure: dict[str, Any] | None = None
        for _ in range(EXPOSURE_WINDOW_STEPS):
            tick_start = int(source.tick)
            with _prospective_pairing_observer(source) as observed:
                source.step()
            prospective = observed.get("prospective")
            if prospective is None:
                raise RuntimeError("prospective pairing observer did not see BirthRequestPlan")
            if prospective.genetic_parentage is not None:
                exposure = {
                    "tick": tick_start,
                    "prospective_parentage": _parentage_payload(prospective),
                    "discarded_scout_physical_allocation": _physical_allocation_payload(source.last_birth_allocation),
                    "discarded_scout_semantic_state": source._full_checkpoint_state(),
                }
                break
            source.save_full_checkpoint(rolling)

        if exposure is None:
            record: dict[str, Any] = {
                "schema": SEED_RESULT_SCHEMA,
                "target_sha256": info["target_sha256"],
                "seed": int(seed),
                "graph_initializer_sha256": graph_sha,
                "common_exposure": False,
                "common_steps_executed": int(source.tick),
                "first_opportunity_tick": None,
                "landmark_founder_count": 0,
                "validity": {
                    "common_source_disabled": True,
                    "no_pair_by_fixed_window": int(source.tick) == EXPOSURE_WINDOW_STEPS,
                    "seed_replacement_used": False,
                    "window_extension_used": False,
                },
                "primary_delta": None,
                "secondary_itt_delta": {"cumulative_births_per_initial": 0.0, "final_alive": 0.0},
                "arms": None,
                "world_steps": int(source.tick),
                "scientific_assessment_performed": False,
                "selection_qualification": False,
                "V7_authorized": False,
            }
        else:
            checkpoint_meta, checkpoint_record = read_checkpoint_bundle(rolling)
            if int(checkpoint_meta["tick"]) != int(exposure["tick"]):
                raise RuntimeError("rolling checkpoint is not the first-opportunity tick-start")
            final_tick = int(exposure["tick"]) + 1 + POST_LANDMARK_FOLLOWUP_STEPS
            disabled, disabled_meta = _restore_branch(
                rolling, partial / "pairing_disabled", schema=PAIRING_DISABLED_SCHEMA, final_tick=final_tick
            )
            enabled, enabled_meta = _restore_branch(
                rolling, partial / "pairing_enabled", schema=PAIRING_ENABLED_SCHEMA, final_tick=final_tick
            )
            _assert_configs_equal_except_exchange(disabled, enabled)
            if disabled_meta["state_sha256"] != enabled_meta["state_sha256"] or disabled_meta["state_sha256"] != checkpoint_meta["state_sha256"]:
                raise RuntimeError("branch source checkpoint identity mismatch")

            with _birth_event_observer(disabled) as disabled_landmark_batches:
                disabled.step()
            with _birth_event_observer(enabled) as enabled_landmark_batches:
                enabled.step()
            disabled_alloc = disabled.last_birth_allocation
            enabled_alloc = enabled.last_birth_allocation
            disabled_physical = _physical_allocation_payload(disabled_alloc)
            enabled_physical = _physical_allocation_payload(enabled_alloc)
            if disabled_physical != exposure["discarded_scout_physical_allocation"]:
                raise RuntimeError("disabled landmark replay physical allocation differs from discarded scout")
            if disabled_physical != enabled_physical:
                raise RuntimeError("enabled landmark changed physical birth allocation")
            semantic_replay = _semantic_leaf_exact_report(
                exposure["discarded_scout_semantic_state"], disabled._full_checkpoint_state()
            )
            if semantic_replay.get("passed") is not True:
                raise RuntimeError(f"disabled landmark replay semantic state mismatch: {semantic_replay}")
            enabled_parentage = _parentage_payload(enabled_alloc.requests)
            if enabled_parentage != exposure["prospective_parentage"]:
                raise RuntimeError("enabled landmark parentage differs from prospective common-world pairing")
            if enabled_parentage is None:
                raise RuntimeError("first-opportunity enabled landmark did not materialize parentage")
            request_rows = enabled_parentage["request_rows"]
            if len(request_rows) < 2:
                raise RuntimeError("landmark founder cohort must contain at least two newborns")
            founder_ids = {int(enabled_alloc.offspring_entity_ids[index]) for index in request_rows}
            if len(founder_ids) != len(request_rows):
                raise RuntimeError("landmark founder offspring identities are not unique")
            if len(disabled_landmark_batches) > 1 or len(enabled_landmark_batches) > 1:
                raise RuntimeError("multiple landmark ancestry batches observed")

            founder_count = len(founder_ids)
            disabled_metrics = _run_branch(disabled, founder_ids=founder_ids, founder_count=founder_count)
            enabled_metrics = _run_branch(enabled, founder_ids=founder_ids, founder_count=founder_count)
            primary_delta = (
                enabled_metrics["final_living_genetic_ancestry_mass_per_landmark_founder"]
                - disabled_metrics["final_living_genetic_ancestry_mass_per_landmark_founder"]
            )
            record = {
                "schema": SEED_RESULT_SCHEMA,
                "target_sha256": info["target_sha256"],
                "seed": int(seed),
                "graph_initializer_sha256": graph_sha,
                "common_exposure": True,
                "common_steps_executed": int(exposure["tick"] + 1),
                "first_opportunity_tick": int(exposure["tick"]),
                "landmark_founder_count": founder_count,
                "landmark_founder_entity_ids": sorted(founder_ids),
                "prospective_parentage": exposure["prospective_parentage"],
                "validity": {
                    "common_source_disabled": True,
                    "rolling_tick_start_checkpoint_exact": True,
                    "branch_source_checkpoint_state_sha256": checkpoint_meta["state_sha256"],
                    "branch_configs_equal_except_exchange_schema": True,
                    "disabled_landmark_replay_exact_to_discarded_scout": True,
                    "replay_identity_comparator": "src/se/analysis/parity.py::_semantic_leaves exact path/type/value",
                    "replay_semantic_leaf_count": int(semantic_replay["semantic_leaf_count"]),
                    "landmark_physical_birth_allocation_exact_between_arms": True,
                    "enabled_parentage_exact_to_prospective_pairing": True,
                    "study_local_materializer_used_both_arms": True,
                    "legacy_lineage_id_used": False,
                    "seed_replacement_used": False,
                    "window_extension_used": False,
                },
                "primary_delta": float(primary_delta),
                "secondary_mediation_delta": float(
                    enabled_metrics["post_landmark_cumulative_ancestry_weighted_birth_mass_per_founder"]
                    - disabled_metrics["post_landmark_cumulative_ancestry_weighted_birth_mass_per_founder"]
                ),
                "secondary_itt_delta": {
                    "cumulative_births_per_initial": float(
                        enabled_metrics["cumulative_births_per_initial"] - disabled_metrics["cumulative_births_per_initial"]
                    ),
                    "final_alive": int(enabled_metrics["final_alive"] - disabled_metrics["final_alive"]),
                },
                "arms": {
                    "pairing-disabled": disabled_metrics,
                    "local-reciprocal-pairing-enabled": enabled_metrics,
                },
                "world_steps": int(exposure["tick"] + 1 + 2 * (POST_LANDMARK_FOLLOWUP_STEPS + 1)),
                "scientific_assessment_performed": False,
                "selection_qualification": False,
                "V7_authorized": False,
            }
        unsigned = dict(record)
        record["record_sha256"] = canonical_sha256(unsigned)
        (partial / "seed_result.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        partial.rename(final_dir)
        return record
    except Exception:
        raise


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
                    [
                        sys.executable,
                        str(script),
                        "run-seed",
                        "--target",
                        str(target),
                        "--result-root",
                        str(result_root),
                        "--seed",
                        str(seed),
                    ],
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
                        try:
                            os.killpg(proc.pid, 15)
                        except ProcessLookupError:
                            pass
                for proc, out, err in active.values():
                    try:
                        proc.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        try:
                            os.killpg(proc.pid, 9)
                        except ProcessLookupError:
                            pass
                        proc.wait()
                    if not out.closed: out.close()
                    if not err.closed: err.close()
                active.clear()
                break
            if pending or active:
                time.sleep(0.2)
    finally:
        for proc, out, err in active.values():
            if proc.poll() is None:
                try:
                    os.killpg(proc.pid, 15)
                except ProcessLookupError:
                    pass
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
        "automatic_rerun_after_failure": False,
    }
    (result_root / "execution.json").write_text(json.dumps(execution, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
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
        record = run_seed(target=args.target.resolve(), result_root=args.result_root.resolve(), seed=args.seed)
        print(json.dumps({"seed": record["seed"], "record_sha256": record["record_sha256"]}, ensure_ascii=False))
    else:
        result = _launch_panel(
            target=args.target.resolve(),
            result_root=args.result_root.resolve(),
            log_dir=args.log_dir.resolve(),
            max_workers=int(args.max_workers),
        )
        print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
