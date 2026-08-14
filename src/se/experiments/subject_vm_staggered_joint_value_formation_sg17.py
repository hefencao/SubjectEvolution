"""SG-17 staggered acquisition/reproduction joint value-system formation.

SG-16 qualified a short, outcome-blind reproduction opportunity.  SG-17 keeps
that exact reproduction season and gives acquisition the same kind of bounded
opportunity: resource0 appears only in a non-overlapping tick window and is
cleared otherwise.  The average material budget remains SG-15/16-equivalent;
only its temporal availability changes.

A fixed graph-owned joint value middleware is diagnostic only.  De-novo arms
start all three readout gates at zero and can obtain non-zero readout ownership
only through ordinary topology birth mutation + lifecycle selection.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any
import argparse
import hashlib
import json

import numpy as np

from ..cfg import load_config, validate_config
from ..policy import Action
from ..runtime.sim import Simulation
from .subject_vm_de_novo_static_value_selection_g3 import _alive_rows, _row_by_entity_id
from .subject_vm_multiopportunity_value_system_sg15 import (
    BASE_CONFIG,
    ACQUISITION_NODE,
    REPRODUCTION_NODE,
    DISTRACTOR_NODE,
    HARVEST_NODE,
    REPRODUCE_NODE,
    EPS,
    _configured_world,
    _configure_graph,
    _gate_vector,
    _distribution,
    _axis_distribution,
    _joint_distribution,
)

SCHEMA = "se-subject-vm-staggered-joint-value-formation-sg17-study-v1"
ARM_SCHEMA = "se-subject-vm-staggered-joint-value-formation-sg17-arm-v1"
SOURCE_SCHEMA = "se-subject-vm-staggered-joint-value-formation-sg17-source-v1"
REPORT_SCHEMA = "se-subject-vm-staggered-joint-value-formation-sg17-formal-report-v1"
ASSESSMENT_SCHEMA = "se-subject-vm-staggered-joint-value-formation-sg17-assessment-v1"
TARGET_SCHEMA = "se-subject-vm-staggered-joint-value-formation-sg17-target-v1"
ARMS = (
    "controlled-joint-intact",
    "controlled-joint-write-cut",
    "de-novo-intact",
    "de-novo-write-cut",
)
DEVELOPMENT_SEEDS = (28001, 28002)


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    founders: int = 48
    max_entities: int = 384
    horizon_ticks: int = 300
    grid_x: int = 2
    grid_y: int = 2
    # Preserve SG-15/16 total resource0 supply over every 4-tick opportunity cycle.
    energy_budget_per_tick: float = 5.6
    fertility_budget_per_tick: float = 2.8
    acquisition_period_ticks: int = 4
    acquisition_offset_ticks: int = 2
    acquisition_duration_ticks: int = 1
    acquisition_window_resource_budget: float = 22.4
    baseline_harvest_rate: float = 0.3
    acquisition_window_harvest_rate: float = 1.2
    reproduction_period_ticks: int = 4
    reproduction_offset_ticks: int = 0
    reproduction_duration_ticks: int = 1
    season_fertility: float = 0.5
    off_season_fertility: float = 0.0
    maintenance_cost: float = 0.04
    initial_energy: float = 3.2
    max_energy: float = 5.0
    initial_fertility: float = 0.0
    reproduction_threshold: float = 2.8
    reproduction_cost: float = 1.4
    feedback_signal_gate: float = 8.0
    controlled_readout_gate: float = 1.0
    mutation_gate_std: float = 12.0
    mutation_gate_min: float = -12.0
    mutation_gate_max: float = 12.0

    def validate(self) -> None:
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("SG-17 seeds must be nonempty and unique")
        if (self.founders, self.max_entities, self.horizon_ticks) != (48, 384, 300):
            raise ValueError("SG-17 population/horizon contract changed")
        if (self.grid_x, self.grid_y) != (2, 2):
            raise ValueError("SG-17 grid changed")
        if (self.energy_budget_per_tick, self.fertility_budget_per_tick) != (5.6, 2.8):
            raise ValueError("SG-17 inherited material-budget contract changed")
        if (self.acquisition_period_ticks, self.acquisition_offset_ticks, self.acquisition_duration_ticks) != (4, 2, 1):
            raise ValueError("SG-17 acquisition opportunity schedule changed")
        if self.acquisition_window_resource_budget != self.energy_budget_per_tick * self.acquisition_period_ticks:
            raise ValueError("SG-17 acquisition pulse must conserve prior average resource budget")
        if self.baseline_harvest_rate != 0.3 or self.acquisition_window_harvest_rate != self.baseline_harvest_rate * self.acquisition_period_ticks:
            raise ValueError("SG-17 acquisition pulse must conserve compressed per-cycle harvest throughput")
        if (self.reproduction_period_ticks, self.reproduction_offset_ticks, self.reproduction_duration_ticks) != (4, 0, 1):
            raise ValueError("SG-17 reproduction opportunity schedule changed")
        if (self.season_fertility, self.off_season_fertility) != (0.5, 0.0):
            raise ValueError("SG-17 fertility opportunity contract changed")
        if (self.maintenance_cost, self.initial_energy, self.max_energy, self.initial_fertility) != (0.04, 3.2, 5.0, 0.0):
            raise ValueError("SG-17 lifecycle state changed")
        if (self.reproduction_threshold, self.reproduction_cost) != (2.8, 1.4):
            raise ValueError("SG-17 reproduction contract changed")
        if (self.feedback_signal_gate, self.controlled_readout_gate) != (8.0, 1.0):
            raise ValueError("SG-17 middleware contract changed")
        if (self.mutation_gate_std, self.mutation_gate_min, self.mutation_gate_max) != (12.0, -12.0, 12.0):
            raise ValueError("SG-17 topology mutation contract changed")
        if self.acquisition_offset_ticks == self.reproduction_offset_ticks:
            raise ValueError("SG-17 opportunities must be non-overlapping")


def _window_open(tick: int, *, period: int, offset: int, duration: int) -> bool:
    return (int(tick) - int(offset)) % int(period) < int(duration)


def _acquisition_open(tick: int, p: Parameters) -> bool:
    return _window_open(tick, period=p.acquisition_period_ticks, offset=p.acquisition_offset_ticks, duration=p.acquisition_duration_ticks)


def _reproduction_open(tick: int, p: Parameters) -> bool:
    return _window_open(tick, period=p.reproduction_period_ticks, offset=p.reproduction_offset_ticks, duration=p.reproduction_duration_ticks)


def _apply_opportunities(sim: Simulation, p: Parameters, tick: int) -> tuple[bool, bool, bool]:
    acquisition = _acquisition_open(tick, p)
    reproduction = _reproduction_open(tick, p)
    sim.environment.resources.fill(np.float32(0.0))
    if acquisition:
        cells = p.grid_x * p.grid_y
        sim.environment.resources[0, :, :] = np.float32(p.acquisition_window_resource_budget / cells)
    alive = _alive_rows(sim)
    sim.entities.fertility[alive] = np.float32(p.season_fertility if reproduction else p.off_season_fertility)
    totals = sim.environment.resources.sum(axis=(1, 2), dtype=np.float64)
    expected = p.acquisition_window_resource_budget if acquisition else 0.0
    exact = bool(np.isclose(totals[0], expected, atol=1e-6) and np.allclose(totals[1:], 0.0, atol=1e-12))
    return acquisition, reproduction, exact


def _arm_flags(arm: str) -> tuple[bool, bool, bool]:
    if arm not in ARMS:
        raise ValueError(f"unknown SG-17 arm {arm!r}")
    controlled = arm.startswith("controlled-")
    write_cut = arm.endswith("write-cut")
    return controlled, (not controlled), write_cut


def _run_arm(*, seed: int, p: Parameters, arm: str) -> dict[str, Any]:
    controlled, evolve_readout, write_cut = _arm_flags(arm)
    base = load_config(BASE_CONFIG)
    cfg = _configured_world(base, seed=seed, p=p, evolve_readout=evolve_readout)
    cfg = replace(cfg, entities=replace(cfg.entities, harvest_rate=p.acquisition_window_harvest_rate))
    validate_config(cfg)
    sim = Simulation(cfg, Path("/tmp") / f"sg17-{seed}-{arm}", backend="cpu")
    sim.freeze_genotype = True
    initial = _alive_rows(sim)
    sim.entities.genotype[initial] = np.float32(0.0)
    sim.entities.energy[initial] = np.float32(p.initial_energy)
    sim.entities.integrity[initial] = np.float32(1.0)
    sim.entities.fertility[initial] = np.float32(p.off_season_fertility)
    sim.entities.x[initial] = np.float32(0.5)
    sim.entities.y[initial] = np.float32(0.5)
    _configure_graph(sim, initial, p, controlled_value=controlled)
    storage = sim.subject_vm.storage
    assert storage is not None

    founder_vectors = [_gate_vector(storage, int(row)) for row in initial.tolist()]
    neutral_parent_supply: dict[str, list[float]] = {"acquisition": [], "reproduction": [], "distractor": []}
    zero_locus_supply: dict[str, list[float]] = {"acquisition": [], "reproduction": [], "distractor": []}
    mutation_site_counts = {"acquisition": 0, "reproduction": 0, "distractor": 0, "other": 0}
    action_hasher = hashlib.sha256()
    resource_schedule_exact = True
    acquisition_ticks = reproduction_ticks = 0
    acquisition_harvest_attempts = acquisition_harvest_successes = 0
    off_acquisition_harvest_attempts = 0
    season_reproduce_attempts = season_reproduce_successes = 0
    off_season_reproduce_attempts = 0
    distractor_observations = distractor_nonzero_observations = 0

    for tick in range(p.horizon_ticks):
        sim.tick = int(tick)
        acq_open, rep_open, exact = _apply_opportunities(sim, p, tick)
        resource_schedule_exact &= exact
        acquisition_ticks += int(acq_open)
        reproduction_ticks += int(rep_open)
        before = {
            int(sim.entities.entity_id[row]): _gate_vector(storage, int(row))
            for row in _alive_rows(sim).tolist()
        }
        sim.step()

        intents = sim.last_intents
        resolutions = sim.last_resolutions
        if intents is not None and resolutions is not None:
            actors = np.asarray(intents.carrier_index, dtype=np.int32)
            actions = np.asarray(intents.action, dtype=np.int16)
            actor_ids = np.asarray(sim.entities.entity_id[actors], dtype=np.uint64)
            action_hasher.update(actor_ids.tobytes()); action_hasher.update(actions.tobytes())
            success = np.asarray(resolutions.success, dtype=bool)
            harv = actions == int(Action.HARVEST)
            rep = actions == int(Action.REPRODUCE)
            if acq_open:
                acquisition_harvest_attempts += int(np.count_nonzero(harv))
                acquisition_harvest_successes += int(np.count_nonzero(harv & success))
            else:
                off_acquisition_harvest_attempts += int(np.count_nonzero(harv))
            if rep_open:
                season_reproduce_attempts += int(np.count_nonzero(rep))
                season_reproduce_successes += int(np.count_nonzero(rep & success))
            else:
                off_season_reproduce_attempts += int(np.count_nonzero(rep))

        alive_now = _alive_rows(sim)
        if alive_now.size:
            distractor_observations += int(alive_now.size)
            vals = np.asarray(storage.feedback_fact[alive_now, 7], dtype=np.float32)
            distractor_nonzero_observations += int(np.count_nonzero(np.abs(vals) > EPS))

        row_by_id = _row_by_entity_id(sim)
        plan = sim.last_birth_allocation
        for parent_id, child_id in zip(
            np.asarray(plan.requests.parent_entity_ids, dtype=np.uint64).tolist(),
            np.asarray(plan.offspring_entity_ids, dtype=np.uint64).tolist(),
            strict=True,
        ):
            parent_vector = before[int(parent_id)]
            row = row_by_id.get(int(child_id))
            if row is None:
                raise RuntimeError("SG-17 newborn missing after ordinary birth commit")
            child_vector = _gate_vector(storage, row)
            diffs = np.asarray(child_vector, dtype=np.float64) - np.asarray(parent_vector, dtype=np.float64)
            changed = np.flatnonzero(np.abs(diffs) > EPS)
            if changed.size == 1:
                idx = int(changed[0]); key = ("acquisition", "reproduction", "distractor")[idx]
                mutation_site_counts[key] += 1
                if abs(parent_vector[idx]) <= EPS:
                    zero_locus_supply[key].append(float(child_vector[idx]))
                if all(abs(v) <= EPS for v in parent_vector):
                    neutral_parent_supply[key].append(float(child_vector[idx]))
            elif changed.size:
                mutation_site_counts["other"] += 1

        if write_cut:
            alive_now = _alive_rows(sim)
            storage.node_learned_bias_delta[alive_now] = np.float32(0.0)
            storage.edge_learned_forward_gate_delta[alive_now] = np.float32(0.0)

    alive = _alive_rows(sim)
    vectors = [_gate_vector(storage, int(row)) for row in alive.tolist()]
    harvest_learned = storage.node_learned_bias_delta[alive, HARVEST_NODE].astype(np.float64)
    reproduce_learned = storage.node_learned_bias_delta[alive, REPRODUCE_NODE].astype(np.float64)
    arr = np.asarray(vectors, dtype=np.float64) if vectors else np.empty((0, 3), dtype=np.float64)
    joint_positive = (arr[:, 0] > EPS) & (arr[:, 1] > EPS) if arr.size else np.zeros(0, dtype=bool)
    return {
        "schema": ARM_SCHEMA,
        "seed": int(seed), "arm": arm,
        "controlled_value": bool(controlled), "evolve_readout": bool(evolve_readout), "write_cut": bool(write_cut),
        "founder_gate_vectors": founder_vectors[:4],
        "resource_schedule_exact_every_tick": bool(resource_schedule_exact),
        "acquisition_ticks": int(acquisition_ticks), "reproduction_ticks": int(reproduction_ticks),
        "final_alive": int(alive.size), "total_births": int(sim.total_births), "total_deaths": int(sim.total_deaths),
        "acquisition_harvest_attempts": int(acquisition_harvest_attempts),
        "acquisition_harvest_successes": int(acquisition_harvest_successes),
        "off_acquisition_harvest_attempts": int(off_acquisition_harvest_attempts),
        "season_reproduce_attempts": int(season_reproduce_attempts),
        "season_reproduce_successes": int(season_reproduce_successes),
        "off_season_reproduce_attempts": int(off_season_reproduce_attempts),
        "neutral_parent_mutation_supply": {k: _distribution(v) for k, v in neutral_parent_supply.items()},
        "zero_locus_mutation_supply": {k: _distribution(v) for k, v in zero_locus_supply.items()},
        "mutation_site_counts": mutation_site_counts,
        "final_acquisition_readout": _axis_distribution(vectors, 0),
        "final_reproduction_readout": _axis_distribution(vectors, 1),
        "final_distractor_readout": _axis_distribution(vectors, 2),
        "final_joint_readout": _joint_distribution(vectors),
        "final_mean_harvest_learned_bias": float(np.mean(harvest_learned)) if harvest_learned.size else 0.0,
        "final_mean_reproduce_learned_bias": float(np.mean(reproduce_learned)) if reproduce_learned.size else 0.0,
        "final_joint_positive_mean_harvest_learned_bias": float(np.mean(harvest_learned[joint_positive])) if np.any(joint_positive) else 0.0,
        "final_joint_positive_mean_reproduce_learned_bias": float(np.mean(reproduce_learned[joint_positive])) if np.any(joint_positive) else 0.0,
        "distractor_observations": int(distractor_observations),
        "distractor_nonzero_observations": int(distractor_nonzero_observations),
        "action_trajectory_fingerprint": action_hasher.hexdigest(),
    }


def assemble_source(*, seed: int, arm_dir: str | Path, output: str | Path | None = None) -> dict[str, Any]:
    root = Path(arm_dir); arms: dict[str, Any] = {}
    for arm in ARMS:
        path = root / f"seed_{seed}__{arm}.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        if payload.get("schema") != ARM_SCHEMA or int(payload.get("seed", -1)) != int(seed) or payload.get("arm") != arm:
            raise ValueError(f"SG-17 arm identity mismatch: {path}")
        arms[arm] = payload
    result = {"schema": SOURCE_SCHEMA, "seed": int(seed), "parameters": asdict(Parameters(seeds=(int(seed),))), "arms": arms}
    if output is not None:
        path = Path(output); path.parent.mkdir(parents=True, exist_ok=True); path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def assess_source(payload: dict[str, Any]) -> dict[str, Any]:
    intact = payload["arms"]["controlled-joint-intact"]
    cut = payload["arms"]["controlled-joint-write-cut"]
    harvest_ratio = float(intact["acquisition_harvest_successes"]) / max(1.0, float(cut["acquisition_harvest_successes"]))
    birth_ratio = float(intact["total_births"]) / max(1.0, float(cut["total_births"]))
    controlled_health = bool(
        intact["resource_schedule_exact_every_tick"] and cut["resource_schedule_exact_every_tick"]
        and int(intact["off_season_reproduce_attempts"]) == 0 and int(cut["off_season_reproduce_attempts"]) == 0
        and float(intact["final_mean_harvest_learned_bias"]) > 0.0
        and float(intact["final_mean_reproduce_learned_bias"]) > 0.0
        and abs(float(cut["final_mean_harvest_learned_bias"])) <= 1e-12
        and abs(float(cut["final_mean_reproduce_learned_bias"])) <= 1e-12
        and harvest_ratio >= 1.25 and birth_ratio >= 1.25
    )
    de_novo = payload["arms"]["de-novo-intact"]
    de_novo_cut = payload["arms"]["de-novo-write-cut"]
    supply_a = float(de_novo["zero_locus_mutation_supply"]["acquisition"]["positive_fraction_nonzero"])
    supply_r = float(de_novo["zero_locus_mutation_supply"]["reproduction"]["positive_fraction_nonzero"])
    final_a = float(de_novo["final_acquisition_readout"]["positive_fraction_nonzero"])
    final_r = float(de_novo["final_reproduction_readout"]["positive_fraction_nonzero"])
    joint = de_novo["final_joint_readout"]
    cut_joint = de_novo_cut["final_joint_readout"]
    return {
        "schema": ASSESSMENT_SCHEMA,
        "seed": int(payload["seed"]),
        "controlled_joint_health": controlled_health,
        "controlled_acquisition_success_ratio_intact_over_cut": harvest_ratio,
        "controlled_birth_ratio_intact_over_cut": birth_ratio,
        "controlled_harvest_learned_bias": float(intact["final_mean_harvest_learned_bias"]),
        "controlled_reproduce_learned_bias": float(intact["final_mean_reproduce_learned_bias"]),
        "acquisition_supply_positive_fraction": supply_a,
        "acquisition_final_positive_fraction": final_a,
        "acquisition_enrichment": final_a - supply_a,
        "reproduction_supply_positive_fraction": supply_r,
        "reproduction_final_positive_fraction": final_r,
        "reproduction_enrichment": final_r - supply_r,
        "joint_both_nonzero": int(joint["both_nonzero"]),
        "joint_positive": int(joint["joint_positive"]),
        "joint_positive_fraction_both_nonzero": float(joint["joint_positive_fraction_both_nonzero"]),
        "write_cut_joint_positive_fraction_both_nonzero": float(cut_joint["joint_positive_fraction_both_nonzero"]),
        "de_novo_distractor_nonzero_observations": int(de_novo["distractor_nonzero_observations"]),
        "claim_scope": "development diagnostic; formal qualification requires frozen target",
    }


def assemble_report(*, target: dict[str, Any], source_dir: str | Path, output: str | Path | None = None) -> dict[str, Any]:
    if target.get("schema") != TARGET_SCHEMA:
        raise ValueError("SG-17 target schema mismatch")
    seeds = tuple(int(v) for v in target["formal_seeds"]); root = Path(source_dir); records = []
    for seed in seeds:
        path = root / f"source_{seed}.json"; payload = json.loads(path.read_text(encoding="utf-8"))
        if payload.get("schema") != SOURCE_SCHEMA or int(payload.get("seed", -1)) != seed:
            raise ValueError(f"SG-17 source identity mismatch: {path}")
        records.append(payload)
    report = {"schema": REPORT_SCHEMA, "target_schema": TARGET_SCHEMA, "formal_seeds": list(seeds), "records": records}
    if output is not None:
        path = Path(output); path.parent.mkdir(parents=True, exist_ok=True); path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def assess_report(report: dict[str, Any], qualification: dict[str, Any]) -> dict[str, Any]:
    rows = []
    for source in report["records"]:
        d = assess_source(source)
        source_ok = bool(
            d["controlled_joint_health"]
            and d["acquisition_enrichment"] >= float(qualification["minimum_axis_enrichment"])
            and d["reproduction_enrichment"] >= float(qualification["minimum_axis_enrichment"])
            and d["joint_both_nonzero"] >= int(qualification["minimum_joint_both_nonzero"])
            and d["joint_positive_fraction_both_nonzero"] >= float(qualification["minimum_joint_positive_fraction"])
            and d["joint_positive_fraction_both_nonzero"] - d["write_cut_joint_positive_fraction_both_nonzero"] >= float(qualification["minimum_joint_learning_gap"])
            and d["de_novo_distractor_nonzero_observations"] == 0
        )
        rows.append({**d, "qualified": source_ok})
    count = sum(bool(row["qualified"]) for row in rows); required = int(qualification["required_qualified_sources"])
    return {
        "schema": ASSESSMENT_SCHEMA, "formal": True, "source_count": len(rows),
        "qualified_source_count": count, "required_qualified_sources": required,
        "qualified": bool(count >= required), "sources": rows,
        "status": "QUALIFIED-DE-NOVO-STAGGERED-MULTIOPPORTUNITY-JOINT-VALUE-FORMATION" if count >= required else "NOT-QUALIFIED",
        "controlled_value_middleware_role": "diagnostic only; not final value authority",
    }


def main() -> None:
    parser = argparse.ArgumentParser(); sub = parser.add_subparsers(dest="command", required=True)
    arm = sub.add_parser("run-arm"); arm.add_argument("--seed", type=int, required=True); arm.add_argument("--arm", choices=ARMS, required=True); arm.add_argument("--output", required=True)
    src = sub.add_parser("assemble-source"); src.add_argument("--seed", type=int, required=True); src.add_argument("--arm-dir", required=True); src.add_argument("--output", required=True); src.add_argument("--assessment-output", required=True)
    formal = sub.add_parser("assemble-formal"); formal.add_argument("--target", required=True); formal.add_argument("--source-dir", required=True); formal.add_argument("--output", required=True); formal.add_argument("--assessment-output", required=True)
    args = parser.parse_args()
    if args.command == "run-arm":
        p = Parameters(seeds=(args.seed,)); p.validate(); payload = _run_arm(seed=args.seed, p=p, arm=args.arm)
        path = Path(args.output); path.parent.mkdir(parents=True, exist_ok=True); path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"seed": args.seed, "arm": args.arm, "alive": payload["final_alive"], "births": payload["total_births"], "harvest_success": payload["acquisition_harvest_successes"], "hbias": payload["final_mean_harvest_learned_bias"], "rbias": payload["final_mean_reproduce_learned_bias"]}, ensure_ascii=False)); return
    if args.command == "assemble-source":
        payload = assemble_source(seed=args.seed, arm_dir=args.arm_dir, output=args.output); assessment = assess_source(payload)
        path = Path(args.assessment_output); path.parent.mkdir(parents=True, exist_ok=True); path.write_text(json.dumps(assessment, ensure_ascii=False, indent=2), encoding="utf-8"); print(json.dumps(assessment, ensure_ascii=False, indent=2)); return
    target = json.loads(Path(args.target).read_text(encoding="utf-8")); report = assemble_report(target=target, source_dir=args.source_dir, output=args.output); assessment = assess_report(report, dict(target["qualification"]))
    path = Path(args.assessment_output); path.parent.mkdir(parents=True, exist_ok=True); path.write_text(json.dumps(assessment, ensure_ascii=False, indent=2), encoding="utf-8"); print(json.dumps(assessment, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
