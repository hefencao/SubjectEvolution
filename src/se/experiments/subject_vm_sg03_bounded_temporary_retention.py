"""SG-03 bounded temporary-retention evidence qualification.

This study rebuilds three frozen SG-09 source checkpoints and runs a longer,
pre-registered 24-tick paired panel.  It does not add retention semantics.
Instead it observes whether one frozen temporary-write proposal context recurs
in the continuous trajectory, including after the original write rolled back,
and contrasts it with a cyclic-donor context whose current categorical event
is held fixed while the delayed-association history differs.

The observer is external and read-only.  Every observed branch is paired with
an unobserved replay using the same checkpoint, plan, role and branch identity;
final checkpoint state must be exact.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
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
from ..checkpointing import config_sha256, read_checkpoint_bundle
from ..runtime.sim import Simulation
from ..subject_vm.trace import (
    ASSOCIATION_ALIGNMENT_CYCLIC_DONOR,
    ASSOCIATION_ALIGNMENT_IDENTITY,
)
from .subject_vm_sg09_proposal_formation import (
    _capture_event,
    _ledger_entries,
    _prepare_source_task,
)
from .subject_vm_short_paired_study import (
    _canonical_sha256,
    _sha256_file,
    _write_json,
)

SG03_TEMPORARY_STUDY_SCHEMA = (
    "se-subject-vm-sg03-bounded-temporary-retention-study-v1"
)
SG03_TEMPORARY_BRANCH_SCHEMA = (
    "se-subject-vm-sg03-bounded-temporary-retention-branch-v1"
)
SG03_TEMPORARY_PAIR_SCHEMA = (
    "se-subject-vm-sg03-bounded-temporary-retention-pair-v1"
)
REGISTRY_SCHEMA = (
    "se-subject-vm-sg03-bounded-temporary-retention-context-registry-v1"
)


@dataclass(frozen=True)
class SG03TemporaryParameters:
    source_ticks: int = 2
    horizon_ticks: int = 24
    temporary_write_ticks: int = 6
    bootstrap_subjects: int = 16
    alignment_port: int = 30
    backend: str = "auto"
    max_workers: int = 3

    def validate(self) -> None:
        if self.source_ticks != 2:
            raise ValueError("SG-03 temporary source_ticks is frozen at 2")
        if self.horizon_ticks != 24:
            raise ValueError("SG-03 temporary horizon_ticks is frozen at 24")
        if self.temporary_write_ticks != 6:
            raise ValueError("SG-03 temporary write duration is frozen at 6")
        if self.bootstrap_subjects != 16 or self.alignment_port != 30:
            raise ValueError("SG-03 temporary bootstrap/alignment contract changed")
        if self.backend not in {"cpu", "auto"}:
            raise ValueError("SG-03 temporary study supports cpu or auto")
        if not 1 <= int(self.max_workers) <= 6:
            raise ValueError("SG-03 temporary max_workers must be in [1, 6]")


def _load_json(path: str | Path) -> dict[str, Any]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"expected JSON object: {path}")
    return payload


def _validate_registry(payload: dict[str, Any]) -> None:
    if payload.get("schema") != REGISTRY_SCHEMA:
        raise ValueError("unsupported SG-03 temporary context registry")
    recorded = str(payload.get("registry_sha256", ""))
    unsigned = dict(payload)
    unsigned.pop("registry_sha256", None)
    if not recorded or recorded != _canonical_sha256(unsigned):
        raise ValueError("SG-03 temporary registry checksum mismatch")
    if int(payload.get("source_count", -1)) != 3:
        raise ValueError("SG-03 temporary registry requires three sources")
    if bool(payload.get("selection_changed_after_formal_run", True)):
        raise ValueError("SG-03 temporary selection must be frozen before run")
    contract = payload.get("branch_contract", {})
    if int(contract.get("branch_horizon_ticks", -1)) != 24:
        raise ValueError("SG-03 temporary registry horizon changed")
    if int(contract.get("temporary_write_ticks", -1)) != 6:
        raise ValueError("SG-03 temporary registry write duration changed")
    fields = tuple(payload.get("context_identity", {}).get("fields", ()))
    expected = (
        "subject_id",
        "current_action_id",
        "current_success",
        "historical_action_id",
        "historical_success",
        "historical_delay_ticks",
        "target_family",
        "target_kind",
        "target_index",
        "target_id",
    )
    if fields != expected:
        raise ValueError("SG-03 temporary context identity changed")


def _record_by_seed(registry: dict[str, Any], seed: int) -> dict[str, Any]:
    matches = [
        item for item in registry["source_records"] if int(item["seed"]) == int(seed)
    ]
    if len(matches) != 1:
        raise ValueError(f"SG-03 registry source record ambiguity: {seed}")
    return matches[0]


def _augment_historical_roles(events: list[dict[str, Any]]) -> None:
    by_id = {int(item["event_id"]): item for item in events}
    for event in events:
        roles = []
        ids = event["association"]["selected_event_ids"]
        ticks = event["association"]["selected_event_ticks"]
        delays = event["association"]["selected_delay_ticks"]
        for event_id, event_tick, delay in zip(ids, ticks, delays, strict=True):
            historical = by_id.get(int(event_id))
            if historical is None:
                raise ValueError(
                    "SG-03 temporary observer cannot resolve selected history"
                )
            roles.append(
                {
                    "event_id": int(event_id),
                    "event_tick": int(event_tick),
                    "delay_ticks": int(delay),
                    "action_id": int(historical["action_id"]),
                    "success": bool(historical["success"]),
                }
            )
        event["historical_event_roles"] = roles


def _context_from_event(event: dict[str, Any]) -> dict[str, Any] | None:
    chain = event["edge_forward_gate_chain"]
    roles = event.get("historical_event_roles", [])
    if not bool(event["association"]["assigned"]) or len(roles) != 1:
        return None
    historical = roles[0]
    return {
        "subject_id": int(event["subject_id"]),
        "current_action_id": int(event["action_id"]),
        "current_success": bool(event["success"]),
        "historical_action_id": int(historical["action_id"]),
        "historical_success": bool(historical["success"]),
        "historical_delay_ticks": int(historical["delay_ticks"]),
        "target_family": "edge-forward-gate",
        "target_kind": int(chain["target_kind"]),
        "target_index": int(chain["target_index"]),
        "target_id": int(chain["target_id"]),
    }


def _snapshot_ledger(sim: Simulation, *, tick: int) -> list[dict[str, Any]]:
    ledger = sim.subject_vm.live_write_ledger
    storage = sim.subject_vm.storage
    if ledger is None or storage is None:
        raise ValueError("SG-03 temporary branch requires live-write ledger")
    records: list[dict[str, Any]] = []
    for row in np.flatnonzero(storage.occupied).tolist():
        subject_id = int(storage.owner_subject_id[row])
        for entry in _ledger_entries(ledger, row=int(row)):
            records.append(
                {
                    "observed_tick": int(tick),
                    "subject_id": subject_id,
                    **entry,
                }
            )
    return records


def _prepare_role_sim(
    source: Path,
    output_dir: Path,
    *,
    plan: dict[str, Any],
    role: str,
    runtime_mode: str,
    source_tick: int,
    parameters: SG03TemporaryParameters,
) -> Simulation:
    sim = Simulation.from_checkpoint(
        source,
        output_dir,
        backend="cpu",
        until_tick=int(plan["final_tick"]),
    )
    _set_branch_mode(
        sim,
        role=role,
        final_tick=int(plan["final_tick"]),
        rollback_after_ticks_override=parameters.temporary_write_ticks,
    )
    _set_branch_runtime_overrides(
        sim,
        association_tie_break_override=None,
        association_candidate_limit_override=None,
        association_coordinate_alignment_mode_override=runtime_mode,
        association_coordinate_alignment_port_override=parameters.alignment_port,
        association_coordinate_alignment_origin_tick_override=int(source_tick),
    )
    manifest = _branch_manifest(plan, role)
    if config_sha256(sim.cfg) != manifest["config_sha256"]:
        raise ValueError("SG-03 temporary branch configuration identity mismatch")
    sim.checkpoint_lineage.append(
        {
            "schema": "se-subject-vm-sg03-bounded-temporary-retention-lineage-v1",
            "branch_id": manifest["branch_id"],
            "branch_role": role,
            "source_checkpoint_state_sha256": manifest[
                "source_checkpoint_state_sha256"
            ],
            "paired_evaluation_plan_sha256": manifest["plan_sha256"],
        }
    )
    return sim


def _run_plain(sim: Simulation, *, output_dir: Path, plan: dict[str, Any]) -> dict[str, Any]:
    while int(sim.tick) < int(plan["final_tick"]):
        sim.step()
    finalization = _finalize_pending_transients_at_export(
        sim, final_tick=int(plan["final_tick"])
    )
    checkpoint = sim.save_full_checkpoint(output_dir / "final.sechk")
    metadata, _ = read_checkpoint_bundle(checkpoint)
    return {
        "final_checkpoint": str(Path(checkpoint).resolve()),
        "final_checkpoint_file_sha256": _sha256_file(checkpoint),
        "final_checkpoint_state_sha256": str(metadata["state_sha256"]),
        "transient_finalization": finalization,
    }


def _run_observed(
    sim: Simulation,
    *,
    output_dir: Path,
    plan: dict[str, Any],
    registry_record: dict[str, Any],
    mode: str,
    role: str,
) -> dict[str, Any]:
    seen: set[int] = set()
    event_records: list[dict[str, Any]] = []
    ledger_timeline: list[dict[str, Any]] = []
    seen_ledger_states: set[tuple[int, int, int, int]] = set()
    while int(sim.tick) < int(plan["final_tick"]):
        sim.step()
        trace = sim.subject_vm.trace_storage
        if trace is None:
            raise ValueError("SG-03 temporary branch lacks trace storage")
        for row, slot in np.argwhere(trace.event_valid).tolist():
            event_id = int(trace.event_id[row, slot])
            if event_id in seen:
                continue
            seen.add(event_id)
            event_records.append(_capture_event(sim, row=int(row), slot=int(slot)))
        for entry in _snapshot_ledger(sim, tick=int(sim.tick)):
            key = (
                int(entry["subject_id"]),
                int(entry["event_id"]),
                int(entry["status"]),
                int(entry["observed_tick"]),
            )
            if key not in seen_ledger_states:
                seen_ledger_states.add(key)
                ledger_timeline.append(entry)
    _augment_historical_roles(event_records)
    event_records.sort(key=lambda item: (item["event_tick"], item["event_id"]))
    source_event_id = int(registry_record["source_event_id"])
    source = [item for item in event_records if int(item["event_id"]) == source_event_id]
    if len(source) != 1:
        raise ValueError("SG-03 temporary source event was not reproduced exactly once")
    source_event = source[0]
    registered = registry_record["aligned" if mode == "aligned" else "cyclic_donor"]
    if _context_from_event(source_event) != registered["context"]:
        raise ValueError("SG-03 temporary source context identity mismatch")
    if abs(
        float(source_event["edge_forward_gate_chain"]["bounded_delta"])
        - float(registered["bounded_delta"])
    ) > 1.0e-6:
        raise ValueError("SG-03 temporary source delta drifted")

    finalization = _finalize_pending_transients_at_export(
        sim, final_tick=int(plan["final_tick"])
    )
    checkpoint = sim.save_full_checkpoint(output_dir / "final.sechk")
    metadata, _ = read_checkpoint_bundle(checkpoint)
    return {
        "final_checkpoint": str(Path(checkpoint).resolve()),
        "final_checkpoint_file_sha256": _sha256_file(checkpoint),
        "final_checkpoint_state_sha256": str(metadata["state_sha256"]),
        "event_records": event_records,
        "ledger_timeline": sorted(
            ledger_timeline,
            key=lambda item: (
                item["observed_tick"],
                item["subject_id"],
                item["event_id"],
                item["status"],
            ),
        ),
        "source_event_context": _context_from_event(source_event),
        "source_event_bounded_delta": float(
            source_event["edge_forward_gate_chain"]["bounded_delta"]
        ),
        "transient_finalization": finalization,
    }


def _run_variant(
    *,
    source_record: dict[str, Any],
    output_root: str,
    registry_record: dict[str, Any],
    mode: str,
    runtime_mode: str,
    role: str,
    parameters: SG03TemporaryParameters,
) -> dict[str, Any]:
    source = Path(source_record["source_checkpoint"])
    seed = int(source_record["seed"])
    root = Path(output_root) / f"seed_{seed}" / mode / role
    plan = build_plan(
        source,
        horizon_ticks=parameters.horizon_ticks,
        finalize_pending_transients_at_export=True,
        rollback_after_ticks_override=parameters.temporary_write_ticks,
        association_coordinate_alignment_mode_override=runtime_mode,
        association_coordinate_alignment_port_override=parameters.alignment_port,
        association_coordinate_alignment_origin_tick_override=int(
            source_record["source_tick"]
        ),
    )
    _write_json(root / "paired_plan.json", plan)
    observed = _prepare_role_sim(
        source,
        root / "observed",
        plan=plan,
        role=role,
        runtime_mode=runtime_mode,
        source_tick=int(source_record["source_tick"]),
        parameters=parameters,
    )
    plain = observed.clone(root / "plain")
    plain_record = _run_plain(plain, output_dir=root / "plain", plan=plan)
    observed_record = _run_observed(
        observed,
        output_dir=root / "observed",
        plan=plan,
        registry_record=registry_record,
        mode=mode,
        role=role,
    )
    observer_exact = (
        plain_record["final_checkpoint_state_sha256"]
        == observed_record["final_checkpoint_state_sha256"]
    )
    if not observer_exact:
        raise ValueError("SG-03 temporary observer changed final state")
    record: dict[str, Any] = {
        "schema": SG03_TEMPORARY_BRANCH_SCHEMA,
        "project_version": __version__,
        "seed": seed,
        "mode": mode,
        "runtime_mode": runtime_mode,
        "role": role,
        "plan_sha256": plan["plan_sha256"],
        "branch_id": _branch_manifest(plan, role)["branch_id"],
        "source_checkpoint_state_sha256": source_record[
            "source_checkpoint_state_sha256"
        ],
        "plain": plain_record,
        "observed": observed_record,
        "observer_final_state_exact": observer_exact,
        "observer_is_post_step_read_only": True,
        "runtime_hook_added": False,
    }
    record["record_sha256"] = _canonical_sha256(record)
    _write_json(root / "branch_record.json", record)
    return record


def run_sg03_bounded_temporary_retention_study(
    *,
    context_registry: str | Path,
    output_dir: str | Path,
    parameters: SG03TemporaryParameters = SG03TemporaryParameters(),
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    registry_path = Path(context_registry).expanduser().resolve()
    registry = _load_json(registry_path)
    _validate_registry(registry)
    config_path = Path(registry["source_generation"]["config"]).resolve()
    if _sha256_file(config_path) != registry["source_generation"][
        "config_file_sha256"
    ]:
        raise ValueError("SG-03 temporary source configuration checksum mismatch")
    root = Path(output_dir).expanduser().resolve()
    if root.exists():
        if not overwrite:
            raise FileExistsError(root)
        shutil.rmtree(root)
    root.mkdir(parents=True)

    seeds = tuple(int(item["seed"]) for item in registry["source_records"])
    with ProcessPoolExecutor(max_workers=min(parameters.max_workers, len(seeds))) as pool:
        futures = {
            seed: pool.submit(
                _prepare_source_task,
                config_path=str(config_path),
                seed=seed,
                output_root=str(root),
                parameters=parameters,
            )
            for seed in seeds
        }
        source_records = {seed: futures[seed].result() for seed in seeds}

    modes = {
        "aligned": ASSOCIATION_ALIGNMENT_IDENTITY,
        "cyclic-donor": ASSOCIATION_ALIGNMENT_CYCLIC_DONOR,
    }
    roles = ("read-only-control", "guarded-live")
    tasks = [
        (seed, mode, runtime_mode, role)
        for seed in seeds
        for mode, runtime_mode in modes.items()
        for role in roles
    ]
    branch_records: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=parameters.max_workers) as pool:
        futures = [
            pool.submit(
                _run_variant,
                source_record=source_records[seed],
                output_root=str(root),
                registry_record=_record_by_seed(registry, seed),
                mode=mode,
                runtime_mode=runtime_mode,
                role=role,
                parameters=parameters,
            )
            for seed, mode, runtime_mode, role in tasks
        ]
        for future in futures:
            branch_records.append(future.result())

    pairs: list[dict[str, Any]] = []
    for seed in seeds:
        branches = {
            (item["mode"], item["role"]): item
            for item in branch_records
            if int(item["seed"]) == seed
        }
        pair: dict[str, Any] = {
            "schema": SG03_TEMPORARY_PAIR_SCHEMA,
            "seed": seed,
            "source_record": source_records[seed],
            "registered_context": _record_by_seed(registry, seed),
            "branches": {
                mode: {role: branches[(mode, role)] for role in roles}
                for mode in modes
            },
        }
        pair["pair_sha256"] = _canonical_sha256(pair)
        pairs.append(pair)
        _write_json(root / f"seed_{seed}" / "pair_record.json", pair)

    payload: dict[str, Any] = {
        "schema": SG03_TEMPORARY_STUDY_SCHEMA,
        "project_version": __version__,
        "parameters": asdict(parameters),
        "context_registry": str(registry_path),
        "context_registry_file_sha256": _sha256_file(registry_path),
        "context_registry_sha256": registry["registry_sha256"],
        "source_config": str(config_path),
        "source_config_file_sha256": _sha256_file(config_path),
        "source_records": [source_records[seed] for seed in seeds],
        "pair_records": pairs,
        "source_count": len(seeds),
        "branch_count": len(branch_records),
        "plain_replay_count": len(branch_records),
        "observer_is_post_step_read_only": True,
        "runtime_hook_added": False,
        "runtime_semantics_changed": False,
        "random_stream_changed": False,
        "proposal_or_write_rule_changed": False,
        "automatic_keep_or_revert_authorized": False,
        "permanent_retention_authorized": False,
        "objective_fact_scalarization_used": False,
        "coordinate_value_labels_used": False,
    }
    payload["study_sha256"] = _canonical_sha256(payload)
    _write_json(root / "study_report.json", payload)
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(
        description="运行 SG-03 bounded temporary retention evidence qualification。"
    )
    parser.add_argument("--context-registry", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--backend", choices=("cpu", "auto"), default="auto")
    parser.add_argument("--max-workers", type=int, default=3)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    result = run_sg03_bounded_temporary_retention_study(
        context_registry=args.context_registry,
        output_dir=args.output,
        parameters=SG03TemporaryParameters(
            backend=args.backend,
            max_workers=int(args.max_workers),
        ),
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": result["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
