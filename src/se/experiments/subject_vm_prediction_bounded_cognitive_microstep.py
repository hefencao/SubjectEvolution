"""PRED-MS0: bounded same-world-tick Shared Recall × Subject Graph microsteps.

This study reuses the frozen PRED-QE0 three-memory fixture.  It qualifies only
that an emitted Shared Recall request can be consumed by a bounded internal
scheduler before policy/world commit, with no repeated learning writes.  It does
not qualify open-ended reasoning, autonomous depth control, planning or value.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any
import hashlib
import json

import numpy as np

from ..runtime import subject_vm_activation as adapter
from ..subject_vm import (
    SUBJECT_VM_COGNITIVE_MICROSTEP_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_CARRY_NEXT_ACTIVATION_SCHEMA,
    SubjectVMCognitiveMicrostepConfig,
    SubjectVMRecallRequestCarryConfig,
    SubjectVMPredictionSettlementBatch,
    SubjectVMThoughtTokenBatch,
    validate_subject_vm_config,
)
from ..subject_vm.recall_request import SubjectVMCarriedRecallRequest
from . import subject_vm_prediction_query_emission as qe0
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-MS0"
TARGET_SCHEMA = "se-subject-vm-pred-ms0-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-ms0-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-ms0-development-report-v1"
DIAGNOSTIC_SEED_FAMILY = "717xx"
DEVELOPMENT_SEEDS = (71801, 71802, 71803, 71804)


@dataclass(frozen=True)
class Parameters:
    subjects: int = 16
    max_microsteps: int = 2
    budget_arm_max_microsteps: int = 1
    carry_max_age_ticks: int = 1

    def validate(self) -> None:
        if self.subjects != 16:
            raise ValueError("PRED-MS0 subject count changed")
        if self.max_microsteps != 2 or self.budget_arm_max_microsteps != 1:
            raise ValueError("PRED-MS0 microstep budget changed")
        if self.carry_max_age_ticks != 1:
            raise ValueError("PRED-MS0 QC0 fallback age changed")


def _enable_ms0(rt, *, max_microsteps: int, carry: bool = True):
    micro = SubjectVMCognitiveMicrostepConfig(
        schema=SUBJECT_VM_COGNITIVE_MICROSTEP_SCHEMA,
        enabled=True,
        max_microsteps=int(max_microsteps),
        exclude_previous_recalled_event=True,
    )
    carry_cfg = (
        SubjectVMRecallRequestCarryConfig(
            schema=SUBJECT_VM_RECALL_REQUEST_CARRY_NEXT_ACTIVATION_SCHEMA,
            enabled=True,
            max_age_ticks=1,
            exclude_source_event=True,
        )
        if carry
        else rt.cfg.thought_event.recall.request_carry
    )
    recall = replace(
        rt.cfg.thought_event.recall,
        cognitive_microstep=micro,
        request_carry=carry_cfg,
    )
    cfg = replace(rt.cfg, thought_event=replace(rt.cfg.thought_event, recall=recall))
    validate_subject_vm_config(cfg)
    rt.cfg = cfg
    assert rt.storage is not None
    rt.storage.cfg = cfg
    return rt


def _enable_carry_only(rt):
    carry_cfg = SubjectVMRecallRequestCarryConfig(
        schema=SUBJECT_VM_RECALL_REQUEST_CARRY_NEXT_ACTIVATION_SCHEMA,
        enabled=True,
        max_age_ticks=1,
        exclude_source_event=True,
    )
    recall = replace(rt.cfg.thought_event.recall, request_carry=carry_cfg)
    cfg = replace(rt.cfg, thought_event=replace(rt.cfg.thought_event, recall=recall))
    validate_subject_vm_config(cfg)
    rt.cfg = cfg
    assert rt.storage is not None
    rt.storage.cfg = cfg
    return rt


def _simulation(rt, p: qe0.Parameters):
    assert rt.storage is not None
    return SimpleNamespace(
        subject_vm=rt,
        tick=p.activation_tick,
        execution_backend="cpu",
        requested_backend="cpu",
        cfg=SimpleNamespace(
            entities=SimpleNamespace(max_energy=10.0),
            environment=SimpleNamespace(resource_capacity=np.ones(4, dtype=np.float32) * 10.0),
        ),
        entities=SimpleNamespace(
            alive=np.ones(p.subjects, dtype=bool),
            entity_id=rt.storage.owner_entity_id.copy(),
            primary_subject_id=rt.storage.owner_subject_id.copy(),
            integrity=np.ones(p.subjects, dtype=np.float32),
            fertility=np.ones(p.subjects, dtype=np.float32),
            memory=np.zeros((p.subjects, 4), dtype=np.float32),
        ),
        knowledge=SimpleNamespace(observation=None),
        _stage_subject_vm_activation_contribution_trace=lambda _x: None,
        _subject_vm_activation_contribution_rows=lambda active: np.asarray(active, dtype=np.int32),
    )


def _information(subjects: int):
    return SimpleNamespace(
        signals=np.zeros((subjects, 3), dtype=np.float32),
        subject_vm_signals=None,
        uncertainty=np.zeros((subjects, 1), dtype=np.float32),
    )


def _stage_initial_request(rt, request, *, tick: int, rows: np.ndarray) -> None:
    assert rt.storage is not None and rt.thought_event_arena is not None
    rt.carried_recall_request = SubjectVMCarriedRecallRequest(
        source_tick=int(tick) - 1,
        rows=rows.copy(),
        entity_ids=rt.storage.owner_entity_id[rows].copy(),
        subject_ids=rt.storage.owner_subject_id[rows].copy(),
        source_event_ids=np.zeros(rows.size, dtype=np.uint64),
        request=request,
    ).normalized(token_width=int(rt.thought_event_arena.token_width))


def _add_target_prediction_evidence(rt, fixture: dict[str, Any], p: qe0.Parameters) -> None:
    """Make QE0 target emit one more request, solely for the budget/fallback arm."""
    assert rt.trace_storage is not None and rt.storage is not None
    rows = np.arange(p.subjects, dtype=np.int32)
    target_batch = qe0._objective(rt, tick=p.target_event_tick, ids=fixture["target_ids"])
    target_tokens = SubjectVMThoughtTokenBatch(
        tick=p.target_event_tick,
        rows=rows,
        emitted=np.ones(p.subjects, dtype=bool),
        tokens=fixture["target"].copy(),
        action_potentials=np.zeros((p.subjects, len(qe0.Action)), dtype=np.float32),
    )
    rt.trace_storage.append(
        target_batch,
        target_tokens,
        owner_entity_ids=rt.storage.owner_entity_id,
        owner_subject_ids=rt.storage.owner_subject_id,
        accounting=rt.trace_accounting,
    )
    predicted = np.zeros((p.subjects, 21), dtype=np.float32)
    error = np.zeros_like(predicted)
    error[:, 0] = np.float32(p.historical_error_value)
    rt.trace_storage.record_prediction_settlement(
        SubjectVMPredictionSettlementBatch(
            tick=p.target_event_tick,
            rows=rows,
            settled=np.ones(p.subjects, dtype=bool),
            commitment_serial=fixture["target_ids"] + np.uint64(100),
            commitment_action_ids=np.full(p.subjects, int(qe0.Action.HARVEST), dtype=np.int16),
            event_ids=fixture["target_ids"].copy(),
            prediction_values=predicted,
            realized_values=predicted + error,
            error_values=error,
            write_applied=np.zeros(p.subjects, dtype=bool),
            updated_node_count=np.zeros(p.subjects, dtype=np.uint16),
            updated_edge_count=np.zeros(p.subjects, dtype=np.uint16),
        )
    )


def _run_adapter(rt, *, source: str, fixture: dict[str, Any], p: qe0.Parameters) -> dict[str, Any]:
    rows = np.arange(p.subjects, dtype=np.int32)
    initial = qe0._initial_request(fixture, p, source=source)
    _stage_initial_request(rt, initial, tick=p.activation_tick, rows=rows)
    sim = _simulation(rt, p)
    before_calls = int(rt.activation_accounting.activation_calls)
    before_selected = int(rt.thought_event_recall_accounting.selected_events)
    potentials = adapter.subject_vm_action_potentials(
        sim,
        rows,
        np.full(p.subjects, 5.0, dtype=np.float32),
        np.zeros((p.subjects, 4), dtype=np.float32),
        _information(p.subjects),
    )
    trace = dict(rt.last_cognitive_microstep_trace or {})
    final_selection = rt.last_thought_event_recall_selection
    final_request = rt.last_emitted_thought_event_recall_request
    return {
        "tick_after": int(sim.tick),
        "potentials_present": potentials is not None,
        "activation_delta": int(rt.activation_accounting.activation_calls) - before_calls,
        "selected_event_delta": int(rt.thought_event_recall_accounting.selected_events) - before_selected,
        "initial_selected_event_ids": list(trace.get("initial_selected_event_ids", ())),
        "executed_microsteps": int(trace.get("executed_microsteps", 0)),
        "requested_rows_by_step": list(trace.get("requested_rows_by_step", ())),
        "selected_rows_by_step": list(trace.get("selected_rows_by_step", ())),
        "selected_event_ids_by_step": [list(x) for x in trace.get("selected_event_ids_by_step", ())],
        "internal_eligibility_write_steps": int(trace.get("internal_eligibility_write_steps", 0)),
        "internal_feedback_plasticity_steps": int(trace.get("internal_feedback_plasticity_steps", 0)),
        "stopped_no_request": bool(trace.get("stopped_no_request", False)),
        "budget_exhausted": bool(trace.get("budget_exhausted", False)),
        "wall_seconds": float(trace.get("wall_seconds", 0.0)),
        "final_selected_event_ids": (
            [] if final_selection is None else np.asarray(final_selection.event_ids, dtype=np.uint64).astype(int).tolist()
        ),
        "final_request_present": final_request is not None,
        "final_requested": (
            [] if final_request is None else np.asarray(final_request.requested, dtype=bool).tolist()
        ),
        "pending_final_thought_tokens": bool(rt.has_pending_thought_tokens),
    }


def _arm(base, *, source: str, mode: str, fixture: dict[str, Any], p: qe0.Parameters, params: Parameters) -> dict[str, Any]:
    rt = base.clone()
    if mode == "intact":
        _enable_ms0(rt, max_microsteps=params.max_microsteps)
    elif mode == "disabled":
        _enable_carry_only(rt)
    elif mode == "evidence-cut":
        _enable_ms0(rt, max_microsteps=params.max_microsteps)
        assert rt.trace_storage is not None
        rt.trace_storage.prediction_evidence_valid[:] = False
    elif mode == "budget":
        _enable_ms0(rt, max_microsteps=params.budget_arm_max_microsteps, carry=True)
        _add_target_prediction_evidence(rt, fixture, p)
    else:
        raise ValueError(mode)
    result = _run_adapter(rt, source=source, fixture=fixture, p=p)
    if mode == "budget":
        # A budget-exhausted final request must remain a normal QE0/QC0-compatible request.
        result["qc0_fallback_request_ready"] = bool(
            result["budget_exhausted"]
            and result["final_request_present"]
            and all(result["final_requested"])
        )
    return result


def assess_record(r: dict[str, Any]) -> dict[str, Any]:
    p = r["parameters"]
    n = int(p["subjects"])
    tick = int(r["activation_tick"])
    match = np.asarray(r["expected_matching_event_ids"], dtype=np.uint64)
    target = np.asarray(r["expected_target_event_ids"], dtype=np.uint64)
    intact, solver, disabled, cut, budget = (
        r["intact"], r["solver"], r["disabled"], r["evidence_cut"], r["budget"]
    )
    def ids(arm: dict[str, Any], key: str) -> np.ndarray:
        return np.asarray(arm[key], dtype=np.uint64)
    gates = {
        "intact_initial_selects_matching": np.array_equal(ids(intact, "initial_selected_event_ids"), match),
        "intact_internal_selects_target": (
            len(intact["selected_event_ids_by_step"]) == 1
            and np.array_equal(np.asarray(intact["selected_event_ids_by_step"][0], dtype=np.uint64), target)
            and np.array_equal(ids(intact, "final_selected_event_ids"), target)
        ),
        "same_world_tick_two_activation_cycle": int(intact["tick_after"]) == tick and int(intact["activation_delta"]) == 2,
        "one_internal_step_and_early_stop": int(intact["executed_microsteps"]) == 1 and bool(intact["stopped_no_request"]) and not bool(intact["budget_exhausted"]),
        "internal_learning_writes_zero": int(intact["internal_eligibility_write_steps"]) == 0 and int(intact["internal_feedback_plasticity_steps"]) == 0,
        "final_only_pending_metadata": bool(intact["pending_final_thought_tokens"]),
        "disabled_preserves_initial_but_no_same_tick_consume": (
            np.array_equal(ids(disabled, "initial_selected_event_ids"), match)
            and int(disabled["executed_microsteps"]) == 0
            and np.array_equal(ids(disabled, "final_selected_event_ids"), match)
            and bool(disabled["final_request_present"])
            and all(disabled["final_requested"])
        ),
        "branch_provenance_exact": (
            intact["initial_selected_event_ids"] == solver["initial_selected_event_ids"]
            and intact["selected_event_ids_by_step"] == solver["selected_event_ids_by_step"]
            and intact["executed_microsteps"] == solver["executed_microsteps"]
        ),
        "evidence_cut_blocks_internal_request": (
            np.array_equal(ids(cut, "initial_selected_event_ids"), match)
            and int(cut["executed_microsteps"]) == 0
            and int(cut["activation_delta"]) == 1
        ),
        "selection_accounting_exact": int(intact["selected_event_delta"]) == 2 * n and int(disabled["selected_event_delta"]) == n,
        "budget_is_bounded_and_fallback_ready": int(budget["executed_microsteps"]) == 1 and bool(budget["budget_exhausted"]) and bool(budget.get("qc0_fallback_request_ready")),
        "wall_time_observed_nonnegative": float(intact["wall_seconds"]) >= 0.0 and float(disabled["wall_seconds"]) >= 0.0,
    }
    ok = bool(all(gates.values()))
    return {"gates": {k: bool(v) for k, v in gates.items()}, "supported": ok, "status": "SUPPORTED" if ok else "NOT_SUPPORTED"}


def run_record(*, project: Path, seed: int, target_sha256: str, output_root: Path) -> dict[str, Any]:
    del project, output_root
    params = Parameters(); params.validate()
    p = qe0.Parameters(); p.validate()
    base = qe0._runtime(p)
    fixture = qe0._fixture(base, int(seed), p)
    record: dict[str, Any] = {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "target_sha256": str(target_sha256),
        "seed": int(seed),
        "parameters": asdict(params),
        "activation_tick": int(p.activation_tick),
        "expected_matching_event_ids": fixture["match_ids"].astype(int).tolist(),
        "expected_target_event_ids": fixture["target_ids"].astype(int).tolist(),
        "intact": _arm(base, source="neutral-predictor", mode="intact", fixture=fixture, p=p, params=params),
        "solver": _arm(base, source="general-solver", mode="intact", fixture=fixture, p=p, params=params),
        "disabled": _arm(base, source="neutral-predictor-disabled", mode="disabled", fixture=fixture, p=p, params=params),
        "evidence_cut": _arm(base, source="neutral-predictor-evidence-cut", mode="evidence-cut", fixture=fixture, p=p, params=params),
        "budget": _arm(base, source="neutral-predictor-budget", mode="budget", fixture=fixture, p=p, params=params),
    }
    record["assessment"] = assess_record(record)
    record["record_sha256"] = _canonical_sha256({k: v for k, v in record.items() if k != "record_sha256"})
    return record


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


SOURCE_IDENTITY_PATHS = (
    "src/se/subject_vm/config.py",
    "src/se/subject_vm/activation.py",
    "src/se/subject_vm/runtime.py",
    "src/se/subject_vm/thought_event.py",
    "src/se/subject_vm/recall_request.py",
    "src/se/runtime/subject_vm_activation.py",
    "src/se/experiments/subject_vm_prediction_query_emission.py",
    "src/se/experiments/subject_vm_prediction_bounded_cognitive_microstep.py",
    "tests/test_subject_vm_pred_ms0_bounded_cognitive_microstep.py",
    "tests/test_subject_vm_pred_ms0_bounded_cognitive_microstep_experiment.py",
    "studies/d1z_subject_vm_prediction_bounded_cognitive_microstep_pms0_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_bounded_cognitive_microstep_pms0_v1/independent_assessment.py",
    "studies/d1z_subject_vm_prediction_bounded_cognitive_microstep_pms0_v1/LOCAL_RUN_COMMANDS.md",
    "docs/results/PRED_MS0_BOUNDED_COGNITIVE_MICROSTEP_OWNER_AUDIT.md",
    "docs/迭代/v0.193_PRED_MS0_有界认知微步.md",
)


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "diagnostic_seed_family_excluded": DIAGNOSTIC_SEED_FAMILY,
        "parameters": asdict(p),
        "stop_conditions": [
            "Stop if microsteps require a planner/Q/value owner, branch-local memory/query network, semantic goal/failure ontology, second world model or topology owner.",
            "Stop if any internal step advances world tick or performs world mutation, Action/prediction/ObjectiveEvent commit, reproduction/resource settlement or other physical transition.",
            "Stop if internal steps repeat eligibility marking or feedback-plasticity writes from the same external feedback event.",
            "Stop if intermediate activations require fabricated ObjectiveEvents or persistent synthetic memories.",
            "Stop if previous recalled event cannot be excluded, or if default-off mode changes QC0/QE0/LRQ0/RBW0/CTX0 behavior.",
            "Do not infer open-ended reasoning, autonomous stopping/depth, planning/value semantics or policy superiority.",
        ],
        "support_conditions": [
            "All 16 rows per fresh seed select QE0 matching failure memory and then the frozen QE0 target memory within the same Simulation tick using exactly one executed internal step.",
            "Microstep-disabled control preserves the same initial selection and emitted request but performs no same-tick second selection.",
            "Internal steps have zero eligibility-write and feedback-plasticity-write steps; only final activation metadata remains pending for ordinary commit.",
            "Predictor/solver provenance does not alter selection/depth, evidence-cut blocks failure-driven internal consumption, and selection accounting is exactly one vs two selected events per row in disabled vs intact arms.",
            "A max_microsteps=1 budget arm can end with another valid emitted request that remains QC0-compatible; compute wall time is reported observationally only.",
            "Independent raw-only assessor reproduces every frozen gate.",
        ],
        "protocol": {
            "fixture": "reuse frozen QE0 three-memory fixture; no new world/environment benchmark",
            "intact": "ordinary activation selects failure memory and emits request; bounded scheduler consumes it at same simulation.tick; target memory selected on internal step",
            "disabled": "same initial carry/request but cognitive_microstep remains default-off, so request is not consumed in the current tick",
            "learning": "internal activation suppresses eligibility and feedback-plasticity writes; final activation remains pending for normal commit",
            "budget": "target receives controlled historical evidence so one allowed microstep emits another request; budget exhausts without unbounded looping and request remains QC0-compatible",
            "cost": "record activation/selection deltas and wall_seconds; wall time is observational, not a support threshold",
        },
        "claim_boundary": "bounded default-off same-world-tick scheduler over existing Shared Recall + Subject Graph owners with no world mutation or repeated learning writes; not open-ended cognition, autonomous depth, planning or value",
        "formal_evidence": False,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    doc = target_payload()
    doc["source_identity"] = [{"path": p, "sha256": _sha(project / p)} for p in SOURCE_IDENTITY_PATHS]
    doc["canonical_sha256"] = _canonical_sha256(doc)
    _write_json(output, doc)
    return {"status": "WRITTEN", "target_sha256": doc["canonical_sha256"], "source_count": len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    doc = json.loads(target.read_text(encoding="utf-8"))
    canonical = str(doc.get("canonical_sha256", ""))
    body = {k: v for k, v in doc.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("PRED-MS0 canonical SHA mismatch")
    for key, value in target_payload().items():
        if doc.get(key) != value:
            raise ValueError(f"PRED-MS0 frozen target field changed: {key}")
    identities = doc.get("source_identity", [])
    if [item.get("path") for item in identities] != list(SOURCE_IDENTITY_PATHS):
        raise ValueError("PRED-MS0 source identity path set changed")
    for item in identities:
        if _sha(project / item["path"]) != item["sha256"]:
            raise ValueError(f"PRED-MS0 frozen source changed: {item['path']}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(identities)}


def assemble(*, project: Path, target: Path, raw_root: Path, output: Path) -> dict[str, Any]:
    verification = verify_target(project=project, target=target)
    records = []
    for seed in DEVELOPMENT_SEEDS:
        path = raw_root / f"seed_{seed}.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        digest = record.pop("record_sha256")
        if _canonical_sha256(record) != digest:
            raise ValueError(f"PRED-MS0 record SHA mismatch seed {seed}")
        record["record_sha256"] = digest
        if record["target_sha256"] != verification["target_sha256"]:
            raise ValueError("PRED-MS0 target identity mismatch")
        records.append(record)
    report = {
        "schema": REPORT_SCHEMA,
        "stage": STAGE,
        "target_sha256": verification["target_sha256"],
        "source_count": len(records),
        "supported_source_count": sum(bool(r["assessment"]["supported"]) for r in records),
        "all_supported": all(bool(r["assessment"]["supported"]) for r in records),
        "statuses": {str(r["seed"]): r["assessment"]["status"] for r in records},
        "record_sha256": {str(r["seed"]): r["record_sha256"] for r in records},
        "claim_boundary": target_payload()["claim_boundary"],
    }
    _write_json(output, report)
    return report


__all__ = [
    "STAGE", "DEVELOPMENT_SEEDS", "DIAGNOSTIC_SEED_FAMILY", "Parameters",
    "run_record", "assess_record", "target_payload", "write_target", "verify_target", "assemble",
]
