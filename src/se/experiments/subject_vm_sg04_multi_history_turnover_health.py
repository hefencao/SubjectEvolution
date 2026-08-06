"""SG-04 turnover health under the frozen extra-history fact-read debit.

The study keeps the current equal-fact top-2 runtime semantics fixed.  A
readout-only association bootstrap is added to the frozen T18 turnover source
so extra historical Objective-Fact reads actually occur.  The bootstrap has no
action output and is inherited by ordinary births.

This study qualifies only turnover/source health of the already frozen debit;
it does not select an aggregation placement or authorize runtime top-2.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path
import shutil
from typing import Any

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..runtime.sim import Simulation
from ..subject_vm import (
    OP_LINEAR,
    SUBJECT_VM_ASSOCIATION_FACT_COST_SCHEMA,
    SubjectVMAssociationFactReadPhysicalCostConfig,
)
from ..analysis.subject_vm_paired_evaluation import _set_branch_runtime_overrides
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t13_physical_cost import _apply_branch_config, _physical
from .subject_vm_thought_event_t14_turnover import (
    ThoughtEventT14Parameters,
    _merge_turnover_subject_vm,
    _metrics,
    _prime_source,
    _state_sha,
)
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output

SCHEMA = "se-subject-vm-sg04-multi-history-turnover-health-study-v1"
RECORD_SCHEMA = "se-subject-vm-sg04-multi-history-turnover-health-seed-record-v1"
ARMS = (
    "top1-enabled-sham",
    "top2-count-only",
    "top2-physical",
    "top2-no-modulation-equal-cost-control",
)
SEEDS = (13801, 13802, 13803)
CHECKPOINTS = (120, 240, 360, 480)
SAFE_SCALE = 0.0000078125
ASSOCIATION_BOOTSTRAP_NODES = (12, 13, 14, 15, 16)
ASSOCIATION_BOOTSTRAP_PORTS = (0, 1, 2, 27, 29)


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = SEEDS
    source_ticks: int = 1
    branch_ticks: int = 480
    checkpoints: tuple[int, ...] = CHECKPOINTS
    initial_population: int = 128
    max_workers: int = 6

    def validate(self) -> None:
        if self.seeds != SEEDS:
            raise ValueError("SG-04 turnover must use the frozen T18 source panel")
        if (self.source_ticks, self.branch_ticks, self.checkpoints) != (1, 480, CHECKPOINTS):
            raise ValueError("SG-04 turnover horizon/checkpoint contract changed")
        if self.initial_population != 128:
            raise ValueError("SG-04 turnover initial population must remain 128")
        if not 1 <= self.max_workers <= 12:
            raise ValueError("SG-04 turnover max_workers must be in [1, 12]")


def _enable_cost_config(cfg: Any) -> Any:
    cost = SubjectVMAssociationFactReadPhysicalCostConfig(
        schema=SUBJECT_VM_ASSOCIATION_FACT_COST_SCHEMA,
        enabled=True,
        extra_reference_base_cost_units=1,
        extra_reference_per_coordinate_cost_units=1,
        energy_per_cost_unit=SAFE_SCALE,
    )
    return replace(
        cfg,
        subject_vm=replace(
            cfg.subject_vm,
            association=replace(cfg.subject_vm.association, fact_read_physical_cost=cost),
        ),
    )


def _prime_association_bootstrap(sim: Simulation) -> dict[str, Any]:
    storage = sim.subject_vm.storage
    if storage is None or storage.node_capacity <= max(ASSOCIATION_BOOTSTRAP_NODES):
        raise ValueError("SG-04 turnover association bootstrap lacks node capacity")
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    if rows.size != 128:
        raise ValueError("SG-04 turnover bootstrap requires 128 founders")
    for node, port in zip(ASSOCIATION_BOOTSTRAP_NODES, ASSOCIATION_BOOTSTRAP_PORTS, strict=True):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, node] = np.uint16(0)
        storage.node_input_port[rows, node] = np.int16(-1)
        storage.node_input_gate[rows, node] = np.float32(0.0)
        storage.node_bias[rows, node] = np.float32(1.0)
        storage.node_output_port[rows, node] = np.int16(-1)
        storage.node_output_gate[rows, node] = np.float32(0.0)
        storage.node_trace_port[rows, node] = np.int16(port)
        storage.node_trace_gate[rows, node] = np.float32(1.0)
    storage.validate_internal()
    return {
        "schema": "sg04-turnover-readout-only-association-bootstrap-v1",
        "nodes": list(ASSOCIATION_BOOTSTRAP_NODES),
        "trace_ports": list(ASSOCIATION_BOOTSTRAP_PORTS),
        "primed_founders": int(rows.size),
        "action_output_ports": [],
        "evolved_topology": False,
    }


def _prepare_source(merged: str, root: str, seed: int, p: Parameters) -> dict[str, Any]:
    cfg = _enable_cost_config(load_config(merged))
    cfg = replace(cfg, run=replace(cfg.run, seed=int(seed)))
    seed_root = Path(root) / f"seed_{seed}"
    sim = Simulation(cfg, seed_root / "source", backend="cpu")
    t14p = ThoughtEventT14Parameters(seeds=SEEDS, energy_per_cost_unit=0.0005)
    recall_profile = _prime_source(sim, t14p)
    association_profile = _prime_association_bootstrap(sim)
    sim.step()
    checkpoint = sim.save_full_checkpoint(seed_root / "shared_source.sechk")
    return {
        "seed": int(seed),
        "checkpoint": str(checkpoint),
        "checkpoint_sha256": _sha256_file(checkpoint),
        "source_tick": int(sim.tick),
        "source_alive": int(np.count_nonzero(sim.entities.alive)),
        "recall_profile": recall_profile,
        "association_profile": association_profile,
    }


def _apply_arm(sim: Simulation, arm: str) -> None:
    # Keep the pre-existing ThoughtEvent recall debit at the independently
    # replicated T18 safe scale in every arm.  This is background cost, not the
    # SG-04 changed factor.
    _apply_branch_config(
        sim,
        content_mode="identity",
        physical=_physical(
            True,
            structure=True,
            search=True,
            read=True,
            ingress=True,
            energy_per_unit=SAFE_SCALE,
        ),
    )
    limit = 1 if arm == "top1-enabled-sham" else 2
    _set_branch_runtime_overrides(
        sim,
        association_tie_break_override="latest",
        association_candidate_limit_override=limit,
        association_coordinate_alignment_mode_override=None,
        association_coordinate_alignment_port_override=None,
        association_coordinate_alignment_origin_tick_override=None,
    )
    sim.subject_vm_association_physical_cost_ablation_enabled = arm == "top2-count-only"
    if arm == "top2-no-modulation-equal-cost-control":
        storage = sim.subject_vm.storage
        if storage is None:
            raise ValueError("SG-04 turnover no-modulation control lacks storage")
        active = np.flatnonzero(sim.entities.alive).astype(np.int32)
        storage.node_trace_gate[active, 13] = np.float32(0.0)
        storage.validate_internal()
    elif arm not in ARMS:
        raise ValueError(f"unsupported SG-04 turnover arm: {arm}")


def _run_arm(checkpoint: str, output: str, arm: str, p: Parameters) -> dict[str, Any]:
    sim = Simulation.from_checkpoint(
        Path(checkpoint), Path(output), backend="cpu", until_tick=p.source_ticks + p.branch_ticks
    )
    _apply_arm(sim, arm)
    initial_alive = int(np.count_nonzero(sim.entities.alive))
    start_births, start_deaths = int(sim.total_births), int(sim.total_deaths)
    target_ticks = {p.source_ticks + value for value in p.checkpoints}
    checkpoints: list[dict[str, Any]] = []
    refs = coords = units = 0
    energy = 0.0
    assigned = top2 = proposed = 0
    while sim.tick < p.source_ticks + p.branch_ticks:
        stats = sim.step()
        refs += int(stats.subject_vm_association_extra_fact_references)
        coords += int(stats.subject_vm_association_extra_fact_coordinates)
        units += int(stats.subject_vm_association_physical_cost_units)
        energy += float(stats.subject_vm_association_physical_energy)
        trace = sim.subject_vm.trace_storage
        if trace is not None:
            valid = trace.event_valid
            assigned = int(np.count_nonzero(valid & trace.association_assigned))
            top2 = int(np.count_nonzero(valid & (trace.association_selected_count >= 2)))
            proposed = int(np.count_nonzero(valid & trace.modulation_proposed))
        if sim.tick in target_ticks:
            metric = _metrics(
                sim,
                start_births=start_births,
                start_deaths=start_deaths,
                initial_alive=initial_alive,
            )
            metric.update({
                "association_extra_references_total": int(refs),
                "association_physical_cost_units_total": int(units),
                "association_physical_energy_total": float(energy),
            })
            checkpoints.append(metric)
    return {
        "arm": arm,
        "initial_alive": initial_alive,
        "checkpoint_records": checkpoints,
        "final_metrics": _metrics(
            sim,
            start_births=start_births,
            start_deaths=start_deaths,
            initial_alive=initial_alive,
        ),
        "association_extra_references_total": int(refs),
        "association_extra_coordinates_total": int(coords),
        "association_physical_cost_units_total": int(units),
        "association_physical_energy_total": float(energy),
        "association_assigned_retained": int(assigned),
        "association_top2_retained": int(top2),
        "modulation_proposed_retained": int(proposed),
        "state_sha256": _state_sha(sim),
        "action_counts": sim.action_counts.astype(int).tolist(),
        "settlement_ablated": arm == "top2-count-only",
        "modulation_content_ablated": arm == "top2-no-modulation-equal-cost-control",
    }


def run_study(
    turnover_config: str | Path,
    subject_vm_config: str | Path,
    *,
    output_dir: str | Path,
    parameters: Parameters = Parameters(),
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    root = Path(output_dir).expanduser().resolve()
    _prepare_output(root, overwrite=overwrite)
    turnover = Path(turnover_config).resolve()
    subject = Path(subject_vm_config).resolve()
    merged = _merge_turnover_subject_vm(turnover, subject, root / "merged_source_config.json")

    with ProcessPoolExecutor(max_workers=3) as pool:
        futures = {
            seed: pool.submit(_prepare_source, str(merged), str(root), seed, parameters)
            for seed in parameters.seeds
        }
        sources = {seed: futures[seed].result() for seed in parameters.seeds}

    seed_records = []
    with ProcessPoolExecutor(max_workers=parameters.max_workers) as pool:
        jobs = []
        for seed in parameters.seeds:
            for arm in ARMS:
                jobs.append((seed, arm, pool.submit(
                    _run_arm,
                    sources[seed]["checkpoint"],
                    str(root / f"seed_{seed}" / arm),
                    arm,
                    parameters,
                )))
        by_seed: dict[int, dict[str, Any]] = {seed: {} for seed in parameters.seeds}
        for seed, arm, future in jobs:
            by_seed[seed][arm] = future.result()
    for seed in parameters.seeds:
        record = {
            "schema": RECORD_SCHEMA,
            "project_version": __version__,
            "seed": seed,
            "source": sources[seed],
            "arms": by_seed[seed],
        }
        record["record_sha256"] = _canonical_sha256(record)
        _write_json(root / f"seed_{seed}" / "seed_record.json", record)
        seed_records.append(record)
    report = {
        "schema": SCHEMA,
        "project_version": __version__,
        "parameters": asdict(parameters),
        "turnover_config": turnover.name,
        "turnover_config_sha256": _sha256_file(turnover),
        "subject_vm_config": subject.name,
        "subject_vm_config_sha256": _sha256_file(subject),
        "arms": list(ARMS),
        "seed_records": seed_records,
        "shared_source_checkpoint_per_seed": True,
        "real_birth_death_turnover": True,
        "equal_fact_runtime_semantics_fixed": True,
        "aggregation_placement_selected": False,
        "runtime_default_candidate_limit_changed": False,
        "retention_or_persistence_authorized": False,
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--turnover-config", required=True)
    parser.add_argument("--subject-vm-config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--max-workers", type=int, default=6)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    result = run_study(
        args.turnover_config,
        args.subject_vm_config,
        output_dir=args.output,
        parameters=Parameters(max_workers=args.max_workers),
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": result["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
