"""T19 shared-source physical-cost-mediated lineage-frequency audit.

The study starts from one phenotype-balanced turnover checkpoint per frozen T18
source. Four inherited readout-only recall phenotypes are represented by 32
founder lineages each. Branch mutation stays disabled. The replicated safe
physical conversion (0.0000078125 energy per count unit) is compared with an
accounting-only branch, equal-content controls and a study-only equal-total-cost
settlement that removes the phenotype-specific debit gradient while preserving
the heterogeneous arm's exact total debit schedule.

Any response is an experimental physical-cost-mediated lineage-frequency
response. It is not a natural-selection, ecological-fitness, cognition or value
claim.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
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
from ..subject_vm import SubjectVMRecallPhysicalCostBatch, recall_structure_cost_rows
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output
from .subject_vm_thought_event_t14_turnover import (
    ThoughtEventT14Parameters,
    _apply_arm,
    _merge_turnover_subject_vm,
    _metrics as _t14_metrics,
    _prime_source,
    _state_sha,
)

T19_STUDY_SCHEMA = "se-subject-vm-thought-event-t19-lineage-frequency-study-v1"
T19_RECORD_SCHEMA = "se-subject-vm-thought-event-t19-lineage-frequency-seed-record-v1"

SAFE_SCALE = 0.0000078125
SEEDS = (13801, 13802, 13803)
PHENOTYPES = ("disabled", "low", "medium", "high-cross-region")
ARMS = (
    "accounting-only",
    "physical-heterogeneous",
    "zero-content-equal-cost-control",
    "no-recall-cost-matched-control",
    "physical-equalized-total-cost-control",
)


@dataclass(frozen=True)
class ThoughtEventT19Parameters:
    seeds: tuple[int, ...] = SEEDS
    source_ticks: int = 1
    branch_ticks: int = 480
    checkpoints: tuple[int, ...] = (120, 240, 360, 480)
    initial_population: int = 128
    energy_per_cost_unit: float = SAFE_SCALE

    def validate(self) -> None:
        if self.seeds != SEEDS:
            raise ValueError("T19 must use the frozen T18 independent sources")
        if (self.source_ticks, self.branch_ticks, self.checkpoints) != (
            1,
            480,
            (120, 240, 360, 480),
        ):
            raise ValueError("T19 horizon/checkpoint contract changed")
        if self.initial_population != 128:
            raise ValueError("T19 initial population must remain 128")
        if float(self.energy_per_cost_unit) != SAFE_SCALE:
            raise ValueError("T19 must use the replicated T18 safe scale")


def _t14_parameters(p: ThoughtEventT19Parameters) -> ThoughtEventT14Parameters:
    return ThoughtEventT14Parameters(
        seeds=p.seeds,
        source_ticks=p.source_ticks,
        branch_ticks=p.branch_ticks,
        checkpoints=p.checkpoints,
        initial_population=p.initial_population,
        energy_per_cost_unit=p.energy_per_cost_unit,
    )


def _stable_u64(*parts: int) -> int:
    h = hashlib.sha256()
    for part in parts:
        h.update(int(part).to_bytes(16, "little", signed=True))
    return int.from_bytes(h.digest()[:8], "little")


def _profile_costs(sim: Simulation, profile: dict[str, Any]) -> dict[str, int]:
    storage = sim.subject_vm.storage
    if storage is None:
        raise ValueError("T19 source requires Subject VM storage")
    cfg = sim.subject_vm.cfg.thought_event.recall.structure_evolution.phenotype_cost
    result: dict[str, int] = {}
    for phenotype, raw_rows in profile["rows_by_phenotype"].items():
        rows = np.asarray(raw_rows, dtype=np.int32)
        values = recall_structure_cost_rows(storage, rows, cfg).total_cost_units
        unique = np.unique(values)
        if unique.size != 1:
            raise ValueError("T19 founder phenotype must have one structure cost")
        result[str(phenotype)] = int(unique[0])
    return result


def _prepare_source(
    merged_path: str,
    root_path: str,
    seed: int,
    p: ThoughtEventT19Parameters,
) -> dict[str, Any]:
    root = Path(root_path)
    base = load_config(Path(merged_path))
    seed_root = root / f"seed_{seed}"
    source_cfg = replace(base, run=replace(base.run, seed=int(seed)))
    source = Simulation(source_cfg, seed_root / "source", backend="cpu")
    profile = _prime_source(source, _t14_parameters(p))
    profile["phenotype_structure_cost_units"] = _profile_costs(source, profile)
    source.step()
    checkpoint = source.save_full_checkpoint(seed_root / "shared_source.sechk")
    return {
        "seed": int(seed),
        "checkpoint": str(checkpoint),
        "checkpoint_relative": checkpoint.relative_to(root).as_posix(),
        "checkpoint_sha256": _sha256_file(checkpoint),
        "shared_source_tick": int(source.tick),
        "shared_source_alive": int(np.count_nonzero(source.entities.alive)),
        "source_profile": profile,
    }


def _phenotype_metrics(
    sim: Simulation,
    *,
    source_profile: dict[str, Any],
    start_births: int,
    start_deaths: int,
    initial_alive: int,
) -> dict[str, Any]:
    value = _t14_metrics(
        sim,
        start_births=start_births,
        start_deaths=start_deaths,
        initial_alive=initial_alive,
    )
    active = np.flatnonzero(sim.entities.alive).astype(np.int32)
    mapping = source_profile["founder_lineage_to_phenotype"]
    counts = {name: 0 for name in PHENOTYPES}
    lineages_by = {name: set() for name in PHENOTYPES}
    for row in active.tolist():
        lineage = str(int(sim.entities.lineage_id[row]))
        phenotype = mapping.get(lineage)
        if phenotype not in counts:
            raise ValueError(f"T19 living lineage has no founder phenotype: {lineage}")
        counts[phenotype] += 1
        lineages_by[phenotype].add(int(lineage))
    total = max(int(active.size), 1)
    frequencies = {name: float(counts[name] / total) for name in PHENOTYPES}
    costs = source_profile["phenotype_structure_cost_units"]
    mean_cost = float(sum(counts[name] * int(costs[name]) for name in PHENOTYPES) / total)
    lineage_ids = sim.entities.lineage_id[active]
    _, lineage_counts = np.unique(lineage_ids, return_counts=True)
    lineage_freq = lineage_counts.astype(np.float64) / total
    effective_lineages = float(1.0 / np.sum(lineage_freq * lineage_freq)) if lineage_freq.size else 0.0
    value.update({
        "phenotype_counts": counts,
        "phenotype_frequencies": frequencies,
        "living_founder_lineage_counts_by_phenotype": {
            name: len(lineages_by[name]) for name in PHENOTYPES
        },
        "mean_founder_structure_cost_units": mean_cost,
        "effective_founder_lineages": effective_lineages,
        "low_cost_combined_frequency": float(frequencies["disabled"] + frequencies["low"]),
        "high_cost_combined_frequency": float(frequencies["medium"] + frequencies["high-cross-region"]),
    })
    return value


def _install_equal_total_cost(
    sim: Simulation,
    *,
    reference_units_by_tick: dict[int, int],
    energy_per_cost_unit: float,
) -> dict[str, Any]:
    runtime = sim.subject_vm
    original = runtime.activate
    audit = {
        "reference_units_total": 0,
        "settled_units_total": 0,
        "maximum_per_row_unit_spread": 0,
        "ticks": 0,
    }

    def activate_equalized(self: Any, **kwargs: Any) -> Any:
        result = original(**kwargs)
        tick = int(kwargs["tick"])
        batch = self.last_recall_physical_cost_batch
        if batch is None:
            raise ValueError("T19 equalized control requires a physical cost batch")
        reference = int(reference_units_by_tick[tick])
        n = int(batch.rows.size)
        if n <= 0:
            if reference != 0:
                raise ValueError("T19 cannot settle positive reference cost without rows")
            return result
        quotient, remainder = divmod(reference, n)
        assigned = np.full(n, quotient, dtype=np.int64)
        if remainder:
            entity_ids = sim.entities.entity_id[batch.rows]
            order = sorted(
                range(n),
                key=lambda index: _stable_u64(int(entity_ids[index]), tick, 1901),
            )
            assigned[np.asarray(order[:remainder], dtype=np.int32)] += 1
        spread = int(np.max(assigned) - np.min(assigned)) if assigned.size else 0
        zeros = np.zeros(n, dtype=np.int64)
        self.last_recall_physical_cost_batch = SubjectVMRecallPhysicalCostBatch(
            tick=tick,
            rows=batch.rows.copy(),
            structure_cost_units=assigned.copy(),
            search_cost_units=zeros.copy(),
            read_cost_units=zeros.copy(),
            ingress_cost_units=zeros.copy(),
            total_cost_units=assigned.copy(),
            energy_cost=assigned.astype(np.float64) * float(energy_per_cost_unit),
        )
        audit["reference_units_total"] += reference
        audit["settled_units_total"] += int(np.sum(assigned, dtype=np.int64))
        audit["maximum_per_row_unit_spread"] = max(
            int(audit["maximum_per_row_unit_spread"]), spread
        )
        audit["ticks"] += 1
        return result

    runtime.activate = MethodType(activate_equalized, runtime)
    return audit


def _run_branch(
    checkpoint: Path,
    *,
    arm: str,
    output: Path,
    p: ThoughtEventT19Parameters,
    source_profile: dict[str, Any],
    reference_units_by_tick: dict[int, int] | None = None,
) -> dict[str, Any]:
    t14p = _t14_parameters(p)
    sim = Simulation.from_checkpoint(
        checkpoint,
        output,
        backend="cpu",
        until_tick=p.source_ticks + p.branch_ticks,
    )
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
            raise ValueError("T19 equalized arm requires reference schedule")
        _apply_arm(sim, "physical-identity", t14p)
        equalized_audit = _install_equal_total_cost(
            sim,
            reference_units_by_tick=reference_units_by_tick,
            energy_per_cost_unit=p.energy_per_cost_unit,
        )
    else:
        raise ValueError(f"unsupported T19 arm: {arm}")

    initial_alive = int(np.count_nonzero(sim.entities.alive))
    start_births = int(sim.total_births)
    start_deaths = int(sim.total_deaths)
    target_ticks = {p.source_ticks + value for value in p.checkpoints}
    checkpoint_records: list[dict[str, Any]] = []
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
        if sim.tick in target_ticks:
            checkpoint_records.append(_phenotype_metrics(
                sim,
                source_profile=source_profile,
                start_births=start_births,
                start_deaths=start_deaths,
                initial_alive=initial_alive,
            ))
    arena = sim.subject_vm.thought_event_arena
    parent_links = 0 if arena is None else int(np.sum(arena.parent_count, dtype=np.int64))
    result: dict[str, Any] = {
        "arm": arm,
        "initial_alive": initial_alive,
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


def _run_seed(
    source: dict[str, Any],
    root_path: str,
    p: ThoughtEventT19Parameters,
) -> dict[str, Any]:
    root = Path(root_path)
    seed = int(source["seed"])
    checkpoint = Path(source["checkpoint"])
    profile = source["source_profile"]
    seed_root = root / f"seed_{seed}"
    accounting = _run_branch(
        checkpoint,
        arm="accounting-only",
        output=seed_root / "accounting-only",
        p=p,
        source_profile=profile,
    )
    physical = _run_branch(
        checkpoint,
        arm="physical-heterogeneous",
        output=seed_root / "physical-heterogeneous",
        p=p,
        source_profile=profile,
    )
    schedule = {int(k): int(v) for k, v in physical["physical_cost_units_by_tick"].items()}
    zero = _run_branch(
        checkpoint,
        arm="zero-content-equal-cost-control",
        output=seed_root / "zero-content-equal-cost-control",
        p=p,
        source_profile=profile,
    )
    no_recall = _run_branch(
        checkpoint,
        arm="no-recall-cost-matched-control",
        output=seed_root / "no-recall-cost-matched-control",
        p=p,
        source_profile=profile,
    )
    equalized = _run_branch(
        checkpoint,
        arm="physical-equalized-total-cost-control",
        output=seed_root / "physical-equalized-total-cost-control",
        p=p,
        source_profile=profile,
        reference_units_by_tick=schedule,
    )
    record: dict[str, Any] = {
        "schema": T19_RECORD_SCHEMA,
        "project_version": __version__,
        "seed": seed,
        "shared_checkpoint": source["checkpoint_relative"],
        "shared_checkpoint_sha256": source["checkpoint_sha256"],
        "shared_source_tick": source["shared_source_tick"],
        "shared_source_alive": source["shared_source_alive"],
        "source_profile": profile,
        "arms": {
            "accounting-only": accounting,
            "physical-heterogeneous": physical,
            "zero-content-equal-cost-control": zero,
            "no-recall-cost-matched-control": no_recall,
            "physical-equalized-total-cost-control": equalized,
        },
    }
    record["record_sha256"] = _canonical_sha256(record)
    _write_json(seed_root / "seed_record.json", record)
    return record


def run_t19_study(
    turnover_config: str | Path,
    subject_vm_config: str | Path,
    *,
    output_dir: str | Path,
    parameters: ThoughtEventT19Parameters = ThoughtEventT19Parameters(),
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
    with ProcessPoolExecutor(max_workers=len(parameters.seeds)) as executor:
        futures = {
            int(seed): executor.submit(
                _prepare_source,
                str(merged_path),
                str(root),
                int(seed),
                parameters,
            )
            for seed in parameters.seeds
        }
        sources = {int(seed): futures[int(seed)].result() for seed in parameters.seeds}
    with ProcessPoolExecutor(max_workers=len(parameters.seeds)) as executor:
        futures = {
            int(seed): executor.submit(_run_seed, sources[int(seed)], str(root), parameters)
            for seed in parameters.seeds
        }
        seed_records = [futures[int(seed)].result() for seed in parameters.seeds]

    report: dict[str, Any] = {
        "schema": T19_STUDY_SCHEMA,
        "project_version": __version__,
        "turnover_config": turnover_path.name,
        "turnover_config_sha256": _sha256_file(turnover_path),
        "subject_vm_config": subject_vm_path.name,
        "subject_vm_config_sha256": _sha256_file(subject_vm_path),
        "merged_config_sha256": _sha256_file(merged_path),
        "parameters": asdict(parameters),
        "arms": list(ARMS),
        "phenotypes": list(PHENOTYPES),
        "seed_records": seed_records,
        "shared_source_checkpoint_per_seed": True,
        "phenotype_balanced_founders": True,
        "founder_count_per_phenotype": 32,
        "real_simulation_birth_death_turnover": True,
        "mutation_after_branch": False,
        "replicated_safe_scale": SAFE_SCALE,
        "equal_total_control_uses_physical_reference_schedule": True,
        "equal_total_remainder_assignment": "stable-entity-id-hash-v1",
        "objective_fact_or_value_used": False,
        "natural_selection_claim_authorized": False,
        "cognitive_advantage_claim_authorized": False,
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
    parser.add_argument("--seeds", default="13801,13802,13803")
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_t19_study(
        args.turnover_config,
        args.subject_vm_config,
        output_dir=args.output,
        parameters=ThoughtEventT19Parameters(seeds=_parse_seeds(args.seeds)),
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": report["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
