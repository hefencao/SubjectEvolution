"""T24 eligible-state and reproduction-intent propensity mediation audit.

The study preserves both T23 source panels, the replicated safe physical-cost
scale, five shared-checkpoint arms, 480-tick horizon and mutation-off contract.
It adds a read-only full-policy observer on every energy/fertility-eligible
entity-tick.  The observer exports exact P(REPRODUCE), sampled body action,
final intent, lineage identity and pre-registered coarse state strata.

The resulting decomposition is descriptive and model-free.  It does not assign
cognitive intent, value, natural selection or ecological fitness semantics.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any

from .. import __version__
from .subject_vm_eligible_policy_mediation import EligiblePolicyMediationObserver
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output
from .subject_vm_thought_event_t14_turnover import _merge_turnover_subject_vm
from .subject_vm_thought_event_t19_lineage_frequency import ARMS, PHENOTYPES, SAFE_SCALE
from .subject_vm_thought_event_t20_temporal_stability import HEALTH_CHECKPOINTS, OBSERVATION_TICKS
from .subject_vm_thought_event_t23_exposure_normalized_hazards import (
    T21_PANEL,
    T22_PANEL,
    T23_SEEDS,
    ThoughtEventT23Parameters,
    _prepare_source,
    _run_branch,
    _t19_parameters,
)

T24_STUDY_SCHEMA = "se-subject-vm-thought-event-t24-intent-mediation-study-v1"
T24_RECORD_SCHEMA = "se-subject-vm-thought-event-t24-intent-mediation-seed-record-v1"


@dataclass(frozen=True)
class ThoughtEventT24Parameters:
    seeds: tuple[int, ...] = T23_SEEDS
    source_ticks: int = 1
    branch_ticks: int = 480
    observation_ticks: tuple[int, ...] = OBSERVATION_TICKS
    health_checkpoints: tuple[int, ...] = HEALTH_CHECKPOINTS
    initial_population: int = 128
    energy_per_cost_unit: float = SAFE_SCALE

    def validate(self) -> None:
        if self.seeds != T23_SEEDS:
            raise ValueError("T24 must preserve both frozen T23 source panels")
        if (self.source_ticks, self.branch_ticks) != (1, 480):
            raise ValueError("T24 source/horizon contract changed")
        if self.observation_ticks != OBSERVATION_TICKS:
            raise ValueError("T24 observation schedule changed")
        if self.health_checkpoints != HEALTH_CHECKPOINTS:
            raise ValueError("T24 health checkpoint contract changed")
        if self.initial_population != 128:
            raise ValueError("T24 initial population must remain 128")
        if float(self.energy_per_cost_unit) != SAFE_SCALE:
            raise ValueError("T24 must preserve the replicated safe scale")


def _t23_parameters(p: ThoughtEventT24Parameters) -> ThoughtEventT23Parameters:
    return ThoughtEventT23Parameters(
        seeds=p.seeds,
        source_ticks=p.source_ticks,
        branch_ticks=p.branch_ticks,
        observation_ticks=p.observation_ticks,
        health_checkpoints=p.health_checkpoints,
        initial_population=p.initial_population,
        energy_per_cost_unit=p.energy_per_cost_unit,
    )


def _run_arm_task(
    source: dict[str, Any],
    root_path: str,
    p: ThoughtEventT24Parameters,
    arm: str,
    reference_units_by_tick: dict[int, int] | None = None,
) -> dict[str, Any]:
    root = Path(root_path)
    seed = int(source["seed"])
    observer = EligiblePolicyMediationObserver(source_profile=source["source_profile"])
    return _run_branch(
        Path(source["checkpoint"]),
        arm=arm,
        output=root / f"seed_{seed}" / arm,
        p=_t23_parameters(p),
        source_profile=source["source_profile"],
        reference_units_by_tick=reference_units_by_tick,
        policy_observer=observer,
    )


def _write_seed_record(
    source: dict[str, Any],
    root_path: str,
    arms: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    root = Path(root_path)
    seed = int(source["seed"])
    record: dict[str, Any] = {
        "schema": T24_RECORD_SCHEMA,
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


def run_t24_study(
    turnover_config: str | Path,
    subject_vm_config: str | Path,
    *,
    output_dir: str | Path,
    parameters: ThoughtEventT24Parameters = ThoughtEventT24Parameters(),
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
    t19p = _t19_parameters(_t23_parameters(parameters), parameters.seeds)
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
                int(key): int(value)
                for key, value in physical["physical_cost_units_by_tick"].items()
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
        "schema": T24_STUDY_SCHEMA,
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
        "eligible_state_definition": "energy requirement and fertility >= 0.5 at beginning of tick",
        "reproduction_probability_definition": "full masked softmax probability for Action.REPRODUCE",
        "dedicated_reproduction_cooldown_state_available": False,
        "sampled_body_action_and_final_intent_recorded": True,
        "lineage_and_pre_registered_coarse_state_cells_recorded": True,
        "observer_is_read_only": True,
        "shared_source_checkpoint_per_seed": True,
        "mutation_after_branch": False,
        "natural_selection_claim_authorized": False,
        "ecological_fitness_claim_authorized": False,
        "cognitive_intent_claim_authorized": False,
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
    parser.add_argument("--seeds", default=",".join(str(value) for value in T23_SEEDS))
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_t24_study(
        args.turnover_config,
        args.subject_vm_config,
        output_dir=args.output,
        parameters=ThoughtEventT24Parameters(seeds=_parse_seeds(args.seeds)),
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": report["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
