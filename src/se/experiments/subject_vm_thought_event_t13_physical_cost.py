"""T13 shared-source physical recall-cost coupling and ablation audit.

The runtime conversion is value-free: declared T12 count units are multiplied
by one energy conversion factor and settled with ordinary existence costs.  A
shared full-world checkpoint supplies all branches.  The study contains a
study-only no-recall cost-matched control; it is not a production reward or
fitness mechanism.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
from types import MethodType
from typing import Any

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..runtime.sim import Simulation
from ..subject_vm import (
    ACTIVATION_PHASE_MASK,
    OP_LINEAR,
    OP_TANH,
    SUBJECT_VM_RECALL_PHYSICAL_COST_DISABLED_SCHEMA,
    SUBJECT_VM_RECALL_PHYSICAL_COST_SCHEMA,
    SUBJECT_VM_RECALL_STRUCTURE_COST_SCHEMA,
    SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
    SubjectVMRecallPhysicalCostBatch,
    SubjectVMRecallPhysicalCostConfig,
    SubjectVMRecallStructureCostConfig,
    SubjectVMRecallStructureEvolutionConfig,
    SubjectVMThoughtEventRecallConfig,
    build_recall_physical_cost_batch,
    recall_structure_cost_rows,
    validate_subject_vm_config,
)
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output

T13_STUDY_SCHEMA = "se-subject-vm-thought-event-t13-physical-cost-study-v1"
T13_RECORD_SCHEMA = "se-subject-vm-thought-event-t13-physical-cost-seed-record-v1"

ARMS = (
    "accounting-only",
    "physical-all-components",
    "physical-structure-only",
    "physical-operation-only",
    "zero-content-equal-cost-control",
    "no-recall-cost-matched-control",
)
PHENOTYPES = (
    "disabled",
    "low",
    "medium",
    "alternate-port",
    "high-cross-region",
)


@dataclass(frozen=True)
class ThoughtEventT13Parameters:
    seeds: tuple[int, ...]
    cohort_size: int = 8
    source_ticks: int = 1
    branch_ticks: int = 8
    energy_per_cost_unit: float = 0.0005
    recall_node: int = 8
    target_node: int = 11
    cross_region_node: int = 1
    route_edge: int = 1

    @property
    def population(self) -> int:
        return self.cohort_size * len(PHENOTYPES)

    def validate(self) -> None:
        if len(self.seeds) < 3 or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("T13 requires at least three unique seeds")
        if self.cohort_size != 8 or self.source_ticks != 1 or self.branch_ticks != 8:
            raise ValueError("T13 cohort/source/branch contract changed")
        if float(self.energy_per_cost_unit) != 0.0005:
            raise ValueError("T13 energy conversion changed")
        if (self.recall_node, self.target_node, self.cross_region_node, self.route_edge) != (8, 11, 1, 1):
            raise ValueError("T13 graph contract changed")


def _count_cost() -> SubjectVMRecallStructureCostConfig:
    return SubjectVMRecallStructureCostConfig(
        schema=SUBJECT_VM_RECALL_STRUCTURE_COST_SCHEMA,
        enabled=True,
        active_path_base_cost_units=2,
        ingress_coordinate_cost_units=3,
        gate_quantum=0.25,
        gate_quantum_cost_units=1,
        routed_edge_base_cost_units=5,
        edge_gate_quantum=0.5,
        edge_gate_quantum_cost_units=2,
        bandwidth_quantum=1.0,
        bandwidth_quantum_cost_units=1,
        cross_region_edge_cost_units=7,
        neutralized_path_cost_units=11,
        neutralized_edge_cost_units=13,
    )


def _physical(enabled: bool, *, structure: bool = False, search: bool = False, read: bool = False, ingress: bool = False, energy_per_unit: float = 0.0005) -> SubjectVMRecallPhysicalCostConfig:
    if not enabled:
        return SubjectVMRecallPhysicalCostConfig()
    return SubjectVMRecallPhysicalCostConfig(
        schema=SUBJECT_VM_RECALL_PHYSICAL_COST_SCHEMA,
        enabled=True,
        energy_per_cost_unit=float(energy_per_unit),
        include_structure_maintenance=bool(structure),
        include_search=bool(search),
        include_read=bool(read),
        include_ingress=bool(ingress),
    )


def _subject_vm_with_coupling(base: Any, *, content_mode: str, physical: SubjectVMRecallPhysicalCostConfig) -> Any:
    count = replace(_count_cost(), physical_coupling=physical)
    evolution = SubjectVMRecallStructureEvolutionConfig(
        schema=SUBJECT_VM_RECALL_STRUCTURE_EVOLUTION_SCHEMA,
        enabled=True,
        mutation_probability=0.0,
        port_mutation_probability=0.0,
        gate_mutation_probability=0.0,
        routing_mutation_probability=0.0,
        gate_mutation_std=0.25,
        gate_min=-2.0,
        gate_max=2.0,
        birth_mutation_base_cost_units=0,
        birth_mutation_per_field_cost_units=0,
        maintenance_per_active_path_tick_cost_units=0,
        maintenance_per_routed_edge_tick_cost_units=0,
        phenotype_cost=count,
    )
    recall = SubjectVMThoughtEventRecallConfig(
        schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
        enabled=True,
        content_mode=content_mode,
        min_age_ticks=1,
        max_ingress_paths=1,
        search_per_slot_cost_units=1,
        read_base_cost_units=2,
        read_per_coordinate_cost_units=1,
        ingress_per_path_cost_units=3,
        structure_evolution=evolution,
    )
    svm = replace(base.subject_vm, thought_event=replace(base.subject_vm.thought_event, recall=recall))
    validate_subject_vm_config(svm)
    return svm


def _base_config(base: Any, *, seed: int, p: ThoughtEventT13Parameters) -> Any:
    svm = _subject_vm_with_coupling(base, content_mode="identity", physical=_physical(False))
    return replace(
        base,
        run=replace(base.run, seed=int(seed), ticks=p.source_ticks + p.branch_ticks, full_checkpoint_enabled=False, checkpoint_ticks=()),
        world=replace(base.world, initial_entities=p.population, max_entities=p.population),
        entities=replace(base.entities, initial_energy=3.0, max_energy=5.0, reproduction_threshold=10.0, max_age=10000),
        subject_vm=svm,
    )


def _apply_branch_config(sim: Simulation, *, content_mode: str, physical: SubjectVMRecallPhysicalCostConfig) -> None:
    svm = _subject_vm_with_coupling(sim.cfg, content_mode=content_mode, physical=physical)
    sim.cfg = replace(sim.cfg, subject_vm=svm)
    sim.entities.cfg = sim.cfg
    sim.subject_vm.cfg = svm
    if sim.subject_vm.storage is not None:
        sim.subject_vm.storage.cfg = svm
    if sim.subject_vm.trace_storage is not None:
        sim.subject_vm.trace_storage.cfg = svm
    if sim.subject_vm.thought_event_arena is not None:
        sim.subject_vm.thought_event_arena.cfg = svm


def _phenotype_rows(p: ThoughtEventT13Parameters) -> dict[str, np.ndarray]:
    return {
        name: np.arange(index * p.cohort_size, (index + 1) * p.cohort_size, dtype=np.int32)
        for index, name in enumerate(PHENOTYPES)
    }


def _prime_source(sim: Simulation, p: ThoughtEventT13Parameters) -> dict[str, Any]:
    storage = sim.subject_vm.storage
    if storage is None:
        raise ValueError("T13 requires Subject VM storage")
    rows_by = _phenotype_rows(p)
    all_rows = np.concatenate(tuple(rows_by.values()))
    storage.initialize_rows(
        all_rows,
        sim.entities.entity_id[all_rows],
        sim.entities.primary_subject_id[all_rows],
    )
    for row in all_rows.tolist():
        for node, phase, trace_port in (
            (p.recall_node, 0, -1),
            (9, 0, 27),
            (10, 0, 3),
            (p.target_node, 1, 29),
            (p.cross_region_node, 0, 28),
        ):
            storage.node_expressed[row, node] = True
            storage.node_operator_id[row, node] = np.uint16(OP_LINEAR if node in {p.recall_node, p.cross_region_node} else OP_TANH)
            storage.node_activation_phase[row, node] = np.uint16(phase)
            input_port = 0 if node == 9 else 1 if node == 10 else -1
            storage.node_input_port[row, node] = np.int16(input_port)
            storage.node_input_gate[row, node] = np.float32(1.0 if input_port >= 0 else 0.0)
            storage.node_output_port[row, node] = np.int16(-1)
            storage.node_output_gate[row, node] = np.float32(0.0)
            storage.node_trace_port[row, node] = np.int16(trace_port)
            storage.node_trace_gate[row, node] = np.float32(1.0 if trace_port >= 0 else 0.0)
            storage.node_recall_port[row, node] = np.int16(-1)
            storage.node_recall_gate[row, node] = np.float32(0.0)
    specs = {
        "disabled": (-1, 0.0, 0.0, 0.0, False),
        "low": (27, 0.25, 0.5, 1.0, False),
        "medium": (27, 0.75, 1.0, 4.0, False),
        "alternate-port": (3, 0.75, 1.0, 4.0, False),
        "high-cross-region": (27, 1.5, 1.5, 8.0, True),
    }
    for name, rows in rows_by.items():
        port, gate, edge_gate, bandwidth, cross = specs[name]
        for row in rows.tolist():
            source = p.cross_region_node if cross else p.recall_node
            storage.node_recall_port[row, source] = np.int16(port)
            storage.node_recall_gate[row, source] = np.float32(gate)
            if port >= 0:
                storage.edge_expressed[row, p.route_edge] = True
                storage.edge_source[row, p.route_edge] = np.int32(source)
                storage.edge_target[row, p.route_edge] = np.int32(p.target_node)
                storage.edge_forward_gate[row, p.route_edge] = np.float32(edge_gate)
                storage.edge_delay[row, p.route_edge] = np.uint16(0)
                storage.edge_bandwidth[row, p.route_edge] = np.float32(bandwidth)
                storage.edge_phase_mask[row, p.route_edge] = np.uint8(ACTIVATION_PHASE_MASK)
    storage.validate_internal()
    breakdown = recall_structure_cost_rows(storage, all_rows, sim.subject_vm.cfg.thought_event.recall.structure_evolution.phenotype_cost)
    per_row = {str(int(row)): int(cost) for row, cost in zip(all_rows.tolist(), breakdown.total_cost_units.tolist(), strict=True)}
    return {
        "rows_by_phenotype": {key: value.tolist() for key, value in rows_by.items()},
        "structure_cost_units_by_row": per_row,
        "structure_cost_range": [int(np.min(breakdown.total_cost_units)), int(np.max(breakdown.total_cost_units))],
    }


def _matched_cost_hook(sim: Simulation, source_profile: dict[str, Any], p: ThoughtEventT13Parameters) -> None:
    storage = sim.subject_vm.storage
    if storage is None:
        raise ValueError("T13 no-recall control requires storage")
    all_rows = np.arange(p.population, dtype=np.int32)
    structure = np.asarray([source_profile["structure_cost_units_by_row"][str(int(row))] for row in all_rows], dtype=np.int64)
    active = structure > 0
    for row in all_rows.tolist():
        nodes = np.flatnonzero(storage.node_recall_port[row] >= 0)
        storage.node_recall_port[row, nodes] = np.int16(-1)
        storage.node_recall_gate[row, nodes] = np.float32(0.0)
        routed = np.flatnonzero(storage.edge_expressed[row] & np.isin(storage.edge_source[row], nodes))
        storage.edge_expressed[row, routed] = False
    storage.validate_internal()
    physical_cfg = sim.subject_vm.cfg.thought_event.recall.structure_evolution.phenotype_cost.physical_coupling

    def matched(self: Any, rows: np.ndarray, *, tick: int) -> SubjectVMRecallPhysicalCostBatch:
        normalized = np.asarray(rows, dtype=np.int32)
        source_indices = normalized.astype(np.int64)
        selected = active[source_indices]
        search = selected.astype(np.int64) * int(self.thought_event_arena.capacity) * int(self.cfg.thought_event.recall.search_per_slot_cost_units)
        read = selected.astype(np.int64) * (int(self.cfg.thought_event.recall.read_base_cost_units) + int(self.thought_event_arena.token_width) * int(self.cfg.thought_event.recall.read_per_coordinate_cost_units))
        ingress = selected.astype(np.int64) * int(self.cfg.thought_event.recall.ingress_per_path_cost_units)
        return build_recall_physical_cost_batch(
            tick=tick, rows=normalized, physical_cfg=physical_cfg,
            structure_cost_units=structure[source_indices], search_cost_units=search,
            read_cost_units=read, ingress_cost_units=ingress,
        )
    sim.subject_vm.recall_physical_cost_for_rows = MethodType(matched, sim.subject_vm)


def _arm_physical(arm: str, p: ThoughtEventT13Parameters) -> tuple[str, SubjectVMRecallPhysicalCostConfig]:
    if arm == "accounting-only":
        return "identity", _physical(False)
    if arm == "physical-all-components" or arm == "no-recall-cost-matched-control":
        return "identity", _physical(True, structure=True, search=True, read=True, ingress=True, energy_per_unit=p.energy_per_cost_unit)
    if arm == "physical-structure-only":
        return "identity", _physical(True, structure=True, energy_per_unit=p.energy_per_cost_unit)
    if arm == "physical-operation-only":
        return "identity", _physical(True, search=True, read=True, ingress=True, energy_per_unit=p.energy_per_cost_unit)
    if arm == "zero-content-equal-cost-control":
        return "zero-content-control", _physical(True, structure=True, search=True, read=True, ingress=True, energy_per_unit=p.energy_per_cost_unit)
    raise ValueError(f"unsupported T13 arm: {arm}")


def _cohort_summary(sim: Simulation, rows_by: dict[str, np.ndarray]) -> dict[str, Any]:
    return {
        name: {
            "alive": int(np.count_nonzero(sim.entities.alive[rows])),
            "energy_mean": float(np.mean(sim.entities.energy[rows], dtype=np.float64)),
            "energy_min": float(np.min(sim.entities.energy[rows])),
            "energy_max": float(np.max(sim.entities.energy[rows])),
        }
        for name, rows in rows_by.items()
    }


def _run_arm(checkpoint: Path, *, arm: str, output: Path, source_profile: dict[str, Any], p: ThoughtEventT13Parameters) -> dict[str, Any]:
    sim = Simulation.from_checkpoint(checkpoint, output, backend="cpu", until_tick=p.source_ticks + p.branch_ticks)
    content_mode, physical = _arm_physical(arm, p)
    _apply_branch_config(sim, content_mode=content_mode, physical=physical)
    rows_by = {key: np.asarray(value, dtype=np.int32) for key, value in source_profile["rows_by_phenotype"].items()}
    if arm == "no-recall-cost-matched-control":
        _matched_cost_hook(sim, source_profile, p)
    initial_energy = sim.entities.energy.copy()
    step_records: list[dict[str, Any]] = []
    for _ in range(p.branch_ticks):
        before = sim.entities.energy.copy()
        stats = sim.step()
        step_records.append({
            "tick": int(sim.tick - 1),
            "alive": int(np.count_nonzero(sim.entities.alive)),
            "births": int(stats.births),
            "deaths": int(stats.deaths),
            "physical_cost_units": int(stats.subject_vm_recall_physical_cost_units),
            "structure_cost_units": int(stats.subject_vm_recall_structure_cost_units),
            "search_cost_units": int(stats.subject_vm_recall_search_cost_units),
            "read_cost_units": int(stats.subject_vm_recall_read_cost_units),
            "ingress_cost_units": int(stats.subject_vm_recall_ingress_cost_units),
            "physical_energy": float(stats.subject_vm_recall_physical_energy),
            "energy_before_total": float(np.sum(before, dtype=np.float64)),
            "energy_after_total": float(np.sum(sim.entities.energy, dtype=np.float64)),
        })
    arena = sim.subject_vm.thought_event_arena
    token29 = {}
    if arena is not None:
        for name, rows in rows_by.items():
            values = []
            for row in rows.tolist():
                slot = arena.latest_slot(row)
                values.append(0.0 if slot is None else float(arena.token[row, slot, 29]))
            token29[name] = values
    return {
        "arm": arm,
        "initial_energy_sha256": hashlib.sha256(np.ascontiguousarray(initial_energy).tobytes()).hexdigest(),
        "step_records": step_records,
        "final_alive": int(np.count_nonzero(sim.entities.alive)),
        "total_births": int(sim.total_births),
        "total_deaths": int(sim.total_deaths),
        "final_energy_total": float(np.sum(sim.entities.energy, dtype=np.float64)),
        "final_energy_sha256": hashlib.sha256(np.ascontiguousarray(sim.entities.energy).tobytes()).hexdigest(),
        "action_counts": sim.action_counts.astype(int).tolist(),
        "cohorts": _cohort_summary(sim, rows_by),
        "latest_token_coordinate_29": token29,
        "physical_config": asdict(physical),
        "study_only_external_cost_match": arm == "no-recall-cost-matched-control",
    }


def run_t13_study(config_path: str | Path, *, output_dir: str | Path, parameters: ThoughtEventT13Parameters, overwrite: bool = False) -> dict[str, Any]:
    parameters.validate()
    config_source = Path(config_path).expanduser().resolve()
    root = Path(output_dir).expanduser().resolve()
    _prepare_output(root, overwrite=overwrite)
    base = load_config(config_source)
    seed_records = []
    for seed in parameters.seeds:
        seed_root = root / f"seed_{seed}"
        source_cfg = _base_config(base, seed=seed, p=parameters)
        source = Simulation(source_cfg, seed_root / "source", backend="cpu")
        profile = _prime_source(source, parameters)
        source.step()
        checkpoint = source.save_full_checkpoint(seed_root / "shared_source.sechk")
        checkpoint_sha = _sha256_file(checkpoint)
        source_energy_sha = hashlib.sha256(np.ascontiguousarray(source.entities.energy).tobytes()).hexdigest()
        arms = {
            arm: _run_arm(checkpoint, arm=arm, output=seed_root / arm, source_profile=profile, p=parameters)
            for arm in ARMS
        }
        record = {
            "schema": T13_RECORD_SCHEMA,
            "project_version": __version__,
            "seed": int(seed),
            "shared_checkpoint": checkpoint.relative_to(root).as_posix(),
            "shared_checkpoint_sha256": checkpoint_sha,
            "shared_source_tick": int(source.tick),
            "shared_source_alive": int(np.count_nonzero(source.entities.alive)),
            "shared_source_energy_sha256": source_energy_sha,
            "source_profile": profile,
            "arms": arms,
        }
        record["record_sha256"] = _canonical_sha256(record)
        _write_json(seed_root / "seed_record.json", record)
        seed_records.append(record)
    report = {
        "schema": T13_STUDY_SCHEMA,
        "project_version": __version__,
        "config": config_source.name,
        "config_file_sha256": _sha256_file(config_source),
        "parameters": asdict(parameters),
        "arms": list(ARMS),
        "seed_records": seed_records,
        "physical_settlement_path": "ordinary end-of-tick entity energy settlement",
        "objective_fact_or_value_used": False,
        "natural_selection_tested": False,
        "turnover_qualified": False,
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def _parse_seeds(raw: str) -> tuple[int, ...]:
    return tuple(int(item) for item in raw.split(",") if item.strip())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--seeds", default="13601,13602,13603,13604,13605,13606,13607,13608,13609")
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    result = run_t13_study(args.config, output_dir=args.output, parameters=ThoughtEventT13Parameters(seeds=_parse_seeds(args.seeds)), overwrite=args.overwrite)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
