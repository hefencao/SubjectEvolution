"""PRED-CI0 read-only graph-owned interpretation of pre-sample candidate facts.

The component composes an already-qualified PRED-CF0-style candidate
Objective-Fact surface with the already-qualified graph-owned modulation
substrate.  It deliberately stops before candidate comparison, winner selection
or Action routing.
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
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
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
    SubjectVMPredictionCandidateProjectionBatch,
    SubjectVMPredictionConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMTraceConfig,
)
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-CI0"
TARGET_SCHEMA = "se-subject-vm-pred-ci0-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-ci0-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-ci0-development-report-v1"
DEVELOPMENT_SEEDS = (68301, 68302, 68303, 68304, 68305, 68306, 68307, 68308)
CONTEXTS = ((-1.0, -1.0), (-1.0, 1.0), (1.0, -1.0), (1.0, 1.0))
ACTIONS = (0, 1)
RESOURCE0_FACT = len(OBJECTIVE_EVENT_DELTA_NAMES)
EXPECTED_WEIGHTS = np.asarray([0.5, 0.25, -0.5, 0.5], dtype=np.float64)

PRED_CONTEXT0_NODE = 0
PRED_CONTEXT1_NODE = 1
ACTION0_NODE = 2
ACTION1_NODE = 3
PREDICTION_NODE = 4
INTERP_CONTEXT_NODE = 5
INTERP_FACT_NODE = 6
INTERP_READOUT_NODE = 7
INTERP_CONTEXT_EDGE = 4
INTERP_FACT_EDGE = 5


@dataclass(frozen=True)
class Parameters:
    training_epochs: int = 64
    edge_learning_rate: float = 0.25
    edge_learned_delta_clip: float = 2.0
    max_edge_write_paths: int = 4
    prediction_clip: float = 8.0
    error_clip: float = 8.0
    interpretation_context_gate: float = 0.5
    interpretation_fact_gate: float = 1.0
    trained_weight_abs_error_max: float = 0.01
    candidate_max_abs_error: float = 0.02
    interpretation_max_abs_error: float = 0.02
    context_counterfactual_effect_min: float = 0.9
    permutation_abs_diff_max: float = 1.0e-6
    cut_abs_max: float = 1.0e-7

    def validate(self) -> None:
        if self.training_epochs != 64 or self.edge_learning_rate != 0.25:
            raise ValueError("PRED-CI0 frozen training constants changed")
        if self.edge_learned_delta_clip != 2.0 or self.max_edge_write_paths != 4:
            raise ValueError("PRED-CI0 frozen edge bounds changed")
        if self.prediction_clip != 8.0 or self.error_clip != 8.0:
            raise ValueError("PRED-CI0 frozen prediction bounds changed")
        if self.interpretation_context_gate != 0.5 or self.interpretation_fact_gate != 1.0:
            raise ValueError("PRED-CI0 frozen interpretation scaffold changed")
        if (
            self.trained_weight_abs_error_max != 0.01
            or self.candidate_max_abs_error != 0.02
            or self.interpretation_max_abs_error != 0.02
            or self.context_counterfactual_effect_min != 0.9
            or self.permutation_abs_diff_max != 1.0e-6
            or self.cut_abs_max != 1.0e-7
        ):
            raise ValueError("PRED-CI0 frozen support thresholds changed")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _record_sha(payload: dict[str, Any]) -> str:
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()


def _relation(context: tuple[float, float] | list[float], action: int) -> float:
    return 0.5 * float(context[0]) + 0.25 * float(context[1]) + (-0.5 if int(action) == 0 else 0.5)


def _interpretation_sign(seed: int) -> float:
    # Controlled graph parameter only for route identifiability.  It is not
    # learned/selected and does not imply a general value-system claim.
    return 1.0 if int(seed) % 2 else -1.0


def _expected_interpretation(*, seed: int, context: tuple[float, float] | list[float], fact: float) -> float:
    p = Parameters(); p.validate()
    return _interpretation_sign(seed) * (
        p.interpretation_context_gate * float(context[1])
        + p.interpretation_fact_gate * float(fact)
    )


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
        "prediction_relation": "y = 0.5*x1 + 0.25*x2 + {A0:-0.5,A1:+0.5}",
        "prediction_relation_structured": {"context_weights": [0.5, 0.25], "action_offsets": {"0": -0.5, "1": 0.5}},
        "interpretation_relation": "m = controlled_graph_sign * (0.5*x2 + candidate_resource0); controlled sign isolates existing graph-owned readout only",
        "interpretation_relation_structured": {"context_coordinate": 1, "context_gate": 0.5, "candidate_fact_gate": 1.0, "graph_sign": "odd seed:+1, even seed:-1"},
        "parameters": asdict(p),
        "protocol": {
            "heldout_fold": "seed index modulo 4",
            "heldout_direct_outcome_samples": 0,
            "training_context_count": 3,
            "training_actions_per_context": 2,
            "candidate_projection_used_during_training": False,
            "candidate_interpretation_used_during_training": False,
            "candidate_interpretation_before_any_probe_sampling_or_commit": True,
            "candidate_axis": "canonical Action 0..7",
            "sandbox_contract": "one fresh SubjectVMStorage clone per canonical Action slice from the same live snapshot; Action one-hot feedback coordinates exact-zero",
            "controlled_graph_parameter": "node_modulation_gate sign alternates by frozen seed only to identify graph-owned interpretation; no evolution/value claim",
            "context_counterfactual_control": "hold candidate facts fixed and flip ordinary x2 context input",
            "fact_identity_control": "swap A0/A1 candidate fact vectors while keeping Action labels fixed; interpretation must swap with facts",
            "candidate_set_control": "A0-only/A1-only masks must preserve aligned interpretation and leave infeasible exact-zero",
            "causal_cuts": ["candidate fact feedback gate=0", "graph-owned node_modulation_gate=0"],
            "slot_permutation_control": "swap physical A0/A1 source-node slots while preserving output-port Action identity",
            "raw_live_state_audit": "store complete storage/prediction snapshot arrays before/after candidate interpretation for independent equality recomputation",
        },
        "stop_conditions": [
            "Stop if a second value/comparator/Q network, designer utility scalar, correct Action label, winner/ranker, topology mutation, or Action sampler integration enters PRED-CI0.",
            "Stop if candidate facts must be committed into the live settled-event feedback lifecycle or if live storage/prediction/eligibility/learned arrays change.",
            "Stop if Action one-hot feedback coordinates are required by the interpretation route or interpretation follows Action labels after candidate-fact swap.",
            "Stop if fact-route or node_modulation_gate cuts preserve candidate interpretation.",
            "Stop if candidate-set or physical Action-node slot permutation changes Action-aligned interpretation beyond the frozen tolerance.",
            "Stop if any seed misses the frozen support gates; return to A-E and keep comparison/Action routing/TOPO-T0 blocked.",
        ],
        "support_conditions": [
            "Prediction training without candidate projection/interpretation recovers four ordinary learned edge weights within 0.01 and heldout candidate facts within 0.02 with zero heldout direct outcome samples.",
            "Every feasible candidate is interpreted from the same live snapshot through the existing graph-owned modulation readout with absolute error <=0.02 versus the frozen controlled graph relation; infeasible candidates remain exact-zero.",
            "Holding candidate facts fixed while flipping x2 changes interpretation magnitude by at least 0.9, proving ordinary context consumption.",
            "Swapping A0/A1 candidate fact vectors swaps aligned interpretation; changing feasible-set size or physical Action-node slots does not change the same Action/fact interpretation beyond 1e-6.",
            "Fact feedback-route cut and node_modulation_gate cut each collapse interpretation to <=1e-7.",
            "Complete raw live storage/prediction arrays before/after are exact-equal and pre-existing live Action potentials are unchanged; no new config/storage/checkpoint/parameter owner exists.",
        ],
        "a_e_competing_explanations": {
            "A_signal_exposure_insufficient": "reuse fixed prediction training/heldout zero-sample surface; no extra outcome exposure is introduced by interpretation",
            "B_owner_missing": "the only admitted delta is the legal read-only bridge; SG-14/SG-31 graph-owned interpretation owner already exists",
            "C_value_system_absent": "controlled graph sign/context parameters isolate route health only; general evolved value formation is explicitly not claimed",
            "D_selection_pressure_insufficient": "not applicable to this read-only non-evolutionary component",
            "E_task_not_identifiable": "context-held-fact control, fact swap, feasible-set control, physical slot permutation, two causal cuts and raw live-array audit separate route health from Action-label lookup or live-feedback side effects",
        },
        "claim_boundary": "read-only fixed-topology candidate Objective-Fact -> existing graph-owned per-candidate interpretation only; no candidate comparison/ranking, utility/reward definition, prediction-driven Action control, planning, topology, selection/evolution, or general value-system qualification",
        "formal_evidence": False,
    }


SOURCE_IDENTITY_PATHS = (
    "src/se/subject_vm/candidate_interpretation.py",
    "src/se/subject_vm/runtime.py",
    "src/se/subject_vm/prediction.py",
    "src/se/subject_vm/feedback_plasticity.py",
    "src/se/subject_vm/activation.py",
    "src/se/subject_vm/__init__.py",
    "src/se/experiments/subject_vm_prediction_candidate_interpretation_pci0.py",
    "tests/test_subject_vm_prediction_candidate_interpretation.py",
    "tests/test_subject_vm_prediction_candidate_interpretation_experiment.py",
    "studies/d1z_subject_vm_prediction_candidate_interpretation_pci0_v1/LOCAL_RUN_COMMANDS.md",
    "studies/d1z_subject_vm_prediction_candidate_interpretation_pci0_v1/run_development.py",
    "studies/d1z_subject_vm_prediction_candidate_interpretation_pci0_v1/independent_assessment.py",
    "docs/迭代/v0.193_PRED_CI0_候选后果图内解释桥.md",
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
        raise ValueError("PRED-CI0 target canonical SHA mismatch")
    expected = target_payload()
    for key, value in expected.items():
        if payload.get(key) != value:
            raise ValueError(f"PRED-CI0 target frozen field changed: {key}")
    identities = payload.get("source_identity")
    if not isinstance(identities, list) or len(identities) != len(SOURCE_IDENTITY_PATHS):
        raise ValueError("PRED-CI0 source identity count mismatch")
    for item, expected_path in zip(identities, SOURCE_IDENTITY_PATHS, strict=True):
        if item.get("path") != expected_path:
            raise ValueError("PRED-CI0 source identity path mismatch")
        if item.get("sha256") != _sha256_file(project / expected_path):
            raise ValueError(f"PRED-CI0 source identity changed: {expected_path}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(identities)}


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=4, edge_capacity=4, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _config() -> SubjectVMConfig:
    p = Parameters(); p.validate()
    return SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3B_SCHEMA,
        node_state_width=3,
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
            decay=0.5,
            clip=4.0,
            max_age_ticks=4,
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
            modulation_clip=8.0,
            modulation_readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
            step_scale=0.25,
            node_bias_delta_clip=1.0,
            edge_forward_gate_delta_clip=1.0,
            node_bias_bound=8.0,
            edge_forward_gate_bound=8.0,
            max_l1_delta_per_tick=2.0,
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
            candidate_projection_enabled=True,
            action_conditioned_shared_write_enabled=True,
            action_binding_write_enabled=True,
        ),
    )


def _runtime(*, swap_action_slots: bool = False) -> SubjectVMRuntime:
    runtime = SubjectVMRuntime.initialize(
        _config(),
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([83], dtype=np.uint64),
        subject_ids=np.asarray([803], dtype=np.uint64),
    )
    assert runtime.storage is not None
    s = runtime.storage
    s.node_expressed[0, :5] = True
    s.node_operator_id[0, :5] = np.uint16(OP_LINEAR)
    s.node_activation_phase[0, :4] = np.uint16(0)
    s.node_activation_phase[0, PREDICTION_NODE] = np.uint16(1)
    s.node_input_port[0, PRED_CONTEXT0_NODE] = np.int16(0)
    s.node_input_port[0, PRED_CONTEXT1_NODE] = np.int16(1)
    s.node_input_gate[0, :2] = np.float32(1.0)
    action_nodes = (ACTION1_NODE, ACTION0_NODE) if swap_action_slots else (ACTION0_NODE, ACTION1_NODE)
    s.node_bias[0, list(action_nodes)] = np.float32(1.0)
    s.node_output_port[0, action_nodes[0]] = np.int16(0)
    s.node_output_port[0, action_nodes[1]] = np.int16(1)
    s.node_output_gate[0, list(action_nodes)] = np.float32(0.0)
    s.node_prediction_port[0, PREDICTION_NODE] = np.int16(RESOURCE0_FACT)
    s.node_prediction_gate[0, PREDICTION_NODE] = np.float32(1.0)
    s.edge_expressed[0, :4] = True
    s.edge_source[0, :4] = np.asarray(
        [PRED_CONTEXT0_NODE, PRED_CONTEXT1_NODE, action_nodes[0], action_nodes[1]], dtype=np.int32
    )
    s.edge_target[0, :4] = np.int32(PREDICTION_NODE)
    s.edge_forward_gate[0, :4] = np.float32(0.0)
    s.edge_bandwidth[0, :4] = np.float32(8.0)
    s.edge_delay[0, :4] = np.uint16(0)
    s.edge_phase_mask[0, :4] = np.uint8(ACTIVATION_PHASE_MASK)
    s.validate_internal()
    return runtime


def _configure_interpretation_scaffold(runtime: SubjectVMRuntime, *, seed: int, fact_cut: bool = False, modulation_cut: bool = False, context_cut: bool = False) -> None:
    p = Parameters(); p.validate()
    assert runtime.storage is not None
    s = runtime.storage
    s.node_expressed[0, INTERP_CONTEXT_NODE:INTERP_READOUT_NODE + 1] = True
    s.node_operator_id[0, INTERP_CONTEXT_NODE:INTERP_READOUT_NODE + 1] = np.uint16(OP_LINEAR)
    s.node_activation_phase[0, INTERP_CONTEXT_NODE] = np.uint16(0)
    s.node_activation_phase[0, INTERP_FACT_NODE] = np.uint16(0)
    s.node_activation_phase[0, INTERP_READOUT_NODE] = np.uint16(1)
    s.node_input_port[0, INTERP_CONTEXT_NODE] = np.int16(1)
    s.node_input_gate[0, INTERP_CONTEXT_NODE] = np.float32(1.0)
    s.node_feedback_port[0, INTERP_FACT_NODE] = np.int16(SUBJECT_VM_FEEDBACK_ACTION_WIDTH + RESOURCE0_FACT)
    s.node_feedback_gate[0, INTERP_FACT_NODE] = np.float32(0.0 if fact_cut else 1.0)
    s.node_modulation_gate[0, INTERP_READOUT_NODE] = np.float32(0.0 if modulation_cut else _interpretation_sign(seed))
    s.edge_expressed[0, INTERP_CONTEXT_EDGE] = True
    s.edge_source[0, INTERP_CONTEXT_EDGE] = np.int32(INTERP_CONTEXT_NODE)
    s.edge_target[0, INTERP_CONTEXT_EDGE] = np.int32(INTERP_READOUT_NODE)
    s.edge_forward_gate[0, INTERP_CONTEXT_EDGE] = np.float32(0.0 if context_cut else p.interpretation_context_gate)
    s.edge_bandwidth[0, INTERP_CONTEXT_EDGE] = np.float32(8.0)
    s.edge_phase_mask[0, INTERP_CONTEXT_EDGE] = np.uint8(ACTIVATION_PHASE_MASK)
    s.edge_expressed[0, INTERP_FACT_EDGE] = True
    s.edge_source[0, INTERP_FACT_EDGE] = np.int32(INTERP_FACT_NODE)
    s.edge_target[0, INTERP_FACT_EDGE] = np.int32(INTERP_READOUT_NODE)
    s.edge_forward_gate[0, INTERP_FACT_EDGE] = np.float32(p.interpretation_fact_gate)
    s.edge_bandwidth[0, INTERP_FACT_EDGE] = np.float32(8.0)
    s.edge_phase_mask[0, INTERP_FACT_EDGE] = np.uint8(ACTIVATION_PHASE_MASK)
    s.validate_internal()


def _event(runtime: SubjectVMRuntime, *, y: float, action: int, tick: int, event_id: int) -> SubjectVMObjectiveEventBatch:
    assert runtime.storage is not None
    resource = np.zeros((1, 4), dtype=np.float32)
    resource[0, 0] = np.float32(y)
    return SubjectVMObjectiveEventBatch(
        tick=int(tick),
        rows=np.asarray([0], dtype=np.int32),
        event_ids=np.asarray([event_id], dtype=np.uint64),
        entity_ids=runtime.storage.owner_entity_id[[0]].copy(),
        subject_ids=runtime.storage.owner_subject_id[[0]].copy(),
        action_ids=np.asarray([action], dtype=np.int16),
        target_subject_ids=np.asarray([0], dtype=np.uint64),
        success=np.asarray([True]),
        failure_reason=np.asarray([0], dtype=np.uint8),
        sampled_probability=np.asarray([0.5], dtype=np.float32),
        objective_delta=np.zeros((1, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32),
        resolution_resource_delta=resource,
        resolution_internal_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_energy_cost=np.zeros(1, dtype=np.float32),
    )


def _inputs(context: tuple[float, float] | list[float]) -> np.ndarray:
    values = np.zeros((1, 16), dtype=np.float32)
    values[0, :2] = np.asarray(context, dtype=np.float32)
    return values


def _activate(runtime: SubjectVMRuntime, context: tuple[float, float] | list[float], *, tick: int) -> np.ndarray:
    return runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=_inputs(context),
        tick=int(tick),
        output_width=SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    ).action_potentials.copy()


def _train(*, seed: int, heldout_fold: int, swap_action_slots: bool = False) -> SubjectVMRuntime:
    p = Parameters(); p.validate()
    rng = np.random.default_rng(seed)
    runtime = _runtime(swap_action_slots=swap_action_slots)
    training = [
        (context, action)
        for index, context in enumerate(CONTEXTS)
        if index != heldout_fold
        for action in ACTIONS
    ]
    tick = 0
    event_id = 1
    for _ in range(p.training_epochs):
        for index in rng.permutation(len(training)).tolist():
            context, action = training[index]
            _activate(runtime, context, tick=tick)
            runtime.commit_prediction(
                np.asarray([0], dtype=np.int32),
                tick=tick,
                sampled_actions=np.asarray([action], dtype=np.int16),
            )
            runtime.commit_objective_events(
                _event(
                    runtime,
                    y=_relation(context, action),
                    action=action,
                    tick=tick + 1,
                    event_id=event_id,
                )
            )
            tick += 2
            event_id += 1
    return runtime


def _semantic_weights(runtime: SubjectVMRuntime) -> list[float]:
    assert runtime.storage is not None
    s = runtime.storage
    values = [
        float(s.edge_learned_forward_gate_delta[0, 0]),
        float(s.edge_learned_forward_gate_delta[0, 1]),
    ]
    by_action: dict[int, float] = {}
    for edge in (2, 3):
        source = int(s.edge_source[0, edge])
        action = int(s.node_output_port[0, source])
        by_action[action] = float(s.edge_learned_forward_gate_delta[0, edge])
    values.extend([by_action[0], by_action[1]])
    return values


def _serialize_array(array: np.ndarray) -> dict[str, Any]:
    value = np.asarray(array)
    return {"dtype": str(value.dtype), "shape": list(value.shape), "values": value.tolist()}


def _raw_live_snapshot(runtime: SubjectVMRuntime) -> dict[str, Any]:
    assert runtime.storage is not None and runtime.prediction_owner is not None
    return {
        "storage": {
            name: _serialize_array(array)
            for name, array in runtime.storage.snapshot_state()["arrays"].items()
        },
        "prediction_owner": {
            name: _serialize_array(array)
            for name, array in runtime.prediction_owner.snapshot_state()["arrays"].items()
        },
    }


def _copy_candidates(batch: SubjectVMPredictionCandidateProjectionBatch) -> SubjectVMPredictionCandidateProjectionBatch:
    return SubjectVMPredictionCandidateProjectionBatch(
        tick=int(batch.tick), rows=batch.rows.copy(), action_ids=batch.action_ids.copy(),
        feasible=batch.feasible.copy(), active_path_count=batch.active_path_count.copy(), values=batch.values.copy(),
    )


def _interpret(runtime: SubjectVMRuntime, candidates: SubjectVMPredictionCandidateProjectionBatch, *, context: tuple[float, float] | list[float], tick: int):
    return runtime.interpret_prediction_candidates(
        np.asarray([0], dtype=np.int32),
        input_values=_inputs(context),
        tick=int(tick),
        candidates=candidates,
    )


def _probe(runtime: SubjectVMRuntime, *, seed: int, context: tuple[float, float], tick: int) -> dict[str, Any]:
    action_potentials = _activate(runtime, context, tick=tick)
    mask = np.zeros((1, SUBJECT_VM_FEEDBACK_ACTION_WIDTH), dtype=bool); mask[0, :2] = True
    candidates = runtime.project_prediction_candidates(np.asarray([0], dtype=np.int32), tick=tick, action_mask=mask)
    # Interpretation scaffold appears only after the ordinary context activation,
    # so no realized training feedback is routed through the new candidate path.
    _configure_interpretation_scaffold(runtime, seed=seed)
    before = _raw_live_snapshot(runtime)
    intact = _interpret(runtime, candidates, context=context, tick=tick)

    mask0 = np.zeros_like(mask); mask0[0, 0] = True
    mask1 = np.zeros_like(mask); mask1[0, 1] = True
    only0_candidates = runtime.project_prediction_candidates(np.asarray([0], dtype=np.int32), tick=tick, action_mask=mask0)
    only1_candidates = runtime.project_prediction_candidates(np.asarray([0], dtype=np.int32), tick=tick, action_mask=mask1)
    only0 = _interpret(runtime, only0_candidates, context=context, tick=tick)
    only1 = _interpret(runtime, only1_candidates, context=context, tick=tick)

    swapped_candidates = _copy_candidates(candidates)
    swapped_candidates.values[:, [0, 1], :] = swapped_candidates.values[:, [1, 0], :]
    swapped = _interpret(runtime, swapped_candidates, context=context, tick=tick)

    flipped_context = (float(context[0]), -float(context[1]))
    context_counterfactual = _interpret(runtime, candidates, context=flipped_context, tick=tick)

    fact_cut_runtime = runtime.clone(); assert fact_cut_runtime.storage is not None
    fact_cut_runtime.storage.node_feedback_gate[0, INTERP_FACT_NODE] = np.float32(0.0)
    fact_cut = _interpret(fact_cut_runtime, candidates, context=context, tick=tick)

    modulation_cut_runtime = runtime.clone(); assert modulation_cut_runtime.storage is not None
    modulation_cut_runtime.storage.node_modulation_gate[0, INTERP_READOUT_NODE] = np.float32(0.0)
    modulation_cut = _interpret(modulation_cut_runtime, candidates, context=context, tick=tick)

    context_cut_runtime = runtime.clone(); assert context_cut_runtime.storage is not None
    context_cut_runtime.storage.edge_forward_gate[0, INTERP_CONTEXT_EDGE] = np.float32(0.0)
    context_cut_runtime.storage.edge_learned_forward_gate_delta[0, INTERP_CONTEXT_EDGE] = np.float32(0.0)
    context_cut = _interpret(context_cut_runtime, candidates, context=context, tick=tick)

    after = _raw_live_snapshot(runtime)
    return {
        "context": list(context),
        "flipped_context": list(flipped_context),
        "graph_sign": _interpretation_sign(seed),
        "action_potentials": [float(x) for x in action_potentials[0]],
        "candidate_values": [[float(x) for x in candidates.values[0, action]] for action in range(SUBJECT_VM_FEEDBACK_ACTION_WIDTH)],
        "candidate_feasible": [bool(x) for x in candidates.feasible[0]],
        "candidate_path_count": [int(x) for x in candidates.active_path_count[0]],
        "interpretation": [float(x) for x in intact.values[0]],
        "interpretation_routed": [bool(x) for x in intact.feedback_routed[0]],
        "a0_only": [float(x) for x in only0.values[0]],
        "a1_only": [float(x) for x in only1.values[0]],
        "swapped_fact_interpretation": [float(x) for x in swapped.values[0]],
        "context_counterfactual": [float(x) for x in context_counterfactual.values[0]],
        "fact_cut": [float(x) for x in fact_cut.values[0]],
        "fact_cut_routed": [bool(x) for x in fact_cut.feedback_routed[0]],
        "modulation_cut": [float(x) for x in modulation_cut.values[0]],
        "context_cut": [float(x) for x in context_cut.values[0]],
        "live_before": before,
        "live_after": after,
    }


def _gates_from_record(record: dict[str, Any], parameters: Parameters) -> dict[str, bool]:
    context = record["heldout_context"]
    expected_candidates = [_relation(context, action) for action in ACTIONS]
    actual_candidates = [float(record["probe"]["candidate_values"][a][RESOURCE0_FACT]) for a in ACTIONS]
    expected_interpretation = [
        _expected_interpretation(seed=int(record["seed"]), context=context, fact=actual_candidates[a])
        for a in ACTIONS
    ]
    actual_interpretation = [float(record["probe"]["interpretation"][a]) for a in ACTIONS]
    flipped = [float(record["probe"]["context_counterfactual"][a]) for a in ACTIONS]
    only0 = [float(x) for x in record["probe"]["a0_only"]]
    only1 = [float(x) for x in record["probe"]["a1_only"]]
    swapped = [float(x) for x in record["probe"]["swapped_fact_interpretation"]]
    permuted = [float(x) for x in record["permuted_probe"]["interpretation"]]
    fact_cut = [float(x) for x in record["probe"]["fact_cut"]]
    modulation_cut = [float(x) for x in record["probe"]["modulation_cut"]]
    context_cut = [float(x) for x in record["probe"]["context_cut"]]
    weights = [float(x) for x in record["intact_semantic_weights"]]
    gates = {
        "trained_prediction_weights": max(abs(weights[i] - EXPECTED_WEIGHTS[i]) for i in range(4)) <= parameters.trained_weight_abs_error_max,
        "heldout_candidate_accuracy": max(abs(actual_candidates[i] - expected_candidates[i]) for i in range(2)) <= parameters.candidate_max_abs_error,
        "interpretation_accuracy": max(abs(actual_interpretation[i] - expected_interpretation[i]) for i in range(2)) <= parameters.interpretation_max_abs_error,
        "context_counterfactual_effect": min(abs(flipped[i] - actual_interpretation[i]) for i in range(2)) >= parameters.context_counterfactual_effect_min,
        "fact_identity_not_action_label": max(abs(swapped[0] - actual_interpretation[1]), abs(swapped[1] - actual_interpretation[0])) <= parameters.permutation_abs_diff_max,
        "candidate_set_independence": abs(only0[0] - actual_interpretation[0]) <= parameters.permutation_abs_diff_max and abs(only1[1] - actual_interpretation[1]) <= parameters.permutation_abs_diff_max and all(x == 0.0 for x in only0[1:]) and only1[0] == 0.0 and all(x == 0.0 for x in only1[2:]),
        "physical_action_slot_invariance": max(abs(actual_interpretation[i] - permuted[i]) for i in range(2)) <= parameters.permutation_abs_diff_max,
        "fact_route_cut": max(abs(x) for x in fact_cut) <= parameters.cut_abs_max and not any(bool(x) for x in record["probe"]["fact_cut_routed"]),
        "modulation_gate_cut": max(abs(x) for x in modulation_cut) <= parameters.cut_abs_max,
        "context_cut_matches_fact_only": max(abs(context_cut[i] - _interpretation_sign(int(record["seed"])) * actual_candidates[i]) for i in range(2)) <= parameters.interpretation_max_abs_error,
        "live_state_exact": record["probe"]["live_before"] == record["probe"]["live_after"] and record["permuted_probe"]["live_before"] == record["permuted_probe"]["live_after"],
        "action_isolated": all(float(x) == 0.0 for x in record["probe"]["action_potentials"]) and all(float(x) == 0.0 for x in record["permuted_probe"]["action_potentials"]),
        "heldout_zero_direct_samples": int(record["heldout_direct_outcome_samples"]) == 0,
    }
    return {name: bool(value) for name, value in gates.items()}


def run_record(*, seed: int, target: dict[str, Any]) -> dict[str, Any]:
    p = Parameters(**target["parameters"]); p.validate()
    if int(seed) not in DEVELOPMENT_SEEDS:
        raise ValueError("PRED-CI0 seed is not frozen")
    heldout_fold = DEVELOPMENT_SEEDS.index(int(seed)) % len(CONTEXTS)
    context = CONTEXTS[heldout_fold]
    intact = _train(seed=seed, heldout_fold=heldout_fold, swap_action_slots=False)
    permuted = _train(seed=seed, heldout_fold=heldout_fold, swap_action_slots=True)
    intact_weights = _semantic_weights(intact)
    permuted_weights = _semantic_weights(permuted)
    probe = _probe(intact, seed=seed, context=context, tick=300000 + seed)
    permuted_probe = _probe(permuted, seed=seed, context=context, tick=310000 + seed)
    record = {
        "schema": RECORD_SCHEMA,
        "target_sha256": target["canonical_sha256"],
        "seed": int(seed),
        "heldout_fold": int(heldout_fold),
        "heldout_context": list(context),
        "heldout_direct_outcome_samples": 0,
        "intact_semantic_weights": intact_weights,
        "permuted_semantic_weights": permuted_weights,
        "probe": probe,
        "permuted_probe": permuted_probe,
    }
    record["gates"] = _gates_from_record(record, p)
    record["supported"] = all(record["gates"].values())
    record["record_sha256"] = _record_sha(record)
    return record


def assemble(*, target: Path, input_root: Path, output: Path) -> dict[str, Any]:
    target_doc = json.loads(target.read_text(encoding="utf-8"))
    p = Parameters(**target_doc["parameters"]); p.validate()
    records: list[dict[str, Any]] = []
    for seed in target_doc["development_seeds"]:
        record = json.loads((input_root / f"seed_{seed}.json").read_text(encoding="utf-8"))
        digest = record.pop("record_sha256")
        if _record_sha(record) != digest:
            raise ValueError(f"PRED-CI0 record SHA mismatch for seed {seed}")
        record["record_sha256"] = digest
        if record["target_sha256"] != target_doc["canonical_sha256"] or int(record["seed"]) != int(seed):
            raise ValueError("PRED-CI0 record identity mismatch")
        recomputed = _gates_from_record(record, p)
        if recomputed != record["gates"] or bool(record["supported"]) != all(recomputed.values()):
            raise ValueError("PRED-CI0 record gate recomputation mismatch")
        records.append(record)
    report = {
        "schema": REPORT_SCHEMA,
        "target_sha256": target_doc["canonical_sha256"],
        "record_count": len(records),
        "supported_seeds": sum(bool(x["supported"]) for x in records),
        "all_supported": all(bool(x["supported"]) for x in records),
        "max_prediction_weight_abs_error": max(max(abs(float(x["intact_semantic_weights"][i]) - EXPECTED_WEIGHTS[i]) for i in range(4)) for x in records),
        "max_candidate_abs_error": max(max(abs(float(x["probe"]["candidate_values"][a][RESOURCE0_FACT]) - _relation(x["heldout_context"], a)) for a in ACTIONS) for x in records),
        "max_interpretation_abs_error": max(max(abs(float(x["probe"]["interpretation"][a]) - _expected_interpretation(seed=int(x["seed"]), context=x["heldout_context"], fact=float(x["probe"]["candidate_values"][a][RESOURCE0_FACT]))) for a in ACTIONS) for x in records),
        "records": [
            {"seed": x["seed"], "record_sha256": x["record_sha256"], "supported": x["supported"]}
            for x in records
        ],
    }
    report["report_sha256"] = _record_sha(report)
    _write_json(output, report)
    return report


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    write = sub.add_parser("write-target")
    write.add_argument("--project", default=".")
    write.add_argument("--output", required=True)
    verify = sub.add_parser("verify-target")
    verify.add_argument("--project", default=".")
    verify.add_argument("--target", required=True)
    args = parser.parse_args()
    if args.command == "write-target":
        result = write_target(project=Path(args.project).resolve(), output=Path(args.output).resolve())
    else:
        result = verify_target(project=Path(args.project).resolve(), target=Path(args.target).resolve())
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
