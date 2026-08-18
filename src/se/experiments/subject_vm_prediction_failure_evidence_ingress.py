"""PRED-FEI0: recalled historical prediction-error ingress through existing feedback owner."""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any
import hashlib
import json

import numpy as np

from ..policy import Action
from ..subject_vm import (
    OP_LINEAR,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA,
    SUBJECT_VM_PREDICTION_ERROR_INGRESS_SCHEMA,
    SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_SCHEMA,
    SubjectVMFeedbackIngressConfig,
    SubjectVMThoughtEventRecallRequest,
    subject_vm_feedback_event_width,
    subject_vm_prediction_error_feedback_start,
    subject_vm_recalled_prediction_error_feedback_start,
    validate_subject_vm_config,
)
from . import subject_vm_prediction_failure_evidence as pfe0
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-FEI0"
TARGET_SCHEMA = "se-subject-vm-pred-fei0-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-fei0-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-fei0-development-report-v1"
DIAGNOSTIC_SEED_FAMILY = "711xx"
DEVELOPMENT_SEEDS = (71201, 71202, 71203, 71204)


@dataclass(frozen=True)
class Parameters:
    subjects: int = 16
    token_width: int = 8
    query_coordinates: tuple[int, ...] = (1, 3, 5, 7)
    recall_coordinates: tuple[int, ...] = (0, 2, 4, 6)
    activation_tick: int = 12
    matching_event_tick: int = 10
    distractor_event_tick: int = 11
    query_similarity_threshold: float = 0.8
    historical_error_gate: float = 2.0

    def validate(self) -> None:
        if (self.subjects, self.token_width) != (16, 8):
            raise ValueError("PRED-FEI0 fixture changed")
        if self.query_coordinates != (1, 3, 5, 7) or self.recall_coordinates != (0, 2, 4, 6):
            raise ValueError("PRED-FEI0 coordinate fixture changed")
        if self.query_similarity_threshold != 0.8:
            raise ValueError("PRED-FEI0 threshold changed")
        if self.historical_error_gate != 2.0:
            raise ValueError("PRED-FEI0 feedback gate changed")


def _feedback(*, latest_error: bool = False) -> SubjectVMFeedbackIngressConfig:
    return SubjectVMFeedbackIngressConfig(
        schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
        enabled=True,
        fact_clip=8.0,
        max_ingress_paths=8,
        prediction_error_schema=(
            SUBJECT_VM_PREDICTION_ERROR_INGRESS_SCHEMA
            if latest_error
            else SUBJECT_VM_PREDICTION_ERROR_INGRESS_DISABLED_SCHEMA
        ),
        prediction_error_clip=8.0 if latest_error else 0.0,
        recalled_prediction_error_schema=SUBJECT_VM_RECALLED_PREDICTION_ERROR_INGRESS_SCHEMA,
        recalled_prediction_error_clip=8.0,
    )


def _config(p: Parameters):
    base = pfe0._config(pfe0.Parameters(
        subjects=p.subjects,
        token_width=p.token_width,
        query_coordinates=p.query_coordinates,
        recall_coordinates=p.recall_coordinates,
        activation_tick=p.activation_tick,
        matching_event_tick=p.matching_event_tick,
        distractor_event_tick=p.distractor_event_tick,
        query_similarity_threshold=p.query_similarity_threshold,
    ))
    cfg = replace(base, feedback_ingress=_feedback(latest_error=False))
    validate_subject_vm_config(cfg)
    return cfg


def _runtime(p: Parameters):
    rows = np.arange(p.subjects, dtype=np.int32)
    rt = pfe0.SubjectVMRuntime.initialize(
        _config(p),
        entity_capacity=p.subjects,
        active_rows=rows,
        entity_ids=np.arange(71001, 71001 + p.subjects, dtype=np.uint64),
        subject_ids=np.arange(81001, 81001 + p.subjects, dtype=np.uint64),
    )
    storage = rt.storage
    assert storage is not None
    # Preserve PFE0/RBW0 multi-coordinate recall read paths on nodes 0..3.
    recall_nodes = np.arange(4, dtype=np.int32)
    storage.node_expressed[rows[:, None], recall_nodes] = True
    storage.node_operator_id[rows[:, None], recall_nodes] = OP_LINEAR
    storage.node_activation_period[rows[:, None], recall_nodes] = 1
    storage.node_recall_port[rows[:, None], recall_nodes] = np.asarray(p.recall_coordinates, dtype=np.int16)
    storage.node_recall_gate[rows[:, None], recall_nodes] = 1.0

    # Node 4 consumes one historical error coordinate per row and emits to one Action port.
    node = 4
    storage.node_expressed[rows, node] = True
    storage.node_operator_id[rows, node] = OP_LINEAR
    storage.node_activation_period[rows, node] = 1
    start = subject_vm_recalled_prediction_error_feedback_start(rt.cfg.feedback_ingress)
    primary_coords = rows % 21
    storage.node_feedback_port[rows, node] = (start + primary_coords).astype(np.int16)
    storage.node_feedback_gate[rows, node] = np.float32(p.historical_error_gate)
    storage.node_output_port[rows, node] = (rows % len(Action)).astype(np.int16)
    storage.node_output_gate[rows, node] = 1.0
    storage.validate_internal()
    return rt


def _request(fixture: dict[str, Any], p: Parameters, *, source: str, requested: bool = True):
    return SubjectVMThoughtEventRecallRequest(
        query_schema=pfe0.SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
        request_source=source,
        requested=np.full(p.subjects, requested, dtype=bool),
        query_tokens=fixture["query"],
        query_coordinate_mask=fixture["mask"],
    )


def _arm(base, *, source: str, request_cut: bool, evidence_cut: bool, fixture: dict[str, Any], p: Parameters) -> dict[str, Any]:
    rt = base.clone()
    trace = rt.trace_storage
    assert trace is not None
    if evidence_cut:
        assert trace.prediction_evidence_valid is not None
        trace.prediction_evidence_valid[:] = False
    request = _request(fixture, p, source=source, requested=not request_cut)
    result = rt.activate(
        rows=fixture["rows"],
        input_values=np.zeros((p.subjects, 16), dtype=np.float32),
        tick=p.activation_tick,
        output_width=len(Action),
        contribution_trace_rows=fixture["rows"],
        thought_event_recall_request=request,
    )
    selection = rt.last_thought_event_recall_selection
    assert selection is not None
    output_ports = np.arange(p.subjects, dtype=np.int32) % len(Action)
    selected_outputs = result.action_potentials[np.arange(p.subjects), output_ports]
    primary_coords = np.arange(p.subjects, dtype=np.int32) % 21
    expected_error = fixture["expected_error"][np.arange(p.subjects), primary_coords]
    expected_output = expected_error * np.float32(p.historical_error_gate)
    trace_records = result.contribution_trace.records if result.contribution_trace is not None else []
    historical_ids = [int(record["recalled_prediction_error_event_id"]) for record in trace_records]
    historical_ticks = [int(record["recalled_prediction_error_event_tick"]) for record in trace_records]
    feedback_values = []
    for record in trace_records:
        node = next(item for item in record["node_activations"] if int(item["node_index"]) == 4)
        feedback_values.append(float(node["feedback_value"]))
    return {
        "request_source": source,
        "event_ids": selection.event_ids.astype(int).tolist(),
        "event_ticks": selection.event_ticks.astype(int).tolist(),
        "similarities": np.asarray(selection.similarities, dtype=np.float32).astype(float).tolist(),
        "historical_error_event_ids": historical_ids,
        "historical_error_event_ticks": historical_ticks,
        "historical_feedback_values": feedback_values,
        "selected_outputs": selected_outputs.astype(float).tolist(),
        "expected_outputs": expected_output.astype(float).tolist(),
        "selected_historical_error_rows": int(rt.feedback_ingress_accounting.selected_recalled_prediction_error_rows),
        "active_feedback_paths": int(rt.feedback_ingress_accounting.active_path_units),
    }


def assess_record(record: dict[str, Any]) -> dict[str, Any]:
    expected_ids = np.asarray(record["expected_event_ids"], dtype=np.uint64)
    expected_ticks = np.full(expected_ids.size, int(record["parameters"]["matching_event_tick"]), dtype=np.int64)
    expected_primary_error = np.asarray(record["expected_primary_error"], dtype=float)
    gate = float(record["parameters"]["historical_error_gate"])
    expected_outputs = expected_primary_error * gate
    intact = record["intact"]
    solver = record["solver"]
    request_cut = record["request_cut"]
    evidence_cut = record["evidence_cut"]

    def arr(arm: dict[str, Any], key: str, dtype=float) -> np.ndarray:
        return np.asarray(arm[key], dtype=dtype)

    gates = {
        "intact_selects_expected_event": np.array_equal(arr(intact, "event_ids", np.uint64), expected_ids),
        "solver_selects_expected_event": np.array_equal(arr(solver, "event_ids", np.uint64), expected_ids),
        "branch_selection_exact": np.array_equal(arr(intact, "event_ids", np.uint64), arr(solver, "event_ids", np.uint64))
        and np.array_equal(arr(intact, "similarities"), arr(solver, "similarities")),
        "historical_event_identity_exact": np.array_equal(arr(intact, "historical_error_event_ids", np.uint64), expected_ids)
        and np.array_equal(arr(intact, "historical_error_event_ticks", np.int64), expected_ticks),
        "historical_feedback_exact": np.allclose(arr(intact, "historical_feedback_values"), expected_primary_error, rtol=0, atol=1e-7),
        "same_activation_output_exact": np.allclose(arr(intact, "selected_outputs"), expected_outputs, rtol=0, atol=1e-7),
        "branch_graph_effect_exact": np.allclose(arr(intact, "selected_outputs"), arr(solver, "selected_outputs"), rtol=0, atol=1e-7)
        and np.array_equal(arr(intact, "historical_error_event_ids", np.uint64), arr(solver, "historical_error_event_ids", np.uint64)),
        "all_intact_rows_ingress": int(intact["selected_historical_error_rows"]) == expected_ids.size,
        "request_cut_zero_selection": np.all(arr(request_cut, "event_ids", np.uint64) == 0),
        "request_cut_zero_historical_ingress": int(request_cut["selected_historical_error_rows"]) == 0
        and np.allclose(arr(request_cut, "selected_outputs"), 0.0),
        "evidence_cut_selection_preserved": np.array_equal(arr(evidence_cut, "event_ids", np.uint64), expected_ids),
        "evidence_cut_zero_historical_ingress": int(evidence_cut["selected_historical_error_rows"]) == 0
        and np.allclose(arr(evidence_cut, "selected_outputs"), 0.0)
        and np.all(arr(evidence_cut, "historical_error_event_ids", np.uint64) == 0),
        "latest_historical_segments_disjoint": bool(record["segment_contract"]["address_disjoint"])
        and int(record["segment_contract"]["historical_start_with_latest"])
        == int(record["segment_contract"]["latest_start"]) + 21,
    }
    supported = bool(all(gates.values()))
    return {"gates": {k: bool(v) for k, v in gates.items()}, "supported": supported, "status": "SUPPORTED" if supported else "NOT_SUPPORTED"}


def run_record(*, project: Path, seed: int, target_sha256: str, output_root: Path) -> dict[str, Any]:
    del project, output_root
    p = Parameters(); p.validate()
    base = _runtime(p)
    fixture = pfe0._append_fixture(
        base,
        seed,
        pfe0.Parameters(
            subjects=p.subjects,
            token_width=p.token_width,
            query_coordinates=p.query_coordinates,
            recall_coordinates=p.recall_coordinates,
            activation_tick=p.activation_tick,
            matching_event_tick=p.matching_event_tick,
            distractor_event_tick=p.distractor_event_tick,
            query_similarity_threshold=p.query_similarity_threshold,
        ),
    )
    primary_coords = np.arange(p.subjects, dtype=np.int32) % 21
    expected_primary = fixture["expected_error"][np.arange(p.subjects), primary_coords]
    recalled_only = _feedback(latest_error=False)
    both = _feedback(latest_error=True)
    segment_contract = {
        "latest_start": int(subject_vm_prediction_error_feedback_start(both)),
        "historical_start_without_latest": int(subject_vm_recalled_prediction_error_feedback_start(recalled_only)),
        "historical_start_with_latest": int(subject_vm_recalled_prediction_error_feedback_start(both)),
        "width_without_latest": int(subject_vm_feedback_event_width(recalled_only)),
        "width_with_latest": int(subject_vm_feedback_event_width(both)),
        "address_disjoint": bool(
            subject_vm_recalled_prediction_error_feedback_start(both)
            == subject_vm_prediction_error_feedback_start(both) + 21
        ),
    }
    rec = {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "target_sha256": target_sha256,
        "seed": int(seed),
        "parameters": {**asdict(p), "query_coordinates": list(p.query_coordinates), "recall_coordinates": list(p.recall_coordinates)},
        "expected_event_ids": fixture["match_ids"].astype(int).tolist(),
        "expected_primary_error": expected_primary.astype(float).tolist(),
        "segment_contract": segment_contract,
        "intact": _arm(base, source="neutral-predictor", request_cut=False, evidence_cut=False, fixture=fixture, p=p),
        "solver": _arm(base, source="general-solver", request_cut=False, evidence_cut=False, fixture=fixture, p=p),
        "request_cut": _arm(base, source="neutral-predictor-request-cut", request_cut=True, evidence_cut=False, fixture=fixture, p=p),
        "evidence_cut": _arm(base, source="general-solver-evidence-cut", request_cut=False, evidence_cut=True, fixture=fixture, p=p),
    }
    rec["assessment"] = assess_record(rec)
    rec["record_sha256"] = _canonical_sha256({k: v for k, v in rec.items() if k != "record_sha256"})
    return rec


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


SOURCE_IDENTITY_PATHS = (
    "src/se/subject_vm/config.py",
    "src/se/subject_vm/feedback_ingress.py",
    "src/se/subject_vm/feedback_plasticity.py",
    "src/se/subject_vm/runtime.py",
    "src/se/subject_vm/activation.py",
    "src/se/subject_vm/trace.py",
    "src/se/experiments/subject_vm_prediction_failure_evidence.py",
    "src/se/experiments/subject_vm_prediction_failure_evidence_ingress.py",
    "tests/test_subject_vm_pred_fei0_historical_failure_evidence_ingress.py",
    "tests/test_subject_vm_pred_fei0_historical_failure_evidence_ingress_experiment.py",
    "studies/d1z_subject_vm_prediction_failure_evidence_ingress_pfei0_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_failure_evidence_ingress_pfei0_v1/independent_assessment.py",
    "studies/d1z_subject_vm_prediction_failure_evidence_ingress_pfei0_v1/LOCAL_RUN_COMMANDS.md",
    "docs/results/PRED_FEI0_HISTORICAL_FAILURE_EVIDENCE_INGRESS_OWNER_AUDIT.md",
    "docs/迭代/v0.193_PRED_FEI0_历史预测失败证据反馈接入.md",
)


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "diagnostic_seed_family_excluded": DIAGNOSTIC_SEED_FAMILY,
        "parameters": {**asdict(p), "query_coordinates": list(p.query_coordinates), "recall_coordinates": list(p.recall_coordinates)},
        "stop_conditions": [
            "Stop if historical evidence requires overwriting or loosening existing latest prediction-error event/tick freshness semantics; historical error must use an independent extension segment.",
            "Stop if qualification requires prediction-specific memory, semantic failure ontology, fixed goal/desire ports, Q/value/planner/rollout or cognitive microsteps.",
            "Stop if request/evidence cuts change Shared Recall selection, current latest-error segment or ordinary physical trace.",
            "Do not infer learned next-query generation, recursive deep reasoning, long-horizon planning/value or whole-policy optimization from historical error ingress availability.",
        ],
        "support_conditions": [
            "All 16 rows per fresh seed select the frozen older matching historical event and expose its primary clipped prediction-error coordinate through existing node_feedback_port in the same live activation.",
            "Neutral-predictor and general-solver request_source provenance produce branch-exact selection and historical-error graph effect for identical query/arena.",
            "Request-cut yields zero historical selection/ingress; evidence-cut preserves the same historical memory selection but yields zero historical-error ingress/output.",
            "Historical and latest current prediction-error coordinate segments remain address-disjoint; independent raw-only assessor reproduces all gates.",
        ],
        "protocol": {
            "selection": "reuse PRED-LRQ0 partial latent-token Shared Recall over one older matching event and one newer query-opposed distractor",
            "ingress": "selected trace-event clipped error[21] enters a default-off independent existing-feedback segment; one ordinary graph node reads the per-row primary historical error coordinate",
            "controls": "predictor vs solver request_source provenance, request-cut, evidence-cut, and latest-vs-historical segment address audit",
            "forbidden": "no failure_reason one-hot, no duplicate predicted/realized ingress, no automatic next-query/deep-solver mechanism",
        },
        "claim_boundary": "bounded historical selected-event prediction-error ingress into the same current Subject Graph activation through the existing feedback owner; not automatic failure-conditioned query generation, cognitive microsteps, value or planning",
        "formal_evidence": False,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    d = target_payload()
    d["source_identity"] = [{"path": p, "sha256": _sha(project / p)} for p in SOURCE_IDENTITY_PATHS]
    d["canonical_sha256"] = _canonical_sha256(d)
    _write_json(output, d)
    return {"status": "WRITTEN", "target_sha256": d["canonical_sha256"], "source_count": len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    d = json.loads(target.read_text())
    canon = d.get("canonical_sha256", "")
    body = {k: v for k, v in d.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canon:
        raise ValueError("PRED-FEI0 canonical SHA mismatch")
    for key, value in target_payload().items():
        if d.get(key) != value:
            raise ValueError(f"PRED-FEI0 frozen target field changed: {key}")
    ids = d.get("source_identity", [])
    if [x.get("path") for x in ids] != list(SOURCE_IDENTITY_PATHS):
        raise ValueError("PRED-FEI0 source identity path set changed")
    for item in ids:
        if _sha(project / item["path"]) != item["sha256"]:
            raise ValueError(f"PRED-FEI0 frozen source changed: {item['path']}")
    return {"status": "VERIFIED", "target_sha256": canon, "source_count": len(ids)}


def assemble(*, project: Path, target: Path, raw_root: Path, output: Path) -> dict[str, Any]:
    verified = verify_target(project=project, target=target)
    records = []
    for seed in DEVELOPMENT_SEEDS:
        r = json.loads((raw_root / f"seed_{seed}.json").read_text())
        digest = r.pop("record_sha256")
        if _canonical_sha256(r) != digest:
            raise ValueError(f"PRED-FEI0 record SHA mismatch {seed}")
        r["record_sha256"] = digest
        if r["target_sha256"] != verified["target_sha256"]:
            raise ValueError("PRED-FEI0 target mismatch")
        records.append(r)
    report = {
        "schema": REPORT_SCHEMA,
        "stage": STAGE,
        "target_sha256": verified["target_sha256"],
        "source_count": len(records),
        "supported_source_count": sum(bool(r["assessment"]["supported"]) for r in records),
        "all_supported": all(bool(r["assessment"]["supported"]) for r in records),
        "statuses": {str(r["seed"]): r["assessment"]["status"] for r in records},
        "record_sha256": {str(r["seed"]): r["record_sha256"] for r in records},
        "claim_boundary": target_payload()["claim_boundary"],
    }
    _write_json(output, report)
    return report
