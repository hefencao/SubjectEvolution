"""T14 shared-source turnover qualification under physical recall cost.

The study uses a D1-N-derived ecological turnover substrate: its world, resources, reproduction/death, information, social and control sections are retained, while incompatible legacy action routers are not imported.  A single
source checkpoint contains four inherited, readout-only recall phenotypes.
Branches then compare accounting-only, physical identity, physical zero-content
and a study-only no-recall counterfactual cost match for 480 real simulation
steps with ordinary births and deaths.

The no-recall cost match disables recalled content and parent links while
settling the exact counterfactual structure/search/read/ingress cost that the
stored inherited structure would have incurred.  It is an experimental
ablation, not a production reward, value or cognition mechanism.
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
    SubjectVMRecallPhysicalCostBatch,
    SubjectVMThoughtEventRecallAccounting,
    build_recall_physical_cost_batch,
    recall_structure_cost_rows,
)
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output
from .subject_vm_thought_event_t13_physical_cost import (
    _apply_branch_config,
    _physical,
)

T14_STUDY_SCHEMA = "se-subject-vm-thought-event-t14-turnover-study-v1"
T14_RECORD_SCHEMA = "se-subject-vm-thought-event-t14-turnover-seed-record-v1"

ARMS = (
    "accounting-only",
    "physical-identity",
    "zero-content-equal-cost-control",
    "no-recall-cost-matched-control",
)
PHENOTYPES = ("disabled", "low", "medium", "high-cross-region")


@dataclass(frozen=True)
class ThoughtEventT14Parameters:
    seeds: tuple[int, ...]
    source_ticks: int = 1
    branch_ticks: int = 480
    checkpoints: tuple[int, ...] = (120, 240, 360, 480)
    initial_population: int = 128
    energy_per_cost_unit: float = 0.0005
    recall_node: int = 8
    target_node: int = 11
    cross_region_node: int = 1
    route_edge: int = 1

    def validate(self) -> None:
        if len(self.seeds) != 3 or len(set(self.seeds)) != 3:
            raise ValueError("T14 turnover qualification requires exactly three unique seeds")
        if (self.source_ticks, self.branch_ticks, self.checkpoints) != (1, 480, (120, 240, 360, 480)):
            raise ValueError("T14 source/branch/checkpoint contract changed")
        if self.initial_population != 128:
            raise ValueError("T14 initial population must remain 128")
        if float(self.energy_per_cost_unit) != 0.0005:
            raise ValueError("T14 must use the T13 frozen energy conversion")
        if (self.recall_node, self.target_node, self.cross_region_node, self.route_edge) != (8, 11, 1, 1):
            raise ValueError("T14 graph contract changed")


def _merge_turnover_subject_vm(turnover_config: Path, subject_vm_config: Path, output: Path) -> Path:
    turnover = json.loads(turnover_config.read_text(encoding="utf-8"))
    payload = json.loads(subject_vm_config.read_text(encoding="utf-8"))
    for section in ("run", "world", "environment", "entities", "information", "social", "control", "functional_modules", "physiology"):
        payload[section] = turnover[section]
    payload["run"]["ticks"] = 481
    payload["run"]["full_checkpoint_enabled"] = False
    payload["run"]["checkpoint_ticks"] = []
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return output


def _phenotype_rows(active_rows: np.ndarray) -> dict[str, np.ndarray]:
    rows = np.asarray(active_rows, dtype=np.int32)
    if rows.size != 128:
        raise ValueError("T14 source must begin with 128 living entities")
    return {
        name: rows[index * 32 : (index + 1) * 32].copy()
        for index, name in enumerate(PHENOTYPES)
    }


def _prime_source(sim: Simulation, p: ThoughtEventT14Parameters) -> dict[str, Any]:
    storage = sim.subject_vm.storage
    if storage is None:
        raise ValueError("T14 requires Subject VM storage")
    active_rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    rows_by = _phenotype_rows(active_rows)
    storage.initialize_rows(
        active_rows,
        sim.entities.entity_id[active_rows],
        sim.entities.primary_subject_id[active_rows],
    )
    for row in active_rows.tolist():
        for node, phase, trace_port in (
            (p.recall_node, 0, -1),
            (9, 0, 27),
            (10, 0, 3),
            (p.target_node, 1, 29),
            (p.cross_region_node, 0, 28),
        ):
            storage.node_expressed[row, node] = True
            storage.node_operator_id[row, node] = np.uint16(
                OP_LINEAR if node in {p.recall_node, p.cross_region_node} else OP_TANH
            )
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
    cost_cfg = sim.subject_vm.cfg.thought_event.recall.structure_evolution.phenotype_cost
    breakdown = recall_structure_cost_rows(storage, active_rows, cost_cfg)
    founder_lineage_to_phenotype: dict[str, str] = {}
    for name, rows in rows_by.items():
        for row in rows.tolist():
            founder_lineage_to_phenotype[str(int(sim.entities.lineage_id[row]))] = name
    return {
        "rows_by_phenotype": {key: value.tolist() for key, value in rows_by.items()},
        "founder_lineage_to_phenotype": founder_lineage_to_phenotype,
        "structure_cost_range": [int(np.min(breakdown.total_cost_units)), int(np.max(breakdown.total_cost_units))],
        "structure_cost_unique": sorted(set(int(value) for value in breakdown.total_cost_units.tolist())),
    }


def _apply_arm(sim: Simulation, arm: str, p: ThoughtEventT14Parameters) -> None:
    if arm == "accounting-only":
        _apply_branch_config(sim, content_mode="identity", physical=_physical(False))
    elif arm == "physical-identity":
        _apply_branch_config(
            sim,
            content_mode="identity",
            physical=_physical(True, structure=True, search=True, read=True, ingress=True, energy_per_unit=p.energy_per_cost_unit),
        )
    elif arm == "zero-content-equal-cost-control":
        _apply_branch_config(
            sim,
            content_mode="zero-content-control",
            physical=_physical(True, structure=True, search=True, read=True, ingress=True, energy_per_unit=p.energy_per_cost_unit),
        )
    elif arm == "no-recall-cost-matched-control":
        _apply_branch_config(
            sim,
            content_mode="identity",
            physical=_physical(True, structure=True, search=True, read=True, ingress=True, energy_per_unit=p.energy_per_cost_unit),
        )
        _install_no_recall_cost_match(sim)
    else:
        raise ValueError(f"unsupported T14 arm: {arm}")


def _counterfactual_batch(runtime: Any, rows: np.ndarray, *, tick: int) -> SubjectVMRecallPhysicalCostBatch:
    normalized = np.asarray(rows, dtype=np.int32)
    storage = runtime.storage
    arena = runtime.thought_event_arena
    if storage is None or arena is None:
        raise ValueError("T14 no-recall control requires storage and arena")
    recall_cfg = runtime.cfg.thought_event.recall
    phenotype_cfg = recall_cfg.structure_evolution.phenotype_cost
    breakdown = recall_structure_cost_rows(storage, normalized, phenotype_cfg)
    configured = np.zeros(normalized.size, dtype=bool)
    gates = np.zeros(normalized.size, dtype=np.float32)
    for index, row in enumerate(normalized.tolist()):
        paths = np.flatnonzero(storage.node_expressed[row] & (storage.node_recall_port[row] >= 0))
        if paths.size > 1:
            raise ValueError("T14 supports one recall ingress path")
        if paths.size == 1:
            configured[index] = True
            gates[index] = storage.node_recall_gate[row, int(paths[0])]
    eligible = configured & (gates != 0.0)
    selection = arena.select_latest_prior(
        normalized,
        tick=int(tick),
        accounting=SubjectVMThoughtEventRecallAccounting(),
        eligible=eligible,
    )
    search = eligible.astype(np.int64) * int(arena.capacity) * int(recall_cfg.search_per_slot_cost_units)
    read = selection.selected.astype(np.int64) * (
        int(recall_cfg.read_base_cost_units)
        + int(arena.token_width) * int(recall_cfg.read_per_coordinate_cost_units)
    )
    ingress = (selection.selected & eligible).astype(np.int64) * int(recall_cfg.ingress_per_path_cost_units)
    return build_recall_physical_cost_batch(
        tick=int(tick),
        rows=normalized,
        physical_cfg=phenotype_cfg.physical_coupling,
        structure_cost_units=np.asarray(breakdown.total_cost_units, dtype=np.int64),
        search_cost_units=search,
        read_cost_units=read,
        ingress_cost_units=ingress,
    )


def _install_no_recall_cost_match(sim: Simulation) -> None:
    runtime = sim.subject_vm
    original = runtime.activate

    def activate_without_recall(self: Any, **kwargs: Any) -> Any:
        rows = np.asarray(kwargs["rows"], dtype=np.int32)
        tick = int(kwargs["tick"])
        batch = _counterfactual_batch(self, rows, tick=tick)
        original_cfg = self.cfg
        disabled_recall = replace(original_cfg.thought_event.recall, enabled=False)
        self.cfg = replace(
            original_cfg,
            thought_event=replace(original_cfg.thought_event, recall=disabled_recall),
        )
        try:
            result = original(**kwargs)
        finally:
            self.cfg = original_cfg
        self.last_recall_physical_cost_batch = batch
        return result

    runtime.activate = MethodType(activate_without_recall, runtime)


def _state_sha(sim: Simulation) -> str:
    h = hashlib.sha256()
    arrays = (
        sim.entities.alive,
        sim.entities.entity_id,
        sim.entities.lineage_id,
        sim.entities.generation,
        sim.entities.energy,
        sim.entities.integrity,
        sim.entities.x,
        sim.entities.y,
        sim.entities.vx,
        sim.entities.vy,
        sim.entities.genotype,
        sim.action_counts,
    )
    for value in arrays:
        array = np.ascontiguousarray(value)
        h.update(str(array.dtype).encode("ascii"))
        h.update(np.asarray(array.shape, dtype=np.int64).tobytes())
        h.update(array.tobytes())
    h.update(np.asarray([sim.total_births, sim.total_deaths], dtype=np.int64).tobytes())
    return h.hexdigest()


def _metrics(sim: Simulation, *, start_births: int, start_deaths: int, initial_alive: int) -> dict[str, Any]:
    active = np.flatnonzero(sim.entities.alive)
    generations = sim.entities.generation[active].astype(np.float64)
    founder_alive = int(np.count_nonzero(generations == 0.0))
    descendants = int(active.size - founder_alive)
    cost_cfg = sim.subject_vm.cfg.thought_event.recall.structure_evolution.phenotype_cost
    storage = sim.subject_vm.storage
    if storage is None:
        raise ValueError("T14 metrics require storage")
    costs = recall_structure_cost_rows(storage, active.astype(np.int32), cost_cfg).total_cost_units
    unique, counts = np.unique(costs, return_counts=True)
    births = int(sim.total_births - start_births)
    deaths = int(sim.total_deaths - start_deaths)
    return {
        "tick": int(sim.tick),
        "alive": int(active.size),
        "alive_fraction_to_initial": float(active.size / max(initial_alive, 1)),
        "births_total": births,
        "deaths_total": deaths,
        "cumulative_births_per_initial": float(births / max(initial_alive, 1)),
        "living_descendants_per_initial": float(descendants / max(initial_alive, 1)),
        "mean_generation": float(np.mean(generations)) if generations.size else 0.0,
        "max_generation": int(np.max(generations)) if generations.size else 0,
        "founder_alive_fraction": float(founder_alive / active.size) if active.size else 0.0,
        "descendant_alive_fraction": float(descendants / active.size) if active.size else 0.0,
        "energy_mean": float(np.mean(sim.entities.energy[active])) if active.size else 0.0,
        "energy_min": float(np.min(sim.entities.energy[active])) if active.size else 0.0,
        "structure_cost_counts": {str(int(k)): int(v) for k, v in zip(unique.tolist(), counts.tolist(), strict=True)},
    }


def _run_arm(checkpoint: Path, *, arm: str, output: Path, p: ThoughtEventT14Parameters) -> dict[str, Any]:
    sim = Simulation.from_checkpoint(
        checkpoint,
        output,
        backend="cpu",
        until_tick=p.source_ticks + p.branch_ticks,
    )
    _apply_arm(sim, arm, p)
    initial_alive = int(np.count_nonzero(sim.entities.alive))
    start_births = int(sim.total_births)
    start_deaths = int(sim.total_deaths)
    checkpoint_records: list[dict[str, Any]] = []
    physical_energy = 0.0
    physical_units = 0
    target_ticks = {p.source_ticks + value for value in p.checkpoints}
    while sim.tick < p.source_ticks + p.branch_ticks:
        stats = sim.step()
        physical_energy += float(stats.subject_vm_recall_physical_energy)
        physical_units += int(stats.subject_vm_recall_physical_cost_units)
        if sim.tick in target_ticks:
            checkpoint_records.append(_metrics(
                sim,
                start_births=start_births,
                start_deaths=start_deaths,
                initial_alive=initial_alive,
            ))
    arena = sim.subject_vm.thought_event_arena
    parent_links = 0 if arena is None else int(np.sum(arena.parent_count, dtype=np.int64))
    return {
        "arm": arm,
        "initial_alive": initial_alive,
        "checkpoint_records": checkpoint_records,
        "final_metrics": _metrics(sim, start_births=start_births, start_deaths=start_deaths, initial_alive=initial_alive),
        "physical_cost_units_total": int(physical_units),
        "physical_energy_total": float(physical_energy),
        "state_sha256": _state_sha(sim),
        "action_counts": sim.action_counts.astype(int).tolist(),
        "thought_event_parent_links_retained": parent_links,
        "thought_event_parent_links_total": int(sim.subject_vm.thought_event_accounting.parent_links),
        "study_only_no_recall_cost_match": arm == "no-recall-cost-matched-control",
    }


def run_t14_study(
    turnover_config: str | Path,
    subject_vm_config: str | Path,
    *,
    output_dir: str | Path,
    parameters: ThoughtEventT14Parameters,
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    root = Path(output_dir).expanduser().resolve()
    _prepare_output(root, overwrite=overwrite)
    merged_path = _merge_turnover_subject_vm(
        Path(turnover_config).expanduser().resolve(),
        Path(subject_vm_config).expanduser().resolve(),
        root / "merged_source_config.json",
    )
    base = load_config(merged_path)
    seed_records: list[dict[str, Any]] = []
    for seed in parameters.seeds:
        seed_root = root / f"seed_{seed}"
        source_cfg = replace(base, run=replace(base.run, seed=int(seed)))
        source = Simulation(source_cfg, seed_root / "source", backend="cpu")
        profile = _prime_source(source, parameters)
        source.step()
        checkpoint = source.save_full_checkpoint(seed_root / "shared_source.sechk")
        arms = {
            arm: _run_arm(checkpoint, arm=arm, output=seed_root / arm, p=parameters)
            for arm in ARMS
        }
        record: dict[str, Any] = {
            "schema": T14_RECORD_SCHEMA,
            "project_version": __version__,
            "seed": int(seed),
            "shared_checkpoint": checkpoint.relative_to(root).as_posix(),
            "shared_checkpoint_sha256": _sha256_file(checkpoint),
            "shared_source_tick": int(source.tick),
            "shared_source_alive": int(np.count_nonzero(source.entities.alive)),
            "source_profile": profile,
            "arms": arms,
        }
        record["record_sha256"] = _canonical_sha256(record)
        _write_json(seed_root / "seed_record.json", record)
        seed_records.append(record)
    report: dict[str, Any] = {
        "schema": T14_STUDY_SCHEMA,
        "project_version": __version__,
        "turnover_config": Path(turnover_config).name,
        "turnover_config_sha256": _sha256_file(Path(turnover_config)),
        "subject_vm_config": Path(subject_vm_config).name,
        "subject_vm_config_sha256": _sha256_file(Path(subject_vm_config)),
        "merged_config_sha256": _sha256_file(merged_path),
        "parameters": asdict(parameters),
        "arms": list(ARMS),
        "seed_records": seed_records,
        "shared_source_checkpoint_per_seed": True,
        "real_simulation_birth_death_turnover": True,
        "mutation_after_branch": False,
        "objective_fact_or_value_used": False,
        "natural_selection_claim_authorized": False,
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def _parse_seeds(raw: str) -> tuple[int, ...]:
    return tuple(int(value.strip()) for value in raw.split(",") if value.strip())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--turnover-config", required=True)
    parser.add_argument("--subject-vm-config", required=True)
    parser.add_argument("--seeds", default="13701,13702,13703")
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_t14_study(
        args.turnover_config,
        args.subject_vm_config,
        output_dir=args.output,
        parameters=ThoughtEventT14Parameters(seeds=_parse_seeds(args.seeds)),
        overwrite=args.overwrite,
    )
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
