"""T18 independent-source lower physical recall-cost scale qualification.

The study reuses the three frozen T17 independent sources, 480-tick horizon and health
thresholds.  One accounting-only branch and three equal-cost physical controls
are run for each pre-registered positive conversion scale.  Scale zero is the
accounting-only baseline because production physical coupling intentionally
requires a strictly positive conversion when enabled.

This is a parameter qualification study.  It does not authorize natural
selection, ecological fitness, cognitive value or recall-structure advantage.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..runtime.sim import Simulation
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output
from .subject_vm_thought_event_t14_turnover import (
    ThoughtEventT14Parameters,
    _merge_turnover_subject_vm,
    _prime_source,
    _run_arm,
)

T18_STUDY_SCHEMA = "se-subject-vm-thought-event-t18-independent-lower-cost-scale-study-v1"
T18_RECORD_SCHEMA = "se-subject-vm-thought-event-t18-independent-lower-cost-scale-seed-record-v1"

POSITIVE_SCALES = (
    0.0000009765625,
    0.000001953125,
    0.00000390625,
    0.0000078125,
    0.000015625,
)
PHYSICAL_ARMS = (
    "physical-identity",
    "zero-content-equal-cost-control",
    "no-recall-cost-matched-control",
)


def scale_key(value: float) -> str:
    return format(float(value), ".12f").rstrip("0").rstrip(".")


@dataclass(frozen=True)
class ThoughtEventT18Parameters:
    seeds: tuple[int, ...]
    source_ticks: int = 1
    branch_ticks: int = 480
    checkpoints: tuple[int, ...] = (120, 240, 360, 480)
    initial_population: int = 128
    scales: tuple[float, ...] = POSITIVE_SCALES

    def validate(self) -> None:
        if self.seeds != (13801, 13802, 13803):
            raise ValueError("T18 must reuse the frozen T17 independent-source panel")
        if (self.source_ticks, self.branch_ticks, self.checkpoints) != (1, 480, (120, 240, 360, 480)):
            raise ValueError("T18 source/branch/checkpoint contract changed")
        if self.initial_population != 128:
            raise ValueError("T18 initial population must remain 128")
        if tuple(float(value) for value in self.scales) != POSITIVE_SCALES:
            raise ValueError("T18 pre-registered scale panel changed")
        if tuple(sorted(self.scales)) != self.scales or len(set(self.scales)) != len(self.scales):
            raise ValueError("T18 scales must be unique and ordered")


def _t14_parameters(p: ThoughtEventT18Parameters, *, scale: float) -> ThoughtEventT14Parameters:
    # T14 validation is intentionally not called because T18 is the authorized
    # lower independent-source scale panel.  All non-scale contracts remain identical.
    return ThoughtEventT14Parameters(
        seeds=p.seeds,
        source_ticks=p.source_ticks,
        branch_ticks=p.branch_ticks,
        checkpoints=p.checkpoints,
        initial_population=p.initial_population,
        energy_per_cost_unit=float(scale),
    )


def _prepare_seed_source(
    merged_path: str,
    root_path: str,
    seed: int,
    parameters: ThoughtEventT18Parameters,
) -> dict[str, Any]:
    root = Path(root_path)
    base = load_config(Path(merged_path))
    seed_root = root / f"seed_{seed}"
    source_cfg = replace(base, run=replace(base.run, seed=int(seed)))
    source = Simulation(source_cfg, seed_root / "source", backend="cpu")
    base_parameters = _t14_parameters(parameters, scale=POSITIVE_SCALES[-1])
    profile = _prime_source(source, base_parameters)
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


def _run_arm_task(
    checkpoint: str,
    output: str,
    arm: str,
    parameters: ThoughtEventT18Parameters,
    scale: float,
) -> dict[str, Any]:
    return _run_arm(
        Path(checkpoint),
        arm=arm,
        output=Path(output),
        p=_t14_parameters(parameters, scale=float(scale)),
    )


def run_t18_study(
    turnover_config: str | Path,
    subject_vm_config: str | Path,
    *,
    output_dir: str | Path,
    parameters: ThoughtEventT18Parameters,
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    root = Path(output_dir).expanduser().resolve()
    _prepare_output(root, overwrite=overwrite)
    turnover_path = Path(turnover_config).expanduser().resolve()
    subject_vm_path = Path(subject_vm_config).expanduser().resolve()
    merged_path = _merge_turnover_subject_vm(turnover_path, subject_vm_path, root / "merged_source_config.json")

    with ProcessPoolExecutor(max_workers=len(parameters.seeds)) as executor:
        source_futures = {
            int(seed): executor.submit(
                _prepare_seed_source,
                str(merged_path),
                str(root),
                int(seed),
                parameters,
            )
            for seed in parameters.seeds
        }
        sources = {int(seed): source_futures[int(seed)].result() for seed in parameters.seeds}

    accounting_by_seed: dict[int, dict[str, Any]] = {}
    with ProcessPoolExecutor(max_workers=len(parameters.seeds)) as executor:
        futures = {
            int(seed): executor.submit(
                _run_arm_task,
                sources[int(seed)]["checkpoint"],
                str(root / f"seed_{seed}" / "scale_0" / "accounting-only"),
                "accounting-only",
                parameters,
                POSITIVE_SCALES[-1],
            )
            for seed in parameters.seeds
        }
        for seed in parameters.seeds:
            accounting_by_seed[int(seed)] = futures[int(seed)].result()

    scale_records_by_seed: dict[int, dict[str, Any]] = {int(seed): {} for seed in parameters.seeds}
    for scale in parameters.scales:
        key = scale_key(scale)
        tasks = []
        with ProcessPoolExecutor(max_workers=len(parameters.seeds) * len(PHYSICAL_ARMS)) as executor:
            for seed in parameters.seeds:
                for arm in PHYSICAL_ARMS:
                    future = executor.submit(
                        _run_arm_task,
                        sources[int(seed)]["checkpoint"],
                        str(root / f"seed_{seed}" / f"scale_{key}" / arm),
                        arm,
                        parameters,
                        float(scale),
                    )
                    tasks.append((int(seed), arm, future))
            arms_by_seed: dict[int, dict[str, Any]] = {int(seed): {} for seed in parameters.seeds}
            for seed, arm, future in tasks:
                arms_by_seed[seed][arm] = future.result()
        for seed in parameters.seeds:
            scale_records_by_seed[int(seed)][key] = {
                "energy_per_cost_unit": float(scale),
                "arms": arms_by_seed[int(seed)],
            }

    seed_records: list[dict[str, Any]] = []
    for seed in parameters.seeds:
        source = sources[int(seed)]
        record: dict[str, Any] = {
            "schema": T18_RECORD_SCHEMA,
            "project_version": __version__,
            "seed": int(seed),
            "shared_checkpoint": source["checkpoint_relative"],
            "shared_checkpoint_sha256": source["checkpoint_sha256"],
            "shared_source_tick": source["shared_source_tick"],
            "shared_source_alive": source["shared_source_alive"],
            "source_profile": source["source_profile"],
            "accounting_only": accounting_by_seed[int(seed)],
            "scale_records": scale_records_by_seed[int(seed)],
        }
        record["record_sha256"] = _canonical_sha256(record)
        _write_json(root / f"seed_{seed}" / "seed_record.json", record)
        seed_records.append(record)

    report: dict[str, Any] = {
        "schema": T18_STUDY_SCHEMA,
        "project_version": __version__,
        "turnover_config": turnover_path.name,
        "turnover_config_sha256": _sha256_file(turnover_path),
        "subject_vm_config": subject_vm_path.name,
        "subject_vm_config_sha256": _sha256_file(subject_vm_path),
        "merged_config_sha256": _sha256_file(merged_path),
        "parameters": asdict(parameters),
        "scale_zero_representation": "accounting-only production physical coupling disabled",
        "positive_physical_arms": list(PHYSICAL_ARMS),
        "seed_records": seed_records,
        "shared_source_checkpoint_per_seed": True,
        "parallelization": "source-checkpoints-plus-scale-wave-processes-v1",
        "source_internal_scale_order_preserved": True,
        "prior_t17_sources": [13801, 13802, 13803],
        "t17_failed_upper_scale": 0.000015625,
        "all_new_scales_below_t17_upper_except_retained_boundary": True,
        "independent_source_panel": True,
        "same_t14_health_thresholds": True,
        "same_t14_horizon_and_population": True,
        "mutation_after_branch": False,
        "scale_added_after_observation": False,
        "seed_replacement_after_observation": False,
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
    parser.add_argument("--seeds", default="13801,13802,13803")
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_t18_study(
        args.turnover_config,
        args.subject_vm_config,
        output_dir=args.output,
        parameters=ThoughtEventT18Parameters(seeds=_parse_seeds(args.seeds)),
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": report["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
