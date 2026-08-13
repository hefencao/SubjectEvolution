"""SG-11G3 de-novo static value-selection experiment.

G1 qualified an ordinary birth-mutable Subject-Graph feedback interpretation
locus.  G2 qualified that a staged positive sign at that locus has objective
lifecycle leverage only when ordinary lifetime feedback plasticity is retained.
G3 removes the staged sign: every founder starts at exactly zero feedback gate,
and ordinary FB-I2 birth mutation is the only source of non-zero value signs.

The primary question is intentionally narrow: under the same population-
independent static HARVEST opportunity used by G2, does lifecycle selection
change the distribution of those de-novo value signs among surviving entities,
relative to the sign distribution supplied by mutations from neutral parents?
A paired write-cut arm retains identical mutation machinery but clears acquired
lifetime deltas only after the ordinary update and cost have occurred.

No scalar reward, A7/resolver, causal selector, candidate field, bespoke graph
write, or result-conditioned mutation is present.  A positive result qualifies
only de-novo value selection in this static opportunity; it does not qualify a
context-generalized value system.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
import hashlib
import json
import multiprocessing as mp
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..cfg import load_config, validate_config
from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm import (
    OP_LINEAR,
    SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA,
    SubjectVMFeedbackIngressEvolutionConfig,
    SubjectVMThoughtEventConfig,
)
from ..subject_vm.storage import LOCAL_ELIGIBILITY_FLAG
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_unified_graph_delayed_learning_g0 import (
    Parameters as G0Parameters,
    RESOURCE_DELTA_0_FEEDBACK_PORT,
    _clear_graph,
    _subject_vm_config,
)

STUDY_SCHEMA = "se-subject-vm-de-novo-static-value-selection-g3-study-v1"
TARGET_SCHEMA = "se-subject-vm-de-novo-static-value-selection-g3-target-v1"
RECORD_SCHEMA = "se-subject-vm-de-novo-static-value-selection-g3-record-v1"
BASE_CONFIG = "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"
DEVELOPMENT_SEEDS = (19001, 19002)
ARMS = ("mutation-intact", "mutation-write-cut")
FEEDBACK_NODE = 11
HARVEST_NODE = 9
EPS = 1.0e-7


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    founders: int = 48
    max_entities: int = 384
    horizon_ticks: int = 240
    grid_x: int = 2
    grid_y: int = 2
    energy_budget_per_tick: float = 4.8
    fertility_budget_per_tick: float = 2.4
    maintenance_cost: float = 0.04
    initial_energy: float = 3.2
    max_energy: float = 5.0
    initial_fertility: float = 0.5
    reproduction_threshold: float = 2.8
    reproduction_cost: float = 1.4
    mutation_gate_std: float = 12.0
    mutation_gate_min: float = -12.0
    mutation_gate_max: float = 12.0

    def validate(self) -> None:
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("SG-11G3 seeds must be unique and nonempty")
        if (self.founders, self.max_entities, self.horizon_ticks) != (48, 384, 240):
            raise ValueError("SG-11G3 frozen population/horizon development contract changed")
        if (self.grid_x, self.grid_y) != (2, 2):
            raise ValueError("SG-11G3 frozen world grid changed")
        if (self.energy_budget_per_tick, self.fertility_budget_per_tick) != (4.8, 2.4):
            raise ValueError("SG-11G3 frozen gross opportunity budget changed")
        if (self.maintenance_cost, self.initial_energy, self.max_energy, self.initial_fertility) != (0.04, 3.2, 5.0, 0.5):
            raise ValueError("SG-11G3 frozen lifecycle state changed")
        if (self.reproduction_threshold, self.reproduction_cost) != (2.8, 1.4):
            raise ValueError("SG-11G3 frozen reproduction contract changed")
        if (self.mutation_gate_std, self.mutation_gate_min, self.mutation_gate_max) != (12.0, -12.0, 12.0):
            raise ValueError("SG-11G3 mutation contract changed")


def _configured_world(base: Any, *, seed: int, p: Parameters) -> Any:
    g0 = _subject_vm_config(base, G0Parameters(), "intact")
    evolution = SubjectVMFeedbackIngressEvolutionConfig(
        schema=SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=1.0,
        port_mutation_probability=0.0,
        gate_mutation_probability=1.0,
        gate_mutation_std=p.mutation_gate_std,
        gate_min=p.mutation_gate_min,
        gate_max=p.mutation_gate_max,
    )
    subject_vm = replace(
        g0,
        thought_event=SubjectVMThoughtEventConfig(),
        feedback_ingress=replace(g0.feedback_ingress, max_ingress_paths=1, evolution=evolution),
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


def _configure_neutral_graph(sim: Simulation, rows: np.ndarray) -> None:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SG-11G3 requires Subject VM storage")
    rows = np.asarray(rows, dtype=np.int32)
    _clear_graph(storage, rows)
    storage.node_expressed[rows, HARVEST_NODE] = True
    storage.node_operator_id[rows, HARVEST_NODE] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, HARVEST_NODE] = np.uint16(0)
    storage.node_output_port[rows, HARVEST_NODE] = np.int16(int(Action.HARVEST))
    storage.node_output_gate[rows, HARVEST_NODE] = np.float32(4.0)
    storage.node_eligibility_gate[rows, HARVEST_NODE] = np.float32(1.0)
    storage.node_plasticity_flags[rows, HARVEST_NODE] = np.uint8(LOCAL_ELIGIBILITY_FLAG)

    storage.node_expressed[rows, FEEDBACK_NODE] = True
    storage.node_operator_id[rows, FEEDBACK_NODE] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, FEEDBACK_NODE] = np.uint16(0)
    storage.node_feedback_port[rows, FEEDBACK_NODE] = np.int16(RESOURCE_DELTA_0_FEEDBACK_PORT)
    storage.node_feedback_gate[rows, FEEDBACK_NODE] = np.float32(0.0)
    storage.validate_internal()


def _fixed_global_resource_budget(sim: Simulation, p: Parameters) -> bool:
    sim.environment.resources.fill(np.float32(0.0))
    cells = int(p.grid_x * p.grid_y)
    sim.environment.resources[0, :, :] = np.float32(p.energy_budget_per_tick / cells)
    sim.environment.resources[3, :, :] = np.float32(p.fertility_budget_per_tick / cells)
    total = sim.environment.resources.sum(axis=(1, 2), dtype=np.float64)
    return bool(
        np.isclose(total[0], p.energy_budget_per_tick, atol=1e-6)
        and np.isclose(total[3], p.fertility_budget_per_tick, atol=1e-6)
        and np.isclose(total[1], 0.0, atol=1e-12)
        and np.isclose(total[2], 0.0, atol=1e-12)
    )


def _alive_rows(sim: Simulation) -> np.ndarray:
    return np.flatnonzero(sim.entities.alive).astype(np.int32)


def _pre_entity_state(sim: Simulation) -> dict[int, tuple[float, int]]:
    storage = sim.subject_vm.storage
    assert storage is not None
    rows = _alive_rows(sim)
    return {
        int(sim.entities.entity_id[row]): (float(storage.node_feedback_gate[row, FEEDBACK_NODE]), int(sim.entities.generation[row]))
        for row in rows.tolist()
    }


def _row_by_entity_id(sim: Simulation) -> dict[int, int]:
    rows = _alive_rows(sim)
    return {int(sim.entities.entity_id[row]): int(row) for row in rows.tolist()}


def _distribution(values: list[float] | np.ndarray) -> dict[str, Any]:
    arr = np.asarray(values, dtype=np.float64)
    if arr.size == 0:
        return {"count": 0, "positive": 0, "negative": 0, "zero": 0, "positive_fraction_nonzero": 0.0, "mean": 0.0, "median": 0.0}
    pos = int(np.count_nonzero(arr > EPS)); neg = int(np.count_nonzero(arr < -EPS)); zero = int(arr.size - pos - neg)
    nonzero = pos + neg
    return {
        "count": int(arr.size), "positive": pos, "negative": neg, "zero": zero,
        "positive_fraction_nonzero": float(pos / nonzero) if nonzero else 0.0,
        "mean": float(np.mean(arr)), "median": float(np.median(arr)),
    }


def _run_arm(base_config: str, *, seed: int, p: Parameters, write_cut: bool) -> dict[str, Any]:
    base = load_config(base_config)
    cfg = _configured_world(base, seed=seed, p=p)
    sim = Simulation(cfg, Path("/tmp") / f"sg11g3-{seed}-{'cut' if write_cut else 'intact'}", backend="cpu")
    sim.freeze_genotype = True
    initial = _alive_rows(sim)
    sim.entities.genotype[initial] = np.float32(0.0)
    sim.entities.energy[initial] = np.float32(p.initial_energy)
    sim.entities.integrity[initial] = np.float32(1.0)
    sim.entities.fertility[initial] = np.float32(p.initial_fertility)
    sim.entities.x[initial] = np.float32(0.5)
    sim.entities.y[initial] = np.float32(0.5)
    _configure_neutral_graph(sim, initial)
    storage = sim.subject_vm.storage
    assert storage is not None
    founders_zero_exact = bool(np.all(np.abs(storage.node_feedback_gate[initial, FEEDBACK_NODE]) <= EPS))
    feedback_ports_exact = bool(np.all(storage.node_feedback_port[initial, FEEDBACK_NODE] == RESOURCE_DELTA_0_FEEDBACK_PORT))

    start_feedback_accounting = asdict(sim.subject_vm.feedback_ingress_accounting)
    neutral_parent_mutation_gates: list[float] = []
    all_birth_gates: list[float] = []
    birth_records: list[dict[str, Any]] = []
    resource_budget_exact = True
    action_hasher = hashlib.sha256()
    harvest_attempts = 0
    harvest_successes = 0
    plasticity_cost_energy = 0.0
    snapshots: dict[str, Any] = {}

    for tick in range(p.horizon_ticks):
        sim.tick = int(tick)
        resource_budget_exact &= _fixed_global_resource_budget(sim, p)
        before = _pre_entity_state(sim)
        sim.step()

        intents = sim.last_intents
        resolutions = sim.last_resolutions
        if intents is not None:
            actors = np.asarray(intents.carrier_index, dtype=np.int32)
            actions = np.asarray(intents.action, dtype=np.int16)
            actor_ids = np.asarray(sim.entities.entity_id[actors], dtype=np.uint64)
            action_hasher.update(actor_ids.tobytes()); action_hasher.update(actions.tobytes())
            harvesting = actions == int(Action.HARVEST)
            harvest_attempts += int(np.count_nonzero(harvesting))
            if resolutions is not None:
                success = np.asarray(resolutions.success, dtype=bool)
                harvest_successes += int(np.count_nonzero(harvesting & success))

        cost_batch = sim.subject_vm.last_feedback_plasticity_batch
        if cost_batch is not None and int(cost_batch.tick) == int(tick):
            plasticity_cost_energy += float(np.sum(np.asarray(cost_batch.energy_cost, dtype=np.float64), dtype=np.float64))

        row_by_id = _row_by_entity_id(sim)
        plan = sim.last_birth_allocation
        for parent_id, child_id in zip(
            np.asarray(plan.requests.parent_entity_ids, dtype=np.uint64).tolist(),
            np.asarray(plan.offspring_entity_ids, dtype=np.uint64).tolist(),
            strict=True,
        ):
            parent_gate, parent_generation = before[int(parent_id)]
            row = row_by_id.get(int(child_id))
            if row is None:
                raise RuntimeError("SG-11G3 newborn missing after ordinary birth commit")
            child_gate = float(storage.node_feedback_gate[row, FEEDBACK_NODE])
            all_birth_gates.append(child_gate)
            if abs(parent_gate) <= EPS and abs(child_gate) > EPS:
                neutral_parent_mutation_gates.append(child_gate)
            birth_records.append({
                "tick": int(tick), "parent_entity_id": int(parent_id), "child_entity_id": int(child_id),
                "parent_generation": int(parent_generation), "parent_gate": parent_gate, "child_gate": child_gate,
            })

        if write_cut:
            alive = _alive_rows(sim)
            storage.node_learned_bias_delta[alive] = np.float32(0.0)
            storage.edge_learned_forward_gate_delta[alive] = np.float32(0.0)

        if tick in {59, 119, 179, p.horizon_ticks - 1}:
            rows = _alive_rows(sim); gates = storage.node_feedback_gate[rows, FEEDBACK_NODE].astype(np.float64)
            snapshots[str(tick + 1)] = {
                "alive": int(rows.size), "total_births": int(sim.total_births),
                "gate_distribution": _distribution(gates), "harvest_attempts": int(harvest_attempts),
            }

    alive = _alive_rows(sim)
    final_gates = storage.node_feedback_gate[alive, FEEDBACK_NODE].astype(np.float64)
    positive = final_gates > EPS; negative = final_gates < -EPS; zero = ~(positive | negative)
    learned = storage.node_learned_bias_delta[alive, HARVEST_NODE].astype(np.float64)
    end_feedback_accounting = asdict(sim.subject_vm.feedback_ingress_accounting)
    accounting_delta = {k: int(end_feedback_accounting[k]) - int(start_feedback_accounting.get(k, 0)) for k in end_feedback_accounting if isinstance(end_feedback_accounting[k], int)}

    return {
        "write_cut": bool(write_cut),
        "founders_zero_exact": founders_zero_exact,
        "feedback_ports_exact": feedback_ports_exact,
        "resource_budget_exact_every_tick": bool(resource_budget_exact),
        "total_births": int(sim.total_births), "total_deaths": int(sim.total_deaths),
        "neutral_parent_mutation_supply": _distribution(neutral_parent_mutation_gates),
        "all_birth_gate_distribution": _distribution(all_birth_gates),
        "final_alive_gate_distribution": _distribution(final_gates),
        "final_alive": int(alive.size),
        "final_positive_alive": int(np.count_nonzero(positive)),
        "final_negative_alive": int(np.count_nonzero(negative)),
        "final_zero_alive": int(np.count_nonzero(zero)),
        "final_positive_mean_harvest_learned_bias": float(np.mean(learned[positive])) if np.any(positive) else 0.0,
        "final_negative_mean_harvest_learned_bias": float(np.mean(learned[negative])) if np.any(negative) else 0.0,
        "final_zero_mean_harvest_learned_bias": float(np.mean(learned[zero])) if np.any(zero) else 0.0,
        "harvest_attempts": int(harvest_attempts), "harvest_successes": int(harvest_successes),
        "plasticity_cost_energy_audit": float(plasticity_cost_energy),
        "feedback_ingress_accounting_delta": accounting_delta,
        "birth_records": birth_records,
        "snapshots": snapshots,
        "action_trajectory_fingerprint": action_hasher.hexdigest(),
    }


def _run_source(config: str, seed: int, p: Parameters) -> dict[str, Any]:
    p.validate()
    intact = _run_arm(config, seed=int(seed), p=p, write_cut=False)
    cut = _run_arm(config, seed=int(seed), p=p, write_cut=True)
    combined = hashlib.sha256((intact["action_trajectory_fingerprint"] + cut["action_trajectory_fingerprint"]).encode()).hexdigest()
    return {
        "schema": RECORD_SCHEMA, "seed": int(seed), "arms": {"mutation-intact": intact, "mutation-write-cut": cut},
        "subject_path_uses_scalar_reward": False,
        "subject_path_uses_attribution_selector": False,
        "subject_path_uses_a7_or_causal_resolver": False,
        "subject_path_uses_candidate_credit_field": False,
        "subject_path_uses_bespoke_write": False,
        "founder_value_gate_is_staged": False,
        "ordinary_birth_mutation_is_only_nonzero_value_source": True,
        "write_cut_after_ordinary_update_and_cost": True,
        "static_harvest_opportunity_is_not_context_generalization": True,
        "action_trajectory_fingerprint": combined,
    }


def _worker(job: tuple[str, int, Parameters]) -> dict[str, Any]:
    return _run_source(job[0], int(job[1]), job[2])


def _scientific_payload(report: dict[str, Any]) -> dict[str, Any]:
    payload = dict(report); payload.pop("execution", None); payload.pop("study_sha256", None); return payload


def run(config: str | Path, output: str | Path, *, parameters: Parameters = Parameters(), max_workers: int = 1, target_identity: dict[str, Any] | None = None, overwrite: bool = False) -> dict[str, Any]:
    parameters.validate()
    if not 1 <= int(max_workers) <= len(parameters.seeds):
        raise ValueError("SG-11G3 max_workers must be within source count")
    config_path = Path(config).resolve(); output_root = Path(output).resolve()
    if output_root.exists():
        if not overwrite: raise FileExistsError(output_root)
        import shutil; shutil.rmtree(output_root)
    output_root.mkdir(parents=True)
    jobs = [(str(config_path), int(seed), parameters) for seed in parameters.seeds]
    if int(max_workers) == 1:
        records = [_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=min(int(max_workers), len(jobs)), mp_context=mp.get_context("spawn")) as pool:
            records = list(pool.map(_worker, jobs))
    report = {
        "schema": STUDY_SCHEMA, "project_version": __version__, "config": config_path.name,
        "config_file_sha256": _sha256_file(config_path), "parameters": asdict(parameters),
        "target_identity": target_identity, "records": records, "execution": {"max_workers": int(max_workers)},
    }
    report["study_sha256"] = _canonical_sha256(_scientific_payload(report))
    _write_json(output_root / "study_report.json", report)
    return report


def _parameters_from_target(target_path: str | Path, config_path: Path) -> tuple[Parameters, dict[str, Any]]:
    path = Path(target_path).resolve(); target = json.loads(path.read_text(encoding="utf-8"))
    if target.get("schema") != TARGET_SCHEMA or target.get("status") != "PREREGISTERED":
        raise ValueError("SG-11G3 target is not a preregistered compatible target")
    if target.get("experiment_source_sha256") != _sha256_file(Path(__file__).resolve()):
        raise ValueError("SG-11G3 experiment source does not match preregistered target")
    if target.get("config_file") != config_path.name or target.get("config_file_sha256") != _sha256_file(config_path):
        raise ValueError("SG-11G3 config does not match preregistered target")
    raw = dict(target.get("parameters", {})); raw["seeds"] = tuple(int(v) for v in target.get("formal_seeds", ()))
    p = Parameters(**raw); p.validate()
    if any(seed in DEVELOPMENT_SEEDS for seed in p.seeds): raise ValueError("SG-11G3 formal target reuses a development seed")
    return p, {"target_file": path.name, "target_file_sha256": _sha256_file(path), "target_schema": TARGET_SCHEMA}


def main() -> None:
    parser = argparse.ArgumentParser(); parser.add_argument("--config", default=BASE_CONFIG); parser.add_argument("--target"); parser.add_argument("--seeds", nargs="+", type=int); parser.add_argument("--output", required=True); parser.add_argument("--max-workers", type=int, default=1); parser.add_argument("--overwrite", action="store_true"); args = parser.parse_args()
    if args.target and args.seeds: raise ValueError("SG-11G3 --target and --seeds are mutually exclusive")
    config_path = Path(args.config).resolve(); target_identity = None
    if args.target: parameters, target_identity = _parameters_from_target(args.target, config_path)
    else: parameters = Parameters(seeds=tuple(args.seeds) if args.seeds else DEVELOPMENT_SEEDS)
    report = run(config_path, args.output, parameters=parameters, max_workers=args.max_workers, target_identity=target_identity, overwrite=args.overwrite)
    print(json.dumps({"study_sha256": report["study_sha256"], "records": len(report["records"])}, indent=2))


if __name__ == "__main__": main()
