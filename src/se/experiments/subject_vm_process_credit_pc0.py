"""PRED-PC0: identity-bound cognition process-credit component assay."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any
import hashlib
import json

import numpy as np

from ..subject_vm.activation import execute_activation
from ..subject_vm.config import (
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMRegionConfig,
    SubjectVMTraceConfig,
    validate_subject_vm_config,
)
from ..subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG, SubjectVMStorage
from ..subject_vm.thought_event import make_internal_thought_event_ids
from ..subject_vm.process_supervision import (
    PROCESS_ASPECT_PREDICTION,
    PROCESS_ASPECT_REQUEST,
    PROCESS_ASPECT_TERMINAL,
    PROCESS_ASSESSOR_MANUAL_TASK,
    PROCESS_ASSESSOR_OBJECTIVE,
    SubjectVMProcessAssessmentBatch,
    SubjectVMProcessEligibilitySnapshotBatch,
    apply_direct_process_supervision,
    capture_process_eligibility_delta,
)
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-PC0"
TARGET_SCHEMA = "se-subject-vm-pred-pc0-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-pc0-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-pc0-development-report-v1"
DIAGNOSTIC_SEEDS = tuple(range(74091, 74101))
DEVELOPMENT_SEEDS = tuple(range(74101, 74109))
RECODINGS = ("request-positive", "prediction-positive")
ARMS = ("process-credit", "terminal-only", "shuffled-process", "process-cut")


@dataclass(frozen=True)
class Parameters:
    training_episodes: int = 4
    step_scale: float = 0.125
    minimum_process_margin: float = 0.5
    minimum_wrong_margin: float = 0.5
    equality_tolerance: float = 1e-7

    def validate(self) -> None:
        if self != Parameters():
            raise ValueError("PRED-PC0 frozen parameter contract changed")


def _cfg() -> SubjectVMConfig:
    regions = tuple(SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1) for name in SUBJECT_VM_REGION_NAMES)
    cfg = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3B_SCHEMA,
        node_state_width=2,
        regions=regions,
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=4,
            token_clip=8.0,
            capacity_per_subject=8,
            retention_ticks=16,
        ),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
            decay=0.99,
            clip=8.0,
            max_age_ticks=8,
        ),
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
            enabled=True,
            fact_clip=8.0,
            max_ingress_paths=4,
        ),
        feedback_plasticity=SubjectVMFeedbackPlasticityConfig(
            schema=SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
            enabled=True,
            modulation_clip=4.0,
            step_scale=0.25,
            node_bias_delta_clip=0.25,
            edge_forward_gate_delta_clip=0.25,
            node_bias_bound=4.0,
            edge_forward_gate_bound=2.0,
            max_l1_delta_per_tick=1.0,
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _storage() -> SubjectVMStorage:
    s = SubjectVMStorage(_cfg(), 1)
    s.initialize_rows(np.asarray([0], dtype=np.int32), np.asarray([1001], dtype=np.uint64), np.asarray([2001], dtype=np.uint64))
    s.node_expressed[0, :4] = True
    s.node_activation_phase[0, 0:2] = np.uint16(0)
    s.node_activation_phase[0, 2:4] = np.uint16(1)
    s.node_input_port[0, 0] = np.int16(0)
    s.node_input_port[0, 1] = np.int16(1)
    s.node_input_gate[0, 0:2] = np.float32(1.0)
    for edge, source, target in ((0, 0, 2), (1, 1, 3)):
        s.edge_expressed[0, edge] = True
        s.edge_source[0, edge] = np.int32(source)
        s.edge_target[0, edge] = np.int32(target)
        s.edge_forward_gate[0, edge] = np.float32(1.0)
        s.edge_bandwidth[0, edge] = np.float32(8.0)
        s.edge_phase_mask[0, edge] = ACTIVATION_PHASE_MASK
        s.plasticity_flags[0, edge] = LOCAL_ELIGIBILITY_FLAG
        s.edge_eligibility_gate[0, edge] = np.float32(1.0)
    s.validate_internal()
    return s


def _clear_local_eligibility(s: SubjectVMStorage) -> None:
    s.node_eligibility_value[:] = 0.0
    s.node_eligibility_fast_value[:] = 0.0
    s.node_eligibility_age[:] = 0
    s.eligibility_value[:] = 0.0
    s.eligibility_fast_value[:] = 0.0
    s.eligibility_age[:] = 0
    s.eligibility_last_tick[:] = -1


def _step_snapshot(s: SubjectVMStorage, *, tick: int, ordinal: int, input_port: int, activity: float) -> SubjectVMProcessEligibilitySnapshotBatch:
    rows = np.asarray([0], dtype=np.int32)
    before_node = s.node_eligibility_value[rows].copy()
    before_edge = s.eligibility_value[rows].copy()
    inputs = np.zeros((1, 16), dtype=np.float32)
    inputs[0, input_port] = np.float32(activity)
    execute_activation(
        s,
        rows=rows,
        input_values=inputs,
        tick=int(tick),
        output_width=8,
        enable_learning_writes=True,
        enable_eligibility_writes=True,
        enable_feedback_plasticity_writes=False,
    )
    event_ids = make_internal_thought_event_ids(s.owner_entity_id[rows], tick=int(tick), cognition_ordinal=int(ordinal))
    return capture_process_eligibility_delta(
        s,
        rows=rows,
        target_event_ids=event_ids,
        cognition_ordinals=np.asarray([ordinal], dtype=np.uint8),
        before_node_values=before_node,
        before_edge_values=before_edge,
        tick=int(tick),
    )


def _assessment(snapshot: SubjectVMProcessEligibilitySnapshotBatch, *, aspect: int, score: float, source: int, tick: int) -> SubjectVMProcessAssessmentBatch:
    return SubjectVMProcessAssessmentBatch(
        tick=int(tick),
        rows=snapshot.rows.copy(),
        target_event_ids=snapshot.target_event_ids.copy(),
        cognition_ordinals=snapshot.cognition_ordinals.copy(),
        aspect_kinds=np.asarray([aspect], dtype=np.uint8),
        assessor_source_kinds=np.asarray([source], dtype=np.uint8),
        assessor_subject_ids=np.asarray([0], dtype=np.uint64),
        score_values=np.asarray([[score, 0.0]], dtype=np.float32),
        score_mask=np.asarray([[True, False]], dtype=bool),
        evidence=np.asarray([1.0], dtype=np.float32),
        provenance_event_ids=np.asarray([0], dtype=np.uint64),
        delay_ticks=np.asarray([0], dtype=np.uint32),
    )


def _combined_terminal_snapshot(a: SubjectVMProcessEligibilitySnapshotBatch, b: SubjectVMProcessEligibilitySnapshotBatch, *, tick: int) -> SubjectVMProcessEligibilitySnapshotBatch:
    event_ids = make_internal_thought_event_ids(np.asarray([1001], dtype=np.uint64), tick=int(tick), cognition_ordinal=3)
    return SubjectVMProcessEligibilitySnapshotBatch(
        tick=int(tick),
        rows=np.asarray([0], dtype=np.int32),
        target_event_ids=event_ids,
        cognition_ordinals=np.asarray([3], dtype=np.uint8),
        node_values=(a.node_values + b.node_values).astype(np.float32),
        edge_values=(a.edge_values + b.edge_values).astype(np.float32),
    )


def _desired_scores(recoding: str) -> tuple[float, float]:
    if recoding == "request-positive":
        return 1.0, -1.0
    if recoding == "prediction-positive":
        return -1.0, 1.0
    raise ValueError(recoding)


def _train_arm(*, seed: int, recoding: str, arm: str, p: Parameters) -> dict[str, Any]:
    if arm not in ARMS or recoding not in RECODINGS:
        raise ValueError("PRED-PC0 arm/recoding invalid")
    s = _storage()
    rng = np.random.default_rng(seed)
    request_score, prediction_score = _desired_scores(recoding)
    score_log: list[dict[str, Any]] = []
    for episode in range(p.training_episodes):
        _clear_local_eligibility(s)
        tick = 10 + episode
        activity = float(rng.uniform(0.9, 1.1))
        request = _step_snapshot(s, tick=tick, ordinal=1, input_port=0, activity=activity)
        prediction = _step_snapshot(s, tick=tick, ordinal=2, input_port=1, activity=activity)
        req_assess = _assessment(request, aspect=int(PROCESS_ASPECT_REQUEST), score=request_score, source=int(PROCESS_ASSESSOR_MANUAL_TASK), tick=tick)
        pred_assess = _assessment(prediction, aspect=int(PROCESS_ASPECT_PREDICTION), score=prediction_score, source=int(PROCESS_ASSESSOR_MANUAL_TASK), tick=tick)
        req_assess.validate(s); pred_assess.validate(s)
        applied: list[float] = []
        if arm == "process-credit":
            applied.append(float(apply_direct_process_supervision(s, snapshot=request, assessment=req_assess, step_scale=p.step_scale).applied_l1_delta[0]))
            applied.append(float(apply_direct_process_supervision(s, snapshot=prediction, assessment=pred_assess, step_scale=p.step_scale).applied_l1_delta[0]))
        elif arm == "shuffled-process":
            # Same scores, same steps, only identity binding is swapped.
            wrong_req = _assessment(request, aspect=int(PROCESS_ASPECT_REQUEST), score=prediction_score, source=int(PROCESS_ASSESSOR_MANUAL_TASK), tick=tick)
            wrong_pred = _assessment(prediction, aspect=int(PROCESS_ASPECT_PREDICTION), score=request_score, source=int(PROCESS_ASSESSOR_MANUAL_TASK), tick=tick)
            applied.append(float(apply_direct_process_supervision(s, snapshot=request, assessment=wrong_req, step_scale=p.step_scale).applied_l1_delta[0]))
            applied.append(float(apply_direct_process_supervision(s, snapshot=prediction, assessment=wrong_pred, step_scale=p.step_scale).applied_l1_delta[0]))
        elif arm == "terminal-only":
            terminal = _combined_terminal_snapshot(request, prediction, tick=tick)
            # One identical positive terminal outcome says that the trajectory participated
            # in success, but carries no information about which symmetric cognition step
            # earned positive versus negative process credit.
            ta = _assessment(terminal, aspect=int(PROCESS_ASPECT_TERMINAL), score=1.0, source=int(PROCESS_ASSESSOR_OBJECTIVE), tick=tick)
            applied.append(float(apply_direct_process_supervision(s, snapshot=terminal, assessment=ta, step_scale=p.step_scale).applied_l1_delta[0]))
        elif arm == "process-cut":
            pass
        score_log.append({
            "episode": episode,
            "activity": activity,
            "request_score": request_score,
            "prediction_score": prediction_score,
            "applied_l1": applied,
            "learned": s.edge_learned_forward_gate_delta[0, :2].astype(float).tolist(),
        })
    learned = s.edge_learned_forward_gate_delta[0, :2].astype(np.float64)
    desired_margin = request_score * float(learned[0] - learned[1])
    return {
        "learned_edge_delta": learned.tolist(),
        "desired_margin": desired_margin,
        "score_log": score_log,
        "unrelated_edge_delta_l1": float(np.sum(np.abs(s.edge_learned_forward_gate_delta[0, 2:]), dtype=np.float64)),
        "node_learned_delta_l1": float(np.sum(np.abs(s.node_learned_bias_delta[0]), dtype=np.float64)),
    }


def assess_record(record: dict[str, Any], p: Parameters = Parameters()) -> dict[str, Any]:
    p.validate()
    gates: dict[str, bool] = {}
    for recoding in RECODINGS:
        by = record["recodings"][recoding]
        process = by["process-credit"]
        terminal = by["terminal-only"]
        shuffled = by["shuffled-process"]
        cut = by["process-cut"]
        ps = np.asarray(process["learned_edge_delta"], dtype=np.float64)
        ts = np.asarray(terminal["learned_edge_delta"], dtype=np.float64)
        ss = np.asarray(shuffled["learned_edge_delta"], dtype=np.float64)
        cs = np.asarray(cut["learned_edge_delta"], dtype=np.float64)
        request_positive = recoding == "request-positive"
        expected = np.asarray([1.0, -1.0] if request_positive else [-1.0, 1.0])
        gates[f"{recoding}|process_direction"] = bool(np.all(expected * ps > 0.0))
        gates[f"{recoding}|process_margin"] = float(process["desired_margin"]) >= p.minimum_process_margin
        gates[f"{recoding}|shuffled_wrong_direction"] = bool(np.all(expected * ss < 0.0) and float(shuffled["desired_margin"]) <= -p.minimum_wrong_margin)
        gates[f"{recoding}|terminal_identity_ambiguous"] = bool(abs(float(ts[0]-ts[1])) <= p.equality_tolerance and float(terminal["desired_margin"]) <= p.equality_tolerance)
        gates[f"{recoding}|process_cut_zero"] = bool(np.all(np.abs(cs) <= p.equality_tolerance))
        gates[f"{recoding}|unrelated_zero"] = bool(all(float(by[a]["unrelated_edge_delta_l1"]) == 0.0 and float(by[a]["node_learned_delta_l1"]) == 0.0 for a in ARMS))
    # Reciprocal recoding must reverse the correct learned pair.
    a = np.asarray(record["recodings"]["request-positive"]["process-credit"]["learned_edge_delta"], dtype=np.float64)
    b = np.asarray(record["recodings"]["prediction-positive"]["process-credit"]["learned_edge_delta"], dtype=np.float64)
    gates["reciprocal_process_direction"] = bool(a[0] > 0 > a[1] and b[1] > 0 > b[0])
    supported = bool(all(gates.values()))
    return {"gates": gates, "supported": supported, "status": "SUPPORTED" if supported else "NOT_SUPPORTED"}


def run_record(*, seed: int, p: Parameters = Parameters(), target_sha256: str = "diagnostic-only") -> dict[str, Any]:
    p.validate()
    recodings = {r: {a: _train_arm(seed=seed, recoding=r, arm=a, p=p) for a in ARMS} for r in RECODINGS}
    record = {"schema": RECORD_SCHEMA, "stage": STAGE, "target_sha256": target_sha256, "seed": int(seed), "parameters": asdict(p), "recodings": recodings}
    record["assessment"] = assess_record(record, p)
    record["record_sha256"] = _canonical_sha256({k:v for k,v in record.items() if k != "record_sha256"})
    return record


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

SOURCE_IDENTITY_PATHS = (
    "src/se/subject_vm/process_supervision.py",
    "src/se/subject_vm/activation.py",
    "src/se/subject_vm/eligibility.py",
    "src/se/subject_vm/storage.py",
    "src/se/experiments/subject_vm_process_credit_pc0.py",
    "tests/test_subject_vm_pred_pc0_process_credit.py",
    "studies/d1z_subject_vm_process_credit_ppc0_v1/run_development.py",
    "studies/d1z_subject_vm_process_credit_ppc0_v1/independent_assessment.py",
    "studies/d1z_subject_vm_process_credit_ppc0_v1/LOCAL_RUN_COMMANDS.md",
    "studies/d1z_subject_vm_process_credit_ppc0_v1/owner_audit.json",
    "docs/alignment/PROCESS_CREDIT_TEACHER_ALIGNMENT.md",
    "docs/results/PRED_PC0_PROCESS_CREDIT_DIAGNOSTIC.md",
    "docs/迭代/v0.198_PRED_PC0_多源过程评价与逐认知信用.md",
)


def target_payload() -> dict[str, Any]:
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "diagnostic_seeds_excluded": list(DIAGNOSTIC_SEEDS),
        "parameters": asdict(Parameters()),
        "recodings": list(RECODINGS),
        "arms": list(ARMS),
        "protocol": {
            "teacher": "deterministic task-specific training middleware only; score reference is not a Subject Graph input",
            "cognition_steps": "two symmetric step-local eligibility contributions, observer-labelled request-like and prediction-like",
            "process_credit": "bind one signed score to the exact ThoughtEvent-style event identity/cognition ordinal that earned it",
            "terminal_only": "same two step contributions receive one final scalar without step identity; symmetric fixture makes role assignment unidentifiable",
            "shuffled_process": "same score multiset and same steps, but scores are bound to the wrong cognition identity",
            "process_cut": "assessment records exist but no process-supervision write occurs",
        },
        "stop_conditions": [
            "Stop if source/score/identity cannot remain outside the Subject Graph semantic inputs.",
            "Stop if process-vs-shuffled differs in score magnitudes/distribution rather than only cognition identity binding.",
            "Stop if a TeacherNetwork, Q/planner, second memory, semantic Goal label, full historical graph snapshot or topology owner is required.",
            "Do not infer Goal formation, natural-task reasoning, learned assessor reliability or endogenous self-teaching from PC0.",
        ],
        "support_conditions": [
            "Correct process binding learns reciprocal signed step-specific edge deltas with desired margin >=0.5 in both recodings.",
            "Shuffled binding learns the wrong reciprocal mapping with margin <=-0.5 while receiving the same score multiset.",
            "Terminal-only keeps the symmetric step delta difference at exact numerical zero and cannot resolve role identity.",
            "Process-cut has exact-zero learned delta; unrelated edges and node learned biases stay exact-zero.",
            "All 8 fresh development seeds and an independent raw-only assessor pass every gate.",
        ],
        "claim_boundary": "bounded training-time cognition-identity process-credit binding and direct manual/objective supervision only; not Goal, autonomous teacher, social/self trust, useful request/prediction semantics, natural-task benefit, Q/planner/value or topology",
        "formal_evidence": False,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    data = target_payload()
    data["source_identity"] = [{"path": path, "sha256": _sha(project/path)} for path in SOURCE_IDENTITY_PATHS]
    data["canonical_sha256"] = _canonical_sha256(data)
    _write_json(output, data)
    return {"status":"WRITTEN", "target_sha256":data["canonical_sha256"], "source_count":len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    data = json.loads(target.read_text(encoding="utf-8"))
    canonical = data["canonical_sha256"]
    if _canonical_sha256({k:v for k,v in data.items() if k != "canonical_sha256"}) != canonical:
        raise ValueError("PRED-PC0 canonical SHA mismatch")
    for key, value in target_payload().items():
        if data.get(key) != value:
            raise ValueError(f"PRED-PC0 frozen target field changed: {key}")
    identities=data["source_identity"]
    if [x["path"] for x in identities] != list(SOURCE_IDENTITY_PATHS):
        raise ValueError("PRED-PC0 source identity path set changed")
    for item in identities:
        if _sha(project/item["path"]) != item["sha256"]:
            raise ValueError(f"PRED-PC0 frozen source changed: {item['path']}")
    return {"status":"VERIFIED","target_sha256":canonical,"source_count":len(identities)}


def assemble(*, project: Path, target: Path, raw_root: Path, output: Path) -> dict[str, Any]:
    verified=verify_target(project=project,target=target); records=[]
    for seed in DEVELOPMENT_SEEDS:
        r=json.loads((raw_root/f"seed_{seed}.json").read_text(encoding="utf-8")); digest=r.pop("record_sha256")
        if _canonical_sha256(r)!=digest: raise ValueError(f"PRED-PC0 record SHA mismatch {seed}")
        r["record_sha256"]=digest
        if r["target_sha256"]!=verified["target_sha256"]: raise ValueError("PRED-PC0 target mismatch")
        records.append(r)
    report={
        "schema":REPORT_SCHEMA,"stage":STAGE,"target_sha256":verified["target_sha256"],"source_count":len(records),
        "supported_source_count":sum(int(r["assessment"]["supported"]) for r in records),
        "all_supported":all(r["assessment"]["supported"] for r in records),
        "statuses":{str(r["seed"]):r["assessment"]["status"] for r in records},
        "record_sha256":{str(r["seed"]):r["record_sha256"] for r in records},
        "claim_boundary":target_payload()["claim_boundary"],
    }
    _write_json(output,report); return report
