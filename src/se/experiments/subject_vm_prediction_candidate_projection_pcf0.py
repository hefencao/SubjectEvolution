"""PRED-CF0 pre-sample neutral candidate-consequence projection.

This development component composes previously qualified fixed-topology
prediction/generalization/Action-binding learning with a read-only multi-
Action projection.  It does not rank candidates or route them into policy.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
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

STAGE = "PRED-CF0"
TARGET_SCHEMA = "se-subject-vm-pred-cf0-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-cf0-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-cf0-development-report-v1"
DEVELOPMENT_SEEDS = (68201, 68202, 68203, 68204, 68205, 68206, 68207, 68208)
CONTEXTS = ((-1.0, -1.0), (-1.0, 1.0), (1.0, -1.0), (1.0, 1.0))
ACTIONS = (0, 1)
RESOURCE0_FACT = len(OBJECTIVE_EVENT_DELTA_NAMES)
EXPECTED_WEIGHTS = np.asarray([0.75, 0.25, -0.5, 0.5], dtype=np.float64)


@dataclass(frozen=True)
class Parameters:
    training_epochs: int = 64
    edge_learning_rate: float = 0.25
    edge_learned_delta_clip: float = 2.0
    max_edge_write_paths: int = 4
    prediction_clip: float = 8.0
    error_clip: float = 8.0
    trained_weight_abs_error_max: float = 0.01
    heldout_candidate_mae_max: float = 0.02
    heldout_candidate_max_abs_error: float = 0.02
    slot_permutation_abs_diff_max: float = 1e-6
    active_mask_abs_diff_max: float = 1e-7

    def validate(self) -> None:
        if self.training_epochs != 64 or self.edge_learning_rate != 0.25:
            raise ValueError("PRED-CF0 frozen training constants changed")
        if self.edge_learned_delta_clip != 2.0 or self.max_edge_write_paths != 4:
            raise ValueError("PRED-CF0 frozen edge bounds changed")
        if self.prediction_clip != 8.0 or self.error_clip != 8.0:
            raise ValueError("PRED-CF0 frozen prediction bounds changed")
        if (
            self.trained_weight_abs_error_max != 0.01
            or self.heldout_candidate_mae_max != 0.02
            or self.heldout_candidate_max_abs_error != 0.02
            or self.slot_permutation_abs_diff_max != 1e-6
            or self.active_mask_abs_diff_max != 1e-7
        ):
            raise ValueError("PRED-CF0 frozen support thresholds changed")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _record_sha(payload: dict[str, Any]) -> str:
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()


def _relation(context: tuple[float, float], action: int) -> float:
    return 0.75 * float(context[0]) + 0.25 * float(context[1]) + (-0.5 if int(action) == 0 else 0.5)


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "contexts": [list(x) for x in CONTEXTS],
        "actions": list(ACTIONS),
        "target_fact_index": RESOURCE0_FACT,
        "relation": "y = 0.75*x1 + 0.25*x2 + {A0:-0.5,A1:+0.5}",
        "parameters": asdict(p),
        "protocol": {
            "heldout_fold": "seed modulo 4",
            "heldout_direct_outcome_samples": 0,
            "training_context_count": 3,
            "training_actions_per_context": 2,
            "candidate_projection_before_any_probe_sampling_or_commit": True,
            "candidate_axis": "canonical Action 0..7",
            "candidate_feasibility": "ordinary boolean Action mask only",
            "slot_permutation_control": "swap physical node slots for A0/A1 identity while preserving output-port identity",
            "candidate_disabled_cut": True,
            "read_only_snapshot_audit": True,
        },
        "stop_conditions": [
            "Stop if a second prediction/action-value network, Q table, reward/value scalar, correct-Action label, or topology mutation enters the route.",
            "Stop if candidate projection commits prediction state or writes learned deltas/policy eligibility.",
            "Stop if already sampled Action, realized probe consequence, future event, fitness, or observer target is read by candidate projection.",
            "Stop if candidate projection changes Action potentials/logits/sampler or performs ranking/value interpretation.",
            "Stop if infeasible Actions are active or physical action-node slot permutation changes Action-aligned candidate values beyond the frozen tolerance.",
            "Stop if any seed misses the frozen fixed-topology support gates; return to A-E and keep TOPO-T0 blocked.",
        ],
        "support_conditions": [
            "Training on three contexts recovers the four ordinary learned edge weights within 0.01 without using candidate projection.",
            "The held-out context receives zero direct outcome samples and one pre-sample read-only batch predicts both feasible A0/A1 neutral resource0 consequences with MAE <=0.02 and max error <=0.02.",
            "A0-only and A1-only feasible masks preserve the active candidate value and make all infeasible candidate values/path counts exact-zero.",
            "Swapping the physical node slots that carry A0/A1 while preserving output-port Action identity changes Action-aligned candidate values by at most 1e-6.",
            "Projection leaves SubjectVMStorage and SubjectVMPredictionOwner snapshot arrays byte-equivalent; commitment/error validity is exactly unchanged before/after projection (a retained settled error may remain valid), and pre-existing Action potentials remain unchanged.",
            "Candidate-disabled config rejects the new read-only API while legacy single sampled-Action prediction remains available under its own existing contract.",
        ],
        "a_e_competing_explanations": {
            "A_signal_exposure_insufficient": "candidate projection receives no new outcome exposure; training budget and heldout zero-sample context are frozen",
            "B_owner_missing": "the admitted delta is only a multi-candidate read-only projection owner/API over existing conditioned prediction computation",
            "C_value_system_absent": "Objective-Fact coordinates remain neutral and no candidate is interpreted as good/bad",
            "D_selection_pressure_insufficient": "not applicable to this fixed-topology read-only component",
            "E_task_not_identifiable": "heldout two-Action consequences, feasible-mask cuts, physical node-slot permutation, disabled cut, and exact no-write audit separate candidate identity from copy/order leakage",
        },
        "claim_boundary": "read-only fixed-topology pre-sample neutral feasible-Action consequence surface only; no Action value/comparison, prediction-driven control, planning, topology, selection/evolution, or open-ended generalization",
        "replacement_audit": {
            "supersedes_target": "22a9cf7c01aaa4f4230bb9fc42fbc3bc75e6835c9937dfbd5a1306fafea8321e",
            "earlier_invalid_serialization_target": "a00292c3f8ded39d49d3436481e58f29c7c7dde3738be509e64d3e173f73b336",
            "reason": "identifiability observer repair: target 22a9cf7c froze 0/8 because its no_commit_or_error gate required retained settled error_valid=false instead of measuring no-new projection state; fresh seeds avoid posthoc reuse",
            "scientific_parameters_changed": False,
            "thresholds_changed": False,
            "contexts_changed": False,
            "actions_changed": False,
            "seeds_changed": True,
            "seed_change_reason": "68101..68108 were observed under the frozen nonqualified target; replacement uses fresh 68201..68208 with the same fold mapping",
            "training_exposure_changed": False,
            "heldout_exposure_changed": False
        },
        "formal_evidence": False,
    }


SOURCE_IDENTITY_PATHS = (
    "src/se/subject_vm/config.py",
    "src/se/subject_vm/prediction.py",
    "src/se/subject_vm/runtime.py",
    "src/se/subject_vm/__init__.py",
    "src/se/experiments/subject_vm_prediction_candidate_projection_pcf0.py",
    "tests/test_subject_vm_prediction_candidate_projection.py",
    "studies/d1z_subject_vm_prediction_candidate_projection_pcf0_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_candidate_projection_pcf0_v1/independent_assessment.py",
    "docs/迭代/v0.193_PRED_CF0_采样前中性候选后果投影.md",
)


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    payload = target_payload()
    payload["source_identity"] = [
        {"path": relative, "sha256": _sha256_file(project / relative)}
        for relative in SOURCE_IDENTITY_PATHS
    ]
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return {
        "status": "WRITTEN",
        "target_sha256": payload["canonical_sha256"],
        "source_count": len(SOURCE_IDENTITY_PATHS),
    }


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    canonical = str(payload.get("canonical_sha256", ""))
    body = {k: v for k, v in payload.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("PRED-CF0 target canonical SHA mismatch")
    comparable = {k: v for k, v in payload.items() if k not in {"canonical_sha256", "source_identity"}}
    if comparable != target_payload():
        raise ValueError("PRED-CF0 target scientific payload mismatch")
    for row in payload.get("source_identity", []):
        path = project / str(row["path"])
        if _sha256_file(path) != str(row["sha256"]):
            raise ValueError(f"PRED-CF0 frozen source changed: {row['path']}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(payload.get("source_identity", []))}


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _config(*, candidate_enabled: bool = True) -> SubjectVMConfig:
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
            candidate_projection_enabled=candidate_enabled,
            action_conditioned_shared_write_enabled=True,
            action_binding_write_enabled=True,
        ),
    )


def _runtime(*, swap_action_slots: bool = False, candidate_enabled: bool = True) -> SubjectVMRuntime:
    runtime = SubjectVMRuntime.initialize(
        _config(candidate_enabled=candidate_enabled),
        entity_capacity=1,
        active_rows=np.array([0], dtype=np.int32),
        entity_ids=np.array([81], dtype=np.uint64),
        subject_ids=np.array([801], dtype=np.uint64),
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
    action_nodes = (3, 2) if swap_action_slots else (2, 3)
    s.node_bias[0, list(action_nodes)] = 1.0
    s.node_output_port[0, action_nodes[0]] = np.int16(0)
    s.node_output_port[0, action_nodes[1]] = np.int16(1)
    s.node_output_gate[0, list(action_nodes)] = 0.0
    s.node_prediction_port[0, 4] = np.int16(RESOURCE0_FACT)
    s.node_prediction_gate[0, 4] = 1.0
    s.edge_expressed[0, :4] = True
    s.edge_source[0, :4] = np.array([0, 1, action_nodes[0], action_nodes[1]], dtype=np.int16)
    s.edge_target[0, :4] = np.int16(4)
    s.edge_forward_gate[0, :4] = 0.0
    s.edge_bandwidth[0, :4] = 8.0
    s.edge_delay[0, :4] = 0
    s.edge_phase_mask[0, :4] = np.uint8(ACTIVATION_PHASE_MASK)
    s.validate_internal()
    return runtime


def _event(runtime: SubjectVMRuntime, *, y: float, action: int, tick: int, event_id: int) -> SubjectVMObjectiveEventBatch:
    assert runtime.storage is not None
    resource = np.zeros((1, 4), dtype=np.float32)
    resource[0, 0] = np.float32(y)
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


def _activate(runtime: SubjectVMRuntime, context: tuple[float, float], *, tick: int) -> np.ndarray:
    inputs = np.zeros((1, 16), dtype=np.float32)
    inputs[0, :2] = context
    return runtime.activate(
        rows=np.array([0], dtype=np.int32), input_values=inputs, tick=tick, output_width=8
    ).action_potentials.copy()


def _train(*, seed: int, heldout_fold: int, swap_action_slots: bool = False) -> SubjectVMRuntime:
    p = Parameters(); p.validate()
    rng = np.random.default_rng(seed)
    runtime = _runtime(swap_action_slots=swap_action_slots, candidate_enabled=True)
    training = [(ctx, action) for index, ctx in enumerate(CONTEXTS) if index != heldout_fold for action in ACTIONS]
    tick = 0
    event_id = 1
    for _ in range(p.training_epochs):
        for index in rng.permutation(len(training)).tolist():
            context, action = training[index]
            _activate(runtime, context, tick=tick)
            runtime.commit_prediction(
                np.array([0], dtype=np.int32), tick=tick,
                sampled_actions=np.array([action], dtype=np.int16),
            )
            runtime.commit_objective_events(
                _event(runtime, y=_relation(context, action), action=action, tick=tick + 1, event_id=event_id)
            )
            tick += 2
            event_id += 1
    return runtime


def _semantic_weights(runtime: SubjectVMRuntime) -> list[float]:
    assert runtime.storage is not None
    s = runtime.storage
    values = [float(s.edge_learned_forward_gate_delta[0, 0]), float(s.edge_learned_forward_gate_delta[0, 1])]
    by_action: dict[int, float] = {}
    for edge in (2, 3):
        source = int(s.edge_source[0, edge])
        action = int(s.node_output_port[0, source])
        by_action[action] = float(s.edge_learned_forward_gate_delta[0, edge])
    values.extend([by_action[0], by_action[1]])
    return values


def _snapshot_digest(runtime: SubjectVMRuntime) -> str:
    assert runtime.storage is not None and runtime.prediction_owner is not None
    h = hashlib.sha256()
    for payload in (runtime.storage.snapshot_state()["arrays"], runtime.prediction_owner.snapshot_state()["arrays"]):
        for name in sorted(payload):
            array = np.asarray(payload[name])
            h.update(name.encode())
            h.update(str(array.dtype).encode())
            h.update(np.asarray(array.shape, dtype=np.int64).tobytes())
            h.update(array.tobytes())
    return h.hexdigest()


def _probe(runtime: SubjectVMRuntime, context: tuple[float, float], *, tick: int) -> dict[str, Any]:
    assert runtime.prediction_owner is not None
    action_potentials = _activate(runtime, context, tick=tick)
    commitment_valid_before = bool(runtime.prediction_owner.commitment_valid[0])
    error_valid_before = bool(runtime.prediction_owner.error_valid[0])
    before = _snapshot_digest(runtime)
    mask = np.zeros((1, 8), dtype=bool); mask[0, :2] = True
    intact = runtime.project_prediction_candidates(np.array([0], dtype=np.int32), tick=tick, action_mask=mask)
    mask0 = np.zeros((1, 8), dtype=bool); mask0[0, 0] = True
    only0 = runtime.project_prediction_candidates(np.array([0], dtype=np.int32), tick=tick, action_mask=mask0)
    mask1 = np.zeros((1, 8), dtype=bool); mask1[0, 1] = True
    only1 = runtime.project_prediction_candidates(np.array([0], dtype=np.int32), tick=tick, action_mask=mask1)
    after = _snapshot_digest(runtime)
    return {
        "context": list(context),
        "action_potentials": [float(x) for x in action_potentials[0]],
        "intact_values": [float(intact.values[0, a, RESOURCE0_FACT]) for a in range(8)],
        "intact_feasible": [bool(x) for x in intact.feasible[0]],
        "intact_path_count": [int(x) for x in intact.active_path_count[0]],
        "a0_only_values": [float(only0.values[0, a, RESOURCE0_FACT]) for a in range(8)],
        "a0_only_path_count": [int(x) for x in only0.active_path_count[0]],
        "a1_only_values": [float(only1.values[0, a, RESOURCE0_FACT]) for a in range(8)],
        "a1_only_path_count": [int(x) for x in only1.active_path_count[0]],
        "snapshot_before": before,
        "snapshot_after": after,
        "commitment_valid_before": commitment_valid_before,
        "commitment_valid_after": bool(runtime.prediction_owner.commitment_valid[0]),
        "error_valid_before": error_valid_before,
        "error_valid_after": bool(runtime.prediction_owner.error_valid[0]),
    }


def run_record(*, seed: int, target: dict[str, Any]) -> dict[str, Any]:
    p = Parameters(**target["parameters"]); p.validate()
    heldout_fold = DEVELOPMENT_SEEDS.index(int(seed)) % len(CONTEXTS)
    context = CONTEXTS[heldout_fold]
    intact = _train(seed=seed, heldout_fold=heldout_fold, swap_action_slots=False)
    permuted = _train(seed=seed, heldout_fold=heldout_fold, swap_action_slots=True)
    intact_weights = _semantic_weights(intact)
    permuted_weights = _semantic_weights(permuted)
    probe = _probe(intact, context, tick=200000 + seed)
    permuted_probe = _probe(permuted, context, tick=210000 + seed)

    disabled = _runtime(candidate_enabled=False)
    assert disabled.storage is not None and intact.storage is not None
    disabled.storage.edge_learned_forward_gate_delta[0, :4] = intact.storage.edge_learned_forward_gate_delta[0, :4]
    _activate(disabled, context, tick=220000 + seed)
    cut_raised = False
    cut_message = ""
    try:
        disabled.project_prediction_candidates(
            np.array([0], dtype=np.int32), tick=220000 + seed,
            action_mask=np.array([[True, True, False, False, False, False, False, False]], dtype=bool),
        )
    except RuntimeError as exc:
        cut_raised = True
        cut_message = str(exc)

    expected = [_relation(context, action) for action in ACTIONS]
    actual = probe["intact_values"][:2]
    errors = [float(actual[i] - expected[i]) for i in range(2)]
    permuted_actual = permuted_probe["intact_values"][:2]
    gates = {
        "trained_weights": bool(max(abs(intact_weights[i] - EXPECTED_WEIGHTS[i]) for i in range(4)) <= p.trained_weight_abs_error_max),
        "heldout_candidate_accuracy": bool(float(np.mean(np.abs(errors))) <= p.heldout_candidate_mae_max and max(abs(x) for x in errors) <= p.heldout_candidate_max_abs_error),
        "mask_exactness": bool((
            abs(probe["a0_only_values"][0] - actual[0]) <= p.active_mask_abs_diff_max
            and abs(probe["a1_only_values"][1] - actual[1]) <= p.active_mask_abs_diff_max
            and all(x == 0.0 for x in probe["a0_only_values"][1:])
            and probe["a1_only_values"][0] == 0.0
            and all(x == 0.0 for x in probe["a1_only_values"][2:])
            and probe["a0_only_path_count"][0] == 1
            and probe["a1_only_path_count"][1] == 1
            and sum(probe["a0_only_path_count"][1:]) == 0
            and probe["a1_only_path_count"][0] == 0
            and sum(probe["a1_only_path_count"][2:]) == 0
        )),
        "slot_permutation_invariant": bool(max(abs(actual[i] - permuted_actual[i]) for i in range(2)) <= p.slot_permutation_abs_diff_max),
        "read_only": bool(probe["snapshot_before"] == probe["snapshot_after"] and permuted_probe["snapshot_before"] == permuted_probe["snapshot_after"]),
        "no_new_commitment_or_error": bool(
            probe["commitment_valid_before"] == probe["commitment_valid_after"]
            and probe["error_valid_before"] == probe["error_valid_after"]
            and permuted_probe["commitment_valid_before"] == permuted_probe["commitment_valid_after"]
            and permuted_probe["error_valid_before"] == permuted_probe["error_valid_after"]
        ),
        "action_isolated": bool(all(x == 0.0 for x in probe["action_potentials"]) and all(x == 0.0 for x in permuted_probe["action_potentials"])),
        "candidate_disabled_cut": bool(cut_raised),
    }
    record = {
        "schema": RECORD_SCHEMA,
        "target_sha256": target["canonical_sha256"],
        "seed": int(seed),
        "heldout_fold": int(heldout_fold),
        "heldout_context": list(context),
        "heldout_direct_outcome_samples": 0,
        "expected_candidates": expected,
        "intact_semantic_weights": intact_weights,
        "permuted_semantic_weights": permuted_weights,
        "probe": probe,
        "permuted_probe": permuted_probe,
        "candidate_disabled_cut": {"raised": cut_raised, "message": cut_message},
        "gates": gates,
        "supported": all(gates.values()),
    }
    record["record_sha256"] = _record_sha(record)
    return record


def assemble(*, target: Path, input_root: Path, output: Path) -> dict[str, Any]:
    target_doc = json.loads(target.read_text(encoding="utf-8"))
    records = []
    for seed in target_doc["development_seeds"]:
        record = json.loads((input_root / f"seed_{seed}.json").read_text(encoding="utf-8"))
        digest = record.pop("record_sha256")
        if _record_sha(record) != digest:
            raise ValueError(f"PRED-CF0 record SHA mismatch for seed {seed}")
        record["record_sha256"] = digest
        if record["target_sha256"] != target_doc["canonical_sha256"] or int(record["seed"]) != int(seed):
            raise ValueError("PRED-CF0 record identity mismatch")
        records.append(record)
    report = {
        "schema": REPORT_SCHEMA,
        "target_sha256": target_doc["canonical_sha256"],
        "record_count": len(records),
        "supported_seeds": sum(bool(x["supported"]) for x in records),
        "all_supported": all(bool(x["supported"]) for x in records),
        "max_trained_weight_abs_error": max(max(abs(float(x["intact_semantic_weights"][i]) - EXPECTED_WEIGHTS[i]) for i in range(4)) for x in records),
        "max_heldout_candidate_abs_error": max(max(abs(float(x["probe"]["intact_values"][i]) - float(x["expected_candidates"][i])) for i in range(2)) for x in records),
        "max_slot_permutation_abs_diff": max(max(abs(float(x["probe"]["intact_values"][i]) - float(x["permuted_probe"]["intact_values"][i])) for i in range(2)) for x in records),
        "records": [{"seed": x["seed"], "record_sha256": x["record_sha256"], "supported": x["supported"]} for x in records],
    }
    report["report_sha256"] = _record_sha(report)
    _write_json(output, report)
    return report
