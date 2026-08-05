"""T17 independent-source recall-cost boundary replication.

The study uses three new independent sources, 480-tick horizon and health
thresholds.  One accounting-only branch and three equal-cost physical controls
are run for the T16 qualified scale and first higher failed scale.  Scale zero is the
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

T17_STUDY_SCHEMA = "se-subject-vm-thought-event-t17-independent-source-replication-study-v1"
T17_RECORD_SCHEMA = "se-subject-vm-thought-event-t17-independent-source-replication-seed-record-v1"

POSITIVE_SCALES = (0.000015625, 0.00003125)
PHYSICAL_ARMS = (
    "physical-identity",
    "zero-content-equal-cost-control",
    "no-recall-cost-matched-control",
)


def scale_key(value: float) -> str:
    return format(float(value), ".12f").rstrip("0").rstrip(".")


INDEPENDENT_SEEDS = (13801, 13802, 13803)
REPLICATION_SCALES = POSITIVE_SCALES


@dataclass(frozen=True)
class ThoughtEventT17Parameters:
    seeds: tuple[int, ...] = INDEPENDENT_SEEDS
    source_ticks: int = 1
    branch_ticks: int = 480
    checkpoints: tuple[int, ...] = (120, 240, 360, 480)
    initial_population: int = 128
    scales: tuple[float, ...] = POSITIVE_SCALES

    def validate(self) -> None:
        if self.seeds != (13801, 13802, 13803):
            raise ValueError("T17 independent source panel changed")
        if (self.source_ticks, self.branch_ticks, self.checkpoints) != (1, 480, (120, 240, 360, 480)):
            raise ValueError("T17 source/branch/checkpoint contract changed")
        if self.initial_population != 128:
            raise ValueError("T17 initial population must remain 128")
        if tuple(float(value) for value in self.scales) != POSITIVE_SCALES:
            raise ValueError("T17 replication scale panel changed")
        if tuple(sorted(self.scales)) != self.scales or len(set(self.scales)) != len(self.scales):
            raise ValueError("T17 scales must be unique and ordered")


def _t14_parameters(p: ThoughtEventT17Parameters, *, scale: float) -> ThoughtEventT14Parameters:
    # T14 validation is intentionally not called because T17 is the authorized
    # independent-source boundary panel.  All non-scale contracts remain identical.
    return ThoughtEventT14Parameters(
        seeds=p.seeds,
        source_ticks=p.source_ticks,
        branch_ticks=p.branch_ticks,
        checkpoints=p.checkpoints,
        initial_population=p.initial_population,
        energy_per_cost_unit=float(scale),
    )


def _run_seed_record(
    merged_path: str,
    root_path: str,
    seed: int,
    parameters: ThoughtEventT17Parameters,
) -> dict[str, Any]:
    root = Path(root_path)
    base = load_config(Path(merged_path))
    seed_root = root / f"seed_{seed}"
    source_cfg = replace(base, run=replace(base.run, seed=int(seed)))
    source = Simulation(source_cfg, seed_root / "source", backend="cpu")
    base_parameters = _t14_parameters(parameters, scale=0.00003125)
    profile = _prime_source(source, base_parameters)
    source.step()
    checkpoint = source.save_full_checkpoint(seed_root / "shared_source.sechk")

    accounting = _run_arm(
        checkpoint,
        arm="accounting-only",
        output=seed_root / "scale_0" / "accounting-only",
        p=base_parameters,
    )
    scale_records: dict[str, Any] = {}
    for scale in parameters.scales:
        key = scale_key(scale)
        scaled = _t14_parameters(parameters, scale=float(scale))
        arms = {
            arm: _run_arm(
                checkpoint,
                arm=arm,
                output=seed_root / f"scale_{key}" / arm,
                p=scaled,
            )
            for arm in PHYSICAL_ARMS
        }
        scale_records[key] = {
            "energy_per_cost_unit": float(scale),
            "arms": arms,
        }

    record: dict[str, Any] = {
        "schema": T17_RECORD_SCHEMA,
        "project_version": __version__,
        "seed": int(seed),
        "shared_checkpoint": checkpoint.relative_to(root).as_posix(),
        "shared_checkpoint_sha256": _sha256_file(checkpoint),
        "shared_source_tick": int(source.tick),
        "shared_source_alive": int(np.count_nonzero(source.entities.alive)),
        "source_profile": profile,
        "accounting_only": accounting,
        "scale_records": scale_records,
    }
    record["record_sha256"] = _canonical_sha256(record)
    _write_json(seed_root / "seed_record.json", record)
    return record


def run_t17_study(
    turnover_config: str | Path,
    subject_vm_config: str | Path,
    *,
    output_dir: str | Path,
    parameters: ThoughtEventT17Parameters,
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    root = Path(output_dir).expanduser().resolve()
    _prepare_output(root, overwrite=overwrite)
    turnover_path = Path(turnover_config).expanduser().resolve()
    subject_vm_path = Path(subject_vm_config).expanduser().resolve()
    merged_path = _merge_turnover_subject_vm(turnover_path, subject_vm_path, root / "merged_source_config.json")

    with ProcessPoolExecutor(max_workers=len(parameters.seeds)) as executor:
        futures = {
            int(seed): executor.submit(
                _run_seed_record,
                str(merged_path),
                str(root),
                int(seed),
                parameters,
            )
            for seed in parameters.seeds
        }
        seed_records = [futures[int(seed)].result() for seed in parameters.seeds]

    report: dict[str, Any] = {
        "schema": T17_STUDY_SCHEMA,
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
        "parallelization": "independent-source-processes-v1",
        "source_internal_scale_order_preserved": True,
        "prior_t16_sources": [13701, 13702, 13703],
        "independent_sources": list(INDEPENDENT_SEEDS),
        "t16_qualified_scale": POSITIVE_SCALES[0],
        "t16_first_higher_failed_scale": POSITIVE_SCALES[1],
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
    report = run_t17_study(
        args.turnover_config,
        args.subject_vm_config,
        output_dir=args.output,
        parameters=ThoughtEventT17Parameters(seeds=_parse_seeds(args.seeds)),
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": report["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
