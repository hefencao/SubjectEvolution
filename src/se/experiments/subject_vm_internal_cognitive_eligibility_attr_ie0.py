"""ATTR-IE0: deeper internal cognition participates in existing local eligibility credit."""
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
    subject_vm_feedback_event_width,
    validate_subject_vm_config,
)
from ..subject_vm.storage import (
    ACTIVATION_PHASE_MASK,
    LOCAL_ELIGIBILITY_FLAG,
    SubjectVMStorage,
)
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "ATTR-IE0"
TARGET_SCHEMA = "se-subject-vm-attr-ie0-target-v1"
RECORD_SCHEMA = "se-subject-vm-attr-ie0-record-v1"
REPORT_SCHEMA = "se-subject-vm-attr-ie0-development-report-v1"
DIAGNOSTIC_SEED_FAMILY = "725xx"
DEVELOPMENT_SEEDS = (72601, 72602, 72603, 72604)


@dataclass(frozen=True)
class Parameters:
    subjects: int = 16
    initial_tick: int = 10
    feedback_tick: int = 11
    earlier_edge: int = 0
    deeper_edge: int = 1

    def validate(self) -> None:
        if self != Parameters():
            raise ValueError("ATTR-IE0 fixture changed")


def _cfg() -> SubjectVMConfig:
    regions = tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )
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
            token_width=2,
            token_clip=8.0,
            capacity_per_subject=4,
            retention_ticks=8,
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
            node_bias_delta_clip=1.0,
            edge_forward_gate_delta_clip=1.0,
            node_bias_bound=4.0,
            edge_forward_gate_bound=4.0,
            max_l1_delta_per_tick=2.0,
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _storage(p: Parameters) -> SubjectVMStorage:
    cfg = _cfg()
    s = SubjectVMStorage(cfg, p.subjects)
    rows = np.arange(p.subjects, dtype=np.int32)
    s.initialize_rows(
        rows,
        np.arange(1001, 1001 + p.subjects, dtype=np.uint64),
        np.arange(2001, 2001 + p.subjects, dtype=np.uint64),
    )
    # source0->target2 is depth-0; source1->target3 is deeper internal depth.
    # node4 is a later feedback readout/modulation carrier.
    s.node_expressed[:, :5] = True
    s.node_activation_phase[:, 0] = np.uint16(0)
    s.node_activation_phase[:, 1] = np.uint16(0)
    s.node_activation_phase[:, 2] = np.uint16(1)
    s.node_activation_phase[:, 3] = np.uint16(1)
    s.node_activation_phase[:, 4] = np.uint16(0)
    s.node_input_port[:, 0] = np.int16(0)
    s.node_input_port[:, 1] = np.int16(1)
    s.node_input_gate[:, 0] = np.float32(1.0)
    s.node_input_gate[:, 1] = np.float32(1.0)
    s.node_feedback_port[:, 4] = np.int16(0)
    s.node_feedback_gate[:, 4] = np.float32(1.0)
    s.node_modulation_gate[:, 4] = np.float32(1.0)
    for edge, source, target in ((0, 0, 2), (1, 1, 3)):
        s.edge_expressed[:, edge] = True
        s.edge_source[:, edge] = np.int32(source)
        s.edge_target[:, edge] = np.int32(target)
        s.edge_forward_gate[:, edge] = np.float32(1.0)
        s.edge_bandwidth[:, edge] = np.float32(8.0)
        s.edge_phase_mask[:, edge] = ACTIVATION_PHASE_MASK
        s.plasticity_flags[:, edge] = LOCAL_ELIGIBILITY_FLAG
        s.edge_eligibility_gate[:, edge] = np.float32(1.0)
    s.validate_internal()
    return s


def _inputs(seed: int, p: Parameters) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    earlier = rng.uniform(0.6, 1.4, size=p.subjects).astype(np.float32)
    deeper = rng.uniform(0.7, 1.5, size=p.subjects).astype(np.float32)
    a = np.zeros((p.subjects, 16), dtype=np.float32)
    b = np.zeros((p.subjects, 16), dtype=np.float32)
    a[:, 0] = earlier
    b[:, 1] = deeper
    return a, b


def _feedback(s: SubjectVMStorage, p: Parameters) -> np.ndarray:
    width = subject_vm_feedback_event_width(s.cfg.feedback_ingress)
    values = np.zeros((p.subjects, width), dtype=np.float32)
    values[:, 0] = np.float32(1.0)
    return values


def _arm(*, seed: int, p: Parameters, internal_eligibility: bool) -> dict[str, Any]:
    s = _storage(p)
    rows = np.arange(p.subjects, dtype=np.int32)
    earlier_inputs, deeper_inputs = _inputs(seed, p)

    initial = execute_activation(
        s,
        rows=rows,
        input_values=earlier_inputs,
        tick=p.initial_tick,
        output_width=8,
        enable_learning_writes=True,
        enable_eligibility_writes=True,
        enable_feedback_plasticity_writes=True,
    )
    after_initial = s.eligibility_value[:, :2].copy()
    learned_after_initial = s.edge_learned_forward_gate_delta[:, :2].copy()

    internal = execute_activation(
        s,
        rows=rows,
        input_values=deeper_inputs,
        tick=p.initial_tick,
        output_width=8,
        enable_learning_writes=True,
        enable_eligibility_writes=bool(internal_eligibility),
        enable_feedback_plasticity_writes=False,
    )
    after_internal = s.eligibility_value[:, :2].copy()
    learned_after_internal = s.edge_learned_forward_gate_delta[:, :2].copy()

    delayed = execute_activation(
        s,
        rows=rows,
        input_values=np.zeros((p.subjects, 16), dtype=np.float32),
        tick=p.feedback_tick,
        output_width=8,
        feedback_values=_feedback(s, p),
        feedback_event_ids=np.arange(9001, 9001 + p.subjects, dtype=np.uint64),
        feedback_event_ticks=np.full(p.subjects, p.initial_tick, dtype=np.int64),
        enable_learning_writes=True,
        enable_eligibility_writes=False,
        enable_feedback_plasticity_writes=True,
    )
    learned_after_feedback = s.edge_learned_forward_gate_delta[:, :2].copy()
    assert delayed.feedback_plasticity is not None

    return {
        "after_initial_eligibility": after_initial.tolist(),
        "after_internal_eligibility": after_internal.tolist(),
        "learned_after_initial": learned_after_initial.tolist(),
        "learned_after_internal": learned_after_internal.tolist(),
        "learned_after_feedback": learned_after_feedback.tolist(),
        "initial_edge_marks": 0 if initial.eligibility_usage is None else int(initial.eligibility_usage.edge_marks),
        "internal_edge_marks": 0 if internal.eligibility_usage is None else int(internal.eligibility_usage.edge_marks),
        "internal_feedback_plasticity_is_none": internal.feedback_plasticity is None,
        "delayed_updated_edges": delayed.feedback_plasticity.updated_edges.astype(int).tolist(),
        "delayed_modulation": delayed.feedback_plasticity.modulation.astype(float).tolist(),
    }


def assess_record(record: dict[str, Any]) -> dict[str, Any]:
    p = Parameters(**record["parameters"]); p.validate()
    a = record["intact"]; c = record["internal_eligibility_cut"]
    ai = np.asarray(a["after_initial_eligibility"], dtype=np.float32)
    ci = np.asarray(c["after_initial_eligibility"], dtype=np.float32)
    ad = np.asarray(a["after_internal_eligibility"], dtype=np.float32)
    cd = np.asarray(c["after_internal_eligibility"], dtype=np.float32)
    al0 = np.asarray(a["learned_after_initial"], dtype=np.float32)
    cl0 = np.asarray(c["learned_after_initial"], dtype=np.float32)
    al1 = np.asarray(a["learned_after_internal"], dtype=np.float32)
    cl1 = np.asarray(c["learned_after_internal"], dtype=np.float32)
    alf = np.asarray(a["learned_after_feedback"], dtype=np.float32)
    clf = np.asarray(c["learned_after_feedback"], dtype=np.float32)
    gates = {
        "earlier_eligibility_present_and_paired": bool(np.all(ai[:,0] != 0.0) and np.all(ci[:,0] != 0.0) and np.array_equal(ai, ci) and np.all(ai[:,1] == 0.0)),
        "deeper_internal_eligibility_intact_only": bool(np.all(ad[:,1] != 0.0) and np.all(cd[:,1] == 0.0)),
        "earlier_carrier_preserved_by_cut": bool(np.array_equal(ad[:,0], cd[:,0]) and np.all(ad[:,0] != 0.0)),
        "internal_feedback_plasticity_zero": bool(a["internal_feedback_plasticity_is_none"] and c["internal_feedback_plasticity_is_none"]),
        "no_internal_learned_parameter_update": bool(np.all(al0 == 0.0) and np.all(cl0 == 0.0) and np.all(al1 == 0.0) and np.all(cl1 == 0.0)),
        "later_feedback_updates_earlier_target_both_arms": bool(np.all(alf[:,0] != 0.0) and np.array_equal(alf[:,0], clf[:,0])),
        "later_feedback_updates_deeper_target_intact_only": bool(np.all(alf[:,1] != 0.0) and np.all(clf[:,1] == 0.0)),
        "delayed_update_counts_exact": bool(all(int(v)==2 for v in a["delayed_updated_edges"]) and all(int(v)==1 for v in c["delayed_updated_edges"])),
        "internal_mark_counts_exact": bool(int(a["internal_edge_marks"]) == p.subjects and int(c["internal_edge_marks"]) == 0),
    }
    return {"gates": gates, "supported": bool(all(gates.values())), "status": "SUPPORTED" if all(gates.values()) else "NOT_SUPPORTED"}


def run_record(*, project: Path, seed: int, target_sha256: str, output_root: Path) -> dict[str, Any]:
    del project, output_root
    p = Parameters(); p.validate()
    record = {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "target_sha256": target_sha256,
        "seed": int(seed),
        "parameters": asdict(p),
        "intact": _arm(seed=seed, p=p, internal_eligibility=True),
        "internal_eligibility_cut": _arm(seed=seed, p=p, internal_eligibility=False),
    }
    record["assessment"] = assess_record(record)
    record["record_sha256"] = _canonical_sha256({k:v for k,v in record.items() if k != "record_sha256"})
    return record


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

SOURCE_IDENTITY_PATHS = (
    "src/se/subject_vm/activation.py",
    "src/se/subject_vm/runtime.py",
    "src/se/subject_vm/eligibility.py",
    "src/se/subject_vm/feedback_plasticity.py",
    "src/se/experiments/subject_vm_internal_cognitive_eligibility_attr_ie0.py",
    "tests/test_subject_vm_attr_ie0_internal_eligibility_participation.py",
    "tests/test_subject_vm_attr_ie0_internal_eligibility_experiment.py",
    "studies/d1z_subject_vm_internal_cognitive_eligibility_attr_ie0_v1/run_development.py",
    "studies/d1z_subject_vm_internal_cognitive_eligibility_attr_ie0_v1/independent_assessment.py",
    "studies/d1z_subject_vm_internal_cognitive_eligibility_attr_ie0_v1/LOCAL_RUN_COMMANDS.md",
    "docs/results/ATTR_IE0_INTERNAL_COGNITIVE_ELIGIBILITY_OWNER_AUDIT.md",
    "docs/迭代/v0.193_ATTR_IE0_内部认知eligibility参与.md",
)


def target_payload() -> dict[str, Any]:
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "diagnostic_seed_family_excluded": DIAGNOSTIC_SEED_FAMILY,
        "parameters": asdict(Parameters()),
        "stop_conditions": [
            "Stop if participation requires a new attribution network, event selector, reward/value/Q/planner, second memory, synthetic ObjectiveEvent, or topology owner.",
            "Stop if internal eligibility marking cannot be separated from feedback-plasticity learned writes without changing legacy ordinary activation behavior.",
            "Stop if internal feedback plasticity or learned parameter delta becomes nonzero before delayed feedback.",
            "Stop if the internal-eligibility cut also removes the earlier ordinary eligibility contribution.",
        ],
        "support_conditions": [
            "Earlier ordinary eligibility is present and paired in intact/cut; deeper internal eligibility exists only intact.",
            "Internal activation performs no feedback-plasticity/learned-parameter update.",
            "One later delayed feedback update changes earlier edge in both arms and deeper edge only intact.",
            "Independent raw-only assessor reproduces all frozen gates.",
        ],
        "protocol": {
            "subjects": 16,
            "depth_targets": "edge0 earlier ordinary; edge1 deeper internal",
            "internal_permissions": "eligibility on; feedback plasticity off",
            "control": "internal eligibility cut only",
            "feedback": "one later delayed feedback event; no selected-locus historical write",
        },
        "interpretation": "bounded deeper-internal participation in existing distributed eligibility credit substrate only",
        "claim_boundary": "not arbitrary-depth correct attribution, learned microstep use, value/Q/planner, selected-locus production attribution, new memory or topology",
        "formal_evidence": False,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    data = target_payload()
    data["source_identity"] = [{"path": path, "sha256": _sha(project/path)} for path in SOURCE_IDENTITY_PATHS]
    data["canonical_sha256"] = _canonical_sha256(data)
    _write_json(output, data)
    return {"status":"WRITTEN","target_sha256":data["canonical_sha256"],"source_count":len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    data = json.loads(target.read_text())
    canonical = data["canonical_sha256"]
    body = {k:v for k,v in data.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("ATTR-IE0 canonical SHA mismatch")
    for key, value in target_payload().items():
        if data.get(key) != value:
            raise ValueError(f"ATTR-IE0 frozen target field changed: {key}")
    identities = data["source_identity"]
    if [x["path"] for x in identities] != list(SOURCE_IDENTITY_PATHS):
        raise ValueError("ATTR-IE0 source identity path set changed")
    for item in identities:
        if _sha(project/item["path"]) != item["sha256"]:
            raise ValueError(f"ATTR-IE0 frozen source changed: {item['path']}")
    return {"status":"VERIFIED","target_sha256":canonical,"source_count":len(identities)}


def assemble(*, project: Path, target: Path, raw_root: Path, output: Path) -> dict[str, Any]:
    verified = verify_target(project=project,target=target)
    records=[]
    for seed in DEVELOPMENT_SEEDS:
        record=json.loads((raw_root/f"seed_{seed}.json").read_text())
        digest=record.pop("record_sha256")
        if _canonical_sha256(record) != digest:
            raise ValueError(f"ATTR-IE0 record SHA mismatch {seed}")
        record["record_sha256"]=digest
        if record["target_sha256"] != verified["target_sha256"]:
            raise ValueError("ATTR-IE0 target mismatch")
        records.append(record)
    report={
        "schema":REPORT_SCHEMA,"stage":STAGE,"target_sha256":verified["target_sha256"],
        "source_count":len(records),"supported_source_count":sum(int(r["assessment"]["supported"]) for r in records),
        "all_supported":all(r["assessment"]["supported"] for r in records),
        "statuses":{str(r["seed"]):r["assessment"]["status"] for r in records},
        "record_sha256":{str(r["seed"]):r["record_sha256"] for r in records},
        "claim_boundary":target_payload()["claim_boundary"],
    }
    _write_json(output,report); return report
