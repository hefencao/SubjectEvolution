"""SG-15 multi-opportunity graph-owned value-system formation study.

SG-14 established that graph-owned modulation readout signs can be selected
across several Objective-Fact coordinates, but both useful coordinates came
from one static HARVEST opportunity.  SG-15 separates two ordinary world
owners:

* HARVEST success exposes resource-delta[0];
* accepted REPRODUCE exposes its ordinary positive resolution energy-cost fact
  while ordinary birth commit supplies the lifecycle consequence.

A controlled-value middleware stages positive readout gates only to diagnose
that both feedback-learning paths are healthy.  The de-novo arms start every
readout gate at zero; ordinary graph birth mutation is the only source of
nonzero readout ownership.  Objective facts do not encode good/bad and no
correct-Action, reward, phase, oracle, or observer value is written back.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import multiprocessing as mp

import numpy as np

from ..cfg import load_config, validate_config
from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm import OP_LINEAR, SubjectVMThoughtEventConfig
from ..subject_vm.config import (
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
    SubjectVMTopologyEvolutionConfig,
)
from ..subject_vm.storage import LOCAL_ELIGIBILITY_FLAG
from ..subject_vm.trace import OBJECTIVE_EVENT_DELTA_NAMES
from .subject_vm_de_novo_static_value_selection_g3 import (
    _alive_rows,
    _fixed_global_resource_budget,
    _row_by_entity_id,
)
from .subject_vm_unified_graph_delayed_learning_g0 import (
    Parameters as G0Parameters,
    _clear_graph,
    _subject_vm_config,
)

SCHEMA = "se-subject-vm-multiopportunity-value-system-sg15-study-v1"
TARGET_SCHEMA = "se-subject-vm-multiopportunity-value-system-sg15-target-v1"
ASSESSMENT_SCHEMA = "se-subject-vm-multiopportunity-value-system-sg15-assessment-v1"
ARM_SCHEMA = "se-subject-vm-multiopportunity-value-system-sg15-arm-v1"
SOURCE_SCHEMA = "se-subject-vm-multiopportunity-value-system-sg15-source-v1"
BASE_CONFIG = "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"
DEVELOPMENT_SEEDS = (26001, 26002)
ARMS = (
    "controlled-value-intact",
    "controlled-value-write-cut",
    "de-novo-intact",
    "de-novo-write-cut",
)

HARVEST_NODE = 8
REPRODUCE_NODE = 9
ACQUISITION_NODE = 11
REPRODUCTION_NODE = 12
DISTRACTOR_NODE = 13
READOUT_NODES = (ACQUISITION_NODE, REPRODUCTION_NODE, DISTRACTOR_NODE)
# FB-I1 values = 8 Action one-hot coordinates followed by the 21 objective facts.
ACQUISITION_FACT_INDEX = len(OBJECTIVE_EVENT_DELTA_NAMES)  # resolution_resource_delta[0]
REPRODUCTION_FACT_INDEX = len(OBJECTIVE_EVENT_DELTA_NAMES) + 8  # after 4 resource + 4 internal: energy_cost
DISTRACTOR_FACT_INDEX = 7  # objective_delta.information_store, zero in this fixture
ACQUISITION_PORT = 8 + ACQUISITION_FACT_INDEX
REPRODUCTION_PORT = 8 + REPRODUCTION_FACT_INDEX
DISTRACTOR_PORT = 8 + DISTRACTOR_FACT_INDEX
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
    maintenance_cost: float = 0.04
    initial_energy: float = 3.2
    max_energy: float = 5.0
    initial_fertility: float = 0.5
    reproduction_threshold: float = 2.8
    reproduction_cost: float = 1.4
    feedback_signal_gate: float = 8.0
    controlled_readout_gate: float = 1.0
    mutation_gate_std: float = 12.0
    mutation_gate_min: float = -12.0
    mutation_gate_max: float = 12.0

    def validate(self) -> None:
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("SG-15 seeds must be nonempty and unique")
        if (self.founders, self.max_entities, self.horizon_ticks) != (48, 384, 300):
            raise ValueError("SG-15 population/horizon contract changed")
        if (self.grid_x, self.grid_y) != (2, 2):
            raise ValueError("SG-15 world grid changed")
        if (self.energy_budget_per_tick, self.fertility_budget_per_tick) != (5.6, 2.8):
            raise ValueError("SG-15 material budget changed")
        if (self.maintenance_cost, self.initial_energy, self.max_energy, self.initial_fertility) != (0.04, 3.2, 5.0, 0.5):
            raise ValueError("SG-15 lifecycle state changed")
        if (self.reproduction_threshold, self.reproduction_cost) != (2.8, 1.4):
            raise ValueError("SG-15 reproduction contract changed")
        if self.feedback_signal_gate != 8.0 or self.controlled_readout_gate != 1.0:
            raise ValueError("SG-15 controlled middleware contract changed")
        if (self.mutation_gate_std, self.mutation_gate_min, self.mutation_gate_max) != (12.0, -12.0, 12.0):
            raise ValueError("SG-15 modulation mutation contract changed")


def _topology_evolution(p: Parameters, *, enabled: bool) -> SubjectVMTopologyEvolutionConfig:
    if not enabled:
        return SubjectVMTopologyEvolutionConfig()
    return SubjectVMTopologyEvolutionConfig(
        schema=SUBJECT_VM_TOPOLOGY_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=1.0,
        node_modulation_probability=1.0,
        gate_mutation_std=p.mutation_gate_std,
        gate_min=p.mutation_gate_min,
        gate_max=p.mutation_gate_max,
        bandwidth_mutation_std=0.25,
        bandwidth_min=0.25,
        bandwidth_max=1.0,
        max_activation_phase=1,
        max_expressed_nodes=16,
        max_expressed_edges=5,
        birth_mutation_base_cost_units=0,
        birth_mutation_per_field_cost_units=0,
    )


def _configured_world(base: Any, *, seed: int, p: Parameters, evolve_readout: bool) -> Any:
    g0 = _subject_vm_config(base, G0Parameters(), "intact")
    subject_vm = replace(
        g0,
        thought_event=SubjectVMThoughtEventConfig(),
        feedback_ingress=replace(g0.feedback_ingress, max_ingress_paths=3),
        feedback_plasticity=replace(
            g0.feedback_plasticity,
            modulation_readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
        ),
        topology_evolution=_topology_evolution(p, enabled=evolve_readout),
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


def _configure_graph(sim: Simulation, rows: np.ndarray, p: Parameters, *, controlled_value: bool) -> None:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SG-15 requires Subject VM storage")
    rows = np.asarray(rows, dtype=np.int32)
    _clear_graph(storage, rows)

    for node, action in ((HARVEST_NODE, Action.HARVEST), (REPRODUCE_NODE, Action.REPRODUCE)):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, node] = np.uint16(0)
        storage.node_output_port[rows, node] = np.int16(int(action))
        storage.node_output_gate[rows, node] = np.float32(4.0)
        storage.node_eligibility_gate[rows, node] = np.float32(1.0)
        storage.node_plasticity_flags[rows, node] = np.uint8(LOCAL_ELIGIBILITY_FLAG)

    for node, port in zip(READOUT_NODES, (ACQUISITION_PORT, REPRODUCTION_PORT, DISTRACTOR_PORT), strict=True):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, node] = np.uint16(0)
        storage.node_feedback_port[rows, node] = np.int16(port)
        storage.node_feedback_gate[rows, node] = np.float32(p.feedback_signal_gate)
        storage.node_modulation_gate[rows, node] = np.float32(0.0)

    if controlled_value:
        storage.node_modulation_gate[rows, ACQUISITION_NODE] = np.float32(p.controlled_readout_gate)
        storage.node_modulation_gate[rows, REPRODUCTION_NODE] = np.float32(p.controlled_readout_gate)
    storage.validate_internal()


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


def _axis_distribution(vectors: list[tuple[float, float, float]], axis: int) -> dict[str, Any]:
    return _distribution([v[axis] for v in vectors])


def _joint_distribution(vectors: list[tuple[float, float, float]]) -> dict[str, Any]:
    arr = np.asarray(vectors, dtype=np.float64)
    if arr.size == 0:
        return {"count": 0, "both_nonzero": 0, "joint_positive": 0, "joint_positive_fraction_both_nonzero": 0.0}
    both = (np.abs(arr[:, 0]) > EPS) & (np.abs(arr[:, 1]) > EPS)
    jp = both & (arr[:, 0] > EPS) & (arr[:, 1] > EPS)
    return {
        "count": int(arr.shape[0]),
        "both_nonzero": int(np.count_nonzero(both)),
        "joint_positive": int(np.count_nonzero(jp)),
        "joint_positive_fraction_both_nonzero": float(np.count_nonzero(jp) / np.count_nonzero(both)) if np.any(both) else 0.0,
    }


def _arm_flags(arm: str) -> tuple[bool, bool, bool]:
    if arm not in ARMS:
        raise ValueError(f"unknown SG-15 arm {arm!r}")
    controlled = arm.startswith("controlled-value-")
    write_cut = arm.endswith("write-cut")
    return controlled, (not controlled), write_cut


def _run_arm(*, seed: int, p: Parameters, arm: str) -> dict[str, Any]:
    controlled_value, evolve_readout, write_cut = _arm_flags(arm)
    base = load_config(BASE_CONFIG)
    cfg = _configured_world(base, seed=seed, p=p, evolve_readout=evolve_readout)
    sim = Simulation(cfg, Path("/tmp") / f"sg15-{seed}-{arm}", backend="cpu")
    sim.freeze_genotype = True
    initial = _alive_rows(sim)
    sim.entities.genotype[initial] = np.float32(0.0)
    sim.entities.energy[initial] = np.float32(p.initial_energy)
    sim.entities.integrity[initial] = np.float32(1.0)
    sim.entities.fertility[initial] = np.float32(p.initial_fertility)
    sim.entities.x[initial] = np.float32(0.5)
    sim.entities.y[initial] = np.float32(0.5)
    _configure_graph(sim, initial, p, controlled_value=controlled_value)
    storage = sim.subject_vm.storage
    assert storage is not None

    founder_vectors = [_gate_vector(storage, int(row)) for row in initial.tolist()]
    neutral_parent_supply: dict[str, list[float]] = {"acquisition": [], "reproduction": [], "distractor": []}
    zero_locus_supply: dict[str, list[float]] = {"acquisition": [], "reproduction": [], "distractor": []}
    mutation_site_counts = {"acquisition": 0, "reproduction": 0, "distractor": 0, "other": 0}
    action_hasher = hashlib.sha256()
    harvest_attempts = harvest_successes = 0
    reproduce_attempts = reproduce_successes = 0
    resource_budget_exact = True
    distractor_nonzero_observations = 0
    distractor_observations = 0

    for tick in range(p.horizon_ticks):
        sim.tick = int(tick)
        resource_budget_exact &= bool(_fixed_global_resource_budget(sim, p))
        before = {
            int(sim.entities.entity_id[row]): (_gate_vector(storage, int(row)), int(sim.entities.generation[row]))
            for row in _alive_rows(sim).tolist()
        }
        sim.step()

        intents = sim.last_intents
        resolutions = sim.last_resolutions
        if intents is not None:
            actors = np.asarray(intents.carrier_index, dtype=np.int32)
            actions = np.asarray(intents.action, dtype=np.int16)
            actor_ids = np.asarray(sim.entities.entity_id[actors], dtype=np.uint64)
            action_hasher.update(actor_ids.tobytes()); action_hasher.update(actions.tobytes())
            success = np.asarray(resolutions.success, dtype=bool) if resolutions is not None else np.zeros(actions.size, dtype=bool)
            harvesting = actions == int(Action.HARVEST)
            reproducing = actions == int(Action.REPRODUCE)
            harvest_attempts += int(np.count_nonzero(harvesting))
            harvest_successes += int(np.count_nonzero(harvesting & success))
            reproduce_attempts += int(np.count_nonzero(reproducing))
            reproduce_successes += int(np.count_nonzero(reproducing & success))

        # Observer-only audit of the frozen information-store distractor.
        alive_now = _alive_rows(sim)
        if alive_now.size:
            distractor_observations += int(alive_now.size)
            vals = np.asarray(storage.feedback_fact[alive_now, DISTRACTOR_FACT_INDEX], dtype=np.float32)
            distractor_nonzero_observations += int(np.count_nonzero(np.abs(vals) > EPS))

        row_by_id = _row_by_entity_id(sim)
        plan = sim.last_birth_allocation
        for parent_id, child_id in zip(
            np.asarray(plan.requests.parent_entity_ids, dtype=np.uint64).tolist(),
            np.asarray(plan.offspring_entity_ids, dtype=np.uint64).tolist(),
            strict=True,
        ):
            parent_vector, _ = before[int(parent_id)]
            row = row_by_id.get(int(child_id))
            if row is None:
                raise RuntimeError("SG-15 newborn missing after ordinary birth commit")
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
            alive = _alive_rows(sim)
            storage.node_learned_bias_delta[alive] = np.float32(0.0)
            storage.edge_learned_forward_gate_delta[alive] = np.float32(0.0)

    alive = _alive_rows(sim)
    vectors = [_gate_vector(storage, int(row)) for row in alive.tolist()]
    harvest_learned = storage.node_learned_bias_delta[alive, HARVEST_NODE].astype(np.float64)
    reproduce_learned = storage.node_learned_bias_delta[alive, REPRODUCE_NODE].astype(np.float64)
    arr = np.asarray(vectors, dtype=np.float64) if vectors else np.empty((0, 3), dtype=np.float64)
    joint_positive = (arr[:, 0] > EPS) & (arr[:, 1] > EPS) if arr.size else np.zeros(0, dtype=bool)
    return {
        "schema": ARM_SCHEMA,
        "seed": int(seed),
        "arm": arm,
        "controlled_value": bool(controlled_value),
        "evolve_readout": bool(evolve_readout),
        "write_cut": bool(write_cut),
        "founder_gate_vectors": founder_vectors[:4],
        "resource_budget_exact_every_tick": bool(resource_budget_exact),
        "final_alive": int(alive.size),
        "total_births": int(sim.total_births),
        "total_deaths": int(sim.total_deaths),
        "harvest_attempts": int(harvest_attempts),
        "harvest_successes": int(harvest_successes),
        "reproduce_attempts": int(reproduce_attempts),
        "reproduce_successes": int(reproduce_successes),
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


def _run_source(seed: int, p: Parameters) -> dict[str, Any]:
    return {"schema": SOURCE_SCHEMA, "seed": int(seed), "arms": {arm: _run_arm(seed=seed, p=p, arm=arm) for arm in ARMS}}


def _worker(job: tuple[int, Parameters]) -> dict[str, Any]:
    return _run_source(int(job[0]), job[1])


def run(*, seeds: tuple[int, ...] = DEVELOPMENT_SEEDS, output: str | Path | None = None, max_workers: int = 1) -> dict[str, Any]:
    p = Parameters(seeds=seeds); p.validate()
    if not 1 <= int(max_workers) <= len(seeds):
        raise ValueError("SG-15 max_workers must be within source count")
    jobs = [(int(seed), p) for seed in seeds]
    if int(max_workers) == 1:
        records = [_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(max_workers=int(max_workers), mp_context=mp.get_context("spawn")) as pool:
            records = list(pool.map(_worker, jobs))
    report = {
        "schema": SCHEMA,
        "parameters": asdict(p),
        "records": records,
        "execution": {"max_workers": int(max_workers)},
        "controlled_value_middleware_is_final_authority": False,
        "objective_fact_encodes_good_bad": False,
        "de_novo_founder_modulation_gates_zero": True,
        "de_novo_nonzero_readout_source": "ordinary generic topology birth mutation only",
        "opportunities": {
            "acquisition": "ordinary HARVEST success -> resolution_resource_delta[0]",
            "reproduction": "accepted ordinary REPRODUCE -> resolution_energy_cost + ordinary birth commit",
        },
        "claim_scope": "multi-opportunity graph-owned value-system formation; not yet context-dependent value reversal",
    }
    if output is not None:
        path = Path(output); path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def assemble_source(*, seed: int, arm_dir: str | Path, output: str | Path | None = None) -> dict[str, Any]:
    root = Path(arm_dir)
    arms: dict[str, Any] = {}
    for arm in ARMS:
        path = root / f"seed_{int(seed)}__{arm}.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        if payload.get("schema") != ARM_SCHEMA or int(payload.get("seed", -1)) != int(seed) or payload.get("arm") != arm:
            raise ValueError(f"SG-15 arm shard identity mismatch: {path}")
        arms[arm] = payload
    source = {"schema": SOURCE_SCHEMA, "seed": int(seed), "arms": arms}
    if output is not None:
        path = Path(output); path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(source, ensure_ascii=False, indent=2), encoding="utf-8")
    return source


def assemble_report(*, seeds: tuple[int, ...], source_dir: str | Path, output: str | Path | None = None) -> dict[str, Any]:
    root = Path(source_dir); p = Parameters(seeds=seeds); p.validate()
    records = []
    for seed in seeds:
        path = root / f"source_{int(seed)}.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        if payload.get("schema") != SOURCE_SCHEMA or int(payload.get("seed", -1)) != int(seed):
            raise ValueError(f"SG-15 source shard identity mismatch: {path}")
        records.append(payload)
    if len({int(r["seed"]) for r in records}) != len(seeds):
        raise ValueError("SG-15 source assembly contains duplicate seeds")
    report = {
        "schema": SCHEMA,
        "parameters": asdict(p),
        "records": records,
        "execution": {"mode": "strict-source-shard-assembly"},
        "controlled_value_middleware_is_final_authority": False,
        "objective_fact_encodes_good_bad": False,
        "de_novo_founder_modulation_gates_zero": True,
        "de_novo_nonzero_readout_source": "ordinary generic topology birth mutation only",
        "claim_scope": "multi-opportunity graph-owned value-system formation; not yet context-dependent value reversal",
    }
    if output is not None:
        path = Path(output); path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def assess(report: dict[str, Any], qualification: dict[str, Any]) -> dict[str, Any]:
    rows = []
    for record in report["records"]:
        arms = record["arms"]
        health = arms["controlled-value-intact"]; health_cut = arms["controlled-value-write-cut"]
        intact = arms["de-novo-intact"]; cut = arms["de-novo-write-cut"]
        acq_supply = intact["zero_locus_mutation_supply"]["acquisition"]
        rep_supply = intact["zero_locus_mutation_supply"]["reproduction"]
        acq_final = intact["final_acquisition_readout"]; rep_final = intact["final_reproduction_readout"]
        cut_acq = cut["final_acquisition_readout"]; cut_rep = cut["final_reproduction_readout"]
        joint = intact["final_joint_readout"]; cut_joint = cut["final_joint_readout"]
        harvest_ratio = float(health["harvest_attempts"]) / max(1.0, float(health_cut["harvest_attempts"]))
        reproduce_ratio = float(health["reproduce_successes"]) / max(1.0, float(health_cut["reproduce_successes"]))
        health_ok = bool(
            health["resource_budget_exact_every_tick"] and health_cut["resource_budget_exact_every_tick"]
            and float(health["final_mean_harvest_learned_bias"]) >= float(qualification["minimum_controlled_harvest_learned_bias"])
            and float(health["final_mean_reproduce_learned_bias"]) >= float(qualification["minimum_controlled_reproduce_learned_bias"])
            and abs(float(health_cut["final_mean_harvest_learned_bias"])) <= float(qualification["write_cut_learned_bias_abs_max"])
            and abs(float(health_cut["final_mean_reproduce_learned_bias"])) <= float(qualification["write_cut_learned_bias_abs_max"])
            and harvest_ratio >= float(qualification["minimum_controlled_harvest_ratio_over_cut"])
            and reproduce_ratio >= float(qualification["minimum_controlled_reproduce_success_ratio_over_cut"])
        )
        supply_ok = bool(
            int(acq_supply["count"]) >= int(qualification["minimum_axis_mutation_supply"])
            and int(rep_supply["count"]) >= int(qualification["minimum_axis_mutation_supply"])
            and int(acq_supply["positive"]) >= int(qualification["minimum_each_axis_sign"])
            and int(acq_supply["negative"]) >= int(qualification["minimum_each_axis_sign"])
            and int(rep_supply["positive"]) >= int(qualification["minimum_each_axis_sign"])
            and int(rep_supply["negative"]) >= int(qualification["minimum_each_axis_sign"])
        )
        acq_enrich = float(acq_final["positive_fraction_nonzero"]) - float(acq_supply["positive_fraction_nonzero"])
        rep_enrich = float(rep_final["positive_fraction_nonzero"]) - float(rep_supply["positive_fraction_nonzero"])
        cut_acq_enrich = float(cut_acq["positive_fraction_nonzero"]) - float(cut["zero_locus_mutation_supply"]["acquisition"]["positive_fraction_nonzero"])
        cut_rep_enrich = float(cut_rep["positive_fraction_nonzero"]) - float(cut["zero_locus_mutation_supply"]["reproduction"]["positive_fraction_nonzero"])
        joint_gap = float(joint["joint_positive_fraction_both_nonzero"]) - float(cut_joint["joint_positive_fraction_both_nonzero"])
        selection_ok = bool(
            supply_ok
            and float(acq_final["positive_fraction_nonzero"]) >= float(qualification["minimum_final_axis_positive_fraction"])
            and float(rep_final["positive_fraction_nonzero"]) >= float(qualification["minimum_final_axis_positive_fraction"])
            and acq_enrich >= float(qualification["minimum_axis_positive_enrichment"])
            and rep_enrich >= float(qualification["minimum_axis_positive_enrichment"])
            and (acq_enrich - cut_acq_enrich) >= float(qualification["minimum_axis_learning_specific_gap"])
            and (rep_enrich - cut_rep_enrich) >= float(qualification["minimum_axis_learning_specific_gap"])
            and int(joint["both_nonzero"]) >= int(qualification["minimum_joint_nonzero_survivors"])
            and float(joint["joint_positive_fraction_both_nonzero"]) >= float(qualification["minimum_joint_positive_fraction"])
            and joint_gap >= float(qualification["minimum_joint_learning_specific_gap"])
            and float(intact["final_joint_positive_mean_harvest_learned_bias"]) >= float(qualification["minimum_joint_positive_harvest_learned_bias"])
            and float(intact["final_joint_positive_mean_reproduce_learned_bias"]) >= float(qualification["minimum_joint_positive_reproduce_learned_bias"])
        )
        rows.append({
            "seed": int(record["seed"]),
            "controlled_value_health": health_ok,
            "axis_mutation_supply_ok": supply_ok,
            "multiopportunity_value_selection": selection_ok,
            "controlled_harvest_ratio_over_cut": harvest_ratio,
            "controlled_reproduce_success_ratio_over_cut": reproduce_ratio,
            "acquisition_supply_positive_fraction": float(acq_supply["positive_fraction_nonzero"]),
            "reproduction_supply_positive_fraction": float(rep_supply["positive_fraction_nonzero"]),
            "final_acquisition_positive_fraction": float(acq_final["positive_fraction_nonzero"]),
            "final_reproduction_positive_fraction": float(rep_final["positive_fraction_nonzero"]),
            "acquisition_positive_enrichment": acq_enrich,
            "reproduction_positive_enrichment": rep_enrich,
            "acquisition_learning_specific_gap": acq_enrich - cut_acq_enrich,
            "reproduction_learning_specific_gap": rep_enrich - cut_rep_enrich,
            "joint_nonzero_survivors": int(joint["both_nonzero"]),
            "joint_positive_fraction": float(joint["joint_positive_fraction_both_nonzero"]),
            "joint_learning_specific_gap": joint_gap,
        })
    required = int(qualification["required_qualified_sources"])
    health_count = sum(bool(r["controlled_value_health"]) for r in rows)
    selection_count = sum(bool(r["controlled_value_health"] and r["multiopportunity_value_selection"]) for r in rows)
    return {
        "schema": ASSESSMENT_SCHEMA,
        "sources": rows,
        "controlled_value_health_source_count": health_count,
        "qualified_selection_source_count": selection_count,
        "qualified": bool(health_count >= required and selection_count >= required),
        "required_qualified_sources": required,
        "claim": "multi-opportunity graph-owned value-system formation" if selection_count >= required else "NOT-QUALIFIED",
        "controlled_value_middleware_role": "diagnostic only; never final value authority",
    }


def _load_target(path: str | Path) -> dict[str, Any]:
    target = json.loads(Path(path).read_text(encoding="utf-8"))
    if target.get("schema") != TARGET_SCHEMA:
        raise ValueError("SG-15 target schema mismatch")
    return target


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command")
    runp = sub.add_parser("run")
    runp.add_argument("--output"); runp.add_argument("--assessment-output"); runp.add_argument("--target"); runp.add_argument("--max-workers", type=int, default=1); runp.add_argument("--seeds", nargs="+", type=int)
    armp = sub.add_parser("run-arm")
    armp.add_argument("--seed", type=int, required=True); armp.add_argument("--arm", choices=ARMS, required=True); armp.add_argument("--output", required=True)
    sourcep = sub.add_parser("assemble-source")
    sourcep.add_argument("--seed", type=int, required=True); sourcep.add_argument("--arm-dir", required=True); sourcep.add_argument("--output", required=True)
    reportp = sub.add_parser("assemble-report")
    reportp.add_argument("--target", required=True); reportp.add_argument("--source-dir", required=True); reportp.add_argument("--output", required=True); reportp.add_argument("--assessment-output", required=True)
    args = parser.parse_args()

    if args.command == "run-arm":
        p = Parameters(seeds=(int(args.seed),)); p.validate()
        payload = _run_arm(seed=int(args.seed), p=p, arm=args.arm)
        out = Path(args.output); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"seed": args.seed, "arm": args.arm, "final_alive": payload["final_alive"], "births": payload["total_births"]}, ensure_ascii=False))
        return
    if args.command == "assemble-source":
        payload = assemble_source(seed=int(args.seed), arm_dir=args.arm_dir, output=args.output); print(json.dumps({"seed": payload["seed"], "arms": sorted(payload["arms"])}, ensure_ascii=False)); return
    if args.command == "assemble-report":
        target = _load_target(args.target); seeds = tuple(int(v) for v in target["formal_seeds"])
        report = assemble_report(seeds=seeds, source_dir=args.source_dir, output=args.output)
        assessment = assess(report, dict(target["qualification"])); out = Path(args.assessment_output); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(json.dumps(assessment, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(assessment, ensure_ascii=False, indent=2)); return

    # default / run
    target = _load_target(args.target) if getattr(args, "target", None) else None
    seeds = tuple(int(v) for v in target["formal_seeds"]) if target else (tuple(args.seeds) if getattr(args, "seeds", None) else DEVELOPMENT_SEEDS)
    report = run(seeds=seeds, output=getattr(args, "output", None), max_workers=int(getattr(args, "max_workers", 1)))
    if target is not None:
        assessment = assess(report, dict(target["qualification"]));
        if args.assessment_output:
            path = Path(args.assessment_output); path.parent.mkdir(parents=True, exist_ok=True); path.write_text(json.dumps(assessment, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(assessment, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
