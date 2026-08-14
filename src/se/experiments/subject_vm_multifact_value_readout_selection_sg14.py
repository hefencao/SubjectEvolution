"""SG-14 multi-fact graph-owned value-readout selection development study.

This study deliberately separates two questions that must not be conflated:

1. controlled-value health: if a stable value interpretation is supplied as a
   diagnostic middleware, can the existing graph-native feedback/plasticity
   loop still convert it into useful HARVEST learning and lifecycle leverage?
2. value formation: starting from neutral graph-owned modulation readout gates,
   can ordinary birth mutation plus lifecycle selection enrich useful readout
   signs across more than one Objective-Fact dimension?

The controlled-value arms are diagnostics only.  They are not evidence of
endogenous value.  The de-novo arms contain no scalar reward, correct-Action
selector, result-conditioned mutation, or observer write-back.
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

SCHEMA = "se-subject-vm-multifact-value-readout-selection-sg14-study-v1"
TARGET_SCHEMA = "se-subject-vm-multifact-value-readout-selection-sg14-target-v1"
ASSESSMENT_SCHEMA = "se-subject-vm-multifact-value-readout-selection-sg14-assessment-v1"
BASE_CONFIG = "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"
DEVELOPMENT_SEEDS = (25001, 25002)

HARVEST_NODE = 9
RESOURCE0_NODE = 11
RESOURCE3_NODE = 12
DISTRACTOR_NODE = 13
READOUT_NODES = (RESOURCE0_NODE, RESOURCE3_NODE, DISTRACTOR_NODE)
# feedback ingress layout = 8 Action one-hot coordinates, then objective facts.
RESOURCE0_FACT_INDEX = len(OBJECTIVE_EVENT_DELTA_NAMES)
RESOURCE3_FACT_INDEX = len(OBJECTIVE_EVENT_DELTA_NAMES) + 3
DISTRACTOR_FACT_INDEX = 7  # objective_delta.information_store; zero in this fixture.
RESOURCE0_PORT = 8 + RESOURCE0_FACT_INDEX
RESOURCE3_PORT = 8 + RESOURCE3_FACT_INDEX
DISTRACTOR_PORT = 8 + DISTRACTOR_FACT_INDEX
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
    feedback_signal_gate: float = 8.0
    controlled_readout_gate: float = 1.0
    mutation_gate_std: float = 12.0
    mutation_gate_min: float = -12.0
    mutation_gate_max: float = 12.0

    def validate(self) -> None:
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("SG-14 development seeds must be nonempty and unique")
        if (self.founders, self.max_entities, self.horizon_ticks) != (48, 384, 240):
            raise ValueError("SG-14 development population/horizon contract changed")
        if (self.grid_x, self.grid_y) != (2, 2):
            raise ValueError("SG-14 world grid changed")
        if (self.energy_budget_per_tick, self.fertility_budget_per_tick) != (4.8, 2.4):
            raise ValueError("SG-14 static material budget changed")
        if self.feedback_signal_gate != 8.0 or self.controlled_readout_gate != 1.0:
            raise ValueError("SG-14 controlled-value diagnostic contract changed")
        if (self.mutation_gate_std, self.mutation_gate_min, self.mutation_gate_max) != (12.0, -12.0, 12.0):
            raise ValueError("SG-14 modulation mutation contract changed")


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
        raise RuntimeError("SG-14 requires Subject VM storage")
    rows = np.asarray(rows, dtype=np.int32)
    _clear_graph(storage, rows)

    storage.node_expressed[rows, HARVEST_NODE] = True
    storage.node_operator_id[rows, HARVEST_NODE] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, HARVEST_NODE] = np.uint16(0)
    storage.node_output_port[rows, HARVEST_NODE] = np.int16(int(Action.HARVEST))
    storage.node_output_gate[rows, HARVEST_NODE] = np.float32(4.0)
    storage.node_eligibility_gate[rows, HARVEST_NODE] = np.float32(1.0)
    storage.node_plasticity_flags[rows, HARVEST_NODE] = np.uint8(LOCAL_ELIGIBILITY_FLAG)

    for node, port in zip(READOUT_NODES, (RESOURCE0_PORT, RESOURCE3_PORT, DISTRACTOR_PORT), strict=True):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, node] = np.uint16(0)
        storage.node_feedback_port[rows, node] = np.int16(port)
        storage.node_feedback_gate[rows, node] = np.float32(p.feedback_signal_gate)
        storage.node_modulation_gate[rows, node] = np.float32(0.0)

    if controlled_value:
        storage.node_modulation_gate[rows, RESOURCE0_NODE] = np.float32(p.controlled_readout_gate)
        storage.node_modulation_gate[rows, RESOURCE3_NODE] = np.float32(p.controlled_readout_gate)
        storage.node_modulation_gate[rows, DISTRACTOR_NODE] = np.float32(0.0)
    storage.validate_internal()


def _gate_vector(storage: Any, row: int) -> tuple[float, float, float]:
    return tuple(float(storage.node_modulation_gate[row, node]) for node in READOUT_NODES)  # type: ignore[return-value]


def _useful_score(vector: tuple[float, float, float]) -> float:
    return float(vector[0] + vector[1])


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


def _run_arm(*, seed: int, p: Parameters, controlled_value: bool, evolve_readout: bool, write_cut: bool) -> dict[str, Any]:
    base = load_config(BASE_CONFIG)
    cfg = _configured_world(base, seed=seed, p=p, evolve_readout=evolve_readout)
    label = ("controlled" if controlled_value else "de-novo") + ("-cut" if write_cut else "-intact")
    sim = Simulation(cfg, Path("/tmp") / f"sg14-{seed}-{label}", backend="cpu")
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
    neutral_parent_useful_supply: list[float] = []
    neutral_parent_distractor_supply: list[float] = []
    birth_site_counts = {"resource0": 0, "resource3": 0, "distractor": 0, "other": 0}
    action_hasher = hashlib.sha256()
    harvest_attempts = 0
    harvest_successes = 0
    resource_budget_exact = True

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
            harvesting = actions == int(Action.HARVEST)
            harvest_attempts += int(np.count_nonzero(harvesting))
            if resolutions is not None:
                success = np.asarray(resolutions.success, dtype=bool)
                harvest_successes += int(np.count_nonzero(harvesting & success))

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
                raise RuntimeError("SG-14 newborn missing after ordinary birth commit")
            child_vector = _gate_vector(storage, row)
            if all(abs(v) <= EPS for v in parent_vector):
                diffs = np.asarray(child_vector, dtype=np.float64) - np.asarray(parent_vector, dtype=np.float64)
                changed = np.flatnonzero(np.abs(diffs) > EPS)
                if changed.size == 1:
                    idx = int(changed[0])
                    if idx == 0:
                        birth_site_counts["resource0"] += 1
                        neutral_parent_useful_supply.append(float(child_vector[0]))
                    elif idx == 1:
                        birth_site_counts["resource3"] += 1
                        neutral_parent_useful_supply.append(float(child_vector[1]))
                    else:
                        birth_site_counts["distractor"] += 1
                        neutral_parent_distractor_supply.append(float(child_vector[2]))
                elif changed.size:
                    birth_site_counts["other"] += 1

        if write_cut:
            alive = _alive_rows(sim)
            storage.node_learned_bias_delta[alive] = np.float32(0.0)
            storage.edge_learned_forward_gate_delta[alive] = np.float32(0.0)

    alive = _alive_rows(sim)
    vectors = [_gate_vector(storage, int(row)) for row in alive.tolist()]
    useful_scores = np.asarray([_useful_score(v) for v in vectors], dtype=np.float64)
    distractor = np.asarray([v[2] for v in vectors], dtype=np.float64)
    learned = storage.node_learned_bias_delta[alive, HARVEST_NODE].astype(np.float64)
    return {
        "label": label,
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
        "neutral_parent_useful_mutation_supply": _distribution(neutral_parent_useful_supply),
        "neutral_parent_distractor_mutation_supply": _distribution(neutral_parent_distractor_supply),
        "neutral_parent_mutation_site_counts": birth_site_counts,
        "final_useful_readout_score": _distribution(useful_scores),
        "final_distractor_readout": _distribution(distractor),
        "final_mean_harvest_learned_bias": float(np.mean(learned)) if learned.size else 0.0,
        "final_positive_useful_mean_harvest_learned_bias": float(np.mean(learned[useful_scores > EPS])) if np.any(useful_scores > EPS) else 0.0,
        "action_trajectory_fingerprint": action_hasher.hexdigest(),
    }


def _run_source(seed: int, p: Parameters) -> dict[str, Any]:
    arms = {
        "controlled-value-intact": _run_arm(seed=seed, p=p, controlled_value=True, evolve_readout=False, write_cut=False),
        "controlled-value-write-cut": _run_arm(seed=seed, p=p, controlled_value=True, evolve_readout=False, write_cut=True),
        "de-novo-intact": _run_arm(seed=seed, p=p, controlled_value=False, evolve_readout=True, write_cut=False),
        "de-novo-write-cut": _run_arm(seed=seed, p=p, controlled_value=False, evolve_readout=True, write_cut=True),
    }
    return {"seed": int(seed), "arms": arms}


def _worker(job: tuple[int, Parameters]) -> dict[str, Any]:
    return _run_source(int(job[0]), job[1])


def run(*, seeds: tuple[int, ...] = DEVELOPMENT_SEEDS, output: str | Path | None = None, max_workers: int = 1) -> dict[str, Any]:
    p = Parameters(seeds=seeds)
    p.validate()
    if not 1 <= int(max_workers) <= len(seeds):
        raise ValueError("SG-14 max_workers must be within source count")
    jobs = [(int(seed), p) for seed in p.seeds]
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
        "diagnostic_value_middleware_is_final_authority": False,
        "objective_fact_encodes_good_bad": False,
        "de_novo_founder_modulation_gates_zero": True,
        "de_novo_nonzero_readout_source": "ordinary generic topology birth mutation only",
        "claim_scope": "multi-fact graph-owned value-readout formation prerequisite; not context-generalized value",
    }
    if output is not None:
        path = Path(output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def assess(report: dict[str, Any], qualification: dict[str, Any]) -> dict[str, Any]:
    rows = []
    for record in report["records"]:
        arms = record["arms"]
        health = arms["controlled-value-intact"]
        health_cut = arms["controlled-value-write-cut"]
        intact = arms["de-novo-intact"]
        cut = arms["de-novo-write-cut"]
        supply = intact["neutral_parent_useful_mutation_supply"]
        cut_supply = cut["neutral_parent_useful_mutation_supply"]
        final = intact["final_useful_readout_score"]
        cut_final = cut["final_useful_readout_score"]
        health_ratio = float(health["harvest_attempts"]) / max(1.0, float(health_cut["harvest_attempts"]))
        enrichment = float(final["positive_fraction_nonzero"]) - float(supply["positive_fraction_nonzero"])
        cut_enrichment = float(cut_final["positive_fraction_nonzero"]) - float(cut_supply["positive_fraction_nonzero"])
        gap = enrichment - cut_enrichment
        source_health = bool(
            health["resource_budget_exact_every_tick"]
            and health_cut["resource_budget_exact_every_tick"]
            and float(health["final_mean_harvest_learned_bias"]) >= float(qualification["minimum_controlled_learned_bias"])
            and abs(float(health_cut["final_mean_harvest_learned_bias"])) <= float(qualification["write_cut_learned_bias_abs_max"])
            and health_ratio >= float(qualification["minimum_controlled_harvest_ratio_over_cut"])
        )
        supply_ok = bool(
            int(supply["count"]) >= int(qualification["minimum_useful_mutation_supply"])
            and int(supply["positive"]) >= int(qualification["minimum_each_useful_sign"])
            and int(supply["negative"]) >= int(qualification["minimum_each_useful_sign"])
        )
        selection = bool(
            supply_ok
            and float(final["positive_fraction_nonzero"]) >= float(qualification["minimum_final_useful_positive_fraction"])
            and enrichment >= float(qualification["minimum_useful_positive_enrichment"])
            and gap >= float(qualification["minimum_learning_specific_enrichment_gap"])
            and float(intact["final_positive_useful_mean_harvest_learned_bias"]) >= float(qualification["minimum_positive_useful_learned_bias"])
        )
        rows.append({
            "seed": int(record["seed"]),
            "controlled_value_health": source_health,
            "useful_mutation_supply_ok": supply_ok,
            "value_readout_selection": selection,
            "controlled_harvest_ratio_over_cut": health_ratio,
            "useful_supply_positive_fraction": float(supply["positive_fraction_nonzero"]),
            "final_useful_positive_fraction": float(final["positive_fraction_nonzero"]),
            "useful_positive_enrichment": enrichment,
            "write_cut_useful_positive_enrichment": cut_enrichment,
            "learning_specific_enrichment_gap": gap,
            "distractor_supply_positive_fraction": float(intact["neutral_parent_distractor_mutation_supply"]["positive_fraction_nonzero"]),
            "final_distractor_positive_fraction": float(intact["final_distractor_readout"]["positive_fraction_nonzero"]),
        })
    required = int(qualification["required_qualified_sources"])
    health_count = sum(bool(r["controlled_value_health"]) for r in rows)
    selection_count = sum(bool(r["controlled_value_health"] and r["value_readout_selection"]) for r in rows)
    return {
        "schema": ASSESSMENT_SCHEMA,
        "sources": rows,
        "controlled_value_health_source_count": health_count,
        "qualified_selection_source_count": selection_count,
        "qualified": bool(health_count >= required and selection_count >= required),
        "required_qualified_sources": required,
        "claim": "multi-fact graph-owned value-readout selection" if selection_count >= required else "NOT-QUALIFIED",
        "controlled_value_middleware_role": "diagnostic only; never final value authority",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output")
    parser.add_argument("--assessment-output")
    parser.add_argument("--target")
    parser.add_argument("--max-workers", type=int, default=1)
    parser.add_argument("--seeds", nargs="+", type=int)
    args = parser.parse_args()
    qualification = None
    if args.target:
        target = json.loads(Path(args.target).read_text(encoding="utf-8"))
        if target.get("schema") != TARGET_SCHEMA:
            raise ValueError("SG-14 target schema mismatch")
        seeds = tuple(int(v) for v in target["formal_seeds"])
        qualification = dict(target["qualification"])
    else:
        seeds = tuple(args.seeds) if args.seeds else DEVELOPMENT_SEEDS
    report = run(seeds=seeds, output=args.output, max_workers=args.max_workers)
    if qualification is not None:
        assessment = assess(report, qualification)
        if args.assessment_output:
            path = Path(args.assessment_output); path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(assessment, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(assessment, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
