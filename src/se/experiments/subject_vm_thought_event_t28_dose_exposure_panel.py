"""T28 bounded REPRODUCE-row dose/exposure qualification panel.

The study preserves the six frozen T27 sources, target lineages, donor
strategy directions, equal-L2 orthogonal controls and 120-tick intervention
window.  Five discrete L2 doses are preregistered inside the global exact
strategy-gene feasibility bound.  No dose is added or adapted after observing
categorical crossings.

No-intervention and sham-zero-dose are shared once per source.  Each dose then
runs a donor-direction and an equal-L2 orthogonal branch from the same source
checkpoint.  Qualification prioritizes same-state categorical action crossing;
world-trajectory divergence is evaluated only as the downstream bridge.  The
panel does not modify genotype, inheritance, Subject VM, reward/value or action
semantics and does not authorize natural-selection, fitness or cognitive-intent
claims.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
from typing import Any

from .. import __version__
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output
from .subject_vm_thought_event_t14_turnover import _merge_turnover_subject_vm
from .subject_vm_thought_event_t19_lineage_frequency import SAFE_SCALE, ThoughtEventT19Parameters, _prepare_source
from .subject_vm_thought_event_t23_exposure_normalized_hazards import T21_PANEL, T22_PANEL, T23_SEEDS
from .subject_vm_thought_event_t27_bounded_strategy_world_bridge import _run_arm

T28_STUDY_SCHEMA = "se-subject-vm-thought-event-t28-dose-exposure-panel-study-v1"
T28_RECORD_SCHEMA = "se-subject-vm-thought-event-t28-dose-exposure-panel-seed-record-v1"
T28_TARGET_SCHEMA = "se-subject-vm-thought-event-t28-dose-exposure-targets-v1"

DOSE_PANEL = (0.08, 0.16, 0.24, 0.32, 0.40)
GLOBAL_FEASIBLE_L2_LOWER_BOUND = 0.43695935280443726
OBSERVATION_TICKS = tuple(range(10, 121, 10))
HEALTH_CHECKPOINTS = (120,)
INTERVENTION_TICKS = 120
BASELINE_ARMS = ("no-intervention", "sham-zero-dose")
DOSE_ARMS = ("bounded-donor-direction", "equal-dose-orthogonal-control")


@dataclass(frozen=True)
class ThoughtEventT28Parameters:
    seeds: tuple[int, ...] = T23_SEEDS
    source_ticks: int = 1
    branch_ticks: int = 120
    intervention_ticks: int = INTERVENTION_TICKS
    observation_ticks: tuple[int, ...] = OBSERVATION_TICKS
    health_checkpoints: tuple[int, ...] = HEALTH_CHECKPOINTS
    initial_population: int = 128
    energy_per_cost_unit: float = SAFE_SCALE
    dose_panel: tuple[float, ...] = DOSE_PANEL

    def validate(self) -> None:
        if self.seeds != T23_SEEDS:
            raise ValueError("T28 must preserve all six frozen T27 source seeds")
        if (self.source_ticks, self.branch_ticks, self.intervention_ticks) != (1, 120, 120):
            raise ValueError("T28 source/intervention horizon changed")
        if self.observation_ticks != OBSERVATION_TICKS:
            raise ValueError("T28 observation schedule changed")
        if self.health_checkpoints != HEALTH_CHECKPOINTS:
            raise ValueError("T28 health checkpoint schedule changed")
        if self.initial_population != 128:
            raise ValueError("T28 initial population must remain 128")
        if float(self.energy_per_cost_unit) != SAFE_SCALE:
            raise ValueError("T28 must preserve the replicated safe physical scale")
        if self.dose_panel != DOSE_PANEL:
            raise ValueError("T28 preregistered dose panel changed")
        if max(self.dose_panel) >= GLOBAL_FEASIBLE_L2_LOWER_BOUND:
            raise ValueError("T28 dose panel exceeds the frozen global feasibility bound")
        if tuple(sorted(set(self.dose_panel))) != self.dose_panel:
            raise ValueError("T28 dose panel must be unique and increasing")


@dataclass(frozen=True)
class _DoseRunParameters:
    seeds: tuple[int, ...]
    source_ticks: int
    branch_ticks: int
    intervention_ticks: int
    observation_ticks: tuple[int, ...]
    health_checkpoints: tuple[int, ...]
    initial_population: int
    energy_per_cost_unit: float
    dose_l2_upper_bound: float


def _run_parameters(p: ThoughtEventT28Parameters, dose: float) -> _DoseRunParameters:
    return _DoseRunParameters(
        seeds=p.seeds,
        source_ticks=p.source_ticks,
        branch_ticks=p.branch_ticks,
        intervention_ticks=p.intervention_ticks,
        observation_ticks=p.observation_ticks,
        health_checkpoints=p.health_checkpoints,
        initial_population=p.initial_population,
        energy_per_cost_unit=p.energy_per_cost_unit,
        dose_l2_upper_bound=float(dose),
    )


def _t19_parameters(p: ThoughtEventT28Parameters) -> ThoughtEventT19Parameters:
    return ThoughtEventT19Parameters(
        seeds=p.seeds,
        source_ticks=p.source_ticks,
        branch_ticks=480,
        checkpoints=(120, 240, 360, 480),
        initial_population=p.initial_population,
        energy_per_cost_unit=p.energy_per_cost_unit,
    )


def _load_registry(path: str | Path) -> dict[str, Any]:
    source = Path(path).expanduser().resolve()
    value = json.loads(source.read_text(encoding="utf-8"))
    if value.get("schema") != T28_TARGET_SCHEMA:
        raise ValueError("unsupported T28 target registry schema")
    unsigned = dict(value)
    expected = unsigned.pop("registry_sha256")
    actual = hashlib.sha256(
        json.dumps(unsigned, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    if expected != actual:
        raise ValueError("T28 target registry checksum mismatch")
    if tuple(float(v) for v in value["dose_panel_l2"]) != DOSE_PANEL:
        raise ValueError("T28 target registry dose panel mismatch")
    if value["target_selection_uses_t28_outcomes"]:
        raise ValueError("T28 target selection may not use T28 outcomes")
    return value


def _target_by_seed(registry: dict[str, Any]) -> dict[int, dict[str, Any]]:
    result = {int(item["seed"]): dict(item) for item in registry["targets"]}
    if tuple(sorted(result)) != T23_SEEDS:
        raise ValueError("T28 target registry source panel mismatch")
    return result


def _dose_label(dose: float) -> str:
    return f"{float(dose):.2f}".replace(".", "p")


def _run_task(
    source: dict[str, Any],
    root_path: str,
    p: ThoughtEventT28Parameters,
    target: dict[str, Any],
    arm: str,
    dose: float,
    output_key: str,
) -> dict[str, Any]:
    root = Path(root_path)
    seed = int(source["seed"])
    result = _run_arm(
        Path(source["checkpoint"]),
        arm=arm,
        output=root / f"seed_{seed}" / output_key,
        p=_run_parameters(p, dose),
        target=target,
    )
    result["requested_dose_l2"] = float(dose)
    return result


def _write_seed_record(
    source: dict[str, Any],
    root_path: str,
    target: dict[str, Any],
    baseline: dict[str, dict[str, Any]],
    doses: dict[float, dict[str, dict[str, Any]]],
) -> dict[str, Any]:
    root = Path(root_path)
    seed = int(source["seed"])
    record: dict[str, Any] = {
        "schema": T28_RECORD_SCHEMA,
        "project_version": __version__,
        "seed": seed,
        "source_panel": "t21-reference" if seed in T21_PANEL else "t22-independent",
        "shared_checkpoint": source["checkpoint_relative"],
        "shared_checkpoint_sha256": source["checkpoint_sha256"],
        "shared_source_tick": source["shared_source_tick"],
        "shared_source_alive": source["shared_source_alive"],
        "source_profile": source["source_profile"],
        "target": target,
        "baseline_arms": baseline,
        "dose_records": [
            {
                "requested_dose_l2": float(dose),
                "arms": doses[float(dose)],
            }
            for dose in DOSE_PANEL
        ],
    }
    record["record_sha256"] = _canonical_sha256(record)
    _write_json(root / f"seed_{seed}" / "seed_record.json", record)
    return record


def run_t28_study(
    turnover_config: str | Path,
    subject_vm_config: str | Path,
    target_registry: str | Path,
    *,
    output_dir: str | Path,
    parameters: ThoughtEventT28Parameters = ThoughtEventT28Parameters(),
    max_workers: int = 6,
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    if not 1 <= int(max_workers) <= 6:
        raise ValueError("T28 max_workers must be in [1, 6]")
    registry = _load_registry(target_registry)
    targets = _target_by_seed(registry)
    root = Path(output_dir).expanduser().resolve()
    _prepare_output(root, overwrite=overwrite)
    turnover_path = Path(turnover_config).expanduser().resolve()
    subject_vm_path = Path(subject_vm_config).expanduser().resolve()
    target_path = Path(target_registry).expanduser().resolve()
    merged_path = _merge_turnover_subject_vm(
        turnover_path,
        subject_vm_path,
        root / "merged_source_config.json",
    )
    t19p = _t19_parameters(parameters)
    with ProcessPoolExecutor(max_workers=min(int(max_workers), len(parameters.seeds))) as executor:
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

    baseline_results: dict[int, dict[str, dict[str, Any]]] = {
        int(seed): {} for seed in parameters.seeds
    }
    baseline_tasks = [
        (int(seed), arm)
        for seed in parameters.seeds
        for arm in BASELINE_ARMS
    ]
    with ProcessPoolExecutor(max_workers=int(max_workers)) as executor:
        futures = {
            (seed, arm): executor.submit(
                _run_task,
                sources[seed],
                str(root),
                parameters,
                targets[seed],
                arm,
                DOSE_PANEL[0],
                f"baseline/{arm}",
            )
            for seed, arm in baseline_tasks
        }
        for (seed, arm), future in futures.items():
            baseline_results[seed][arm] = future.result()

    dose_results: dict[int, dict[float, dict[str, dict[str, Any]]]] = {
        int(seed): {float(dose): {} for dose in DOSE_PANEL}
        for seed in parameters.seeds
    }
    dose_tasks = [
        (int(seed), float(dose), arm)
        for dose in DOSE_PANEL
        for seed in parameters.seeds
        for arm in DOSE_ARMS
    ]
    with ProcessPoolExecutor(max_workers=int(max_workers)) as executor:
        futures = {
            (seed, dose, arm): executor.submit(
                _run_task,
                sources[seed],
                str(root),
                parameters,
                targets[seed],
                arm,
                dose,
                f"dose_{_dose_label(dose)}/{arm}",
            )
            for seed, dose, arm in dose_tasks
        }
        for (seed, dose, arm), future in futures.items():
            dose_results[seed][dose][arm] = future.result()

    seed_records = [
        _write_seed_record(
            sources[int(seed)],
            str(root),
            targets[int(seed)],
            baseline_results[int(seed)],
            dose_results[int(seed)],
        )
        for seed in parameters.seeds
    ]
    report: dict[str, Any] = {
        "schema": T28_STUDY_SCHEMA,
        "project_version": __version__,
        "turnover_config": turnover_path.name,
        "turnover_config_sha256": _sha256_file(turnover_path),
        "subject_vm_config": subject_vm_path.name,
        "subject_vm_config_sha256": _sha256_file(subject_vm_path),
        "merged_config_sha256": _sha256_file(merged_path),
        "target_registry": target_path.name,
        "target_registry_sha256": _sha256_file(target_path),
        "target_registry_identity_sha256": registry["registry_sha256"],
        "parameters": asdict(parameters),
        "source_panels": {
            "t21-reference": list(T21_PANEL),
            "t22-independent": list(T22_PANEL),
        },
        "baseline_arms": list(BASELINE_ARMS),
        "dose_arms": list(DOSE_ARMS),
        "dose_panel_l2": list(DOSE_PANEL),
        "global_feasible_l2_lower_bound": GLOBAL_FEASIBLE_L2_LOWER_BOUND,
        "strategy_component": "reproduce-action-row",
        "target_selection_uses_t28_outcomes": False,
        "dose_selection_uses_t28_outcomes": False,
        "transient_policy_time_only": True,
        "genotype_writeback": False,
        "offspring_inheritance": False,
        "shared_source_checkpoint_per_seed": True,
        "physical_recall_cost_scale": SAFE_SCALE,
        "qualification_thresholds": {
            "required_control_exact_seed_count": 6,
            "required_reachable_seed_count": 6,
            "required_same_state_action_change_seed_count": 4,
            "required_world_trajectory_divergence_seed_count": 4,
            "required_donor_direction_probability_dominance_seed_count": 4,
            "required_donor_direction_action_dominance_seed_count": 4,
        },
        "long_horizon_demographic_claim_authorized": False,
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
    parser.add_argument("--target-registry", required=True)
    parser.add_argument("--seeds", default=",".join(str(value) for value in T23_SEEDS))
    parser.add_argument("--output", required=True)
    parser.add_argument("--max-workers", type=int, default=6)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_t28_study(
        args.turnover_config,
        args.subject_vm_config,
        args.target_registry,
        output_dir=args.output,
        parameters=ThoughtEventT28Parameters(seeds=_parse_seeds(args.seeds)),
        max_workers=args.max_workers,
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": report["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
