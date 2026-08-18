"""PRED-RBW0: bounded multi-coordinate ThoughtEvent recall read bandwidth.

This assay holds one fact-addressed historical ThoughtEvent identity fixed and
varies only how many declared token coordinates can enter the same live graph
activation.  It does not qualify goal semantics, branch query generation,
multi-history recall, planning, value, or long-horizon prediction.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any
import hashlib
import json

import numpy as np

from ..policy import Action
from ..subject_vm import (
    ACTIVATION_PHASE_MASK,
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
    SubjectVMTraceConfig,
    validate_subject_vm_config,
)
from ..subject_vm.config import (
    SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_MULTI_INGRESS_SCHEMA,
)
from ..subject_vm.thought_event import SubjectVMThoughtEventAccounting
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-RBW0"
TARGET_SCHEMA = "se-subject-vm-pred-rbw0-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-rbw0-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-rbw0-development-report-v1"
DIAGNOSTIC_SEED_FAMILY = "705xx"
DEVELOPMENT_SEEDS = (70601, 70602, 70603, 70604)


@dataclass(frozen=True)
class Parameters:
    subjects: int = 16
    token_width: int = 8
    recall_coordinates: tuple[int, ...] = (0, 1, 2, 3)
    integrator_node: int = 4
    activation_tick: int = 12
    matching_event_tick: int = 10
    distractor_event_tick: int = 11

    def validate(self) -> None:
        if self.subjects != 16 or self.token_width != 8:
            raise ValueError("PRED-RBW0 subject/token width changed")
        if self.recall_coordinates != (0, 1, 2, 3):
            raise ValueError("PRED-RBW0 recall coordinate set changed")
        if self.integrator_node != 4:
            raise ValueError("PRED-RBW0 integrator node changed")
        if (self.matching_event_tick, self.distractor_event_tick, self.activation_tick) != (10, 11, 12):
            raise ValueError("PRED-RBW0 tick fixture changed")


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _config(p: Parameters) -> SubjectVMConfig:
    p.validate()
    cfg = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3_SCHEMA,
        node_state_width=3,
        regions=_regions(),
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=16.0,
            output_clip=16.0,
        ),
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=p.token_width,
            token_clip=16.0,
            capacity_per_subject=8,
            retention_ticks=32,
        ),
        thought_event=SubjectVMThoughtEventConfig(
            schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
            enabled=True,
            capacity_per_subject=4,
            max_parent_count=2,
            retention_ticks=32,
            recall=SubjectVMThoughtEventRecallConfig(
                schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_MULTI_INGRESS_SCHEMA,
                enabled=True,
                content_mode="identity",
                min_age_ticks=1,
                max_ingress_paths=len(p.recall_coordinates),
                ingress_per_path_cost_units=1,
            ),
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _runtime(p: Parameters) -> SubjectVMRuntime:
    rows = np.arange(p.subjects, dtype=np.int32)
    entity_ids = np.arange(10_001, 10_001 + p.subjects, dtype=np.uint64)
    subject_ids = np.arange(20_001, 20_001 + p.subjects, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        _config(p),
        entity_capacity=p.subjects,
        active_rows=rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[rows[:, None], np.asarray([0, 1, 2, 3, p.integrator_node])] = True
    storage.node_operator_id[rows[:, None], np.asarray([0, 1, 2, 3, p.integrator_node])] = OP_LINEAR
    storage.node_activation_period[rows[:, None], np.asarray([0, 1, 2, 3, p.integrator_node])] = np.uint16(1)
    storage.node_activation_phase[rows[:, None], np.asarray([0, 1, 2, 3])] = np.uint8(0)
    storage.node_activation_phase[rows, p.integrator_node] = np.uint8(1)
    storage.node_recall_port[rows[:, None], np.asarray([0, 1, 2, 3])] = np.asarray(p.recall_coordinates, dtype=np.int16)
    storage.node_recall_gate[rows[:, None], np.asarray([0, 1, 2, 3])] = np.float32(1.0)
    edge_weights = np.asarray([1.0, 2.0, 4.0, 8.0], dtype=np.float32)
    for edge, source in enumerate((0, 1, 2, 3)):
        storage.edge_expressed[rows, edge] = True
        storage.edge_source[rows, edge] = np.int32(source)
        storage.edge_target[rows, edge] = np.int32(p.integrator_node)
        storage.edge_forward_gate[rows, edge] = edge_weights[edge]
        storage.edge_bandwidth[rows, edge] = np.float32(16.0)
        storage.edge_phase_mask[rows, edge] = ACTIVATION_PHASE_MASK
    storage.node_output_port[rows, p.integrator_node] = np.int16(int(Action.REST))
    storage.node_output_gate[rows, p.integrator_node] = np.float32(1.0)
    storage.validate_internal()
    return runtime


def _append_fixture(runtime: SubjectVMRuntime, *, seed: int, p: Parameters) -> dict[str, Any]:
    arena = runtime.thought_event_arena
    storage = runtime.storage
    assert arena is not None and storage is not None
    rows = np.arange(p.subjects, dtype=np.int32)
    rng = np.random.default_rng(int(seed))
    signs = rng.choice(np.asarray([-1.0, 1.0], dtype=np.float32), size=(p.subjects, 4))
    magnitudes = np.asarray([0.25, 0.5, 0.75, 1.0], dtype=np.float32)
    token4 = signs * magnitudes[None, :]
    matching_tokens = np.zeros((p.subjects, p.token_width), dtype=np.float32)
    matching_tokens[:, :4] = token4
    distractor_tokens = np.zeros_like(matching_tokens)
    distractor_tokens[:, :4] = -token4[:, ::-1]

    current = np.zeros((p.subjects, arena.address_width), dtype=np.float32)
    matching_address = np.zeros_like(current)
    distractor_address = np.zeros_like(current)
    current[:, 0] = 1.0
    matching_address[:, 0] = 1.0
    distractor_address[:, 0] = 1.0
    for index in range(p.subjects):
        match_port = 1 + ((int(seed) + index) % (arena.address_width - 1))
        distractor_port = 1 + (match_port % (arena.address_width - 1))
        current[index, match_port] = 1.0
        matching_address[index, match_port] = 1.0
        distractor_address[index, distractor_port] = 1.0

    expected_ids = np.asarray([int(seed) * 10_000 + index * 2 + 1 for index in range(p.subjects)], dtype=np.uint64)
    distractor_ids = expected_ids + np.uint64(1)
    zeros_parent_count = np.zeros(p.subjects, dtype=np.uint8)
    zeros_parent_ids = np.zeros((p.subjects, arena.max_parent_count), dtype=np.uint64)
    zeros_parent_weights = np.zeros((p.subjects, arena.max_parent_count), dtype=np.float32)
    event_accounting = SubjectVMThoughtEventAccounting()
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=p.matching_event_tick,
            rows=rows,
            event_ids=expected_ids,
            entity_ids=storage.owner_entity_id[rows].copy(),
            subject_ids=storage.owner_subject_id[rows].copy(),
            emitted=np.ones(p.subjects, dtype=bool),
            tokens=matching_tokens,
            parent_count=zeros_parent_count,
            parent_event_ids=zeros_parent_ids,
            parent_weights=zeros_parent_weights,
            address_keys=matching_address,
        ),
        owner_entity_ids=storage.owner_entity_id,
        owner_subject_ids=storage.owner_subject_id,
        accounting=event_accounting,
    )
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=p.distractor_event_tick,
            rows=rows,
            event_ids=distractor_ids,
            entity_ids=storage.owner_entity_id[rows].copy(),
            subject_ids=storage.owner_subject_id[rows].copy(),
            emitted=np.ones(p.subjects, dtype=bool),
            tokens=distractor_tokens,
            parent_count=zeros_parent_count,
            parent_event_ids=zeros_parent_ids,
            parent_weights=zeros_parent_weights,
            address_keys=distractor_address,
        ),
        owner_entity_ids=storage.owner_entity_id,
        owner_subject_ids=storage.owner_subject_id,
        accounting=event_accounting,
    )
    return {
        "rows": rows,
        "current": current,
        "matching_tokens": matching_tokens,
        "expected_ids": expected_ids,
        "distractor_ids": distractor_ids,
    }


def _arm(base: SubjectVMRuntime, *, mode: str, rows: np.ndarray, current: np.ndarray, p: Parameters) -> dict[str, Any]:
    runtime = base.clone()
    storage = runtime.storage
    assert storage is not None
    if mode == "single":
        storage.node_recall_port[rows[:, None], np.asarray([1, 2, 3])] = np.int16(-1)
        storage.node_recall_gate[rows[:, None], np.asarray([1, 2, 3])] = np.float32(0.0)
    elif mode == "cut":
        storage.node_recall_gate[rows[:, None], np.asarray([0, 1, 2, 3])] = np.float32(0.0)
    elif mode != "multi":
        raise ValueError(mode)
    storage.validate_internal()
    before_calls = int(runtime.activation_accounting.activation_calls)
    before_ingress = int(runtime.thought_event_recall_accounting.ingress_paths)
    result = runtime.activate(
        rows=rows,
        input_values=current,
        tick=p.activation_tick,
        output_width=len(Action),
        contribution_trace_rows=rows,
    )
    if result.contribution_trace is None:
        raise RuntimeError("PRED-RBW0 requires contribution trace")
    trace_event_ids = np.asarray(
        [record["recalled_event_id"] for record in result.contribution_trace.records],
        dtype=np.uint64,
    )
    trace_event_ticks = np.asarray(
        [record["recalled_event_tick"] for record in result.contribution_trace.records],
        dtype=np.int64,
    )
    trace_selected = trace_event_ids != 0
    recall_nodes: list[list[dict[str, Any]]] = []
    for record in result.contribution_trace.records:
        recall_nodes.append([
            {
                "node_index": int(item["node_index"]),
                "port": int(item["recall_token_port"]),
                "value": None if item["recall_value"] is None else float(item["recall_value"]),
                "gate": float(item["recall_gate"]),
                "contribution": float(item["recall_contribution"]),
            }
            for item in record["node_activations"]
            if int(item["node_index"]) in (0, 1, 2, 3)
        ])
    payload = {
        "mode": mode,
        "selected": trace_selected.astype(bool).tolist(),
        "event_ids": trace_event_ids.astype(np.uint64).astype(int).tolist(),
        "event_ticks": trace_event_ticks.astype(int).tolist(),
        "active_ingress_paths": int(runtime.thought_event_recall_accounting.ingress_paths) - before_ingress,
        "activation_calls": int(runtime.activation_accounting.activation_calls) - before_calls,
        "configured_recall_node_executions": int(result.usage.recall_ingress_contributions),
        "recall_node_state": storage.node_state[rows[:, None], np.asarray([0, 1, 2, 3]), 0].astype(float).tolist(),
        "integrator_state": storage.node_state[rows, p.integrator_node, 0].astype(float).tolist(),
        "rest_action_potential": result.action_potentials[:, int(Action.REST)].astype(float).tolist(),
        "recall_trace": recall_nodes,
    }
    runtime.discard_pending_thought_tokens()
    runtime._pending_policy_causal_trace = None
    return payload


def assess_record(record: dict[str, Any]) -> dict[str, Any]:
    expected_ids = np.asarray(record["expected_event_ids"], dtype=np.uint64)
    token = np.asarray(record["matching_token_coordinates"], dtype=np.float64)
    weights = np.asarray([1.0, 2.0, 4.0, 8.0], dtype=np.float64)
    multi = record["multi"]
    single = record["single"]
    cut = record["cut"]
    multi_state = np.asarray(multi["recall_node_state"], dtype=np.float64)
    single_state = np.asarray(single["recall_node_state"], dtype=np.float64)
    cut_state = np.asarray(cut["recall_node_state"], dtype=np.float64)
    expected_integrator = token @ weights
    gates = {
        "same_selected_event_all_arms": all(
            np.array_equal(np.asarray(arm["event_ids"], dtype=np.uint64), expected_ids)
            for arm in (multi, single, cut)
        ),
        "strict_prior_all_arms": all(
            np.all(np.asarray(arm["event_ticks"], dtype=np.int64) < int(record["activation_tick"]))
            for arm in (multi, single, cut)
        ),
        "multi_four_coordinate_exact": bool(np.allclose(multi_state, token, rtol=0.0, atol=1e-7)),
        "single_only_first_coordinate": bool(
            np.allclose(single_state[:, 0], token[:, 0], rtol=0.0, atol=1e-7)
            and np.allclose(single_state[:, 1:], 0.0, rtol=0.0, atol=1e-7)
        ),
        "cut_zero_recall_state": bool(np.allclose(cut_state, 0.0, rtol=0.0, atol=1e-7)),
        "multi_downstream_integrator_exact": bool(np.allclose(np.asarray(multi["integrator_state"]), expected_integrator, rtol=0.0, atol=1e-6)),
        "single_downstream_integrator_exact": bool(np.allclose(np.asarray(single["integrator_state"]), token[:, 0], rtol=0.0, atol=1e-6)),
        "cut_downstream_integrator_zero": bool(np.allclose(np.asarray(cut["integrator_state"]), 0.0, rtol=0.0, atol=1e-7)),
        "active_ingress_counts": int(multi["active_ingress_paths"]) == 64 and int(single["active_ingress_paths"]) == 16 and int(cut["active_ingress_paths"]) == 0,
        "single_live_activation_each": all(int(arm["activation_calls"]) == 1 for arm in (multi, single, cut)),
        "cut_structure_still_executes": int(cut["configured_recall_node_executions"]) == 64,
    }
    return {"gates": gates, "supported": bool(all(gates.values())), "status": "SUPPORTED" if all(gates.values()) else "NOT_SUPPORTED"}


def run_record(*, project: Path, seed: int, target_sha256: str, output_root: Path) -> dict[str, Any]:
    del project, output_root
    p = Parameters(); p.validate()
    runtime = _runtime(p)
    fixture = _append_fixture(runtime, seed=int(seed), p=p)
    rows = fixture["rows"]
    current = fixture["current"]
    record = {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "target_sha256": str(target_sha256),
        "seed": int(seed),
        "parameters": {**asdict(p), "recall_coordinates": list(p.recall_coordinates)},
        "activation_tick": p.activation_tick,
        "row_count": int(p.subjects),
        "expected_event_ids": fixture["expected_ids"].astype(int).tolist(),
        "distractor_event_ids": fixture["distractor_ids"].astype(int).tolist(),
        "matching_token_coordinates": fixture["matching_tokens"][:, :4].astype(float).tolist(),
        "current_address": current.astype(float).tolist(),
        "multi": _arm(runtime, mode="multi", rows=rows, current=current, p=p),
        "single": _arm(runtime, mode="single", rows=rows, current=current, p=p),
        "cut": _arm(runtime, mode="cut", rows=rows, current=current, p=p),
    }
    record["assessment"] = assess_record(record)
    body = {k: v for k, v in record.items() if k != "record_sha256"}
    record["record_sha256"] = _canonical_sha256(body)
    return record


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


SOURCE_IDENTITY_PATHS = (
    "src/se/subject_vm/config.py",
    "src/se/subject_vm/runtime.py",
    "src/se/subject_vm/activation.py",
    "src/se/subject_vm/thought_event.py",
    "src/se/experiments/subject_vm_prediction_recall_read_bandwidth.py",
    "tests/test_subject_vm_pred_rbw0_multi_coordinate_recall.py",
    "tests/test_subject_vm_pred_rbw0_recall_read_bandwidth.py",
    "studies/d1z_subject_vm_prediction_recall_read_bandwidth_prbw0_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_recall_read_bandwidth_prbw0_v1/independent_assessment.py",
    "studies/d1z_subject_vm_prediction_recall_read_bandwidth_prbw0_v1/LOCAL_RUN_COMMANDS.md",
    "docs/results/PRED_RBW0_RECALL_READ_BANDWIDTH_OWNER_AUDIT.md",
    "docs/迭代/v0.193_深度预测共享召回与latent思维状态对齐.md",
    "docs/迭代/v0.193_PRED_RBW0_ThoughtEvent多坐标召回读取带宽.md",
)


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "diagnostic_seed_family_excluded": DIAGNOSTIC_SEED_FAMILY,
        "parameters": {**asdict(p), "recall_coordinates": list(p.recall_coordinates)},
        "stop_conditions": [
            "Stop if multi-coordinate recall requires a second memory owner, branch-local recall network, semantic goal/desire ports, reward/value/Q/planner or topology owner.",
            "Stop if legacy single-path recall semantics/config validity change or if the assay requires multi-history selection.",
            "Stop if one selected token cannot expose four independent coordinates in the same live activation while paired single/cut controls keep selection identity exact.",
            "Do not infer deep/long-horizon prediction, goal/value semantics, branch query competence or whole-policy optimization from read bandwidth.",
        ],
        "support_conditions": [
            "All 16 rows per fresh seed select the same expected strict-prior ThoughtEvent in multi/single/cut arms.",
            "Multi arm reconstructs all four token coordinates and their downstream weighted integrator exactly; single arm exposes only coordinate 0; cut arm has zero active ingress while configured paths still execute.",
            "Active ingress counts are exactly 64 multi, 16 single and 0 cut, with one live activation per arm.",
            "Independent raw-only assessor reproduces all gates for every fresh seed.",
        ],
        "protocol": {
            "memory": "one older current-fact-matching ThoughtEvent plus one newer distractor per subject; same prepared arena cloned to all arms",
            "bandwidth": "multi reads token ports 0..3 through four node_recall paths; single keeps only port 0; cut keeps four ports with zero gates",
            "downstream": "four phase-0 recall nodes feed one phase-1 linear integrator with fixed audit-only weights [1,2,4,8]",
            "selection": "existing fact-addressed strict-prior selector; no value/action/world oracle",
            "lineage": "one historical event identity; multi-path scalar parent weight is lineage sentinel only, not a cognitive aggregate",
        },
        "claim_boundary": "bounded one-history multi-coordinate ThoughtEvent read bandwidth in one live activation; not branch query/deep solver/value qualification",
        "formal_evidence": False,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    payload = target_payload()
    payload["source_identity"] = [{"path": path, "sha256": _sha256_file(project / path)} for path in SOURCE_IDENTITY_PATHS]
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return {"status": "WRITTEN", "target_sha256": payload["canonical_sha256"], "source_count": len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    doc = json.loads(target.read_text(encoding="utf-8"))
    canonical = str(doc.get("canonical_sha256", ""))
    body = {k: v for k, v in doc.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("PRED-RBW0 canonical SHA mismatch")
    for key, value in target_payload().items():
        if doc.get(key) != value:
            raise ValueError(f"PRED-RBW0 frozen target field changed: {key}")
    identities = doc.get("source_identity", [])
    if [item.get("path") for item in identities] != list(SOURCE_IDENTITY_PATHS):
        raise ValueError("PRED-RBW0 source identity path set changed")
    for item in identities:
        if _sha256_file(project / item["path"]) != item["sha256"]:
            raise ValueError(f"PRED-RBW0 frozen source changed: {item['path']}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(identities)}


def assemble(*, project: Path, target: Path, raw_root: Path, output: Path) -> dict[str, Any]:
    verification = verify_target(project=project, target=target)
    records = []
    for seed in DEVELOPMENT_SEEDS:
        path = raw_root / f"seed_{seed}.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        digest = record.pop("record_sha256")
        if _canonical_sha256(record) != digest:
            raise ValueError(f"PRED-RBW0 record SHA mismatch seed {seed}")
        record["record_sha256"] = digest
        if record["target_sha256"] != verification["target_sha256"]:
            raise ValueError("PRED-RBW0 target identity mismatch")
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
