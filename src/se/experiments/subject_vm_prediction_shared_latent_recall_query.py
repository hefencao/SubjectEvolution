"""PRED-LRQ0: branch-neutral shared latent-token ThoughtEvent recall query.

This assay holds the ThoughtEvent arena, query geometry, recall read paths and
live graph fixed while varying only request provenance, masked-out query values,
or request enablement.  It qualifies the live query/access substrate only.  It
does not qualify branch query generation, goal semantics, recursive prediction,
solver microsteps, value, planning, or long-horizon prediction.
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
    SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
    SubjectVMThoughtEventRecallRequest,
    SubjectVMTraceConfig,
    validate_subject_vm_config,
)
from ..subject_vm.thought_event import SubjectVMThoughtEventAccounting
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-LRQ0"
TARGET_SCHEMA = "se-subject-vm-pred-lrq0-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-lrq0-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-lrq0-development-report-v1"
DIAGNOSTIC_SEED_FAMILY = "707xx"
DEVELOPMENT_SEEDS = (70801, 70802, 70803, 70804)


@dataclass(frozen=True)
class Parameters:
    subjects: int = 16
    token_width: int = 8
    query_coordinates: tuple[int, ...] = (1, 3, 5, 7)
    recall_coordinates: tuple[int, ...] = (0, 2, 4, 6)
    integrator_node: int = 4
    activation_tick: int = 12
    matching_event_tick: int = 10
    distractor_event_tick: int = 11
    query_similarity_threshold: float = 0.8

    def validate(self) -> None:
        if self.subjects != 16 or self.token_width != 8:
            raise ValueError("PRED-LRQ0 subject/token width changed")
        if self.query_coordinates != (1, 3, 5, 7):
            raise ValueError("PRED-LRQ0 query coordinates changed")
        if self.recall_coordinates != (0, 2, 4, 6):
            raise ValueError("PRED-LRQ0 recall coordinates changed")
        if set(self.query_coordinates) & set(self.recall_coordinates):
            raise ValueError("PRED-LRQ0 query and read coordinates must remain disjoint")
        if self.integrator_node != 4:
            raise ValueError("PRED-LRQ0 integrator node changed")
        if (self.matching_event_tick, self.distractor_event_tick, self.activation_tick) != (10, 11, 12):
            raise ValueError("PRED-LRQ0 tick fixture changed")
        if self.query_similarity_threshold != 0.8:
            raise ValueError("PRED-LRQ0 query threshold changed")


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
            activation_clip=64.0,
            output_clip=64.0,
        ),
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=p.token_width,
            token_clip=64.0,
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
                schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
                enabled=True,
                content_mode="identity",
                min_age_ticks=1,
                max_ingress_paths=len(p.recall_coordinates),
                ingress_per_path_cost_units=1,
                query_similarity_threshold=p.query_similarity_threshold,
            ),
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _runtime(p: Parameters) -> SubjectVMRuntime:
    rows = np.arange(p.subjects, dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        _config(p),
        entity_capacity=p.subjects,
        active_rows=rows,
        entity_ids=np.arange(31_001, 31_001 + p.subjects, dtype=np.uint64),
        subject_ids=np.arange(41_001, 41_001 + p.subjects, dtype=np.uint64),
    )
    storage = runtime.storage
    assert storage is not None
    recall_nodes = np.arange(4, dtype=np.int32)
    all_nodes = np.asarray([0, 1, 2, 3, p.integrator_node], dtype=np.int32)
    storage.node_expressed[rows[:, None], all_nodes] = True
    storage.node_operator_id[rows[:, None], all_nodes] = OP_LINEAR
    storage.node_activation_period[rows[:, None], all_nodes] = np.uint16(1)
    storage.node_activation_phase[rows[:, None], recall_nodes] = np.uint8(0)
    storage.node_activation_phase[rows, p.integrator_node] = np.uint8(1)
    storage.node_recall_port[rows[:, None], recall_nodes] = np.asarray(p.recall_coordinates, dtype=np.int16)
    storage.node_recall_gate[rows[:, None], recall_nodes] = np.float32(1.0)
    weights = np.asarray([1.0, 2.0, 4.0, 8.0], dtype=np.float32)
    for edge, source in enumerate((0, 1, 2, 3)):
        storage.edge_expressed[rows, edge] = True
        storage.edge_source[rows, edge] = np.int32(source)
        storage.edge_target[rows, edge] = np.int32(p.integrator_node)
        storage.edge_forward_gate[rows, edge] = weights[edge]
        storage.edge_bandwidth[rows, edge] = np.float32(64.0)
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

    matching = np.zeros((p.subjects, p.token_width), dtype=np.float32)
    read_signs = rng.choice(np.asarray([-1.0, 1.0], dtype=np.float32), size=(p.subjects, 4))
    query_signs = rng.choice(np.asarray([-1.0, 1.0], dtype=np.float32), size=(p.subjects, 4))
    matching[:, np.asarray(p.recall_coordinates)] = read_signs * np.asarray([0.25, 0.5, 0.75, 1.0], dtype=np.float32)
    matching[:, np.asarray(p.query_coordinates)] = query_signs * np.asarray([0.6, 0.8, 1.0, 1.2], dtype=np.float32)

    # The newer distractor deliberately matches the *read* coordinates but
    # opposes the query coordinates.  A selector that leaks masked/read
    # coordinates would be tempted by the newer event; the legitimate partial
    # query scores it at -1 on the active query subspace.
    distractor = matching.copy()
    distractor[:, np.asarray(p.query_coordinates)] *= np.float32(-1.0)

    expected_ids = np.asarray([int(seed) * 10_000 + i * 2 + 1 for i in range(p.subjects)], dtype=np.uint64)
    distractor_ids = expected_ids + np.uint64(1)
    parent_count = np.zeros(p.subjects, dtype=np.uint8)
    parent_ids = np.zeros((p.subjects, arena.max_parent_count), dtype=np.uint64)
    parent_weights = np.zeros((p.subjects, arena.max_parent_count), dtype=np.float32)
    address = np.zeros((p.subjects, arena.address_width), dtype=np.float32)
    accounting = SubjectVMThoughtEventAccounting()
    for tick, ids, tokens in (
        (p.matching_event_tick, expected_ids, matching),
        (p.distractor_event_tick, distractor_ids, distractor),
    ):
        arena.append(
            SubjectVMThoughtEventAppendBatch(
                tick=tick,
                rows=rows,
                event_ids=ids,
                entity_ids=storage.owner_entity_id[rows].copy(),
                subject_ids=storage.owner_subject_id[rows].copy(),
                emitted=np.ones(p.subjects, dtype=bool),
                tokens=tokens,
                parent_count=parent_count,
                parent_event_ids=parent_ids,
                parent_weights=parent_weights,
                address_keys=address,
            ),
            owner_entity_ids=storage.owner_entity_id,
            owner_subject_ids=storage.owner_subject_id,
            accounting=accounting,
        )

    base_query = np.zeros_like(matching)
    base_query[:, np.asarray(p.query_coordinates)] = matching[:, np.asarray(p.query_coordinates)]
    # Non-query coordinates contain explicit garbage so the audit can prove
    # the mask, rather than coincidental zeros, owns query geometry.
    base_query[:, np.asarray(p.recall_coordinates)] = np.asarray([17.0, -19.0, 23.0, -29.0], dtype=np.float32)
    garbage_query = base_query.copy()
    garbage_query[:, np.asarray(p.recall_coordinates)] = np.asarray([-51.0, 57.0, -63.0, 69.0], dtype=np.float32)
    query_mask = np.zeros_like(matching, dtype=bool)
    query_mask[:, np.asarray(p.query_coordinates)] = True
    return {
        "rows": rows,
        "matching_tokens": matching,
        "distractor_tokens": distractor,
        "expected_ids": expected_ids,
        "distractor_ids": distractor_ids,
        "base_query": base_query,
        "garbage_query": garbage_query,
        "query_mask": query_mask,
    }


def _request(*, source: str, requested: bool, query: np.ndarray, query_mask: np.ndarray) -> SubjectVMThoughtEventRecallRequest:
    return SubjectVMThoughtEventRecallRequest(
        query_schema=SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
        request_source=source,
        requested=np.full(query.shape[0], bool(requested), dtype=bool),
        query_tokens=np.asarray(query, dtype=np.float32),
        query_coordinate_mask=np.asarray(query_mask, dtype=bool),
    )


def _arm(
    base: SubjectVMRuntime,
    *,
    source: str,
    requested: bool,
    query: np.ndarray,
    query_mask: np.ndarray,
    rows: np.ndarray,
    p: Parameters,
) -> dict[str, Any]:
    runtime = base.clone()
    storage = runtime.storage
    assert storage is not None
    before_calls = int(runtime.activation_accounting.activation_calls)
    before_ingress = int(runtime.thought_event_recall_accounting.ingress_paths)
    result = runtime.activate(
        rows=rows,
        input_values=np.zeros((p.subjects, 16), dtype=np.float32),
        tick=p.activation_tick,
        output_width=len(Action),
        thought_event_recall_request=_request(
            source=source,
            requested=requested,
            query=query,
            query_mask=query_mask,
        ),
        contribution_trace_rows=rows,
    )
    selection = runtime.last_thought_event_recall_selection
    if selection is None:
        raise RuntimeError("PRED-LRQ0 requires recall selection accounting")
    payload = {
        "request_source": source,
        "requested": bool(requested),
        "selected": selection.selected.astype(bool).tolist(),
        "event_ids": selection.event_ids.astype(np.uint64).astype(int).tolist(),
        "event_ticks": selection.event_ticks.astype(int).tolist(),
        "similarities": np.asarray(selection.similarities, dtype=np.float32).astype(float).tolist(),
        "selection_request_source": selection.request_source,
        "selection_query_schema": selection.query_schema,
        "active_ingress_paths": int(runtime.thought_event_recall_accounting.ingress_paths) - before_ingress,
        "activation_calls": int(runtime.activation_accounting.activation_calls) - before_calls,
        "configured_recall_node_executions": int(result.usage.recall_ingress_contributions),
        "recall_node_state": storage.node_state[rows[:, None], np.asarray([0, 1, 2, 3]), 0].astype(float).tolist(),
        "integrator_state": storage.node_state[rows, p.integrator_node, 0].astype(float).tolist(),
        "rest_action_potential": result.action_potentials[:, int(Action.REST)].astype(float).tolist(),
    }
    runtime.discard_pending_thought_tokens()
    runtime._pending_policy_causal_trace = None
    return payload


def assess_record(record: dict[str, Any]) -> dict[str, Any]:
    expected = np.asarray(record["expected_event_ids"], dtype=np.uint64)
    matching = np.asarray(record["matching_tokens"], dtype=np.float64)
    recall_coords = np.asarray(record["parameters"]["recall_coordinates"], dtype=np.int64)
    expected_read = matching[:, recall_coords]
    weights = np.asarray([1.0, 2.0, 4.0, 8.0], dtype=np.float64)
    pred = record["predictor"]
    solver = record["solver"]
    garbage = record["masked_garbage_control"]
    cut = record["request_cut"]
    active = (pred, solver, garbage)

    ids = [np.asarray(a["event_ids"], dtype=np.uint64) for a in active]
    ticks = [np.asarray(a["event_ticks"], dtype=np.int64) for a in active]
    sims = [np.asarray(a["similarities"], dtype=np.float64) for a in active]
    states = [np.asarray(a["recall_node_state"], dtype=np.float64) for a in active]
    integrators = [np.asarray(a["integrator_state"], dtype=np.float64) for a in active]
    cut_state = np.asarray(cut["recall_node_state"], dtype=np.float64)
    gates = {
        "all_active_select_expected_older_match": all(np.array_equal(v, expected) for v in ids),
        "all_active_strict_prior": all(np.all(v < int(record["activation_tick"])) for v in ticks),
        "branch_source_selection_exact": bool(np.array_equal(ids[0], ids[1]) and np.array_equal(ticks[0], ticks[1]) and np.array_equal(sims[0], sims[1])),
        "masked_garbage_selection_exact": bool(np.array_equal(ids[0], ids[2]) and np.array_equal(ticks[0], ticks[2]) and np.array_equal(sims[0], sims[2])),
        "active_similarity_exact_one": all(np.allclose(v, 1.0, rtol=0.0, atol=1e-7) for v in sims),
        "active_recall_read_exact": all(np.allclose(v, expected_read, rtol=0.0, atol=1e-7) for v in states),
        "active_downstream_integrator_exact": all(np.allclose(v, expected_read @ weights, rtol=0.0, atol=1e-6) for v in integrators),
        "request_cut_zero_selection": bool(np.all(np.asarray(cut["event_ids"], dtype=np.uint64) == 0) and not any(cut["selected"])),
        "request_cut_zero_ingress_and_state": int(cut["active_ingress_paths"]) == 0 and bool(np.allclose(cut_state, 0.0, rtol=0.0, atol=1e-7)),
        "active_ingress_exact": all(int(a["active_ingress_paths"]) == 64 for a in active),
        "single_live_activation_every_arm": all(int(a["activation_calls"]) == 1 for a in (pred, solver, garbage, cut)),
        "request_source_is_provenance_only": pred["selection_request_source"] == "neutral-predictor" and solver["selection_request_source"] == "general-solver" and pred["selection_query_schema"] == solver["selection_query_schema"],
        "request_cut_structure_preserved": int(cut["configured_recall_node_executions"]) == 64,
    }
    supported = bool(all(gates.values()))
    return {"gates": gates, "supported": supported, "status": "SUPPORTED" if supported else "NOT_SUPPORTED"}


def run_record(*, project: Path, seed: int, target_sha256: str, output_root: Path) -> dict[str, Any]:
    del project, output_root
    p = Parameters(); p.validate()
    runtime = _runtime(p)
    fixture = _append_fixture(runtime, seed=int(seed), p=p)
    rows = fixture["rows"]
    predictor = _arm(runtime, source="neutral-predictor", requested=True, query=fixture["base_query"], query_mask=fixture["query_mask"], rows=rows, p=p)
    solver = _arm(runtime, source="general-solver", requested=True, query=fixture["base_query"], query_mask=fixture["query_mask"], rows=rows, p=p)
    garbage = _arm(runtime, source="neutral-predictor-mask-control", requested=True, query=fixture["garbage_query"], query_mask=fixture["query_mask"], rows=rows, p=p)
    cut = _arm(runtime, source="general-solver", requested=False, query=fixture["base_query"], query_mask=fixture["query_mask"], rows=rows, p=p)
    record = {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "target_sha256": str(target_sha256),
        "seed": int(seed),
        "parameters": {
            **asdict(p),
            "query_coordinates": list(p.query_coordinates),
            "recall_coordinates": list(p.recall_coordinates),
        },
        "activation_tick": p.activation_tick,
        "row_count": p.subjects,
        "expected_event_ids": fixture["expected_ids"].astype(int).tolist(),
        "distractor_event_ids": fixture["distractor_ids"].astype(int).tolist(),
        "matching_tokens": fixture["matching_tokens"].astype(float).tolist(),
        "distractor_tokens": fixture["distractor_tokens"].astype(float).tolist(),
        "query_mask": fixture["query_mask"].astype(bool).tolist(),
        "predictor": predictor,
        "solver": solver,
        "masked_garbage_control": garbage,
        "request_cut": cut,
    }
    record["assessment"] = assess_record(record)
    body = {k: v for k, v in record.items() if k != "record_sha256"}
    record["record_sha256"] = _canonical_sha256(body)
    return record


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


SOURCE_IDENTITY_PATHS = (
    "src/se/subject_vm/association.py",
    "src/se/subject_vm/config.py",
    "src/se/subject_vm/recall_request.py",
    "src/se/subject_vm/thought_event.py",
    "src/se/subject_vm/runtime.py",
    "src/se/subject_vm/__init__.py",
    "src/se/experiments/subject_vm_prediction_shared_latent_recall_query.py",
    "tests/test_subject_vm_pred_lrq0_shared_latent_query.py",
    "tests/test_subject_vm_pred_lrq0_shared_latent_query_experiment.py",
    "studies/d1z_subject_vm_prediction_shared_latent_recall_query_plrq0_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_shared_latent_recall_query_plrq0_v1/independent_assessment.py",
    "studies/d1z_subject_vm_prediction_shared_latent_recall_query_plrq0_v1/LOCAL_RUN_COMMANDS.md",
    "docs/results/PRED_LRQ0_SHARED_LATENT_TOKEN_RECALL_OWNER_AUDIT.md",
    "docs/迭代/v0.193_深度预测共享召回与latent思维状态对齐.md",
    "docs/迭代/v0.193_PRED_LRQ0_共享latent_token召回查询.md",
)


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "diagnostic_seed_family_excluded": DIAGNOSTIC_SEED_FAMILY,
        "parameters": {
            **asdict(p),
            "query_coordinates": list(p.query_coordinates),
            "recall_coordinates": list(p.recall_coordinates),
        },
        "stop_conditions": [
            "Stop if qualification requires a branch-local memory/similarity network, Goal semantic port, multi-history merge, planner/Q/value/rollout or topology owner.",
            "Stop if request_source, masked-out query coordinates or branch-specific threshold changes memory selection semantics.",
            "Stop if the same partial latent-token query and arena do not select the same strict-prior ThoughtEvent across predictor and solver request provenance.",
            "Do not infer learned query generation, recursive prediction failure recall, cognitive microsteps, long-horizon prediction or whole-policy optimization from this route assay.",
        ],
        "support_conditions": [
            "All 16 rows per fresh seed select the frozen older matching ThoughtEvent for predictor, solver and masked-garbage-control arms, with strict-prior identity and similarity 1.0.",
            "Predictor and solver requests with identical query/mask are event/tick/similarity/recalled-state exact despite different request_source provenance.",
            "Changing all masked-out query coordinates leaves event/tick/similarity/recalled-state exact.",
            "The selected historical token exposes the disjoint frozen read coordinates (0,2,4,6) and downstream integrator exactly in the same single live activation.",
            "Request-cut preserves configured recall structure but produces zero selected event and zero active ingress; independent raw-only assessor reproduces all gates for every fresh seed.",
        ],
        "protocol": {
            "memory": "one older latent-query-matching ThoughtEvent and one newer distractor per subject; same prepared arena cloned to all arms",
            "query": "partial token query on coordinates [1,3,5,7]; masked/read coordinates [0,2,4,6] contain deliberate garbage and do not participate in similarity",
            "read": "PRED-RBW0 multi-coordinate ingress reads disjoint token coordinates [0,2,4,6] through four recall nodes into one fixed audit-only integrator",
            "branch_sources": "neutral-predictor and general-solver differ only in request_source provenance; memory owner threshold/tie-break are fixed",
            "controls": "masked-garbage-control changes only excluded query coordinates; request-cut sets requested=false while keeping recall structure",
            "selection": "shared value-neutral token cosine primitive plus strict-prior ThoughtEvent arena; no current-fact address, value/action/world oracle",
        },
        "claim_boundary": "bounded branch-neutral partial latent-token query into one shared ThoughtEvent owner plus disjoint multi-coordinate read in one live activation; not learned query generation, recursive prediction, deep solver, value or long-horizon qualification",
        "formal_evidence": False,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    payload = target_payload()
    payload["source_identity"] = [
        {"path": path, "sha256": _sha256_file(project / path)} for path in SOURCE_IDENTITY_PATHS
    ]
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return {"status": "WRITTEN", "target_sha256": payload["canonical_sha256"], "source_count": len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    doc = json.loads(target.read_text(encoding="utf-8"))
    canonical = str(doc.get("canonical_sha256", ""))
    body = {k: v for k, v in doc.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("PRED-LRQ0 canonical SHA mismatch")
    for key, value in target_payload().items():
        if doc.get(key) != value:
            raise ValueError(f"PRED-LRQ0 frozen target field changed: {key}")
    identities = doc.get("source_identity", [])
    if [item.get("path") for item in identities] != list(SOURCE_IDENTITY_PATHS):
        raise ValueError("PRED-LRQ0 source identity path set changed")
    for item in identities:
        if _sha256_file(project / item["path"]) != item["sha256"]:
            raise ValueError(f"PRED-LRQ0 frozen source changed: {item['path']}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(identities)}


def assemble(*, project: Path, target: Path, raw_root: Path, output: Path) -> dict[str, Any]:
    verification = verify_target(project=project, target=target)
    records = []
    for seed in DEVELOPMENT_SEEDS:
        path = raw_root / f"seed_{seed}.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        digest = record.pop("record_sha256")
        if _canonical_sha256(record) != digest:
            raise ValueError(f"PRED-LRQ0 record SHA mismatch seed {seed}")
        record["record_sha256"] = digest
        if record["target_sha256"] != verification["target_sha256"]:
            raise ValueError("PRED-LRQ0 target identity mismatch")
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
