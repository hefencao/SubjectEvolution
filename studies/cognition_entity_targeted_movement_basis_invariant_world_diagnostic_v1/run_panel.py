from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
RECORDER_PATH = PROJECT / "studies/cognition_entity_targeted_movement_target_reference_binding_currentness_diagnostic_v1/recorder.py"
sys.path[:0] = [str(PROJECT / "src"), str(STUDY)]

from contract import (
    EXECUTION_SCHEMA,
    LOG_ROOT,
    MAX_WORLD_STEPS,
    RESULT_ROOT,
    SEEDS,
    SEED_RESULT_SCHEMA,
    WORLD_STEPS,
    csha,
    verify_target,
)
from pipeline import close, deterministic_npz_bytes, prime_standing, sample_rows, snapshot_arrays, world_config
from repaired_bearing_cut import bearing_expression_cut
from se.runtime.sim import Simulation


def _load_recorder_module():
    name = "v0588_frozen_target_reference_currentness_recorder"
    spec = importlib.util.spec_from_file_location(name, RECORDER_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load frozen target-reference recorder")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


REC = _load_recorder_module()


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _bearing_payload(audit: Any) -> dict[str, int]:
    raw = audit.payload()
    return {
        key: int(raw[key])
        for key in (
            "calls",
            "requested_rows",
            "current_observed_rows",
            "valid_target_rows",
            "would_be_applied_rows",
            "steering_changed_rows",
            "restored_direction_rows",
            "invalid_target_rows",
        )
    }


def _validate_recorder_alignment(diagnostic: dict[str, Any], bearing: dict[str, int]) -> None:
    if diagnostic["movement_calls"] != WORLD_STEPS or bearing["calls"] != WORLD_STEPS:
        raise RuntimeError("recorder/bearing call-count drift")
    if any(int(value) != 0 for value in diagnostic["alignment"].values()):
        raise RuntimeError(f"recorder alignment drift: {diagnostic['alignment']}")
    counts = diagnostic["counts"]
    if int(counts["movement_requested"]) != int(bearing["requested_rows"]):
        raise RuntimeError("requested rows disagree with bearing cut")
    if int(counts["movement_current_observed"]) != int(bearing["current_observed_rows"]):
        raise RuntimeError("current-observed rows disagree with bearing cut")
    if int(counts["movement_valid_target"]) != int(bearing["valid_target_rows"]):
        raise RuntimeError("valid-target rows disagree with bearing cut")
    if int(bearing["restored_direction_rows"]) != int(bearing["would_be_applied_rows"]):
        raise RuntimeError("bearing restoration drift")
    if int(counts["move_social_single_external_selected_present"]) != int(counts["move_social_direct_external_bound"]):
        raise RuntimeError("selected-present/direct-bound parity drift")
    if (
        int(counts["move_social_direct_external_bound"])
        + int(counts["move_social_objective_item_external_bound"])
        + int(counts["move_social_other_external_bound"])
        != int(counts["move_social_external_bound"])
    ):
        raise RuntimeError("external binding-source partition drift")


def run_seed(*, target: Path, result_root: Path, seed: int) -> dict[str, Any]:
    info = verify_target(target)
    if result_root.resolve() != RESULT_ROOT.resolve():
        raise ValueError("run-seed requires frozen result root")
    if seed not in SEEDS:
        raise ValueError("seed outside frozen panel")
    final = result_root / f"seed_{seed}"
    partial = result_root / f"_partial_seed_{seed}"
    if final.exists() or partial.exists():
        raise FileExistsError("seed output exists; no rerun")
    partial.mkdir(parents=True)
    source_index = SEEDS.index(seed)
    cfg = world_config(seed, WORLD_STEPS)
    sim = Simulation(cfg, partial / "world", backend="cpu")
    initial = np.flatnonzero(sim.entities.alive).astype(np.int32)
    if initial.size != 24:
        raise RuntimeError(f"frozen founder count drift: {initial.size}")
    standing = prime_standing(sim, initial, seed=seed, source_index=source_index)
    recorder = REC.TargetReferenceBindingCurrentnessAccumulator()
    try:
        with bearing_expression_cut() as bearing:
            for _ in range(WORLD_STEPS):
                with REC.record_target_reference_binding_currentness(recorder):
                    sim.step()
        if int(sim.tick) != WORLD_STEPS:
            raise RuntimeError("fixed world horizon drift")
        recorder.assert_idle()
        diagnostic = recorder.payload()
        bearing_payload = _bearing_payload(bearing)
        _validate_recorder_alignment(diagnostic, bearing_payload)
        selected = sample_rows(sim, seed)
        arrays = snapshot_arrays(sim, selected)
        snapshot = deterministic_npz_bytes(arrays)
        snapshot_path = partial / "final_endpoints.npz"
        snapshot_path.write_bytes(snapshot)
        topology_accounting = {
            key: int(value) if isinstance(value, int) else value
            for key, value in asdict(sim.subject_vm.topology_evolution_accounting).items()
        }
        selected_ids = [int(value) for value in sim.entities.entity_id[selected].tolist()]
        final_alive = int(np.count_nonzero(sim.entities.alive))
    finally:
        close(sim)

    record: dict[str, Any] = {
        "schema": SEED_RESULT_SCHEMA,
        "target_sha256": info["target_sha256"],
        "seed": seed,
        "source_index": source_index,
        "standing": standing,
        "world_topology_accounting": topology_accounting,
        "diagnostic": diagnostic,
        "bearing_cut_audit": bearing_payload,
        "world_steps": WORLD_STEPS,
        "fixed_window_complete": True,
        "final_alive_count": final_alive,
        "sample_rule": "sha256(source_seed|stable_entity_id), first24 final-alive; all if fewer",
        "sampled_endpoint_count": len(selected_ids),
        "sampled_entity_ids": selected_ids,
        "snapshot_file": "final_endpoints.npz",
        "snapshot_sha256": file_sha256(snapshot_path),
        "snapshot_bytes": snapshot_path.stat().st_size,
        "raw_computed_basis_rank": False,
        "seed_replacement_used": False,
        "window_extension_used": False,
        "scientific_assessment_performed": False,
        "contact_effect_requalification": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    record["record_sha256"] = csha(record)
    (partial / "seed_result.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    partial.rename(final)
    return record


def launch_panel(*, target: Path, result_root: Path, log_dir: Path, max_workers: int) -> dict[str, Any]:
    info = verify_target(target)
    if result_root.resolve() != RESULT_ROOT.resolve() or log_dir.resolve() != LOG_ROOT.resolve():
        raise ValueError("run-panel requires frozen result/log roots")
    if max_workers not in (0, 16):
        raise ValueError("max-workers must be 0 or 16")
    if result_root.exists() or log_dir.exists():
        raise FileExistsError("formal result/log root exists; no rerun")
    result_root.mkdir(parents=True)
    log_dir.mkdir(parents=True)
    workers = len(SEEDS) if max_workers == 0 else min(16, len(SEEDS))
    pending = list(SEEDS)
    active: dict[int, tuple[subprocess.Popen, Any, Any]] = {}
    completed: list[int] = []
    failure: tuple[int, int] | None = None
    script = Path(__file__).resolve()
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
        for seed, (proc, out, err) in list(active.items()):
            rc = proc.poll()
            if rc is None:
                continue
            out.close(); err.close(); active.pop(seed)
            if rc != 0 and failure is None:
                failure = (seed, int(rc))
            elif rc == 0:
                completed.append(seed)
        if failure:
            for proc, out, err in active.values():
                if proc.poll() is None:
                    try: os.killpg(proc.pid, 15)
                    except ProcessLookupError: pass
            for proc, out, err in active.values():
                try: proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    if proc.poll() is None:
                        try: os.killpg(proc.pid, 9)
                        except ProcessLookupError: pass
                    proc.wait()
                if not out.closed: out.close()
                if not err.closed: err.close()
            raise RuntimeError(f"seed {failure[0]} failed rc={failure[1]}; panel halted; no automatic rerun")
        if pending or active:
            time.sleep(0.2)

    rows = []
    total_steps = 0
    total_endpoints = 0
    for seed in SEEDS:
        path = result_root / f"seed_{seed}" / "seed_result.json"
        if not path.is_file():
            raise RuntimeError(f"missing final seed result: {seed}")
        data = json.loads(path.read_text())
        total_steps += int(data["world_steps"])
        total_endpoints += int(data["sampled_endpoint_count"])
        rows.append({
            "seed": seed,
            "record_sha256": data["record_sha256"],
            "record_file_sha256": file_sha256(path),
            "snapshot_file": f"seed_{seed}/{data['snapshot_file']}",
            "snapshot_sha256": data["snapshot_sha256"],
            "snapshot_bytes": int(data["snapshot_bytes"]),
            "sampled_endpoint_count": int(data["sampled_endpoint_count"]),
        })
    partials = list(result_root.glob("_partial_seed_*"))
    if len(completed) != len(SEEDS) or partials or total_steps != MAX_WORLD_STEPS:
        raise RuntimeError("panel completeness/world-step budget drift")
    unsigned = {
        "schema": EXECUTION_SCHEMA,
        "target_sha256": info["target_sha256"],
        "requested_max_workers": max_workers,
        "resolved_max_workers": workers,
        "completed_source_count": len(completed),
        "expected_source_count": len(SEEDS),
        "partial_source_count": 0,
        "world_steps_observed": total_steps,
        "world_step_budget": MAX_WORLD_STEPS,
        "sampled_endpoint_count": total_endpoints,
        "maximum_endpoint_budget": 768,
        "sources": rows,
        "raw_computed_basis_rank": False,
        "scientific_assessment_performed": False,
        "automatic_resume_rerun_overwrite": False,
    }
    raw = {**unsigned, "canonical_sha256": csha(unsigned)}
    (result_root / "raw.json").write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n")
    return raw


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    one = sub.add_parser("run-seed"); one.add_argument("--target", type=Path, required=True); one.add_argument("--result-root", type=Path, required=True); one.add_argument("--seed", type=int, required=True)
    panel = sub.add_parser("run-panel"); panel.add_argument("--target", type=Path, required=True); panel.add_argument("--result-root", type=Path, default=RESULT_ROOT); panel.add_argument("--log-dir", type=Path, default=LOG_ROOT); panel.add_argument("--max-workers", type=int, required=True, choices=(0,16))
    args = ap.parse_args()
    if args.cmd == "run-seed":
        result = run_seed(target=args.target.resolve(), result_root=args.result_root.resolve(), seed=args.seed)
        print(json.dumps({"seed": args.seed, "record_sha256": result["record_sha256"]}))
    else:
        result = launch_panel(target=args.target.resolve(), result_root=args.result_root.resolve(), log_dir=args.log_dir.resolve(), max_workers=args.max_workers)
        print(json.dumps({"canonical_sha256": result["canonical_sha256"], "completed_source_count": result["completed_source_count"], "world_steps_observed": result["world_steps_observed"]}))


if __name__ == "__main__": main()
