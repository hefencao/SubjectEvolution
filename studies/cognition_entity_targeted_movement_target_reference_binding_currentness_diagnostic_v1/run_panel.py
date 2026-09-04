from __future__ import annotations

import argparse
import importlib.util
import json
import os
import subprocess
import sys
import time
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
CORE = PROJECT / "studies/heredity_joint_reproduction_descendant_ancestry_fitness_v2"
sys.path[:0] = [str(PROJECT), str(PROJECT / "src"), str(STUDY), str(CORE)]

from contract import (
    ENABLED_MOVEMENT_SCHEMA,
    ENABLED_NATAL_SCHEMA,
    EXECUTION_SCHEMA,
    EXPOSURE_WINDOW_STEPS,
    LOG_ROOT,
    MAXIMUM_TOTAL_WORLD_STEPS,
    NATAL_ENERGY_PER_DISTANCE,
    NATAL_MAX_DISTANCE,
    RESULT_ROOT,
    SEEDS,
    SEED_RESULT_SCHEMA,
    TRANSACTION_SCHEMA,
    canonical_sha256,
    verify_target,
)
from recorder import (
    TargetReferenceBindingCurrentnessAccumulator,
    record_target_reference_binding_currentness,
)
import runner_core as RC
from se.cfg import validate_config
from se.runtime.sim import Simulation

CUT_PATH = PROJECT / "studies/cognition_entity_targeted_movement_common_prehistory_causal_panel_v1/cut.py"


def load_bearing_cut_module():
    name = "target_reference_currentness_frozen_bearing_cut"
    spec = importlib.util.spec_from_file_location(name, CUT_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load frozen bearing cut")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def close(sim: Simulation) -> None:
    sim.metrics.close()
    sim.evolution_progress.close()
    sim.knowledge.close()


def build_config(seed: int, *, ticks: int):
    base = RC.build_config(seed, ticks=ticks, transaction_schema=TRANSACTION_SCHEMA)
    cfg = replace(
        base,
        entities=replace(
            base.entities,
            natal_dispersal_schema=ENABLED_NATAL_SCHEMA,
            natal_dispersal_max_distance=NATAL_MAX_DISTANCE,
            natal_dispersal_energy_per_distance=NATAL_ENERGY_PER_DISTANCE,
        ),
        policy=replace(
            base.policy,
            subject_entity_targeted_movement_mediation_schema=ENABLED_MOVEMENT_SCHEMA,
        ),
    )
    validate_config(cfg)
    if cfg.entities.reproduction_transaction_schema != TRANSACTION_SCHEMA:
        raise ValueError("formal transaction config drift")
    if cfg.policy.subject_entity_targeted_movement_mediation_schema != ENABLED_MOVEMENT_SCHEMA:
        raise ValueError("formal movement config drift")
    if int(cfg.subject_vm.activation.entity_reference_capacity) != 5:
        raise ValueError("formal entity-reference capacity drift")
    if int(cfg.subject_vm.activation.reference_retention_ticks) != 24:
        raise ValueError("formal reference-retention drift")
    if int(cfg.policy.partner_samples) != 4:
        raise ValueError("formal partner-sample drift")
    if float(cfg.information.channel_loss) != 0.15:
        raise ValueError("formal information channel-loss drift")
    return cfg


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
    cfg = build_config(seed, ticks=EXPOSURE_WINDOW_STEPS)
    sim = Simulation(cfg, partial / "common_source", backend="cpu")
    RC.assert_builtin_resolver(sim)
    natural = RC.natural_module()
    initial = np.flatnonzero(sim.entities.alive).astype(np.int32)
    graph_sha = natural.randomize_graph_structure(sim.subject_vm, initial, seed=seed)
    accumulator = TargetReferenceBindingCurrentnessAccumulator()
    cut = load_bearing_cut_module()
    try:
        with cut.bearing_expression_cut() as bearing:
            for _ in range(EXPOSURE_WINDOW_STEPS):
                with record_target_reference_binding_currentness(accumulator):
                    sim.step()
        if int(sim.tick) != EXPOSURE_WINDOW_STEPS:
            raise RuntimeError("fixed diagnostic horizon drift")
        accumulator.assert_idle()
    finally:
        close(sim)
    diagnostic = accumulator.payload()
    bearing_payload = _bearing_payload(bearing)
    if diagnostic["movement_calls"] != EXPOSURE_WINDOW_STEPS:
        raise RuntimeError("movement-recorder call-count drift")
    if bearing_payload["calls"] != EXPOSURE_WINDOW_STEPS:
        raise RuntimeError("bearing-cut call-count drift")
    if any(int(value) != 0 for value in diagnostic["alignment"].values()):
        raise RuntimeError(f"recorder identity alignment drift: {diagnostic['alignment']}")
    counts = diagnostic["counts"]
    if int(counts["movement_requested"]) != int(bearing_payload["requested_rows"]):
        raise RuntimeError("recorder requested rows disagree with frozen bearing cut")
    if int(counts["movement_current_observed"]) != int(bearing_payload["current_observed_rows"]):
        raise RuntimeError("recorder current-observed rows disagree with frozen bearing cut")
    if int(counts["movement_valid_target"]) != int(bearing_payload["valid_target_rows"]):
        raise RuntimeError("recorder valid-target rows disagree with frozen bearing cut")
    if int(bearing_payload["restored_direction_rows"]) != int(bearing_payload["would_be_applied_rows"]):
        raise RuntimeError("bearing-cut restore drift")
    if int(counts["move_social_single_external_selected_present"]) != int(
        counts["move_social_direct_external_bound"]
    ):
        raise RuntimeError("selected-present/direct-external-bound parity drift")
    if (
        int(counts["move_social_direct_external_bound"])
        + int(counts["move_social_objective_item_external_bound"])
        + int(counts["move_social_other_external_bound"])
        != int(counts["move_social_external_bound"])
    ):
        raise RuntimeError("external binding-source partition drift")
    record = {
        "schema": SEED_RESULT_SCHEMA,
        "target_sha256": info["target_sha256"],
        "seed": seed,
        "graph_initializer_sha256": graph_sha,
        "diagnostic": diagnostic,
        "bearing_cut_audit": bearing_payload,
        "world_steps": EXPOSURE_WINDOW_STEPS,
        "fixed_window_complete": True,
        "seed_replacement_used": False,
        "window_extension_used": False,
        "scientific_assessment_performed": False,
        "contact_effect_requalification": False,
        "selection_qualification": False,
        "V7_authorized": False,
    }
    record["record_sha256"] = canonical_sha256(record)
    (partial / "seed_result.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2) + "\n"
    )
    partial.rename(final)
    return record


def launch_panel(
    *, target: Path, result_root: Path, log_dir: Path, max_workers: int
) -> dict[str, Any]:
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
        for seed, (proc, out, err) in list(active.items()):
            rc = proc.poll()
            if rc is None:
                continue
            out.close()
            err.close()
            active.pop(seed)
            if rc != 0 and failure is None:
                failure = (seed, int(rc))
            elif rc == 0:
                completed.append(seed)
        if failure:
            for proc, out, err in active.values():
                if proc.poll() is None:
                    try:
                        os.killpg(proc.pid, 15)
                    except ProcessLookupError:
                        pass
            for proc, out, err in active.values():
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    if proc.poll() is None:
                        try:
                            os.killpg(proc.pid, 9)
                        except ProcessLookupError:
                            pass
                    proc.wait()
                if not out.closed:
                    out.close()
                if not err.closed:
                    err.close()
            raise RuntimeError(
                f"seed {failure[0]} failed rc={failure[1]}; panel halted; no automatic rerun"
            )
        if pending or active:
            time.sleep(0.2)
    finals = [result_root / f"seed_{seed}" / "seed_result.json" for seed in SEEDS]
    partials = list(result_root.glob("_partial_seed_*"))
    if len(completed) != len(SEEDS) or partials or not all(path.is_file() for path in finals):
        raise RuntimeError("panel completeness failed")
    steps = sum(int(json.loads(path.read_text())["world_steps"]) for path in finals)
    if steps != MAXIMUM_TOTAL_WORLD_STEPS:
        raise RuntimeError("diagnostic exact world-step budget drift")
    execution = {
        "schema": EXECUTION_SCHEMA,
        "target_sha256": info["target_sha256"],
        "requested_max_workers": max_workers,
        "resolved_max_workers": workers,
        "completed_source_count": len(completed),
        "expected_source_count": len(SEEDS),
        "partial_source_count": 0,
        "world_steps_observed": steps,
        "world_step_budget": MAXIMUM_TOTAL_WORLD_STEPS,
        "scientific_assessment_performed": False,
        "automatic_resume_rerun_overwrite": False,
    }
    (result_root / "execution.json").write_text(
        json.dumps(execution, ensure_ascii=False, indent=2) + "\n"
    )
    return execution


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    seed_parser = sub.add_parser("run-seed")
    seed_parser.add_argument("--target", type=Path, required=True)
    seed_parser.add_argument("--result-root", type=Path, required=True)
    seed_parser.add_argument("--seed", type=int, required=True)
    panel = sub.add_parser("run-panel")
    panel.add_argument("--target", type=Path, required=True)
    panel.add_argument("--result-root", type=Path, default=RESULT_ROOT)
    panel.add_argument("--log-dir", type=Path, default=LOG_ROOT)
    panel.add_argument("--max-workers", type=int, required=True, choices=(0, 16))
    args = ap.parse_args()
    if args.cmd == "run-seed":
        result = run_seed(
            target=args.target.resolve(), result_root=args.result_root.resolve(), seed=args.seed
        )
        print(json.dumps({"seed": args.seed, "record_sha256": result["record_sha256"]}))
    else:
        print(
            json.dumps(
                launch_panel(
                    target=args.target.resolve(),
                    result_root=args.result_root.resolve(),
                    log_dir=args.log_dir.resolve(),
                    max_workers=args.max_workers,
                )
            )
        )


if __name__ == "__main__":
    main()
