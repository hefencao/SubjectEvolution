"""PRED-ERR-I0 neutral prediction-error consumption component.

The assay keeps the realized Objective-Fact consequence fixed and changes only
what the neutral prediction owner committed before that consequence.  Settled
prediction error may optionally enter the existing feedback vector; ordinary
graph-owned modulation plus prior sampled-policy eligibility remains the only
policy-learning owner.  No correct-Action label, reward scalar, second policy
network, or topology mutation is present.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..subject_vm import (
    OBJECTIVE_EVENT_DELTA_NAMES,
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA,
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_EVENT_WIDTH,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_PREDICTION_ERROR_INGRESS_SCHEMA,
    SUBJECT_VM_PREDICTION_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMObjectiveEventBatch,
    SubjectVMPredictionConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMTraceConfig,
    subject_vm_prediction_error_feedback_start,
    validate_subject_vm_config,
)
from ..subject_vm.storage import LOCAL_ELIGIBILITY_FLAG
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-ERR-I0"
TARGET_SCHEMA = "se-subject-vm-pred-error-i0-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-error-i0-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-error-i0-development-report-v1"
PARENT_AUTHORITY = "c5a53aff545610ecbd136c686b6ffc0057508014"
DEVELOPMENT_SEEDS = (67101, 67102, 67103, 67104, 67105, 67106, 67107, 67108)
ARMS = (
    "positive-error",
    "negative-error",
    "zero-error",
    "error-ingress-cut",
    "feedback-port-cut",
    "stale-error",
)
RESOURCE0_FACT = len(OBJECTIVE_EVENT_DELTA_NAMES)
REALIZED_RESOURCE0 = 1.0
PREDICTION_VALUE = {
    "positive-error": 0.0,
    "negative-error": 2.0,
    "zero-error": 1.0,
    "error-ingress-cut": 0.0,
    "feedback-port-cut": 0.0,
    "stale-error": 0.0,
}


@dataclass(frozen=True)
class Parameters:
    fact_clip: float = 8.0
    prediction_error_clip: float = 8.0
    prediction_clip: float = 8.0
    error_clip: float = 8.0
    eligibility_decay: float = 0.5
    eligibility_max_age: int = 8
    feedback_step_scale: float = 0.25
    minimum_abs_sampled_update: float = 0.03
    sign_tolerance: float = 1e-7
    exact_zero_tolerance: float = 0.0

    def validate(self) -> None:
        if self.fact_clip != 8.0 or self.prediction_error_clip != 8.0:
            raise ValueError("PRED-ERR-I0 feedback bounds changed")
        if self.prediction_clip != 8.0 or self.error_clip != 8.0:
            raise ValueError("PRED-ERR-I0 prediction bounds changed")
        if self.eligibility_decay != 0.5 or self.eligibility_max_age != 8:
            raise ValueError("PRED-ERR-I0 eligibility horizon changed")
        if self.feedback_step_scale != 0.25:
            raise ValueError("PRED-ERR-I0 feedback step changed")
        if self.minimum_abs_sampled_update != 0.03 or self.sign_tolerance != 1e-7:
            raise ValueError("PRED-ERR-I0 direction gate changed")
        if self.exact_zero_tolerance != 0.0:
            raise ValueError("PRED-ERR-I0 exact-null gate changed")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "parent_authority": PARENT_AUTHORITY,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "arms": list(ARMS),
        "realized_objective_fact": {"coordinate": "resolution_resource_delta.0", "fact_index": RESOURCE0_FACT, "value": REALIZED_RESOURCE0},
        "prediction_values": dict(PREDICTION_VALUE),
        "action_sampling": {
            "eligible_actions": [0, 1],
            "logits": [0.0, 0.0],
            "sampled_from_seed_before_arm_execution": True,
            "same_sampled_action_all_arms_per_seed": True,
            "outcome_independent": True,
        },
        "parameters": asdict(p),
        "stop_conditions": [
            "Stop if a reward/value scalar, correct-Action label, second policy network, direct prediction-to-Action write, or topology mutation is required.",
            "Stop if any arm changes realized Objective-Fact, sampled Action, policy exposure, or graph topology based on result direction.",
            "Stop if a stale retained prediction error is matched to a newer ObjectiveEvent.",
            "Stop if zero-error, error-ingress-cut, feedback-port-cut, or stale-error produces a prediction-error-specific policy learned update.",
            "Stop if positive/negative error do not produce opposite future updates under the same realized Objective-Fact; return to A-E without changing the frozen gate.",
            "Keep TOPO-T0 blocked regardless of a positive fixed-topology result.",
        ],
        "support_conditions": [
            "All six arms in a seed use one seed-sampled Action from a symmetric two-Action mask and the same realized resource0=+1 consequence.",
            "Positive error is +1, negative error is -1, and zero error is exactly 0 at the same Objective-Fact coordinate.",
            "Positive/negative matching error is selected through existing feedback ingress and produces opposite sampled-policy learned-bias updates with sampled-action absolute magnitude >=0.03.",
            "Zero-error is identity-matched/selected but produces exact-zero modulation/update.",
            "Error-ingress-cut and feedback-port-cut produce exact-zero policy updates; feedback-port-cut still retains a matching prediction error in the prediction owner.",
            "Stale-error retains the old error in prediction owner but a newer ObjectiveEvent is not matched, producing exact-zero policy update.",
            "No node reads the raw Objective-Fact feedback coordinates in the assay; prediction readout remains terminal-neutral and all non-policy acquired writes remain exact-zero.",
            "All 8 frozen seeds satisfy all gates; otherwise DEVELOPMENT is not supported.",
        ],
        "a_e_competing_explanations": {
            "A_signal_exposure": "matching error is exposed exactly once at the next activation; no horizon extension or repeated feedback rescue",
            "B_owner_missing": "only the admitted optional error segment connects prediction-owner settlement to existing graph ingress",
            "C_value_system_absent": "controlled graph-owned gate isolates route sufficiency without defining error as reward/value",
            "D_selection_pressure": "not applicable; fixed-topology non-evolutionary component",
            "E_identifiability": "same realized consequence with +/-/0 committed prediction plus ingress/port/stale cuts separates error consumption from raw outcome and drift",
        },
        "claim_boundary": "neutral prediction-error graph consumption through existing feedback/policy learning only; no reward-prediction-error, correct Action, direct prediction-driven control, planning, topology, selection/evolution, or general value claim",
        "formal_evidence": False,
    }


SOURCE_IDENTITY_PATHS = (
    "src/se/subject_vm/config.py",
    "src/se/subject_vm/feedback_ingress.py",
    "src/se/subject_vm/feedback_plasticity.py",
    "src/se/subject_vm/prediction.py",
    "src/se/subject_vm/runtime.py",
    "src/se/subject_vm/storage.py",
    "src/se/experiments/subject_vm_prediction_error_ingress_pei0.py",
    "tests/test_subject_vm_prediction_error_ingress.py",
    "studies/d1z_subject_vm_prediction_error_ingress_pei0_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_error_ingress_pei0_v1/independent_assessment.py",
    "docs/迭代/v0.193_PRED_ERR_I0_预测误差图内消费桥.md",
)


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    payload = target_payload()
    payload["source_identity"] = [
        {"path": rel, "sha256": _sha256_file(project / rel)} for rel in SOURCE_IDENTITY_PATHS
    ]
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return {"status": "WRITTEN", "target_sha256": payload["canonical_sha256"], "source_count": len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    canonical = str(payload.get("canonical_sha256", ""))
    body = {k: v for k, v in payload.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("PRED-ERR-I0 target canonical SHA mismatch")
    expected = target_payload()
    comparable = {k: v for k, v in payload.items() if k not in {"canonical_sha256", "source_identity"}}
    if comparable != expected:
        raise ValueError("PRED-ERR-I0 target scientific payload mismatch")
    for row in payload.get("source_identity", []):
        if _sha256_file(project / str(row["path"])) != str(row["sha256"]):
            raise ValueError(f"PRED-ERR-I0 frozen source changed: {row['path']}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(payload.get("source_identity", []))}


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=3, edge_capacity=1, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _config(*, error_ingress: bool) -> SubjectVMConfig:
    p = Parameters(); p.validate()
    return SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3B_SCHEMA,
        node_state_width=2,
        regions=_regions(),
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
            decay=p.eligibility_decay,
            clip=4.0,
            max_age_ticks=p.eligibility_max_age,
            temporal_basis_schema=SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA,
            temporal_mix_clip=2.0,
            policy_decision_schema=SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA,
        ),
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
            enabled=True,
            fact_clip=p.fact_clip,
            max_ingress_paths=4,
            prediction_error_schema=SUBJECT_VM_PREDICTION_ERROR_INGRESS_SCHEMA if error_ingress else "disabled",
            prediction_error_clip=p.prediction_error_clip if error_ingress else 0.0,
        ),
        feedback_plasticity=SubjectVMFeedbackPlasticityConfig(
            schema=SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
            enabled=True,
            modulation_clip=4.0,
            step_scale=p.feedback_step_scale,
            node_bias_delta_clip=1.0,
            edge_forward_gate_delta_clip=1.0,
            node_bias_bound=4.0,
            edge_forward_gate_bound=4.0,
            max_l1_delta_per_tick=4.0,
            modulation_readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
            eligibility_source_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA,
        ),
        prediction=SubjectVMPredictionConfig(
            schema=SUBJECT_VM_PREDICTION_SCHEMA,
            enabled=True,
            max_active_paths=2,
            prediction_clip=p.prediction_clip,
            error_clip=p.error_clip,
            learning_rate=0.5,
            learned_delta_clip=8.0,
            write_enabled=False,
            action_conditioning_enabled=True,
        ),
    )


def _runtime(*, arm: str) -> SubjectVMRuntime:
    cfg = _config(error_ingress=arm != "error-ingress-cut")
    validate_subject_vm_config(cfg)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([11], dtype=np.uint64),
        subject_ids=np.asarray([101], dtype=np.uint64),
    )
    assert runtime.storage is not None
    storage = runtime.storage
    storage.node_expressed[0, :8] = True
    for node in range(SUBJECT_VM_FEEDBACK_ACTION_WIDTH):
        storage.node_operator_id[0, node] = OP_LINEAR
        storage.node_output_port[0, node] = np.int16(node)
        storage.node_output_gate[0, node] = np.float32(1.0)
        storage.node_plasticity_flags[0, node] = LOCAL_ELIGIBILITY_FLAG
        storage.node_eligibility_gate[0, node] = np.float32(1.0)
        storage.node_eligibility_temporal_mix[0, node] = np.float32(0.0)
    # Ordinary graph-owned interpretation node. No raw Objective-Fact port is configured.
    storage.node_expressed[0, 8] = True
    storage.node_operator_id[0, 8] = OP_LINEAR
    if arm != "error-ingress-cut":
        start = subject_vm_prediction_error_feedback_start(cfg.feedback_ingress)
        storage.node_feedback_port[0, 8] = np.int16(start + RESOURCE0_FACT)
        storage.node_feedback_gate[0, 8] = np.float32(0.0 if arm == "feedback-port-cut" else 1.0)
        storage.node_modulation_gate[0, 8] = np.float32(1.0)
    # Terminal-neutral prediction readout. Action-conditioned projection ignores
    # node_state and reads only this bias because there are no direct edges.
    storage.node_expressed[0, 9] = True
    storage.node_operator_id[0, 9] = OP_LINEAR
    storage.node_prediction_port[0, 9] = np.int16(RESOURCE0_FACT)
    storage.node_prediction_gate[0, 9] = np.float32(1.0)
    storage.node_bias[0, 9] = np.float32(PREDICTION_VALUE[arm])
    storage.validate_internal()
    return runtime


def _event(runtime: SubjectVMRuntime, *, tick: int, event_id: int, action: int) -> SubjectVMObjectiveEventBatch:
    assert runtime.storage is not None
    resource = np.zeros((1, 4), dtype=np.float32); resource[0, 0] = np.float32(REALIZED_RESOURCE0)
    return SubjectVMObjectiveEventBatch(
        tick=int(tick), rows=np.asarray([0], dtype=np.int32),
        event_ids=np.asarray([event_id], dtype=np.uint64),
        entity_ids=runtime.storage.owner_entity_id[[0]].copy(),
        subject_ids=runtime.storage.owner_subject_id[[0]].copy(),
        action_ids=np.asarray([action], dtype=np.int16),
        target_subject_ids=np.asarray([0], dtype=np.uint64),
        success=np.asarray([True]), failure_reason=np.asarray([0], dtype=np.uint8),
        sampled_probability=np.asarray([0.5], dtype=np.float32),
        objective_delta=np.zeros((1, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32),
        resolution_resource_delta=resource,
        resolution_internal_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_energy_cost=np.zeros(1, dtype=np.float32),
    )


def _state_audit(runtime: SubjectVMRuntime) -> dict[str, Any]:
    assert runtime.storage is not None and runtime.prediction_owner is not None
    s = runtime.storage; o = runtime.prediction_owner
    raw_fact_paths = int(np.count_nonzero(
        s.node_expressed[0]
        & (s.node_feedback_port[0] >= SUBJECT_VM_FEEDBACK_ACTION_WIDTH)
        & (s.node_feedback_port[0] < SUBJECT_VM_FEEDBACK_EVENT_WIDTH)
    ))
    error_paths = 0
    if runtime.cfg.feedback_ingress.prediction_error_schema == SUBJECT_VM_PREDICTION_ERROR_INGRESS_SCHEMA:
        start = subject_vm_prediction_error_feedback_start(runtime.cfg.feedback_ingress)
        error_paths = int(np.count_nonzero(s.node_expressed[0] & (s.node_feedback_port[0] >= start) & (s.node_feedback_port[0] < start + 21)))
    return {
        "node_learned_bias_delta": s.node_learned_bias_delta[0].astype(float).tolist(),
        "edge_learned_forward_gate_delta": s.edge_learned_forward_gate_delta[0].astype(float).tolist(),
        "node_feedback_port": s.node_feedback_port[0].astype(int).tolist(),
        "node_feedback_gate": s.node_feedback_gate[0].astype(float).tolist(),
        "node_output_port": s.node_output_port[0].astype(int).tolist(),
        "node_modulation_gate": s.node_modulation_gate[0].astype(float).tolist(),
        "node_prediction_port": s.node_prediction_port[0].astype(int).tolist(),
        "prediction_error_valid": bool(o.error_valid[0]),
        "prediction_error_event_id": int(o.error_event_id[0]),
        "prediction_error_tick": int(o.error_tick[0]),
        "prediction_error_values": o.error_values[0].astype(float).tolist(),
        "pending_prediction_commitment": bool(o.commitment_valid[0]),
        "raw_fact_feedback_path_count": raw_fact_paths,
        "prediction_error_feedback_path_count": error_paths,
        "selected_prediction_error_rows": int(runtime.feedback_ingress_accounting.selected_prediction_error_rows),
    }


def _run_arm(*, arm: str, action: int, seed: int) -> dict[str, Any]:
    runtime = _runtime(arm=arm)
    row = np.asarray([0], dtype=np.int32)
    first = runtime.activate(rows=row, input_values=np.zeros((1, 16), dtype=np.float32), tick=0, output_width=8)
    mask = np.zeros((1, 8), dtype=bool); mask[0, :2] = True
    runtime.commit_policy_decision_eligibility(
        rows=row, sampled_actions=np.asarray([action], dtype=np.int16),
        logits=first.action_potentials.copy(), action_mask=mask, temperature=1.0, tick=0,
    )
    assert runtime.storage is not None
    eligibility = runtime.storage.node_policy_eligibility_value[0].astype(float).tolist()
    runtime.commit_prediction(row, tick=0, sampled_actions=np.asarray([action], dtype=np.int16))
    event_id = 100000 + int(seed)
    runtime.commit_objective_events(_event(runtime, tick=1, event_id=event_id, action=action))
    first_settlement = runtime.last_prediction_settlement_batch
    if first_settlement is None:
        raise RuntimeError("PRED-ERR-I0 expected prediction settlement batch")
    settlement = {
        "settled": bool(first_settlement.settled[0]),
        "event_id": event_id,
        "error_values": first_settlement.error_values[0].astype(float).tolist(),
    }
    latest_event_id = event_id
    consume_tick = 2
    if arm == "stale-error":
        latest_event_id = event_id + 1
        runtime.commit_objective_events(_event(runtime, tick=2, event_id=latest_event_id, action=action))
        consume_tick = 3
    second = runtime.activate(rows=row, input_values=np.zeros((1, 16), dtype=np.float32), tick=consume_tick, output_width=8)
    plasticity = runtime.last_feedback_plasticity_batch
    if plasticity is None:
        raise RuntimeError("PRED-ERR-I0 expected feedback plasticity batch")
    return {
        "arm": arm,
        "prediction_value": float(PREDICTION_VALUE[arm]),
        "realized_resource0": REALIZED_RESOURCE0,
        "sampled_action": int(action),
        "decision_action_potentials": first.action_potentials[0].astype(float).tolist(),
        "consume_action_potentials": second.action_potentials[0].astype(float).tolist(),
        "policy_decision_eligibility": eligibility,
        "first_settlement": settlement,
        "latest_feedback_event_id": int(latest_event_id),
        "consume_tick": int(consume_tick),
        "feedback_plasticity": {
            "routed": bool(plasticity.feedback_routed[0]),
            "modulation": float(plasticity.modulation[0]),
            "updated_nodes": int(plasticity.updated_nodes[0]),
            "updated_edges": int(plasticity.updated_edges[0]),
            "applied_l1_delta": float(plasticity.applied_l1_delta[0]),
        },
        "state_audit": _state_audit(runtime),
    }


def run_record(*, seed: int, target: dict[str, Any]) -> dict[str, Any]:
    if int(seed) not in DEVELOPMENT_SEEDS or int(seed) not in target["development_seeds"]:
        raise ValueError("PRED-ERR-I0 seed outside frozen development panel")
    rng = np.random.default_rng(int(seed))
    action = int(rng.integers(0, 2))
    arms = {arm: _run_arm(arm=arm, action=action, seed=int(seed)) for arm in ARMS}
    p = Parameters(); p.validate()
    pos = np.asarray(arms["positive-error"]["state_audit"]["node_learned_bias_delta"][:8], dtype=np.float64)
    neg = np.asarray(arms["negative-error"]["state_audit"]["node_learned_bias_delta"][:8], dtype=np.float64)
    null_arms = ("zero-error", "error-ingress-cut", "feedback-port-cut", "stale-error")
    other = 1 - action
    gates = {
        "positive_direction": bool(pos[action] >= p.minimum_abs_sampled_update and pos[other] <= -p.minimum_abs_sampled_update),
        "negative_direction": bool(neg[action] <= -p.minimum_abs_sampled_update and neg[other] >= p.minimum_abs_sampled_update),
        "opposite_updates": bool(np.all(np.abs(pos + neg) <= p.sign_tolerance)),
        "null_controls": all(all(float(v) == 0.0 for v in arms[a]["state_audit"]["node_learned_bias_delta"][:8]) for a in null_arms),
        "matching_error_selected": all(int(arms[a]["state_audit"]["selected_prediction_error_rows"]) == 1 for a in ("positive-error", "negative-error", "zero-error", "feedback-port-cut")),
        "cuts_and_stale_unselected": int(arms["error-ingress-cut"]["state_audit"]["selected_prediction_error_rows"]) == 0 and int(arms["stale-error"]["state_audit"]["selected_prediction_error_rows"]) == 0,
        "raw_fact_unrouted": all(int(arms[a]["state_audit"]["raw_fact_feedback_path_count"]) == 0 for a in ARMS),
        "nonpolicy_writes_zero": all(all(float(v) == 0.0 for v in arms[a]["state_audit"]["node_learned_bias_delta"][8:]) and all(float(v) == 0.0 for v in arms[a]["state_audit"]["edge_learned_forward_gate_delta"]) for a in ARMS),
        "decision_action_identity": all(arms[a]["decision_action_potentials"] == arms["positive-error"]["decision_action_potentials"] for a in ARMS),
    }
    record = {
        "schema": RECORD_SCHEMA, "stage": STAGE, "target_sha256": target["canonical_sha256"],
        "seed": int(seed), "sampled_action": action, "arms": arms, "gates": gates,
        "supported": all(gates.values()),
    }
    record["record_sha256"] = _canonical_sha256(record)
    return record


def assemble(*, target: Path, input_root: Path, output: Path) -> dict[str, Any]:
    target_doc = json.loads(target.read_text(encoding="utf-8")); records = []
    for seed in target_doc["development_seeds"]:
        record = json.loads((input_root / f"seed_{int(seed)}.json").read_text(encoding="utf-8"))
        digest = str(record.get("record_sha256", "")); body = {k: v for k, v in record.items() if k != "record_sha256"}
        if _canonical_sha256(body) != digest:
            raise ValueError(f"PRED-ERR-I0 record SHA mismatch for seed {seed}")
        if record["target_sha256"] != target_doc["canonical_sha256"] or int(record["seed"]) != int(seed):
            raise ValueError("PRED-ERR-I0 record identity mismatch")
        records.append(record)
    report = {
        "schema": REPORT_SCHEMA, "stage": STAGE, "target_sha256": target_doc["canonical_sha256"],
        "record_count": len(records), "supported_seeds": sum(bool(r["supported"]) for r in records),
        "development_supported": all(bool(r["supported"]) for r in records),
        "sampled_action_counts": {str(a): sum(int(r["sampled_action"]) == a for r in records) for a in (0, 1)},
        "min_positive_sampled_update": min(float(r["arms"]["positive-error"]["state_audit"]["node_learned_bias_delta"][r["sampled_action"]]) for r in records),
        "max_negative_sampled_update": max(float(r["arms"]["negative-error"]["state_audit"]["node_learned_bias_delta"][r["sampled_action"]]) for r in records),
        "record_sha256": {str(r["seed"]): r["record_sha256"] for r in records},
    }
    report["report_sha256"] = _canonical_sha256(report); _write_json(output, report); return report


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__); sub = parser.add_subparsers(dest="command", required=True)
    w=sub.add_parser("write-target"); w.add_argument("--project",default="."); w.add_argument("--output",required=True)
    v=sub.add_parser("verify-target"); v.add_argument("--project",default="."); v.add_argument("--target",required=True)
    r=sub.add_parser("run-record"); r.add_argument("--project",default="."); r.add_argument("--target",required=True); r.add_argument("--seed",type=int,required=True); r.add_argument("--output",required=True)
    a=sub.add_parser("assemble"); a.add_argument("--project",default="."); a.add_argument("--target",required=True); a.add_argument("--input-root",required=True); a.add_argument("--output",required=True)
    args=parser.parse_args(argv); project=Path(args.project).resolve()
    if args.command=="write-target": print(json.dumps(write_target(project=project,output=Path(args.output)),ensure_ascii=False,indent=2))
    elif args.command=="verify-target": print(json.dumps(verify_target(project=project,target=Path(args.target)),ensure_ascii=False,indent=2))
    elif args.command=="run-record":
        verify_target(project=project,target=Path(args.target)); target_doc=json.loads(Path(args.target).read_text(encoding="utf-8")); record=run_record(seed=args.seed,target=target_doc); _write_json(Path(args.output),record); print(json.dumps({"status":"OK","seed":args.seed,"record_sha256":record["record_sha256"]}))
    elif args.command=="assemble":
        verify_target(project=project,target=Path(args.target)); print(json.dumps(assemble(target=Path(args.target),input_root=Path(args.input_root),output=Path(args.output)),ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
