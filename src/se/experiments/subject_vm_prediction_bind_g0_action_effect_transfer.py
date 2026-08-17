"""BIND-G0 fixed-topology informed Action-effect binding transfer.

The production SubjectVM route remains value-free and topology-fixed.  A source
phase learns a shared visible-feature consequence representation plus Action
binding edges.  Target recoding reverses only the Action offsets.  Transfer
retains the shared edge deltas, resets acquired Action-bound deltas, and
recalibrates only those binding edges from ordinary immediate Objective-Fact
outcomes.  Scratch receives the identical target samples from zero acquired
state.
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
    ACTIVATION_PHASE_MASK,
    OBJECTIVE_EVENT_DELTA_NAMES,
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_PREDICTION_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE2_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMObjectiveEventBatch,
    SubjectVMPredictionConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
)
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "BIND-G0"
TARGET_SCHEMA = "se-subject-vm-bind-g0-target-v2"
RECORD_SCHEMA = "se-subject-vm-bind-g0-record-v1"
REPORT_SCHEMA = "se-subject-vm-bind-g0-development-report-v1"
PARENT_AUTHORITY = "9f88d6eb58f8e9af23769881428f56e904ecf337"
DEVELOPMENT_SEEDS = (65201, 65202, 65203, 65204, 65205, 65206, 65207, 65208)
PROBE_CONTEXTS = ((-1.0, -1.0), (-1.0, 1.0), (1.0, -1.0), (1.0, 1.0))
CALIBRATION_CONTEXT = (0.0, 0.0)
ACTIONS = (0, 1)
SOURCE_ACTION_OFFSET = {0: 0.5, 1: -0.5}
TARGET_ACTION_OFFSET = {0: -0.5, 1: 0.5}
RESOURCE0_FACT = len(OBJECTIVE_EVENT_DELTA_NAMES)
ARMS = ("transfer", "scratch", "binding-write-cut", "shared-representation-cut", "source-binding-copy")


@dataclass(frozen=True)
class Parameters:
    edge_learning_rate: float = 0.25
    edge_learned_delta_clip: float = 2.0
    max_edge_write_paths: int = 4
    source_training_epochs: int = 64
    target_samples_per_action: int = 4
    prediction_clip: float = 8.0
    error_clip: float = 8.0
    source_weight_abs_error_max: float = 0.01
    transfer_probe_mae_max: float = 0.18
    transfer_probe_max_abs_error: float = 0.20
    transfer_advantage_over_scratch_min: float = 0.55
    binding_cut_mae_min: float = 0.49
    source_copy_mae_min: float = 0.98
    representation_cut_scratch_mae_gap_max: float = 1e-6

    def validate(self) -> None:
        if self.edge_learning_rate != 0.25 or self.edge_learned_delta_clip != 2.0:
            raise ValueError("BIND-G0 edge learning constants changed")
        if self.max_edge_write_paths != 4 or self.source_training_epochs != 64:
            raise ValueError("BIND-G0 source capacity/horizon changed")
        if self.target_samples_per_action != 4:
            raise ValueError("BIND-G0 target calibration budget changed")
        if self.prediction_clip != 8.0 or self.error_clip != 8.0:
            raise ValueError("BIND-G0 prediction/error bounds changed")
        if (
            self.source_weight_abs_error_max != 0.01
            or self.transfer_probe_mae_max != 0.18
            or self.transfer_probe_max_abs_error != 0.20
            or self.transfer_advantage_over_scratch_min != 0.55
            or self.binding_cut_mae_min != 0.49
            or self.source_copy_mae_min != 0.98
            or self.representation_cut_scratch_mae_gap_max != 1e-6
        ):
            raise ValueError("BIND-G0 development thresholds changed")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _relation(context: tuple[float, float], action: int, *, target: bool) -> float:
    shared = 0.75 * float(context[0]) + 0.25 * float(context[1])
    offsets = TARGET_ACTION_OFFSET if target else SOURCE_ACTION_OFFSET
    return shared + float(offsets[int(action)])


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "parent_authority": PARENT_AUTHORITY,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "probe_contexts": [list(x) for x in PROBE_CONTEXTS],
        "calibration_context": list(CALIBRATION_CONTEXT),
        "actions": list(ACTIONS),
        "source_relation": "y = 0.75*x1 + 0.25*x2 + {A0:+0.5,A1:-0.5}",
        "target_relation": "y = 0.75*x1 + 0.25*x2 + {A0:-0.5,A1:+0.5}",
        "target_fact_index": RESOURCE0_FACT,
        "arms": list(ARMS),
        "parameters": asdict(p),
        "target_exposure_contract": {
            "samples_per_action": p.target_samples_per_action,
            "context": list(CALIBRATION_CONTEXT),
            "same_action_multiset_all_arms": True,
            "same_outcomes_all_arms": True,
            "heldout_probe_context_direct_samples": 0,
            "transfer_shared_write_frozen": True,
            "scratch_shared_write_enabled": True,
        },
        "stop_conditions": [
            "Stop if a second Action-effect table/network, context lookup, designer correct Action, scalar value/reward, or topology mutation enters the route.",
            "Stop if sampled Action identity is read before ordinary sampling or only appended after consequence while claimed as pre-consequence commitment.",
            "Stop if target transfer retains source acquired Action-bound deltas.",
            "Stop if any arm receives a different target calibration Action/outcome sequence or any heldout probe context receives a target outcome sample.",
            "Stop if prediction binding changes Action potentials/sampler or writes outside direct incoming prediction edges.",
            "Stop if binding-write-cut changes Action-bound deltas, shared-representation-cut preserves the transfer advantage, or source-binding-copy is not wrong under reversed recoding.",
            "Stop if any seed misses the frozen transfer-vs-scratch sample-efficiency gates; return to A-E and keep TOPO-T0 blocked.",
        ],
        "support_conditions": [
            "Source phase recovers shared feature weights 0.75/0.25 and source Action offsets +0.5/-0.5 within frozen tolerance.",
            "Transfer retains only source shared acquired deltas and resets both Action-bound deltas before target calibration.",
            "All five arms receive the identical 8 target immediate Objective-Fact samples: four A0 and four A1 at neutral visible context (0,0).",
            "Transfer probe MAE <=0.18 and max absolute error <=0.20 on all 8 unseen target context×Action probes.",
            "Scratch MAE minus transfer MAE >=0.55 in every seed.",
            "Binding-write-cut MAE >=0.49; source-binding-copy MAE >=0.98.",
            "Shared-representation-cut and scratch probe MAE differ by at most 1e-6, eliminating the source-representation advantage when shared deltas are removed.",
            "Action potentials, learned node deltas, nondeclared edge writes, target shared-edge writes in transfer, and heldout target direct samples remain exact-zero.",
        ],
        "a_e_competing_explanations": {
            "A_signal_exposure": "all arms receive byte-identical target calibration Action/outcome sequences",
            "B_owner_missing": "post-sample/pre-consequence Action-conditioned prediction route is the only admitted runtime addition",
            "C_value_system_absent": "all learning targets are Objective-Fact; no reward/value/A7/correct-action label",
            "D_selection_pressure": "not applicable; fixed-topology non-evolutionary component",
            "E_identifiability": "reversed recoding plus binding-cut, representation-cut, source-copy, and equal-exposure scratch separate reusable representation from binding copy/leakage",
        },
        "claim_boundary": "fixed-topology linear visible-feature Objective-Fact representation reuse with recalibratable sampled-Action binding only; no Action control, value/reward, arbitrary remap, nonlinear/open-ended generalization, topology evolution, selection/evolution, or planning claim",
        "replacement_audit": {
            "supersedes_target": "60f7432cf42e7a9847ac827eb35c096fe3c415f4ecb2ee000923561a73566458",
            "reason": "observer-only repair: first run hard-coded node learned-delta exact-zero instead of recording runtime state",
            "scientific_parameters_changed": False,
            "thresholds_changed": False,
            "arms_changed": False,
            "seeds_changed": False,
            "exposure_changed": False
        },
        "formal_evidence": False,
    }


SOURCE_IDENTITY_PATHS = (
    "src/se/subject_vm/config.py",
    "src/se/subject_vm/prediction.py",
    "src/se/subject_vm/runtime.py",
    "src/se/subject_vm/storage.py",
    "src/se/experiments/subject_vm_prediction_bind_g0_action_effect_transfer.py",
    "tests/test_subject_vm_prediction_p1.py",
    "tests/test_subject_vm_prediction_g0.py",
    "tests/test_subject_vm_prediction_bind_g0.py",
    "studies/d1z_subject_vm_prediction_bind_g0_action_effect_transfer_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_bind_g0_action_effect_transfer_v1/independent_assessment.py",
    "docs/迭代/v0.193_BIND_G0_ActionEffectBindingTransfer.md",
)


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    payload = target_payload()
    payload["source_identity"] = [
        {"path": relative, "sha256": _sha256_file(project / relative)}
        for relative in SOURCE_IDENTITY_PATHS
    ]
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return {"status": "WRITTEN", "target_sha256": payload["canonical_sha256"], "source_count": len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    canonical = str(payload.get("canonical_sha256", ""))
    body = {k: v for k, v in payload.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("BIND-G0 target canonical SHA mismatch")
    expected = target_payload()
    comparable = {k: v for k, v in payload.items() if k not in {"canonical_sha256", "source_identity"}}
    if comparable != expected:
        raise ValueError("BIND-G0 target scientific payload mismatch")
    for row in payload.get("source_identity", []):
        path = project / str(row["path"])
        if _sha256_file(path) != str(row["sha256"]):
            raise ValueError(f"BIND-G0 frozen source changed: {row['path']}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(payload.get("source_identity", []))}


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1) for name in SUBJECT_VM_REGION_NAMES)


def _config(*, shared_write: bool, binding_write: bool) -> SubjectVMConfig:
    p = Parameters(); p.validate()
    return SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE2_SCHEMA,
        node_state_width=3,
        regions=_regions(),
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        prediction=SubjectVMPredictionConfig(
            schema=SUBJECT_VM_PREDICTION_SCHEMA,
            enabled=True,
            max_active_paths=1,
            prediction_clip=p.prediction_clip,
            error_clip=p.error_clip,
            learning_rate=0.5,
            learned_delta_clip=8.0,
            write_enabled=False,
            edge_write_enabled=True,
            edge_learning_rate=p.edge_learning_rate,
            edge_learned_delta_clip=p.edge_learned_delta_clip,
            max_edge_write_paths=p.max_edge_write_paths,
            action_conditioning_enabled=True,
            action_conditioned_shared_write_enabled=shared_write,
            action_binding_write_enabled=binding_write,
        ),
    )


def _runtime(*, shared_write: bool, binding_write: bool) -> SubjectVMRuntime:
    runtime = SubjectVMRuntime.initialize(
        _config(shared_write=shared_write, binding_write=binding_write),
        entity_capacity=1,
        active_rows=np.array([0], dtype=np.int32),
        entity_ids=np.array([51], dtype=np.uint64),
        subject_ids=np.array([501], dtype=np.uint64),
    )
    assert runtime.storage is not None
    s = runtime.storage
    s.node_expressed[0, :5] = True
    s.node_operator_id[0, :5] = OP_LINEAR
    s.node_activation_phase[0, :4] = 0
    s.node_activation_phase[0, 4] = 1
    s.node_input_port[0, 0] = 0
    s.node_input_port[0, 1] = 1
    s.node_input_gate[0, :2] = 1.0
    s.node_bias[0, 2:4] = 1.0
    s.node_output_port[0, 2:4] = np.array(ACTIONS, dtype=np.int16)
    s.node_output_gate[0, 2:4] = 0.0
    s.node_prediction_port[0, 4] = np.int16(RESOURCE0_FACT)
    s.node_prediction_gate[0, 4] = 1.0
    s.edge_expressed[0, :4] = True
    s.edge_source[0, :4] = np.array([0, 1, 2, 3], dtype=np.int16)
    s.edge_target[0, :4] = np.int16(4)
    s.edge_forward_gate[0, :4] = 0.0
    s.edge_bandwidth[0, :4] = 8.0
    s.edge_delay[0, :4] = 0
    s.edge_phase_mask[0, :4] = np.uint8(ACTIVATION_PHASE_MASK)
    s.validate_internal()
    return runtime


def _event(runtime: SubjectVMRuntime, *, y: float, action: int, tick: int, event_id: int) -> SubjectVMObjectiveEventBatch:
    assert runtime.storage is not None
    resource = np.zeros((1, 4), dtype=np.float32); resource[0, 0] = np.float32(y)
    return SubjectVMObjectiveEventBatch(
        tick=tick,
        rows=np.array([0], dtype=np.int32),
        event_ids=np.array([event_id], dtype=np.uint64),
        entity_ids=runtime.storage.owner_entity_id[[0]].copy(),
        subject_ids=runtime.storage.owner_subject_id[[0]].copy(),
        action_ids=np.array([action], dtype=np.int16),
        target_subject_ids=np.array([0], dtype=np.uint64),
        success=np.array([True]),
        failure_reason=np.array([0], dtype=np.uint8),
        sampled_probability=np.array([0.5], dtype=np.float32),
        objective_delta=np.zeros((1, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32),
        resolution_resource_delta=resource,
        resolution_internal_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_energy_cost=np.zeros(1, dtype=np.float32),
    )


def _step(runtime: SubjectVMRuntime, context: tuple[float, float], action: int, *, y: float, tick: int, event_id: int) -> dict[str, Any]:
    inputs = np.zeros((1, 16), dtype=np.float32); inputs[0, :2] = context
    activation = runtime.activate(rows=np.array([0], dtype=np.int32), input_values=inputs, tick=tick, output_width=8)
    projection = runtime.commit_prediction(np.array([0], dtype=np.int32), tick=tick, sampled_actions=np.array([action], dtype=np.int16))
    predicted = float(projection.values[0, RESOURCE0_FACT])
    runtime.commit_objective_events(_event(runtime, y=y, action=action, tick=tick + 1, event_id=event_id))
    return {"context": list(context), "action": int(action), "outcome": float(y), "prediction": predicted, "error": float(y - predicted), "action_nonzero": int(np.count_nonzero(activation.action_potentials))}


def _weights(runtime: SubjectVMRuntime) -> list[float]:
    assert runtime.storage is not None
    return [float(x) for x in runtime.storage.edge_learned_forward_gate_delta[0, :4]]


def _state_audit(runtime: SubjectVMRuntime) -> dict[str, Any]:
    assert runtime.storage is not None and runtime.prediction_owner is not None
    s = runtime.storage
    return {
        "node_learned_bias_delta": [float(x) for x in s.node_learned_bias_delta[0]],
        "edge_learned_forward_gate_delta": [float(x) for x in s.edge_learned_forward_gate_delta[0]],
        "pending_commitment_valid": bool(runtime.prediction_owner.commitment_valid[0]),
        "pending_commitment_action_id": int(runtime.prediction_owner.commitment_action_id[0]),
        "prediction_readout_output_port": int(s.node_output_port[0, 4]),
        "prediction_readout_modulation_gate": float(s.node_modulation_gate[0, 4]),
        "prediction_readout_trace_port": int(s.node_trace_port[0, 4]),
        "prediction_readout_signal_port": int(s.node_signal_port[0, 4]),
        "prediction_readout_target_port": int(s.node_target_port[0, 4]),
    }


def _train_source(seed: int) -> tuple[SubjectVMRuntime, dict[str, Any]]:
    p = Parameters(); p.validate(); rng = np.random.default_rng(seed)
    runtime = _runtime(shared_write=True, binding_write=True)
    combinations = [(context, action) for context in PROBE_CONTEXTS for action in ACTIONS]
    tick = 0; event_id = 1; nonzero = 0
    for _ in range(p.source_training_epochs):
        for index in rng.permutation(len(combinations)).tolist():
            context, action = combinations[index]
            row = _step(runtime, context, action, y=_relation(context, action, target=False), tick=tick, event_id=event_id)
            nonzero += int(row["action_nonzero"])
            tick += 2; event_id += 1
    expected = np.array([0.75, 0.25, 0.5, -0.5], dtype=np.float64)
    actual = np.array(_weights(runtime), dtype=np.float64)
    return runtime, {"weights": actual.tolist(), "max_abs_weight_error": float(np.max(np.abs(actual - expected))), "action_nonzero_total": nonzero, "next_tick": tick, "next_event_id": event_id, "state_audit": _state_audit(runtime)}


def _arm_from_source(source: SubjectVMRuntime, arm: str) -> SubjectVMRuntime:
    flags = {
        "transfer": (False, True),
        "scratch": (True, True),
        "binding-write-cut": (False, False),
        "shared-representation-cut": (False, True),
        "source-binding-copy": (False, False),
    }
    runtime = _runtime(shared_write=flags[arm][0], binding_write=flags[arm][1])
    assert source.storage is not None and runtime.storage is not None
    source_w = source.storage.edge_learned_forward_gate_delta[0, :4]
    if arm in {"transfer", "binding-write-cut"}:
        runtime.storage.edge_learned_forward_gate_delta[0, :2] = source_w[:2]
    elif arm == "source-binding-copy":
        runtime.storage.edge_learned_forward_gate_delta[0, :4] = source_w
    return runtime


def _calibration_sequence(seed: int) -> list[int]:
    p = Parameters(); rng = np.random.default_rng(seed ^ 0xB1D600)
    actions = [0] * p.target_samples_per_action + [1] * p.target_samples_per_action
    rng.shuffle(actions)
    return [int(x) for x in actions]


def _calibrate(runtime: SubjectVMRuntime, actions: list[int], *, tick0: int, event0: int) -> list[dict[str, Any]]:
    rows = []
    for offset, action in enumerate(actions):
        rows.append(_step(runtime, CALIBRATION_CONTEXT, action, y=_relation(CALIBRATION_CONTEXT, action, target=True), tick=tick0 + 2 * offset, event_id=event0 + offset))
    return rows


def _probes(runtime: SubjectVMRuntime, *, tick0: int) -> list[dict[str, Any]]:
    result = []
    for index, (context, action) in enumerate((c, a) for c in PROBE_CONTEXTS for a in ACTIONS):
        clone = runtime.clone()
        inputs = np.zeros((1, 16), dtype=np.float32); inputs[0, :2] = context
        activation = clone.activate(rows=np.array([0], dtype=np.int32), input_values=inputs, tick=tick0 + index, output_width=8)
        projection = clone.commit_prediction(np.array([0], dtype=np.int32), tick=tick0 + index, sampled_actions=np.array([action], dtype=np.int16))
        prediction = float(projection.values[0, RESOURCE0_FACT]); target = _relation(context, action, target=True)
        result.append({"context": list(context), "action": int(action), "prediction": prediction, "target": target, "error": float(target - prediction), "abs_error": abs(float(target - prediction)), "action_nonzero": int(np.count_nonzero(activation.action_potentials))})
    return result


def _arm_summary(runtime: SubjectVMRuntime, calibration: list[dict[str, Any]], probes: list[dict[str, Any]], initial_weights: list[float]) -> dict[str, Any]:
    errors = np.array([row["abs_error"] for row in probes], dtype=np.float64)
    return {
        "initial_weights": initial_weights,
        "final_weights": _weights(runtime),
        "calibration": calibration,
        "probes": probes,
        "probe_mae": float(np.mean(errors)),
        "probe_max_abs_error": float(np.max(errors)),
        "action_nonzero_total": int(sum(row["action_nonzero"] for row in calibration) + sum(row["action_nonzero"] for row in probes)),
        "state_audit": _state_audit(runtime),
    }


def run_record(*, seed: int, target: dict[str, Any]) -> dict[str, Any]:
    if int(seed) not in DEVELOPMENT_SEEDS or int(seed) not in target["development_seeds"]:
        raise ValueError("BIND-G0 seed is outside frozen development panel")
    p = Parameters(); p.validate()
    source, source_summary = _train_source(int(seed))
    actions = _calibration_sequence(int(seed))
    arms: dict[str, Any] = {}
    for arm in ARMS:
        runtime = _arm_from_source(source, arm)
        initial = _weights(runtime)
        calibration = _calibrate(runtime, actions, tick0=5000, event0=50000)
        probes = _probes(runtime, tick0=9000)
        arms[arm] = _arm_summary(runtime, calibration, probes, initial)
    transfer = arms["transfer"]; scratch = arms["scratch"]; binding_cut = arms["binding-write-cut"]; rep_cut = arms["shared-representation-cut"]; source_copy = arms["source-binding-copy"]
    source_w = np.array(source_summary["weights"], dtype=np.float64)
    transfer_final = np.array(transfer["final_weights"], dtype=np.float64)
    exact_zero_checks = {
        "all_action_potentials_zero": all(int(arms[a]["action_nonzero_total"]) == 0 for a in ARMS) and int(source_summary["action_nonzero_total"]) == 0,
        "transfer_source_binding_reset": transfer["initial_weights"][2:] == [0.0, 0.0],
        "transfer_shared_unchanged": bool(np.array_equal(transfer_final[:2].astype(np.float32), source_w[:2].astype(np.float32))),
        "scratch_shared_remains_zero": arms["scratch"]["final_weights"][:2] == [0.0, 0.0],
        "binding_cut_binding_zero": arms["binding-write-cut"]["final_weights"][2:] == [0.0, 0.0],
        "node_learned_delta_zero_all_arms": all(
            all(float(v) == 0.0 for v in audit["node_learned_bias_delta"])
            for audit in [source_summary["state_audit"], *[arms[a]["state_audit"] for a in ARMS]]
        ),
        "nondeclared_edge_delta_zero_all_arms": all(
            all(float(v) == 0.0 for v in audit["edge_learned_forward_gate_delta"][4:])
            for audit in [source_summary["state_audit"], *[arms[a]["state_audit"] for a in ARMS]]
        ),
        "no_pending_commitment_after_calibration": all(
            not bool(arms[a]["state_audit"]["pending_commitment_valid"]) for a in ARMS
        ),
        "prediction_readout_terminal_neutral": all(
            int(arms[a]["state_audit"]["prediction_readout_output_port"]) == -1
            and float(arms[a]["state_audit"]["prediction_readout_modulation_gate"]) == 0.0
            and int(arms[a]["state_audit"]["prediction_readout_trace_port"]) == -1
            and int(arms[a]["state_audit"]["prediction_readout_signal_port"]) == -1
            and int(arms[a]["state_audit"]["prediction_readout_target_port"]) == -1
            for a in ARMS
        ),
        "heldout_target_direct_samples_zero": all(tuple(row["context"]) == CALIBRATION_CONTEXT for a in ARMS for row in arms[a]["calibration"]),
        "identical_calibration_actions": all([row["action"] for row in arms[a]["calibration"]] == actions for a in ARMS),
        "identical_calibration_outcomes": all([row["outcome"] for row in arms[a]["calibration"]] == [row["outcome"] for row in arms["transfer"]["calibration"]] for a in ARMS),
    }
    gates = {
        "source_weights": float(source_summary["max_abs_weight_error"]) <= p.source_weight_abs_error_max,
        "transfer_mae": float(transfer["probe_mae"]) <= p.transfer_probe_mae_max,
        "transfer_max_error": float(transfer["probe_max_abs_error"]) <= p.transfer_probe_max_abs_error,
        "transfer_advantage": float(scratch["probe_mae"] - transfer["probe_mae"]) >= p.transfer_advantage_over_scratch_min,
        "binding_cut": float(binding_cut["probe_mae"]) >= p.binding_cut_mae_min,
        "source_copy_wrong": float(source_copy["probe_mae"]) >= p.source_copy_mae_min,
        "representation_cut_removes_advantage": abs(float(rep_cut["probe_mae"] - scratch["probe_mae"])) <= p.representation_cut_scratch_mae_gap_max,
        "exact_zero_controls": all(exact_zero_checks.values()),
    }
    record = {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "target_sha256": target["canonical_sha256"],
        "seed": int(seed),
        "calibration_actions": actions,
        "source": source_summary,
        "arms": arms,
        "metrics": {
            "transfer_probe_mae": transfer["probe_mae"],
            "scratch_probe_mae": scratch["probe_mae"],
            "transfer_advantage": float(scratch["probe_mae"] - transfer["probe_mae"]),
            "binding_cut_probe_mae": binding_cut["probe_mae"],
            "representation_cut_probe_mae": rep_cut["probe_mae"],
            "source_copy_probe_mae": source_copy["probe_mae"],
        },
        "exact_zero_checks": exact_zero_checks,
        "gates": gates,
        "supported": all(gates.values()),
    }
    record["record_sha256"] = _canonical_sha256(record)
    return record


def assemble(*, target: Path, input_root: Path, output: Path) -> dict[str, Any]:
    target_doc = json.loads(target.read_text(encoding="utf-8"))
    records = []
    for seed in target_doc["development_seeds"]:
        path = input_root / f"seed_{int(seed)}.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        digest = str(record.get("record_sha256", "")); body = {k: v for k, v in record.items() if k != "record_sha256"}
        if _canonical_sha256(body) != digest:
            raise ValueError(f"BIND-G0 record SHA mismatch for seed {seed}")
        if record["target_sha256"] != target_doc["canonical_sha256"] or int(record["seed"]) != int(seed):
            raise ValueError("BIND-G0 record identity mismatch")
        records.append(record)
    report = {
        "schema": REPORT_SCHEMA,
        "stage": STAGE,
        "target_sha256": target_doc["canonical_sha256"],
        "record_count": len(records),
        "supported_seeds": sum(bool(r["supported"]) for r in records),
        "development_supported": all(bool(r["supported"]) for r in records),
        "max_source_weight_abs_error": max(float(r["source"]["max_abs_weight_error"]) for r in records),
        "max_transfer_probe_mae": max(float(r["metrics"]["transfer_probe_mae"]) for r in records),
        "min_transfer_advantage": min(float(r["metrics"]["transfer_advantage"]) for r in records),
        "min_binding_cut_probe_mae": min(float(r["metrics"]["binding_cut_probe_mae"]) for r in records),
        "min_source_copy_probe_mae": min(float(r["metrics"]["source_copy_probe_mae"]) for r in records),
        "max_representation_cut_scratch_gap": max(abs(float(r["metrics"]["representation_cut_probe_mae"] - r["metrics"]["scratch_probe_mae"])) for r in records),
        "record_sha256": {str(r["seed"]): r["record_sha256"] for r in records},
    }
    report["report_sha256"] = _canonical_sha256(report)
    _write_json(output, report)
    return report


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p_target = sub.add_parser("write-target"); p_target.add_argument("--project", default="."); p_target.add_argument("--output", required=True)
    p_verify = sub.add_parser("verify-target"); p_verify.add_argument("--project", default="."); p_verify.add_argument("--target", required=True)
    p_run = sub.add_parser("run-record"); p_run.add_argument("--project", default="."); p_run.add_argument("--target", required=True); p_run.add_argument("--seed", type=int, required=True); p_run.add_argument("--output", required=True)
    p_assemble = sub.add_parser("assemble"); p_assemble.add_argument("--project", default="."); p_assemble.add_argument("--target", required=True); p_assemble.add_argument("--input-root", required=True); p_assemble.add_argument("--output", required=True)
    args = parser.parse_args(argv); project = Path(args.project).resolve()
    if args.command == "write-target":
        print(json.dumps(write_target(project=project, output=Path(args.output)), ensure_ascii=False, indent=2))
    elif args.command == "verify-target":
        print(json.dumps(verify_target(project=project, target=Path(args.target)), ensure_ascii=False, indent=2))
    elif args.command == "run-record":
        verify_target(project=project, target=Path(args.target)); target_doc = json.loads(Path(args.target).read_text(encoding="utf-8")); record = run_record(seed=args.seed, target=target_doc); _write_json(Path(args.output), record); print(json.dumps({"status": "OK", "seed": args.seed, "record_sha256": record["record_sha256"]}))
    elif args.command == "assemble":
        verify_target(project=project, target=Path(args.target)); print(json.dumps(assemble(target=Path(args.target), input_root=Path(args.input_root), output=Path(args.output)), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
