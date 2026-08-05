from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..runtime.sim import Simulation
from .subject_vm_exact_state_intervention import (
    ExactStateInterventionObserver,
    InterventionSelection,
    write_intervention_payloads,
)
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t4_delayed_utility import _prepare_output
from .subject_vm_thought_event_t14_turnover import (
    ThoughtEventT14Parameters,
    _apply_arm,
    _merge_turnover_subject_vm,
    _state_sha,
)
from .subject_vm_thought_event_t19_lineage_frequency import (
    SAFE_SCALE,
    _install_equal_total_cost,
    _prepare_source,
)
from .subject_vm_thought_event_t20_temporal_stability import HEALTH_CHECKPOINTS
from .subject_vm_thought_event_t23_exposure_normalized_hazards import (
    T21_PANEL,
    T22_PANEL,
    T23_SEEDS,
    ThoughtEventT23Parameters,
    _t19_parameters,
)

T26_STUDY_SCHEMA = "se-subject-vm-thought-event-t26-exclusive-state-intervention-study-v1"
T26_RECORD_SCHEMA = "se-subject-vm-thought-event-t26-exclusive-state-intervention-seed-record-v1"
TARGET_SCHEMA = "se-subject-vm-thought-event-t26-exclusive-state-targets-v2"
REPLAY_ARMS = (
    "physical-heterogeneous",
    "physical-equalized-total-cost-control",
)


@dataclass(frozen=True)
class ThoughtEventT26Parameters:
    seeds: tuple[int, ...] = T23_SEEDS
    source_ticks: int = 1
    maximum_replay_ticks: int = 480
    health_checkpoints: tuple[int, ...] = HEALTH_CHECKPOINTS
    initial_population: int = 128
    energy_per_cost_unit: float = SAFE_SCALE
    pair_count_per_seed_group: int = 8
    max_workers: int = 6

    def validate(self) -> None:
        if self.seeds != T23_SEEDS:
            raise ValueError("T26 source panel changed")
        if self.source_ticks != 1 or self.maximum_replay_ticks != 480:
            raise ValueError("T26 replay horizon changed")
        if self.health_checkpoints != HEALTH_CHECKPOINTS:
            raise ValueError("T26 inherited health checkpoints changed")
        if self.initial_population != 128:
            raise ValueError("T26 initial population changed")
        if float(self.energy_per_cost_unit) != SAFE_SCALE:
            raise ValueError("T26 safe scale changed")
        if self.pair_count_per_seed_group != 8:
            raise ValueError("T26 target count changed")
        if not (1 <= self.max_workers <= 6):
            raise ValueError("T26 worker cap must remain within 1..6")


def _t14(p: ThoughtEventT26Parameters) -> ThoughtEventT14Parameters:
    return ThoughtEventT14Parameters(
        seeds=p.seeds,
        source_ticks=p.source_ticks,
        branch_ticks=p.maximum_replay_ticks,
        checkpoints=p.health_checkpoints,
        initial_population=p.initial_population,
        energy_per_cost_unit=p.energy_per_cost_unit,
    )


def _t23(p: ThoughtEventT26Parameters) -> ThoughtEventT23Parameters:
    return ThoughtEventT23Parameters(
        seeds=p.seeds,
        source_ticks=p.source_ticks,
        branch_ticks=p.maximum_replay_ticks,
        health_checkpoints=p.health_checkpoints,
        initial_population=p.initial_population,
        energy_per_cost_unit=p.energy_per_cost_unit,
    )


def load_target_registry(path: str | Path) -> dict[str, Any]:
    source = Path(path).expanduser().resolve()
    value = json.loads(source.read_text(encoding="utf-8"))
    if value.get("schema") != TARGET_SCHEMA:
        raise ValueError("unsupported T26 target registry schema")
    unsigned = dict(value)
    expected = unsigned.pop("registry_sha256")
    payload = json.dumps(
        unsigned,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    if hashlib.sha256(payload).hexdigest() != expected:
        raise ValueError("T26 target registry checksum mismatch")
    if value["source_project_version"] != "0.188.0":
        raise ValueError("T26 targets must be frozen from T25/v0.188")
    if value["target_selection_uses_intervention_outcomes"]:
        raise ValueError("T26 target selection may not use intervention outcomes")
    if value["exact_matching_relaxed"]:
        raise ValueError("T26 target registry may not relax exact matching")
    return value


def _selections_for_arm(
    registry: dict[str, Any],
    *,
    seed: int,
    arm: str,
) -> list[InterventionSelection]:
    selections: list[InterventionSelection] = []
    for group in registry["groups"]:
        if int(group["seed"]) != int(seed):
            continue
        label = str(group["group"])
        if arm == "physical-heterogeneous":
            selections.append(InterventionSelection(
                family_id=f"{seed}:{label}:physical-anchor",
                phenotype=str(group["anchor_phenotype"]),
                lineage_id=int(group["anchor_lineage_id"]),
                allowed_state_sha256=frozenset(
                    str(value)
                    for value in group["physical_anchor_allowed_state_sha256"]
                ),
                target_count=int(registry["pair_count_per_seed_group"]),
            ))
        elif arm == "physical-equalized-total-cost-control":
            selections.append(InterventionSelection(
                family_id=f"{seed}:{label}:equalized-anchor",
                phenotype=str(group["anchor_phenotype"]),
                lineage_id=int(group["anchor_lineage_id"]),
                allowed_state_sha256=frozenset(
                    str(value)
                    for value in group["equalized_anchor_allowed_state_sha256"]
                ),
                target_count=int(registry["pair_count_per_seed_group"]),
            ))
            selections.append(InterventionSelection(
                family_id=f"{seed}:{label}:equalized-strategy-donor",
                phenotype=str(group["strategy_donor_phenotype"]),
                lineage_id=int(group["strategy_donor_lineage_id"]),
                allowed_state_sha256=frozenset(
                    str(value)
                    for value in group[
                        "equalized_strategy_donor_allowed_state_sha256"
                    ]
                ),
                target_count=1,
            ))
        else:
            raise ValueError(f"unsupported T26 replay arm: {arm}")
    return selections


def _snapshot(sim: Simulation, profile: dict[str, Any]) -> dict[int, tuple[str, int, int]]:
    mapping = profile["founder_lineage_to_phenotype"]
    return {
        int(sim.entities.entity_id[row]): (
            str(mapping[str(int(sim.entities.lineage_id[row]))]),
            int(sim.entities.lineage_id[row]),
            int(sim.entities.generation[row]),
        )
        for row in np.flatnonzero(sim.entities.alive).astype(np.int32).tolist()
    }


def _run_capture_branch(
    checkpoint: Path,
    *,
    arm: str,
    output: Path,
    study_root: Path,
    p: ThoughtEventT26Parameters,
    source_profile: dict[str, Any],
    registry: dict[str, Any],
    frozen_cost_schedule: dict[int, int] | None = None,
) -> dict[str, Any]:
    sim = Simulation.from_checkpoint(
        checkpoint,
        output,
        backend="cpu",
        until_tick=p.source_ticks + p.maximum_replay_ticks,
    )
    equalized_audit: dict[str, Any] | None = None
    if arm == "physical-heterogeneous":
        _apply_arm(sim, "physical-identity", _t14(p))
    elif arm == "physical-equalized-total-cost-control":
        if frozen_cost_schedule is None:
            raise ValueError("T26 equalized replay requires frozen T25 cost schedule")
        _apply_arm(sim, "physical-identity", _t14(p))
        equalized_audit = _install_equal_total_cost(
            sim,
            reference_units_by_tick=frozen_cost_schedule,
            energy_per_cost_unit=p.energy_per_cost_unit,
        )
    else:
        raise ValueError(f"unsupported T26 arm: {arm}")

    seed = int(sim.cfg.run.seed)
    observer = ExactStateInterventionObserver(
        source_profile=source_profile,
        selections=_selections_for_arm(registry, seed=seed, arm=arm),
    )
    initial_tick = int(sim.tick)
    physical_units = 0
    physical_energy = 0.0
    cost_units_by_tick: dict[int, int] = {}
    while sim.tick < p.source_ticks + p.maximum_replay_ticks:
        pre = observer.before_step(sim, before=_snapshot(sim, source_profile))
        tick = int(sim.tick)
        stats = sim.step()
        observer.after_step(sim, pre)
        units = int(stats.subject_vm_recall_physical_cost_units)
        energy = float(stats.subject_vm_recall_physical_energy)
        cost_units_by_tick[tick] = units
        physical_units += units
        physical_energy += energy
        if observer.all_targets_reached:
            break

    observed = observer.finalize()
    payloads = observed.pop("intervention_payloads")
    sidecar = output / "exclusive_state_intervention_payloads.json.gz"
    meta = write_intervention_payloads(sidecar, payloads)
    meta["relative_path"] = sidecar.relative_to(study_root).as_posix()
    observed["intervention_payload_sidecar"] = meta
    result: dict[str, Any] = {
        "arm": arm,
        "initial_tick": initial_tick,
        "final_tick": int(sim.tick),
        "executed_replay_ticks": int(sim.tick - initial_tick),
        "maximum_replay_ticks": int(p.maximum_replay_ticks),
        "stopped_when_all_targets_reached": bool(observer.all_targets_reached),
        "final_alive": int(np.count_nonzero(sim.entities.alive)),
        "physical_cost_units_total": int(physical_units),
        "physical_energy_total": float(physical_energy),
        "physical_cost_units_by_tick": {
            str(key): int(value) for key, value in cost_units_by_tick.items()
        },
        "state_sha256_at_capture_stop": _state_sha(sim),
        "action_counts_at_capture_stop": sim.action_counts.astype(int).tolist(),
        "targeted_exact_state_observer": observed,
    }
    if equalized_audit is not None:
        result["equalized_cost_audit"] = dict(equalized_audit)
    return result


def _capture_task(
    source: dict[str, Any],
    root_path: str,
    p: ThoughtEventT26Parameters,
    registry: dict[str, Any],
    arm: str,
) -> dict[str, Any]:
    root = Path(root_path)
    seed = int(source["seed"])
    schedule = None
    if arm == "physical-equalized-total-cost-control":
        schedule = {
            int(key): int(value)
            for key, value in registry["frozen_t25_full_horizon_control_contract"]
            [str(seed)]["physical_cost_units_by_tick"].items()
        }
    output = root / f"seed_{seed}" / arm
    result = _run_capture_branch(
        Path(source["checkpoint"]),
        arm=arm,
        output=output,
        study_root=root,
        p=p,
        source_profile=source["source_profile"],
        registry=registry,
        frozen_cost_schedule=schedule,
    )
    result["arm_record_sha256"] = _canonical_sha256(result)
    _write_json(output / "arm_record.json", result)
    return result


def _write_seed(
    source: dict[str, Any],
    root: Path,
    replay_arms: dict[str, dict[str, Any]],
    frozen_control: dict[str, Any],
) -> dict[str, Any]:
    seed = int(source["seed"])
    record: dict[str, Any] = {
        "schema": T26_RECORD_SCHEMA,
        "project_version": __version__,
        "seed": seed,
        "source_panel": "t21-reference" if seed in T21_PANEL else "t22-independent",
        "replay_shared_checkpoint": source["checkpoint_relative"],
        "replay_shared_checkpoint_sha256": source["checkpoint_sha256"],
        "shared_source_tick": source["shared_source_tick"],
        "shared_source_alive": source["shared_source_alive"],
        "source_profile": source["source_profile"],
        "frozen_t25_full_horizon_control_contract": frozen_control,
        "replay_arms": replay_arms,
    }
    record["record_sha256"] = _canonical_sha256(record)
    _write_json(root / f"seed_{seed}" / "seed_record.json", record)
    return record


def run_t26_study(
    turnover_config: str | Path,
    subject_vm_config: str | Path,
    target_registry: str | Path,
    *,
    output_dir: str | Path,
    parameters: ThoughtEventT26Parameters = ThoughtEventT26Parameters(),
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    registry = load_target_registry(target_registry)
    if int(registry["pair_count_per_seed_group"]) != parameters.pair_count_per_seed_group:
        raise ValueError("T26 registry pair count mismatch")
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
    if _sha256_file(turnover_path) != registry["source_turnover_config_sha256"]:
        raise ValueError("T26 turnover config differs from T25")
    if _sha256_file(subject_vm_path) != registry["source_subject_vm_config_sha256"]:
        raise ValueError("T26 Subject VM config differs from T25")
    if _sha256_file(merged_path) != registry["source_merged_config_sha256"]:
        raise ValueError("T26 merged config differs from T25")

    t19p = _t19_parameters(_t23(parameters), parameters.seeds)
    with ProcessPoolExecutor(max_workers=parameters.max_workers) as executor:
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
        sources = {
            int(seed): futures[int(seed)].result() for seed in parameters.seeds
        }

    replay: dict[int, dict[str, dict[str, Any]]] = {
        int(seed): {} for seed in parameters.seeds
    }
    with ProcessPoolExecutor(max_workers=parameters.max_workers) as executor:
        futures = {
            (int(seed), arm): executor.submit(
                _capture_task,
                sources[int(seed)],
                str(root),
                parameters,
                registry,
                arm,
            )
            for seed in parameters.seeds
            for arm in REPLAY_ARMS
        }
        for (seed, arm), future in futures.items():
            replay[seed][arm] = future.result()

    seed_records = [
        _write_seed(
            sources[int(seed)],
            root,
            replay[int(seed)],
            registry["frozen_t25_full_horizon_control_contract"][str(int(seed))],
        )
        for seed in parameters.seeds
    ]
    report: dict[str, Any] = {
        "schema": T26_STUDY_SCHEMA,
        "project_version": __version__,
        "turnover_config": turnover_path.name,
        "turnover_config_sha256": _sha256_file(turnover_path),
        "subject_vm_config": subject_vm_path.name,
        "subject_vm_config_sha256": _sha256_file(subject_vm_path),
        "merged_config_sha256": _sha256_file(merged_path),
        "target_registry": target_path.name,
        "target_registry_sha256": registry["registry_sha256"],
        "target_registry_source_study_sha256": registry["source_study_sha256"],
        "target_registry_source_assessment_sha256": registry[
            "source_assessment_sha256"
        ],
        "parameters": asdict(parameters),
        "source_panels": {
            "t21-reference": list(T21_PANEL),
            "t22-independent": list(T22_PANEL),
        },
        "replay_arms": list(REPLAY_ARMS),
        "full_horizon_five_arm_controls_reused_from_t25": True,
        "intervention_mode": "read-only exact policy-function component replacement",
        "world_state_or_action_changed_by_intervention": False,
        "exact_matching_relaxed": False,
        "nearest_neighbor_or_imputation_used": False,
        "target_selection_uses_intervention_outcomes": False,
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
    parser.add_argument(
        "--seeds",
        default=",".join(str(value) for value in T23_SEEDS),
    )
    parser.add_argument("--max-workers", type=int, default=6)
    parser.add_argument("--output", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_t26_study(
        args.turnover_config,
        args.subject_vm_config,
        args.target_registry,
        output_dir=args.output,
        parameters=ThoughtEventT26Parameters(
            seeds=_parse_seeds(args.seeds),
            max_workers=args.max_workers,
        ),
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": report["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
