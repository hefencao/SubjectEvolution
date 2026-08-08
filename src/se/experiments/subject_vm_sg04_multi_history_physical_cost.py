"""SG-04 physical debit qualification for extra historical fact reads.

The study does not choose a multi-history aggregation placement.  It keeps the
already implemented equal-fact top-2 proposal fixed and isolates the physical
cost of reading references after the primary history.

Profiles:

* top1-cost-disabled: original source configuration and top-1 addressing;
* top1-cost-sham: cost-enabled configuration, top-1, therefore zero extra debit;
* top2-count-only: equal-fact top-2 with exact cost counting but settlement ablated;
* top2-physical: identical equal-fact top-2 proposal with ordinary energy debit.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
import shutil
from typing import Any

import numpy as np

from .. import __version__
from ..analysis.subject_vm_paired_evaluation import (
    _branch_manifest,
    _finalize_pending_transients_at_export,
    _set_branch_mode,
    _set_branch_runtime_overrides,
    build_plan,
)
from ..cfg import load_config
from ..checkpointing import config_sha256, read_checkpoint_bundle
from ..runtime.sim import Simulation
from ..subject_vm import (
    SUBJECT_VM_ASSOCIATION_FACT_COST_SCHEMA,
    SubjectVMAssociationFactReadPhysicalCostConfig,
)
from ..subject_vm.trace import ASSOCIATION_ALIGNMENT_IDENTITY
from .subject_vm_sg09_proposal_formation import (
    SG09Parameters,
    _capture_event,
    _load_json,
    _prepare_source_task,
    _target_records_for_branch,
    _validate_registry as _validate_sg09_registry,
)
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t14_turnover import _state_sha

SG04_COST_STUDY_SCHEMA = "se-subject-vm-sg04-multi-history-physical-cost-study-v1"
SG04_COST_BRANCH_SCHEMA = "se-subject-vm-sg04-multi-history-physical-cost-branch-v1"
SAFE_ENERGY_PER_COST_UNIT = 0.0000078125
EXTRA_REFERENCE_BASE_COST_UNITS = 1
EXTRA_REFERENCE_PER_COORDINATE_COST_UNITS = 1
OBJECTIVE_FACT_WIDTH = 21


@dataclass(frozen=True)
class SG04CostParameters:
    source_ticks: int = 2
    horizon_ticks: int = 11
    rollback_after_ticks: int = 3
    bootstrap_subjects: int = 16
    alignment_port: int = 30
    backend: str = "auto"
    max_workers: int = 4

    def validate(self) -> None:
        if (self.source_ticks, self.horizon_ticks, self.rollback_after_ticks) != (2, 11, 3):
            raise ValueError("SG-04 cost source/horizon/rollback contract changed")
        if (self.bootstrap_subjects, self.alignment_port) != (16, 30):
            raise ValueError("SG-04 cost bootstrap/alignment contract changed")
        if self.backend not in {"cpu", "auto"}:
            raise ValueError("SG-04 cost supports CPU or auto")
        if not 1 <= int(self.max_workers) <= 8:
            raise ValueError("SG-04 cost max_workers must be in [1, 8]")


def _validate_registry(registry: dict[str, Any]) -> None:
    if registry.get("schema") != "se-subject-vm-sg04-multi-history-physical-cost-registry-v1":
        raise ValueError("unsupported SG-04 physical-cost registry")
    unsigned = dict(registry)
    recorded = str(unsigned.pop("registry_sha256", ""))
    if not recorded or recorded != _canonical_sha256(unsigned):
        raise ValueError("SG-04 physical-cost registry checksum mismatch")
    expected_profiles = [
        ("top1-cost-disabled", 1, False, False),
        ("top1-cost-sham", 1, True, False),
        ("top2-count-only", 2, True, True),
        ("top2-physical", 2, True, False),
    ]
    actual = [
        (
            str(item["name"]),
            int(item["candidate_limit"]),
            bool(item["cost_config_enabled"]),
            bool(item["settlement_ablated"]),
        )
        for item in registry["profiles"]
    ]
    if actual != expected_profiles:
        raise ValueError("SG-04 physical-cost profile panel changed")
    cost = registry["cost_contract"]
    if (
        int(cost["extra_reference_base_cost_units"]) != EXTRA_REFERENCE_BASE_COST_UNITS
        or int(cost["extra_reference_per_coordinate_cost_units"])
        != EXTRA_REFERENCE_PER_COORDINATE_COST_UNITS
        or int(cost["objective_fact_width"]) != OBJECTIVE_FACT_WIDTH
        or float(cost["energy_per_cost_unit"]) != SAFE_ENERGY_PER_COST_UNIT
        or bool(cost["content_or_outcome_weighted"])
    ):
        raise ValueError("SG-04 physical-cost contract changed")


def _write_cost_enabled_config(source: Path, output: Path) -> Path:
    cfg = load_config(source)
    cost = SubjectVMAssociationFactReadPhysicalCostConfig(
        schema=SUBJECT_VM_ASSOCIATION_FACT_COST_SCHEMA,
        enabled=True,
        extra_reference_base_cost_units=EXTRA_REFERENCE_BASE_COST_UNITS,
        extra_reference_per_coordinate_cost_units=(
            EXTRA_REFERENCE_PER_COORDINATE_COST_UNITS
        ),
        energy_per_cost_unit=SAFE_ENERGY_PER_COST_UNIT,
    )
    derived = replace(
        cfg,
        subject_vm=replace(
            cfg.subject_vm,
            association=replace(
                cfg.subject_vm.association,
                fact_read_physical_cost=cost,
            ),
        ),
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(asdict(derived), ensure_ascii=False, indent=2) + "\n")
    return output


def _event_sequence_sha(records: list[dict[str, Any]]) -> str:
    payload = [
        (
            int(item["event_tick"]),
            int(item["event_id"]),
            int(item["entity_id"]),
            int(item["action_id"]),
            bool(item["success"]),
        )
        for item in sorted(records, key=lambda value: (value["event_tick"], value["event_id"]))
    ]
    return hashlib.sha256(
        json.dumps(payload, separators=(",", ":")).encode()
    ).hexdigest()


def _run_profile(
    *,
    source_record: dict[str, Any],
    output_root: str,
    panel: str,
    profile: dict[str, Any],
    sg09_registry: dict[str, Any],
    parameters: SG04CostParameters,
) -> dict[str, Any]:
    seed = int(source_record["seed"])
    profile_name = str(profile["name"])
    source = Path(source_record["source_checkpoint"])
    root = Path(output_root) / panel / f"seed_{seed}" / profile_name
    plan = build_plan(
        source,
        horizon_ticks=parameters.horizon_ticks,
        finalize_pending_transients_at_export=True,
        rollback_after_ticks_override=parameters.rollback_after_ticks,
        association_coordinate_alignment_mode_override=ASSOCIATION_ALIGNMENT_IDENTITY,
        association_coordinate_alignment_port_override=parameters.alignment_port,
        association_coordinate_alignment_origin_tick_override=int(source_record["source_tick"]),
    )
    _write_json(root / "plan.json", plan)
    sim = Simulation.from_checkpoint(
        source, root / "read_only_control", backend="cpu", until_tick=plan["final_tick"]
    )
    _set_branch_mode(
        sim,
        role="read-only-control",
        final_tick=int(plan["final_tick"]),
        rollback_after_ticks_override=parameters.rollback_after_ticks,
    )
    _set_branch_runtime_overrides(
        sim,
        association_tie_break_override="latest",
        association_candidate_limit_override=int(profile["candidate_limit"]),
        association_coordinate_alignment_mode_override=ASSOCIATION_ALIGNMENT_IDENTITY,
        association_coordinate_alignment_port_override=parameters.alignment_port,
        association_coordinate_alignment_origin_tick_override=int(source_record["source_tick"]),
    )
    sim.subject_vm_association_physical_cost_ablation_enabled = bool(
        profile["settlement_ablated"]
    )
    manifest = _branch_manifest(plan, "read-only-control")
    if config_sha256(sim.cfg) != manifest["config_sha256"]:
        raise ValueError("SG-04 physical-cost branch configuration identity mismatch")

    initial_alive = int(np.count_nonzero(sim.entities.alive))
    start_births = int(sim.total_births)
    start_deaths = int(sim.total_deaths)
    event_records: list[dict[str, Any]] = []
    seen: set[int] = set()
    target_ids = {
        int(item["target_event_id"])
        for item in _target_records_for_branch(sg09_registry, seed=seed, mode="aligned")
    }
    cost_steps: list[dict[str, Any]] = []
    cumulative_debit_by_row = np.zeros(sim.entities.alive.size, dtype=np.float64)
    while int(sim.tick) < int(plan["final_tick"]):
        stats = sim.step()
        cost_batch = sim.subject_vm.last_association_physical_cost_batch
        if cost_batch is not None:
            cumulative_debit_by_row[cost_batch.rows] += np.asarray(
                cost_batch.energy_cost, dtype=np.float64
            )
        cost_steps.append(
            {
                "tick": int(sim.tick) - 1,
                "extra_references": int(
                    stats.subject_vm_association_extra_fact_references
                ),
                "extra_coordinates": int(
                    stats.subject_vm_association_extra_fact_coordinates
                ),
                "cost_units": int(stats.subject_vm_association_physical_cost_units),
                "physical_energy": float(
                    stats.subject_vm_association_physical_energy
                ),
                "settlement_ablated": bool(
                    stats.subject_vm_association_physical_settlement_ablated
                ),
            }
        )
        trace = sim.subject_vm.trace_storage
        if trace is None:
            raise ValueError("SG-04 physical-cost branch lacks trace storage")
        for row, slot in np.argwhere(trace.event_valid).tolist():
            event_id = int(trace.event_id[row, slot])
            if event_id in seen:
                continue
            seen.add(event_id)
            event_records.append(_capture_event(sim, row=int(row), slot=int(slot)))

    finalization = _finalize_pending_transients_at_export(
        sim, final_tick=int(plan["final_tick"])
    )
    checkpoint = sim.save_full_checkpoint(root / "read_only_control" / "final.sechk")
    metadata, _ = read_checkpoint_bundle(checkpoint)
    targets = [item for item in event_records if int(item["event_id"]) in target_ids]
    if len(targets) != 5:
        raise ValueError("SG-04 physical-cost branch did not reproduce five target events")
    record: dict[str, Any] = {
        "schema": SG04_COST_BRANCH_SCHEMA,
        "project_version": __version__,
        "seed": seed,
        "panel": panel,
        "profile": profile_name,
        "candidate_limit": int(profile["candidate_limit"]),
        "cost_config_enabled": bool(profile["cost_config_enabled"]),
        "settlement_ablated": bool(profile["settlement_ablated"]),
        "source_checkpoint_state_sha256": source_record["source_checkpoint_state_sha256"],
        "initial_alive": initial_alive,
        "final_alive": int(np.count_nonzero(sim.entities.alive)),
        "births": int(sim.total_births) - start_births,
        "deaths": int(sim.total_deaths) - start_deaths,
        "final_total_energy": float(
            np.sum(sim.entities.energy[sim.entities.alive], dtype=np.float64)
        ),
        "final_minimum_energy": float(
            np.min(sim.entities.energy[sim.entities.alive], initial=np.float32(np.inf))
        ),
        "final_energy_by_entity": [
            {
                "entity_id": int(sim.entities.entity_id[row]),
                "energy": float(sim.entities.energy[row]),
                "expected_cumulative_debit": float(cumulative_debit_by_row[row]),
            }
            for row in np.flatnonzero(sim.entities.alive).tolist()
        ],
        "physical_state_sha256": _state_sha(sim),
        "event_sequence_sha256": _event_sequence_sha(event_records),
        "event_records": sorted(
            event_records, key=lambda item: (item["event_tick"], item["event_id"])
        ),
        "target_event_records": sorted(
            targets, key=lambda item: (item["event_tick"], item["event_id"])
        ),
        "cost_steps": cost_steps,
        "total_extra_references": int(sum(item["extra_references"] for item in cost_steps)),
        "total_extra_coordinates": int(sum(item["extra_coordinates"] for item in cost_steps)),
        "total_cost_units": int(sum(item["cost_units"] for item in cost_steps)),
        "total_physical_energy": float(sum(item["physical_energy"] for item in cost_steps)),
        "final_checkpoint": str(checkpoint.resolve()),
        "final_checkpoint_file_sha256": _sha256_file(checkpoint),
        "final_checkpoint_state_sha256": str(metadata["state_sha256"]),
        "transient_finalization": finalization,
        "runtime_graph_write": False,
        "retention_write": False,
    }
    record["record_sha256"] = _canonical_sha256(record)
    _write_json(root / "branch_record.json", record)
    return record


def _source_physical_state_sha(source_record: dict[str, Any], output: Path) -> str:
    sim = Simulation.from_checkpoint(
        Path(source_record["source_checkpoint"]),
        output,
        backend="cpu",
        until_tick=int(source_record["source_tick"]),
    )
    return _state_sha(sim)


def run_sg04_multi_history_physical_cost_study(
    *,
    registry_path: str | Path,
    output_dir: str | Path,
    parameters: SG04CostParameters = SG04CostParameters(),
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    registry_file = Path(registry_path).expanduser().resolve()
    registry = _load_json(registry_file)
    _validate_registry(registry)
    sg09_registry_file = Path(registry["source_registry"]).resolve()
    sg09_registry = _load_json(sg09_registry_file)
    _validate_sg09_registry(sg09_registry)

    root = Path(output_dir).expanduser().resolve()
    if root.exists():
        if not overwrite:
            raise FileExistsError(root)
        shutil.rmtree(root)
    root.mkdir(parents=True)

    original_config = Path(sg09_registry["source_generation"]["config"]).resolve()
    enabled_config = _write_cost_enabled_config(
        original_config, root / "cost_enabled_source_config.json"
    )
    seeds = tuple(int(value) for value in sg09_registry["source_seeds"])
    sg09_parameters = SG09Parameters(
        source_ticks=parameters.source_ticks,
        horizon_ticks=parameters.horizon_ticks,
        bootstrap_subjects=parameters.bootstrap_subjects,
        alignment_port=parameters.alignment_port,
        backend=parameters.backend,
        max_workers=parameters.max_workers,
    )
    source_tasks = [
        (seed, False, original_config) for seed in seeds
    ] + [
        (seed, True, enabled_config) for seed in seeds
    ]
    sources: dict[tuple[int, bool], dict[str, Any]] = {}
    with ProcessPoolExecutor(max_workers=parameters.max_workers) as pool:
        futures = {
            (seed, enabled): pool.submit(
                _prepare_source_task,
                config_path=str(config),
                seed=seed,
                output_root=str(root / ("enabled_sources" if enabled else "disabled_sources")),
                parameters=sg09_parameters,
            )
            for seed, enabled, config in source_tasks
        }
        for key, future in futures.items():
            sources[key] = future.result()

    panel_by_seed = {
        int(item["seed"]): str(item["panel"])
        for item in sg09_registry["target_mode_events"]
        if str(item["mode"]) == "aligned"
    }
    tasks = []
    for seed in seeds:
        for profile in registry["profiles"]:
            source = sources[(seed, bool(profile["cost_config_enabled"]))]
            tasks.append((seed, profile, source))
    branches: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=parameters.max_workers) as pool:
        futures = [
            pool.submit(
                _run_profile,
                source_record=source,
                output_root=str(root),
                panel=panel_by_seed[seed],
                profile=profile,
                sg09_registry=sg09_registry,
                parameters=parameters,
            )
            for seed, profile, source in tasks
        ]
        for future in futures:
            branches.append(future.result())

    source_pairs = []
    for seed in seeds:
        disabled_sha = _source_physical_state_sha(
            sources[(seed, False)], root / "source_state_checks" / f"seed_{seed}" / "disabled"
        )
        enabled_sha = _source_physical_state_sha(
            sources[(seed, True)], root / "source_state_checks" / f"seed_{seed}" / "enabled"
        )
        source_pairs.append(
            {
                "seed": seed,
                "disabled": sources[(seed, False)],
                "enabled": sources[(seed, True)],
                "disabled_physical_state_sha256": disabled_sha,
                "enabled_physical_state_sha256": enabled_sha,
                "physical_state_exact": disabled_sha == enabled_sha,
                "checkpoint_state_sha_includes_config_identity": True,
            }
        )
    payload: dict[str, Any] = {
        "schema": SG04_COST_STUDY_SCHEMA,
        "project_version": __version__,
        "parameters": asdict(parameters),
        "registry": str(registry_file),
        "registry_file_sha256": _sha256_file(registry_file),
        "registry_sha256": registry["registry_sha256"],
        "source_registry": str(sg09_registry_file),
        "source_registry_sha256": sg09_registry["registry_sha256"],
        "original_source_config": str(original_config),
        "original_source_config_file_sha256": _sha256_file(original_config),
        "cost_enabled_source_config": str(enabled_config),
        "cost_enabled_source_config_file_sha256": _sha256_file(enabled_config),
        "source_pairs": source_pairs,
        "branches": sorted(branches, key=lambda item: (item["seed"], item["profile"])),
        "source_count": len(seeds),
        "profile_count": len(registry["profiles"]),
        "branch_count": len(branches),
        "read_only_control_only": True,
        "runtime_default_candidate_limit_changed": False,
        "aggregation_placement_selected": False,
        "similarity_or_content_used_for_cost": False,
        "runtime_graph_write": False,
        "retention_write": False,
        "value_or_fitness_claim_authorized": False,
    }
    payload["study_sha256"] = _canonical_sha256(payload)
    _write_json(root / "study_report.json", payload)
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(
        description="运行 SG-04 multi-history Objective-Fact 物理读取成本资格审计。"
    )
    parser.add_argument("--registry", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_sg04_multi_history_physical_cost_study(
        registry_path=args.registry,
        output_dir=args.output,
        parameters=SG04CostParameters(max_workers=int(args.max_workers)),
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": report["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
