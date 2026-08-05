"""T22 independent-source replication of demographic mechanism classes.

The study reuses the frozen T21 lifecycle-plan observer, safe physical-cost
scale, five shared-checkpoint controls, 480-tick horizon and 40-tick read-only
observations on three new sources.  Replication is registered at the mechanism
class level: birth-driven and survival-driven demographic components, source
heterogeneity, low-cost lineage expansion and high-cost lineage extinction.

The experiment does not require new seeds to reproduce old seed-specific
numbers, and it does not authorize natural-selection, ecological-fitness,
cognitive-value, retention, multi-head or language claims.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any

from .. import __version__
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output
from .subject_vm_thought_event_t14_turnover import _merge_turnover_subject_vm
from .subject_vm_thought_event_t19_lineage_frequency import (
    ARMS,
    PHENOTYPES,
    SAFE_SCALE,
    ThoughtEventT19Parameters,
    _prepare_source,
)
from .subject_vm_thought_event_t20_temporal_stability import (
    HEALTH_CHECKPOINTS,
    OBSERVATION_TICKS,
)
from .subject_vm_thought_event_t21_demographic_contributions import _run_arm_task

T22_SEEDS = (13901, 13902, 13903)
T22_STUDY_SCHEMA = "se-subject-vm-thought-event-t22-independent-demographic-replication-study-v1"
T22_RECORD_SCHEMA = "se-subject-vm-thought-event-t22-independent-demographic-replication-seed-record-v1"


@dataclass(frozen=True)
class ThoughtEventT22Parameters:
    seeds: tuple[int, ...] = T22_SEEDS
    source_ticks: int = 1
    branch_ticks: int = 480
    observation_ticks: tuple[int, ...] = OBSERVATION_TICKS
    health_checkpoints: tuple[int, ...] = HEALTH_CHECKPOINTS
    initial_population: int = 128
    energy_per_cost_unit: float = SAFE_SCALE

    def validate(self) -> None:
        if self.seeds != T22_SEEDS:
            raise ValueError("T22 must use the pre-registered independent sources")
        if (self.source_ticks, self.branch_ticks) != (1, 480):
            raise ValueError("T22 source/horizon contract changed")
        if self.observation_ticks != OBSERVATION_TICKS:
            raise ValueError("T22 observation schedule changed")
        if self.health_checkpoints != HEALTH_CHECKPOINTS:
            raise ValueError("T22 health checkpoint contract changed")
        if self.initial_population != 128:
            raise ValueError("T22 initial population must remain 128")
        if float(self.energy_per_cost_unit) != SAFE_SCALE:
            raise ValueError("T22 must use the replicated safe scale")


def _t19_parameters(p: ThoughtEventT22Parameters) -> ThoughtEventT19Parameters:
    return ThoughtEventT19Parameters(
        seeds=p.seeds,
        source_ticks=p.source_ticks,
        branch_ticks=p.branch_ticks,
        checkpoints=p.health_checkpoints,
        initial_population=p.initial_population,
        energy_per_cost_unit=p.energy_per_cost_unit,
    )


def _write_seed_record(
    source: dict[str, Any],
    root_path: str,
    arms: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    root = Path(root_path)
    seed = int(source["seed"])
    record: dict[str, Any] = {
        "schema": T22_RECORD_SCHEMA,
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


def run_t22_study(
    turnover_config: str | Path,
    subject_vm_config: str | Path,
    *,
    output_dir: str | Path,
    parameters: ThoughtEventT22Parameters = ThoughtEventT22Parameters(),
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
    with ProcessPoolExecutor(
        max_workers=min(12, len(parameters.seeds) * len(first_wave_arms))
    ) as executor:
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
        "schema": T22_STUDY_SCHEMA,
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
        "independent_of_t21_sources": True,
        "t21_reference_sources": [13801, 13802, 13803],
        "mechanism_class_replication_not_seedwise_numeric_matching": True,
        "pre_registered_accounting_classes": [
            "high_birth_suppression",
            "high_mortality_excess",
        ],
        "pre_registered_equalized_classes": [
            "low_birth_advantage",
            "low_survival_advantage",
        ],
        "shared_source_checkpoint_per_seed": True,
        "phenotype_balanced_founders": True,
        "founder_count_per_phenotype": 32,
        "real_simulation_birth_death_turnover": True,
        "mutation_after_branch": False,
        "replicated_safe_scale": SAFE_SCALE,
        "equal_total_control_uses_physical_reference_schedule": True,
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
    parser.add_argument("--seeds", default="13901,13902,13903")
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_t22_study(
        args.turnover_config,
        args.subject_vm_config,
        output_dir=args.output,
        parameters=ThoughtEventT22Parameters(seeds=_parse_seeds(args.seeds)),
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": report["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
