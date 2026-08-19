"""PRED-QC0: owner-safe one-world-tick carry of QE0 Shared Recall requests.

This study qualifies transport only.  It intentionally does not freeze the
world, run a cognitive microstep, or claim that next-tick continuation is
sufficient for pre-action multi-hop reasoning.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any
import hashlib
import json

import numpy as np

from ..policy import Action
from ..subject_vm import (
    SUBJECT_VM_RECALL_REQUEST_CARRY_NEXT_ACTIVATION_SCHEMA,
    SubjectVMRecallRequestCarryConfig,
    SubjectVMThoughtEventRecallRequest,
    validate_subject_vm_config,
)
from ..subject_vm.thought_event import SubjectVMThoughtEventRecallAccounting
from . import subject_vm_prediction_query_emission as qe0
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-QC0"
TARGET_SCHEMA = "se-subject-vm-pred-qc0-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-qc0-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-qc0-development-report-v1"
DIAGNOSTIC_SEED_FAMILY = "715xx"
DEVELOPMENT_SEEDS = (71601, 71602, 71603, 71604)


@dataclass(frozen=True)
class Parameters:
    subjects: int = 16
    source_tick: int = 12
    consume_tick: int = 13
    expired_tick: int = 14
    max_age_ticks: int = 1
    source_event_offset: int = 100_000_000

    def validate(self) -> None:
        if self.subjects != 16:
            raise ValueError("PRED-QC0 subject count changed")
        if (self.source_tick, self.consume_tick, self.expired_tick) != (12, 13, 14):
            raise ValueError("PRED-QC0 tick geometry changed")
        if self.max_age_ticks != 1 or self.source_event_offset != 100_000_000:
            raise ValueError("PRED-QC0 carry contract changed")


def _enable_carry(rt):
    carry = SubjectVMRecallRequestCarryConfig(
        schema=SUBJECT_VM_RECALL_REQUEST_CARRY_NEXT_ACTIVATION_SCHEMA,
        enabled=True,
        max_age_ticks=1,
        exclude_source_event=True,
    )
    rt.cfg = replace(
        rt.cfg,
        thought_event=replace(
            rt.cfg.thought_event,
            recall=replace(rt.cfg.thought_event.recall, request_carry=carry),
        ),
    )
    validate_subject_vm_config(rt.cfg)
    assert rt.storage is not None
    rt.storage.cfg = rt.cfg
    return rt


def _prepare(seed: int, *, source: str) -> dict[str, Any]:
    p = qe0.Parameters()
    rt = _enable_carry(qe0._runtime(p))
    fixture = qe0._fixture(rt, seed, p)
    rows = fixture["rows"]
    result = rt.activate(
        rows=rows,
        input_values=np.zeros((p.subjects, 16), dtype=np.float32),
        tick=p.activation_tick,
        output_width=len(Action),
        thought_event_recall_request=qe0._initial_request(
            fixture, p, source=source, requested=True
        ),
    )
    initial = rt.last_thought_event_recall_selection
    if initial is None or result.emitted_recall_request is None:
        raise RuntimeError("PRED-QC0 fixture requires initial selection and QE0 emission")
    emitted = result.emitted_recall_request.normalized(
        row_count=p.subjects, token_width=p.token_width
    )
    source_ids = fixture["target_ids"] + np.uint64(100_000_000)
    rt.commit_objective_events(qe0._objective(rt, tick=p.activation_tick, ids=source_ids))
    if rt.carried_recall_request is None:
        raise RuntimeError("PRED-QC0 fixture failed to stage carry")
    return {
        "runtime": rt,
        "fixture": fixture,
        "initial_event_ids": initial.event_ids.copy(),
        "emitted": emitted,
        "source_ids": source_ids,
    }


def _consume_and_select(prepared: dict[str, Any], *, mode: str) -> dict[str, Any]:
    rt = prepared["runtime"].clone()
    fixture = prepared["fixture"]
    rows = fixture["rows"]
    assert rt.storage is not None and rt.thought_event_arena is not None
    owners = rt.storage.owner_entity_id.copy()
    subjects = rt.storage.owner_subject_id.copy()
    tick = 13

    same_tick_preserved = True
    if mode == "intact":
        same_tick_preserved = (
            rt.consume_carried_recall_request(
                rows=rows, entity_ids=owners, subject_ids=subjects, tick=12
            )
            is None
            and rt.carried_recall_request is not None
        )
    elif mode == "owner-mismatch":
        subjects[rows] += np.uint64(10_000_000)
    elif mode == "carry-cut":
        rt.carried_recall_request = None
    elif mode == "expiry":
        tick = 14
    elif mode not in {"no-exclusion", "intact"}:
        raise ValueError(mode)

    request = rt.consume_carried_recall_request(
        rows=rows,
        entity_ids=owners,
        subject_ids=subjects,
        tick=tick,
    )
    consumed_requested = np.zeros(rows.size, dtype=bool)
    excluded = np.zeros(rows.size, dtype=np.uint64)
    selected_ids = np.zeros(rows.size, dtype=np.uint64)
    selected_ticks = np.full(rows.size, -1, dtype=np.int64)
    similarities = np.zeros(rows.size, dtype=np.float32)
    if request is not None:
        if mode == "no-exclusion":
            request = SubjectVMThoughtEventRecallRequest(
                query_schema=request.query_schema,
                request_source=f"{request.request_source}:no-exclusion-control",
                requested=request.requested,
                query_tokens=request.query_tokens,
                query_coordinate_mask=request.query_coordinate_mask,
                excluded_event_ids=np.zeros(rows.size, dtype=np.uint64),
            ).normalized(row_count=rows.size, token_width=qe0.Parameters().token_width)
        normalized = request.normalized(row_count=rows.size, token_width=qe0.Parameters().token_width)
        consumed_requested = normalized.requested.copy()
        excluded = normalized.excluded_event_ids.copy()
        selection = rt.thought_event_arena.select_latent_token_query_prior(
            rows,
            tick=tick,
            request=normalized,
            accounting=SubjectVMThoughtEventRecallAccounting(),
        )
        selected_ids = selection.event_ids.copy()
        selected_ticks = selection.event_ticks.copy()
        similarities = np.asarray(selection.similarities, dtype=np.float32)

    return {
        "mode": mode,
        "consume_tick": int(tick),
        "same_tick_preserved": bool(same_tick_preserved),
        "request_present": request is not None,
        "requested": consumed_requested.astype(bool).tolist(),
        "excluded_event_ids": excluded.astype(int).tolist(),
        "selected_event_ids": selected_ids.astype(int).tolist(),
        "selected_event_ticks": selected_ticks.astype(int).tolist(),
        "similarities": similarities.astype(float).tolist(),
        "carry_pending_after": rt.carried_recall_request is not None,
        "second_consume_present": (
            rt.consume_carried_recall_request(
                rows=rows,
                entity_ids=rt.storage.owner_entity_id,
                subject_ids=rt.storage.owner_subject_id,
                tick=tick,
            )
            is not None
        ),
    }


def _run_source(seed: int, source: str) -> dict[str, Any]:
    prepared = _prepare(seed, source=source)
    emitted = prepared["emitted"]
    fixture = prepared["fixture"]
    source_ids = prepared["source_ids"]
    return {
        "request_source": source,
        "initial_event_ids": prepared["initial_event_ids"].astype(int).tolist(),
        "emitted_requested": emitted.requested.astype(bool).tolist(),
        "emitted_query_tokens": emitted.query_tokens.astype(float).tolist(),
        "emitted_query_mask": emitted.query_coordinate_mask.astype(bool).tolist(),
        "source_event_ids": source_ids.astype(int).tolist(),
        "expected_target_event_ids": fixture["target_ids"].astype(int).tolist(),
        "intact": _consume_and_select(prepared, mode="intact"),
        "no_exclusion": _consume_and_select(prepared, mode="no-exclusion"),
        "carry_cut": _consume_and_select(prepared, mode="carry-cut"),
        "owner_mismatch": _consume_and_select(prepared, mode="owner-mismatch"),
        "expiry": _consume_and_select(prepared, mode="expiry"),
    }


def assess_record(record: dict[str, Any]) -> dict[str, Any]:
    n = int(record["parameters"]["subjects"])
    predictor = record["predictor"]
    solver = record["solver"]
    target = np.asarray(record["expected_target_event_ids"], dtype=np.uint64)
    source = np.asarray(record["source_event_ids"], dtype=np.uint64)

    def ids(arm: dict[str, Any]) -> np.ndarray:
        return np.asarray(arm["selected_event_ids"], dtype=np.uint64)

    gates = {
        "initial_qe0_selection_exact": np.array_equal(
            np.asarray(predictor["initial_event_ids"], dtype=np.uint64),
            np.asarray(solver["initial_event_ids"], dtype=np.uint64),
        ),
        "branch_emitted_request_exact": (
            predictor["emitted_requested"] == solver["emitted_requested"]
            and predictor["emitted_query_mask"] == solver["emitted_query_mask"]
            and np.allclose(
                np.asarray(predictor["emitted_query_tokens"], dtype=np.float64),
                np.asarray(solver["emitted_query_tokens"], dtype=np.float64),
                rtol=0.0,
                atol=0.0,
            )
        ),
        "intact_age_one_selects_target": (
            ids(predictor["intact"]).shape == (n,)
            and np.array_equal(ids(predictor["intact"]), target)
            and predictor["intact"]["consume_tick"] == 13
        ),
        "solver_intact_selects_same_target": np.array_equal(ids(solver["intact"]), target),
        "source_exclusion_exact": np.array_equal(
            np.asarray(predictor["intact"]["excluded_event_ids"], dtype=np.uint64), source
        ),
        "no_exclusion_selects_self_source": np.array_equal(
            ids(predictor["no_exclusion"]), source
        ),
        "same_tick_read_preserves_pending": bool(predictor["intact"]["same_tick_preserved"]),
        "successful_carry_is_one_shot": (
            not bool(predictor["intact"]["carry_pending_after"])
            and not bool(predictor["intact"]["second_consume_present"])
        ),
        "carry_cut_zero_next_selection": (
            not bool(predictor["carry_cut"]["request_present"])
            and np.all(ids(predictor["carry_cut"]) == 0)
        ),
        "owner_mismatch_zero_requested_and_selection": (
            bool(predictor["owner_mismatch"]["request_present"])
            and not any(predictor["owner_mismatch"]["requested"])
            and np.all(ids(predictor["owner_mismatch"]) == 0)
        ),
        "expiry_age_two_zero_carry": (
            predictor["expiry"]["consume_tick"] == 14
            and not bool(predictor["expiry"]["request_present"])
            and np.all(ids(predictor["expiry"]) == 0)
        ),
        "branch_intact_selection_exact": np.array_equal(
            ids(predictor["intact"]), ids(solver["intact"])
        ),
        "world_tick_gap_is_explicit_not_frozen": (
            int(record["source_tick"]) == 12
            and int(record["consume_tick"]) == 13
            and int(record["world_tick_gap"]) == 1
            and record["world_gap_semantics"] == "ordinary-world-transition-between-activations"
        ),
    }
    supported = bool(all(bool(v) for v in gates.values()))
    return {
        "gates": {k: bool(v) for k, v in gates.items()},
        "supported": supported,
        "status": "SUPPORTED" if supported else "NOT_SUPPORTED",
    }


def run_record(*, project: Path, seed: int, target_sha256: str, output_root: Path) -> dict[str, Any]:
    del project, output_root
    p = Parameters(); p.validate()
    predictor = _run_source(seed, "neutral-predictor")
    solver = _run_source(seed, "general-solver")
    record = {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "target_sha256": target_sha256,
        "seed": int(seed),
        "parameters": asdict(p),
        "source_tick": p.source_tick,
        "consume_tick": p.consume_tick,
        "world_tick_gap": 1,
        "world_gap_semantics": "ordinary-world-transition-between-activations",
        "expected_target_event_ids": predictor["expected_target_event_ids"],
        "source_event_ids": predictor["source_event_ids"],
        "predictor": predictor,
        "solver": solver,
    }
    record["assessment"] = assess_record(record)
    record["record_sha256"] = _canonical_sha256(
        {k: v for k, v in record.items() if k != "record_sha256"}
    )
    return record


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


SOURCE_IDENTITY_PATHS = (
    "src/se/runtime/subject_vm_activation.py",
    "src/se/subject_vm/config.py",
    "src/se/subject_vm/recall_request.py",
    "src/se/subject_vm/runtime.py",
    "src/se/subject_vm/thought_event.py",
    "src/se/subject_vm/__init__.py",
    "src/se/experiments/subject_vm_prediction_cross_tick_query_carry.py",
    "tests/test_subject_vm_pred_qc0_cross_tick_query_carry.py",
    "tests/test_subject_vm_pred_qc0_cross_tick_query_carry_experiment.py",
    "studies/d1z_subject_vm_prediction_cross_tick_query_carry_pqc0_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_cross_tick_query_carry_pqc0_v1/independent_assessment.py",
    "studies/d1z_subject_vm_prediction_cross_tick_query_carry_pqc0_v1/LOCAL_RUN_COMMANDS.md",
    "docs/results/PRED_QC0_CROSS_TICK_QUERY_CARRY_OWNER_AUDIT.md",
    "docs/迭代/v0.193_PRED_QC0_跨tick召回请求承接与因果非等价.md",
    "docs/SCIENTIFIC_ISSUES.md",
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
            "Stop if carry requires a new memory/query network, semantic goal/failure ontology, planner/Q/value owner, new Action/no-action mode, topology or cognitive microsteps.",
            "Stop if source-event exclusion requires target knowledge/reward/value rather than excluding only the just-committed transport source event.",
            "Stop if carry can survive beyond age=1, be consumed repeatedly, or cross entity/subject ownership.",
            "Stop if default-off carry changes QE0/LRQ0/RBW0/CTX0/Stage-3B-2 behavior or old checkpoint restore semantics.",
            "Do not infer next-tick sufficiency or microstep necessity from a positive transport result.",
        ],
        "support_conditions": [
            "All 16 rows per fresh seed carry the QE0-emitted request from tick N to exactly tick N+1 and source-excluding LRQ0 selects the frozen older target memory.",
            "Paired no-exclusion control selects the just-committed source/self ThoughtEvent, proving exclusion is safety semantics rather than a target oracle.",
            "Same-tick read preserves carry; successful age=1 consumption is one-shot; age=2 expires; carry-cut and owner-mismatch yield zero next selection.",
            "Neutral-predictor/general-solver provenance produces exact emitted request and intact next selection under identical arena/owner state.",
            "Independent raw-only assessor reproduces every frozen gate.",
        ],
        "protocol": {
            "source_tick": "QE0 initial LRQ0 -> historical-error graph transform -> emitted request -> commit new source ThoughtEvent",
            "next_tick": "owner-matched age-1 carry -> exclude source event -> existing Shared Recall selector",
            "self_loop_control": "same carried request with excluded_event_ids zeroed; normal newest tie-break should select source/self event",
            "cuts": "carry-cut, owner-mismatch, expiry; no value/reward/target selector",
            "world_timing": "source audit records one ordinary world transition between source and consume ticks; QC0 does not freeze the world",
        },
        "claim_boundary": "bounded owner-safe one-world-tick transport of QE0 emitted Shared Recall requests; not frozen-world cognition, microsteps, next-tick sufficiency, value or planning",
        "formal_evidence": False,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    payload = target_payload()
    payload["source_identity"] = [
        {"path": path, "sha256": _sha(project / path)} for path in SOURCE_IDENTITY_PATHS
    ]
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return {"status": "WRITTEN", "target_sha256": payload["canonical_sha256"], "source_count": len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    doc = json.loads(target.read_text(encoding="utf-8"))
    canonical = str(doc.get("canonical_sha256", ""))
    body = {k: v for k, v in doc.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("PRED-QC0 canonical SHA mismatch")
    for key, value in target_payload().items():
        if doc.get(key) != value:
            raise ValueError(f"PRED-QC0 frozen target field changed: {key}")
    identities = doc.get("source_identity", [])
    if [item.get("path") for item in identities] != list(SOURCE_IDENTITY_PATHS):
        raise ValueError("PRED-QC0 source identity path set changed")
    for item in identities:
        if _sha(project / item["path"]) != item["sha256"]:
            raise ValueError(f"PRED-QC0 frozen source changed: {item['path']}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(identities)}


def assemble(*, project: Path, target: Path, raw_root: Path, output: Path) -> dict[str, Any]:
    verification = verify_target(project=project, target=target)
    records = []
    for seed in DEVELOPMENT_SEEDS:
        record = json.loads((raw_root / f"seed_{seed}.json").read_text(encoding="utf-8"))
        digest = record.pop("record_sha256")
        if _canonical_sha256(record) != digest:
            raise ValueError(f"PRED-QC0 record SHA mismatch seed {seed}")
        record["record_sha256"] = digest
        if record["target_sha256"] != verification["target_sha256"]:
            raise ValueError("PRED-QC0 target identity mismatch")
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
