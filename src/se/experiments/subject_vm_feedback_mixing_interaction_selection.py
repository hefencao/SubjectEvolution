"""FB-M1 chronic selection on the qualified role-free mixing architecture.

This is a new-substrate experiment, not an FB-I5 threshold rescue.  The fixed
8-node/8-edge mixing architecture is the already-qualified study-only standing
variation scaffold.  Founder feedback paths are empty; ordinary births may
mutate only the already-qualified FB-I2 feedback port/gate fields.  Generic
topology mutation is disabled during the chronic branches.

Matched branches share one source checkpoint and differ only in whether each
subject receives its own settled Objective-Fact consequence or a same-tick
consequence-only derangement.  Chronic population/path metrics are descriptive.
The primary endpoint is a structure-only 8 Action x 21 Fact x +/- probe after
copying hereditary structure into a fresh runtime and clearing node state,
lifetime feedback, and ecology history.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
import zipfile
from typing import Any

import numpy as np

from .. import __version__
from ..analysis.source_health import contract_sha256, evaluate, evaluate_hard_stop, load_contract
from ..cfg import load_config
from ..checkpointing import config_sha256
from ..runtime.sim import Simulation
from ..subject_vm import (
    SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_PHYSICAL_COST_SCHEMA,
    SUBJECT_VM_TOPOLOGY_PHYSICAL_COST_SCHEMA,
    SubjectVMConfig,
    SubjectVMFeedbackIngressEvolutionConfig,
    SubjectVMFeedbackIngressPhysicalCostConfig,
    SubjectVMTopologyPhysicalCostConfig,
    validate_subject_vm_config,
)
from .subject_vm_feedback_ingress_fbi3_ecological_turnover import (
    D1N_CONTRACT_SHA256,
    SAFE_ENERGY_PER_COST_UNIT,
)
from .subject_vm_feedback_mixing_standing_variation import (
    BOOTSTRAP_SCHEMA,
    Parameters as MixingParameters,
    _subject_vm_config as _mixing_subject_vm_config,
    prime_role_free_mixing_standing_variation,
)
from .subject_vm_feedback_structure_interaction_probe import probe_feedback_structure_interaction
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t14_turnover import _merge_turnover_subject_vm, _state_sha
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output

STAGE = "FB-M1"
TARGET_SCHEMA = "se-subject-vm-feedback-mixing-interaction-selection-target-v1"
STUDY_SCHEMA = "se-subject-vm-feedback-mixing-interaction-selection-study-v1"
RECORD_SCHEMA = "se-subject-vm-feedback-mixing-interaction-selection-seed-record-v1"
BUNDLE_SCHEMA = "se-subject-vm-feedback-mixing-interaction-selection-result-bundle-v1"

MIXING_STUDY_SHA = "67872f7d641dfbe1f4576cbc1e739c4c5827edf693d77c225315f0d183ae91e9"
TURNOVER_SOURCE_SHA = "8d22e5c5dab1298ace2af582c3710fc89098fc65a0dc914325de9634a6df4cff"
SUBJECT_BASE_SHA = "89bba7e45ab9d33390aa5e38f795282b2fcce60ec06c7d3b157b10b606e236a0"
SEEDS = (
    148495438,
    1912597990,
    245655220,
    784883799,
    321732427,
    2106042457,
    1089638117,
    1958195997,
)
ARMS = ("intact-feedback-correspondence", "shuffled-consequence-correspondence")


def _derived_seeds() -> tuple[int, ...]:
    return tuple(
        int.from_bytes(
            hashlib.sha256(
                f"{MIXING_STUDY_SHA}|{STAGE}|interaction-selection-seed|{index}".encode("utf-8")
            ).digest()[:4],
            "big",
        )
        & 0x7FFFFFFF
        for index in range(8)
    )


if SEEDS != _derived_seeds():
    raise RuntimeError("FB-M1 frozen seed list does not match registered derivation")


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = SEEDS
    source_ticks: int = 1
    branch_ticks: int = 1920
    checkpoints: tuple[int, ...] = (480, 960, 1440, 1920)
    initial_population: int = 128
    minimum_alive: int = 64
    endpoint_structure_sample: int = 32
    probe_activation_steps: int = 8
    probe_fact_amplitude: float = 1.0
    probe_nondegenerate_interaction_rms: float = 1.0e-8
    probe_cut_tolerance: float = 1.0e-10
    required_directional_sources: int = 7
    feedback_mutation_probability: float = 0.55
    feedback_field_mutation_probability: float = 0.50
    feedback_max_paths: int = 4
    gate_mutation_std: float = 0.25
    gate_min: float = -1.5
    gate_max: float = 1.5
    topology_node_cost_units: int = 2
    topology_edge_cost_units: int = 3
    feedback_path_cost_units: int = 2
    energy_per_cost_unit: float = SAFE_ENERGY_PER_COST_UNIT

    def validate(self) -> None:
        if self.seeds != SEEDS:
            raise ValueError("FB-M1 frozen seed panel changed")
        if (self.source_ticks, self.branch_ticks, self.checkpoints) != (1, 1920, (480, 960, 1440, 1920)):
            raise ValueError("FB-M1 frozen horizon/checkpoint contract changed")
        if (self.initial_population, self.minimum_alive, self.endpoint_structure_sample) != (128, 64, 32):
            raise ValueError("FB-M1 frozen population/sample contract changed")
        if (self.probe_activation_steps, self.probe_fact_amplitude) != (8, 1.0):
            raise ValueError("FB-M1 frozen structure-only probe schedule changed")
        if (self.probe_nondegenerate_interaction_rms, self.probe_cut_tolerance) != (1.0e-8, 1.0e-10):
            raise ValueError("FB-M1 frozen probe manipulation floor/tolerance changed")
        if self.required_directional_sources != 7:
            raise ValueError("FB-M1 frozen cross-source directional gate changed")
        if (self.feedback_mutation_probability, self.feedback_field_mutation_probability) != (0.55, 0.50):
            raise ValueError("FB-M1 frozen ecological feedback-mutation contract changed")
        if self.feedback_max_paths != 4:
            raise ValueError("FB-M1 frozen feedback path bound changed")
        if (self.gate_mutation_std, self.gate_min, self.gate_max) != (0.25, -1.5, 1.5):
            raise ValueError("FB-M1 frozen feedback gate contract changed")
        if (self.topology_node_cost_units, self.topology_edge_cost_units, self.feedback_path_cost_units) != (2, 3, 2):
            raise ValueError("FB-M1 frozen cost-unit contract changed")
        if self.energy_per_cost_unit != SAFE_ENERGY_PER_COST_UNIT:
            raise ValueError("FB-M1 frozen physical scale changed")


def _subject_vm_config(p: Parameters, *, feedback_mutate: bool, physical: bool) -> Any:
    mix = MixingParameters()
    cfg = _mixing_subject_vm_config(mix, feedback_mutate=False)
    feedback_evolution = SubjectVMFeedbackIngressEvolutionConfig(
        schema=SUBJECT_VM_FEEDBACK_INGRESS_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=p.feedback_mutation_probability if feedback_mutate else 0.0,
        port_mutation_probability=p.feedback_field_mutation_probability if feedback_mutate else 0.0,
        gate_mutation_probability=p.feedback_field_mutation_probability if feedback_mutate else 0.0,
        gate_mutation_std=p.gate_mutation_std,
        gate_min=p.gate_min,
        gate_max=p.gate_max,
    )
    feedback_physical = (
        SubjectVMFeedbackIngressPhysicalCostConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_PHYSICAL_COST_SCHEMA,
            enabled=True,
            active_path_cost_units=p.feedback_path_cost_units,
            energy_per_cost_unit=p.energy_per_cost_unit,
        )
        if physical
        else SubjectVMFeedbackIngressPhysicalCostConfig()
    )
    topology_physical = (
        SubjectVMTopologyPhysicalCostConfig(
            schema=SUBJECT_VM_TOPOLOGY_PHYSICAL_COST_SCHEMA,
            enabled=True,
            active_node_cost_units=p.topology_node_cost_units,
            active_edge_cost_units=p.topology_edge_cost_units,
            energy_per_cost_unit=p.energy_per_cost_unit,
        )
        if physical
        else SubjectVMTopologyPhysicalCostConfig()
    )
    cfg = replace(
        cfg,
        topology_evolution=replace(cfg.topology_evolution, physical_cost=topology_physical),
        feedback_ingress=replace(
            cfg.feedback_ingress,
            max_ingress_paths=p.feedback_max_paths,
            evolution=feedback_evolution,
            physical_cost=feedback_physical,
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _base_config(turnover: Path, subject_base: Path, merged: Path, p: Parameters) -> Any:
    _merge_turnover_subject_vm(turnover, subject_base, merged)
    base = load_config(merged)
    if int(base.world.initial_entities) != p.initial_population:
        raise ValueError("FB-M1 requires the frozen 128-founder D1-N substrate")
    return replace(base, subject_vm=_subject_vm_config(p, feedback_mutate=False, physical=False))


def _apply_branch_config(sim: Simulation, p: Parameters) -> None:
    svm = _subject_vm_config(p, feedback_mutate=True, physical=True)
    sim.cfg = replace(sim.cfg, subject_vm=svm)
    sim.entities.cfg = sim.cfg
    sim.subject_vm.cfg = svm
    if sim.subject_vm.storage is not None:
        sim.subject_vm.storage.cfg = svm
    if sim.subject_vm.trace_storage is not None:
        sim.subject_vm.trace_storage.cfg = svm
    if sim.subject_vm.thought_event_arena is not None:
        sim.subject_vm.thought_event_arena.cfg = svm


def _prepare_source(base: Any, *, seed: int, output: Path, p: Parameters) -> dict[str, Any]:
    source_cfg = replace(base, run=replace(base.run, seed=int(seed), ticks=p.source_ticks + p.branch_ticks))
    source = Simulation(source_cfg, output / "source", backend="cpu")
    rows = np.flatnonzero(source.entities.alive).astype(np.int32)
    scaffold = prime_role_free_mixing_standing_variation(source.subject_vm, rows, seed=int(seed))

    control_cfg = replace(source_cfg, subject_vm=SubjectVMConfig())
    control = Simulation(control_cfg, output / "source_neutrality_control", backend="cpu")
    source.step()
    control.step()
    neutrality = {
        "state_sha_equal": _state_sha(source) == _state_sha(control),
        "action_counts_equal": bool(np.array_equal(source.action_counts, control.action_counts)),
        "alive_equal": int(np.count_nonzero(source.entities.alive)) == int(np.count_nonzero(control.entities.alive)),
        "births_equal": int(source.total_births) == int(control.total_births),
        "deaths_equal": int(source.total_deaths) == int(control.total_deaths),
    }
    if not all(neutrality.values()):
        raise RuntimeError(f"FB-M1 mixing source is not behavior-neutral: {neutrality}")
    storage = source.subject_vm.storage
    assert storage is not None
    rows = np.flatnonzero(source.entities.alive).astype(np.int32)
    if np.any(storage.node_feedback_port[rows] >= 0):
        raise RuntimeError("FB-M1 source contains a founder feedback path")
    if int(scaffold["founder_generic_input_paths_total"]) != 0:
        raise RuntimeError("FB-M1 source contains generic input ingress")
    checkpoint = source.save_full_checkpoint(output / "shared_source.sechk")
    return {
        "seed": int(seed),
        "checkpoint": str(checkpoint),
        "checkpoint_sha256": _sha256_file(checkpoint),
        "shared_source_tick": int(source.tick),
        "shared_source_alive": int(np.count_nonzero(source.entities.alive)),
        "source_config_sha256": config_sha256(source.cfg),
        "scaffold": scaffold,
        "source_neutrality": neutrality,
    }


def _feedback_structure_metrics(sim: Simulation) -> dict[str, Any]:
    storage = sim.subject_vm.storage
    if storage is None:
        raise ValueError("FB-M1 metrics require Subject VM storage")
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    if rows.size == 0:
        return {
            "alive": 0,
            "subjects_with_action_feedback_fraction": 0.0,
            "subjects_with_fact_feedback_fraction": 0.0,
            "active_feedback_paths_total": 0,
            "feedback_gate_abs_mass_per_subject": 0.0,
            "topology_scaffold_exact_fraction": 0.0,
        }
    ports = storage.node_feedback_port[rows]
    active = storage.node_expressed[rows] & (ports >= 0)
    action = active & (ports < 8)
    fact = active & (ports >= 8)
    nodes = np.count_nonzero(storage.node_expressed[rows], axis=1)
    edges = np.count_nonzero(storage.edge_expressed[rows], axis=1)
    outputs_ok = np.zeros(rows.size, dtype=bool)
    for index, row in enumerate(rows.tolist()):
        out = storage.node_output_port[row, storage.node_expressed[row]]
        outputs_ok[index] = bool(np.array_equal(np.sort(out[out >= 0]), np.arange(8, dtype=out.dtype)))
    scaffold_exact = (nodes == 8) & (edges == 8) & outputs_ok
    return {
        "alive": int(rows.size),
        "subjects_with_action_feedback_fraction": float(np.mean(np.any(action, axis=1))),
        "subjects_with_fact_feedback_fraction": float(np.mean(np.any(fact, axis=1))),
        "active_feedback_paths_total": int(np.count_nonzero(active)),
        "feedback_gate_abs_mass_per_subject": float(
            np.sum(np.abs(storage.node_feedback_gate[rows][active]), dtype=np.float64) / max(rows.size, 1)
        ),
        "topology_scaffold_exact_fraction": float(np.mean(scaffold_exact)),
    }


def _endpoint_rows(sim: Simulation, *, seed: int, count: int) -> np.ndarray:
    alive = np.flatnonzero(sim.entities.alive).astype(np.int32)
    if alive.size < count:
        raise ValueError("FB-M1 endpoint has fewer living subjects than frozen structure sample")
    scored: list[tuple[bytes, int]] = []
    for row in alive.tolist():
        entity_id = int(sim.entities.entity_id[row])
        digest = hashlib.sha256(
            f"{STUDY_SCHEMA}|endpoint-structure-sample|{seed}|{entity_id}".encode("utf-8")
        ).digest()
        scored.append((digest, row))
    scored.sort(key=lambda item: item[0])
    return np.asarray([row for _, row in scored[:count]], dtype=np.int32)


def _probe_endpoint(sim: Simulation, *, seed: int, p: Parameters) -> dict[str, Any]:
    rows = _endpoint_rows(sim, seed=seed, count=p.endpoint_structure_sample)
    records: list[dict[str, Any]] = []
    for row in rows.tolist():
        full = probe_feedback_structure_interaction(
            sim.subject_vm,
            source_row=row,
            activation_steps=p.probe_activation_steps,
            fact_amplitude=p.probe_fact_amplitude,
        )
        action_cut = probe_feedback_structure_interaction(
            sim.subject_vm,
            source_row=row,
            activation_steps=p.probe_activation_steps,
            fact_amplitude=p.probe_fact_amplitude,
            cut_action_feedback=True,
        )
        fact_cut = probe_feedback_structure_interaction(
            sim.subject_vm,
            source_row=row,
            activation_steps=p.probe_activation_steps,
            fact_amplitude=p.probe_fact_amplitude,
            cut_fact_feedback=True,
        )
        records.append(
            {
                "entity_id": int(sim.entities.entity_id[row]),
                "full": full.summary(),
                "action_cut": action_cut.summary(),
                "fact_cut": fact_cut.summary(),
            }
        )
    full_rms = np.asarray([r["full"]["action_conditioned_interaction_rms"] for r in records], dtype=np.float64)
    full_fraction = np.asarray([r["full"]["interaction_fraction"] for r in records], dtype=np.float64)
    full_total = np.asarray([r["full"]["total_fact_response_rms"] for r in records], dtype=np.float64)
    action_cut = np.asarray([r["action_cut"]["action_conditioned_interaction_rms"] for r in records], dtype=np.float64)
    fact_cut = np.asarray([r["fact_cut"]["action_conditioned_interaction_rms"] for r in records], dtype=np.float64)
    fact_cut_total = np.asarray([r["fact_cut"]["total_fact_response_rms"] for r in records], dtype=np.float64)
    return {
        "sample_size": int(rows.size),
        "selection_uses_structure_or_performance": False,
        "sample_rule": "stable-hash(entity-id)-only",
        "mean_total_fact_response_rms": float(np.mean(full_total)),
        "mean_action_conditioned_interaction_rms": float(np.mean(full_rms)),
        "mean_interaction_fraction": float(np.mean(full_fraction)),
        "subjects_above_nondegenerate_interaction_floor": int(
            np.count_nonzero(full_rms > p.probe_nondegenerate_interaction_rms)
        ),
        "maximum_action_cut_interaction_rms": float(np.max(action_cut, initial=0.0)),
        "maximum_fact_cut_interaction_rms": float(np.max(fact_cut, initial=0.0)),
        "maximum_fact_cut_total_response_rms": float(np.max(fact_cut_total, initial=0.0)),
        "cut_controls_exact": bool(
            np.max(action_cut, initial=0.0) <= p.probe_cut_tolerance
            and np.max(fact_cut, initial=0.0) <= p.probe_cut_tolerance
            and np.max(fact_cut_total, initial=0.0) <= p.probe_cut_tolerance
        ),
        "records": records,
    }


def _run_arm(checkpoint: str, arm: str, output: str, p: Parameters, health_contract: str, seed: int) -> dict[str, Any]:
    sim = Simulation.from_checkpoint(Path(checkpoint), Path(output), backend="cpu", until_tick=p.source_ticks + p.branch_ticks)
    _apply_branch_config(sim, p)
    if arm == ARMS[1]:
        sim.apply_intervention("shuffle-subject-vm-feedback-consequence-correspondence")
    contract = load_contract(Path(health_contract))
    if contract_sha256(contract) != D1N_CONTRACT_SHA256:
        raise ValueError("FB-M1 D1-N source-health contract identity changed")
    by_tick = {item.tick: item for item in contract.checkpoints}
    health_ticks = frozenset(by_tick)
    initial_alive = int(np.count_nonzero(sim.entities.alive))
    start_births = int(sim.total_births)
    prior_feedback = asdict(sim.subject_vm.feedback_ingress_accounting)
    prior_topology = asdict(sim.subject_vm.topology_evolution_accounting)
    records: list[dict[str, Any]] = []
    health_records: list[dict[str, Any]] = []
    previous_health_metrics: dict[str, Any] | None = None
    topology_units = 0
    topology_energy = 0.0
    feedback_units = 0
    feedback_energy = 0.0
    for _ in range(p.branch_ticks):
        stats = sim.step()
        topology_units += int(stats.subject_vm_topology_physical_cost_units)
        topology_energy += float(stats.subject_vm_topology_physical_energy)
        feedback_units += int(stats.subject_vm_feedback_physical_cost_units)
        feedback_energy += float(stats.subject_vm_feedback_physical_energy)
        elapsed = int(sim.tick - p.source_ticks)
        if elapsed in health_ticks or elapsed in p.checkpoints:
            active = np.flatnonzero(sim.entities.alive)
            generations = sim.entities.generation[active].astype(np.float64)
            metrics = {
                "tick": elapsed,
                "alive": int(active.size),
                "alive_fraction_to_initial": float(active.size / max(initial_alive, 1)),
                "births_total": int(sim.total_births - start_births),
                "cumulative_births_per_initial": float((sim.total_births - start_births) / max(initial_alive, 1)),
                "living_descendants_per_initial": float(np.count_nonzero(generations > 0) / max(initial_alive, 1)),
                "mean_generation": float(np.mean(generations)) if generations.size else 0.0,
                "max_generation": int(np.max(generations)) if generations.size else 0,
                "founder_alive_fraction": float(np.mean(generations == 0)) if generations.size else 0.0,
                "descendant_alive_fraction": float(np.mean(generations > 0)) if generations.size else 0.0,
            }
            health = None
            hard = None
            if elapsed in health_ticks:
                health = evaluate(metrics, by_tick[elapsed], previous_health_metrics)
                hard = evaluate_hard_stop(metrics, by_tick[elapsed].hard_stop, previous_health_metrics)
                health_records.append({"tick": elapsed, "assessment": health, "hard_stop": hard, **metrics})
                previous_health_metrics = metrics
            if elapsed in p.checkpoints:
                records.append({"tick": elapsed, "health": health, "hard_stop": hard, **metrics, **_feedback_structure_metrics(sim)})

    feedback_after = asdict(sim.subject_vm.feedback_ingress_accounting)
    topology_after = asdict(sim.subject_vm.topology_evolution_accounting)
    feedback_delta = {k: feedback_after[k] - prior_feedback.get(k, 0) for k in feedback_after}
    topology_delta = {k: topology_after[k] - prior_topology.get(k, 0) for k in topology_after}
    eligible = int(sim.subject_vm_feedback_consequence_correspondence_eligible_rows_total)
    permuted = int(sim.subject_vm_feedback_consequence_correspondence_permuted_rows_total)
    fixed = int(sim.subject_vm_feedback_consequence_correspondence_fixed_points_total)
    manipulation_exact = (
        (arm == ARMS[0] and eligible == permuted == fixed == 0)
        or (arm == ARMS[1] and eligible > 0 and permuted == eligible and fixed == 0)
    )
    health_480 = next(record for record in health_records if record["tick"] == 480)
    source_health_480 = bool(
        health_480["assessment"]["ready"]
        and not health_480["hard_stop"]["triggered"]
        and not any(bool(item["hard_stop"]["triggered"]) for item in health_records)
    )
    minimum_alive_met = bool(all(int(record["alive"]) >= p.minimum_alive for record in records))
    turnover_exposed = bool(int(feedback_delta["inherited_births"]) > 0 and int(feedback_delta["mutated_births"]) > 0)
    topology_mutation_absent = bool(int(topology_delta.get("mutated_births", 0)) == 0)
    scaffold_exact = bool(all(np.isclose(record["topology_scaffold_exact_fraction"], 1.0) for record in records))
    physical_exact = bool(
        topology_units > 0
        and np.isclose(topology_energy, topology_units * p.energy_per_cost_unit, rtol=0.0, atol=1e-12)
        and feedback_units >= 0
        and np.isclose(feedback_energy, feedback_units * p.energy_per_cost_unit, rtol=0.0, atol=1e-12)
    )
    endpoint = _probe_endpoint(sim, seed=int(seed), p=p)
    valid = bool(
        source_health_480
        and minimum_alive_met
        and manipulation_exact
        and turnover_exposed
        and topology_mutation_absent
        and scaffold_exact
        and physical_exact
        and endpoint["cut_controls_exact"]
    )
    return {
        "arm": arm,
        "checkpoint_records": records,
        "d1n_source_health_records": health_records,
        "source_health_480_ready": source_health_480,
        "minimum_alive_met": minimum_alive_met,
        "feedback_mutation_and_birth_turnover_exposed": turnover_exposed,
        "topology_mutation_absent": topology_mutation_absent,
        "topology_scaffold_exact": scaffold_exact,
        "physical_cost_contract_exact": physical_exact,
        "manipulation_exact": manipulation_exact,
        "shuffle_eligible_rows": eligible,
        "shuffle_permuted_rows": permuted,
        "shuffle_fixed_points": fixed,
        "feedback_accounting_delta": feedback_delta,
        "topology_accounting_delta": topology_delta,
        "endpoint_structure_probe": endpoint,
        "valid": valid,
        "state_sha256": _state_sha(sim),
    }


def run_study(turnover: str | Path, subject_base: str | Path, health_contract: str | Path, *, output_dir: str | Path, overwrite: bool = False) -> dict[str, Any]:
    p = Parameters(); p.validate()
    root = Path(output_dir).expanduser().resolve(); _prepare_output(root, overwrite=overwrite)
    turnover_path = Path(turnover).resolve(); subject_path = Path(subject_base).resolve(); health_path = Path(health_contract).resolve()
    if _sha256_file(turnover_path) != TURNOVER_SOURCE_SHA or _sha256_file(subject_path) != SUBJECT_BASE_SHA:
        raise ValueError("FB-M1 frozen source config identity changed")
    if contract_sha256(load_contract(health_path)) != D1N_CONTRACT_SHA256:
        raise ValueError("FB-M1 frozen D1-N health contract changed")
    merged = root / "merged_source_config.json"
    base = _base_config(turnover_path, subject_path, merged, p)

    with ProcessPoolExecutor(max_workers=len(p.seeds)) as executor:
        futures = {
            seed: executor.submit(_prepare_source, base, seed=int(seed), output=root / f"seed_{seed}", p=p)
            for seed in p.seeds
        }
        sources = {seed: future.result() for seed, future in futures.items()}

    with ProcessPoolExecutor(max_workers=len(p.seeds) * len(ARMS)) as executor:
        futures = {
            (seed, arm): executor.submit(
                _run_arm,
                sources[seed]["checkpoint"], arm, str(root / f"seed_{seed}" / arm), p, str(health_path), int(seed)
            )
            for seed in p.seeds for arm in ARMS
        }
        arms = {key: future.result() for key, future in futures.items()}

    records: list[dict[str, Any]] = []
    valid_count = 0
    interaction_positive = 0
    fraction_positive = 0
    intact_nondegenerate = 0
    for seed in p.seeds:
        intact = arms[(seed, ARMS[0])]; shuffled = arms[(seed, ARMS[1])]
        i_probe = intact["endpoint_structure_probe"]; s_probe = shuffled["endpoint_structure_probe"]
        delta_rms = float(i_probe["mean_action_conditioned_interaction_rms"] - s_probe["mean_action_conditioned_interaction_rms"])
        delta_fraction = float(i_probe["mean_interaction_fraction"] - s_probe["mean_interaction_fraction"])
        seed_valid = bool(intact["valid"] and shuffled["valid"])
        if seed_valid:
            valid_count += 1
            interaction_positive += int(delta_rms > 0.0)
            fraction_positive += int(delta_fraction > 0.0)
            intact_nondegenerate += int(
                float(i_probe["mean_action_conditioned_interaction_rms"]) > p.probe_nondegenerate_interaction_rms
            )
        record = {
            "schema": RECORD_SCHEMA,
            "project_version": __version__,
            "seed": int(seed),
            "shared_checkpoint_sha256": sources[seed]["checkpoint_sha256"],
            "source_config_sha256": sources[seed]["source_config_sha256"],
            "scaffold": sources[seed]["scaffold"],
            "source_neutrality": sources[seed]["source_neutrality"],
            "arms": {ARMS[0]: intact, ARMS[1]: shuffled},
            "endpoint_mean_interaction_rms_shift": delta_rms,
            "endpoint_mean_interaction_fraction_shift": delta_fraction,
            "seed_valid": seed_valid,
        }
        record["record_sha256"] = _canonical_sha256(record)
        _write_json(root / f"seed_{seed}" / "seed_record.json", record)
        records.append(record)

    qualified = bool(
        valid_count == len(p.seeds)
        and interaction_positive >= p.required_directional_sources
        and fraction_positive >= p.required_directional_sources
        and intact_nondegenerate >= p.required_directional_sources
    )
    report = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "mixing_standing_variation_study_sha256": MIXING_STUDY_SHA,
        "turnover_config": turnover_path.as_posix(),
        "turnover_config_sha256": _sha256_file(turnover_path),
        "subject_base_config": subject_path.as_posix(),
        "subject_base_config_sha256": _sha256_file(subject_path),
        "source_health_contract": health_path.as_posix(),
        "source_health_contract_canonical_sha256": contract_sha256(load_contract(health_path)),
        "parameters": asdict(p),
        "arms": list(ARMS),
        "seed_records": records,
        "valid_source_count": int(valid_count),
        "positive_endpoint_interaction_rms_source_count": int(interaction_positive),
        "positive_endpoint_interaction_fraction_source_count": int(fraction_positive),
        "intact_nondegenerate_interaction_source_count": int(intact_nondegenerate),
        "qualified": qualified,
        "primary_endpoint": "structure-only Action-conditioned Objective-Fact interaction RMS",
        "secondary_required_endpoint": "structure-only interaction fraction",
        "chronic_population_path_and_gate_metrics_descriptive_only": True,
        "endpoint_probe_clears_lifetime_state_feedback_and_ecology": True,
        "topology_mutation_during_chronic_selection": False,
        "bootstrap_counted_as_evolved_topology": False,
        "general_reinforcement_learning_claim_authorized": False,
        "general_topology_evolution_claim_authorized": False,
        "next_if_qualified": "independent common-garden behavioral feedback-dependence qualification on heritable structures",
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def verify_target(path: str | Path) -> dict[str, Any]:
    target_path = Path(path).resolve(); payload = json.loads(target_path.read_text(encoding="utf-8")); p = Parameters(); p.validate()
    checks = {
        "schema": payload.get("schema") == TARGET_SCHEMA,
        "status": payload.get("status") == "PREREGISTERED",
        "stage": payload.get("stage") == STAGE,
        "mixing_study_sha": payload.get("mixing_standing_variation_study_sha256") == MIXING_STUDY_SHA,
        "seeds": tuple(payload.get("seeds", ())) == p.seeds == _derived_seeds(),
        "arms": tuple(payload.get("arms", ())) == ARMS,
        "turnover_sha": _sha256_file(Path(payload["turnover_source_config"])) == TURNOVER_SOURCE_SHA == payload.get("turnover_source_config_sha256"),
        "subject_base_sha": _sha256_file(Path(payload["subject_base_config"])) == SUBJECT_BASE_SHA == payload.get("subject_base_config_sha256"),
        "health_canonical_sha": contract_sha256(load_contract(Path(payload["source_health_contract"]))) == D1N_CONTRACT_SHA256 == payload.get("source_health_contract_canonical_sha256"),
        "branch_ticks": payload.get("branch_ticks") == p.branch_ticks,
        "checkpoints": tuple(payload.get("checkpoints", ())) == p.checkpoints,
        "sample": payload.get("endpoint_structure_sample") == p.endpoint_structure_sample,
        "probe_steps": payload.get("probe_activation_steps") == p.probe_activation_steps,
        "probe_amplitude": payload.get("probe_fact_amplitude") == p.probe_fact_amplitude,
        "directional_gate": payload.get("required_directional_sources") == p.required_directional_sources,
        "probe_nondegenerate_floor": payload.get("probe_nondegenerate_interaction_rms") == p.probe_nondegenerate_interaction_rms,
        "probe_cut_tolerance": payload.get("probe_cut_tolerance") == p.probe_cut_tolerance,
        "topology_mutation_disabled": payload.get("topology_mutation_during_chronic_selection") is False,
        "feedback_mutation_probability": payload.get("chronic_structure", {}).get("feedback_mutation_probability") == p.feedback_mutation_probability,
        "feedback_field_mutation_probability": payload.get("chronic_structure", {}).get("feedback_field_mutation_probability") == p.feedback_field_mutation_probability,
        "feedback_max_paths": payload.get("chronic_structure", {}).get("feedback_max_paths") == p.feedback_max_paths,
        "topology_node_cost": payload.get("chronic_structure", {}).get("topology_node_cost_units") == p.topology_node_cost_units,
        "topology_edge_cost": payload.get("chronic_structure", {}).get("topology_edge_cost_units") == p.topology_edge_cost_units,
        "feedback_path_cost": payload.get("chronic_structure", {}).get("feedback_path_cost_units") == p.feedback_path_cost_units,
        "physical_scale": payload.get("chronic_structure", {}).get("energy_per_cost_unit") == p.energy_per_cost_unit,
    }
    return {
        "schema": "se-subject-vm-feedback-mixing-interaction-selection-target-verification-v1",
        "target": target_path.as_posix(),
        "checks": checks,
        "passed": bool(all(checks.values())),
    }


def pack_results(target: str | Path, output_root: str | Path, output: str | Path) -> Path:
    target_path = Path(target).resolve(); root = Path(output_root).resolve(); report_path = root / "study_report.json"
    if not report_path.exists():
        raise FileNotFoundError("FB-M1 study_report.json is missing")
    report = json.loads(report_path.read_text(encoding="utf-8"))
    files: list[tuple[Path, str]] = [(target_path, target_path.name), (report_path, "study_report.json")]
    for record in report.get("seed_records", []):
        seed = int(record["seed"]); path = root / f"seed_{seed}" / "seed_record.json"
        if not path.exists(): raise FileNotFoundError(f"missing FB-M1 seed record: {path}")
        files.append((path, f"seed_{seed}/seed_record.json"))
    manifest = {
        "schema": BUNDLE_SCHEMA,
        "target_sha256": _sha256_file(target_path),
        "study_sha256": report.get("study_sha256"),
        "qualified": report.get("qualified"),
        "files": {arc: _sha256_file(path) for path, arc in files},
    }
    out = Path(output).resolve(); out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path, arc in files: archive.write(path, arcname=arc)
        archive.writestr("RESULT_BUNDLE_MANIFEST.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(); sub = parser.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("verify-target"); verify.add_argument("--target", required=True)
    run = sub.add_parser("run"); run.add_argument("--target", required=True); run.add_argument("--output-root", required=True); run.add_argument("--overwrite", action="store_true")
    status = sub.add_parser("status"); status.add_argument("--target", required=True); status.add_argument("--output-root", required=True)
    pack = sub.add_parser("pack-results"); pack.add_argument("--target", required=True); pack.add_argument("--output-root", required=True); pack.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.command == "verify-target":
        result = verify_target(args.target); print(json.dumps(result, ensure_ascii=False, sort_keys=True)); raise SystemExit(0 if result["passed"] else 2)
    target = json.loads(Path(args.target).read_text(encoding="utf-8"))
    if args.command == "run":
        verification = verify_target(args.target)
        if not verification["passed"]: raise SystemExit("FB-M1 target verification failed")
        report = run_study(target["turnover_source_config"], target["subject_base_config"], target["source_health_contract"], output_dir=args.output_root, overwrite=args.overwrite)
        print(json.dumps({"study_sha256": report["study_sha256"], "qualified": report["qualified"]}, ensure_ascii=False)); return
    if args.command == "status":
        path = Path(args.output_root).resolve() / "study_report.json"
        if not path.exists():
            print(json.dumps({"complete": False}, ensure_ascii=False)); return
        report = json.loads(path.read_text(encoding="utf-8")); print(json.dumps({"complete": True, "study_sha256": report.get("study_sha256"), "qualified": report.get("qualified"), "valid_source_count": report.get("valid_source_count")}, ensure_ascii=False)); return
    print(pack_results(args.target, args.output_root, args.output))


if __name__ == "__main__":
    main()
