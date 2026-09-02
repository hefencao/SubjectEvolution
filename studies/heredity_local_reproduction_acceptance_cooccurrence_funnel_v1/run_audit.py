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
import se.execution as execution_module
from se.execution import DeterministicActionConflictResolver
from se.policy import Action
from se.runtime.reproduction import reproduction_energy_requirement
from se.runtime.reproduction_pairing import apply_reproduction_genetic_exchange
from se.runtime.sim import Simulation
import se.runtime.sim as sim_module
from se.subject_vm.storage import SubjectVMStorage

STAGES = (
    "LOCAL_CONTACT",
    "BOTH_REPRODUCTION_ELIGIBLE",
    "BOTH_FINAL_REPRODUCE_INTENT",
    "BOTH_VALID_CAPACITY_CANDIDATE",
    "BOTH_ACCEPTED_AFTER_CAPACITY",
    "CANONICAL_RECIPROCAL_PAIR",
)


def _natural_module():
    path = PROJECT / "studies/d1z_subject_vm_natural_trajectory_observation_v1/run_observation.py"
    spec = importlib.util.spec_from_file_location("acceptance_funnel_natural", path)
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
            seed=int(seed), ticks=TICKS,
            metrics_period=TICKS + 1, checkpoint_period=TICKS + 1,
        ),
        subject_vm=subject_cfg,
    )
    validate_config(cfg)
    if cfg.entities.reproduction_genetic_exchange_schema != PAIRING_DISABLED_SCHEMA:
        raise ValueError("acceptance funnel runtime must keep genetic exchange disabled")
    if cfg.entities.reproduction_capacity_arbitration != "stateless-random-v1":
        raise ValueError("acceptance funnel capacity arbitration drift")
    if not cfg.world.periodic or (cfg.world.grid_x, cfg.world.grid_y) != (64, 64):
        raise ValueError("acceptance funnel natural geometry drift")
    return cfg


def _periodic_chebyshev_distance(a: int, b: int, grid_x: int, grid_y: int) -> int:
    ax, ay = int(a) % int(grid_x), int(a) // int(grid_x)
    bx, by = int(b) % int(grid_x), int(b) // int(grid_x)
    dx = min(abs(ax - bx), int(grid_x) - abs(ax - bx))
    dy = min(abs(ay - by), int(grid_y) - abs(ay - by))
    return int(max(dx, dy))


def _local_unordered_pairs(rows: np.ndarray, cells: np.ndarray, *, grid_x: int, grid_y: int) -> list[tuple[int, int]]:
    r = np.asarray(rows, dtype=np.int32); c = np.asarray(cells, dtype=np.int32)
    if r.ndim != 1 or c.ndim != 1 or r.size != c.size:
        raise ValueError("local pair rows/cells must be aligned")
    pairs: list[tuple[int, int]] = []
    for i in range(r.size):
        for j in range(i + 1, r.size):
            if _periodic_chebyshev_distance(int(c[i]), int(c[j]), grid_x, grid_y) <= 1:
                a, b = int(r[i]), int(r[j])
                pairs.append((min(a, b), max(a, b)))
    return pairs


def _subject_vm_structural_diff(storage: SubjectVMStorage, a: int, b: int) -> tuple[int, int]:
    diff = width = 0
    for name in SubjectVMStorage.structural_array_names():
        values = np.asarray(getattr(storage, name))
        left, right = np.asarray(values[a]), np.asarray(values[b])
        if left.shape != right.shape:
            raise RuntimeError(f"SubjectVM structural shape mismatch: {name}")
        diff += int(np.count_nonzero(left != right)); width += int(left.size)
    return diff, width


def _canonical_pairs_from_prospective(prospective: Any, *, expected_birth_count: int) -> set[tuple[int, int]]:
    plan = prospective.genetic_parentage
    if plan is None:
        return set()
    groups: dict[tuple[int, int], int] = {}
    a_ids = np.asarray(plan.parent_a_entity_ids, dtype=np.uint64)
    b_ids = np.asarray(plan.parent_b_entity_ids, dtype=np.uint64)
    for a, b in zip(a_ids.tolist(), b_ids.tolist(), strict=True):
        key = tuple(sorted((int(a), int(b))))
        groups[key] = groups.get(key, 0) + 1
    if any(count != 2 for count in groups.values()):
        raise RuntimeError("canonical reciprocal pair must own exactly two birth overrides")
    if sum(groups.values()) > expected_birth_count:
        raise RuntimeError("prospective parentage override exceeds accepted birth count")
    return set(groups)


class RecordingConflictResolver:
    """Recording-only wrapper around the production deterministic resolver."""
    scientific_safe = True

    def __init__(self, cfg: Any) -> None:
        self._inner = DeterministicActionConflictResolver(cfg)
        self.cfg = cfg
        self.pending: dict[str, Any] | None = None

    def resolve(self, snapshot: Any, intents: Any, harvest_allocator: Any):
        if self.pending is not None:
            raise RuntimeError("previous resolver observation was not consumed")
        original_order = execution_module.order_reproduction_candidates
        order_calls: list[dict[str, np.ndarray]] = []

        def recording_order(candidates: np.ndarray, carrier_ids: np.ndarray, *, rule: str, run_seed: int, tick: int) -> np.ndarray:
            ordered = original_order(candidates, carrier_ids, rule=rule, run_seed=run_seed, tick=tick)
            order_calls.append({
                "candidate_intent_rows": np.asarray(candidates, dtype=np.int32).copy(),
                "ordered_intent_rows": np.asarray(ordered, dtype=np.int32).copy(),
            })
            return ordered

        execution_module.order_reproduction_candidates = recording_order
        try:
            plan = self._inner.resolve(snapshot, intents, harvest_allocator)
        finally:
            execution_module.order_reproduction_candidates = original_order

        reproduce_intent_rows = np.flatnonzero(np.asarray(intents.action) == int(Action.REPRODUCE)).astype(np.int32)
        if len(order_calls) != (1 if reproduce_intent_rows.size else 0):
            raise RuntimeError("production reproduction capacity ordering call-count drift")
        candidate_intent_rows = (
            order_calls[0]["candidate_intent_rows"] if order_calls else np.empty(0, dtype=np.int32)
        )
        ordered_intent_rows = (
            order_calls[0]["ordered_intent_rows"] if order_calls else np.empty(0, dtype=np.int32)
        )
        if set(candidate_intent_rows.tolist()) != set(ordered_intent_rows.tolist()):
            raise RuntimeError("production capacity ordering changed candidate set")
        accepted_source_rows = np.asarray(plan.birth_requests.source_rows, dtype=np.int32)
        expected_accepted = ordered_intent_rows[: int(snapshot.free_slot_count)]
        if not np.array_equal(accepted_source_rows, expected_accepted):
            raise RuntimeError("BirthRequestPlan source rows disagree with production capacity prefix")

        active = np.asarray(snapshot.active, dtype=np.int32).copy()
        cells = np.asarray(snapshot.cells, dtype=np.int32).copy()
        active_entities = np.asarray(snapshot.entity_id, dtype=np.uint64)[active].copy()
        active_subjects = np.asarray(snapshot.primary_subject_id, dtype=np.uint64)[active].copy()
        if snapshot.genotype is None:
            raise RuntimeError("acceptance funnel requires genotype snapshot")
        requirements = np.asarray(reproduction_energy_requirement(np.asarray(snapshot.genotype)[active], self.cfg), dtype=np.float32)
        eligible_mask = (np.asarray(snapshot.energy)[active] >= requirements) & (np.asarray(snapshot.fertility)[active] >= 0.5)
        eligible_rows = set(active[eligible_mask].tolist())
        final_intent_dense_rows = set(np.asarray(intents.carrier_index, dtype=np.int32)[reproduce_intent_rows].tolist())
        candidate_dense_rows = set(np.asarray(intents.carrier_index, dtype=np.int32)[candidate_intent_rows].tolist())
        ordered_dense_rows = np.asarray(intents.carrier_index, dtype=np.int32)[ordered_intent_rows]
        rank_by_dense = {int(row): int(rank) for rank, row in enumerate(ordered_dense_rows.tolist())}
        accepted_dense_rows = set(np.asarray(plan.birth_requests.parent_indices, dtype=np.int32).tolist())
        if not accepted_dense_rows.issubset(candidate_dense_rows):
            raise RuntimeError("accepted reproduction parent is not a valid capacity candidate")
        self.pending = {
            "tick": int(intents.submit_tick),
            "active_rows": active, "active_cells": cells,
            "active_entity_ids": active_entities, "active_subject_ids": active_subjects,
            "free_slot_count": int(snapshot.free_slot_count),
            "eligible_rows": eligible_rows,
            "final_intent_rows": final_intent_dense_rows,
            "candidate_rows": candidate_dense_rows,
            "rank_by_dense": rank_by_dense,
            "candidate_count": int(candidate_intent_rows.size),
            "accepted_rows": accepted_dense_rows,
            "accepted_count": int(plan.birth_requests.size),
            "reproduce_intent_count": int(reproduce_intent_rows.size),
        }
        return plan


def _stage_pair_counts(
    pairs: list[tuple[int, int]], *, eligible: set[int], final_intent: set[int], candidate: set[int], accepted: set[int], canonical: set[tuple[int, int]],
) -> dict[str, int]:
    counts = {stage: 0 for stage in STAGES}
    for a, b in pairs:
        key = (min(a, b), max(a, b))
        counts["LOCAL_CONTACT"] += 1
        if not (a in eligible and b in eligible): continue
        counts["BOTH_REPRODUCTION_ELIGIBLE"] += 1
        if not (a in final_intent and b in final_intent): continue
        counts["BOTH_FINAL_REPRODUCE_INTENT"] += 1
        if not (a in candidate and b in candidate): continue
        counts["BOTH_VALID_CAPACITY_CANDIDATE"] += 1
        if not (a in accepted and b in accepted): continue
        counts["BOTH_ACCEPTED_AFTER_CAPACITY"] += 1
        if key in canonical:
            counts["CANONICAL_RECIPROCAL_PAIR"] += 1
    vals = [counts[s] for s in STAGES]
    if any(vals[i + 1] > vals[i] for i in range(len(vals) - 1)):
        raise RuntimeError("local endpoint funnel is not nested")
    return counts


@contextmanager
def _acceptance_funnel_observer(simulation: Simulation, resolver: RecordingConflictResolver) -> Iterator[list[dict[str, Any]]]:
    original = sim_module.prepare_birth_requests
    calls: list[dict[str, Any]] = []

    def wrapper(sim: Simulation, requests: Any, snapshot: Any):
        if sim is not simulation:
            return original(sim, requests, snapshot)
        disabled = original(sim, requests, snapshot)
        if disabled is not requests:
            raise RuntimeError("disabled baseline did not preserve exact BirthRequestPlan object")
        rec = resolver.pending
        if rec is None:
            raise RuntimeError("prepare_birth_requests reached before resolver observation")
        resolver.pending = None
        if int(rec["tick"]) != int(requests.tick):
            raise RuntimeError("resolver/birth request tick mismatch")
        active = np.asarray(rec["active_rows"], dtype=np.int32)
        cells = np.asarray(rec["active_cells"], dtype=np.int32)
        pairs = _local_unordered_pairs(active, cells, grid_x=sim.cfg.world.grid_x, grid_y=sim.cfg.world.grid_y)
        prospective = apply_reproduction_genetic_exchange(
            requests, schema=PAIRING_ENABLED_SCHEMA,
            active_indices=active, active_cells=cells,
            entity_ids=snapshot.entity_id, subject_ids=snapshot.primary_subject_id,
            run_seed=sim.cfg.run.seed, grid_x=sim.cfg.world.grid_x,
            grid_y=sim.cfg.world.grid_y, periodic=sim.cfg.world.periodic,
        )
        canonical_entity_pairs = _canonical_pairs_from_prospective(prospective, expected_birth_count=int(requests.size))
        row_by_entity = {int(np.asarray(snapshot.entity_id)[row]): int(row) for row in active.tolist()}
        canonical_row_pairs = {
            tuple(sorted((row_by_entity[a], row_by_entity[b]))) for a, b in canonical_entity_pairs
        }
        all_counts = _stage_pair_counts(
            pairs, eligible=rec["eligible_rows"], final_intent=rec["final_intent_rows"],
            candidate=rec["candidate_rows"], accepted=rec["accepted_rows"], canonical=canonical_row_pairs,
        )
        lineage = np.asarray(sim.entities.lineage_id)
        same_pairs = [(a, b) for a, b in pairs if int(lineage[a]) == int(lineage[b])]
        cross_pairs = [(a, b) for a, b in pairs if int(lineage[a]) != int(lineage[b])]
        same_counts = _stage_pair_counts(
            same_pairs, eligible=rec["eligible_rows"], final_intent=rec["final_intent_rows"],
            candidate=rec["candidate_rows"], accepted=rec["accepted_rows"], canonical=canonical_row_pairs,
        )
        cross_counts = _stage_pair_counts(
            cross_pairs, eligible=rec["eligible_rows"], final_intent=rec["final_intent_rows"],
            candidate=rec["candidate_rows"], accepted=rec["accepted_rows"], canonical=canonical_row_pairs,
        )
        for stage in STAGES:
            if all_counts[stage] != same_counts[stage] + cross_counts[stage]:
                raise RuntimeError(f"descriptive lineage partition mismatch at {stage}")

        storage = sim.subject_vm.storage
        if storage is None:
            raise RuntimeError("acceptance funnel requires SubjectVM storage")
        details: list[dict[str, Any]] = []
        entity_ids = np.asarray(snapshot.entity_id, dtype=np.uint64)
        subject_ids = np.asarray(snapshot.primary_subject_id, dtype=np.uint64)
        genotype = np.asarray(snapshot.genotype)
        for a, b in pairs:
            if not (a in rec["eligible_rows"] and b in rec["eligible_rows"]):
                continue
            if not (a in rec["final_intent_rows"] and b in rec["final_intent_rows"]):
                continue
            ae, be = int(entity_ids[a]), int(entity_ids[b])
            ass, bs = int(subject_ids[a]), int(subject_ids[b])
            body_diff = int(np.count_nonzero(np.asarray(genotype[a]) != np.asarray(genotype[b])))
            body_width = int(np.asarray(genotype[a]).size)
            svm_diff, svm_width = _subject_vm_structural_diff(storage, a, b)
            if body_width != EXPECTED_BODY_GENOTYPE_WIDTH or svm_width != EXPECTED_SUBJECT_VM_STRUCTURAL_WIDTH:
                raise RuntimeError("direct heritable contrast width drift")
            candidate_flags = [a in rec["candidate_rows"], b in rec["candidate_rows"]]
            accepted_flags = [a in rec["accepted_rows"], b in rec["accepted_rows"]]
            ranks = [rec["rank_by_dense"].get(a), rec["rank_by_dense"].get(b)]
            details.append({
                "tick": int(requests.tick),
                "endpoint_entity_ids": [ae, be], "endpoint_subject_ids": [ass, bs],
                "endpoint_dense_rows": [int(a), int(b)],
                "eligibility_flags": [a in rec["eligible_rows"], b in rec["eligible_rows"]],
                "candidate_flags": candidate_flags,
                "production_capacity_ranks_zero_based": ranks,
                "candidate_count": int(rec["candidate_count"]), "free_slot_count": int(rec["free_slot_count"]),
                "accepted_flags": accepted_flags,
                "body_differing_locus_count": body_diff, "body_genotype_width": body_width,
                "subject_vm_structural_differing_element_count": svm_diff, "subject_vm_structural_width": svm_width,
                "same_legacy_lineage_descriptive": bool(int(lineage[a]) == int(lineage[b])),
                "canonical_reciprocal_pair": tuple(sorted((ae, be))) in canonical_entity_pairs,
            })
        calls.append({
            "tick": int(requests.tick), "active_count": int(active.size),
            "free_slot_count": int(rec["free_slot_count"]),
            "final_reproduce_intent_count": int(rec["reproduce_intent_count"]),
            "valid_capacity_candidate_count": int(rec["candidate_count"]),
            "accepted_birth_request_count": int(rec["accepted_count"]),
            "capacity_binding": bool(int(rec["candidate_count"]) > int(rec["free_slot_count"])),
            "capacity_rejected_candidate_count": max(int(rec["candidate_count"]) - int(rec["free_slot_count"]), 0),
            "all_local_pair_stage_counts": all_counts,
            "same_lineage_pair_stage_counts_descriptive": same_counts,
            "cross_lineage_pair_stage_counts_descriptive": cross_counts,
            "both_final_intent_pair_details": details,
        })
        return requests

    sim_module.prepare_birth_requests = wrapper
    try:
        yield calls
    finally:
        sim_module.prepare_birth_requests = original


def run_seed(*, target: Path, result_root: Path, seed: int) -> dict[str, Any]:
    info = verify_target(target)
    if int(seed) not in SEEDS:
        raise ValueError("seed is outside frozen 409xxx panel")
    if not result_root.is_dir():
        raise FileNotFoundError("panel result root must already exist")
    partial = result_root / f"_partial_seed_{seed}"; final = result_root / f"seed_{seed}"
    if partial.exists() or final.exists():
        raise FileExistsError("seed result already exists; no rerun/overwrite")
    partial.mkdir()
    cfg = _build_config(seed)
    resolver = RecordingConflictResolver(cfg)
    sim = Simulation(cfg, partial / "world", backend="cpu", conflict_resolver=resolver)
    natural = _natural_module()
    initial = np.flatnonzero(sim.entities.alive).astype(np.int32)
    graph_sha = natural.randomize_graph_structure(sim.subject_vm, initial, seed=int(seed))

    tick_rows: list[dict[str, Any]] = []
    detail_rows: list[dict[str, Any]] = []
    totals = {stage: 0 for stage in STAGES}
    same_totals = {stage: 0 for stage in STAGES}
    cross_totals = {stage: 0 for stage in STAGES}
    capacity_binding_ticks = capacity_rejected_candidates = 0
    total_final_intents = total_candidates = total_accepted = 0
    for expected_tick in range(TICKS):
        if int(sim.tick) != expected_tick:
            raise RuntimeError("acceptance funnel tick drift")
        with _acceptance_funnel_observer(sim, resolver) as calls:
            sim.step()
        if len(calls) != 1 or resolver.pending is not None:
            raise RuntimeError("acceptance funnel observer call-count/consumption drift")
        row = calls[0]
        if int(row["tick"]) != expected_tick:
            raise RuntimeError("acceptance funnel observer tick mismatch")
        for stage in STAGES:
            totals[stage] += int(row["all_local_pair_stage_counts"][stage])
            same_totals[stage] += int(row["same_lineage_pair_stage_counts_descriptive"][stage])
            cross_totals[stage] += int(row["cross_lineage_pair_stage_counts_descriptive"][stage])
        capacity_binding_ticks += int(bool(row["capacity_binding"]))
        capacity_rejected_candidates += int(row["capacity_rejected_candidate_count"])
        total_final_intents += int(row["final_reproduce_intent_count"])
        total_candidates += int(row["valid_capacity_candidate_count"])
        total_accepted += int(row["accepted_birth_request_count"])
        detail_rows.extend(row["both_final_intent_pair_details"])
        tick_rows.append({k: v for k, v in row.items() if k != "both_final_intent_pair_details"})

    record: dict[str, Any] = {
        "schema": SEED_RESULT_SCHEMA, "target_sha256": info["target_sha256"],
        "seed": int(seed), "ticks": TICKS, "graph_initializer_sha256": graph_sha,
        "runtime_reproduction_genetic_exchange_schema": str(cfg.entities.reproduction_genetic_exchange_schema),
        "runtime_genetic_parentage_writes": 0,
        "all_local_pair_stage_counts": totals,
        "same_lineage_pair_stage_counts_descriptive": same_totals,
        "cross_lineage_pair_stage_counts_descriptive": cross_totals,
        "final_reproduce_intent_count": total_final_intents,
        "valid_capacity_candidate_count": total_candidates,
        "accepted_birth_request_count": total_accepted,
        "capacity_binding_tick_count": capacity_binding_ticks,
        "capacity_rejected_candidate_count": capacity_rejected_candidates,
        "both_final_intent_pair_details": detail_rows,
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
    if max_workers not in (0, 16): raise ValueError("max-workers must be 0 or 16")
    if result_root.exists(): raise FileExistsError("formal result root already exists; no rerun/overwrite")
    result_root.mkdir(parents=True); log_dir.mkdir(parents=True, exist_ok=True)
    workers = min(len(SEEDS), 16) if max_workers == 0 else max_workers
    pending = list(SEEDS); active: dict[int, tuple[subprocess.Popen[Any], Any, Any]] = {}; completed: list[int] = []
    failure: tuple[int, int] | None = None; script = Path(__file__).resolve()
    try:
        while pending or active:
            while pending and len(active) < workers and failure is None:
                seed = pending.pop(0)
                out=(log_dir/f"seed_{seed}.stdout.log").open("w"); err=(log_dir/f"seed_{seed}.stderr.log").open("w")
                proc=subprocess.Popen([sys.executable,str(script),"run-seed","--target",str(target),"--result-root",str(result_root),"--seed",str(seed)],cwd=PROJECT,stdout=out,stderr=err,start_new_session=True)
                active[seed]=(proc,out,err)
            finished=[]
            for seed,(proc,out,err) in list(active.items()):
                rc=proc.poll()
                if rc is None: continue
                out.close(); err.close(); finished.append(seed)
                if rc != 0 and failure is None: failure=(seed,int(rc))
                elif rc == 0: completed.append(seed)
            for seed in finished: active.pop(seed,None)
            if failure is not None:
                for proc,_,_ in active.values():
                    if proc.poll() is None:
                        try: os.killpg(proc.pid,signal.SIGTERM)
                        except ProcessLookupError: pass
                for proc,out,err in active.values():
                    try: proc.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        try: os.killpg(proc.pid,signal.SIGKILL)
                        except ProcessLookupError: pass
                        proc.wait()
                    if not out.closed: out.close()
                    if not err.closed: err.close()
                active.clear(); break
            if pending or active: time.sleep(0.2)
    finally:
        for proc,out,err in active.values():
            if proc.poll() is None:
                try: os.killpg(proc.pid,signal.SIGTERM)
                except ProcessLookupError: pass
            if not out.closed: out.close()
            if not err.closed: err.close()
    if failure is not None: raise RuntimeError(f"seed {failure[0]} failed rc={failure[1]}; panel halted; no automatic rerun")
    finals=[result_root/f"seed_{seed}"/"seed_result.json" for seed in SEEDS]; partials=list(result_root.glob("_partial_seed_*"))
    if len(completed)!=len(SEEDS) or partials or not all(p.is_file() for p in finals):
        raise RuntimeError("mechanical panel completeness gate failed; assessment forbidden")
    execution={"schema":EXECUTION_SCHEMA,"target_sha256":info["target_sha256"],"requested_max_workers":int(max_workers),"resolved_max_workers":int(workers),"completed_source_count":len(completed),"expected_source_count":len(SEEDS),"partial_source_count":0,"scientific_assessment_performed":False,"automatic_resume_rerun_overwrite":False}
    (result_root/"execution.json").write_text(json.dumps(execution,ensure_ascii=False,indent=2)+"\n")
    return execution


def main() -> None:
    parser=argparse.ArgumentParser(); sub=parser.add_subparsers(dest="command",required=True)
    sp=sub.add_parser("run-seed"); sp.add_argument("--target",required=True,type=Path); sp.add_argument("--result-root",required=True,type=Path); sp.add_argument("--seed",required=True,type=int)
    pp=sub.add_parser("run-panel"); pp.add_argument("--target",required=True,type=Path); pp.add_argument("--result-root",type=Path,default=RESULT_ROOT); pp.add_argument("--log-dir",required=True,type=Path); pp.add_argument("--max-workers",required=True,type=int,choices=(0,16))
    args=parser.parse_args()
    if args.command=="run-seed":
        rec=run_seed(target=args.target.resolve(),result_root=args.result_root.resolve(),seed=int(args.seed)); print(json.dumps({"seed":rec["seed"],"record_sha256":rec["record_sha256"]})); return
    result=_launch_panel(target=args.target.resolve(),result_root=args.result_root.resolve(),log_dir=args.log_dir.resolve(),max_workers=int(args.max_workers)); print(json.dumps(result))

if __name__=="__main__": main()
