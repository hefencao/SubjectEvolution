from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any
import hashlib
import json

import numpy as np

from se.policy import Action
from se.subject_vm import (
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_EMISSION_GRAPH_TOKEN_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMRecallRequestEmissionConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
    SubjectVMThoughtEventRecallRequest,
    SubjectVMTraceConfig,
    validate_subject_vm_config,
)
from se.subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG
from se.subject_vm.thought_event import SubjectVMThoughtEventAppendBatch
from se.subject_vm.process_supervision import (
    PROCESS_ASPECT_PREDICTION,
    PROCESS_ASPECT_REQUEST,
    PROCESS_ASPECT_TERMINAL,
    PROCESS_ASPECT_THOUGHT,
    PROCESS_ASSESSOR_MANUAL_TASK,
    PROCESS_ASSESSOR_OBJECTIVE,
    SubjectVMProcessAssessmentBatch,
    SubjectVMProcessEligibilitySnapshotBatch,
    apply_direct_process_supervision,
    capture_process_eligibility_delta,
)
from se.experiments.subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "PRED-GOAL-PC1"
TARGET_SCHEMA = "se-subject-vm-pred-goal-pc1-target-v1"
RECORD_SCHEMA = "se-subject-vm-pred-goal-pc1-record-v1"
REPORT_SCHEMA = "se-subject-vm-pred-goal-pc1-development-report-v1"
DIAGNOSTIC_SEEDS = tuple(range(74291, 74301))
DEVELOPMENT_SEEDS = tuple(range(74301, 74309))
RECODINGS = ("basis-a", "basis-b")
ARMS = ("process-credit", "terminal-only", "shuffled-process", "process-cut")
MODES = ("deferred", "reactive")

# Node/edge identities are study-local observer names, not semantic runtime owners.
CUE = 0
CUE_INV = 1
GOAL_CANDIDATE = 2
QUERY_MARKER = 3
REQUEST_CONTEXT = 4
REQUEST = 5
RECALLED_GOAL = 6
CURRENT_FACT = 7
PREDICTION = 8

E_GOAL_A = 0
E_GOAL_B = 1
E_REQUEST_BASE = 2
E_REQUEST_CONTEXT = 3
E_PREDICTION_RECALL = 4
E_PREDICTION_CURRENT = 5


@dataclass(frozen=True)
class Parameters:
    training_episodes: int = 48
    step_scale: float = 0.25
    request_threshold: float = 0.5
    deferred_mae_ceiling: float = 0.05
    reactive_mae_ceiling: float = 0.05
    deferred_cut_mae_floor: float = 0.9
    goal_reentry_gain_floor: float = 0.8
    goal_route_margin_floor: float = 0.5
    request_route_delta_floor: float = 0.5
    control_deferred_mae_floor: float = 0.20
    terminal_request_advantage_floor: float = 0.5
    equality_tolerance: float = 1e-7

    def validate(self) -> None:
        if self != Parameters():
            raise ValueError("PRED-GOAL-PC1 frozen parameter contract changed")


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=3, edge_capacity=3, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _cfg(p: Parameters) -> SubjectVMConfig:
    p.validate()
    cfg = SubjectVMConfig(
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
            token_width=4,
            token_clip=8.0,
            capacity_per_subject=16,
            retention_ticks=8,
        ),
        thought_event=SubjectVMThoughtEventConfig(
            schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
            enabled=True,
            capacity_per_subject=8,
            max_parent_count=2,
            retention_ticks=8,
            recall=SubjectVMThoughtEventRecallConfig(
                schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
                enabled=True,
                content_mode="identity",
                min_age_ticks=1,
                max_ingress_paths=2,
                query_similarity_threshold=0.8,
                request_emission=SubjectVMRecallRequestEmissionConfig(
                    schema=SUBJECT_VM_RECALL_REQUEST_EMISSION_GRAPH_TOKEN_SCHEMA,
                    enabled=True,
                    request_token_port=3,
                    request_threshold=p.request_threshold,
                    query_token_ports=(0,),
                ),
            ),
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
            max_ingress_paths=1,
        ),
        feedback_plasticity=SubjectVMFeedbackPlasticityConfig(
            schema=SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
            enabled=True,
            modulation_clip=4.0,
            step_scale=0.25,
            node_bias_delta_clip=0.5,
            edge_forward_gate_delta_clip=0.5,
            node_bias_bound=4.0,
            edge_forward_gate_bound=2.0,
            max_l1_delta_per_tick=2.0,
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _runtime(p: Parameters) -> SubjectVMRuntime:
    rt = SubjectVMRuntime.initialize(
        _cfg(p),
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([1001], dtype=np.uint64),
        subject_ids=np.asarray([2001], dtype=np.uint64),
    )
    s = rt.storage
    if s is None:
        raise RuntimeError("PRED-GOAL-PC1 storage missing")
    s.node_expressed[0, :9] = True
    s.node_operator_id[0, :9] = OP_LINEAR
    s.node_activation_period[0, :9] = 1
    for node in (CUE, CUE_INV, QUERY_MARKER, REQUEST_CONTEXT, RECALLED_GOAL, CURRENT_FACT):
        s.node_activation_phase[0, node] = 0
    for node in (GOAL_CANDIDATE, REQUEST, PREDICTION):
        s.node_activation_phase[0, node] = 1

    # Symmetric signed basis: reciprocal recoding selects which route is useful; neither route
    # is declared to mean Goal+/Goal-. This avoids requiring a reward-modulated local edge to
    # cross its zero-transmission eligibility dead zone.
    s.node_input_port[0, CUE] = 0
    s.node_input_gate[0, CUE] = 1.0
    s.node_input_port[0, CUE_INV] = 0
    s.node_input_gate[0, CUE_INV] = -1.0
    s.node_input_port[0, QUERY_MARKER] = 2
    s.node_input_gate[0, QUERY_MARKER] = 1.0
    s.node_input_port[0, REQUEST_CONTEXT] = 3
    s.node_input_gate[0, REQUEST_CONTEXT] = 1.0
    s.node_input_port[0, CURRENT_FACT] = 1
    s.node_input_gate[0, CURRENT_FACT] = 1.0
    s.node_recall_port[0, RECALLED_GOAL] = 1
    s.node_recall_gate[0, RECALLED_GOAL] = 1.0

    s.node_trace_port[0, QUERY_MARKER] = 0
    s.node_trace_gate[0, QUERY_MARKER] = 1.0
    s.node_trace_port[0, GOAL_CANDIDATE] = 1
    s.node_trace_gate[0, GOAL_CANDIDATE] = 1.0
    s.node_trace_port[0, REQUEST] = 3
    s.node_trace_gate[0, REQUEST] = 1.0
    s.node_output_port[0, PREDICTION] = int(Action.REST)
    s.node_output_gate[0, PREDICTION] = 1.0

    def edge(index: int, source: int, target: int, gate: float, *, plastic: bool) -> None:
        s.edge_expressed[0, index] = True
        s.edge_source[0, index] = source
        s.edge_target[0, index] = target
        s.edge_forward_gate[0, index] = gate
        s.edge_bandwidth[0, index] = 8.0
        s.edge_phase_mask[0, index] = ACTIVATION_PHASE_MASK
        if plastic:
            s.plasticity_flags[0, index] = LOCAL_ELIGIBILITY_FLAG
            s.edge_eligibility_gate[0, index] = 1.0

    edge(E_GOAL_A, CUE, GOAL_CANDIDATE, 0.10, plastic=True)
    edge(E_GOAL_B, CUE_INV, GOAL_CANDIDATE, 0.10, plastic=True)
    edge(E_REQUEST_BASE, QUERY_MARKER, REQUEST, 0.60, plastic=False)
    edge(E_REQUEST_CONTEXT, REQUEST_CONTEXT, REQUEST, 0.05, plastic=True)
    edge(E_PREDICTION_RECALL, RECALLED_GOAL, PREDICTION, 0.70, plastic=True)
    edge(E_PREDICTION_CURRENT, CURRENT_FACT, PREDICTION, 1.0, plastic=False)
    s.validate_internal()
    return rt


def _clear_eligibility(rt: SubjectVMRuntime) -> None:
    s = rt.storage
    if s is None:
        raise RuntimeError("storage missing")
    s.node_eligibility_value[:] = 0.0
    s.node_eligibility_fast_value[:] = 0.0
    s.node_eligibility_age[:] = 0
    s.eligibility_value[:] = 0.0
    s.eligibility_fast_value[:] = 0.0
    s.eligibility_age[:] = 0
    s.eligibility_last_tick[:] = -1


def _before(rt: SubjectVMRuntime) -> tuple[np.ndarray, np.ndarray]:
    s = rt.storage
    if s is None:
        raise RuntimeError("storage missing")
    return s.node_eligibility_value[[0]].copy(), s.eligibility_value[[0]].copy()


def _snapshot(
    rt: SubjectVMRuntime,
    before_node: np.ndarray,
    before_edge: np.ndarray,
    *,
    event_id: int,
    ordinal: int,
    tick: int,
) -> SubjectVMProcessEligibilitySnapshotBatch:
    s = rt.storage
    if s is None:
        raise RuntimeError("storage missing")
    return capture_process_eligibility_delta(
        s,
        rows=np.asarray([0], dtype=np.int32),
        target_event_ids=np.asarray([event_id], dtype=np.uint64),
        cognition_ordinals=np.asarray([ordinal], dtype=np.uint8),
        before_node_values=before_node,
        before_edge_values=before_edge,
        tick=tick,
    )


def _assessment(
    snapshot: SubjectVMProcessEligibilitySnapshotBatch,
    *,
    aspect: int,
    score: float,
    tick: int,
    source: int = PROCESS_ASSESSOR_MANUAL_TASK,
) -> SubjectVMProcessAssessmentBatch:
    return SubjectVMProcessAssessmentBatch(
        tick=tick,
        rows=snapshot.rows.copy(),
        target_event_ids=snapshot.target_event_ids.copy(),
        cognition_ordinals=snapshot.cognition_ordinals.copy(),
        aspect_kinds=np.asarray([aspect], dtype=np.uint8),
        assessor_source_kinds=np.asarray([source], dtype=np.uint8),
        assessor_subject_ids=np.asarray([0], dtype=np.uint64),
        score_values=np.asarray([[float(np.clip(score, -1.0, 1.0)), 0.0]], dtype=np.float32),
        score_mask=np.asarray([[True, False]], dtype=bool),
        evidence=np.asarray([1.0], dtype=np.float32),
        provenance_event_ids=np.asarray([0], dtype=np.uint64),
        delay_ticks=np.asarray([2], dtype=np.uint32),
    )


def _append_event(rt: SubjectVMRuntime, *, tick: int, event_id: int, token: np.ndarray, ordinal: int = 1) -> None:
    s = rt.storage
    arena = rt.thought_event_arena
    if s is None or arena is None:
        raise RuntimeError("ThoughtEvent arena missing")
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=tick,
            rows=np.asarray([0], dtype=np.int32),
            event_ids=np.asarray([event_id], dtype=np.uint64),
            entity_ids=s.owner_entity_id[[0]].copy(),
            subject_ids=s.owner_subject_id[[0]].copy(),
            emitted=np.asarray([True]),
            tokens=np.asarray([token], dtype=np.float32),
            parent_count=np.asarray([0], dtype=np.uint8),
            parent_event_ids=np.zeros((1, arena.max_parent_count), dtype=np.uint64),
            parent_weights=np.zeros((1, arena.max_parent_count), dtype=np.float32),
            cognition_ordinals=np.asarray([ordinal], dtype=np.uint8),
        ),
        owner_entity_ids=s.owner_entity_id,
        owner_subject_ids=s.owner_subject_id,
        accounting=rt.thought_event_accounting,
    )


def _force_request(request: SubjectVMThoughtEventRecallRequest) -> SubjectVMThoughtEventRecallRequest:
    normalized = request.normalized(row_count=1, token_width=4)
    return SubjectVMThoughtEventRecallRequest(
        query_schema=normalized.query_schema,
        request_source=f"{normalized.request_source}:counterfactual-forced",
        requested=np.asarray([True]),
        query_tokens=normalized.query_tokens.copy(),
        query_coordinate_mask=normalized.query_coordinate_mask.copy(),
    )


def _prediction_clone(
    rt: SubjectVMRuntime,
    request: SubjectVMThoughtEventRecallRequest | None,
    *,
    current_fact: float,
    tick: int,
) -> tuple[float, int]:
    clone = rt.clone()
    _clear_eligibility(clone)
    inputs = np.zeros((1, 16), dtype=np.float32)
    inputs[0, 1] = current_fact
    result = clone.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=inputs,
        tick=tick,
        output_width=len(Action),
        thought_event_recall_request=request,
        internal_microstep=True,
    )
    value = float(result.action_potentials[0, int(Action.REST)])
    selected = 0
    if clone.last_thought_event_recall_selection is not None:
        selected = int(clone.last_thought_event_recall_selection.event_ids[0])
    clone.discard_pending_activation_metadata()
    return value, selected


def _combined_terminal_snapshot(
    snapshots: tuple[SubjectVMProcessEligibilitySnapshotBatch, ...],
    *,
    event_id: int,
    tick: int,
) -> SubjectVMProcessEligibilitySnapshotBatch:
    return SubjectVMProcessEligibilitySnapshotBatch(
        tick=tick,
        rows=np.asarray([0], dtype=np.int32),
        target_event_ids=np.asarray([event_id], dtype=np.uint64),
        cognition_ordinals=np.asarray([4], dtype=np.uint8),
        node_values=np.sum([s.node_values for s in snapshots], axis=0, dtype=np.float32),
        edge_values=np.sum([s.edge_values for s in snapshots], axis=0, dtype=np.float32),
    )


def _episode_schedule(seed: int, episodes: int) -> list[tuple[str, float, float]]:
    rng = np.random.default_rng(seed)
    rows: list[tuple[str, float, float]] = []
    quarter = episodes // 4
    for _ in range(quarter):
        rows.extend([
            ("deferred", -1.0, 0.0),
            ("deferred", 1.0, 0.0),
            ("reactive", -1.0, float(rng.choice([-1.0, 1.0]))),
            ("reactive", 1.0, float(rng.choice([-1.0, 1.0]))),
        ])
    rng.shuffle(rows)
    return rows[:episodes]


def _run_episode(
    rt: SubjectVMRuntime,
    *,
    episode: int,
    recoding_sign: int,
    mode: str,
    cue: float,
    current_fact: float,
    arm: str,
    p: Parameters,
    apply_learning: bool,
) -> dict[str, Any]:
    if mode not in MODES or arm not in ARMS:
        raise ValueError("invalid PRED-GOAL-PC1 mode/arm")
    s = rt.storage
    if s is None:
        raise RuntimeError("storage missing")
    base = 20 + episode * 4
    observed_cue = float(recoding_sign) * cue

    # Step 1: early cue produces a latent Goal candidate. The task never labels this token as Goal.
    _clear_eligibility(rt)
    before_node, before_edge = _before(rt)
    inputs = np.zeros((1, 16), dtype=np.float32)
    inputs[0, 0] = observed_cue
    inputs[0, 2] = 1.0
    formation = rt.activate(rows=np.asarray([0], dtype=np.int32), input_values=inputs, tick=base, output_width=len(Action))
    pending = rt.take_pending_activation_metadata()
    if pending is None or pending.thought_tokens is None:
        raise RuntimeError("formation ThoughtEvent token missing")
    goal_event_id = 10_000_000 + episode * 10 + 1
    goal_snapshot = _snapshot(rt, before_node, before_edge, event_id=goal_event_id, ordinal=1, tick=base)
    _append_event(rt, tick=base, event_id=goal_event_id, token=pending.thought_tokens.tokens[0].copy(), ordinal=1)

    # A newer distractor has the opposite generic query marker, so query semantics must select
    # by latent content rather than by a supplied target event id.
    distractor_event_id = goal_event_id + 1
    _append_event(
        rt,
        tick=base + 1,
        event_id=distractor_event_id,
        token=np.asarray([-1.0, 0.25, 0.0, 0.0], dtype=np.float32),
        ordinal=1,
    )

    # Step 2: request decision. Deferred mode benefits from re-entry; reactive mode has a complete
    # current fact and is harmed by unnecessary old-goal re-entry.
    _clear_eligibility(rt)
    before_node, before_edge = _before(rt)
    inputs = np.zeros((1, 16), dtype=np.float32)
    inputs[0, 2] = 1.0
    inputs[0, 3] = 1.0 if mode == "deferred" else -1.0
    request_result = rt.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=inputs,
        tick=base + 2,
        output_width=len(Action),
    )
    request = request_result.emitted_recall_request
    if request is None:
        raise RuntimeError("request emission missing")
    rt.discard_pending_activation_metadata()
    request_event_id = goal_event_id + 3
    request_snapshot = _snapshot(rt, before_node, before_edge, event_id=request_event_id, ordinal=2, tick=base + 2)

    target = cue if mode == "deferred" else current_fact
    y_cut, _ = _prediction_clone(rt, None, current_fact=current_fact, tick=base + 2)
    y_forced, forced_selected = _prediction_clone(
        rt,
        _force_request(request),
        current_fact=current_fact,
        tick=base + 2,
    )

    # Step 3: actual prediction consumes the emitted request through existing Shared Recall.
    _clear_eligibility(rt)
    before_node, before_edge = _before(rt)
    inputs = np.zeros((1, 16), dtype=np.float32)
    inputs[0, 1] = current_fact
    prediction = rt.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=inputs,
        tick=base + 2,
        output_width=len(Action),
        thought_event_recall_request=request,
        internal_microstep=True,
    )
    y = float(prediction.action_potentials[0, int(Action.REST)])
    selected = 0
    if rt.last_thought_event_recall_selection is not None:
        selected = int(rt.last_thought_event_recall_selection.event_ids[0])
    prediction_event_id = goal_event_id + 4
    prediction_snapshot = _snapshot(rt, before_node, before_edge, event_id=prediction_event_id, ordinal=3, tick=base + 2)
    rt.discard_pending_activation_metadata()

    residual = float(np.clip(target - y, -1.0, 1.0))
    forced_residual = float(np.clip(target - y_forced, -1.0, 1.0))
    request_score = float(np.clip((target - y_cut) ** 2 - (target - y_forced) ** 2, -1.0, 1.0))
    goal_score = forced_residual if mode == "deferred" else 0.0
    prediction_score = residual

    if apply_learning:
        assessments = (
            (goal_snapshot, int(PROCESS_ASPECT_THOUGHT), goal_score),
            (request_snapshot, int(PROCESS_ASPECT_REQUEST), request_score),
            (prediction_snapshot, int(PROCESS_ASPECT_PREDICTION), prediction_score),
        )
        if arm == "process-credit":
            bound = assessments
        elif arm == "shuffled-process":
            # Exact same score multiset, deliberately rotated across cognition identities.
            scores = (request_score, prediction_score, goal_score)
            bound = tuple((snap, aspect, score) for (snap, aspect, _), score in zip(assessments, scores, strict=True))
        elif arm == "terminal-only":
            terminal = _combined_terminal_snapshot(
                (goal_snapshot, request_snapshot, prediction_snapshot),
                event_id=goal_event_id + 5,
                tick=base + 2,
            )
            ta = _assessment(
                terminal,
                aspect=int(PROCESS_ASPECT_TERMINAL),
                score=residual,
                tick=base + 2,
                source=int(PROCESS_ASSESSOR_OBJECTIVE),
            )
            apply_direct_process_supervision(s, snapshot=terminal, assessment=ta, step_scale=p.step_scale)
            bound = ()
        else:
            bound = ()
        if arm in ("process-credit", "shuffled-process"):
            for snap, aspect, score in bound:
                apply_direct_process_supervision(
                    s,
                    snapshot=snap,
                    assessment=_assessment(snap, aspect=aspect, score=score, tick=base + 2),
                    step_scale=p.step_scale,
                )

    return {
        "mode": mode,
        "cue": cue,
        "current_fact": current_fact,
        "target": target,
        "requested": bool(request.requested[0]),
        "selected_event_id": selected,
        "forced_selected_event_id": forced_selected,
        "goal_event_id": goal_event_id,
        "prediction": y,
        "cut_prediction": y_cut,
        "forced_prediction": y_forced,
        "scores": {
            "goal": goal_score,
            "request": request_score,
            "prediction": prediction_score,
        },
    }


def _evaluate(rt: SubjectVMRuntime, *, recoding_sign: int, p: Parameters) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    episode = 10_000
    for cue in (-1.0, 1.0):
        rows.append(
            _run_episode(
                rt,
                episode=episode,
                recoding_sign=recoding_sign,
                mode="deferred",
                cue=cue,
                current_fact=0.0,
                arm="process-cut",
                p=p,
                apply_learning=False,
            )
        )
        episode += 1
        for current in (-1.0, 1.0):
            rows.append(
                _run_episode(
                    rt,
                    episode=episode,
                    recoding_sign=recoding_sign,
                    mode="reactive",
                    cue=cue,
                    current_fact=current,
                    arm="process-cut",
                    p=p,
                    apply_learning=False,
                )
            )
            episode += 1
    deferred = [row for row in rows if row["mode"] == "deferred"]
    reactive = [row for row in rows if row["mode"] == "reactive"]
    s = rt.storage
    if s is None:
        raise RuntimeError("storage missing")
    learned = s.edge_learned_forward_gate_delta[0, [E_GOAL_A, E_GOAL_B, E_REQUEST_CONTEXT, E_PREDICTION_RECALL]].astype(np.float64)
    goal_margin = float(learned[0] - learned[1]) if recoding_sign == 1 else float(learned[1] - learned[0])
    return {
        "rows": rows,
        "deferred_request_rate": float(np.mean([row["requested"] for row in deferred])),
        "reactive_request_rate": float(np.mean([row["requested"] for row in reactive])),
        "deferred_mae": float(np.mean([abs(row["prediction"] - row["target"]) for row in deferred])),
        "reactive_mae": float(np.mean([abs(row["prediction"] - row["target"]) for row in reactive])),
        "deferred_cut_mae": float(np.mean([abs(row["cut_prediction"] - row["target"]) for row in deferred])),
        "deferred_forced_mae": float(np.mean([abs(row["forced_prediction"] - row["target"]) for row in deferred])),
        "deferred_goal_reentry_gain": float(np.mean([
            abs(row["cut_prediction"] - row["target"]) - abs(row["forced_prediction"] - row["target"])
            for row in deferred
        ])),
        "deferred_exact_goal_selection_rate": float(np.mean([
            row["selected_event_id"] == row["goal_event_id"] for row in deferred
        ])),
        "deferred_forced_exact_goal_selection_rate": float(np.mean([
            row["forced_selected_event_id"] == row["goal_event_id"] for row in deferred
        ])),
        "goal_route_margin": goal_margin,
        "request_context_learned_delta": float(learned[2]),
        "prediction_recall_learned_delta": float(learned[3]),
        "learned_edge_delta": learned.tolist(),
    }


def _train_arm(*, seed: int, recoding: str, arm: str, p: Parameters) -> dict[str, Any]:
    p.validate()
    if recoding not in RECODINGS or arm not in ARMS:
        raise ValueError("invalid PRED-GOAL-PC1 recoding/arm")
    recoding_sign = 1 if recoding == "basis-a" else -1
    rt = _runtime(p)
    score_log: list[dict[str, Any]] = []
    for episode, (mode, cue, current_fact) in enumerate(_episode_schedule(seed, p.training_episodes)):
        row = _run_episode(
            rt,
            episode=episode,
            recoding_sign=recoding_sign,
            mode=mode,
            cue=cue,
            current_fact=current_fact,
            arm=arm,
            p=p,
            apply_learning=True,
        )
        score_log.append({
            "episode": episode,
            "mode": mode,
            "scores": row["scores"],
            "requested": row["requested"],
            "prediction": row["prediction"],
            "target": row["target"],
        })
    evaluation = _evaluate(rt, recoding_sign=recoding_sign, p=p)
    return {"score_log": score_log, "evaluation": evaluation}


def assess_record(record: dict[str, Any], p: Parameters = Parameters()) -> dict[str, Any]:
    p.validate()
    gates: dict[str, bool] = {}
    for recoding in RECODINGS:
        by = record["recodings"][recoding]
        process = by["process-credit"]["evaluation"]
        terminal = by["terminal-only"]["evaluation"]
        shuffled = by["shuffled-process"]["evaluation"]
        cut = by["process-cut"]["evaluation"]
        prefix = recoding
        gates[f"{prefix}|process_deferred_request"] = process["deferred_request_rate"] == 1.0
        gates[f"{prefix}|process_reactive_stop"] = process["reactive_request_rate"] == 0.0
        gates[f"{prefix}|process_deferred_prediction"] = process["deferred_mae"] <= p.deferred_mae_ceiling
        gates[f"{prefix}|process_reactive_prediction"] = process["reactive_mae"] <= p.reactive_mae_ceiling
        gates[f"{prefix}|goal_memory_necessary"] = process["deferred_cut_mae"] >= p.deferred_cut_mae_floor
        gates[f"{prefix}|goal_reentry_useful"] = process["deferred_goal_reentry_gain"] >= p.goal_reentry_gain_floor
        gates[f"{prefix}|goal_selected_not_distractor"] = (
            process["deferred_exact_goal_selection_rate"] == 1.0
            and process["deferred_forced_exact_goal_selection_rate"] == 1.0
        )
        gates[f"{prefix}|goal_route_reciprocal"] = process["goal_route_margin"] >= p.goal_route_margin_floor
        gates[f"{prefix}|request_route_learned"] = process["request_context_learned_delta"] >= p.request_route_delta_floor
        gates[f"{prefix}|process_request_credit_advantage"] = (
            process["request_context_learned_delta"] - abs(terminal["request_context_learned_delta"])
            >= p.terminal_request_advantage_floor
        )
        gates[f"{prefix}|shuffled_not_equivalent"] = (
            shuffled["deferred_mae"] >= p.control_deferred_mae_floor
            and shuffled["reactive_request_rate"] > 0.0
        )
        gates[f"{prefix}|cut_not_equivalent"] = (
            cut["deferred_mae"] >= p.control_deferred_mae_floor
            and cut["reactive_request_rate"] > 0.0
        )
    a = record["recodings"]["basis-a"]["process-credit"]["evaluation"]["learned_edge_delta"]
    b = record["recodings"]["basis-b"]["process-credit"]["evaluation"]["learned_edge_delta"]
    gates["reciprocal_goal_route_swaps"] = bool(a[0] > a[1] and b[1] > b[0])
    supported = bool(all(gates.values()))
    return {"gates": gates, "supported": supported, "status": "SUPPORTED" if supported else "NOT_SUPPORTED"}


def run_record(*, seed: int, p: Parameters = Parameters(), target_sha256: str = "diagnostic-only") -> dict[str, Any]:
    p.validate()
    recodings = {rec: {arm: _train_arm(seed=seed, recoding=rec, arm=arm, p=p) for arm in ARMS} for rec in RECODINGS}
    record = {
        "schema": RECORD_SCHEMA,
        "stage": STAGE,
        "target_sha256": target_sha256,
        "seed": int(seed),
        "parameters": asdict(p),
        "recodings": recodings,
    }
    record["assessment"] = assess_record(record, p)
    record["record_sha256"] = _canonical_sha256({k: v for k, v in record.items() if k != "record_sha256"})
    return record


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


SOURCE_IDENTITY_PATHS = (
    "src/se/subject_vm/process_supervision.py",
    "src/se/subject_vm/runtime.py",
    "src/se/subject_vm/thought_event.py",
    "src/se/subject_vm/activation.py",
    "studies/d1z_subject_vm_goal_process_composition_pgpc1_v1/contract.py",
    "studies/d1z_subject_vm_goal_process_composition_pgpc1_v1/run_development.py",
    "studies/d1z_subject_vm_goal_process_composition_pgpc1_v1/independent_assessment.py",
    "studies/d1z_subject_vm_goal_process_composition_pgpc1_v1/LOCAL_RUN_COMMANDS.md",
    "studies/d1z_subject_vm_goal_process_composition_pgpc1_v1/owner_audit.json",
    "tests/test_subject_vm_pred_goal_pc1_process_composition.py",
    "docs/results/PRED_GOAL_PC1_COMPOSITION_DIAGNOSTIC.md",
    "docs/迭代/v0.199_PRED_GOAL_PC1_Goal重入与过程信用组合.md",
)


def target_payload() -> dict[str, Any]:
    p = Parameters(); p.validate()
    return {
        "schema": TARGET_SCHEMA,
        "stage": STAGE,
        "evidence_class": "DEVELOPMENT",
        "development_seeds": list(DEVELOPMENT_SEEDS),
        "diagnostic_seeds_excluded": list(DIAGNOSTIC_SEEDS),
        "parameters": asdict(p),
        "recodings": list(RECODINGS),
        "arms": list(ARMS),
        "protocol": {
            "task": "early cue disappears; deferred target requires prior cue re-entry, reactive target is fully given by current fact and is harmed by unnecessary re-entry",
            "goal_candidate": "ordinary graph-produced latent ThoughtEvent; no Goal label/port is supplied to Subject Graph",
            "request": "generic latent marker query through existing QE0/LRQ0 ABI; no correct event id/query answer is supplied",
            "prediction": "existing Subject Graph consumes recalled token plus current fact and emits one bounded scalar Action potential as study readout",
            "teacher": "deterministic task-specific training middleware scores Goal formation, request marginal utility and prediction residual; scores never enter Subject Graph forward inputs",
            "terminal_only": "same final task residual is applied once to the aggregate three-step eligibility carrier without cognition identity",
            "shuffled_process": "same per-episode score multiset is rotated onto the wrong cognition identities",
            "process_cut": "identical task/assessment computation but no direct process-supervision write",
            "reciprocal_basis": "two symmetric signed cue basis routes are both available; recoding changes which route is useful without requiring one local learned gate to cross the zero-transmission eligibility dead zone",
        },
        "stop_conditions": [
            "Stop if Goal usefulness can be obtained from current reactive input without recalling the early cue.",
            "Stop if the scorer supplies Goal identity, correct ThoughtEvent id/query, correct prediction or semantic goal/satisfied labels to the Subject Graph.",
            "Stop if reciprocal qualification requires a learned edge to cross its zero-transmission eligibility dead zone rather than selecting between symmetric available routes.",
            "Stop if a GoalNetwork, second memory, TeacherNetwork, Q/planner/value owner, Desire mechanism or topology change is required.",
            "Do not rescue a failed fresh panel by changing thresholds, training episodes, seed panel, scorer or control definitions.",
        ],
        "support_conditions": [
            "In both reciprocal recodings, process-credit learns request on all deferred probes and no-request on all reactive probes.",
            "Deferred prediction MAE <=0.05 and reactive prediction MAE <=0.05 under process-credit.",
            "Cutting Goal recall raises deferred MAE to >=0.9; forced Goal re-entry reduces deferred error by >=0.8 and selects the exact early Goal-candidate event rather than the newer distractor.",
            "The useful Goal-forming basis route swaps under reciprocal recoding with learned margin >=0.5; request-context learned delta >=0.5.",
            "Correct identity-bound process credit learns the request-context route by at least 0.5 more than the magnitude learned by terminal-only aggregate credit; terminal-only remains a benchmark rather than a mandatory behavioral failure gate.",
            "Shuffled-process and process-cut remain hard non-equivalence controls under frozen gates.",
            "All 8 fresh development seeds and an independent raw-only assessor pass every frozen gate.",
        ],
        "claim_boundary": "bounded Goal-like latent persistence/re-entry plus request/prediction process-credit composition in a deterministic deferred-cue task; not autonomous Goal semantics, learned assessor correctness, social/self teacher authority, natural open-ended solving, Desire, Q/planner/value or topology",
        "formal_evidence": False,
    }


def write_target(*, project: Path, output: Path) -> dict[str, Any]:
    payload = target_payload()
    payload["source_identity"] = [{"path": path, "sha256": _sha(project / path)} for path in SOURCE_IDENTITY_PATHS]
    payload["canonical_sha256"] = _canonical_sha256(payload)
    _write_json(output, payload)
    return {"status": "WRITTEN", "target_sha256": payload["canonical_sha256"], "source_count": len(SOURCE_IDENTITY_PATHS)}


def verify_target(*, project: Path, target: Path) -> dict[str, Any]:
    payload = json.loads(target.read_text(encoding="utf-8"))
    canonical = str(payload["canonical_sha256"])
    body = {k: v for k, v in payload.items() if k != "canonical_sha256"}
    if _canonical_sha256(body) != canonical:
        raise ValueError("PRED-GOAL-PC1 canonical SHA mismatch")
    for key, value in target_payload().items():
        if payload.get(key) != value:
            raise ValueError(f"PRED-GOAL-PC1 frozen target field changed: {key}")
    identities = payload.get("source_identity", [])
    if [item.get("path") for item in identities] != list(SOURCE_IDENTITY_PATHS):
        raise ValueError("PRED-GOAL-PC1 source identity path set changed")
    for item in identities:
        if _sha(project / str(item["path"])) != item["sha256"]:
            raise ValueError(f"PRED-GOAL-PC1 frozen source changed: {item['path']}")
    return {"status": "VERIFIED", "target_sha256": canonical, "source_count": len(identities)}


def assemble(*, project: Path, target: Path, raw_root: Path, output: Path | None = None) -> dict[str, Any]:
    verified = verify_target(project=project, target=target)
    statuses: dict[str, str] = {}
    digests: dict[str, str] = {}
    for seed in DEVELOPMENT_SEEDS:
        record = json.loads((raw_root / f"seed_{seed}.json").read_text(encoding="utf-8"))
        digest = str(record.pop("record_sha256"))
        if _canonical_sha256(record) != digest:
            raise ValueError(f"PRED-GOAL-PC1 raw digest mismatch: {seed}")
        if record["target_sha256"] != verified["target_sha256"]:
            raise ValueError(f"PRED-GOAL-PC1 target mismatch: {seed}")
        assessment = assess_record(record, Parameters())
        statuses[str(seed)] = assessment["status"]
        digests[str(seed)] = digest
    report = {
        "schema": REPORT_SCHEMA,
        "stage": STAGE,
        "target_sha256": verified["target_sha256"],
        "source_count": len(DEVELOPMENT_SEEDS),
        "supported_source_count": sum(v == "SUPPORTED" for v in statuses.values()),
        "all_supported": all(v == "SUPPORTED" for v in statuses.values()),
        "statuses": statuses,
        "record_sha256": digests,
        "claim_boundary": target_payload()["claim_boundary"],
    }
    if output is not None:
        _write_json(output, report)
    return report


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="command", required=True)
    w = sub.add_parser("write-target"); w.add_argument("--project", default="."); w.add_argument("--output", required=True)
    v = sub.add_parser("verify-target"); v.add_argument("--project", default="."); v.add_argument("--target", required=True)
    d = sub.add_parser("diagnostic"); d.add_argument("--seed", type=int, required=True)
    args = ap.parse_args()
    if args.command == "write-target":
        print(json.dumps(write_target(project=Path(args.project).resolve(), output=Path(args.output)), ensure_ascii=False))
    elif args.command == "verify-target":
        print(json.dumps(verify_target(project=Path(args.project).resolve(), target=Path(args.target)), ensure_ascii=False))
    else:
        print(json.dumps(run_record(seed=args.seed), ensure_ascii=False))
