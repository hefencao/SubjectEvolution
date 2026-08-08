"""SG-09 read-only audit of upstream temporary-write proposal formation.

The study deterministically rebuilds the four Stage-3C-42 source checkpoints,
replays the frozen aligned/cyclic-donor and 3/6-tick exposure branches, and
reads already-existing Subject VM trace storage after each tick.  No runtime
hook, graph update rule, sampling rule, score, retention policy, or value
semantic is introduced.

The exported chain is:

    delayed association -> objective-fact contrast -> modulation vector
    -> exact target binding -> bounded update -> shadow transaction
    -> guarded live write / read-only reservation

The 40 target mode-events and their expected active write identities are frozen
from the Stage-3C-42 formal fixture before this study runs.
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
from ..cfg import load_config
from ..runtime.sim import Simulation
from ..subject_vm.association import (
    ASSOCIATION_REASON_NAMES,
    select_delayed_association_candidate,
)
from ..subject_vm.binding import BINDING_REASON_NAMES
from ..subject_vm.config import (
    SUBJECT_VM_MODULATION_FACT_WIDTH,
    SUBJECT_VM_MODULATION_TARGET_NAMES,
    SUBJECT_VM_MODULATION_TARGET_WIDTH,
)
from ..subject_vm.live_write import (
    LIVE_WRITE_REASON_NAMES,
    LIVE_WRITE_STATUS_CONTROL_PENDING,
    LIVE_WRITE_STATUS_CONTROL_RELEASED,
    LIVE_WRITE_STATUS_PENDING,
    LIVE_WRITE_STATUS_ROLLED_BACK,
    LIVE_WRITE_STATUS_ROLLBACK_FAILED,
)
from ..subject_vm.modulation import (
    MODULATION_REASON_NAMES,
    modulation_control_ports,
    objective_fact_vector,
)
from ..subject_vm.trace import (
    ASSOCIATION_ALIGNMENT_CYCLIC_DONOR,
    ASSOCIATION_ALIGNMENT_IDENTITY,
)
from ..subject_vm.transaction import TRANSACTION_REASON_NAMES
from ..subject_vm.update_safety import UPDATE_REASON_NAMES
from .subject_vm_short_paired_study import (
    _assert_quiescent_runtime,
    _canonical_sha256,
    _sha256_file,
    _source_config,
    _write_json,
    prime_fixed_bootstrap_graph,
)

SG09_PROPOSAL_FORMATION_STUDY_SCHEMA = (
    "se-subject-vm-sg09-proposal-formation-study-v1"
)
SG09_BRANCH_RECORD_SCHEMA = "se-subject-vm-sg09-proposal-formation-branch-v1"
SG09_SOURCE_RECORD_SCHEMA = "se-subject-vm-sg09-proposal-formation-source-v1"

EDGE_FAMILY_INDEX = SUBJECT_VM_MODULATION_TARGET_NAMES.index("edge-forward-gate")
_STATUS_NAMES = {
    0: "empty",
    int(LIVE_WRITE_STATUS_PENDING): "guarded-live-pending",
    int(LIVE_WRITE_STATUS_ROLLED_BACK): "guarded-live-rolled-back",
    int(LIVE_WRITE_STATUS_ROLLBACK_FAILED): "rollback-failed",
    int(LIVE_WRITE_STATUS_CONTROL_PENDING): "read-only-control-pending",
    int(LIVE_WRITE_STATUS_CONTROL_RELEASED): "read-only-control-released",
}


@dataclass(frozen=True)
class SG09Parameters:
    source_ticks: int = 2
    horizon_ticks: int = 11
    bootstrap_subjects: int = 16
    alignment_port: int = 30
    backend: str = "auto"
    max_workers: int = 4

    def validate(self) -> None:
        if self.source_ticks != 2 or self.horizon_ticks != 11:
            raise ValueError("SG-09 must preserve the frozen Stage-3C source/horizon")
        if self.bootstrap_subjects != 16 or self.alignment_port != 30:
            raise ValueError("SG-09 bootstrap/alignment contract changed")
        if self.backend not in {"cpu", "auto"}:
            raise ValueError("SG-09 supports CPU or auto")
        if not 1 <= int(self.max_workers) <= 8:
            raise ValueError("SG-09 max_workers must be in [1, 8]")


def _load_json(path: str | Path) -> dict[str, Any]:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def _validate_registry(payload: dict[str, Any]) -> None:
    if payload.get("schema") != "se-subject-vm-sg09-proposal-formation-targets-v1":
        raise ValueError("unsupported SG-09 target registry")
    recorded = str(payload.get("registry_sha256", ""))
    unsigned = dict(payload)
    unsigned.pop("registry_sha256", None)
    if not recorded or recorded != _canonical_sha256(unsigned):
        raise ValueError("SG-09 target registry checksum mismatch")
    if int(payload.get("target_mode_event_count", -1)) != 40:
        raise ValueError("SG-09 requires the 40 frozen Stage-3C-42 mode-events")
    if bool(payload.get("selection_changed_after_sg09_observation")):
        raise ValueError("SG-09 target selection must be frozen before observation")


def _prepare_source_task(
    *,
    config_path: str,
    seed: int,
    output_root: str,
    parameters: SG09Parameters,
) -> dict[str, Any]:
    root = Path(output_root)
    base_cfg = load_config(config_path)
    cfg = _source_config(base_cfg, seed=int(seed), source_ticks=parameters.source_ticks)
    source_root = root / f"seed_{seed}" / "source"
    sim = Simulation(cfg, source_root, backend="cpu")
    for _ in range(parameters.source_ticks):
        sim.step()
    _assert_quiescent_runtime(sim)
    lineage = prime_fixed_bootstrap_graph(
        sim,
        bootstrap_subjects=parameters.bootstrap_subjects,
        target_family="edge_forward_gate",
        edge_carrier_enabled=True,
        node0_visible_readout_enabled=False,
        readout_input_port=11,
        second_readout_input_port=7,
    )
    _assert_quiescent_runtime(sim)
    checkpoint = sim.save_full_checkpoint(source_root / "source_quiescent.sechk")
    metadata, _ = read_checkpoint_bundle(checkpoint)
    sim.run(until_tick=sim.tick)
    return {
        "schema": SG09_SOURCE_RECORD_SCHEMA,
        "seed": int(seed),
        "source_checkpoint": str(Path(checkpoint).resolve()),
        "source_checkpoint_file_sha256": _sha256_file(checkpoint),
        "source_checkpoint_state_sha256": str(metadata["state_sha256"]),
        "source_checkpoint_config_sha256": str(metadata["config_sha256"]),
        "source_tick": int(metadata["tick"]),
        "bootstrap_lineage": lineage,
    }


def _facts(trace: Any, row: int, slot: int) -> np.ndarray:
    return objective_fact_vector(
        objective_delta=trace.objective_delta[row, slot],
        resource_delta=trace.resolution_resource_delta[row, slot],
        internal_resource_delta=trace.resolution_internal_resource_delta[row, slot],
        energy_cost=float(trace.resolution_energy_cost[row, slot]),
    )


def _find_event_slot(trace: Any, row: int, event_id: int, event_tick: int) -> int | None:
    matches = np.flatnonzero(
        trace.event_valid[row]
        & (trace.event_id[row] == np.uint64(event_id))
        & (trace.event_tick[row] == int(event_tick))
    )
    if matches.size != 1:
        return None
    return int(matches[0])


def _ledger_entries(ledger: Any, *, row: int, event_id: int | None = None) -> list[dict[str, Any]]:
    valid = np.asarray(ledger.entry_valid[row], dtype=bool).copy()
    if event_id is not None:
        valid &= ledger.event_id[row] == np.uint64(event_id)
    records: list[dict[str, Any]] = []
    for slot in np.flatnonzero(valid).tolist():
        families = []
        for family in np.flatnonzero(ledger.family_applied[row, slot]).tolist():
            families.append(
                {
                    "family_index": int(family),
                    "family_name": SUBJECT_VM_MODULATION_TARGET_NAMES[family],
                    "target_kind": int(ledger.target_kind[row, slot, family]),
                    "target_index": int(ledger.target_index[row, slot, family]),
                    "target_id": int(ledger.target_id[row, slot, family]),
                    "pre_value": float(ledger.pre_value[row, slot, family]),
                    "post_value": float(ledger.post_value[row, slot, family]),
                }
            )
        records.append(
            {
                "ledger_slot": int(slot),
                "event_id": int(ledger.event_id[row, slot]),
                "status": int(ledger.status[row, slot]),
                "status_name": _STATUS_NAMES.get(
                    int(ledger.status[row, slot]), f"unknown-{int(ledger.status[row, slot])}"
                ),
                "applied_tick": int(ledger.applied_tick[row, slot]),
                "rollback_due_tick": int(ledger.rollback_due_tick[row, slot]),
                "commit_cost_units": int(ledger.commit_cost_units[row, slot]),
                "rollback_cost_units": int(ledger.rollback_cost_units[row, slot]),
                "families": families,
            }
        )
    return records


def _decode_names(values: np.ndarray, names: tuple[str, ...]) -> list[str]:
    return [names[int(value)] for value in np.asarray(values).tolist()]


def _capture_event(sim: Simulation, *, row: int, slot: int) -> dict[str, Any]:
    trace = sim.subject_vm.trace_storage
    ledger = sim.subject_vm.live_write_ledger
    if trace is None or ledger is None:
        raise ValueError("SG-09 requires trace and live-write ledgers")
    event_id = int(trace.event_id[row, slot])
    event_tick = int(trace.event_tick[row, slot])
    token = np.asarray(trace.thought_token[row, slot], dtype=np.float64)

    association = select_delayed_association_candidate(
        cfg=trace.cfg.association,
        tie_break=trace.association_tie_break,
        candidate_limit=trace.association_candidate_limit,
        current_tick=event_tick,
        current_token=np.asarray(trace.thought_token[row, slot], dtype=np.float32),
        event_valid=trace.event_valid[row],
        event_ids=trace.event_id[row],
        event_ticks=trace.event_tick[row],
        historical_tokens=trace.thought_token[row],
        excluded_slot=slot,
        excluded_token_ports=modulation_control_ports(trace.cfg.modulation),
    )
    stored_assigned = bool(trace.association_assigned[row, slot])
    if association.assigned != stored_assigned:
        raise ValueError("SG-09 association reconstruction assigned mismatch")
    if association.assigned:
        if int(trace.associated_event_id[row, slot]) != association.associated_event_id:
            raise ValueError("SG-09 association event identity mismatch")
        if int(trace.associated_event_tick[row, slot]) != association.associated_event_tick:
            raise ValueError("SG-09 association event tick mismatch")

    current_facts = _facts(trace, row, slot)
    selected_facts: list[np.ndarray] = []
    selected_ids = list(association.selected_event_ids)
    selected_ticks = list(association.selected_event_ticks)
    for selected_id, selected_tick in zip(selected_ids, selected_ticks, strict=True):
        historical_slot = _find_event_slot(trace, row, selected_id, selected_tick)
        if historical_slot is not None:
            selected_facts.append(_facts(trace, row, historical_slot))
    historical_facts = (
        np.mean(np.stack(selected_facts, axis=0), axis=0, dtype=np.float64)
        if selected_facts and len(selected_facts) == len(selected_ids)
        else None
    )

    fact_start = int(trace.cfg.modulation.fact_weight_start_port)
    target_start = int(trace.cfg.modulation.target_weight_start_port)
    fact_weights = token[fact_start : fact_start + SUBJECT_VM_MODULATION_FACT_WIDTH]
    target_weights = token[
        target_start : target_start + SUBJECT_VM_MODULATION_TARGET_WIDTH
    ]
    fact_norm = float(np.linalg.norm(fact_weights))
    target_norm = float(np.linalg.norm(target_weights))
    contrast = (
        current_facts - historical_facts
        if historical_facts is not None
        else np.zeros_like(current_facts)
    )
    contrast_norm = float(np.linalg.norm(contrast))
    components = np.zeros_like(contrast)
    reconstructed_signal = 0.0
    if fact_norm > 0.0 and contrast_norm > 0.0:
        components = (fact_weights / fact_norm) * (contrast / contrast_norm)
        reconstructed_signal = float(np.sum(components))

    modulation_vector = np.asarray(trace.modulation_vector[row, slot], dtype=np.float64)
    predicted_vector = np.zeros(SUBJECT_VM_MODULATION_TARGET_WIDTH, dtype=np.float64)
    if target_norm > 0.0 and bool(trace.modulation_proposed[row, slot]):
        predicted_vector = np.clip(
            float(trace.modulation_signal[row, slot]) * target_weights / target_norm,
            -float(trace.cfg.modulation.proposal_clip),
            float(trace.cfg.modulation.proposal_clip),
        )
    vector_error = float(np.max(np.abs(predicted_vector - modulation_vector)))

    family = EDGE_FAMILY_INDEX
    raw_reconstructed = float(
        trace.binding_family_proposal[row, slot, family]
        * trace.binding_eligibility_value[row, slot, family]
        * trace.cfg.update_safety.step_scale
    )
    raw_error = abs(raw_reconstructed - float(trace.update_raw_delta[row, slot, family]))

    return {
        "event_id": event_id,
        "event_tick": event_tick,
        "row": int(row),
        "entity_id": int(trace.entity_id[row, slot]),
        "subject_id": int(trace.subject_id[row, slot]),
        "action_id": int(trace.action_id[row, slot]),
        "success": bool(trace.success[row, slot]),
        "sampled_probability": float(trace.sampled_probability[row, slot]),
        "thought_token": [float(value) for value in token.tolist()],
        "current_objective_facts": [float(value) for value in current_facts.tolist()],
        "association": {
            "requested": bool(trace.association_requested[row, slot]),
            "assigned": stored_assigned,
            "reason": ASSOCIATION_REASON_NAMES[int(trace.association_reason[row, slot])],
            "selected_event_ids": [int(value) for value in selected_ids],
            "selected_event_ticks": [int(value) for value in selected_ticks],
            "selected_delay_ticks": [int(value) for value in association.selected_delay_ticks],
            "selected_similarities": [float(value) for value in association.selected_similarities],
            "evaluated_candidate_count": int(association.evaluated_candidate_count),
            "above_threshold_candidate_count": int(association.above_threshold_candidate_count),
            "historical_facts_available": historical_facts is not None,
        },
        "historical_objective_facts": (
            None
            if historical_facts is None
            else [float(value) for value in historical_facts.tolist()]
        ),
        "fact_contrast": [float(value) for value in contrast.tolist()],
        "modulation": {
            "requested": bool(trace.modulation_requested[row, slot]),
            "proposed": bool(trace.modulation_proposed[row, slot]),
            "reason": MODULATION_REASON_NAMES[int(trace.modulation_reason[row, slot])],
            "signal": float(trace.modulation_signal[row, slot]),
            "reconstructed_signal": reconstructed_signal,
            "signal_component_by_fact": [float(value) for value in components.tolist()],
            "fact_weights": [float(value) for value in fact_weights.tolist()],
            "target_weights": [float(value) for value in target_weights.tolist()],
            "vector": [float(value) for value in modulation_vector.tolist()],
            "maximum_vector_reconstruction_error": vector_error,
        },
        "edge_forward_gate_chain": {
            "family_index": family,
            "family_proposal": float(trace.binding_family_proposal[row, slot, family]),
            "binding_requested": bool(trace.binding_requested[row, slot]),
            "family_bound": bool(trace.binding_family_bound[row, slot, family]),
            "binding_reason": BINDING_REASON_NAMES[int(trace.binding_reason[row, slot, family])],
            "target_kind": int(trace.binding_target_kind[row, slot, family]),
            "target_index": int(trace.binding_target_index[row, slot, family]),
            "target_id": int(trace.binding_target_id[row, slot, family]),
            "eligibility_value": float(trace.binding_eligibility_value[row, slot, family]),
            "eligibility_age": int(trace.binding_eligibility_age[row, slot, family]),
            "update_requested": bool(trace.update_requested[row, slot]),
            "update_proposed": bool(trace.update_family_proposed[row, slot, family]),
            "update_reason": UPDATE_REASON_NAMES[int(trace.update_reason[row, slot, family])],
            "expected_parameter_value": float(trace.update_expected_parameter_value[row, slot, family]),
            "raw_delta": float(trace.update_raw_delta[row, slot, family]),
            "bounded_delta": float(trace.update_bounded_delta[row, slot, family]),
            "projected_parameter_value": float(trace.update_projected_parameter_value[row, slot, family]),
            "family_clip_applied": bool(trace.update_family_clip_applied[row, slot, family]),
            "parameter_bound_applied": bool(trace.update_parameter_bound_applied[row, slot, family]),
            "event_budget_scale": float(trace.update_event_budget_scale[row, slot]),
            "maximum_raw_delta_reconstruction_error": float(raw_error),
            "transaction_requested": bool(trace.transaction_requested[row, slot]),
            "transaction_prepared": bool(trace.transaction_family_prepared[row, slot, family]),
            "transaction_reason": TRANSACTION_REASON_NAMES[int(trace.transaction_reason[row, slot, family])],
            "transaction_cas_match": bool(trace.transaction_cas_match[row, slot, family]),
        },
        "live_write_entries_at_event": _ledger_entries(
            ledger, row=row, event_id=event_id
        ),
    }


def _target_records_for_branch(
    registry: dict[str, Any], *, seed: int, mode: str
) -> list[dict[str, Any]]:
    return [
        item
        for item in registry["target_mode_events"]
        if int(item["seed"]) == int(seed) and str(item["mode"]) == str(mode)
    ]


def _run_role(
    sim: Simulation,
    *,
    role: str,
    plan: dict[str, Any],
    output_dir: Path,
    seed: int,
    panel: str,
    condition: str,
    mode: str,
    registry: dict[str, Any],
) -> dict[str, Any]:
    manifest = _branch_manifest(plan, role)
    if config_sha256(sim.cfg) != manifest["config_sha256"]:
        raise ValueError("SG-09 branch configuration identity mismatch")
    sim.checkpoint_lineage.append(
        {
            "schema": "se-subject-vm-sg09-proposal-formation-branch-lineage-v1",
            "branch_id": manifest["branch_id"],
            "branch_role": role,
            "source_checkpoint_state_sha256": manifest[
                "source_checkpoint_state_sha256"
            ],
            "paired_evaluation_plan_sha256": manifest["plan_sha256"],
        }
    )
    seen: set[int] = set()
    event_records: list[dict[str, Any]] = []
    target_lookup = {
        int(item["target_event_id"]): item
        for item in _target_records_for_branch(registry, seed=seed, mode=mode)
    }
    target_captures: list[dict[str, Any]] = []
    write_history: list[dict[str, Any]] = []
    while int(sim.tick) < int(plan["final_tick"]):
        sim.step()
        trace = sim.subject_vm.trace_storage
        ledger = sim.subject_vm.live_write_ledger
        if trace is None or ledger is None:
            raise ValueError("SG-09 branch lacks runtime ledgers")
        for row, slot in np.argwhere(trace.event_valid).tolist():
            event_id = int(trace.event_id[row, slot])
            if event_id in seen:
                continue
            seen.add(event_id)
            record = _capture_event(sim, row=int(row), slot=int(slot))
            event_records.append(record)
            for entry in record["live_write_entries_at_event"]:
                history_entry = dict(entry)
                history_entry["source_subject_id"] = int(record["subject_id"])
                history_entry["source_row"] = int(record["row"])
                write_history.append(history_entry)
            frozen = target_lookup.get(event_id)
            if frozen is not None:
                pending = []
                for entry in write_history:
                    if (
                        int(entry["source_subject_id"]) == int(record["subject_id"])
                        and int(entry["applied_tick"]) <= int(record["event_tick"])
                        < int(entry["rollback_due_tick"])
                    ):
                        pending.append(entry)
                target_captures.append(
                    {
                        "target_event_id": event_id,
                        "target_tick": int(record["event_tick"]),
                        "subject_id": int(record["subject_id"]),
                        "frozen_action_crossing": bool(
                            frozen["frozen_action_crossing"]
                        ),
                        "active_writes": pending,
                    }
                )

    finalization = _finalize_pending_transients_at_export(
        sim, final_tick=int(plan["final_tick"])
    )
    checkpoint = sim.save_full_checkpoint(output_dir / "final.sechk")
    metadata, _ = read_checkpoint_bundle(checkpoint)
    if len(target_captures) != 5:
        raise ValueError("SG-09 did not reproduce all five frozen target events")
    record: dict[str, Any] = {
        "schema": SG09_BRANCH_RECORD_SCHEMA,
        "project_version": __version__,
        "panel": panel,
        "seed": int(seed),
        "condition": condition,
        "mode": mode,
        "role": role,
        "plan_sha256": plan["plan_sha256"],
        "branch_id": manifest["branch_id"],
        "source_checkpoint_state_sha256": manifest[
            "source_checkpoint_state_sha256"
        ],
        "final_checkpoint": str(Path(checkpoint).resolve()),
        "final_checkpoint_file_sha256": _sha256_file(checkpoint),
        "final_checkpoint_state_sha256": str(metadata["state_sha256"]),
        "event_records": sorted(
            event_records, key=lambda item: (item["event_tick"], item["event_id"])
        ),
        "target_captures": sorted(
            target_captures, key=lambda item: (item["target_tick"], item["target_event_id"])
        ),
        "transient_finalization": finalization,
        "observer_is_post_step_read_only": True,
        "runtime_hook_added": False,
    }
    record["record_sha256"] = _canonical_sha256(record)
    _write_json(output_dir / "branch_record.json", record)
    return record


def _run_pair_task(
    *,
    source_record: dict[str, Any],
    output_root: str,
    panel: str,
    condition: str,
    exposure: int,
    mode: str,
    runtime_mode: str,
    registry: dict[str, Any],
    parameters: SG09Parameters,
) -> dict[str, Any]:
    source = Path(source_record["source_checkpoint"])
    seed = int(source_record["seed"])
    root = Path(output_root) / panel / f"seed_{seed}" / condition / mode
    plan = build_plan(
        source,
        horizon_ticks=parameters.horizon_ticks,
        finalize_pending_transients_at_export=True,
        rollback_after_ticks_override=int(exposure),
        association_coordinate_alignment_mode_override=runtime_mode,
        association_coordinate_alignment_port_override=parameters.alignment_port,
        association_coordinate_alignment_origin_tick_override=int(
            source_record["source_tick"]
        ),
    )
    _write_json(root / "paired_plan.json", plan)
    control = Simulation.from_checkpoint(
        source, root / "read_only_control", backend="cpu", until_tick=plan["final_tick"]
    )
    _set_branch_mode(
        control,
        role="read-only-control",
        final_tick=int(plan["final_tick"]),
        rollback_after_ticks_override=int(exposure),
    )
    live = control.clone(root / "guarded_live")
    _set_branch_mode(
        live,
        role="guarded-live",
        final_tick=int(plan["final_tick"]),
        rollback_after_ticks_override=int(exposure),
    )
    for sim in (control, live):
        _set_branch_runtime_overrides(
            sim,
            association_tie_break_override=None,
            association_candidate_limit_override=None,
            association_coordinate_alignment_mode_override=runtime_mode,
            association_coordinate_alignment_port_override=parameters.alignment_port,
            association_coordinate_alignment_origin_tick_override=int(
                source_record["source_tick"]
            ),
        )
    control_record = _run_role(
        control,
        role="read-only-control",
        plan=plan,
        output_dir=root / "read_only_control",
        seed=seed,
        panel=panel,
        condition=condition,
        mode=mode,
        registry=registry,
    )
    live_record = _run_role(
        live,
        role="guarded-live",
        plan=plan,
        output_dir=root / "guarded_live",
        seed=seed,
        panel=panel,
        condition=condition,
        mode=mode,
        registry=registry,
    )
    result = {
        "panel": panel,
        "seed": seed,
        "condition": condition,
        "exposure_ticks": int(exposure),
        "mode": mode,
        "runtime_mode": runtime_mode,
        "plan": str((root / "paired_plan.json").resolve()),
        "plan_sha256": plan["plan_sha256"],
        "branches": {
            "read-only-control": control_record,
            "guarded-live": live_record,
        },
    }
    result["pair_sha256"] = _canonical_sha256(result)
    _write_json(root / "pair_record.json", result)
    return result


def run_sg09_proposal_formation_study(
    *,
    target_registry: str | Path,
    output_dir: str | Path,
    parameters: SG09Parameters = SG09Parameters(),
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    registry_path = Path(target_registry).expanduser().resolve()
    registry = _load_json(registry_path)
    _validate_registry(registry)
    config_path = Path(registry["source_generation"]["config"]).resolve()
    if _sha256_file(config_path) != registry["source_generation"]["config_file_sha256"]:
        raise ValueError("SG-09 source configuration checksum mismatch")
    root = Path(output_dir).expanduser().resolve()
    if root.exists():
        if not overwrite:
            raise FileExistsError(root)
        shutil.rmtree(root)
    root.mkdir(parents=True)

    seeds = tuple(int(value) for value in registry["source_seeds"])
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

    panel_by_seed = {
        int(item["seed"]): str(item["panel"])
        for item in registry["target_mode_events"]
    }
    conditions = registry["branch_contract"]["conditions"]
    mode_map = {
        "aligned": ASSOCIATION_ALIGNMENT_IDENTITY,
        "alignment-ablated": ASSOCIATION_ALIGNMENT_CYCLIC_DONOR,
    }
    tasks = []
    for seed in seeds:
        for condition, exposure in conditions.items():
            for mode, runtime_mode in mode_map.items():
                tasks.append((seed, condition, int(exposure), mode, runtime_mode))
    pair_records: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=parameters.max_workers) as pool:
        futures = [
            pool.submit(
                _run_pair_task,
                source_record=source_records[seed],
                output_root=str(root),
                panel=panel_by_seed[seed],
                condition=condition,
                exposure=exposure,
                mode=mode,
                runtime_mode=runtime_mode,
                registry=registry,
                parameters=parameters,
            )
            for seed, condition, exposure, mode, runtime_mode in tasks
        ]
        for future in futures:
            pair_records.append(future.result())

    payload: dict[str, Any] = {
        "schema": SG09_PROPOSAL_FORMATION_STUDY_SCHEMA,
        "project_version": __version__,
        "parameters": asdict(parameters),
        "target_registry": str(registry_path),
        "target_registry_sha256": registry["registry_sha256"],
        "source_config": str(config_path),
        "source_config_file_sha256": _sha256_file(config_path),
        "source_records": [source_records[seed] for seed in seeds],
        "pair_records": sorted(
            pair_records,
            key=lambda item: (item["seed"], item["condition"], item["mode"]),
        ),
        "source_count": len(seeds),
        "pair_count": len(pair_records),
        "branch_count": len(pair_records) * 2,
        "target_mode_event_count": int(registry["target_mode_event_count"]),
        "observer_is_post_step_read_only": True,
        "runtime_hook_added": False,
        "runtime_semantics_changed": False,
        "random_stream_changed": False,
        "proposal_or_write_rule_changed": False,
        "automatic_keep_or_revert_authorized": False,
        "permanent_retention_authorized": False,
        "value_or_fitness_claim_authorized": False,
    }
    payload["study_sha256"] = _canonical_sha256(payload)
    _write_json(root / "study_report.json", payload)
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(
        description="运行 SG-09 REST temporary-write proposal formation 只读审计。"
    )
    parser.add_argument("--target-registry", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--backend", choices=("cpu", "auto"), default="auto")
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    result = run_sg09_proposal_formation_study(
        target_registry=args.target_registry,
        output_dir=args.output,
        parameters=SG09Parameters(
            backend=args.backend,
            max_workers=int(args.max_workers),
        ),
        overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": result["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
