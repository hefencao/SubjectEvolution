"""SG-11G2 controlled catalytic value->lifecycle selection bridge.

G2 follows the qualified G0 graph-native delayed-learning loop and G1 heritable
bidirectional feedback-interpretation locus.  It asks one narrower selection
question before any de-novo value evolution:

    if two inherited Subject-Graph value interpretations differ only by the sign
    of the existing FB-I1 resource-delta feedback gate, does ordinary lifetime
    graph plasticity convert that inherited sign into a reproducible objective
    resource / survival / reproduction difference under a fixed global material
    budget?

The environment helper supplies the same population-independent resource budget
on every tick.  HARVEST, resource commit, metabolism, reproduction, death,
FB-I1, sampled-policy eligibility, feedback plasticity, and Subject-Graph birth
inheritance all remain ordinary runtime owners.  There is no scalar reward,
causal selector, A7 authority, candidate field, or bespoke graph write.

The positive-write-cut cohort executes and pays for ordinary plasticity before
its acquired node/edge deltas are cleared after each world step.  This is a
component control for retained lifetime learning; its total cost need not equal
intact after behavior diverges.  G2 does not qualify context-generalized value
or de-novo evolution because the resource opportunity is intentionally static
and the two inherited signs are staged before the run.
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
from ..subject_vm import OP_LINEAR, SubjectVMThoughtEventConfig
from ..subject_vm.storage import LOCAL_ELIGIBILITY_FLAG
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_unified_graph_delayed_learning_g0 import (
    Parameters as G0Parameters,
    RESOURCE_DELTA_0_FEEDBACK_PORT,
    _clear_graph,
    _subject_vm_config,
)

STUDY_SCHEMA = "se-subject-vm-catalytic-value-lifecycle-bridge-g2-study-v1"
TARGET_SCHEMA = "se-subject-vm-catalytic-value-lifecycle-bridge-g2-target-v1"
RECORD_SCHEMA = "se-subject-vm-catalytic-value-lifecycle-bridge-g2-record-v1"
BASE_CONFIG = "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"
DEVELOPMENT_SEEDS = (18001, 18002)
COHORTS = ("positive-intact", "positive-write-cut", "negative-intact")
FEEDBACK_NODE = 11
HARVEST_NODE = 9
VALUE_GATE_MAGNITUDE = 8.0


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    founders_per_cohort: int = 12
    max_entities: int = 256
    horizon_ticks: int = 180
    grid_x: int = 2
    grid_y: int = 2
    energy_budget_per_tick: float = 3.6
    fertility_budget_per_tick: float = 1.8
    maintenance_cost: float = 0.04
    initial_energy: float = 3.2
    max_energy: float = 5.0
    initial_fertility: float = 0.5
    reproduction_threshold: float = 2.8
    reproduction_cost: float = 1.4
    value_gate_magnitude: float = VALUE_GATE_MAGNITUDE

    def validate(self) -> None:
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("SG-11G2 seeds must be unique and nonempty")
        if (self.founders_per_cohort, self.max_entities, self.horizon_ticks) != (12, 256, 180):
            raise ValueError("SG-11G2 frozen population/horizon contract changed")
        if (self.grid_x, self.grid_y) != (2, 2):
            raise ValueError("SG-11G2 frozen uniform world grid changed")
        if (self.energy_budget_per_tick, self.fertility_budget_per_tick) != (3.6, 1.8):
            raise ValueError("SG-11G2 frozen global material budget changed")
        if (self.maintenance_cost, self.initial_energy, self.max_energy, self.initial_fertility) != (0.04, 3.2, 5.0, 0.5):
            raise ValueError("SG-11G2 frozen lifecycle state changed")
        if (self.reproduction_threshold, self.reproduction_cost) != (2.8, 1.4):
            raise ValueError("SG-11G2 frozen reproduction contract changed")
        if self.value_gate_magnitude != VALUE_GATE_MAGNITUDE:
            raise ValueError("SG-11G2 inherited value-gate magnitude changed")


def _configured_world(base: Any, *, seed: int, p: Parameters) -> Any:
    g0 = _subject_vm_config(base, G0Parameters(), "intact")
    # G2 isolates value->learning->lifecycle.  ThoughtEvent recall is already
    # qualified by G0 and is not needed for this static opportunity bridge.
    subject_vm = replace(g0, thought_event=SubjectVMThoughtEventConfig())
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
        run=replace(
            base.run,
            seed=int(seed),
            ticks=1,
            spatial_stress_regions_x=p.grid_x,
            spatial_stress_regions_y=p.grid_y,
        ),
        world=replace(
            base.world,
            width=1.0,
            height=1.0,
            grid_x=p.grid_x,
            grid_y=p.grid_y,
            initial_entities=p.founders_per_cohort * len(COHORTS),
            max_entities=p.max_entities,
        ),
        environment=environment,
        entities=entities,
        policy=replace(
            base.policy,
            mutation_probability=0.0,
            mutation_std=0.0,
            temperature=1.0,
        ),
        subject_vm=subject_vm,
    )
    validate_config(cfg)
    return cfg


def _configure_value_graph(sim: Simulation, rows: np.ndarray, p: Parameters) -> dict[str, np.ndarray]:
    storage = sim.subject_vm.storage
    if storage is None:
        raise RuntimeError("SG-11G2 requires Subject VM storage")
    rows = np.asarray(rows, dtype=np.int32)
    _clear_graph(storage, rows)

    # A single ordinary HARVEST readout has a learnable node bias.  No fixed
    # graph edge or helper policy tells the subject to harvest.
    storage.node_expressed[rows, HARVEST_NODE] = True
    storage.node_operator_id[rows, HARVEST_NODE] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, HARVEST_NODE] = np.uint16(0)
    storage.node_output_port[rows, HARVEST_NODE] = np.int16(int(Action.HARVEST))
    storage.node_output_gate[rows, HARVEST_NODE] = np.float32(4.0)
    storage.node_eligibility_gate[rows, HARVEST_NODE] = np.float32(1.0)
    storage.node_plasticity_flags[rows, HARVEST_NODE] = np.uint8(LOCAL_ELIGIBILITY_FLAG)

    # The only inherited difference is the sign of an ordinary low-semantic
    # FB-I1 resource-delta gate.  This is the locus qualified by G1.
    storage.node_expressed[rows, FEEDBACK_NODE] = True
    storage.node_operator_id[rows, FEEDBACK_NODE] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, FEEDBACK_NODE] = np.uint16(0)
    storage.node_feedback_port[rows, FEEDBACK_NODE] = np.int16(RESOURCE_DELTA_0_FEEDBACK_PORT)

    n = p.founders_per_cohort
    cohorts = {
        "positive-intact": rows[:n],
        "positive-write-cut": rows[n : 2 * n],
        "negative-intact": rows[2 * n : 3 * n],
    }
    storage.node_feedback_gate[cohorts["positive-intact"], FEEDBACK_NODE] = np.float32(p.value_gate_magnitude)
    storage.node_feedback_gate[cohorts["positive-write-cut"], FEEDBACK_NODE] = np.float32(p.value_gate_magnitude)
    storage.node_feedback_gate[cohorts["negative-intact"], FEEDBACK_NODE] = np.float32(-p.value_gate_magnitude)
    storage.validate_internal()
    return cohorts


def _rows_for_lineages(sim: Simulation, lineage_ids: set[int]) -> np.ndarray:
    alive = np.flatnonzero(sim.entities.alive).astype(np.int32)
    if not alive.size:
        return alive
    allowed = np.asarray(sorted(lineage_ids), dtype=sim.entities.lineage_id.dtype)
    return alive[np.isin(sim.entities.lineage_id[alive], allowed)].astype(np.int32, copy=False)


def _fixed_global_resource_budget(sim: Simulation, p: Parameters) -> None:
    # This helper deliberately does not inspect entities, population, lineages,
    # action counts, or prior outcomes.  Every tick receives the same total
    # material on the fixed 2x2 grid.
    sim.environment.resources.fill(np.float32(0.0))
    cells = float(p.grid_x * p.grid_y)
    sim.environment.resources[0, :, :] = np.float32(p.energy_budget_per_tick / cells)
    sim.environment.resources[3, :, :] = np.float32(p.fertility_budget_per_tick / cells)


def _initial_structural_exactness(sim: Simulation, cohorts: dict[str, np.ndarray]) -> dict[str, bool]:
    storage = sim.subject_vm.storage
    assert storage is not None
    positive = cohorts["positive-intact"]
    cut = cohorts["positive-write-cut"]
    negative = cohorts["negative-intact"]
    fields = (
        "node_expressed", "node_operator_id", "node_activation_phase",
        "node_input_port", "node_input_gate", "node_output_port", "node_output_gate",
        "node_trace_port", "node_trace_gate", "node_recall_port", "node_recall_gate",
        "node_feedback_port", "node_eligibility_gate", "node_plasticity_flags",
        "edge_expressed", "edge_source", "edge_target", "edge_forward_gate",
        "edge_delay", "edge_bandwidth", "edge_phase_mask", "edge_eligibility_gate",
        "plasticity_flags",
    )
    result: dict[str, bool] = {}
    for other_name, other in (("positive-write-cut", cut), ("negative-intact", negative)):
        result[other_name] = all(
            np.array_equal(getattr(storage, name)[positive], getattr(storage, name)[other])
            for name in fields
        )
    gate_pos = storage.node_feedback_gate[positive].copy()
    gate_cut = storage.node_feedback_gate[cut].copy()
    gate_neg = storage.node_feedback_gate[negative].copy()
    gate_pos[:, FEEDBACK_NODE] = 0.0
    gate_cut[:, FEEDBACK_NODE] = 0.0
    gate_neg[:, FEEDBACK_NODE] = 0.0
    result["feedback_gate_only_difference"] = bool(
        np.array_equal(gate_pos, gate_cut) and np.array_equal(gate_pos, gate_neg)
    )
    return result


def _run_source(base_config: str, *, seed: int, p: Parameters) -> dict[str, Any]:
    p.validate()
    base = load_config(base_config)
    cfg = _configured_world(base, seed=seed, p=p)
    output = Path("/tmp") / f"sg11g2-source-{seed}"
    sim = Simulation(cfg, output, backend="cpu")
    sim.freeze_genotype = True
    initial = np.flatnonzero(sim.entities.alive).astype(np.int32)
    sim.entities.genotype[initial] = np.float32(0.0)
    sim.entities.energy[initial] = np.float32(p.initial_energy)
    sim.entities.integrity[initial] = np.float32(1.0)
    sim.entities.fertility[initial] = np.float32(p.initial_fertility)
    sim.entities.x[initial] = np.float32(0.5)
    sim.entities.y[initial] = np.float32(0.5)
    cohorts = _configure_value_graph(sim, initial, p)
    exactness = _initial_structural_exactness(sim, cohorts)
    lineages = {
        name: {int(v) for v in sim.entities.lineage_id[rows].tolist()}
        for name, rows in cohorts.items()
    }
    seen_ids = {
        name: {int(v) for v in sim.entities.entity_id[_rows_for_lineages(sim, ids)].tolist()}
        for name, ids in lineages.items()
    }
    cumulative_births = {name: 0 for name in COHORTS}
    harvest_attempts = {name: 0 for name in COHORTS}
    harvest_successes = {name: 0 for name in COHORTS}
    plasticity_cost_energy = {name: 0.0 for name in COHORTS}
    action_hasher = hashlib.sha256()
    initial_mask_widths: list[int] = []
    resource_budget_exact = True

    snapshots: dict[str, Any] = {}
    for tick in range(p.horizon_ticks):
        sim.tick = int(tick)
        _fixed_global_resource_budget(sim, p)
        before_total = sim.environment.resources.sum(axis=(1, 2), dtype=np.float64)
        resource_budget_exact &= bool(
            np.isclose(before_total[0], p.energy_budget_per_tick, atol=1e-6)
            and np.isclose(before_total[3], p.fertility_budget_per_tick, atol=1e-6)
            and np.isclose(before_total[1], 0.0, atol=1e-12)
            and np.isclose(before_total[2], 0.0, atol=1e-12)
        )
        stats = sim.step()
        if tick == 0 and sim.last_policy_decision is not None and sim.last_policy_decision.action_mask is not None:
            initial_mask_widths = np.asarray(sim.last_policy_decision.action_mask, dtype=bool).sum(axis=1).astype(int).tolist()

        intents = sim.last_intents
        resolutions = sim.last_resolutions
        if intents is not None:
            actors = np.asarray(intents.carrier_index, dtype=np.int32)
            actions = np.asarray(intents.action, dtype=np.int16)
            action_hasher.update(np.asarray(sim.entities.entity_id[actors], dtype=np.uint64).tobytes())
            action_hasher.update(actions.tobytes())
            success = np.asarray(resolutions.success, dtype=bool) if resolutions is not None else np.zeros(actions.size, dtype=bool)
            for name, ids in lineages.items():
                allowed = np.asarray(sorted(ids), dtype=sim.entities.lineage_id.dtype)
                member = np.isin(sim.entities.lineage_id[actors], allowed)
                harvesting = member & (actions == int(Action.HARVEST))
                harvest_attempts[name] += int(np.count_nonzero(harvesting))
                harvest_successes[name] += int(np.count_nonzero(harvesting & success))

        # Read the ordinary per-row feedback-plasticity cost batch after the
        # runtime has already settled it.  This audit is not a selection score.
        cost_batch = sim.subject_vm.last_feedback_plasticity_batch
        if cost_batch is not None and int(cost_batch.tick) == int(tick):
            cost_rows = np.asarray(cost_batch.rows, dtype=np.int32)
            for name, ids in lineages.items():
                allowed = np.asarray(sorted(ids), dtype=sim.entities.lineage_id.dtype)
                member = np.isin(sim.entities.lineage_id[cost_rows], allowed)
                plasticity_cost_energy[name] += float(
                    np.sum(np.asarray(cost_batch.energy_cost, dtype=np.float64)[member], dtype=np.float64)
                )

        cut_rows = _rows_for_lineages(sim, lineages["positive-write-cut"])
        storage = sim.subject_vm.storage
        assert storage is not None
        # Clear only after the ordinary world step, feedback update, and
        # physical cost accounting have already occurred.
        storage.node_learned_bias_delta[cut_rows] = np.float32(0.0)
        storage.edge_learned_forward_gate_delta[cut_rows] = np.float32(0.0)

        for name, ids in lineages.items():
            rows = _rows_for_lineages(sim, ids)
            current_ids = {int(v) for v in sim.entities.entity_id[rows].tolist()}
            cumulative_births[name] += len(current_ids - seen_ids[name])
            seen_ids[name].update(current_ids)

        if tick in {39, 79, 119, p.horizon_ticks - 1}:
            snapshots[str(tick + 1)] = {
                name: {
                    "alive": int(_rows_for_lineages(sim, ids).size),
                    "births": int(cumulative_births[name]),
                    "harvest_attempts": int(harvest_attempts[name]),
                }
                for name, ids in lineages.items()
            }

    final: dict[str, Any] = {}
    storage = sim.subject_vm.storage
    assert storage is not None
    for name, ids in lineages.items():
        rows = _rows_for_lineages(sim, ids)
        final[name] = {
            "alive": int(rows.size),
            "births": int(cumulative_births[name]),
            "harvest_attempts": int(harvest_attempts[name]),
            "harvest_successes": int(harvest_successes[name]),
            "mean_energy": float(np.mean(sim.entities.energy[rows], dtype=np.float64)) if rows.size else 0.0,
            "mean_fertility": float(np.mean(sim.entities.fertility[rows], dtype=np.float64)) if rows.size else 0.0,
            "mean_harvest_node_learned_bias": float(np.mean(storage.node_learned_bias_delta[rows, HARVEST_NODE], dtype=np.float64)) if rows.size else 0.0,
            "plasticity_cost_energy_audit": float(plasticity_cost_energy[name]),
        }
    return {
        "schema": RECORD_SCHEMA,
        "seed": int(seed),
        "final": final,
        "snapshots": snapshots,
        "resource_budget_exact_every_tick": bool(resource_budget_exact),
        "fixed_global_budget_reads_population": False,
        "initial_structure_exactness": exactness,
        "initial_action_mask_min_width": min(initial_mask_widths) if initial_mask_widths else 0,
        "initial_action_mask_max_width": max(initial_mask_widths) if initial_mask_widths else 0,
        "ordinary_action_space_width": len(Action),
        "subject_path_uses_scalar_reward": False,
        "subject_path_uses_attribution_selector": False,
        "subject_path_uses_a7_or_causal_resolver": False,
        "subject_path_uses_candidate_credit_field": False,
        "subject_path_uses_bespoke_write": False,
        "positive_write_cut_after_ordinary_cost_accounting": True,
        "staged_value_signs_are_controlled_variants_not_evolved_value": True,
        "static_harvest_opportunity_is_not_context_generalization": True,
        "action_trajectory_fingerprint": action_hasher.hexdigest(),
    }


def _worker(job: tuple[str, int, Parameters]) -> dict[str, Any]:
    config, seed, p = job
    return _run_source(config, seed=int(seed), p=p)


def _scientific_payload(report: dict[str, Any]) -> dict[str, Any]:
    payload = dict(report)
    payload.pop("execution", None)
    payload.pop("study_sha256", None)
    return payload


def run(
    config: str | Path,
    output: str | Path,
    *,
    parameters: Parameters = Parameters(),
    max_workers: int = 1,
    target_identity: dict[str, Any] | None = None,
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    if not 1 <= int(max_workers) <= len(parameters.seeds):
        raise ValueError("SG-11G2 max_workers must be within source count")
    config_path = Path(config).resolve()
    output_root = Path(output).resolve()
    if output_root.exists():
        if not overwrite:
            raise FileExistsError(output_root)
        import shutil
        shutil.rmtree(output_root)
    output_root.mkdir(parents=True)
    jobs = [(str(config_path), int(seed), parameters) for seed in parameters.seeds]
    if int(max_workers) == 1:
        records = [_worker(job) for job in jobs]
    else:
        with ProcessPoolExecutor(
            max_workers=min(int(max_workers), len(jobs)),
            mp_context=mp.get_context("spawn"),
        ) as pool:
            records = list(pool.map(_worker, jobs))
    report = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "config": config_path.name,
        "config_file_sha256": _sha256_file(config_path),
        "parameters": asdict(parameters),
        "target_identity": target_identity,
        "records": records,
        "execution": {"max_workers": int(max_workers)},
    }
    report["study_sha256"] = _canonical_sha256(_scientific_payload(report))
    _write_json(output_root / "study_report.json", report)
    return report


def _parameters_from_target(target_path: str | Path, config_path: Path) -> tuple[Parameters, dict[str, Any]]:
    path = Path(target_path).resolve()
    target = json.loads(path.read_text(encoding="utf-8"))
    if target.get("schema") != TARGET_SCHEMA or target.get("status") != "PREREGISTERED":
        raise ValueError("SG-11G2 target is not a preregistered compatible target")
    if target.get("experiment_source_sha256") != _sha256_file(Path(__file__).resolve()):
        raise ValueError("SG-11G2 experiment source does not match preregistered target")
    if target.get("config_file") != config_path.name or target.get("config_file_sha256") != _sha256_file(config_path):
        raise ValueError("SG-11G2 config does not match preregistered target")
    raw = dict(target.get("parameters", {}))
    raw["seeds"] = tuple(int(v) for v in target.get("formal_seeds", ()))
    p = Parameters(**raw)
    p.validate()
    if any(seed in DEVELOPMENT_SEEDS for seed in p.seeds):
        raise ValueError("SG-11G2 formal target reuses a development seed")
    return p, {
        "target_file": path.name,
        "target_file_sha256": _sha256_file(path),
        "target_schema": TARGET_SCHEMA,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default=BASE_CONFIG)
    parser.add_argument("--target")
    parser.add_argument("--seeds", nargs="+", type=int)
    parser.add_argument("--output", required=True)
    parser.add_argument("--max-workers", type=int, default=1)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    if args.target and args.seeds:
        raise ValueError("SG-11G2 --target and --seeds are mutually exclusive")
    config_path = Path(args.config).resolve()
    target_identity = None
    if args.target:
        parameters, target_identity = _parameters_from_target(args.target, config_path)
    else:
        parameters = Parameters(seeds=tuple(args.seeds) if args.seeds else DEVELOPMENT_SEEDS)
    report = run(
        config_path,
        args.output,
        parameters=parameters,
        max_workers=args.max_workers,
        target_identity=target_identity,
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": report["study_sha256"], "records": len(report["records"])}, indent=2))


if __name__ == "__main__":
    main()
