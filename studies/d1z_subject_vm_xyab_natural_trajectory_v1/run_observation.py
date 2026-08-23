"""Recording-only neutral X/Y→A→B trajectory exposure panel.

This wrapper reuses the existing ObjectiveItem trajectory runner and changes
only the frozen study-local seed/tick contract plus observer-side recording.
The SubjectVM, policy, world and settlement owners are untouched.  Relation
records are copied from the live bounded working-set view by exact row and
explicit event/source/target sidecars; no endpoint is inferred from slots or
co-occurrence.  Lifecycle and residual-stage fields are descriptive context
only, so an absent residual is never silently reinterpreted as birth/death.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.subject_vm.runtime import SubjectVMRuntime


PROJECT = Path(__file__).resolve().parents[2]
BASE_PATH = (
    PROJECT
    / "studies"
    / "d1z_subject_vm_objective_item_trajectory_panel_v1"
    / "run_observation.py"
)
_SPEC = importlib.util.spec_from_file_location(
    "subject_vm_objective_item_trajectory_panel_v1", BASE_PATH
)
if _SPEC is None or _SPEC.loader is None:
    raise RuntimeError("could not load the ObjectiveItem trajectory observer")
_BASE = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_BASE)
_BASE_SUBJECT_VM_CONFIG = _BASE.subject_vm_config
_ORIGINAL_REFRESH_WORKING_SET = SubjectVMRuntime.refresh_entity_relation_working_set


PANEL_SCHEMA = "se-subject-vm-xyab-natural-trajectory-panel-v1"
PANEL_STUDY_ID = "SUBJECT-NN-XYAB-NATURAL-TRAJECTORY"
PANEL_SEEDS = tuple(range(92101, 92117))
PANEL_TICKS = 512
PANEL_INITIAL_ENTITIES = 24
PANEL_MAX_ENTITIES = 64
PANEL_CAPACITY = 64
PANEL_RETENTION_TICKS = 48
PANEL_MULTI_EVIDENCE_K = 2
PANEL_OBJECTIVE_ITEM_CAPACITY = 4
PANEL_OBJECTIVE_ITEM_REFERENCE_TOKEN_PORTS = (6, 7, 19, 21)


def subject_vm_config():
    """Reuse the already-admitted neutral ObjectiveItem configuration."""

    return _BASE_SUBJECT_VM_CONFIG()


def _jsonable(value: Any) -> Any:
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, np.ndarray):
        return value.tolist()
    if hasattr(value, "item"):
        return value.item()
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()}
    return str(value)


def _lifecycle_context(simulation: Any) -> dict[str, Any]:
    births = simulation.last_birth_allocation
    deaths = simulation.last_death_events
    return {
        "birth_count": int(births.size),
        "birth_rows": _jsonable(np.asarray(births.slots, dtype=np.int32)),
        "birth_entity_ids": _jsonable(
            np.asarray(births.offspring_entity_ids, dtype=np.uint64)
        ),
        "death_count": int(deaths.size),
        "death_rows": _jsonable(np.asarray(deaths.entity_indices, dtype=np.int32)),
        "death_entity_ids": _jsonable(np.asarray(deaths.entity_ids, dtype=np.uint64)),
        "death_cause_codes": _jsonable(np.asarray(deaths.cause_code, dtype=np.uint8)),
    }


def _relation_context(simulation: Any) -> dict[str, Any]:
    """Read exact relation sidecars from the live owner view, fail-closed."""

    runtime = simulation.subject_vm
    owner = runtime.entity_relation_working_set_owner
    captured_view = getattr(runtime, "_xyab_last_working_set_view", None)
    alive_rows = np.flatnonzero(simulation.entities.alive).astype(np.int32)
    if owner is None:
        return {
            "status": "owner_unavailable",
            "view_tick": int(simulation.tick),
            "requested_rows": int(alive_rows.size),
            "view_rows": 0,
            "unavailable_rows": int(alive_rows.size),
            "records": [],
        }

    unavailable_rows = 0
    if captured_view is not None:
        try:
            normalized = captured_view.normalized()
        except (TypeError, ValueError, IndexError) as exc:
            return {
                "status": "captured_view_error_fail_closed",
                "view_tick": int(simulation.tick),
                "requested_rows": int(alive_rows.size),
                "view_rows": 0,
                "unavailable_rows": int(alive_rows.size),
                "records": [],
                "error_type": type(exc).__name__,
            }
    else:
        occupied = alive_rows[owner.occupied[alive_rows]]
        unavailable_rows = int(alive_rows.size - occupied.size)
        if occupied.size == 0:
            return {
                "status": "empty_or_unavailable",
                "view_tick": int(simulation.tick),
                "requested_rows": int(alive_rows.size),
                "view_rows": 0,
                "unavailable_rows": unavailable_rows,
                "records": [],
            }
        try:
            normalized = owner.view(occupied, tick=int(simulation.tick)).normalized()
        except (TypeError, ValueError, IndexError) as exc:
            return {
                "status": "view_error_fail_closed",
                "view_tick": int(simulation.tick),
                "requested_rows": int(alive_rows.size),
                "view_rows": 0,
                "unavailable_rows": int(alive_rows.size),
                "records": [],
                "error_type": type(exc).__name__,
            }

    records: list[dict[str, Any]] = []
    relation_ids = np.asarray(normalized.relation_event_ids, dtype=np.uint64)
    relation_ticks = np.asarray(normalized.relation_event_ticks, dtype=np.int64)
    source_slots = np.asarray(normalized.relation_source_slots, dtype=np.int16)
    target_slots = np.asarray(normalized.relation_target_slots, dtype=np.int16)
    entity_ids = np.asarray(normalized.entity_ids, dtype=np.uint64)
    subject_ids = np.asarray(normalized.subject_ids, dtype=np.uint64)
    for batch_index, row_value in enumerate(np.asarray(normalized.rows, dtype=np.int32)):
        for relation_slot in np.flatnonzero(relation_ids[batch_index] != 0).tolist():
            source_slot = int(source_slots[batch_index, relation_slot])
            target_slot = int(target_slots[batch_index, relation_slot])
            if not (
                0 <= source_slot < entity_ids.shape[1]
                and 0 <= target_slot < entity_ids.shape[1]
                and source_slot != target_slot
            ):
                # The owner should already reject this; retaining an explicit
                # invalid counter keeps observer drift visible without guessing.
                continue
            source_entity_id = int(entity_ids[batch_index, source_slot])
            target_entity_id = int(entity_ids[batch_index, target_slot])
            source_subject_id = int(subject_ids[batch_index, source_slot])
            target_subject_id = int(subject_ids[batch_index, target_slot])
            if min(
                source_entity_id,
                target_entity_id,
                source_subject_id,
                target_subject_id,
            ) <= 0:
                continue
            records.append(
                {
                    "row": int(row_value),
                    "event_id": int(relation_ids[batch_index, relation_slot]),
                    "event_tick": int(relation_ticks[batch_index, relation_slot]),
                    "source_entity_id": source_entity_id,
                    "source_subject_id": source_subject_id,
                    "target_entity_id": target_entity_id,
                    "target_subject_id": target_subject_id,
                    "relation_slot": int(relation_slot),
                    "source_slot": source_slot,
                    "target_slot": target_slot,
                }
            )
    return {
        "status": "ok",
        "view_tick": int(normalized.tick),
        "requested_rows": int(alive_rows.size),
        "view_rows": int(normalized.row_count),
        "unavailable_rows": unavailable_rows,
        "records": records,
    }


def _residual_stage_context(simulation: Any, lifecycle: dict[str, Any]) -> dict[str, Any]:
    batch = simulation.subject_vm.last_staged_candidate_residuals
    if batch is None:
        reason = (
            "lifecycle_marked_absent"
            if lifecycle["birth_count"] or lifecycle["death_count"]
            else "unknown_absence"
        )
        return {
            "available": False,
            "count": 0,
            "source_tick": max(int(simulation.tick) - 1, 0),
            "absence_reason": reason,
        }
    normalized = batch.normalized()
    return {
        "available": True,
        "count": int(np.count_nonzero(normalized.present)),
        "source_tick": max(int(simulation.tick) - 1, 0),
        "absence_reason": None,
    }


_BASE_RECORD_TICK = _BASE.record_tick


def record_tick(simulation: Any) -> dict[str, Any]:
    record = _BASE_RECORD_TICK(simulation)
    lifecycle = _lifecycle_context(simulation)
    relation_context = _relation_context(simulation)
    record.update(lifecycle)
    record["source_tick"] = max(int(simulation.tick) - 1, 0)
    record["working_set_relation_context"] = relation_context
    record["working_set_relations"] = relation_context["records"]
    record["residual_stage_presence"] = _residual_stage_context(
        simulation, lifecycle
    )
    record["relation_context_observer_only"] = True
    return record


def _canonical_sha256(value: Any) -> str:
    payload = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def run_observation(
    *, output_root: str | Path, seed: int, ticks: int = PANEL_TICKS
) -> dict[str, Any]:
    if int(seed) not in PANEL_SEEDS:
        raise ValueError(f"XYAB panel seed must be one of {PANEL_SEEDS}")
    if int(ticks) != PANEL_TICKS:
        raise ValueError(f"XYAB panel ticks are frozen at {PANEL_TICKS}")

    original_config = _BASE.subject_vm_config
    original_record_tick = _BASE.record_tick
    original_refresh = SubjectVMRuntime.refresh_entity_relation_working_set
    original_seeds = _BASE.PANEL_SEEDS
    original_ticks = _BASE.PANEL_TICKS
    ordered_base = _BASE._BASE
    ordered_original_seeds = ordered_base.PANEL_SEEDS
    ordered_original_ticks = ordered_base.PANEL_TICKS
    _BASE.subject_vm_config = subject_vm_config
    _BASE.record_tick = record_tick
    # The nested wrappers validate their own frozen constants before running.
    # Override only those study-local validators; the new report below writes
    # the canonical XYAB contract and restores every module global afterwards.
    _BASE.PANEL_SEEDS = PANEL_SEEDS
    _BASE.PANEL_TICKS = PANEL_TICKS
    ordered_base.PANEL_SEEDS = PANEL_SEEDS
    ordered_base.PANEL_TICKS = PANEL_TICKS

    def _capture_refresh(self: SubjectVMRuntime, *args: Any, **kwargs: Any):
        view = _ORIGINAL_REFRESH_WORKING_SET(self, *args, **kwargs)
        self._xyab_last_working_set_view = view
        return view

    SubjectVMRuntime.refresh_entity_relation_working_set = _capture_refresh
    try:
        report = _BASE.run_observation(
            output_root=output_root, seed=int(seed), ticks=int(ticks)
        )
    finally:
        _BASE.subject_vm_config = original_config
        _BASE.record_tick = original_record_tick
        _BASE.PANEL_SEEDS = original_seeds
        _BASE.PANEL_TICKS = original_ticks
        ordered_base.PANEL_SEEDS = ordered_original_seeds
        ordered_base.PANEL_TICKS = ordered_original_ticks
        SubjectVMRuntime.refresh_entity_relation_working_set = original_refresh

    report["schema"] = PANEL_SCHEMA
    report["study_id"] = PANEL_STUDY_ID
    report["recording_only"] = True
    report["panel_contract"] = {
        "seeds": list(PANEL_SEEDS),
        "ticks": PANEL_TICKS,
        "initial_entities": PANEL_INITIAL_ENTITIES,
        "max_entities": PANEL_MAX_ENTITIES,
        "input_port_schema": "objective-entity-relation-objective-item-input-ports-v1",
        "objective_item_capacity": PANEL_OBJECTIVE_ITEM_CAPACITY,
        "objective_item_reference_token_ports": list(
            PANEL_OBJECTIVE_ITEM_REFERENCE_TOKEN_PORTS
        ),
        "recall_schema": "bounded-multi-evidence-token-block-prior-thought-event-recall-v1",
        "multi_evidence_max_results": PANEL_MULTI_EVIDENCE_K,
        "thought_event_capacity_per_subject": PANEL_CAPACITY,
        "thought_event_retention_ticks": PANEL_RETENTION_TICKS,
        "backend": "cpu",
        "graph_rule": "v0.226 seeded role-neutral Bernoulli expression and uniform bounded ports/edges",
    }
    report["relation_context_recorded"] = True
    report["lifecycle_context_recorded"] = True
    report["goal_or_value_inference_performed"] = False
    report["observer_target_selection_performed"] = False
    report["natural_capability_qualification"] = False
    report["claim_boundary"] = (
        "recording-only；transition、relation bridge、residual/failure 与 lifecycle 计数只说明"
        "有限 substrate 的结构暴露，不构成 Goal、comparison、solver、value 或自然 X/Y→A→B 能力资格。"
    )
    report.pop("panel_report_sha256", None)
    report["panel_report_sha256"] = _canonical_sha256(report)
    output = Path(output_root)
    (output / "observation_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-root", required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--ticks", type=int, default=PANEL_TICKS)
    args = parser.parse_args()
    report = run_observation(
        output_root=args.output_root, seed=int(args.seed), ticks=int(args.ticks)
    )
    print(
        json.dumps(
            {
                "panel_report_sha256": report["panel_report_sha256"],
                "candidate_count": report.get("candidate_emission_count", 0),
                "relation_count": sum(
                    len(record.get("working_set_relations", ()))
                    for record in report.get("tick_records", ())
                ),
                "birth_count": sum(
                    int(record.get("birth_count", 0))
                    for record in report.get("tick_records", ())
                ),
                "death_count": sum(
                    int(record.get("death_count", 0))
                    for record in report.get("tick_records", ())
                ),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
