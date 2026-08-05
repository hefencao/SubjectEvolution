"""T23 exposure-normalized demographic hazard audit across both source panels.

The study preserves the frozen safe physical-cost scale, five shared-checkpoint
arms, 480-tick horizon, 40-tick read-only observations and mutation-disabled
founder phenotypes from T21/T22.  It reruns both registered source panels and
records exact denominator exposure alongside committed births and deaths:

* beginning-of-step entity-ticks and founder/descendant entity-ticks,
* living-lineage ticks,
* energy/fertility-qualified reproduction-opportunity ticks,
* chosen REPRODUCE intents and resource-qualified intents,
* committed births, at-risk entity-ticks and committed deaths,
* per-step lineage extinctions.

The observer is read-only.  It does not change policy, lifecycle resolution,
world state, reward/value semantics or physical cost.  Hazard differences do
not authorize natural-selection, ecological-fitness or cognitive-value claims.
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
from ..intents import FailureReason
from ..policy import Action
from ..runtime.reproduction import (
    conservative_reproduction_investment_enabled,
    inherited_reproduction_investment_enabled,
    reproduction_energy_requirement,
)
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
    ThoughtEventT19Parameters,
    _install_equal_total_cost,
    _phenotype_metrics,
    _prepare_source,
)
from .subject_vm_thought_event_t20_temporal_stability import (
    HEALTH_CHECKPOINTS,
    OBSERVATION_TICKS,
)
from .subject_vm_thought_event_t21_demographic_contributions import (
    _add,
    _classify_step,
    _living_demography,
    _snapshot_entities,
    _zeros,
)

T21_PANEL = (13801, 13802, 13803)
T22_PANEL = (13901, 13902, 13903)
T23_SEEDS = T21_PANEL + T22_PANEL
T23_STUDY_SCHEMA = "se-subject-vm-thought-event-t23-exposure-normalized-hazards-study-v1"
T23_RECORD_SCHEMA = "se-subject-vm-thought-event-t23-exposure-normalized-hazards-seed-record-v1"

_EXPOSURE_KEYS = (
    "entity_ticks",
    "founder_entity_ticks",
    "descendant_entity_ticks",
    "lineage_ticks",
    "eligible_reproduction_entity_ticks",
    "eligible_reproduction_lineage_ticks",
    "reproduction_intents",
    "resource_qualified_reproduction_intents",
    "capacity_rejected_reproduction_intents",
    "committed_births",
    "death_risk_entity_ticks",
    "founder_death_risk_ticks",
    "descendant_death_risk_ticks",
    "committed_deaths",
    "founder_deaths",
    "descendant_deaths",
    "lineage_extinctions",
)


@dataclass(frozen=True)
class ThoughtEventT23Parameters:
    seeds: tuple[int, ...] = T23_SEEDS
    source_ticks: int = 1
    branch_ticks: int = 480
    observation_ticks: tuple[int, ...] = OBSERVATION_TICKS
    health_checkpoints: tuple[int, ...] = HEALTH_CHECKPOINTS
    initial_population: int = 128
    energy_per_cost_unit: float = SAFE_SCALE

    def validate(self) -> None:
        if self.seeds != T23_SEEDS:
            raise ValueError("T23 must use the frozen T21 and T22 source panels")
        if (self.source_ticks, self.branch_ticks) != (1, 480):
            raise ValueError("T23 source/horizon contract changed")
        if self.observation_ticks != OBSERVATION_TICKS:
            raise ValueError("T23 observation schedule changed")
        if self.health_checkpoints != HEALTH_CHECKPOINTS:
            raise ValueError("T23 health checkpoint contract changed")
        if self.initial_population != 128:
            raise ValueError("T23 initial population must remain 128")
        if float(self.energy_per_cost_unit) != SAFE_SCALE:
            raise ValueError("T23 must use the replicated safe scale")


def _t19_parameters(p: ThoughtEventT23Parameters, seeds: tuple[int, ...]) -> ThoughtEventT19Parameters:
    # _prepare_source consumes the shared parameter surface but deliberately
    # does not call the T19 frozen-panel validator.
    return ThoughtEventT19Parameters(
        seeds=seeds,
        source_ticks=p.source_ticks,
        branch_ticks=p.branch_ticks,
        checkpoints=p.health_checkpoints,
        initial_population=p.initial_population,
        energy_per_cost_unit=p.energy_per_cost_unit,
    )


def _t14_parameters(p: ThoughtEventT23Parameters) -> ThoughtEventT14Parameters:
    return ThoughtEventT14Parameters(
        seeds=p.seeds,
        source_ticks=p.source_ticks,
        branch_ticks=p.branch_ticks,
        checkpoints=p.health_checkpoints,
        initial_population=p.initial_population,
        energy_per_cost_unit=p.energy_per_cost_unit,
    )


def _blank_exposure() -> dict[str, dict[str, int]]:
    return {key: _zeros() for key in _EXPOSURE_KEYS}


def _add_exposure(
    target: dict[str, dict[str, int]],
    source: dict[str, dict[str, int]],
) -> None:
    for key in _EXPOSURE_KEYS:
        _add(target[key], source[key])


def _snapshot_counts(
    snapshot: dict[int, tuple[str, int, int]],
) -> tuple[dict[str, int], dict[str, int], dict[str, int], dict[str, set[int]]]:
    entity = _zeros()
    founder = _zeros()
    descendant = _zeros()
    lineages: dict[str, set[int]] = {name: set() for name in PHENOTYPES}
    for phenotype, lineage_id, generation in snapshot.values():
        entity[phenotype] += 1
        if int(generation) == 0:
            founder[phenotype] += 1
        else:
            descendant[phenotype] += 1
        lineages[phenotype].add(int(lineage_id))
    return entity, founder, descendant, lineages


def _reproduction_eligibility(
    sim: Simulation,
    *,
    snapshot: dict[int, tuple[str, int, int]],
) -> tuple[dict[str, int], dict[str, int]]:
    eligible = _zeros()
    eligible_lineages: dict[str, set[int]] = {name: set() for name in PHENOTYPES}
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    if rows.size == 0:
        return eligible, _zeros()
    if sim.entities.genotype is None:
        if inherited_reproduction_investment_enabled(sim.cfg):
            raise ValueError("T23 inherited reproduction eligibility requires genotype")
        requirement = (
            float(sim.cfg.entities.reproduction_cost)
            + float(sim.cfg.entities.reproduction_investment_levels[0])
            + float(sim.cfg.entities.reproduction_parent_reserve)
            if conservative_reproduction_investment_enabled(sim.cfg)
            else float(sim.cfg.entities.reproduction_threshold)
        )
        requirements = np.full(rows.size, requirement, dtype=np.float32)
    else:
        requirements = np.asarray(
            reproduction_energy_requirement(sim.entities.genotype[rows], sim.cfg),
            dtype=np.float32,
        )
    mask = (
        sim.entities.energy[rows] >= requirements
    ) & (sim.entities.fertility[rows] >= 0.5)
    for row in rows[mask].tolist():
        entity_id = int(sim.entities.entity_id[row])
        info = snapshot.get(entity_id)
        if info is None:
            raise ValueError("T23 eligible entity missing from pre-step snapshot")
        phenotype, lineage_id, _ = info
        eligible[phenotype] += 1
        eligible_lineages[phenotype].add(int(lineage_id))
    return eligible, {
        name: len(eligible_lineages[name]) for name in PHENOTYPES
    }


def _reproduction_intents(
    sim: Simulation,
    *,
    before: dict[int, tuple[str, int, int]],
) -> tuple[dict[str, int], dict[str, int], dict[str, int]]:
    attempts = _zeros()
    resource_qualified = _zeros()
    capacity_rejected = _zeros()
    intents = sim.last_intents
    resolutions = sim.last_resolutions
    rows = np.flatnonzero(intents.action == int(Action.REPRODUCE)).astype(np.int32)
    for index in rows.tolist():
        entity_id = int(intents.carrier_id[index])
        info = before.get(entity_id)
        if info is None:
            raise ValueError("T23 reproduction intent carrier missing from pre-step snapshot")
        phenotype = info[0]
        attempts[phenotype] += 1
        reason = int(resolutions.failure_reason[index])
        if reason != int(FailureReason.INSUFFICIENT_RESOURCE):
            resource_qualified[phenotype] += 1
        if reason == int(FailureReason.INSUFFICIENT_CAPACITY):
            capacity_rejected[phenotype] += 1
    return attempts, resource_qualified, capacity_rejected


def _step_exposure(
    sim: Simulation,
    *,
    before: dict[int, tuple[str, int, int]],
    after: dict[int, tuple[str, int, int]],
    flow: dict[str, dict[str, int]],
    eligible: dict[str, int],
    eligible_lineages: dict[str, int],
) -> dict[str, dict[str, int]]:
    entity, founder, descendant, before_lineages = _snapshot_counts(before)
    _, _, _, after_lineages = _snapshot_counts(after)
    attempts, resource_qualified, capacity_rejected = _reproduction_intents(
        sim, before=before
    )
    result = _blank_exposure()
    for name in PHENOTYPES:
        births = int(flow["births"][name])
        result["entity_ticks"][name] = int(entity[name])
        result["founder_entity_ticks"][name] = int(founder[name])
        result["descendant_entity_ticks"][name] = int(descendant[name])
        result["lineage_ticks"][name] = len(before_lineages[name])
        result["eligible_reproduction_entity_ticks"][name] = int(eligible[name])
        result["eligible_reproduction_lineage_ticks"][name] = int(eligible_lineages[name])
        result["reproduction_intents"][name] = int(attempts[name])
        result["resource_qualified_reproduction_intents"][name] = int(
            resource_qualified[name]
        )
        result["capacity_rejected_reproduction_intents"][name] = int(
            capacity_rejected[name]
        )
        result["committed_births"][name] = births
        result["death_risk_entity_ticks"][name] = int(entity[name]) + births
        result["founder_death_risk_ticks"][name] = int(founder[name])
        result["descendant_death_risk_ticks"][name] = int(descendant[name]) + births
        result["committed_deaths"][name] = int(flow["deaths"][name])
        result["founder_deaths"][name] = int(flow["founder_deaths"][name])
        result["descendant_deaths"][name] = int(flow["descendant_deaths"][name])
        result["lineage_extinctions"][name] = len(
            before_lineages[name] - after_lineages[name]
        )
    return result


def _rate(numerator: int, denominator: int) -> float | None:
    if int(denominator) <= 0:
        return None
    return float(int(numerator) / int(denominator))


def _hazards(exposure: dict[str, dict[str, int]]) -> dict[str, dict[str, float | None]]:
    result: dict[str, dict[str, float | None]] = {
        "birth_per_entity_tick": {},
        "birth_per_eligible_entity_tick": {},
        "reproduction_intent_per_entity_tick": {},
        "birth_per_reproduction_intent": {},
        "birth_per_resource_qualified_intent": {},
        "death_per_at_risk_entity_tick": {},
        "founder_death_per_founder_tick": {},
        "descendant_death_per_descendant_at_risk_tick": {},
        "lineage_extinction_per_lineage_tick": {},
    }
    for name in PHENOTYPES:
        births = exposure["committed_births"][name]
        deaths = exposure["committed_deaths"][name]
        result["birth_per_entity_tick"][name] = _rate(
            births, exposure["entity_ticks"][name]
        )
        result["birth_per_eligible_entity_tick"][name] = _rate(
            births, exposure["eligible_reproduction_entity_ticks"][name]
        )
        result["reproduction_intent_per_entity_tick"][name] = _rate(
            exposure["reproduction_intents"][name], exposure["entity_ticks"][name]
        )
        result["birth_per_reproduction_intent"][name] = _rate(
            births, exposure["reproduction_intents"][name]
        )
        result["birth_per_resource_qualified_intent"][name] = _rate(
            births, exposure["resource_qualified_reproduction_intents"][name]
        )
        result["death_per_at_risk_entity_tick"][name] = _rate(
            deaths, exposure["death_risk_entity_ticks"][name]
        )
        result["founder_death_per_founder_tick"][name] = _rate(
            exposure["founder_deaths"][name],
            exposure["founder_death_risk_ticks"][name],
        )
        result["descendant_death_per_descendant_at_risk_tick"][name] = _rate(
            exposure["descendant_deaths"][name],
            exposure["descendant_death_risk_ticks"][name],
        )
        result["lineage_extinction_per_lineage_tick"][name] = _rate(
            exposure["lineage_extinctions"][name], exposure["lineage_ticks"][name]
        )
    return result


def _run_branch(
    checkpoint: Path,
    *,
    arm: str,
    output: Path,
    p: ThoughtEventT23Parameters,
    source_profile: dict[str, Any],
    reference_units_by_tick: dict[int, int] | None = None,
    policy_observer: Any | None = None,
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
            raise ValueError("T23 equalized arm requires reference schedule")
        _apply_arm(sim, "physical-identity", t14p)
        equalized_audit = _install_equal_total_cost(
            sim,
            reference_units_by_tick=reference_units_by_tick,
            energy_per_cost_unit=p.energy_per_cost_unit,
        )
    else:
        raise ValueError(f"unsupported T23 arm: {arm}")

    initial_alive = int(np.count_nonzero(sim.entities.alive))
    start_births = int(sim.total_births)
    start_deaths = int(sim.total_deaths)
    initial_snapshot = _snapshot_entities(sim, source_profile=source_profile)
    initial_demography = _living_demography(
        initial_snapshot, source_profile=source_profile
    )
    initial_counts = dict(initial_demography["alive_by_phenotype"])
    previous_observation_counts = dict(initial_counts)

    cumulative_flow = {
        "births": _zeros(),
        "deaths": _zeros(),
        "founder_deaths": _zeros(),
        "descendant_deaths": _zeros(),
    }
    interval_flow = {
        "births": _zeros(),
        "deaths": _zeros(),
        "founder_deaths": _zeros(),
        "descendant_deaths": _zeros(),
    }
    cumulative_exposure = _blank_exposure()
    interval_exposure = _blank_exposure()
    target_ticks = {p.source_ticks + value: value for value in p.observation_ticks}
    observation_records: list[dict[str, Any]] = []
    units_by_tick: dict[int, int] = {}
    physical_units = 0
    physical_energy = 0.0
    before = initial_snapshot

    for _ in range(p.branch_ticks):
        eligible, eligible_lineages = _reproduction_eligibility(
            sim, snapshot=before
        )
        policy_pre = (
            None
            if policy_observer is None
            else policy_observer.before_step(sim, before=before)
        )
        activation_tick = int(sim.tick)
        stats = sim.step()
        if policy_observer is not None:
            policy_observer.after_step(sim, policy_pre)
        after = _snapshot_entities(sim, source_profile=source_profile)
        flow = _classify_step(sim, before=before, after=after)
        step_exposure = _step_exposure(
            sim,
            before=before,
            after=after,
            flow=flow,
            eligible=eligible,
            eligible_lineages=eligible_lineages,
        )
        for key in cumulative_flow:
            _add(cumulative_flow[key], flow[key])
            _add(interval_flow[key], flow[key])
        _add_exposure(cumulative_exposure, step_exposure)
        _add_exposure(interval_exposure, step_exposure)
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
            name: initial_counts[name]
            + cumulative_flow["births"][name]
            - cumulative_flow["deaths"][name]
            == alive_counts[name]
            for name in PHENOTYPES
        }
        interval_exact = {
            name: previous_observation_counts[name]
            + interval_flow["births"][name]
            - interval_flow["deaths"][name]
            == alive_counts[name]
            for name in PHENOTYPES
        }
        exposure_bounds = {
            name: (
                cumulative_exposure["committed_births"][name]
                <= cumulative_exposure["resource_qualified_reproduction_intents"][name]
                <= cumulative_exposure["reproduction_intents"][name]
                <= cumulative_exposure["entity_ticks"][name]
                and cumulative_exposure["committed_deaths"][name]
                <= cumulative_exposure["death_risk_entity_ticks"][name]
            )
            for name in PHENOTYPES
        }
        metrics.update(living)
        metrics.update({
            "branch_tick": int(branch_tick),
            "interval_demographic_flow": {
                key: dict(values) for key, values in interval_flow.items()
            },
            "cumulative_demographic_flow": {
                key: dict(values) for key, values in cumulative_flow.items()
            },
            "interval_exposure": {
                key: dict(values) for key, values in interval_exposure.items()
            },
            "cumulative_exposure": {
                key: dict(values) for key, values in cumulative_exposure.items()
            },
            "interval_hazards": _hazards(interval_exposure),
            "cumulative_hazards": _hazards(cumulative_exposure),
            "cumulative_population_reconstruction_exact": cumulative_exact,
            "interval_population_reconstruction_exact": interval_exact,
            "cumulative_exposure_bounds_exact": exposure_bounds,
        })
        observation_records.append(metrics)
        previous_observation_counts = dict(alive_counts)
        interval_flow = {
            "births": _zeros(),
            "deaths": _zeros(),
            "founder_deaths": _zeros(),
            "descendant_deaths": _zeros(),
        }
        interval_exposure = _blank_exposure()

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
        "thought_event_parent_links_total": int(
            sim.subject_vm.thought_event_accounting.parent_links
        ),
        "study_only_no_recall_cost_match": arm == "no-recall-cost-matched-control",
        "study_only_equal_total_cost": arm == "physical-equalized-total-cost-control",
        "lifecycle_identity_reconstruction_exact": True,
        "exposure_accounting_exact": all(
            all(item["cumulative_exposure_bounds_exact"].values())
            for item in observation_records
        ),
    }
    if equalized_audit is not None:
        result["equalized_cost_audit"] = dict(equalized_audit)
    if policy_observer is not None:
        result["eligible_policy_observer"] = policy_observer.finalize()
    return result


def _run_arm_task(
    source: dict[str, Any],
    root_path: str,
    p: ThoughtEventT23Parameters,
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
        "schema": T23_RECORD_SCHEMA,
        "project_version": __version__,
        "seed": seed,
        "source_panel": "t21-reference" if seed in T21_PANEL else "t22-independent",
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


def run_t23_study(
    turnover_config: str | Path,
    subject_vm_config: str | Path,
    *,
    output_dir: str | Path,
    parameters: ThoughtEventT23Parameters = ThoughtEventT23Parameters(),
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
    t19p = _t19_parameters(parameters, parameters.seeds)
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
    with ProcessPoolExecutor(max_workers=min(12, len(parameters.seeds) * 4)) as executor:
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
        "schema": T23_STUDY_SCHEMA,
        "project_version": __version__,
        "turnover_config": turnover_path.name,
        "turnover_config_sha256": _sha256_file(turnover_path),
        "subject_vm_config": subject_vm_path.name,
        "subject_vm_config_sha256": _sha256_file(subject_vm_path),
        "merged_config_sha256": _sha256_file(merged_path),
        "parameters": asdict(parameters),
        "source_panels": {
            "t21-reference": list(T21_PANEL),
            "t22-independent": list(T22_PANEL),
        },
        "arms": list(ARMS),
        "phenotypes": list(PHENOTYPES),
        "safe_scale": SAFE_SCALE,
        "entity_tick_definition": "alive at beginning of simulation tick",
        "death_risk_tick_definition": "beginning-of-tick alive plus same-tick committed newborns",
        "reproduction_opportunity_definition": "energy-and-fertility-qualified beginning-of-tick entity",
        "reproduction_intent_definition": "chosen REPRODUCE action before lifecycle commit",
        "resource_qualified_intent_definition": "REPRODUCE intent not rejected for insufficient resource",
        "hazard_observer_is_read_only": True,
        "shared_source_checkpoint_per_seed": True,
        "mutation_after_branch": False,
        "natural_selection_claim_authorized": False,
        "ecological_fitness_claim_authorized": False,
        "cognitive_value_claim_authorized": False,
        "seed_records": seed_records,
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
    parser.add_argument(
        "--seeds", default=",".join(str(value) for value in T23_SEEDS)
    )
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_t23_study(
        args.turnover_config,
        args.subject_vm_config,
        output_dir=args.output,
        parameters=ThoughtEventT23Parameters(seeds=_parse_seeds(args.seeds)),
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": report["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
