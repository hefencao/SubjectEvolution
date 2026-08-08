"""SG-04 read-only sensitivity audit for fixed-bootstrap addressing.

The study reuses the four independent SG-09 sources and the twenty frozen
``aligned``/``horizon-control`` target events.  Only the already-supported
association runtime overrides are changed:

* latest tie-break, top-1 (authoritative baseline),
* oldest tie-break, top-1,
* latest tie-break, top-2 equal historical-fact allocation,
* oldest tie-break, top-2 equal historical-fact allocation.

Every branch is ``read-only-control``.  No graph parameter is written and no
profile is selected from outcomes.  The audit separates physical neutrality,
proposal-structure robustness and exact historical-identity robustness.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import shutil
from typing import Any

from .. import __version__
from ..analysis.subject_vm_paired_evaluation import (
    _branch_manifest,
    _set_branch_mode,
    _set_branch_runtime_overrides,
    build_plan,
)
from ..checkpointing import config_sha256
from ..runtime.sim import Simulation
from ..subject_vm.trace import ASSOCIATION_ALIGNMENT_IDENTITY
from .subject_vm_sg09_proposal_formation import (
    SG09Parameters,
    _load_json,
    _prepare_source_task,
    _run_role,
    _validate_registry as _validate_sg09_registry,
)
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_event_t14_turnover import _state_sha

SG04_STUDY_SCHEMA = "se-subject-vm-sg04-addressing-sensitivity-study-v1"
SG04_BRANCH_SCHEMA = "se-subject-vm-sg04-addressing-sensitivity-branch-v1"


@dataclass(frozen=True)
class SG04Parameters:
    source_ticks: int = 2
    horizon_ticks: int = 11
    rollback_after_ticks: int = 3
    bootstrap_subjects: int = 16
    alignment_port: int = 30
    backend: str = "auto"
    max_workers: int = 4

    def validate(self) -> None:
        if (self.source_ticks, self.horizon_ticks, self.rollback_after_ticks) != (2, 11, 3):
            raise ValueError("SG-04 source/horizon/rollback contract changed")
        if (self.bootstrap_subjects, self.alignment_port) != (16, 30):
            raise ValueError("SG-04 bootstrap/alignment contract changed")
        if self.backend not in {"cpu", "auto"}:
            raise ValueError("SG-04 supports CPU or auto")
        if not 1 <= int(self.max_workers) <= 8:
            raise ValueError("SG-04 max_workers must be in [1, 8]")


def _validate_registry(registry: dict[str, Any]) -> None:
    if registry.get("schema") != "se-subject-vm-sg04-addressing-sensitivity-registry-v1":
        raise ValueError("unsupported SG-04 registry")
    recorded = str(registry.get("registry_sha256", ""))
    unsigned = dict(registry)
    unsigned.pop("registry_sha256", None)
    if not recorded or recorded != _canonical_sha256(unsigned):
        raise ValueError("SG-04 registry checksum mismatch")
    profiles = registry.get("addressing_profiles", [])
    expected = [
        ("latest-top1", "latest", 1, True),
        ("oldest-top1", "oldest", 1, False),
        ("latest-top2", "latest", 2, False),
        ("oldest-top2", "oldest", 2, False),
    ]
    actual = [
        (
            str(item["name"]),
            str(item["tie_break"]),
            int(item["candidate_limit"]),
            bool(item["authoritative_baseline"]),
        )
        for item in profiles
    ]
    if actual != expected:
        raise ValueError("SG-04 addressing profile panel changed")
    target = registry["target_contract"]
    if (
        str(target["mode"]) != "aligned"
        or str(target["condition"]) != "horizon-control"
        or int(target["target_event_count"]) != 20
        or bool(target["selection_changed_after_sg04_observation"])
    ):
        raise ValueError("SG-04 target contract changed")


def _run_profile_task(
    *,
    source_record: dict[str, Any],
    output_root: str,
    panel: str,
    profile: dict[str, Any],
    sg09_registry: dict[str, Any],
    parameters: SG04Parameters,
) -> dict[str, Any]:
    source = Path(source_record["source_checkpoint"])
    seed = int(source_record["seed"])
    profile_name = str(profile["name"])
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
        source,
        root / "read_only_control",
        backend="cpu",
        until_tick=plan["final_tick"],
    )
    _set_branch_mode(
        sim,
        role="read-only-control",
        final_tick=int(plan["final_tick"]),
        rollback_after_ticks_override=parameters.rollback_after_ticks,
    )
    _set_branch_runtime_overrides(
        sim,
        association_tie_break_override=str(profile["tie_break"]),
        association_candidate_limit_override=int(profile["candidate_limit"]),
        association_coordinate_alignment_mode_override=ASSOCIATION_ALIGNMENT_IDENTITY,
        association_coordinate_alignment_port_override=parameters.alignment_port,
        association_coordinate_alignment_origin_tick_override=int(source_record["source_tick"]),
    )
    if config_sha256(sim.cfg) != _branch_manifest(plan, "read-only-control")["config_sha256"]:
        raise ValueError("SG-04 branch configuration identity mismatch")
    start_action_counts = sim.action_counts.astype("int64").copy()
    branch = _run_role(
        sim,
        role="read-only-control",
        plan=plan,
        output_dir=root / "read_only_control",
        seed=seed,
        panel=panel,
        condition="horizon-control",
        mode="aligned",
        registry=sg09_registry,
    )
    branch.update(
        {
            "schema": SG04_BRANCH_SCHEMA,
            "profile": profile_name,
            "tie_break": str(profile["tie_break"]),
            "candidate_limit": int(profile["candidate_limit"]),
            "authoritative_baseline": bool(profile["authoritative_baseline"]),
            "physical_state_sha256": _state_sha(sim),
            "action_counts_since_source": (
                sim.action_counts.astype("int64") - start_action_counts
            ).astype(int).tolist(),
            "runtime_graph_write": False,
        }
    )
    branch["record_sha256"] = _canonical_sha256(branch)
    _write_json(root / "branch_record.json", branch)
    return branch


def run_sg04_addressing_sensitivity_study(
    *,
    registry_path: str | Path,
    output_dir: str | Path,
    parameters: SG04Parameters = SG04Parameters(),
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    registry_file = Path(registry_path).expanduser().resolve()
    registry = _load_json(registry_file)
    _validate_registry(registry)
    sg09_registry_file = Path(registry["source_registry"]).resolve()
    sg09_registry = _load_json(sg09_registry_file)
    _validate_sg09_registry(sg09_registry)
    if _sha256_file(sg09_registry_file) != str(registry["source_registry_file_sha256"]):
        raise ValueError("SG-04 source registry file checksum mismatch")
    if str(sg09_registry["registry_sha256"]) != str(registry["source_registry_canonical_sha256"]):
        raise ValueError("SG-04 source registry canonical checksum mismatch")

    root = Path(output_dir).expanduser().resolve()
    if root.exists():
        if not overwrite:
            raise FileExistsError(root)
        shutil.rmtree(root)
    root.mkdir(parents=True)

    seeds = tuple(int(value) for value in sg09_registry["source_seeds"])
    config_path = Path(sg09_registry["source_generation"]["config"]).resolve()
    sg09_parameters = SG09Parameters(
        source_ticks=parameters.source_ticks,
        horizon_ticks=parameters.horizon_ticks,
        bootstrap_subjects=parameters.bootstrap_subjects,
        alignment_port=parameters.alignment_port,
        backend=parameters.backend,
        max_workers=parameters.max_workers,
    )
    with ProcessPoolExecutor(max_workers=min(parameters.max_workers, len(seeds))) as pool:
        futures = {
            seed: pool.submit(
                _prepare_source_task,
                config_path=str(config_path),
                seed=seed,
                output_root=str(root),
                parameters=sg09_parameters,
            )
            for seed in seeds
        }
        sources = {seed: futures[seed].result() for seed in seeds}

    panel_by_seed = {
        int(item["seed"]): str(item["panel"])
        for item in sg09_registry["target_mode_events"]
        if str(item["mode"]) == "aligned"
    }
    tasks = [
        (seed, profile)
        for seed in seeds
        for profile in registry["addressing_profiles"]
    ]
    branches: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=parameters.max_workers) as pool:
        futures = [
            pool.submit(
                _run_profile_task,
                source_record=sources[seed],
                output_root=str(root),
                panel=panel_by_seed[seed],
                profile=profile,
                sg09_registry=sg09_registry,
                parameters=parameters,
            )
            for seed, profile in tasks
        ]
        for future in futures:
            branches.append(future.result())

    payload: dict[str, Any] = {
        "schema": SG04_STUDY_SCHEMA,
        "project_version": __version__,
        "parameters": asdict(parameters),
        "registry": str(registry_file),
        "registry_file_sha256": _sha256_file(registry_file),
        "registry_sha256": registry["registry_sha256"],
        "source_registry": str(sg09_registry_file),
        "source_registry_file_sha256": _sha256_file(sg09_registry_file),
        "source_registry_sha256": sg09_registry["registry_sha256"],
        "source_records": [sources[seed] for seed in seeds],
        "branches": sorted(branches, key=lambda item: (int(item["seed"]), str(item["profile"]))),
        "source_count": len(seeds),
        "profile_count": len(registry["addressing_profiles"]),
        "branch_count": len(branches),
        "target_event_count": int(registry["target_contract"]["target_event_count"]),
        "read_only_control_only": True,
        "runtime_graph_write": False,
        "retention_write": False,
        "profile_selected_from_outcomes": False,
        "value_or_fitness_claim_authorized": False,
    }
    payload["study_sha256"] = _canonical_sha256(payload)
    _write_json(root / "study_report.json", payload)
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="运行 SG-04 fixed-bootstrap addressing 只读敏感性审计。")
    parser.add_argument("--registry", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    result = run_sg04_addressing_sensitivity_study(
        registry_path=args.registry,
        output_dir=args.output,
        parameters=SG04Parameters(max_workers=int(args.max_workers)),
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": result["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
