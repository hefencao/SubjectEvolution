"""SG-25 controlled rare-focal reproduction-sign fitness component.

This study deliberately keeps the already-qualified acquisition-positive
controlled-value middleware as a diagnostic background.  Only the reproduction
readout sign of a bounded minority founder set is changed.  The world never
receives a designer scalar reward or a correct Action label.
"""
from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import multiprocessing as mp

import numpy as np

from ..policy import Action
from ..runtime.sim import Simulation
from .subject_vm_context_conditioned_joint_opportunity_sg18 import (
    ACQ_EDGE,
    REP_EDGE,
    ACQ_READOUT_NODE,
    REP_READOUT_NODE,
    _apply_opportunities,
)
from .subject_vm_de_novo_static_value_selection_g3 import _alive_rows, _row_by_entity_id
from .subject_vm_denovo_context_joint_value_formation_sg19 import (
    EPS,
    Parameters,
    _configure_graph,
    _configured,
)

SCHEMA = "se-subject-vm-rare-reproduction-sign-invasion-sg25-study-v1"
ARM_SCHEMA = "se-subject-vm-rare-reproduction-sign-invasion-sg25-arm-v1"
DEVELOPMENT_SCHEMA = "se-subject-vm-rare-reproduction-sign-invasion-sg25-development-v1"
TARGET_SCHEMA = "se-subject-vm-rare-reproduction-sign-invasion-sg25-target-v1"
FORMAL_REPORT_SCHEMA = "se-subject-vm-rare-reproduction-sign-invasion-sg25-formal-report-v1"
FORMAL_ASSESSMENT_SCHEMA = "se-subject-vm-rare-reproduction-sign-invasion-sg25-formal-assessment-v1"
DEVELOPMENT_SEEDS = (33101, 33102)
ARMS = ("positive-focal", "negative-focal", "neutral-sham")
FOCAL_COUNT = 8
FOCAL_ASSIGNMENT_XOR = 0x53473235


def _mean(values: list[float]) -> float:
    return float(np.mean(np.asarray(values, dtype=np.float64))) if values else 0.0


def _safe_log_ratio(numerator: int, denominator: int) -> float:
    return float(np.log((float(numerator) + 0.5) / (float(denominator) + 0.5)))


def _focal_entities(entity_ids: np.ndarray, seed: int) -> set[int]:
    ids = np.asarray(entity_ids, dtype=np.uint64).copy()
    rng = np.random.default_rng(np.uint64(seed) ^ np.uint64(FOCAL_ASSIGNMENT_XOR))
    rng.shuffle(ids)
    return {int(v) for v in ids[:FOCAL_COUNT].tolist()}


def _sign_for_arm(arm: str) -> float:
    if arm == "positive-focal":
        return 1.0
    if arm == "negative-focal":
        return -1.0
    if arm == "neutral-sham":
        return 0.0
    raise ValueError(f"unknown SG-25 arm {arm!r}")


def _role_means(storage: Any, sim: Simulation, role_by_entity: dict[int, str], edge: int) -> dict[str, float]:
    rows = _alive_rows(sim)
    buckets: dict[str, list[float]] = {"focal": [], "resident": []}
    for row in rows.tolist():
        role = role_by_entity.get(int(sim.entities.entity_id[row]))
        if role in buckets:
            buckets[role].append(float(storage.edge_learned_forward_gate_delta[row, edge]))
    return {role: _mean(vals) for role, vals in buckets.items()}


def _run_arm(*, seed: int, p: Parameters, arm: str) -> dict[str, Any]:
    if arm not in ARMS:
        raise ValueError(f"unknown SG-25 arm {arm!r}")
    p.validate()
    cfg = _configured(seed, p, evolve_readout=False)
    sim = Simulation(cfg, Path("/tmp") / f"sg25-{seed}-{arm}", backend="cpu")
    sim.freeze_genotype = True
    initial = _alive_rows(sim)
    sim.entities.genotype[initial] = np.float32(0.0)
    sim.entities.energy[initial] = np.float32(p.initial_energy)
    sim.entities.integrity[initial] = np.float32(1.0)
    sim.entities.fertility[initial] = np.float32(0.0)
    sim.entities.x[initial] = np.float32(0.5)
    sim.entities.y[initial] = np.float32(0.5)
    _configure_graph(sim, initial, p, controlled_value=True)
    storage = sim.subject_vm.storage
    assert storage is not None

    founder_ids = np.asarray(sim.entities.entity_id[initial], dtype=np.uint64)
    focal_ids = _focal_entities(founder_ids, seed)
    role_by_entity = {
        int(eid): ("focal" if int(eid) in focal_ids else "resident")
        for eid in founder_ids.tolist()
    }
    focal_sign = _sign_for_arm(arm)
    for row in initial.tolist():
        eid = int(sim.entities.entity_id[row])
        storage.node_modulation_gate[row, REP_READOUT_NODE] = np.float32(focal_sign if eid in focal_ids else 0.0)
    storage.validate_internal()

    schedule_exact = True
    off_acquisition_attempts = 0
    off_reproduction_attempts = 0
    births = {"focal": 0, "resident": 0}
    attempts = {
        "acquisition": {"focal": 0, "resident": 0},
        "reproduction": {"focal": 0, "resident": 0},
    }
    successes = {
        "acquisition": {"focal": 0, "resident": 0},
        "reproduction": {"focal": 0, "resident": 0},
    }
    observed: dict[str, dict[str, list[float]]] = {
        "acquisition": {"focal": [], "resident": []},
        "reproduction": {"focal": [], "resident": []},
    }
    gate_inheritance_mismatch = 0
    acquisition_gate_mismatch = 0
    reproduction_gate_mismatch = 0

    for tick in range(p.horizon_ticks):
        sim.tick = int(tick)
        acq_open, rep_open, exact = _apply_opportunities(sim, p, tick)
        schedule_exact &= bool(exact)
        before_role = dict(role_by_entity)
        sim.step()

        intents, resolutions = sim.last_intents, sim.last_resolutions
        if intents is not None and resolutions is not None:
            actor_ids = np.asarray(intents.carrier_id, dtype=np.uint64)
            actions = np.asarray(intents.action, dtype=np.int16)
            ok = np.asarray(resolutions.success, dtype=bool)
            for eid, action, success in zip(actor_ids.tolist(), actions.tolist(), ok.tolist(), strict=True):
                role = before_role.get(int(eid), role_by_entity.get(int(eid)))
                if role not in ("focal", "resident"):
                    continue
                if int(action) == int(Action.HARVEST):
                    attempts["acquisition"][role] += 1
                    successes["acquisition"][role] += int(bool(success))
                    if not acq_open:
                        off_acquisition_attempts += 1
                elif int(action) == int(Action.REPRODUCE):
                    attempts["reproduction"][role] += 1
                    successes["reproduction"][role] += int(bool(success))
                    if not rep_open:
                        off_reproduction_attempts += 1

        row_by_id = _row_by_entity_id(sim)
        plan = sim.last_birth_allocation
        for parent_id, child_id in zip(
            np.asarray(plan.requests.parent_entity_ids, dtype=np.uint64).tolist(),
            np.asarray(plan.offspring_entity_ids, dtype=np.uint64).tolist(),
            strict=True,
        ):
            role = before_role.get(int(parent_id), role_by_entity.get(int(parent_id)))
            child_row = row_by_id.get(int(child_id))
            if role not in ("focal", "resident") or child_row is None:
                continue
            role_by_entity[int(child_id)] = role
            births[role] += 1
            expected_rep = focal_sign if role == "focal" else 0.0
            actual_rep = float(storage.node_modulation_gate[child_row, REP_READOUT_NODE])
            actual_acq = float(storage.node_modulation_gate[child_row, ACQ_READOUT_NODE])
            if not np.isclose(actual_rep, expected_rep, atol=EPS):
                gate_inheritance_mismatch += 1
            if not np.isclose(actual_acq, p.controlled_readout_gate, atol=EPS):
                acquisition_gate_mismatch += 1
            if not np.isclose(actual_rep, expected_rep, atol=EPS):
                reproduction_gate_mismatch += 1

        means_a = _role_means(storage, sim, role_by_entity, ACQ_EDGE)
        means_r = _role_means(storage, sim, role_by_entity, REP_EDGE)
        for role in ("focal", "resident"):
            observed["acquisition"][role].append(means_a[role])
            observed["reproduction"][role].append(means_r[role])

    alive = _alive_rows(sim)
    final_alive = {"focal": 0, "resident": 0}
    final_energy = {"focal": [], "resident": []}
    for row in alive.tolist():
        role = role_by_entity.get(int(sim.entities.entity_id[row]))
        if role in final_alive:
            final_alive[role] += 1
            final_energy[role].append(float(sim.entities.energy[row]))
    final_acq = _role_means(storage, sim, role_by_entity, ACQ_EDGE)
    final_rep = _role_means(storage, sim, role_by_entity, REP_EDGE)

    return {
        "schema": ARM_SCHEMA,
        "study_schema": SCHEMA,
        "seed": int(seed),
        "arm": arm,
        "parameters": asdict(p),
        "founders": {"focal": FOCAL_COUNT, "resident": int(p.founders - FOCAL_COUNT)},
        "focal_founder_entity_ids": sorted(focal_ids),
        "focal_reproduction_sign": float(focal_sign),
        "schedule_exact": bool(schedule_exact),
        "off_acquisition_attempts": int(off_acquisition_attempts),
        "off_reproduction_attempts": int(off_reproduction_attempts),
        "gate_inheritance_mismatch": int(gate_inheritance_mismatch),
        "acquisition_gate_mismatch": int(acquisition_gate_mismatch),
        "reproduction_gate_mismatch": int(reproduction_gate_mismatch),
        "births": births,
        "attempts": attempts,
        "successes": successes,
        "final_alive": final_alive,
        "final_energy_mean": {k: _mean(v) for k, v in final_energy.items()},
        "observed_edge_delta_mean": {
            edge: {role: _mean(values) for role, values in role_values.items()}
            for edge, role_values in observed.items()
        },
        "final_edge_delta_mean": {
            "acquisition": final_acq,
            "reproduction": final_rep,
        },
        "final_log_focal_resident_expansion": _safe_log_ratio(final_alive["focal"], final_alive["resident"]),
        "birth_log_focal_resident_expansion": _safe_log_ratio(births["focal"] + FOCAL_COUNT, births["resident"] + (p.founders - FOCAL_COUNT)),
        "reproduction_attempt_log_focal_resident_expansion": _safe_log_ratio(attempts["reproduction"]["focal"] + FOCAL_COUNT, attempts["reproduction"]["resident"] + (p.founders - FOCAL_COUNT)),
        "shared_runtime_changed": False,
    }


def _structural_health(arm: dict[str, Any]) -> bool:
    return bool(
        arm["schedule_exact"]
        and int(arm["off_acquisition_attempts"]) == 0
        and int(arm["off_reproduction_attempts"]) == 0
        and int(arm["gate_inheritance_mismatch"]) == 0
        and int(arm["acquisition_gate_mismatch"]) == 0
        and int(arm["reproduction_gate_mismatch"]) == 0
        and arm["founders"] == {"focal": 8, "resident": 40}
    )


def assess_source(*, seed: int, arms: dict[str, dict[str, Any]]) -> dict[str, Any]:
    if set(arms) != set(ARMS):
        raise ValueError("SG-25 source requires all three arms")
    pos, neg, sham = (arms[name] for name in ARMS)
    for name, payload in arms.items():
        if payload.get("schema") != ARM_SCHEMA or int(payload.get("seed", -1)) != int(seed) or payload.get("arm") != name:
            raise ValueError("SG-25 arm identity mismatch")
    structural = all(_structural_health(a) for a in arms.values())
    pos_gap = float(pos["final_edge_delta_mean"]["reproduction"]["focal"] - pos["final_edge_delta_mean"]["reproduction"]["resident"])
    neg_gap = float(neg["final_edge_delta_mean"]["reproduction"]["focal"] - neg["final_edge_delta_mean"]["reproduction"]["resident"])
    pathway = bool(pos_gap > EPS and neg_gap < -EPS)
    p_effect = float(pos["final_log_focal_resident_expansion"] - sham["final_log_focal_resident_expansion"])
    n_effect = float(neg["final_log_focal_resident_expansion"] - sham["final_log_focal_resident_expansion"])
    return {
        "seed": int(seed),
        "structural_health": structural,
        "pathway_health": pathway,
        "positive_reproduction_edge_role_gap": pos_gap,
        "negative_reproduction_edge_role_gap": neg_gap,
        "positive_invasion_effect": p_effect,
        "negative_invasion_effect": n_effect,
        "positive_minus_negative_effect": float(p_effect - n_effect),
        "neutral_sham_final_log_ratio": float(sham["final_log_focal_resident_expansion"]),
    }


def _arm_worker(job: tuple[int, str]) -> tuple[int, str, dict[str, Any]]:
    seed, arm = int(job[0]), str(job[1])
    p = Parameters(seeds=(seed,))
    return seed, arm, _run_arm(seed=seed, p=p, arm=arm)


def run_arm_panel(*, seeds: tuple[int, ...], arm_dir: str | Path, max_workers: int, execution_output: str | Path | None = None) -> dict[str, Any]:
    root = Path(arm_dir); root.mkdir(parents=True, exist_ok=True)
    jobs: list[tuple[int, str]] = []; completed: list[str] = []
    for seed in seeds:
        for arm in ARMS:
            path = root / f"seed_{seed}__{arm}.json"
            if path.is_file():
                try:
                    d = json.loads(path.read_text(encoding="utf-8"))
                    if d.get("schema") == ARM_SCHEMA and int(d.get("seed", -1)) == seed and d.get("arm") == arm:
                        completed.append(f"{seed}:{arm}"); continue
                except (OSError, ValueError, json.JSONDecodeError):
                    pass
            jobs.append((seed, arm))
    if jobs:
        workers = min(max(1, int(max_workers)), len(jobs))
        with ProcessPoolExecutor(max_workers=workers, mp_context=mp.get_context("spawn")) as pool:
            futures = {pool.submit(_arm_worker, job): job for job in jobs}
            for fut in as_completed(futures):
                seed, arm, payload = fut.result()
                path = root / f"seed_{seed}__{arm}.json"
                tmp = path.with_suffix(".json.tmp")
                tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
                tmp.replace(path)
                completed.append(f"{seed}:{arm}")
    out = {"schema": SCHEMA, "seeds": list(map(int, seeds)), "arms": list(ARMS), "completed": sorted(completed), "pending": [], "max_workers": int(max_workers)}
    if execution_output is not None:
        Path(execution_output).parent.mkdir(parents=True, exist_ok=True)
        Path(execution_output).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def _load_source(root: Path, seed: int) -> dict[str, dict[str, Any]]:
    return {arm: json.loads((root / f"seed_{seed}__{arm}.json").read_text(encoding="utf-8")) for arm in ARMS}


def assemble_development(*, arm_dir: str | Path, output: str | Path) -> dict[str, Any]:
    root = Path(arm_dir)
    rows = [assess_source(seed=seed, arms=_load_source(root, seed)) for seed in DEVELOPMENT_SEEDS]
    out = {
        "schema": DEVELOPMENT_SCHEMA,
        "formal_evidence": False,
        "seeds": list(DEVELOPMENT_SEEDS),
        "sources": rows,
        "structural_health_count": sum(int(r["structural_health"]) for r in rows),
        "pathway_health_count": sum(int(r["pathway_health"]) for r in rows),
        "positive_invasion_effects": [r["positive_invasion_effect"] for r in rows],
        "negative_invasion_effects": [r["negative_invasion_effect"] for r in rows],
        "positive_minus_negative_effects": [r["positive_minus_negative_effect"] for r in rows],
        "mean_positive_invasion_effect": _mean([r["positive_invasion_effect"] for r in rows]),
        "mean_negative_invasion_effect": _mean([r["negative_invasion_effect"] for r in rows]),
        "mean_positive_minus_negative_effect": _mean([r["positive_minus_negative_effect"] for r in rows]),
        "qualification_boundary": "development only; no formal threshold may be tuned from these values",
    }
    Path(output).parent.mkdir(parents=True, exist_ok=True); Path(output).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def assemble_formal(*, target: dict[str, Any], arm_dir: str | Path, report_output: str | Path, assessment_output: str | Path) -> dict[str, Any]:
    if target.get("schema") != TARGET_SCHEMA:
        raise ValueError("SG-25 target schema mismatch")
    root = Path(arm_dir); seeds = tuple(int(v) for v in target["formal_seeds"])
    rows = [assess_source(seed=seed, arms=_load_source(root, seed)) for seed in seeds]
    q = target["qualification"]
    pos = [float(r["positive_invasion_effect"]) for r in rows]
    neg = [float(r["negative_invasion_effect"]) for r in rows]
    pvn = [float(r["positive_minus_negative_effect"]) for r in rows]
    directional = int(q["minimum_directional_sources"]); mean_gate = float(q["minimum_mean_log_effect"])
    positive_candidate = bool(sum(v > 0 for v in pos) >= directional and _mean(pos) >= mean_gate and sum(v > 0 for v in pvn) >= directional and _mean(pvn) >= mean_gate)
    negative_vs_positive = [-v for v in pvn]
    negative_candidate = bool(sum(v > 0 for v in neg) >= directional and _mean(neg) >= mean_gate and sum(v > 0 for v in negative_vs_positive) >= directional and _mean(negative_vs_positive) >= mean_gate)
    neutral_candidate = bool(sum(v < 0 for v in pos) >= directional and _mean(pos) <= -mean_gate and sum(v < 0 for v in neg) >= directional and _mean(neg) <= -mean_gate)
    structural_count = sum(int(r["structural_health"]) for r in rows); pathway_count = sum(int(r["pathway_health"]) for r in rows)
    candidates = {"positive": positive_candidate, "negative": negative_candidate, "neutral": neutral_candidate}
    winners = [k for k, v in candidates.items() if v]
    qualified = bool(structural_count >= int(q["required_structural_sources"]) and pathway_count >= int(q["required_pathway_health_sources"]) and len(winners) == 1)
    report = {"schema": FORMAL_REPORT_SCHEMA, "target": target, "records": rows}
    assessment = {
        "schema": FORMAL_ASSESSMENT_SCHEMA,
        "formal": True,
        "source_count": len(rows),
        "structural_health_count": structural_count,
        "pathway_health_count": pathway_count,
        "positive_invasion_effects": pos,
        "negative_invasion_effects": neg,
        "positive_minus_negative_effects": pvn,
        "positive_directional_count": sum(v > 0 for v in pos),
        "positive_negative_count": sum(v < 0 for v in pos),
        "negative_directional_count": sum(v > 0 for v in neg),
        "negative_negative_count": sum(v < 0 for v in neg),
        "positive_minus_negative_directional_count": sum(v > 0 for v in pvn),
        "mean_positive_invasion_effect": _mean(pos),
        "mean_negative_invasion_effect": _mean(neg),
        "mean_positive_minus_negative_effect": _mean(pvn),
        "winner_candidates": candidates,
        "stable_winner_sign": winners[0] if qualified else None,
        "qualified": qualified,
        "status": "QUALIFIED-STABLE-CONTROLLED-RARE-REPRODUCTION-SIGN-FITNESS-LANDSCAPE" if qualified else "NOT-QUALIFIED-STABLE-CONTROLLED-RARE-REPRODUCTION-SIGN-FITNESS-LANDSCAPE",
        "interpretation_boundary": "A controlled sign winner, if qualified, is only a bounded component result; it is not de-novo value-system formation. Failure must not be rescued by retuning focal fraction, gates, seeds, newborn endowment, or qualification thresholds.",
    }
    Path(report_output).parent.mkdir(parents=True, exist_ok=True); Path(report_output).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    Path(assessment_output).parent.mkdir(parents=True, exist_ok=True); Path(assessment_output).write_text(json.dumps(assessment, ensure_ascii=False, indent=2), encoding="utf-8")
    return assessment


def main() -> None:
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run-panel"); p.add_argument("--seeds", nargs="+", type=int, required=True); p.add_argument("--arm-dir", required=True); p.add_argument("--max-workers", type=int, required=True); p.add_argument("--execution-output")
    p = sub.add_parser("assemble-development"); p.add_argument("--arm-dir", required=True); p.add_argument("--output", required=True)
    p = sub.add_parser("assemble-formal"); p.add_argument("--target", required=True); p.add_argument("--arm-dir", required=True); p.add_argument("--report-output", required=True); p.add_argument("--assessment-output", required=True)
    a = ap.parse_args()
    if a.cmd == "run-panel": print(json.dumps(run_arm_panel(seeds=tuple(a.seeds), arm_dir=a.arm_dir, max_workers=a.max_workers, execution_output=a.execution_output), ensure_ascii=False, indent=2))
    elif a.cmd == "assemble-development": print(json.dumps(assemble_development(arm_dir=a.arm_dir, output=a.output), ensure_ascii=False, indent=2))
    else:
        target = json.loads(Path(a.target).read_text(encoding="utf-8")); print(json.dumps(assemble_formal(target=target, arm_dir=a.arm_dir, report_output=a.report_output, assessment_output=a.assessment_output), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
