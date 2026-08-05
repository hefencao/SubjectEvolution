"""T21 phenotype-specific birth/death/survival contribution audit.

The study preserves the frozen T20 sources, safe physical-cost scale, five
shared-checkpoint arms, 480-tick horizon and 40-tick read-only observations.
It adds exact lifecycle accounting derived from the committed birth allocation
and death-event plans on every tick.  Founder phenotype labels follow inherited
lineage identity; branch mutation remains disabled.

The audit decomposes demographic flow only.  It does not change simulation
behaviour and does not authorize natural-selection, ecological-fitness,
cognition, value, retention, multi-head or language claims.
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
from .subject_vm_thought_event_t20_temporal_stability import (
    HEALTH_CHECKPOINTS,
    OBSERVATION_TICKS,
)

T21_STUDY_SCHEMA = "se-subject-vm-thought-event-t21-demographic-contributions-study-v1"
T21_RECORD_SCHEMA = "se-subject-vm-thought-event-t21-demographic-contributions-seed-record-v1"


@dataclass(frozen=True)
class ThoughtEventT21Parameters:
    seeds: tuple[int, ...] = SEEDS
    source_ticks: int = 1
    branch_ticks: int = 480
    observation_ticks: tuple[int, ...] = OBSERVATION_TICKS
    health_checkpoints: tuple[int, ...] = HEALTH_CHECKPOINTS
    initial_population: int = 128
    energy_per_cost_unit: float = SAFE_SCALE

    def validate(self) -> None:
        if self.seeds != SEEDS:
            raise ValueError("T21 must use the frozen T20 sources")
        if (self.source_ticks, self.branch_ticks) != (1, 480):
            raise ValueError("T21 source/horizon contract changed")
        if self.observation_ticks != OBSERVATION_TICKS:
            raise ValueError("T21 observation schedule changed")
        if self.health_checkpoints != HEALTH_CHECKPOINTS:
            raise ValueError("T21 health checkpoint contract changed")
        if self.initial_population != 128:
            raise ValueError("T21 initial population must remain 128")
        if float(self.energy_per_cost_unit) != SAFE_SCALE:
            raise ValueError("T21 must use the replicated safe scale")


def _t19_parameters(p: ThoughtEventT21Parameters) -> ThoughtEventT19Parameters:
    return ThoughtEventT19Parameters(
        seeds=p.seeds,
        source_ticks=p.source_ticks,
        branch_ticks=p.branch_ticks,
        checkpoints=p.health_checkpoints,
        initial_population=p.initial_population,
        energy_per_cost_unit=p.energy_per_cost_unit,
    )


def _t14_parameters(p: ThoughtEventT21Parameters) -> ThoughtEventT14Parameters:
    return ThoughtEventT14Parameters(
        seeds=p.seeds,
        source_ticks=p.source_ticks,
        branch_ticks=p.branch_ticks,
        checkpoints=p.health_checkpoints,
        initial_population=p.initial_population,
        energy_per_cost_unit=p.energy_per_cost_unit,
    )


def _zeros() -> dict[str, int]:
    return {name: 0 for name in PHENOTYPES}


def _snapshot_entities(
    sim: Simulation,
    *,
    source_profile: dict[str, Any],
) -> dict[int, tuple[str, int, int]]:
    mapping = source_profile["founder_lineage_to_phenotype"]
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    result: dict[int, tuple[str, int, int]] = {}
    for row in rows.tolist():
        entity_id = int(sim.entities.entity_id[row])
        lineage_id = int(sim.entities.lineage_id[row])
        phenotype = mapping.get(str(lineage_id))
        if phenotype not in PHENOTYPES:
            raise ValueError(f"T21 entity lineage has no phenotype: {lineage_id}")
        result[entity_id] = (
            str(phenotype),
            lineage_id,
            int(sim.entities.generation[row]),
        )
    return result


def _living_demography(
    snapshot: dict[int, tuple[str, int, int]],
    *,
    source_profile: dict[str, Any],
) -> dict[str, Any]:
    alive = _zeros()
    founders = _zeros()
    descendants = _zeros()
    members: dict[str, dict[int, int]] = {name: {} for name in PHENOTYPES}
    for phenotype, lineage_id, generation in snapshot.values():
        alive[phenotype] += 1
        if generation == 0:
            founders[phenotype] += 1
        else:
            descendants[phenotype] += 1
        members[phenotype][lineage_id] = members[phenotype].get(lineage_id, 0) + 1

    initial_lineages = {
        name: len(source_profile["rows_by_phenotype"][name]) for name in PHENOTYPES
    }
    living_lineages = {name: len(members[name]) for name in PHENOTYPES}
    extinct = {
        name: initial_lineages[name] - living_lineages[name] for name in PHENOTYPES
    }
    expanded = {
        name: sum(int(count > 1) for count in members[name].values())
        for name in PHENOTYPES
    }
    singleton = {
        name: sum(int(count == 1) for count in members[name].values())
        for name in PHENOTYPES
    }
    maximum = {
        name: max(members[name].values(), default=0) for name in PHENOTYPES
    }
    return {
        "alive_by_phenotype": alive,
        "living_founders_by_phenotype": founders,
        "living_descendants_by_phenotype": descendants,
        "living_lineages_by_phenotype": living_lineages,
        "extinct_founder_lineages_by_phenotype": extinct,
        "expanded_lineages_by_phenotype": expanded,
        "singleton_lineages_by_phenotype": singleton,
        "maximum_lineage_members_by_phenotype": maximum,
    }


def _classify_step(
    sim: Simulation,
    *,
    before: dict[int, tuple[str, int, int]],
    after: dict[int, tuple[str, int, int]],
) -> dict[str, dict[str, int]]:
    births = _zeros()
    deaths = _zeros()
    founder_deaths = _zeros()
    descendant_deaths = _zeros()
    newborn_by_id: dict[int, tuple[str, int, int]] = {}

    plan = sim.last_birth_allocation
    for parent_id, child_id in zip(
        np.asarray(plan.requests.parent_entity_ids, dtype=np.uint64).tolist(),
        np.asarray(plan.offspring_entity_ids, dtype=np.uint64).tolist(),
        strict=True,
    ):
        parent = before.get(int(parent_id))
        if parent is None:
            raise ValueError("T21 birth parent missing from pre-step snapshot")
        phenotype, lineage_id, generation = parent
        births[phenotype] += 1
        newborn_by_id[int(child_id)] = (phenotype, lineage_id, generation + 1)

    death_ids = np.asarray(sim.last_death_events.entity_ids, dtype=np.uint64).tolist()
    for entity_id in death_ids:
        info = before.get(int(entity_id), newborn_by_id.get(int(entity_id)))
        if info is None:
            raise ValueError("T21 death entity missing from pre-step and newborn snapshots")
        phenotype, _, generation = info
        deaths[phenotype] += 1
        if generation == 0:
            founder_deaths[phenotype] += 1
        else:
            descendant_deaths[phenotype] += 1

    expected_after = (set(before) | set(newborn_by_id)) - set(int(v) for v in death_ids)
    if expected_after != set(after):
        raise ValueError("T21 lifecycle identity reconstruction failed")
    if sum(births.values()) != int(plan.size):
        raise ValueError("T21 birth count reconstruction failed")
    if sum(deaths.values()) != int(sim.last_death_events.size):
        raise ValueError("T21 death count reconstruction failed")
    return {
        "births": births,
        "deaths": deaths,
        "founder_deaths": founder_deaths,
        "descendant_deaths": descendant_deaths,
    }


def _add(target: dict[str, int], source: dict[str, int]) -> None:
    for name in PHENOTYPES:
        target[name] += int(source[name])


def _run_branch(
    checkpoint: Path,
    *,
    arm: str,
    output: Path,
    p: ThoughtEventT21Parameters,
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
            raise ValueError("T21 equalized arm requires reference schedule")
        _apply_arm(sim, "physical-identity", t14p)
        equalized_audit = _install_equal_total_cost(
            sim,
            reference_units_by_tick=reference_units_by_tick,
            energy_per_cost_unit=p.energy_per_cost_unit,
        )
    else:
        raise ValueError(f"unsupported T21 arm: {arm}")

    initial_alive = int(np.count_nonzero(sim.entities.alive))
    start_births = int(sim.total_births)
    start_deaths = int(sim.total_deaths)
    initial_snapshot = _snapshot_entities(sim, source_profile=source_profile)
    initial_demography = _living_demography(initial_snapshot, source_profile=source_profile)
    initial_counts = dict(initial_demography["alive_by_phenotype"])

    cumulative_births = _zeros()
    cumulative_deaths = _zeros()
    cumulative_founder_deaths = _zeros()
    cumulative_descendant_deaths = _zeros()
    interval_births = _zeros()
    interval_deaths = _zeros()
    interval_founder_deaths = _zeros()
    interval_descendant_deaths = _zeros()
    previous_observation_counts = dict(initial_counts)

    target_ticks = {p.source_ticks + value: value for value in p.observation_ticks}
    observation_records: list[dict[str, Any]] = []
    units_by_tick: dict[int, int] = {}
    physical_units = 0
    physical_energy = 0.0
    before = initial_snapshot
    for _ in range(p.branch_ticks):
        activation_tick = int(sim.tick)
        stats = sim.step()
        after = _snapshot_entities(sim, source_profile=source_profile)
        flow = _classify_step(sim, before=before, after=after)
        _add(cumulative_births, flow["births"])
        _add(cumulative_deaths, flow["deaths"])
        _add(cumulative_founder_deaths, flow["founder_deaths"])
        _add(cumulative_descendant_deaths, flow["descendant_deaths"])
        _add(interval_births, flow["births"])
        _add(interval_deaths, flow["deaths"])
        _add(interval_founder_deaths, flow["founder_deaths"])
        _add(interval_descendant_deaths, flow["descendant_deaths"])
        before = after

        units = int(stats.subject_vm_recall_physical_cost_units)
        energy = float(stats.subject_vm_recall_physical_energy)
        units_by_tick[activation_tick] = units
        physical_units += units
        physical_energy += energy
        branch_tick = target_ticks.get(int(sim.tick))
        if branch_tick is None:
            continue

        metrics = _phenotype_metrics(
            sim,
            source_profile=source_profile,
            start_births=start_births,
            start_deaths=start_deaths,
            initial_alive=initial_alive,
        )
        living = _living_demography(after, source_profile=source_profile)
        alive_counts = living["alive_by_phenotype"]
        cumulative_exact = {
            name: initial_counts[name] + cumulative_births[name] - cumulative_deaths[name]
            == alive_counts[name]
            for name in PHENOTYPES
        }
        interval_exact = {
            name: previous_observation_counts[name] + interval_births[name] - interval_deaths[name]
            == alive_counts[name]
            for name in PHENOTYPES
        }
        metrics.update(living)
        metrics.update({
            "branch_tick": int(branch_tick),
            "interval_births_by_phenotype": dict(interval_births),
            "interval_deaths_by_phenotype": dict(interval_deaths),
            "interval_founder_deaths_by_phenotype": dict(interval_founder_deaths),
            "interval_descendant_deaths_by_phenotype": dict(interval_descendant_deaths),
            "interval_net_growth_by_phenotype": {
                name: interval_births[name] - interval_deaths[name] for name in PHENOTYPES
            },
            "cumulative_births_by_phenotype": dict(cumulative_births),
            "cumulative_deaths_by_phenotype": dict(cumulative_deaths),
            "cumulative_founder_deaths_by_phenotype": dict(cumulative_founder_deaths),
            "cumulative_descendant_deaths_by_phenotype": dict(cumulative_descendant_deaths),
            "cumulative_population_reconstruction_exact": cumulative_exact,
            "interval_population_reconstruction_exact": interval_exact,
        })
        observation_records.append(metrics)
        previous_observation_counts = dict(alive_counts)
        interval_births = _zeros()
        interval_deaths = _zeros()
        interval_founder_deaths = _zeros()
        interval_descendant_deaths = _zeros()

    by_tick = {int(item["branch_tick"]): item for item in observation_records}
    checkpoint_records = [by_tick[value] for value in p.health_checkpoints]
    arena = sim.subject_vm.thought_event_arena
    parent_links = 0 if arena is None else int(np.sum(arena.parent_count, dtype=np.int64))
    result: dict[str, Any] = {
        "arm": arm,
        "initial_alive": initial_alive,
        "initial_demography": initial_demography,
        "observation_records": observation_records,
        "checkpoint_records": checkpoint_records,
        "final_metrics": observation_records[-1],
        "physical_cost_units_total": int(physical_units),
        "physical_energy_total": float(physical_energy),
        "physical_cost_units_by_tick": {str(k): int(v) for k, v in units_by_tick.items()},
        "state_sha256": _state_sha(sim),
        "action_counts": sim.action_counts.astype(int).tolist(),
        "thought_event_parent_links_retained": parent_links,
        "thought_event_parent_links_total": int(sim.subject_vm.thought_event_accounting.parent_links),
        "study_only_no_recall_cost_match": arm == "no-recall-cost-matched-control",
        "study_only_equal_total_cost": arm == "physical-equalized-total-cost-control",
        "lifecycle_identity_reconstruction_exact": True,
    }
    if equalized_audit is not None:
        result["equalized_cost_audit"] = dict(equalized_audit)
    return result


def _run_arm_task(
    source: dict[str, Any],
    root_path: str,
    p: ThoughtEventT21Parameters,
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
        "schema": T21_RECORD_SCHEMA,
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


def run_t21_study(
    turnover_config: str | Path,
    subject_vm_config: str | Path,
    *,
    output_dir: str | Path,
    parameters: ThoughtEventT21Parameters = ThoughtEventT21Parameters(),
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
    arm_results: dict[int, dict[str, dict[str, Any]]] = {
        int(seed): {} for seed in parameters.seeds
    }
    with ProcessPoolExecutor(max_workers=min(12, len(parameters.seeds) * len(first_wave_arms))) as executor:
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
            schedule = {
                int(k): int(v)
                for k, v in physical["physical_cost_units_by_tick"].items()
            }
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
        "schema": T21_STUDY_SCHEMA,
        "project_version": __version__,
        "turnover_config": turnover_path.name,
        "turnover_config_sha256": _sha256_file(turnover_path),
        "subject_vm_config": subject_vm_path.name,
        "subject_vm_config_sha256": _sha256_file(subject_vm_path),
        "merged_config_sha256": _sha256_file(merged_path),
        "parameters": asdict(parameters),
        "arms": list(ARMS),
        "phenotypes": list(PHENOTYPES),
        "lifecycle_source": "committed-birth-allocation-and-death-event-plans",
        "demographic_observations_are_read_only": True,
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
    report = run_t21_study(
        args.turnover_config,
        args.subject_vm_config,
        output_dir=args.output,
        parameters=ThoughtEventT21Parameters(seeds=_parse_seeds(args.seeds)),
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": report["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
