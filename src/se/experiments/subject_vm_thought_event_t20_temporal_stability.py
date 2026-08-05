"""T20 temporal-onset and stability audit for cost-mediated lineage frequency.

The study keeps the frozen T19 sources, safe physical-cost scale, five shared-
checkpoint arms and 480-tick turnover horizon.  It adds read-only observations
every 40 branch ticks while preserving the original health checkpoints at
120/240/360/480.  The denser trace is used to locate onset, sign reversals and
terminal consecutive support windows.  No observation changes simulation state.

Any measured direction remains an experimental physical-cost-mediated
demographic response.  It is not a natural-selection, ecological-fitness,
cognition or value claim.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..runtime.sim import Simulation
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output
from .subject_vm_thought_event_t14_turnover import (
    ThoughtEventT14Parameters,
    _apply_arm,
    _merge_turnover_subject_vm,
    _state_sha,
)
from .subject_vm_thought_event_t19_lineage_frequency import (
    ARMS,
    PHENOTYPES,
    SAFE_SCALE,
    SEEDS,
    ThoughtEventT19Parameters,
    _install_equal_total_cost,
    _phenotype_metrics,
    _prepare_source,
)

T20_STUDY_SCHEMA = "se-subject-vm-thought-event-t20-temporal-stability-study-v1"
T20_RECORD_SCHEMA = "se-subject-vm-thought-event-t20-temporal-stability-seed-record-v1"

OBSERVATION_TICKS = tuple(range(40, 481, 40))
HEALTH_CHECKPOINTS = (120, 240, 360, 480)
MINIMUM_TERMINAL_SUPPORT_POINTS = 4


@dataclass(frozen=True)
class ThoughtEventT20Parameters:
    seeds: tuple[int, ...] = SEEDS
    source_ticks: int = 1
    branch_ticks: int = 480
    observation_ticks: tuple[int, ...] = OBSERVATION_TICKS
    health_checkpoints: tuple[int, ...] = HEALTH_CHECKPOINTS
    initial_population: int = 128
    energy_per_cost_unit: float = SAFE_SCALE
    minimum_terminal_support_points: int = MINIMUM_TERMINAL_SUPPORT_POINTS

    def validate(self) -> None:
        if self.seeds != SEEDS:
            raise ValueError("T20 must use the frozen T19 sources")
        if (self.source_ticks, self.branch_ticks) != (1, 480):
            raise ValueError("T20 source/horizon contract changed")
        if self.observation_ticks != OBSERVATION_TICKS:
            raise ValueError("T20 dense observation schedule changed")
        if self.health_checkpoints != HEALTH_CHECKPOINTS:
            raise ValueError("T20 health checkpoint contract changed")
        if not set(self.health_checkpoints).issubset(self.observation_ticks):
            raise ValueError("T20 health checkpoints must be observed")
        if self.initial_population != 128:
            raise ValueError("T20 initial population must remain 128")
        if float(self.energy_per_cost_unit) != SAFE_SCALE:
            raise ValueError("T20 must use the replicated T18 safe scale")
        if self.minimum_terminal_support_points != MINIMUM_TERMINAL_SUPPORT_POINTS:
            raise ValueError("T20 terminal support contract changed")


def _t19_parameters(p: ThoughtEventT20Parameters) -> ThoughtEventT19Parameters:
    return ThoughtEventT19Parameters(
        seeds=p.seeds,
        source_ticks=p.source_ticks,
        branch_ticks=p.branch_ticks,
        checkpoints=p.health_checkpoints,
        initial_population=p.initial_population,
        energy_per_cost_unit=p.energy_per_cost_unit,
    )


def _t14_parameters(p: ThoughtEventT20Parameters) -> ThoughtEventT14Parameters:
    return ThoughtEventT14Parameters(
        seeds=p.seeds,
        source_ticks=p.source_ticks,
        branch_ticks=p.branch_ticks,
        checkpoints=p.health_checkpoints,
        initial_population=p.initial_population,
        energy_per_cost_unit=p.energy_per_cost_unit,
    )


def _run_branch(
    checkpoint: Path,
    *,
    arm: str,
    output: Path,
    p: ThoughtEventT20Parameters,
    source_profile: dict[str, Any],
    reference_units_by_tick: dict[int, int] | None = None,
) -> dict[str, Any]:
    sim = Simulation.from_checkpoint(
        checkpoint,
        output,
        backend="cpu",
        until_tick=p.source_ticks + p.branch_ticks,
    )
    t14p = _t14_parameters(p)
    equalized_audit: dict[str, Any] | None = None
    if arm == "accounting-only":
        _apply_arm(sim, "accounting-only", t14p)
    elif arm == "physical-heterogeneous":
        _apply_arm(sim, "physical-identity", t14p)
    elif arm == "zero-content-equal-cost-control":
        _apply_arm(sim, "zero-content-equal-cost-control", t14p)
    elif arm == "no-recall-cost-matched-control":
        _apply_arm(sim, "no-recall-cost-matched-control", t14p)
    elif arm == "physical-equalized-total-cost-control":
        if reference_units_by_tick is None:
            raise ValueError("T20 equalized arm requires reference schedule")
        _apply_arm(sim, "physical-identity", t14p)
        equalized_audit = _install_equal_total_cost(
            sim,
            reference_units_by_tick=reference_units_by_tick,
            energy_per_cost_unit=p.energy_per_cost_unit,
        )
    else:
        raise ValueError(f"unsupported T20 arm: {arm}")

    initial_alive = int(np.count_nonzero(sim.entities.alive))
    start_births = int(sim.total_births)
    start_deaths = int(sim.total_deaths)
    target_ticks = {p.source_ticks + value: value for value in p.observation_ticks}
    observations: list[dict[str, Any]] = []
    units_by_tick: dict[int, int] = {}
    physical_units = 0
    physical_energy = 0.0
    while sim.tick < p.source_ticks + p.branch_ticks:
        activation_tick = int(sim.tick)
        stats = sim.step()
        units = int(stats.subject_vm_recall_physical_cost_units)
        energy = float(stats.subject_vm_recall_physical_energy)
        units_by_tick[activation_tick] = units
        physical_units += units
        physical_energy += energy
        branch_tick = target_ticks.get(int(sim.tick))
        if branch_tick is not None:
            metrics = _phenotype_metrics(
                sim,
                source_profile=source_profile,
                start_births=start_births,
                start_deaths=start_deaths,
                initial_alive=initial_alive,
            )
            metrics["branch_tick"] = int(branch_tick)
            observations.append(metrics)

    by_branch_tick = {int(item["branch_tick"]): item for item in observations}
    checkpoint_records = [by_branch_tick[value] for value in p.health_checkpoints]
    arena = sim.subject_vm.thought_event_arena
    parent_links = 0 if arena is None else int(np.sum(arena.parent_count, dtype=np.int64))
    result: dict[str, Any] = {
        "arm": arm,
        "initial_alive": initial_alive,
        "observation_records": observations,
        "checkpoint_records": checkpoint_records,
        "final_metrics": _phenotype_metrics(
            sim,
            source_profile=source_profile,
            start_births=start_births,
            start_deaths=start_deaths,
            initial_alive=initial_alive,
        ),
        "physical_cost_units_total": int(physical_units),
        "physical_energy_total": float(physical_energy),
        "physical_cost_units_by_tick": {str(k): int(v) for k, v in units_by_tick.items()},
        "state_sha256": _state_sha(sim),
        "action_counts": sim.action_counts.astype(int).tolist(),
        "thought_event_parent_links_retained": parent_links,
        "thought_event_parent_links_total": int(sim.subject_vm.thought_event_accounting.parent_links),
        "study_only_no_recall_cost_match": arm == "no-recall-cost-matched-control",
        "study_only_equal_total_cost": arm == "physical-equalized-total-cost-control",
    }
    if equalized_audit is not None:
        result["equalized_cost_audit"] = dict(equalized_audit)
    return result


def _run_arm_task(
    source: dict[str, Any],
    root_path: str,
    p: ThoughtEventT20Parameters,
    arm: str,
    reference_units_by_tick: dict[int, int] | None = None,
) -> dict[str, Any]:
    root = Path(root_path)
    seed = int(source["seed"])
    return _run_branch(
        Path(source["checkpoint"]),
        arm=arm,
        output=root / f"seed_{seed}" / arm,
        p=p,
        source_profile=source["source_profile"],
        reference_units_by_tick=reference_units_by_tick,
    )


def _write_seed_record(
    source: dict[str, Any],
    root_path: str,
    arms: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    root = Path(root_path)
    seed = int(source["seed"])
    record: dict[str, Any] = {
        "schema": T20_RECORD_SCHEMA,
        "project_version": __version__,
        "seed": seed,
        "shared_checkpoint": source["checkpoint_relative"],
        "shared_checkpoint_sha256": source["checkpoint_sha256"],
        "shared_source_tick": source["shared_source_tick"],
        "shared_source_alive": source["shared_source_alive"],
        "source_profile": source["source_profile"],
        "arms": arms,
    }
    record["record_sha256"] = _canonical_sha256(record)
    _write_json(root / f"seed_{seed}" / "seed_record.json", record)
    return record


def run_t20_study(
    turnover_config: str | Path,
    subject_vm_config: str | Path,
    *,
    output_dir: str | Path,
    parameters: ThoughtEventT20Parameters = ThoughtEventT20Parameters(),
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    root = Path(output_dir).expanduser().resolve()
    _prepare_output(root, overwrite=overwrite)
    turnover_path = Path(turnover_config).expanduser().resolve()
    subject_vm_path = Path(subject_vm_config).expanduser().resolve()
    merged_path = _merge_turnover_subject_vm(
        turnover_path,
        subject_vm_path,
        root / "merged_source_config.json",
    )
    t19p = _t19_parameters(parameters)
    with ProcessPoolExecutor(max_workers=len(parameters.seeds)) as executor:
        futures = {
            int(seed): executor.submit(
                _prepare_source,
                str(merged_path),
                str(root),
                int(seed),
                t19p,
            )
            for seed in parameters.seeds
        }
        sources = {int(seed): futures[int(seed)].result() for seed in parameters.seeds}
    first_wave_arms = (
        "accounting-only",
        "physical-heterogeneous",
        "zero-content-equal-cost-control",
        "no-recall-cost-matched-control",
    )
    arm_results: dict[int, dict[str, dict[str, Any]]] = {int(seed): {} for seed in parameters.seeds}
    with ProcessPoolExecutor(max_workers=min(9, len(parameters.seeds) * len(first_wave_arms))) as executor:
        futures = {
            (int(seed), arm): executor.submit(
                _run_arm_task,
                sources[int(seed)],
                str(root),
                parameters,
                arm,
            )
            for seed in parameters.seeds
            for arm in first_wave_arms
        }
        for (seed, arm), future in futures.items():
            arm_results[seed][arm] = future.result()
    with ProcessPoolExecutor(max_workers=len(parameters.seeds)) as executor:
        futures = {}
        for seed in parameters.seeds:
            physical = arm_results[int(seed)]["physical-heterogeneous"]
            schedule = {int(k): int(v) for k, v in physical["physical_cost_units_by_tick"].items()}
            futures[int(seed)] = executor.submit(
                _run_arm_task,
                sources[int(seed)],
                str(root),
                parameters,
                "physical-equalized-total-cost-control",
                schedule,
            )
        for seed, future in futures.items():
            arm_results[seed]["physical-equalized-total-cost-control"] = future.result()
    seed_records = [
        _write_seed_record(sources[int(seed)], str(root), arm_results[int(seed)])
        for seed in parameters.seeds
    ]

    report: dict[str, Any] = {
        "schema": T20_STUDY_SCHEMA,
        "project_version": __version__,
        "turnover_config": turnover_path.name,
        "turnover_config_sha256": _sha256_file(turnover_path),
        "subject_vm_config": subject_vm_path.name,
        "subject_vm_config_sha256": _sha256_file(subject_vm_path),
        "merged_config_sha256": _sha256_file(merged_path),
        "parameters": asdict(parameters),
        "arms": list(ARMS),
        "phenotypes": list(PHENOTYPES),
        "dense_observations_are_read_only": True,
        "health_gate_uses_original_four_checkpoints": True,
        "shared_source_checkpoint_per_seed": True,
        "branch_mutation_enabled": False,
        "natural_selection_claim": False,
        "ecological_fitness_claim": False,
        "cognitive_value_claim": False,
        "seed_records": seed_records,
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def _parse_seeds(value: str) -> tuple[int, ...]:
    return tuple(int(item.strip()) for item in value.split(",") if item.strip())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--turnover-config", required=True)
    parser.add_argument("--subject-vm-config", required=True)
    parser.add_argument("--seeds", default=",".join(str(value) for value in SEEDS))
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_t20_study(
        args.turnover_config,
        args.subject_vm_config,
        output_dir=args.output,
        parameters=ThoughtEventT20Parameters(seeds=_parse_seeds(args.seeds)),
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": report["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
