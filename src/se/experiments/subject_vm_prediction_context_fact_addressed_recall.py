"""PRED-CTX0: current-fact-addressed strict-prior ThoughtEvent recall.

The assay qualifies only the missing pre-activation addressing route.  It uses
ordinary SubjectVM runtime activation, the existing ThoughtEvent arena and the
existing recall ingress.  Current normalized inputs are lookup keys only; the
selected content remains a historical graph-produced ThoughtEvent token.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any
import hashlib
import json

import numpy as np

from ..cfg import load_config, validate_config
from ..runtime.sim import Simulation
from ..subject_vm.config import SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_SCHEMA
from .subject_vm_short_paired_study import (
    _canonical_sha256,
    _write_json,
    prime_fixed_bootstrap_graph,
)
from .subject_vm_thought_event_t3_recall import ThoughtEventT3Parameters, _run_config

STAGE = "PRED-CTX0"
TARGET_SCHEMA = "se-subject-vm-pred-ctx0-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-ctx0-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-ctx0-development-report-v1"
BASE_CONFIG = "configs/mvp_short_subject_vm_thought_event_t3_recall.json"
DIAGNOSTIC_SEED_FAMILY = "703xx"
DEVELOPMENT_SEEDS = (70401, 70402, 70403, 70404)


@dataclass(frozen=True)
class Parameters:
    source_ticks: int = 2
    preparation_ticks: int = 3
    bootstrap_subjects: int = 16
    recall_ingress_node: int = 9
    recall_token_port: int = 30
    recall_gate: float = 0.25

    def validate(self) -> None:
        if self.source_ticks != 2 or self.preparation_ticks != 3:
            raise ValueError("PRED-CTX0 preparation horizon changed")
        if self.bootstrap_subjects != 16:
            raise ValueError("PRED-CTX0 bootstrap subject count changed")
        if (self.recall_ingress_node, self.recall_token_port) != (9, 30):
            raise ValueError("PRED-CTX0 recall ingress identity changed")
        if self.recall_gate != 0.25:
            raise ValueError("PRED-CTX0 recall gate changed")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _record_sha(payload: dict[str, Any]) -> str:
    return _canonical_sha256(payload)


def _config(*, project: Path, seed: int, p: Parameters):
    p.validate()
    base = load_config(project / BASE_CONFIG)
    t3 = ThoughtEventT3Parameters(
        seeds=(int(seed), int(seed) + 100_000, int(seed) + 200_000),
        source_ticks=p.source_ticks,
        bootstrap_subjects=p.bootstrap_subjects,
        recall_ingress_node=p.recall_ingress_node,
        recall_token_port=p.recall_token_port,
        recall_gate=p.recall_gate,
        backend="cpu",
    )
    cfg = _run_config(base, seed=int(seed), parameters=t3, content_mode="identity")
    recall = replace(
        cfg.subject_vm.thought_event.recall,
        schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_SCHEMA,
    )
    cfg = replace(
        cfg,
        run=replace(cfg.run, ticks=1),
        subject_vm=replace(
            cfg.subject_vm,
            thought_event=replace(cfg.subject_vm.thought_event, recall=recall),
        ),
    )
    validate_config(cfg)
    return cfg, t3


def _selected_rows(sim: Simulation, subject_ids: list[int]) -> np.ndarray:
    wanted = np.asarray(subject_ids, dtype=np.uint64)
    rows = np.flatnonzero(
        sim.entities.alive
        & np.isin(sim.entities.primary_subject_id, wanted)
    ).astype(np.int32)
    if rows.size != wanted.size:
        raise ValueError("PRED-CTX0 selected subject set changed")
    return rows


def _prepare_runtime(*, project: Path, seed: int, output_dir: Path, p: Parameters):
    cfg, t3 = _config(project=project, seed=seed, p=p)
    sim = Simulation(cfg, output_dir, backend="cpu")
    for _ in range(p.source_ticks):
        sim.step()
    lineage = prime_fixed_bootstrap_graph(
        sim,
        bootstrap_subjects=p.bootstrap_subjects,
        target_family="edge_forward_gate",
        edge_carrier_enabled=True,
        readout_input_port=11,
        second_readout_input_port=7,
        recall_ingress_node=p.recall_ingress_node,
        recall_token_port=p.recall_token_port,
        recall_gate=p.recall_gate,
    )
    for _ in range(p.preparation_ticks):
        sim.step()
    rows = _selected_rows(sim, list(lineage["primed_subject_ids"]))
    if rows.size != p.bootstrap_subjects:
        raise ValueError("PRED-CTX0 bootstrap row count changed")
    return sim, rows


def _fixture_keys(runtime, rows: np.ndarray, *, seed: int, tick: int):
    arena = runtime.thought_event_arena
    if arena is None:
        raise RuntimeError("PRED-CTX0 requires ThoughtEvent arena")
    current = np.zeros((rows.size, arena.address_width), dtype=np.float32)
    current[:, 0] = 1.0
    expected = np.zeros(rows.size, dtype=np.uint64)
    latest = np.zeros(rows.size, dtype=np.uint64)
    expected_ticks = np.full(rows.size, -1, dtype=np.int64)
    latest_ticks = np.full(rows.size, -1, dtype=np.int64)
    for index, row in enumerate(rows.tolist()):
        valid = np.flatnonzero(
            arena.event_valid[row] & (arena.event_tick[row] < int(tick))
        )
        if valid.size < 2:
            raise ValueError("PRED-CTX0 requires at least two strict-prior memories")
        order = valid[np.lexsort((arena.event_id[row, valid], arena.event_tick[row, valid]))]
        older = int(order[-2])
        newer = int(order[-1])
        arena.address_key[row, valid] = 0.0
        match_port = 1 + ((int(seed) + index) % (arena.address_width - 1))
        distractor_port = 1 + (match_port % (arena.address_width - 1))
        current[index, match_port] = 1.0
        arena.address_key[row, older, 0] = 1.0
        arena.address_key[row, older, match_port] = 1.0
        arena.address_key[row, newer, 0] = 1.0
        arena.address_key[row, newer, distractor_port] = 1.0
        expected[index] = arena.event_id[row, older]
        latest[index] = arena.event_id[row, newer]
        expected_ticks[index] = arena.event_tick[row, older]
        latest_ticks[index] = arena.event_tick[row, newer]
    return current, expected, latest, expected_ticks, latest_ticks


def _run_intact(runtime, rows: np.ndarray, current: np.ndarray, *, tick: int) -> dict[str, Any]:
    before_calls = int(runtime.activation_accounting.activation_calls)
    before_ingress_paths = int(runtime.thought_event_recall_accounting.ingress_paths)
    result = runtime.activate(
        rows=rows,
        input_values=current,
        tick=int(tick),
        output_width=8,
        contribution_trace_rows=rows,
    )
    pending = runtime._pending_thought_event_recall
    if pending is None:
        raise RuntimeError("PRED-CTX0 runtime produced no recall selection metadata")
    selection, _ = pending
    if result.contribution_trace is None:
        raise RuntimeError("PRED-CTX0 requires contribution trace")
    trace_ids = np.asarray(
        [record["recalled_event_id"] for record in result.contribution_trace.records],
        dtype=np.uint64,
    )
    trace_inputs = np.asarray(
        [record["input_values"] for record in result.contribution_trace.records],
        dtype=np.float32,
    )
    payload = {
        "selected": selection.selected.astype(bool).tolist(),
        "event_ids": selection.event_ids.astype(np.uint64).astype(int).tolist(),
        "event_ticks": selection.event_ticks.astype(int).tolist(),
        "trace_event_ids": trace_ids.astype(np.uint64).astype(int).tolist(),
        "same_tick_input_exact": bool(np.array_equal(trace_inputs, current)),
        "configured_recall_path_executions": int(result.usage.recall_ingress_contributions),
        "active_recall_ingress_paths_delta": int(runtime.thought_event_recall_accounting.ingress_paths) - before_ingress_paths,
        "activation_call_delta": int(runtime.activation_accounting.activation_calls) - before_calls,
    }
    runtime.discard_pending_thought_tokens()
    runtime._pending_policy_causal_trace = None
    return payload


def _run_cut(runtime, rows: np.ndarray, current: np.ndarray, *, tick: int) -> dict[str, Any]:
    arena = runtime.thought_event_arena
    if arena is None:
        raise RuntimeError("PRED-CTX0 cut requires ThoughtEvent arena")
    arena.address_key[rows] = 0.0
    before_calls = int(runtime.activation_accounting.activation_calls)
    before_ingress_paths = int(runtime.thought_event_recall_accounting.ingress_paths)
    result = runtime.activate(
        rows=rows,
        input_values=current,
        tick=int(tick),
        output_width=8,
        contribution_trace_rows=rows,
    )
    pending = runtime._pending_thought_event_recall
    if pending is None:
        raise RuntimeError("PRED-CTX0 cut produced no recall selection metadata")
    selection, _ = pending
    payload = {
        "selected_count": int(np.count_nonzero(selection.selected)),
        "event_ids": selection.event_ids.astype(np.uint64).astype(int).tolist(),
        "configured_recall_path_executions": int(result.usage.recall_ingress_contributions),
        "active_recall_ingress_paths_delta": int(runtime.thought_event_recall_accounting.ingress_paths) - before_ingress_paths,
        "activation_call_delta": int(runtime.activation_accounting.activation_calls) - before_calls,
    }
    runtime.discard_pending_thought_tokens()
    runtime._pending_policy_causal_trace = None
    return payload


def assess_record(record: dict[str, Any]) -> dict[str, Any]:
    expected = np.asarray(record["expected_match_event_ids"], dtype=np.uint64)
    latest = np.asarray(record["latest_distractor_event_ids"], dtype=np.uint64)
    intact = record["intact"]
    selected = np.asarray(intact["event_ids"], dtype=np.uint64)
    selected_ticks = np.asarray(intact["event_ticks"], dtype=np.int64)
    trace_ids = np.asarray(intact["trace_event_ids"], dtype=np.uint64)
    gates = {
        "older_match_beats_newer_distractor": bool(np.array_equal(selected, expected) and np.all(expected != latest)),
        "strict_prior_only": bool(np.all(selected_ticks < int(record["activation_tick"]))),
        "same_live_activation_trace": bool(np.array_equal(trace_ids, expected) and intact["same_tick_input_exact"]),
        "recall_ingress_active": int(intact["active_recall_ingress_paths_delta"]) > 0,
        "single_live_graph_activation": int(intact["activation_call_delta"]) == 1,
        "address_cut_no_selection": int(record["address_cut"]["selected_count"]) == 0,
        "address_cut_no_ingress": int(record["address_cut"]["active_recall_ingress_paths_delta"]) == 0,
        "address_cut_single_activation": int(record["address_cut"]["activation_call_delta"]) == 1,
        "legacy_latest_observer_is_distractor": np.asarray(record["legacy_latest_observer_event_ids"], dtype=np.uint64).tolist() == latest.tolist(),
    }
    return {"gates": gates, "supported": bool(all(gates.values())), "status": "SUPPORTED" if all(gates.values()) else "NOT_SUPPORTED"}


def run_record(*, project: Path, seed: int, target_sha256: str, output_root: Path) -> dict[str, Any]:
    p = Parameters(); p.validate()
    sim, rows = _prepare_runtime(project=project, seed=seed, output_dir=output_root / f"seed_{seed}" / "prepare", p=p)
    tick = int(sim.tick)
    intact = sim.subject_vm.clone()
    cut = sim.subject_vm.clone()
    current, expected, latest, expected_ticks, latest_ticks = _fixture_keys(intact, rows, seed=seed, tick=tick)
    # Apply the exact same controlled address fixture to cut before zeroing it.
    cut_arena = cut.thought_event_arena
    intact_arena = intact.thought_event_arena
    assert cut_arena is not None and intact_arena is not None
    cut_arena.address_key[:] = intact_arena.address_key

    latest_selection = intact_arena.select_latest_prior(
        rows,
        tick=tick,
        accounting=type(intact.thought_event_recall_accounting)(),
    )
    record = {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "target_sha256": str(target_sha256),
        "seed": int(seed),
        "parameters": asdict(p),
        "activation_tick": tick,
        "row_count": int(rows.size),
        "expected_match_event_ids": expected.astype(int).tolist(),
        "expected_match_event_ticks": expected_ticks.astype(int).tolist(),
        "latest_distractor_event_ids": latest.astype(int).tolist(),
        "latest_distractor_event_ticks": latest_ticks.astype(int).tolist(),
        "legacy_latest_observer_event_ids": latest_selection.event_ids.astype(int).tolist(),
        "intact": _run_intact(intact, rows, current, tick=tick),
        "address_cut": _run_cut(cut, rows, current, tick=tick),
    }
    record["assessment"] = assess_record(record)
    record["record_sha256"] = _record_sha(record)
    return record


SOURCE_IDENTITY_PATHS = (
    "src/se/subject_vm/config.py",
    "src/se/subject_vm/thought_event.py",
    "src/se/subject_vm/runtime.py",
    "src/se/experiments/subject_vm_prediction_context_fact_addressed_recall.py",
    "tests/test_subject_vm_pred_ctx0_fact_addressed_recall.py",
    "tests/test_subject_vm_prediction_context_fact_addressed_recall.py",
    "studies/d1z_subject_vm_prediction_context_fact_addressed_recall_pctx0_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_context_fact_addressed_recall_pctx0_v1/independent_assessment.py",
    "studies/d1z_subject_vm_prediction_context_fact_addressed_recall_pctx0_v1/LOCAL_RUN_COMMANDS.md",
    "docs/results/PRED_CTX0_SAME_TICK_FACT_ADDRESSED_RECALL_OWNER_AUDIT.md",
    "docs/results/PRED_CTX0_FACT_ADDRESSED_RECALL_IMPLEMENTATION.md",
    "docs/迭代/v0.193_预测上下文广度长度与关系事实对齐.md",
    "docs/迭代/v0.193_PRED_CTX0_当前事实寻址同tick记忆召回.md",
    BASE_CONFIG,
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
        "protocol": {
            "memory": "existing bounded ThoughtEvent arena; controlled older matching memory plus newer content distractor",
            "query": "current normalized pre-action 16D SubjectVM input used only as address key; constant-one excluded from cosine",
            "runtime": "one ordinary SubjectVMRuntime.activate call with selected historical token and current input in the same live activation",
            "cut": "address keys exact-zero; no selector/value/policy/world override",
            "legacy_control": "observer-only existing select_latest_prior must choose the newer distractor on the same prepared arena",
        },
        "stop_conditions": [
            "Stop if current fact cannot select an older matching strict-prior memory over the newer distractor without a second graph pass.",
            "Stop if same-tick/current-or-future ThoughtEvent can be selected or if contribution trace does not align selected memory and current input in one live activation.",
            "Stop if address-cut still produces a recall selection/ingress or if legacy latest-prior observer no longer chooses the newest prior event.",
            "Do not infer long-horizon prediction quality, relational value, selection sufficiency, planning or topology from a positive route result.",
        ],
        "support_conditions": [
            "All 16 rows per fresh seed select the older current-fact-matching ThoughtEvent while observer-only latest-prior selects the newer distractor.",
            "Every selected event is strict-prior and contribution trace reports the selected event plus exact current input in the same activation.",
            "Intact and address-cut each execute exactly one live graph activation; intact has recall ingress and cut has zero selection/ingress.",
            "Independent raw-only assessor reproduces all gates for every fresh seed.",
        ],
        "claim_boundary": "bounded current-fact-addressed strict-prior ThoughtEvent selection and same-live-activation recall ingress; not long-horizon prediction/value/policy qualification",
        "formal_evidence": False,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    payload = target_payload()
    payload["source_identity"] = [
        {"path": path, "sha256": _sha256_file(project / path)}
        for path in SOURCE_IDENTITY_PATHS
    ]
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return {"status": "WRITTEN", "target_sha256": payload["canonical_sha256"], "source_count": len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    doc = json.loads(target.read_text(encoding="utf-8"))
    canonical = str(doc.get("canonical_sha256", ""))
    body = {k: v for k, v in doc.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("PRED-CTX0 canonical SHA mismatch")
    for key, value in target_payload().items():
        if doc.get(key) != value:
            raise ValueError(f"PRED-CTX0 frozen target field changed: {key}")
    identities = doc.get("source_identity", [])
    if [item.get("path") for item in identities] != list(SOURCE_IDENTITY_PATHS):
        raise ValueError("PRED-CTX0 source identity path set changed")
    for item in identities:
        if _sha256_file(project / item["path"]) != item["sha256"]:
            raise ValueError(f"PRED-CTX0 frozen source changed: {item['path']}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(identities)}


def assemble(*, project: Path, target: Path, raw_root: Path, output: Path) -> dict[str, Any]:
    verification = verify_target(project=project, target=target)
    records = []
    for seed in DEVELOPMENT_SEEDS:
        path = raw_root / f"seed_{seed}.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        digest = record.pop("record_sha256")
        if _record_sha(record) != digest:
            raise ValueError(f"PRED-CTX0 record SHA mismatch seed {seed}")
        record["record_sha256"] = digest
        if record["target_sha256"] != verification["target_sha256"]:
            raise ValueError("PRED-CTX0 target identity mismatch")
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
