"""SG-03 treatment-free pre-source admission qualification.

A single read-only-control admission probe discovers the first preregistered
ledger-backed source candidate.  The authoritative checkpoint immediately
before that event is then replayed into guarded-live and read-only-control
branches.  Consequently both roles share one exact pre-source history and the
source event is the first point at which branch treatment may differ.

The admission rule never reads delta sign/magnitude, downstream effect, future
re-encounter count, or prior panel source identities except for an explicit
forbidden-ID guard.  Post-source matched/disjoint schedules are fixed before
formal execution.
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
    _finalize_pending_transients_at_export,
    _set_branch_mode,
    _set_branch_runtime_overrides,
)
from ..checkpointing import read_checkpoint_bundle
from ..policy import Action
from ..runtime.sim import Simulation
from ..subject_vm.trace import ASSOCIATION_ALIGNMENT_IDENTITY
from .subject_vm_sg03_bounded_temporary_retention import (
    _augment_historical_roles,
    _context_from_event,
    _snapshot_ledger,
)
from .subject_vm_sg03_scheduled_reencounter import (
    _activation_trace,
    _run_plain,
    _softmax_probability,
)
from .subject_vm_sg03_target_drain_commit import (
    _event_ledger,
    _install_schedule,
    _target_pending,
)
from .subject_vm_sg09_proposal_formation import _capture_event, _prepare_source_task
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json

SG03_PRE_SOURCE_ADMISSION_STUDY_SCHEMA = (
    "se-subject-vm-sg03-pre-source-admission-study-v1"
)
SG03_PRE_SOURCE_ADMISSION_REGISTRY_SCHEMA = (
    "se-subject-vm-sg03-pre-source-admission-registry-v1"
)
_PENDING = {"guarded-live-pending", "read-only-control-pending"}


@dataclass(frozen=True)
class SG03PreSourceAdmissionParameters:
    source_ticks: int = 2
    maximum_admission_ticks: int = 39
    drain_ticks: int = 7
    post_source_ticks: int = 32
    temporary_write_ticks: int = 6
    bootstrap_subjects: int = 16
    alignment_port: int = 30
    backend: str = "auto"
    max_workers: int = 3

    def validate(self) -> None:
        if self.source_ticks != 2:
            raise ValueError("SG-03 pre-source source ticks changed")
        if (self.maximum_admission_ticks, self.drain_ticks) != (39, 7):
            raise ValueError("SG-03 pre-source admission schedule changed")
        if (self.post_source_ticks, self.temporary_write_ticks) != (32, 6):
            raise ValueError("SG-03 pre-source post-source contract changed")
        if self.bootstrap_subjects != 16 or self.alignment_port != 30:
            raise ValueError("SG-03 pre-source bootstrap/alignment changed")
        if self.backend not in {"cpu", "auto"}:
            raise ValueError("SG-03 pre-source supports cpu or auto")
        if not 1 <= int(self.max_workers) <= 6:
            raise ValueError("SG-03 pre-source max_workers must be in [1, 6]")


def _load_json(path: str | Path) -> dict[str, Any]:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def _validate_registry(registry: dict[str, Any]) -> None:
    if registry.get("schema") != SG03_PRE_SOURCE_ADMISSION_REGISTRY_SCHEMA:
        raise ValueError("unsupported SG-03 pre-source registry")
    unsigned = dict(registry)
    recorded = str(unsigned.pop("registry_sha256", ""))
    if not recorded or recorded != _canonical_sha256(unsigned):
        raise ValueError("SG-03 pre-source registry checksum mismatch")
    if int(registry.get("source_count", -1)) != 3:
        raise ValueError("SG-03 pre-source requires three sources")
    if bool(registry.get("selection_changed_after_formal_run", True)):
        raise ValueError("SG-03 pre-source selection changed after formal run")
    admission = registry["admission_contract"]
    if (
        int(admission["maximum_admission_ticks"]),
        int(admission["drain_ticks"]),
        int(admission["temporary_write_ticks"]),
    ) != (39, 7, 6):
        raise ValueError("SG-03 pre-source admission contract changed")
    if admission["role"] != "read-only-control":
        raise ValueError("SG-03 admission must remain read-only-control")
    split = registry["split_contract"]
    if not all(
        bool(split[key])
        for key in (
            "source_replay_requires_same_event_id",
            "source_replay_requires_same_context_and_association",
            "source_replay_requires_same_modulation_binding_and_bounded_delta",
            "source_replay_requires_live_commit_and_control_reservation",
            "pre_source_state_shared_exactly",
        )
    ):
        raise ValueError("SG-03 pre-source split contract weakened")


def _proposal_core(event: dict[str, Any]) -> dict[str, Any]:
    return {
        "event_id": int(event["event_id"]),
        "event_tick": int(event["event_tick"]),
        "subject_id": int(event["subject_id"]),
        "action_id": int(event["action_id"]),
        "success": bool(event["success"]),
        "association": event["association"],
        "historical_event_roles": event.get("historical_event_roles", []),
        "current_objective_facts": event["current_objective_facts"],
        "historical_objective_facts": event["historical_objective_facts"],
        "fact_contrast": event["fact_contrast"],
        "modulation": event["modulation"],
        "edge_forward_gate_chain": event["edge_forward_gate_chain"],
    }


def _candidate_event(
    events: list[dict[str, Any]],
    *,
    subject_id: int,
    drain_tick_exclusive: int,
    forbidden_ids: set[int],
) -> dict[str, Any] | None:
    for event in sorted(events, key=lambda item: (item["event_tick"], item["event_id"])):
        if int(event["event_tick"]) <= int(drain_tick_exclusive):
            continue
        if int(event["event_id"]) in forbidden_ids:
            continue
        if int(event["subject_id"]) != int(subject_id):
            continue
        context = _context_from_event(event)
        chain = event["edge_forward_gate_chain"]
        if context is None:
            continue
        if not bool(event.get("pre_step_target_available")):
            continue
        if not bool(event.get("post_step_ledger_backed")):
            continue
        if not bool(chain["transaction_prepared"]):
            continue
        if (
            int(context["current_action_id"]) != int(Action.MOVE_RESOURCE)
            or int(context["historical_action_id"]) != int(Action.SIGNAL)
            or not bool(context["current_success"])
            or not bool(context["historical_success"])
            or int(context["historical_delay_ticks"]) != 1
            or int(context["target_kind"]) != 2
            or int(context["target_index"]) != 0
            or int(context["target_id"]) != 1
        ):
            continue
        return event
    return None


def _prepare_control_sim(
    checkpoint: Path,
    output: Path,
    *,
    final_tick: int,
    source_tick: int,
    parameters: SG03PreSourceAdmissionParameters,
) -> Simulation:
    sim = Simulation.from_checkpoint(
        checkpoint, output, backend="cpu", until_tick=int(final_tick)
    )
    _set_branch_mode(
        sim,
        role="read-only-control",
        final_tick=int(final_tick),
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
    return sim


def _run_admission_probe(
    source_record: dict[str, Any],
    *,
    output_root: Path,
    registry_record: dict[str, Any],
    forbidden_ids: set[int],
    parameters: SG03PreSourceAdmissionParameters,
) -> dict[str, Any]:
    seed = int(source_record["seed"])
    source = Path(source_record["source_checkpoint"])
    root = output_root / f"seed_{seed}" / "admission"
    final_tick = int(source_record["source_tick"]) + parameters.maximum_admission_ticks
    sim = _prepare_control_sim(
        source,
        root / "probe",
        final_tick=final_tick,
        source_tick=int(source_record["source_tick"]),
        parameters=parameters,
    )
    subject_id = int(registry_record["subject_id"])
    schedule = _install_schedule(
        sim,
        subject_id=subject_id,
        source_tick=int(source_record["source_tick"]),
        move_action=Action.MOVE_RESOURCE,
        drain_ticks=parameters.drain_ticks,
    )
    seen: set[int] = set()
    events: list[dict[str, Any]] = []
    candidate: dict[str, Any] | None = None
    pre_checkpoint = root / "pre_source.sechk"
    pre_metadata: dict[str, Any] | None = None
    while int(sim.tick) < final_tick:
        pre_tick = int(sim.tick)
        checkpoint = sim.save_full_checkpoint(pre_checkpoint)
        metadata, _ = read_checkpoint_bundle(checkpoint)
        pre_entries = _snapshot_ledger(sim, tick=pre_tick)
        pre_pending = _target_pending(pre_entries, subject_id=subject_id)
        sim.step()
        post_entries = _snapshot_ledger(sim, tick=int(sim.tick))
        trace = sim.subject_vm.trace_storage
        if trace is None:
            raise ValueError("SG-03 admission lacks trace storage")
        new_records: list[dict[str, Any]] = []
        for row, slot in np.argwhere(trace.event_valid).tolist():
            event_id = int(trace.event_id[row, slot])
            if event_id in seen:
                continue
            seen.add(event_id)
            event = _capture_event(sim, row=int(row), slot=int(slot))
            if int(event["event_tick"]) == pre_tick and int(event["subject_id"]) == subject_id:
                event["pre_step_target_pending_count"] = len(pre_pending)
                event["pre_step_target_available"] = len(pre_pending) == 0
                event["post_step_event_ledger_records"] = _event_ledger(
                    post_entries, subject_id=subject_id, event_id=event_id
                )
                event["post_step_ledger_backed"] = bool(
                    event["post_step_event_ledger_records"]
                )
            else:
                event["pre_step_target_pending_count"] = None
                event["pre_step_target_available"] = None
                event["post_step_event_ledger_records"] = []
                event["post_step_ledger_backed"] = False
            events.append(event)
            new_records.append(event)
        _augment_historical_roles(events)
        candidate = _candidate_event(
            new_records,
            subject_id=subject_id,
            drain_tick_exclusive=int(source_record["source_tick"]) + parameters.drain_ticks - 1,
            forbidden_ids=forbidden_ids,
        )
        if candidate is not None:
            pre_metadata = metadata
            break
    sim.run(until_tick=sim.tick)
    if candidate is None or pre_metadata is None:
        raise ValueError(f"SG-03 admission produced no candidate for seed {seed}")
    schedule_record = next(
        item for item in schedule["position_records"]
        if int(item["tick"]) == int(candidate["event_tick"])
    )
    if int(schedule_record["forced_action"]) != int(Action.MOVE_RESOURCE):
        raise ValueError("SG-03 admission candidate is not a MOVE_RESOURCE step")
    result = {
        "seed": seed,
        "subject_id": subject_id,
        "pre_source_checkpoint": str(pre_checkpoint.resolve()),
        "pre_source_checkpoint_file_sha256": _sha256_file(pre_checkpoint),
        "pre_source_checkpoint_state_sha256": str(pre_metadata["state_sha256"]),
        "pre_source_tick": int(pre_metadata["tick"]),
        "candidate_event": candidate,
        "candidate_context": _context_from_event(candidate),
        "candidate_proposal_core_sha256": _canonical_sha256(_proposal_core(candidate)),
        "candidate_direction_x": float(schedule_record["direction_x"]),
        "admission_event_count": len(events),
        "admission_schedule_audit": schedule,
        "guarded_live_write_before_source": False,
        "common_read_only_history_only": True,
    }
    result["admission_sha256"] = _canonical_sha256(result)
    _write_json(root / "admission_record.json", result)
    return result


def _install_split_schedule(
    sim: Simulation,
    *,
    subject_id: int,
    source_event_tick: int,
    source_direction_x: float,
    post_move_action: Action,
) -> dict[str, Any]:
    original = sim.policy.decide
    audit: dict[str, Any] = {
        "subject_id": int(subject_id),
        "source_event_tick": int(source_event_tick),
        "source_direction_x": float(source_direction_x),
        "post_move_action": int(post_move_action),
        "post_move_action_name": post_move_action.name,
        "override_count": 0,
        "records": [],
    }

    def decide_with_schedule(self: Any, **kwargs: Any) -> Any:
        decision = original(**kwargs)
        tick = int(kwargs["tick"])
        active = np.asarray(kwargs["active"], dtype=np.int32)
        positions = np.flatnonzero(
            sim.entities.primary_subject_id[active] == np.uint64(subject_id)
        )
        if positions.size != 1:
            raise ValueError("SG-03 split subject died or became ambiguous")
        position = int(positions[0])
        if tick == int(source_event_tick):
            phase = "source-replay"
            forced = Action.MOVE_RESOURCE
            direction_x = float(source_direction_x)
            post_step = 0
            move_ordinal = 0
        else:
            post_step = tick - int(source_event_tick)
            if post_step <= 0:
                raise ValueError("SG-03 split schedule invoked before source event")
            if post_step % 2 == 1:
                phase = "post-source-signal"
                forced = Action.SIGNAL
                direction_x = 0.0
                move_ordinal = 0
            else:
                phase = "post-source-move"
                forced = post_move_action
                move_ordinal = post_step // 2
                direction_x = (
                    -float(source_direction_x)
                    if move_ordinal % 2 == 1
                    else float(source_direction_x)
                )
        action_id = int(forced)
        mask = np.asarray(decision.action_mask, dtype=bool)
        if not bool(mask[position, action_id]):
            raise ValueError("SG-03 split scheduled action is masked")
        probability = _softmax_probability(
            decision,
            row=position,
            action=action_id,
            temperature=float(sim.cfg.policy.temperature),
        )
        baseline_action = int(np.asarray(decision.action, dtype=np.int32)[position])
        world_row = int(active[position])
        decision.action[position] = action_id
        decision.probability[position] = np.float32(probability)
        decision.direction_x[position] = np.float32(direction_x)
        decision.direction_y[position] = np.float32(0.0)
        audit["override_count"] += 1
        audit["records"].append(
            {
                "tick": tick,
                "phase": phase,
                "post_source_step": int(post_step),
                "move_ordinal": int(move_ordinal),
                "world_row": world_row,
                "x_before": int(sim.entities.x[world_row]),
                "y_before": int(sim.entities.y[world_row]),
                "baseline_action": baseline_action,
                "forced_action": action_id,
                "forced_probability_under_policy": probability,
                "direction_x": float(direction_x),
                "direction_y": 0.0,
            }
        )
        return decision

    sim.policy.decide = MethodType(decide_with_schedule, sim.policy)
    return audit


def _prepare_split_sim(
    checkpoint: Path,
    output: Path,
    *,
    role: str,
    final_tick: int,
    original_source_tick: int,
    parameters: SG03PreSourceAdmissionParameters,
) -> Simulation:
    sim = Simulation.from_checkpoint(
        checkpoint, output, backend="cpu", until_tick=int(final_tick)
    )
    _set_branch_mode(
        sim,
        role=role,
        final_tick=int(final_tick),
        rollback_after_ticks_override=parameters.temporary_write_ticks,
    )
    _set_branch_runtime_overrides(
        sim,
        association_tie_break_override=None,
        association_candidate_limit_override=None,
        association_coordinate_alignment_mode_override=ASSOCIATION_ALIGNMENT_IDENTITY,
        association_coordinate_alignment_port_override=parameters.alignment_port,
        association_coordinate_alignment_origin_tick_override=int(original_source_tick),
    )
    return sim






def _trace_role_index(trace: Any | None) -> dict[int, dict[str, Any]]:
    if trace is None:
        return {}
    result: dict[int, dict[str, Any]] = {}
    for row, slot in np.argwhere(trace.event_valid).tolist():
        event_id = int(trace.event_id[row, slot])
        result[event_id] = {
            "event_id": event_id,
            "event_tick": int(trace.event_tick[row, slot]),
            "action_id": int(trace.action_id[row, slot]),
            "success": bool(trace.success[row, slot]),
        }
    return result


def _augment_roles_from_index(
    events: list[dict[str, Any]],
    history: dict[int, dict[str, Any]],
) -> None:
    combined = dict(history)
    combined.update(
        {
            int(item["event_id"]): {
                "event_id": int(item["event_id"]),
                "event_tick": int(item["event_tick"]),
                "action_id": int(item["action_id"]),
                "success": bool(item["success"]),
            }
            for item in events
        }
    )
    for event in events:
        roles = []
        ids = event["association"]["selected_event_ids"]
        ticks = event["association"]["selected_event_ticks"]
        delays = event["association"]["selected_delay_ticks"]
        for event_id, event_tick, delay in zip(ids, ticks, delays, strict=True):
            historical = combined.get(int(event_id))
            if historical is None:
                raise ValueError("SG-03 split observer cannot resolve selected history")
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


def _run_split_observed(
    sim: Simulation,
    *,
    output_dir: Path,
    plan: dict[str, Any],
    schedule_audit: dict[str, Any],
    target_subject_id: int,
) -> dict[str, Any]:
    trace = sim.subject_vm.trace_storage
    initial_seen: set[int] = set()
    if trace is not None:
        initial_seen = {
            int(value)
            for value in trace.event_id[trace.event_valid].tolist()
        }
    seen = set(initial_seen)
    initial_role_index = _trace_role_index(trace)
    event_records: list[dict[str, Any]] = []
    ledger_timeline: list[dict[str, Any]] = []
    seen_ledger_states: set[tuple[int, int, int, int]] = set()
    sim.enable_subject_vm_activation_contribution_trace(
        metadata={
            "study": "SG-03-pre-source-admission",
            "observer_role": "post-split-activation-component-audit",
        },
        subject_ids=(int(target_subject_id),),
    )
    while int(sim.tick) < int(plan["final_tick"]):
        pre_tick = int(sim.tick)
        pre_entries = _snapshot_ledger(sim, tick=pre_tick)
        pre_pending = _target_pending(pre_entries, subject_id=target_subject_id)
        sim.step()
        current_tick = int(sim.tick)
        post_entries = _snapshot_ledger(sim, tick=current_tick)
        trace = sim.subject_vm.trace_storage
        if trace is None:
            raise ValueError("SG-03 split branch lacks trace storage")
        for row, slot in np.argwhere(trace.event_valid).tolist():
            event_id = int(trace.event_id[row, slot])
            if event_id in seen:
                continue
            seen.add(event_id)
            event = _capture_event(sim, row=int(row), slot=int(slot))
            if (
                int(event["event_tick"]) == pre_tick
                and int(event["subject_id"]) == int(target_subject_id)
            ):
                event["pre_step_target_pending_count"] = len(pre_pending)
                event["pre_step_target_available"] = len(pre_pending) == 0
                event["post_step_event_ledger_records"] = _event_ledger(
                    post_entries,
                    subject_id=target_subject_id,
                    event_id=event_id,
                )
                event["post_step_ledger_backed"] = bool(
                    event["post_step_event_ledger_records"]
                )
            else:
                event["pre_step_target_pending_count"] = None
                event["pre_step_target_available"] = None
                event["post_step_event_ledger_records"] = []
                event["post_step_ledger_backed"] = False
            event_records.append(event)
        for entry in post_entries:
            key = (
                int(entry["subject_id"]),
                int(entry["event_id"]),
                int(entry["status"]),
                int(entry["observed_tick"]),
            )
            if key not in seen_ledger_states:
                seen_ledger_states.add(key)
                ledger_timeline.append(entry)
    _augment_roles_from_index(event_records, initial_role_index)
    event_records.sort(key=lambda item: (item["event_tick"], item["event_id"]))
    finalization = _finalize_pending_transients_at_export(
        sim, final_tick=int(plan["final_tick"])
    )
    checkpoint = sim.save_full_checkpoint(output_dir / "final.sechk")
    metadata, _ = read_checkpoint_bundle(checkpoint)
    sim.run(until_tick=sim.tick)
    activation_manifest, activation_events = _activation_trace(output_dir)
    return {
        "initial_checkpoint_event_count": len(initial_seen),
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
        "observer_is_read_only": True,
    }


def _event_index(records: list[dict[str, Any]]) -> dict[int, dict[str, Any]]:
    result = {int(item["event_id"]): item for item in records}
    if len(result) != len(records):
        raise ValueError("SG-03 split branch contains duplicate event IDs")
    return result


def _run_split_variant(
    admission: dict[str, Any],
    source_record: dict[str, Any],
    *,
    output_root: Path,
    schedule_name: str,
    move_action: Action,
    role: str,
    parameters: SG03PreSourceAdmissionParameters,
) -> dict[str, Any]:
    seed = int(source_record["seed"])
    root = output_root / f"seed_{seed}" / schedule_name / role
    checkpoint = Path(admission["pre_source_checkpoint"])
    source_tick = int(admission["candidate_event"]["event_tick"])
    final_tick = source_tick + 1 + parameters.post_source_ticks
    plan = {"final_tick": final_tick}
    observed = _prepare_split_sim(
        checkpoint,
        root / "observed",
        role=role,
        final_tick=final_tick,
        original_source_tick=int(source_record["source_tick"]),
        parameters=parameters,
    )
    plain = _prepare_split_sim(
        checkpoint,
        root / "plain",
        role=role,
        final_tick=final_tick,
        original_source_tick=int(source_record["source_tick"]),
        parameters=parameters,
    )
    observed_schedule = _install_split_schedule(
        observed,
        subject_id=int(admission["subject_id"]),
        source_event_tick=source_tick,
        source_direction_x=float(admission["candidate_direction_x"]),
        post_move_action=move_action,
    )
    plain_schedule = _install_split_schedule(
        plain,
        subject_id=int(admission["subject_id"]),
        source_event_tick=source_tick,
        source_direction_x=float(admission["candidate_direction_x"]),
        post_move_action=move_action,
    )
    plain_record = _run_plain(
        plain, output_dir=root / "plain", plan=plan, schedule_audit=plain_schedule
    )
    observed_record = _run_split_observed(
        observed,
        output_dir=root / "observed",
        plan=plan,
        schedule_audit=observed_schedule,
        target_subject_id=int(admission["subject_id"]),
    )
    source_id = int(admission["candidate_event"]["event_id"])
    index = _event_index(observed_record["event_records"])
    replay = index.get(source_id)
    if replay is None:
        raise ValueError(f"SG-03 source replay missing for seed {seed}")
    ledger = [
        item for item in observed_record["ledger_timeline"]
        if int(item["event_id"]) == source_id
        and int(item["subject_id"]) == int(admission["subject_id"])
    ]
    result = {
        "seed": seed,
        "schedule": schedule_name,
        "post_move_action": int(move_action),
        "role": role,
        "pre_source_checkpoint_state_sha256": admission[
            "pre_source_checkpoint_state_sha256"
        ],
        "probe_source_event_id": source_id,
        "probe_source_core_sha256": admission["candidate_proposal_core_sha256"],
        "replay_source_event": replay,
        "replay_source_core_sha256": _canonical_sha256(_proposal_core(replay)),
        "source_replay_exact": _proposal_core(replay)
        == _proposal_core(admission["candidate_event"]),
        "source_ledger_records": ledger,
        "plain": plain_record,
        "observed": observed_record,
        "observer_final_state_exact": plain_record["final_checkpoint_state_sha256"]
        == observed_record["final_checkpoint_state_sha256"],
        "input_schedule_plain_observed_exact": plain_schedule["records"]
        == observed_schedule["records"],
    }
    result["branch_sha256"] = _canonical_sha256(result)
    _write_json(root / "branch_record.json", result)
    return result


def _run_seed(
    source_record: dict[str, Any],
    *,
    output_root: str,
    registry_record: dict[str, Any],
    forbidden_ids: tuple[int, ...],
    parameters: SG03PreSourceAdmissionParameters,
) -> dict[str, Any]:
    root = Path(output_root)
    admission = _run_admission_probe(
        source_record,
        output_root=root,
        registry_record=registry_record,
        forbidden_ids=set(int(value) for value in forbidden_ids),
        parameters=parameters,
    )
    branches: dict[str, dict[str, Any]] = {}
    for schedule_name, action in (
        ("matched-move-resource", Action.MOVE_RESOURCE),
        ("disjoint-move-social", Action.MOVE_SOCIAL),
    ):
        branches[schedule_name] = {}
        for role in ("guarded-live", "read-only-control"):
            branches[schedule_name][role] = _run_split_variant(
                admission,
                source_record,
                output_root=root,
                schedule_name=schedule_name,
                move_action=action,
                role=role,
                parameters=parameters,
            )
    record = {
        "seed": int(source_record["seed"]),
        "source_record": source_record,
        "admission": admission,
        "branches": branches,
    }
    record["seed_record_sha256"] = _canonical_sha256(record)
    _write_json(root / f"seed_{int(source_record['seed'])}" / "seed_record.json", record)
    return record


def run_sg03_pre_source_admission_study(
    *,
    registry_path: str | Path,
    output_dir: str | Path,
    parameters: SG03PreSourceAdmissionParameters = SG03PreSourceAdmissionParameters(),
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    registry_file = Path(registry_path).expanduser().resolve()
    registry = _load_json(registry_file)
    _validate_registry(registry)
    config_path = Path(registry["source_generation"]["config"]).resolve()
    if _sha256_file(config_path) != registry["source_generation"]["config_file_sha256"]:
        raise ValueError("SG-03 pre-source config checksum mismatch")
    root = Path(output_dir).expanduser().resolve()
    if root.exists():
        if not overwrite:
            raise FileExistsError(root)
        shutil.rmtree(root)
    root.mkdir(parents=True)
    seeds = tuple(int(item["seed"]) for item in registry["source_records"])
    record_by_seed = {int(item["seed"]): item for item in registry["source_records"]}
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
        sources = {seed: futures[seed].result() for seed in seeds}
    with ProcessPoolExecutor(max_workers=min(parameters.max_workers, len(seeds))) as pool:
        futures = {
            seed: pool.submit(
                _run_seed,
                sources[seed],
                output_root=str(root),
                registry_record=record_by_seed[seed],
                forbidden_ids=tuple(registry["forbidden_prior_source_event_ids"]),
                parameters=parameters,
            )
            for seed in seeds
        }
        seed_records = [futures[seed].result() for seed in seeds]
    report: dict[str, Any] = {
        "schema": SG03_PRE_SOURCE_ADMISSION_STUDY_SCHEMA,
        "project_version": __version__,
        "registry": str(registry_file),
        "registry_sha256": registry["registry_sha256"],
        "parameters": asdict(parameters),
        "source_count": len(seed_records),
        "admission_probe_count": len(seed_records),
        "split_branch_count": len(seed_records) * 4,
        "plain_replay_count": len(seed_records) * 4,
        "seed_records": sorted(seed_records, key=lambda item: item["seed"]),
        "runtime_semantics_changed": False,
        "guarded_live_write_before_source": False,
        "automatic_persistence_authorized": False,
        "permanent_retention_authorized": False,
        "natural_ecology_claim_authorized": False,
    }
    report["study_sha256"] = _canonical_sha256(report)
    _write_json(root / "study_report.json", report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--registry", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--max-workers", type=int, default=3)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    report = run_sg03_pre_source_admission_study(
        registry_path=args.registry,
        output_dir=args.output,
        parameters=SG03PreSourceAdmissionParameters(max_workers=args.max_workers),
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": report["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
