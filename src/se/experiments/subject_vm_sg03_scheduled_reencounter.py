"""SG-03 controlled encounter schedule for bounded retention evidence.

The preceding natural 24-tick panel produced no exact categorical re-encounter.
This study therefore uses an independently defined, source-shared action input
schedule rather than extending the natural horizon or copying a prior event.

For one frozen subject per source, every branch tick is overridden to a
reversible one-cell movement.  Odd/even ticks use opposite directions so the
body returns along the same axis.  The matched schedule uses MOVE_RESOURCE;
the disjoint schedule uses MOVE_SOCIAL.  Both actions share the same physical
movement commit path, while their categorical action identities remain
separate.  The override never writes Subject VM state.

The source event is selected by a preregistered rule: the first post-warmup
transaction-prepared edge-forward-gate event whose current and single
historical actions both equal the scheduled action, both succeeded, and whose
historical delay is one tick.  Delta sign, magnitude, downstream effect and
future recurrence count are not selection inputs.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import shutil
from types import MethodType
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
from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm.trace import ASSOCIATION_ALIGNMENT_IDENTITY
from .subject_vm_sg03_bounded_temporary_retention import (
    _augment_historical_roles,
    _context_from_event,
    _snapshot_ledger,
)
from .subject_vm_sg09_proposal_formation import (
    _capture_event,
    _prepare_source_task,
)
from .subject_vm_short_paired_study import (
    _canonical_sha256,
    _sha256_file,
    _write_json,
)

SG03_SCHEDULED_STUDY_SCHEMA = (
    "se-subject-vm-sg03-scheduled-reencounter-study-v1"
)
SG03_SCHEDULED_BRANCH_SCHEMA = (
    "se-subject-vm-sg03-scheduled-reencounter-branch-v1"
)
SG03_SCHEDULED_PAIR_SCHEMA = (
    "se-subject-vm-sg03-scheduled-reencounter-pair-v1"
)
SG03_SCHEDULED_REGISTRY_SCHEMA = (
    "se-subject-vm-sg03-scheduled-reencounter-registry-v1"
)


@dataclass(frozen=True)
class SG03ScheduledParameters:
    source_ticks: int = 2
    horizon_ticks: int = 32
    temporary_write_ticks: int = 6
    bootstrap_subjects: int = 16
    alignment_port: int = 30
    source_warmup_branch_ticks: int = 2
    backend: str = "auto"
    max_workers: int = 3

    def validate(self) -> None:
        if self.source_ticks != 2:
            raise ValueError("SG-03 scheduled source_ticks is frozen at 2")
        if self.horizon_ticks != 32:
            raise ValueError("SG-03 scheduled horizon is frozen at 32")
        if self.temporary_write_ticks != 6:
            raise ValueError("SG-03 scheduled temporary-write duration changed")
        if self.bootstrap_subjects != 16 or self.alignment_port != 30:
            raise ValueError("SG-03 scheduled bootstrap/alignment contract changed")
        if self.source_warmup_branch_ticks != 2:
            raise ValueError("SG-03 scheduled warmup changed")
        if self.backend not in {"cpu", "auto"}:
            raise ValueError("SG-03 scheduled study supports cpu or auto")
        if not 1 <= int(self.max_workers) <= 6:
            raise ValueError("SG-03 scheduled max_workers must be in [1, 6]")


def _load_json(path: str | Path) -> dict[str, Any]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"expected JSON object: {path}")
    return payload


def _validate_registry(payload: dict[str, Any]) -> None:
    if payload.get("schema") != SG03_SCHEDULED_REGISTRY_SCHEMA:
        raise ValueError("unsupported SG-03 scheduled registry")
    recorded = str(payload.get("registry_sha256", ""))
    unsigned = dict(payload)
    unsigned.pop("registry_sha256", None)
    if not recorded or recorded != _canonical_sha256(unsigned):
        raise ValueError("SG-03 scheduled registry checksum mismatch")
    if int(payload.get("source_count", -1)) != 3:
        raise ValueError("SG-03 scheduled registry requires three sources")
    if bool(payload.get("selection_changed_after_formal_run", True)):
        raise ValueError("SG-03 scheduled selection changed after formal run")
    schedule = payload.get("schedule_contract", {})
    if int(schedule.get("horizon_ticks", -1)) != 32:
        raise ValueError("SG-03 scheduled horizon registry mismatch")
    if int(schedule.get("temporary_write_ticks", -1)) != 6:
        raise ValueError("SG-03 scheduled write duration registry mismatch")
    if schedule.get("matched_action") != "MOVE_RESOURCE":
        raise ValueError("SG-03 scheduled matched action changed")
    if schedule.get("disjoint_action") != "MOVE_SOCIAL":
        raise ValueError("SG-03 scheduled disjoint action changed")
    if schedule.get("direction_schedule") != "reversible-axis-alternation-v1":
        raise ValueError("SG-03 scheduled direction schedule changed")
    if bool(schedule.get("uses_prior_event_identity", True)):
        raise ValueError("SG-03 schedule may not use prior event identity")
    if bool(schedule.get("uses_prior_delta_or_outcome", True)):
        raise ValueError("SG-03 schedule may not use prior delta/outcome")


def _record_by_seed(registry: dict[str, Any], seed: int) -> dict[str, Any]:
    matches = [
        item for item in registry["source_records"] if int(item["seed"]) == int(seed)
    ]
    if len(matches) != 1:
        raise ValueError(f"SG-03 scheduled source record ambiguity: {seed}")
    return matches[0]


def _softmax_probability(decision: Any, *, row: int, action: int, temperature: float) -> float:
    logits = np.asarray(decision.logits, dtype=np.float64)[row]
    mask = np.asarray(decision.action_mask, dtype=bool)[row]
    if not bool(mask[action]):
        raise ValueError("SG-03 scheduled action is masked")
    values = logits / float(temperature)
    values[~mask] = -np.inf
    maximum = float(np.max(values[mask]))
    weights = np.zeros_like(values)
    weights[mask] = np.exp(values[mask] - maximum)
    return float(weights[action] / float(np.sum(weights)))


def _install_reversible_action_schedule(
    sim: Simulation,
    *,
    subject_id: int,
    source_tick: int,
    action: Action,
) -> dict[str, Any]:
    original = sim.policy.decide
    rows = np.flatnonzero(
        sim.entities.primary_subject_id == np.uint64(subject_id)
    ).astype(np.int32)
    if rows.size != 1:
        raise ValueError("SG-03 scheduled subject is missing or ambiguous at source")
    world_row = int(rows[0])
    start_x = int(sim.entities.x[world_row])
    start_y = int(sim.entities.y[world_row])
    first_x = 1.0 if start_x < int(sim.cfg.world.width) - 1 else -1.0
    second_x = -first_x
    audit: dict[str, Any] = {
        "subject_id": int(subject_id),
        "scheduled_action": int(action),
        "scheduled_action_name": action.name,
        "source_x": start_x,
        "source_y": start_y,
        "odd_direction_x": first_x,
        "even_direction_x": second_x,
        "override_count": 0,
        "baseline_action_counts": [0 for _ in Action],
        "forced_action_mask_failures": 0,
        "subject_missing_ticks": [],
        "position_records": [],
    }

    def decide_with_schedule(self: Any, **kwargs: Any) -> Any:
        decision = original(**kwargs)
        tick = int(kwargs["tick"])
        branch_step = tick - int(source_tick) + 1
        active = np.asarray(kwargs["active"], dtype=np.int32)
        positions = np.flatnonzero(
            sim.entities.primary_subject_id[active] == np.uint64(subject_id)
        )
        if positions.size != 1:
            audit["subject_missing_ticks"].append(tick)
            raise ValueError("SG-03 scheduled subject died or became ambiguous")
        position = int(positions[0])
        baseline_action = int(np.asarray(decision.action, dtype=np.int32)[position])
        audit["baseline_action_counts"][baseline_action] += 1
        action_id = int(action)
        mask = np.asarray(decision.action_mask, dtype=bool)
        if not bool(mask[position, action_id]):
            audit["forced_action_mask_failures"] += 1
            raise ValueError("SG-03 scheduled action is not physically allowed")
        probability = _softmax_probability(
            decision,
            row=position,
            action=action_id,
            temperature=float(sim.cfg.policy.temperature),
        )
        direction_x = first_x if branch_step % 2 == 1 else second_x
        decision.action[position] = action_id
        decision.probability[position] = np.float32(probability)
        decision.direction_x[position] = np.float32(direction_x)
        decision.direction_y[position] = np.float32(0.0)
        audit["override_count"] += 1
        audit["position_records"].append(
            {
                "tick": tick,
                "branch_step": branch_step,
                "world_row": int(active[position]),
                "x_before": int(sim.entities.x[int(active[position])]),
                "y_before": int(sim.entities.y[int(active[position])]),
                "baseline_action": baseline_action,
                "forced_action": action_id,
                "forced_probability_under_policy": probability,
                "direction_x": direction_x,
                "direction_y": 0.0,
            }
        )
        return decision

    sim.policy.decide = MethodType(decide_with_schedule, sim.policy)
    return audit


def _activation_trace(output_dir: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    manifest_path = output_dir / "subject_vm_activation_contribution_trace_manifest.json"
    trace_path = output_dir / "subject_vm_activation_contribution_trace.jsonl"
    manifest = _load_json(manifest_path)
    records = [
        json.loads(line)
        for line in trace_path.read_text(encoding="utf-8").splitlines()
    ]
    events = [item for item in records if item.get("record_type") == "event"]
    return manifest, events


def _prepare_role_sim(
    source: Path,
    output_dir: Path,
    *,
    plan: dict[str, Any],
    role: str,
    source_tick: int,
    parameters: SG03ScheduledParameters,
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
        association_coordinate_alignment_mode_override=ASSOCIATION_ALIGNMENT_IDENTITY,
        association_coordinate_alignment_port_override=parameters.alignment_port,
        association_coordinate_alignment_origin_tick_override=int(source_tick),
    )
    manifest = _branch_manifest(plan, role)
    if config_sha256(sim.cfg) != manifest["config_sha256"]:
        raise ValueError("SG-03 scheduled branch configuration identity mismatch")
    sim.checkpoint_lineage.append(
        {
            "schema": "se-subject-vm-sg03-scheduled-reencounter-lineage-v1",
            "branch_id": manifest["branch_id"],
            "branch_role": role,
            "source_checkpoint_state_sha256": manifest[
                "source_checkpoint_state_sha256"
            ],
            "paired_evaluation_plan_sha256": manifest["plan_sha256"],
        }
    )
    return sim


def _run_plain(
    sim: Simulation,
    *,
    output_dir: Path,
    plan: dict[str, Any],
    schedule_audit: dict[str, Any],
) -> dict[str, Any]:
    sim.run(until_tick=int(plan["final_tick"]))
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
        "schedule_audit": schedule_audit,
    }


def _run_observed(
    sim: Simulation,
    *,
    output_dir: Path,
    plan: dict[str, Any],
    schedule_audit: dict[str, Any],
    target_subject_id: int,
) -> dict[str, Any]:
    seen: set[int] = set()
    event_records: list[dict[str, Any]] = []
    ledger_timeline: list[dict[str, Any]] = []
    seen_ledger_states: set[tuple[int, int, int, int]] = set()

    sim.enable_subject_vm_activation_contribution_trace(
        metadata={
            "study": "SG-03-scheduled-reencounter",
            "observer_role": "activation-component-audit",
        },
        subject_ids=(int(target_subject_id),),
    )

    def observe(current: Simulation, stats: Any | None) -> None:
        if stats is None:
            return
        trace = current.subject_vm.trace_storage
        if trace is None:
            raise ValueError("SG-03 scheduled branch lacks trace storage")
        for row, slot in np.argwhere(trace.event_valid).tolist():
            event_id = int(trace.event_id[row, slot])
            if event_id in seen:
                continue
            seen.add(event_id)
            event_records.append(_capture_event(current, row=int(row), slot=int(slot)))
        for entry in _snapshot_ledger(current, tick=int(current.tick)):
            key = (
                int(entry["subject_id"]),
                int(entry["event_id"]),
                int(entry["status"]),
                int(entry["observed_tick"]),
            )
            if key not in seen_ledger_states:
                seen_ledger_states.add(key)
                ledger_timeline.append(entry)

    sim.run(until_tick=int(plan["final_tick"]), tick_observer=observe)
    _augment_historical_roles(event_records)
    event_records.sort(key=lambda item: (item["event_tick"], item["event_id"]))
    finalization = _finalize_pending_transients_at_export(
        sim, final_tick=int(plan["final_tick"])
    )
    checkpoint = sim.save_full_checkpoint(output_dir / "final.sechk")
    metadata, _ = read_checkpoint_bundle(checkpoint)
    activation_manifest, activation_events = _activation_trace(output_dir)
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
        "activation_contribution_manifest": activation_manifest,
        "activation_contribution_events": activation_events,
        "transient_finalization": finalization,
        "schedule_audit": schedule_audit,
    }


def _run_variant(
    *,
    source_record: dict[str, Any],
    output_root: str,
    registry_record: dict[str, Any],
    schedule_name: str,
    action_id: int,
    role: str,
    parameters: SG03ScheduledParameters,
) -> dict[str, Any]:
    source = Path(source_record["source_checkpoint"])
    seed = int(source_record["seed"])
    root = Path(output_root) / f"seed_{seed}" / schedule_name / role
    plan = build_plan(
        source,
        horizon_ticks=parameters.horizon_ticks,
        finalize_pending_transients_at_export=True,
        rollback_after_ticks_override=parameters.temporary_write_ticks,
        association_coordinate_alignment_mode_override=ASSOCIATION_ALIGNMENT_IDENTITY,
        association_coordinate_alignment_port_override=parameters.alignment_port,
        association_coordinate_alignment_origin_tick_override=int(
            source_record["source_tick"]
        ),
    )
    _write_json(root / "paired_plan.json", plan)
    action = Action(int(action_id))
    subject_id = int(registry_record["subject_id"])

    observed = _prepare_role_sim(
        source,
        root / "observed",
        plan=plan,
        role=role,
        source_tick=int(source_record["source_tick"]),
        parameters=parameters,
    )
    plain = _prepare_role_sim(
        source,
        root / "plain",
        plan=plan,
        role=role,
        source_tick=int(source_record["source_tick"]),
        parameters=parameters,
    )
    observed_audit = _install_reversible_action_schedule(
        observed,
        subject_id=subject_id,
        source_tick=int(source_record["source_tick"]),
        action=action,
    )
    plain_audit = _install_reversible_action_schedule(
        plain,
        subject_id=subject_id,
        source_tick=int(source_record["source_tick"]),
        action=action,
    )
    plain_record = _run_plain(
        plain,
        output_dir=root / "plain",
        plan=plan,
        schedule_audit=plain_audit,
    )
    observed_record = _run_observed(
        observed,
        output_dir=root / "observed",
        plan=plan,
        schedule_audit=observed_audit,
        target_subject_id=subject_id,
    )
    observer_exact = (
        plain_record["final_checkpoint_state_sha256"]
        == observed_record["final_checkpoint_state_sha256"]
    )
    if not observer_exact:
        raise ValueError("SG-03 scheduled observer changed final state")
    if plain_audit["position_records"] != observed_audit["position_records"]:
        raise ValueError("SG-03 scheduled plain/observed input schedule drifted")
    record: dict[str, Any] = {
        "schema": SG03_SCHEDULED_BRANCH_SCHEMA,
        "project_version": __version__,
        "seed": seed,
        "schedule": schedule_name,
        "scheduled_action": int(action),
        "scheduled_action_name": action.name,
        "role": role,
        "plan_sha256": plan["plan_sha256"],
        "branch_id": _branch_manifest(plan, role)["branch_id"],
        "source_checkpoint_state_sha256": source_record[
            "source_checkpoint_state_sha256"
        ],
        "subject_id": subject_id,
        "plain": plain_record,
        "observed": observed_record,
        "observer_final_state_exact": observer_exact,
        "input_schedule_plain_observed_exact": True,
        "runtime_hook_added": True,
        "runtime_hook_scope": "study-only-policy-action-and-direction-override",
        "subject_vm_state_written_by_schedule": False,
    }
    record["record_sha256"] = _canonical_sha256(record)
    _write_json(root / "branch_record.json", record)
    return record


def run_sg03_scheduled_reencounter_study(
    *,
    registry_path: str | Path,
    output_dir: str | Path,
    parameters: SG03ScheduledParameters = SG03ScheduledParameters(),
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    registry_file = Path(registry_path).expanduser().resolve()
    registry = _load_json(registry_file)
    _validate_registry(registry)
    config_path = Path(registry["source_generation"]["config"]).resolve()
    if _sha256_file(config_path) != registry["source_generation"][
        "config_file_sha256"
    ]:
        raise ValueError("SG-03 scheduled source configuration checksum mismatch")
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

    schedules = {
        "matched-move-resource": int(Action.MOVE_RESOURCE),
        "disjoint-move-social": int(Action.MOVE_SOCIAL),
    }
    roles = ("read-only-control", "guarded-live")
    tasks = [
        (seed, schedule_name, action_id, role)
        for seed in seeds
        for schedule_name, action_id in schedules.items()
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
                schedule_name=schedule_name,
                action_id=action_id,
                role=role,
                parameters=parameters,
            )
            for seed, schedule_name, action_id, role in tasks
        ]
        for future in futures:
            branch_records.append(future.result())

    pairs: list[dict[str, Any]] = []
    for seed in seeds:
        branches = {
            (item["schedule"], item["role"]): item
            for item in branch_records
            if int(item["seed"]) == seed
        }
        pair: dict[str, Any] = {
            "schema": SG03_SCHEDULED_PAIR_SCHEMA,
            "seed": seed,
            "source_record": source_records[seed],
            "registered_subject": _record_by_seed(registry, seed),
            "branches": {
                schedule: {role: branches[(schedule, role)] for role in roles}
                for schedule in schedules
            },
        }
        pair["pair_sha256"] = _canonical_sha256(pair)
        pairs.append(pair)
        _write_json(root / f"seed_{seed}" / "pair_record.json", pair)

    payload: dict[str, Any] = {
        "schema": SG03_SCHEDULED_STUDY_SCHEMA,
        "project_version": __version__,
        "parameters": asdict(parameters),
        "registry": str(registry_file),
        "registry_file_sha256": _sha256_file(registry_file),
        "registry_sha256": registry["registry_sha256"],
        "source_config": str(config_path),
        "source_config_file_sha256": _sha256_file(config_path),
        "source_records": [source_records[seed] for seed in seeds],
        "pair_records": pairs,
        "source_count": len(seeds),
        "branch_count": len(branch_records),
        "plain_replay_count": len(branch_records),
        "schedule_contract": registry["schedule_contract"],
        "selection_contract": registry["selection_contract"],
        "observer_is_post_step_read_only": True,
        "runtime_hook_added": True,
        "runtime_hook_scope": "study-only-policy-action-and-direction-override",
        "runtime_semantics_changed_outside_study": False,
        "subject_vm_state_written_by_schedule": False,
        "prior_event_identity_used_by_schedule": False,
        "prior_delta_or_outcome_used_by_schedule": False,
        "automatic_keep_or_revert_authorized": False,
        "permanent_retention_authorized": False,
        "natural_ecology_claim_authorized": False,
        "value_or_fitness_claim_authorized": False,
    }
    payload["study_sha256"] = _canonical_sha256(payload)
    _write_json(root / "study_report.json", payload)
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(
        description="运行 SG-03 可逆移动输入日程下的有界重遇资格面板。"
    )
    parser.add_argument("--registry", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--backend", choices=("cpu", "auto"), default="auto")
    parser.add_argument("--max-workers", type=int, default=3)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    result = run_sg03_scheduled_reencounter_study(
        registry_path=args.registry,
        output_dir=args.output,
        parameters=SG03ScheduledParameters(
            backend=args.backend,
            max_workers=int(args.max_workers),
        ),
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": result["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
