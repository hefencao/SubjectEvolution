"""SG-16 seasonal reproduction-opportunity leverage qualification.

SG-15 showed that ordinary REPRODUCE attempts were effectively all accepted once
an entity became physiologically eligible; a random policy therefore consumed
nearly every available reproductive opportunity.  SG-16 changes only the study
fixture: fertility eligibility is an outcome-blind, deterministic one-tick
seasonal opportunity.  Outside a season fertility is unavailable, so failing to
choose REPRODUCE during the window really misses that opportunity.

The fixed graph-owned value middleware is diagnostic only.  This study does not
claim de-novo value-system formation and does not change shared runtime/config
semantics.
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
from ..subject_vm import SubjectVMThoughtEventConfig
from ..subject_vm.config import SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA
from .subject_vm_de_novo_static_value_selection_g3 import _alive_rows, _row_by_entity_id
from .subject_vm_multiopportunity_value_system_sg15 import (
    BASE_CONFIG,
    ACQUISITION_NODE,
    REPRODUCTION_NODE,
    DISTRACTOR_NODE,
    HARVEST_NODE,
    REPRODUCE_NODE,
    _configure_graph,
)
from .subject_vm_unified_graph_delayed_learning_g0 import Parameters as G0Parameters, _subject_vm_config

SCHEMA = "se-subject-vm-reproduction-opportunity-leverage-sg16-study-v1"
ARM_SCHEMA = "se-subject-vm-reproduction-opportunity-leverage-sg16-arm-v1"
ASSESSMENT_SCHEMA = "se-subject-vm-reproduction-opportunity-leverage-sg16-assessment-v1"
REPORT_SCHEMA = "se-subject-vm-reproduction-opportunity-leverage-sg16-formal-report-v1"
TARGET_SCHEMA = "se-subject-vm-reproduction-opportunity-leverage-sg16-target-v1"
ARMS = ("controlled-value-intact", "controlled-value-write-cut")
DEVELOPMENT_SEEDS = (27001, 27002)


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    founders: int = 48
    max_entities: int = 384
    horizon_ticks: int = 300
    grid_x: int = 2
    grid_y: int = 2
    energy_budget_per_tick: float = 5.6
    maintenance_cost: float = 0.04
    initial_energy: float = 3.2
    max_energy: float = 5.0
    reproduction_threshold: float = 2.8
    reproduction_cost: float = 1.4
    season_period_ticks: int = 4
    season_duration_ticks: int = 1
    season_fertility: float = 0.5
    off_season_fertility: float = 0.0
    feedback_signal_gate: float = 8.0
    controlled_readout_gate: float = 1.0

    def validate(self) -> None:
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("SG-16 seeds must be nonempty and unique")
        if (self.founders, self.max_entities, self.horizon_ticks) != (48, 384, 300):
            raise ValueError("SG-16 population/horizon contract changed")
        if (self.grid_x, self.grid_y) != (2, 2):
            raise ValueError("SG-16 grid changed")
        if self.energy_budget_per_tick != 5.6 or self.maintenance_cost != 0.04:
            raise ValueError("SG-16 material/lifecycle contract changed")
        if (self.initial_energy, self.max_energy) != (3.2, 5.0):
            raise ValueError("SG-16 energy state changed")
        if (self.reproduction_threshold, self.reproduction_cost) != (2.8, 1.4):
            raise ValueError("SG-16 reproduction contract changed")
        if (self.season_period_ticks, self.season_duration_ticks) != (4, 1):
            raise ValueError("SG-16 seasonal opportunity contract changed")
        if (self.season_fertility, self.off_season_fertility) != (0.5, 0.0):
            raise ValueError("SG-16 fertility opportunity contract changed")
        if (self.feedback_signal_gate, self.controlled_readout_gate) != (8.0, 1.0):
            raise ValueError("SG-16 middleware contract changed")


def _configured_world(base: Any, *, seed: int, p: Parameters) -> Any:
    g0 = _subject_vm_config(base, G0Parameters(), "intact")
    subject_vm = replace(
        g0,
        thought_event=SubjectVMThoughtEventConfig(),
        feedback_ingress=replace(g0.feedback_ingress, max_ingress_paths=3),
        feedback_plasticity=replace(
            g0.feedback_plasticity,
            modulation_readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
        ),
    )
    environment = replace(
        base.environment,
        resource_regeneration=(0.0, 0.0, 0.0, 0.0),
        resource_diffusion_rates=(0.0, 0.0, 0.0, 0.0),
        resource_cycle_amplitudes=(0.0, 0.0, 0.0, 0.0),
        resource_primary_wave_amplitudes=(0.0, 0.0, 0.0, 0.0),
        resource_secondary_wave_amplitudes=(0.0, 0.0, 0.0, 0.0),
    )
    entities = replace(
        base.entities,
        maintenance_cost=p.maintenance_cost,
        movement_cost=0.0,
        signal_cost=0.0,
        initial_energy=p.initial_energy,
        max_energy=p.max_energy,
        reproduction_threshold=p.reproduction_threshold,
        reproduction_cost=p.reproduction_cost,
    )
    cfg = replace(
        base,
        run=replace(base.run, seed=int(seed), ticks=1, spatial_stress_regions_x=p.grid_x, spatial_stress_regions_y=p.grid_y),
        world=replace(base.world, width=1.0, height=1.0, grid_x=p.grid_x, grid_y=p.grid_y, initial_entities=p.founders, max_entities=p.max_entities),
        environment=environment,
        entities=entities,
        policy=replace(base.policy, mutation_probability=0.0, mutation_std=0.0, temperature=1.0),
        subject_vm=subject_vm,
    )
    validate_config(cfg)
    return cfg


def _set_energy_budget(sim: Simulation, p: Parameters) -> bool:
    sim.environment.resources.fill(np.float32(0.0))
    cells = p.grid_x * p.grid_y
    sim.environment.resources[0, :, :] = np.float32(p.energy_budget_per_tick / cells)
    total = sim.environment.resources.sum(axis=(1, 2), dtype=np.float64)
    return bool(
        np.isclose(total[0], p.energy_budget_per_tick, atol=1e-6)
        and np.allclose(total[1:], 0.0, atol=1e-12)
    )


def _season_open(tick: int, p: Parameters) -> bool:
    return int(tick) % int(p.season_period_ticks) < int(p.season_duration_ticks)


def _apply_reproduction_opportunity(sim: Simulation, p: Parameters, tick: int) -> int:
    alive = _alive_rows(sim)
    value = p.season_fertility if _season_open(tick, p) else p.off_season_fertility
    sim.entities.fertility[alive] = np.float32(value)
    return int(alive.size) if value >= 0.5 else 0


def _run_arm(*, seed: int, p: Parameters, arm: str) -> dict[str, Any]:
    if arm not in ARMS:
        raise ValueError(f"unknown SG-16 arm {arm!r}")
    write_cut = arm == "controlled-value-write-cut"
    base = load_config(BASE_CONFIG)
    cfg = _configured_world(base, seed=seed, p=p)
    sim = Simulation(cfg, Path("/tmp") / f"sg16-{seed}-{arm}", backend="cpu")
    sim.freeze_genotype = True
    initial = _alive_rows(sim)
    sim.entities.genotype[initial] = np.float32(0.0)
    sim.entities.energy[initial] = np.float32(p.initial_energy)
    sim.entities.integrity[initial] = np.float32(1.0)
    sim.entities.fertility[initial] = np.float32(p.off_season_fertility)
    sim.entities.x[initial] = np.float32(0.5)
    sim.entities.y[initial] = np.float32(0.5)
    # Reuse SG-15 graph geometry, but controlled middleware only; topology evolution is disabled.
    _configure_graph(sim, initial, p, controlled_value=True)
    storage = sim.subject_vm.storage
    assert storage is not None
    # SG-16 is an opportunity-leverage prerequisite, not the joint value test.
    # Neutralize acquisition as a modulation owner so HARVEST learning cannot
    # consume the same categorical probability mass and confound whether the
    # reproduction opportunity itself has causal leverage.
    storage.node_modulation_gate[initial, ACQUISITION_NODE] = np.float32(0.0)
    storage.node_modulation_gate[initial, REPRODUCTION_NODE] = np.float32(p.controlled_readout_gate)
    storage.node_modulation_gate[initial, DISTRACTOR_NODE] = np.float32(0.0)
    action_hasher = hashlib.sha256()
    season_ticks = 0
    eligible_entity_ticks = 0
    reproduce_attempts = reproduce_successes = 0
    season_reproduce_attempts = season_reproduce_successes = 0
    off_season_reproduce_attempts = 0
    harvest_attempts = 0
    budget_exact = True

    for tick in range(p.horizon_ticks):
        sim.tick = int(tick)
        budget_exact &= _set_energy_budget(sim, p)
        opportunity_rows = _apply_reproduction_opportunity(sim, p, tick)
        open_now = _season_open(tick, p)
        if open_now:
            season_ticks += 1
            eligible_entity_ticks += opportunity_rows
        sim.step()
        intents = sim.last_intents
        resolutions = sim.last_resolutions
        if intents is not None and resolutions is not None:
            actors = np.asarray(intents.carrier_index, dtype=np.int32)
            actions = np.asarray(intents.action, dtype=np.int16)
            actor_ids = np.asarray(sim.entities.entity_id[actors], dtype=np.uint64)
            action_hasher.update(actor_ids.tobytes()); action_hasher.update(actions.tobytes())
            success = np.asarray(resolutions.success, dtype=bool)
            rep = actions == int(Action.REPRODUCE)
            harv = actions == int(Action.HARVEST)
            reproduce_attempts += int(np.count_nonzero(rep))
            reproduce_successes += int(np.count_nonzero(rep & success))
            harvest_attempts += int(np.count_nonzero(harv))
            if open_now:
                season_reproduce_attempts += int(np.count_nonzero(rep))
                season_reproduce_successes += int(np.count_nonzero(rep & success))
            else:
                off_season_reproduce_attempts += int(np.count_nonzero(rep))
        if write_cut:
            alive = _alive_rows(sim)
            storage.node_learned_bias_delta[alive] = np.float32(0.0)
            storage.edge_learned_forward_gate_delta[alive] = np.float32(0.0)

    alive = _alive_rows(sim)
    harvest_bias = storage.node_learned_bias_delta[alive, HARVEST_NODE].astype(np.float64)
    reproduce_bias = storage.node_learned_bias_delta[alive, REPRODUCE_NODE].astype(np.float64)
    return {
        "schema": ARM_SCHEMA,
        "seed": int(seed),
        "arm": arm,
        "write_cut": bool(write_cut),
        "season_period_ticks": int(p.season_period_ticks),
        "season_duration_ticks": int(p.season_duration_ticks),
        "season_ticks": int(season_ticks),
        "season_eligible_entity_ticks": int(eligible_entity_ticks),
        "resource_budget_exact_every_tick": bool(budget_exact),
        "final_alive": int(alive.size),
        "total_births": int(sim.total_births),
        "total_deaths": int(sim.total_deaths),
        "harvest_attempts": int(harvest_attempts),
        "reproduce_attempts": int(reproduce_attempts),
        "reproduce_successes": int(reproduce_successes),
        "season_reproduce_attempts": int(season_reproduce_attempts),
        "season_reproduce_successes": int(season_reproduce_successes),
        "off_season_reproduce_attempts": int(off_season_reproduce_attempts),
        "final_mean_harvest_learned_bias": float(np.mean(harvest_bias)) if harvest_bias.size else 0.0,
        "final_mean_reproduce_learned_bias": float(np.mean(reproduce_bias)) if reproduce_bias.size else 0.0,
        "action_trajectory_fingerprint": action_hasher.hexdigest(),
    }


def run_source(*, seed: int, output: str | Path | None = None) -> dict[str, Any]:
    p = Parameters(seeds=(int(seed),)); p.validate()
    payload = {
        "schema": SCHEMA,
        "parameters": asdict(p),
        "seed": int(seed),
        "arms": {arm: _run_arm(seed=int(seed), p=p, arm=arm) for arm in ARMS},
        "controlled_value_middleware_is_final_authority": False,
        "opportunity_schedule_reads_outcome_or_population": False,
        "claim_scope": "reproduction opportunity selection-leverage prerequisite only",
    }
    if output is not None:
        path = Path(output); path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


def assess_source(payload: dict[str, Any]) -> dict[str, Any]:
    intact = payload["arms"]["controlled-value-intact"]
    cut = payload["arms"]["controlled-value-write-cut"]
    birth_ratio = float(intact["total_births"]) / max(1.0, float(cut["total_births"]))
    attempt_ratio = float(intact["season_reproduce_attempts"]) / max(1.0, float(cut["season_reproduce_attempts"]))
    health = bool(
        intact["resource_budget_exact_every_tick"] and cut["resource_budget_exact_every_tick"]
        and float(intact["final_mean_reproduce_learned_bias"]) > 0.0
        and abs(float(cut["final_mean_reproduce_learned_bias"])) <= 1e-12
    )
    # Development prerequisite, frozen before running: preferencing REPRODUCE
    # must materially alter ordinary accepted offspring, not merely learned state.
    leverage = bool(birth_ratio >= 1.25 and attempt_ratio >= 1.25)
    return {
        "schema": ASSESSMENT_SCHEMA,
        "seed": int(payload["seed"]),
        "controlled_feedback_health": health,
        "birth_ratio_intact_over_cut": birth_ratio,
        "season_reproduce_attempt_ratio_intact_over_cut": attempt_ratio,
        "opportunity_leverage_qualified": bool(health and leverage),
        "qualification_contract": {
            "minimum_birth_ratio_intact_over_cut": 1.25,
            "minimum_season_reproduce_attempt_ratio_intact_over_cut": 1.25,
            "reproduce_learned_bias_intact_positive": True,
            "reproduce_learned_bias_write_cut_zero": True,
        },
        "claim": "seasonal reproduction opportunity leverage prerequisite" if health and leverage else "NOT-QUALIFIED",
    }



def assemble_report(*, target: dict[str, Any], source_dir: str | Path, output: str | Path | None = None) -> dict[str, Any]:
    if target.get("schema") != TARGET_SCHEMA:
        raise ValueError("SG-16 target schema mismatch")
    seeds = tuple(int(v) for v in target["formal_seeds"])
    root = Path(source_dir)
    records = []
    for seed in seeds:
        path = root / f"source_{seed}.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        if payload.get("schema") != SCHEMA or int(payload.get("seed", -1)) != seed:
            raise ValueError(f"SG-16 source identity mismatch: {path}")
        records.append(payload)
    report = {
        "schema": REPORT_SCHEMA,
        "target_schema": TARGET_SCHEMA,
        "formal_seeds": list(seeds),
        "records": records,
        "claim_scope": "seasonal reproduction opportunity leverage prerequisite only",
    }
    if output is not None:
        path = Path(output); path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def assess_report(report: dict[str, Any], qualification: dict[str, Any]) -> dict[str, Any]:
    rows = []
    for source in report["records"]:
        base = assess_source(source)
        intact = source["arms"]["controlled-value-intact"]
        cut = source["arms"]["controlled-value-write-cut"]
        source_ok = bool(
            intact["resource_budget_exact_every_tick"] and cut["resource_budget_exact_every_tick"]
            and int(intact["off_season_reproduce_attempts"]) == 0
            and int(cut["off_season_reproduce_attempts"]) == 0
            and float(intact["final_mean_reproduce_learned_bias"]) > float(qualification["minimum_reproduce_learned_bias_intact"])
            and abs(float(cut["final_mean_reproduce_learned_bias"])) <= float(qualification["write_cut_reproduce_learned_bias_abs_max"])
            and float(base["birth_ratio_intact_over_cut"]) >= float(qualification["minimum_birth_ratio_intact_over_cut"])
            and float(base["season_reproduce_attempt_ratio_intact_over_cut"]) >= float(qualification["minimum_season_reproduce_attempt_ratio_intact_over_cut"])
        )
        rows.append({
            "seed": int(source["seed"]),
            "qualified": source_ok,
            "birth_ratio_intact_over_cut": float(base["birth_ratio_intact_over_cut"]),
            "season_reproduce_attempt_ratio_intact_over_cut": float(base["season_reproduce_attempt_ratio_intact_over_cut"]),
            "reproduce_learned_bias_intact": float(intact["final_mean_reproduce_learned_bias"]),
            "reproduce_learned_bias_write_cut": float(cut["final_mean_reproduce_learned_bias"]),
            "births_intact": int(intact["total_births"]),
            "births_write_cut": int(cut["total_births"]),
        })
    count = sum(bool(row["qualified"]) for row in rows)
    required = int(qualification["required_qualified_sources"])
    return {
        "schema": ASSESSMENT_SCHEMA,
        "formal": True,
        "source_count": len(rows),
        "qualified_source_count": count,
        "required_qualified_sources": required,
        "qualified": bool(count >= required),
        "sources": rows,
        "status": "QUALIFIED-SEASONAL-REPRODUCTION-OPPORTUNITY-SELECTION-LEVERAGE" if count >= required else "NOT-QUALIFIED",
        "controlled_value_middleware_role": "diagnostic only; not final value authority",
    }

def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    armp = sub.add_parser("run-arm")
    armp.add_argument("--seed", type=int, required=True); armp.add_argument("--arm", choices=ARMS, required=True); armp.add_argument("--output", required=True)
    srcp = sub.add_parser("run-source")
    srcp.add_argument("--seed", type=int, required=True); srcp.add_argument("--output", required=True); srcp.add_argument("--assessment-output", required=True)
    asmp = sub.add_parser("assemble-formal")
    asmp.add_argument("--target", required=True); asmp.add_argument("--source-dir", required=True); asmp.add_argument("--output", required=True); asmp.add_argument("--assessment-output", required=True)
    args = parser.parse_args()
    if args.command == "assemble-formal":
        target = json.loads(Path(args.target).read_text(encoding="utf-8"))
        report = assemble_report(target=target, source_dir=args.source_dir, output=args.output)
        assessment = assess_report(report, dict(target["qualification"]))
        out = Path(args.assessment_output); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(json.dumps(assessment, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(assessment, ensure_ascii=False, indent=2))
        return
    if args.command == "run-arm":
        p = Parameters(seeds=(args.seed,)); p.validate()
        payload = _run_arm(seed=args.seed, p=p, arm=args.arm)
        out = Path(args.output); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"seed": args.seed, "arm": args.arm, "births": payload["total_births"], "season_reproduce_attempts": payload["season_reproduce_attempts"], "reproduce_bias": payload["final_mean_reproduce_learned_bias"]}, ensure_ascii=False))
        return
    payload = run_source(seed=args.seed, output=args.output)
    assessment = assess_source(payload)
    out = Path(args.assessment_output); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(json.dumps(assessment, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(assessment, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
