"""SG-19 de-novo context-conditioned joint value-system formation.

SG-18 qualified the controlled prerequisite: existing objective context inputs
and ordinary context->Action edge plasticity can jointly learn bounded,
staggered acquisition and reproduction opportunities.  SG-19 keeps that
fixture frozen and removes the value middleware from the selection arms.

Controlled arms remain diagnostic only.  De-novo founders start acquisition,
reproduction, and distractor ``node_modulation_gate`` at zero.  The only source
of non-zero value ownership/sign is ordinary role-neutral topology birth
mutation; lifecycle learning then uses the already-qualified context edges.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import multiprocessing as mp

import numpy as np

from ..cfg import load_config, validate_config
from ..runtime.sim import Simulation
from .subject_vm_de_novo_static_value_selection_g3 import _alive_rows, _row_by_entity_id
from .subject_vm_multiopportunity_value_system_sg15 import BASE_CONFIG, _configured_world
from .subject_vm_context_conditioned_joint_opportunity_sg18 import (
    ACQ_EDGE,
    REP_EDGE,
    ACQ_READOUT_NODE,
    REP_READOUT_NODE,
    DISTRACTOR_NODE,
    _apply_opportunities,
    _configure_context_graph,
)

SCHEMA = "se-subject-vm-denovo-context-joint-value-formation-sg19-study-v1"
ARM_SCHEMA = "se-subject-vm-denovo-context-joint-value-formation-sg19-arm-v1"
SOURCE_SCHEMA = "se-subject-vm-denovo-context-joint-value-formation-sg19-source-v1"
TARGET_SCHEMA = "se-subject-vm-denovo-context-joint-value-formation-sg19-target-v1"
REPORT_SCHEMA = "se-subject-vm-denovo-context-joint-value-formation-sg19-formal-report-v1"
ASSESSMENT_SCHEMA = "se-subject-vm-denovo-context-joint-value-formation-sg19-assessment-v1"
DEVELOPMENT_SEEDS = (29001, 29002)
ARMS = (
    "controlled-value-intact",
    "controlled-value-write-cut",
    "de-novo-intact",
    "de-novo-write-cut",
)
READOUT_NODES = (ACQ_READOUT_NODE, REP_READOUT_NODE, DISTRACTOR_NODE)
EPS = 1.0e-7


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    founders: int = 48
    max_entities: int = 384
    horizon_ticks: int = 300
    grid_x: int = 2
    grid_y: int = 2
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
    action_output_gate: float = 4.0
    edge_bandwidth: float = 4.0
    mutation_gate_std: float = 12.0
    mutation_gate_min: float = -12.0
    mutation_gate_max: float = 12.0

    def validate(self) -> None:
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("SG-19 seeds must be nonempty and unique")
        if (self.founders, self.max_entities, self.horizon_ticks) != (48, 384, 300):
            raise ValueError("SG-19 scale changed")
        if (self.grid_x, self.grid_y) != (2, 2):
            raise ValueError("SG-19 grid changed")
        if self.acquisition_window_resource_budget != self.energy_budget_per_tick * self.acquisition_period_ticks:
            raise ValueError("SG-19 resource budget conservation changed")
        if self.acquisition_window_harvest_rate != self.baseline_harvest_rate * self.acquisition_period_ticks:
            raise ValueError("SG-19 acquisition throughput conservation changed")
        if (self.acquisition_period_ticks, self.acquisition_offset_ticks, self.acquisition_duration_ticks) != (4, 2, 1):
            raise ValueError("SG-19 acquisition window changed")
        if (self.reproduction_period_ticks, self.reproduction_offset_ticks, self.reproduction_duration_ticks) != (4, 0, 1):
            raise ValueError("SG-19 reproduction window changed")
        if (self.season_fertility, self.off_season_fertility) != (0.5, 0.0):
            raise ValueError("SG-19 fertility opportunity changed")
        if (self.maintenance_cost, self.initial_energy, self.max_energy, self.initial_fertility) != (0.04, 3.2, 5.0, 0.0):
            raise ValueError("SG-19 lifecycle changed")
        if (self.reproduction_threshold, self.reproduction_cost) != (2.8, 1.4):
            raise ValueError("SG-19 reproduction contract changed")
        if (self.feedback_signal_gate, self.controlled_readout_gate, self.action_output_gate, self.edge_bandwidth) != (8.0, 1.0, 4.0, 4.0):
            raise ValueError("SG-19 graph fixture changed")
        if (self.mutation_gate_std, self.mutation_gate_min, self.mutation_gate_max) != (12.0, -12.0, 12.0):
            raise ValueError("SG-19 modulation mutation contract changed")


def _gate_vector(storage: Any, row: int) -> tuple[float, float, float]:
    return tuple(float(storage.node_modulation_gate[row, node]) for node in READOUT_NODES)  # type: ignore[return-value]


def _distribution(values: list[float] | np.ndarray) -> dict[str, Any]:
    arr = np.asarray(values, dtype=np.float64)
    if arr.size == 0:
        return {"count": 0, "positive": 0, "negative": 0, "zero": 0, "positive_fraction_nonzero": 0.0, "mean": 0.0}
    pos = int(np.count_nonzero(arr > EPS)); neg = int(np.count_nonzero(arr < -EPS)); zero = int(arr.size - pos - neg)
    nonzero = pos + neg
    return {
        "count": int(arr.size), "positive": pos, "negative": neg, "zero": zero,
        "positive_fraction_nonzero": float(pos / nonzero) if nonzero else 0.0,
        "mean": float(np.mean(arr)),
    }


def _joint_distribution(vectors: list[tuple[float, float, float]], lineage_ids: np.ndarray) -> dict[str, Any]:
    if not vectors:
        return {
            "alive": 0, "both_nonzero": 0, "joint_positive": 0,
            "joint_positive_fraction_of_both_nonzero": 0.0,
            "joint_positive_fraction_all_alive": 0.0,
            "joint_nonzero_lineage_count": 0, "joint_positive_lineage_count": 0,
        }
    arr = np.asarray(vectors, dtype=np.float64)
    acq, rep = arr[:, 0], arr[:, 1]
    both = (np.abs(acq) > EPS) & (np.abs(rep) > EPS)
    positive = (acq > EPS) & (rep > EPS)
    lineages = np.asarray(lineage_ids, dtype=np.uint64)
    return {
        "alive": int(arr.shape[0]),
        "both_nonzero": int(np.count_nonzero(both)),
        "joint_positive": int(np.count_nonzero(positive)),
        "joint_positive_fraction_of_both_nonzero": float(np.count_nonzero(positive) / np.count_nonzero(both)) if np.any(both) else 0.0,
        "joint_positive_fraction_all_alive": float(np.mean(positive)),
        "joint_nonzero_lineage_count": int(np.unique(lineages[both]).size) if np.any(both) else 0,
        "joint_positive_lineage_count": int(np.unique(lineages[positive]).size) if np.any(positive) else 0,
    }


def _configured(seed: int, p: Parameters, *, evolve_readout: bool) -> Any:
    cfg = _configured_world(load_config(BASE_CONFIG), seed=seed, p=p, evolve_readout=evolve_readout)
    cfg = replace(cfg, entities=replace(cfg.entities, harvest_rate=p.acquisition_window_harvest_rate))
    validate_config(cfg)
    return cfg


def _configure_graph(sim: Simulation, rows: np.ndarray, p: Parameters, *, controlled_value: bool) -> None:
    _configure_context_graph(sim, rows, p)  # SG-18 frozen graph and controlled gates.
    storage = sim.subject_vm.storage
    assert storage is not None
    rows = np.asarray(rows, dtype=np.int32)
    if not controlled_value:
        storage.node_modulation_gate[rows, ACQ_READOUT_NODE] = np.float32(0.0)
        storage.node_modulation_gate[rows, REP_READOUT_NODE] = np.float32(0.0)
    storage.node_modulation_gate[rows, DISTRACTOR_NODE] = np.float32(0.0)
    storage.validate_internal()


def _run_arm(*, seed: int, p: Parameters, arm: str) -> dict[str, Any]:
    if arm not in ARMS:
        raise ValueError(f"unknown SG-19 arm {arm!r}")
    controlled = arm.startswith("controlled-value")
    write_cut = arm.endswith("write-cut")
    evolve_readout = not controlled
    cfg = _configured(seed, p, evolve_readout=evolve_readout)
    sim = Simulation(cfg, Path("/tmp") / f"sg19-{seed}-{arm}", backend="cpu")
    sim.freeze_genotype = True
    initial = _alive_rows(sim)
    sim.entities.genotype[initial] = np.float32(0.0)
    sim.entities.energy[initial] = np.float32(p.initial_energy)
    sim.entities.integrity[initial] = np.float32(1.0)
    sim.entities.fertility[initial] = np.float32(0.0)
    sim.entities.x[initial] = np.float32(0.5)
    sim.entities.y[initial] = np.float32(0.5)
    _configure_graph(sim, initial, p, controlled_value=controlled)
    storage = sim.subject_vm.storage
    assert storage is not None

    founder_vectors = [_gate_vector(storage, int(row)) for row in initial.tolist()]
    supply: dict[str, list[float]] = {"acquisition": [], "reproduction": [], "distractor": []}
    useful_neutral_supply: dict[str, list[float]] = {"acquisition": [], "reproduction": []}
    joint_forming_supply: list[float] = []
    joint_forming_routes = {"acquisition-positive-first": 0, "reproduction-positive-first": 0}
    joint_origin_by_entity: dict[int, int] = {}
    joint_origin_meta: dict[int, dict[str, Any]] = {}
    site_counts = {"acquisition": 0, "reproduction": 0, "distractor": 0, "other": 0, "neutral_parent_births": 0}
    schedule_exact = True
    acq_attempt = acq_success = off_acq = rep_attempt = rep_success = off_rep = 0

    for tick in range(p.horizon_ticks):
        sim.tick = int(tick)
        acq_open, rep_open, exact = _apply_opportunities(sim, p, tick)
        schedule_exact &= bool(exact)
        before = {
            int(sim.entities.entity_id[row]): _gate_vector(storage, int(row))
            for row in _alive_rows(sim).tolist()
        }
        sim.step()

        intents, resolutions = sim.last_intents, sim.last_resolutions
        if intents is not None and resolutions is not None:
            actions = np.asarray(intents.action, dtype=np.int16)
            success = np.asarray(resolutions.success, dtype=bool)
            # HARVEST=6, REPRODUCE=7 are stable Action enum values; use imported graph ports only for learning.
            from ..policy import Action
            h = actions == int(Action.HARVEST); r = actions == int(Action.REPRODUCE)
            if acq_open:
                acq_attempt += int(np.count_nonzero(h)); acq_success += int(np.count_nonzero(h & success))
            else:
                off_acq += int(np.count_nonzero(h))
            if rep_open:
                rep_attempt += int(np.count_nonzero(r)); rep_success += int(np.count_nonzero(r & success))
            else:
                off_rep += int(np.count_nonzero(r))

        row_by_id = _row_by_entity_id(sim)
        plan = sim.last_birth_allocation
        for parent_id, child_id in zip(
            np.asarray(plan.requests.parent_entity_ids, dtype=np.uint64).tolist(),
            np.asarray(plan.offspring_entity_ids, dtype=np.uint64).tolist(),
            strict=True,
        ):
            parent_vector = before.get(int(parent_id))
            child_row = row_by_id.get(int(child_id))
            if parent_vector is None or child_row is None:
                continue
            child_vector = _gate_vector(storage, child_row)
            diffs = np.asarray(child_vector, dtype=np.float64) - np.asarray(parent_vector, dtype=np.float64)
            changed = np.flatnonzero(np.abs(diffs) > EPS)
            if all(abs(v) <= EPS for v in parent_vector):
                site_counts["neutral_parent_births"] += 1
                if changed.size == 1:
                    idx = int(changed[0]); key = ("acquisition", "reproduction", "distractor")[idx]
                    site_counts[key] += 1; supply[key].append(float(child_vector[idx]))
                elif changed.size:
                    site_counts["other"] += 1
            # Useful-neutral accounting ignores a distractor mutation because that
            # coordinate is observer-audited zero and cannot define value here.
            if abs(parent_vector[0]) <= EPS and abs(parent_vector[1]) <= EPS and changed.size == 1:
                idx = int(changed[0])
                if idx == 0:
                    useful_neutral_supply["acquisition"].append(float(child_vector[0]))
                elif idx == 1:
                    useful_neutral_supply["reproduction"].append(float(child_vector[1]))
            # Second-locus supply asks whether a new useful readout appears on an
            # already-positive useful background.  This is observer-only and does
            # not select or alter the mutation.
            parent_origin = joint_origin_by_entity.get(int(parent_id))
            child_origin = parent_origin
            if changed.size == 1:
                idx = int(changed[0])
                route = None
                if parent_vector[0] > EPS and abs(parent_vector[1]) <= EPS and idx == 1:
                    joint_forming_supply.append(float(child_vector[1])); joint_forming_routes["acquisition-positive-first"] += 1; route = "acquisition-positive-first"
                elif parent_vector[1] > EPS and abs(parent_vector[0]) <= EPS and idx == 0:
                    joint_forming_supply.append(float(child_vector[0])); joint_forming_routes["reproduction-positive-first"] += 1; route = "reproduction-positive-first"
                if route is not None:
                    child_origin = int(child_id)
                    joint_origin_meta[child_origin] = {
                        "origin_entity_id": int(child_id), "tick": int(tick), "route": route,
                        "joint_positive_at_origin": bool(child_vector[0] > EPS and child_vector[1] > EPS),
                        "origin_gate_vector": [float(v) for v in child_vector],
                    }
            if child_origin is not None:
                joint_origin_by_entity[int(child_id)] = int(child_origin)

        if write_cut:
            alive = _alive_rows(sim)
            storage.node_learned_bias_delta[alive] = np.float32(0.0)
            storage.edge_learned_forward_gate_delta[alive] = np.float32(0.0)

    alive = _alive_rows(sim)
    vectors = [_gate_vector(storage, int(row)) for row in alive.tolist()]
    arr = np.asarray(vectors, dtype=np.float64) if vectors else np.zeros((0, 3), dtype=np.float64)
    acq_gates = arr[:, 0] if arr.size else np.asarray([], dtype=np.float64)
    rep_gates = arr[:, 1] if arr.size else np.asarray([], dtype=np.float64)
    dist_gates = arr[:, 2] if arr.size else np.asarray([], dtype=np.float64)
    acq_edge = storage.edge_learned_forward_gate_delta[alive, ACQ_EDGE].astype(np.float64)
    rep_edge = storage.edge_learned_forward_gate_delta[alive, REP_EDGE].astype(np.float64)
    acq_pos = acq_gates > EPS; rep_pos = rep_gates > EPS; joint_pos = acq_pos & rep_pos
    final_entity_ids = np.asarray(sim.entities.entity_id[alive], dtype=np.uint64)
    origin_alive_counts = {origin: 0 for origin in joint_origin_meta}
    for entity_id in final_entity_ids.tolist():
        origin = joint_origin_by_entity.get(int(entity_id))
        if origin in origin_alive_counts:
            origin_alive_counts[int(origin)] += 1
    pos_origins = [o for o, meta in joint_origin_meta.items() if bool(meta["joint_positive_at_origin"])]
    neg_origins = [o for o, meta in joint_origin_meta.items() if not bool(meta["joint_positive_at_origin"])]
    def _origin_group(origins: list[int]) -> dict[str, Any]:
        counts = np.asarray([origin_alive_counts[o] for o in origins], dtype=np.int64)
        return {
            "origin_count": int(len(origins)),
            "origins_with_alive_descendants": int(np.count_nonzero(counts > 0)) if counts.size else 0,
            "persistence_fraction": float(np.mean(counts > 0)) if counts.size else 0.0,
            "total_final_alive_descendants": int(np.sum(counts)) if counts.size else 0,
            "mean_final_alive_descendants_per_origin": float(np.mean(counts)) if counts.size else 0.0,
        }
    joint_origin_selection = {
        "positive_origins": _origin_group(pos_origins),
        "nonpositive_origins": _origin_group(neg_origins),
        "origins": [dict(meta, final_alive_descendants=int(origin_alive_counts[origin])) for origin, meta in sorted(joint_origin_meta.items())],
    }

    return {
        "schema": ARM_SCHEMA,
        "seed": int(seed), "arm": arm,
        "controlled_value": bool(controlled), "evolve_readout": bool(evolve_readout), "write_cut": bool(write_cut),
        "founder_gate_vectors": founder_vectors[:4],
        "de_novo_founder_readout_gates_zero": bool(not evolve_readout or all(all(abs(v) <= EPS for v in vec) for vec in founder_vectors)),
        "resource_schedule_exact_every_tick": bool(schedule_exact),
        "final_alive": int(alive.size), "total_births": int(sim.total_births), "total_deaths": int(sim.total_deaths),
        "acquisition_harvest_attempts": int(acq_attempt), "acquisition_harvest_successes": int(acq_success), "off_acquisition_harvest_attempts": int(off_acq),
        "season_reproduce_attempts": int(rep_attempt), "season_reproduce_successes": int(rep_success), "off_season_reproduce_attempts": int(off_rep),
        "neutral_parent_mutation_site_counts": site_counts,
        "neutral_parent_acquisition_mutation_supply": _distribution(supply["acquisition"]),
        "neutral_parent_reproduction_mutation_supply": _distribution(supply["reproduction"]),
        "neutral_parent_distractor_mutation_supply": _distribution(supply["distractor"]),
        "useful_neutral_parent_acquisition_mutation_supply": _distribution(useful_neutral_supply["acquisition"]),
        "useful_neutral_parent_reproduction_mutation_supply": _distribution(useful_neutral_supply["reproduction"]),
        "joint_forming_second_locus_mutation_supply": _distribution(joint_forming_supply),
        "joint_forming_second_locus_routes": joint_forming_routes,
        "joint_origin_branch_selection": joint_origin_selection,
        "final_acquisition_readout": _distribution(acq_gates),
        "final_reproduction_readout": _distribution(rep_gates),
        "final_distractor_readout": _distribution(dist_gates),
        "final_joint_readout": _joint_distribution(vectors, sim.entities.lineage_id[alive]),
        "final_value_category_counts": {
            "both_zero": int(np.count_nonzero((np.abs(acq_gates) <= EPS) & (np.abs(rep_gates) <= EPS))),
            "acquisition_positive_reproduction_zero": int(np.count_nonzero((acq_gates > EPS) & (np.abs(rep_gates) <= EPS))),
            "reproduction_positive_acquisition_zero": int(np.count_nonzero((rep_gates > EPS) & (np.abs(acq_gates) <= EPS))),
            "joint_positive": int(np.count_nonzero(joint_pos)),
            "both_nonzero_not_joint_positive": int(np.count_nonzero((np.abs(acq_gates) > EPS) & (np.abs(rep_gates) > EPS) & ~joint_pos)),
        },
        "final_mean_acquisition_edge_delta": float(np.mean(acq_edge)) if acq_edge.size else 0.0,
        "final_mean_reproduction_edge_delta": float(np.mean(rep_edge)) if rep_edge.size else 0.0,
        "final_mean_acquisition_edge_delta_given_positive_value": float(np.mean(acq_edge[acq_pos])) if np.any(acq_pos) else 0.0,
        "final_mean_reproduction_edge_delta_given_positive_value": float(np.mean(rep_edge[rep_pos])) if np.any(rep_pos) else 0.0,
        "final_mean_acquisition_edge_delta_joint_positive": float(np.mean(acq_edge[joint_pos])) if np.any(joint_pos) else 0.0,
        "final_mean_reproduction_edge_delta_joint_positive": float(np.mean(rep_edge[joint_pos])) if np.any(joint_pos) else 0.0,
        "shared_runtime_changed": False,
    }


def _arm_worker(job: tuple[int, str]) -> tuple[int, str, dict[str, Any]]:
    seed, arm = int(job[0]), str(job[1])
    p = Parameters(seeds=(seed,)); p.validate()
    return seed, arm, _run_arm(seed=seed, p=p, arm=arm)


def run_arm_panel(*, seeds: tuple[int, ...], arm_dir: str | Path, max_workers: int) -> dict[str, Any]:
    if not seeds or len(set(seeds)) != len(seeds):
        raise ValueError("SG-19 panel seeds must be unique")
    if not 1 <= int(max_workers) <= len(seeds) * len(ARMS):
        raise ValueError("SG-19 max_workers outside arm count")
    root = Path(arm_dir); root.mkdir(parents=True, exist_ok=True)
    jobs: list[tuple[int, str]] = []; completed: list[str] = []
    for seed in seeds:
        for arm in ARMS:
            path = root / f"seed_{seed}__{arm}.json"
            if path.is_file():
                try:
                    d = json.loads(path.read_text(encoding="utf-8"))
                    if d.get("schema") == ARM_SCHEMA and int(d.get("seed", -1)) == int(seed) and d.get("arm") == arm:
                        completed.append(path.name); continue
                except Exception:
                    pass
            jobs.append((int(seed), arm))
    newly_completed: list[str] = []
    if int(max_workers) == 1:
        iterator = (_arm_worker(job) for job in jobs)
        for seed, arm, payload in iterator:
            path = root / f"seed_{seed}__{arm}.json"; path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"); newly_completed.append(path.name)
    elif jobs:
        with ProcessPoolExecutor(max_workers=int(max_workers), mp_context=mp.get_context("spawn")) as pool:
            futures = {pool.submit(_arm_worker, job): job for job in jobs}
            for future in as_completed(futures):
                seed, arm, payload = future.result()
                path = root / f"seed_{seed}__{arm}.json"; path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"); newly_completed.append(path.name)
    all_completed = completed + newly_completed
    return {"schema": SCHEMA, "seeds": list(map(int, seeds)), "max_workers": int(max_workers), "completed_arm_count": len(all_completed), "planned_arm_count": len(seeds) * len(ARMS), "newly_completed": sorted(newly_completed)}


def _controlled_health(arms: dict[str, Any]) -> dict[str, Any]:
    intact = arms["controlled-value-intact"]; cut = arms["controlled-value-write-cut"]
    acq_ratio = float(intact["acquisition_harvest_successes"]) / max(1.0, float(cut["acquisition_harvest_successes"]))
    birth_ratio = float(intact["total_births"]) / max(1.0, float(cut["total_births"]))
    ok = bool(
        intact["resource_schedule_exact_every_tick"] and cut["resource_schedule_exact_every_tick"]
        and int(intact["off_season_reproduce_attempts"]) == 0 and int(cut["off_season_reproduce_attempts"]) == 0
        and float(intact["final_mean_acquisition_edge_delta"]) > 0 and float(intact["final_mean_reproduction_edge_delta"]) > 0
        and abs(float(cut["final_mean_acquisition_edge_delta"])) <= 1e-12 and abs(float(cut["final_mean_reproduction_edge_delta"])) <= 1e-12
        and acq_ratio >= 1.25 and birth_ratio >= 1.25
    )
    return {"qualified": ok, "acquisition_success_ratio_intact_over_cut": acq_ratio, "birth_ratio_intact_over_cut": birth_ratio}


def _locus_metrics(intact: dict[str, Any], cut: dict[str, Any], locus: str) -> dict[str, Any]:
    supply = intact[f"neutral_parent_{locus}_mutation_supply"]; cut_supply = cut[f"neutral_parent_{locus}_mutation_supply"]
    final = intact[f"final_{locus}_readout"]; cut_final = cut[f"final_{locus}_readout"]
    enrichment = float(final["positive_fraction_nonzero"]) - float(supply["positive_fraction_nonzero"])
    cut_enrichment = float(cut_final["positive_fraction_nonzero"]) - float(cut_supply["positive_fraction_nonzero"])
    return {
        "supply": supply, "cut_supply": cut_supply, "final": final, "cut_final": cut_final,
        "positive_enrichment": enrichment,
        "write_cut_positive_enrichment": cut_enrichment,
        "learning_specific_enrichment_gap": enrichment - cut_enrichment,
    }


def assess_source(*, seed: int, arms: dict[str, Any], qualification: dict[str, Any] | None = None) -> dict[str, Any]:
    health = _controlled_health(arms)
    intact = arms["de-novo-intact"]; cut = arms["de-novo-write-cut"]
    acq = _locus_metrics(intact, cut, "acquisition"); rep = _locus_metrics(intact, cut, "reproduction")
    ji = intact["final_joint_readout"]; jc = cut["final_joint_readout"]
    joint_gap = float(ji["joint_positive_fraction_all_alive"]) - float(jc["joint_positive_fraction_all_alive"])
    selection_ok = None
    if qualification is not None:
        def locus_ok(m: dict[str, Any], name: str) -> bool:
            s, f = m["supply"], m["final"]
            return bool(
                int(s["count"]) >= int(qualification["minimum_mutation_supply_per_locus"])
                and int(s["positive"]) >= int(qualification["minimum_each_sign_per_locus"])
                and int(s["negative"]) >= int(qualification["minimum_each_sign_per_locus"])
                and float(f["positive_fraction_nonzero"]) >= float(qualification[f"minimum_final_{name}_positive_fraction"])
                and float(m["positive_enrichment"]) >= float(qualification["minimum_positive_enrichment_per_locus"])
                and float(m["learning_specific_enrichment_gap"]) >= float(qualification["minimum_learning_specific_enrichment_gap_per_locus"])
            )
        selection_ok = bool(
            health["qualified"] and locus_ok(acq, "acquisition") and locus_ok(rep, "reproduction")
            and int(ji["both_nonzero"]) >= int(qualification["minimum_joint_nonzero_survivors"])
            and int(ji["joint_positive"]) >= int(qualification["minimum_joint_positive_survivors"])
            and int(ji["joint_positive_lineage_count"]) >= int(qualification["minimum_joint_positive_lineages"])
            and float(ji["joint_positive_fraction_of_both_nonzero"]) >= float(qualification["minimum_joint_positive_fraction_of_both_nonzero"])
            and joint_gap >= float(qualification["minimum_joint_positive_fraction_all_alive_gap_over_cut"])
            and float(intact["final_mean_acquisition_edge_delta_given_positive_value"]) > 0
            and float(intact["final_mean_reproduction_edge_delta_given_positive_value"]) > 0
        )
    return {
        "schema": ASSESSMENT_SCHEMA, "seed": int(seed), "controlled_value_health": health,
        "acquisition": acq, "reproduction": rep,
        "joint_intact": ji, "joint_write_cut": jc, "joint_positive_fraction_all_alive_gap_over_cut": joint_gap,
        "selection_qualified": selection_ok,
        "status": ("QUALIFIED-DE-NOVO-CONTEXT-CONDITIONED-JOINT-VALUE-SYSTEM-FORMATION" if selection_ok else ("NOT-QUALIFIED" if selection_ok is False else "DEVELOPMENT")),
    }


def assemble_source(*, seed: int, arm_dir: str | Path, output: str | Path | None = None, assessment_output: str | Path | None = None, qualification: dict[str, Any] | None = None) -> dict[str, Any]:
    root = Path(arm_dir); arms: dict[str, Any] = {}
    for arm in ARMS:
        path = root / f"seed_{seed}__{arm}.json"
        d = json.loads(path.read_text(encoding="utf-8"))
        if d.get("schema") != ARM_SCHEMA or int(d.get("seed", -1)) != int(seed) or d.get("arm") != arm:
            raise ValueError("SG-19 arm identity mismatch")
        arms[arm] = d
    payload = {"schema": SOURCE_SCHEMA, "parameters": asdict(Parameters(seeds=(int(seed),))), "seed": int(seed), "arms": arms}
    assessment = assess_source(seed=int(seed), arms=arms, qualification=qualification)
    if output is not None:
        Path(output).parent.mkdir(parents=True, exist_ok=True); Path(output).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    if assessment_output is not None:
        Path(assessment_output).parent.mkdir(parents=True, exist_ok=True); Path(assessment_output).write_text(json.dumps(assessment, ensure_ascii=False, indent=2), encoding="utf-8")
    return assessment


def _pooled_sign_counts(records: list[dict[str, Any]], arm: str, key: str) -> dict[str, Any]:
    pos = neg = zero = count = 0
    weighted_sum = 0.0
    for record in records:
        d = record["arms"][arm][key]
        count += int(d["count"]); pos += int(d["positive"]); neg += int(d["negative"]); zero += int(d["zero"])
        weighted_sum += float(d["mean"]) * int(d["count"])
    nonzero = pos + neg
    return {
        "count": count, "positive": pos, "negative": neg, "zero": zero,
        "positive_fraction_nonzero": float(pos / nonzero) if nonzero else 0.0,
        "mean": float(weighted_sum / count) if count else 0.0,
    }


def _pooled_joint_final(records: list[dict[str, Any]], arm: str) -> dict[str, Any]:
    both = positive = alive = lineages = 0
    for record in records:
        d = record["arms"][arm]["final_joint_readout"]
        both += int(d["both_nonzero"]); positive += int(d["joint_positive"]); alive += int(d["alive"])
        lineages += int(d["joint_positive_lineage_count"])
    return {
        "alive": alive, "both_nonzero": both, "joint_positive": positive,
        "joint_positive_fraction_of_both_nonzero": float(positive / both) if both else 0.0,
        "joint_positive_fraction_all_alive": float(positive / alive) if alive else 0.0,
        "joint_positive_lineage_count_sum_across_sources": lineages,
    }


def assemble_formal(*, target: dict[str, Any], source_dir: str | Path, output: str | Path, assessment_output: str | Path) -> dict[str, Any]:
    if target.get("schema") != TARGET_SCHEMA:
        raise ValueError("SG-19 target schema mismatch")
    qualification = dict(target["qualification"]); records: list[dict[str, Any]] = []; rows = []; root = Path(source_dir)
    for seed in map(int, target["formal_seeds"]):
        payload = json.loads((root / f"source_{seed}.json").read_text(encoding="utf-8")); records.append(payload)
        rows.append(assess_source(seed=seed, arms=payload["arms"], qualification=None))

    health_count = sum(bool(r["controlled_value_health"]["qualified"]) for r in rows)
    acq_supply = _pooled_sign_counts(records, "de-novo-intact", "useful_neutral_parent_acquisition_mutation_supply")
    acq_cut_supply = _pooled_sign_counts(records, "de-novo-write-cut", "useful_neutral_parent_acquisition_mutation_supply")
    acq_final = _pooled_sign_counts(records, "de-novo-intact", "final_acquisition_readout")
    acq_cut_final = _pooled_sign_counts(records, "de-novo-write-cut", "final_acquisition_readout")
    acq_enrichment = float(acq_final["positive_fraction_nonzero"]) - float(acq_supply["positive_fraction_nonzero"])
    acq_cut_enrichment = float(acq_cut_final["positive_fraction_nonzero"]) - float(acq_cut_supply["positive_fraction_nonzero"])
    acq_learning_gap = acq_enrichment - acq_cut_enrichment

    joint_supply = _pooled_sign_counts(records, "de-novo-intact", "joint_forming_second_locus_mutation_supply")
    joint_final = _pooled_joint_final(records, "de-novo-intact")
    joint_cut_final = _pooled_joint_final(records, "de-novo-write-cut")
    joint_supply_fraction = float(joint_supply["positive_fraction_nonzero"])
    joint_final_fraction = float(joint_final["joint_positive_fraction_of_both_nonzero"])
    joint_cut_fraction = float(joint_cut_final["joint_positive_fraction_of_both_nonzero"])
    joint_enrichment = joint_final_fraction - joint_supply_fraction
    joint_gap_over_cut = joint_final_fraction - joint_cut_fraction

    exposure_ok = bool(
        int(joint_supply["count"]) >= int(qualification["minimum_joint_forming_mutation_supply_total"])
        and int(joint_supply["positive"]) >= int(qualification["minimum_joint_forming_each_sign"])
        and int(joint_supply["negative"]) >= int(qualification["minimum_joint_forming_each_sign"])
        and int(joint_final["both_nonzero"]) >= int(qualification["minimum_final_joint_nonzero_survivors_total"])
    )
    acquisition_ok = bool(
        int(acq_supply["count"]) >= int(qualification["minimum_acquisition_mutation_supply_total"])
        and int(acq_supply["positive"]) >= int(qualification["minimum_acquisition_each_sign"])
        and int(acq_supply["negative"]) >= int(qualification["minimum_acquisition_each_sign"])
        and float(acq_final["positive_fraction_nonzero"]) >= float(qualification["minimum_final_acquisition_positive_fraction"])
        and acq_enrichment >= float(qualification["minimum_acquisition_positive_enrichment"])
        and acq_learning_gap >= float(qualification["minimum_acquisition_learning_specific_gap"])
    )
    joint_ok = bool(
        exposure_ok
        and float(joint_final["joint_positive_fraction_of_both_nonzero"]) >= float(qualification["minimum_final_joint_positive_fraction"])
        and joint_enrichment >= float(qualification["minimum_joint_positive_enrichment_over_supply"])
        and joint_gap_over_cut >= float(qualification["minimum_joint_positive_fraction_gap_over_write_cut"])
        and int(joint_final["joint_positive_lineage_count_sum_across_sources"]) >= int(qualification["minimum_joint_positive_lineages_total"])
    )
    health_ok = health_count >= int(qualification["required_controlled_health_sources"])
    qualified = bool(health_ok and acquisition_ok and joint_ok)
    if not health_ok:
        status = "NOT-QUALIFIED-CONTROLLED-HEALTH"
    elif not exposure_ok:
        status = "INCONCLUSIVE-JOINT-MUTATION-EXPOSURE"
    elif qualified:
        status = "QUALIFIED-DE-NOVO-CONTEXT-CONDITIONED-JOINT-VALUE-SYSTEM-FORMATION"
    else:
        status = "NOT-QUALIFIED-JOINT-VALUE-SELECTION"

    report = {"schema": REPORT_SCHEMA, "formal_seeds": [int(v) for v in target["formal_seeds"]], "records": records}
    assessment = {
        "schema": ASSESSMENT_SCHEMA, "formal": True, "qualified": qualified, "status": status,
        "source_count": len(rows), "controlled_health_source_count": health_count,
        "required_controlled_health_sources": int(qualification["required_controlled_health_sources"]),
        "exposure_qualified": exposure_ok, "acquisition_selection_qualified": acquisition_ok, "joint_selection_qualified": joint_ok,
        "pooled_acquisition": {"supply": acq_supply, "final": acq_final, "write_cut_supply": acq_cut_supply, "write_cut_final": acq_cut_final, "positive_enrichment": acq_enrichment, "write_cut_positive_enrichment": acq_cut_enrichment, "learning_specific_enrichment_gap": acq_learning_gap},
        "pooled_joint": {"second_locus_supply": joint_supply, "final": joint_final, "write_cut_final": joint_cut_final, "positive_enrichment_over_supply": joint_enrichment, "positive_fraction_gap_over_write_cut": joint_gap_over_cut},
        "sources": rows,
        "controlled_value_middleware_role": "diagnostic only; never final value authority",
        "objective_fact_encodes_good_bad": False,
        "de_novo_nonzero_readout_source": "ordinary generic topology birth mutation only",
        "joint_rare_event_assessment": "pooled across preregistered source panel; source-level branch persistence remains observer supporting evidence only",
    }
    Path(output).parent.mkdir(parents=True, exist_ok=True); Path(output).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    Path(assessment_output).parent.mkdir(parents=True, exist_ok=True); Path(assessment_output).write_text(json.dumps(assessment, ensure_ascii=False, indent=2), encoding="utf-8")
    return assessment


def main() -> None:
    parser = argparse.ArgumentParser(); sub = parser.add_subparsers(dest="cmd", required=True)
    p_panel = sub.add_parser("arm-panel"); p_panel.add_argument("--arm-dir", required=True); p_panel.add_argument("--max-workers", type=int, required=True); p_panel.add_argument("--seeds", nargs="+", type=int, required=True)
    p_source = sub.add_parser("assemble-source"); p_source.add_argument("--seed", type=int, required=True); p_source.add_argument("--arm-dir", required=True); p_source.add_argument("--output", required=True); p_source.add_argument("--assessment-output", required=True); p_source.add_argument("--target")
    p_formal = sub.add_parser("assemble-formal"); p_formal.add_argument("--target", required=True); p_formal.add_argument("--source-dir", required=True); p_formal.add_argument("--output", required=True); p_formal.add_argument("--assessment-output", required=True)
    args = parser.parse_args()
    if args.cmd == "arm-panel":
        print(json.dumps(run_arm_panel(seeds=tuple(args.seeds), arm_dir=args.arm_dir, max_workers=args.max_workers), ensure_ascii=False, indent=2))
    elif args.cmd == "assemble-source":
        q = None
        if args.target:
            target = json.loads(Path(args.target).read_text(encoding="utf-8"));
            if target.get("schema") != TARGET_SCHEMA: raise ValueError("SG-19 target schema mismatch")
            q = dict(target["qualification"])
        print(json.dumps(assemble_source(seed=args.seed, arm_dir=args.arm_dir, output=args.output, assessment_output=args.assessment_output, qualification=q), ensure_ascii=False, indent=2))
    else:
        target = json.loads(Path(args.target).read_text(encoding="utf-8"))
        print(json.dumps(assemble_formal(target=target, source_dir=args.source_dir, output=args.output, assessment_output=args.assessment_output), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
