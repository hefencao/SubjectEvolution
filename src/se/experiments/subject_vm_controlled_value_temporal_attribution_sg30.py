"""SG-30 controlled-value graph-native temporal attribution component.

This study intentionally bypasses *value formation* with a controlled
Objective-Fact interpretation so that the remaining question is temporal
attribution itself.  Two independent, thought-mediated decision stages occur
before one delayed consequence.  The causal stage (A or B) is a property of the
study world's consequence law and is never exposed to the Subject Graph.

Both stages use ordinary ThoughtEvent recall, ordinary categorical Action
sampling, sampled-policy causal-ancestry eligibility, graph-owned feedback
modulation, and existing lifetime feedback plasticity.  The delayed consequence
is computed only after both decisions have committed.  A matched A-causal /
B-causal pair therefore has bit-identical cue/action/eligibility history before
feedback; only which already-committed stage determines the objective carrier
changes.

No A7 resolver, ThoughtEvent selector, candidate ledger, current-field, target
binder, correct-Action write, or observer causal truth enters the subject path.
A positive result qualifies only bounded autonomous *temporal-stage* credit
allocation under a controlled value middleware.  It does not qualify evolved
value, unrestricted historical-event attribution, or general reinforcement
learning.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
import hashlib
import json
import multiprocessing as mp
from pathlib import Path
from typing import Any

import numpy as np

from .. import __version__
from ..cfg import load_config
from ..policy import Action, ParametricPolicy
from ..subject_vm import OP_LINEAR, SubjectVMObjectiveEventBatch, SubjectVMRuntime
from ..subject_vm.config import (
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    validate_subject_vm_config,
)
from ..subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG
from ..subject_vm.trace import OBJECTIVE_EVENT_DELTA_NAMES
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_chain_action_prerequisite import _empty_information
from .subject_vm_unified_graph_delayed_learning_g0 import (
    RESOURCE_DELTA_0_FEEDBACK_PORT,
    Parameters as G0Parameters,
    _clear_graph,
    _softmax,
    _subject_vm_config,
)

STUDY_SCHEMA = "se-subject-vm-controlled-value-temporal-attribution-sg30-study-v1"
TARGET_SCHEMA = "se-subject-vm-controlled-value-temporal-attribution-sg30-target-v1"
RECORD_SCHEMA = "se-subject-vm-controlled-value-temporal-attribution-sg30-record-v1"
ASSESSMENT_SCHEMA = "se-subject-vm-controlled-value-temporal-attribution-sg30-assessment-v1"
BASE_CONFIG = "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"

DEVELOPMENT_SEEDS = (33001, 33002)
CAUSAL_STAGES = ("stage-a", "stage-b")
RECODINGS: dict[str, tuple[int, int]] = {
    "move-pair": (int(Action.MOVE_RESOURCE), int(Action.MOVE_SOCIAL)),
    "state-pair": (int(Action.REST), int(Action.SIGNAL)),
}
ARMS = ("intact", "feedback-holder-shuffle", "zero-recall-content", "plasticity-write-cut")

# Two ordinary signal coordinates carry the same role-neutral +/- cue in two
# temporal contexts.  This pre-separates representational loci so attribution
# can be measured; it never identifies which stage is causal.
STAGE_A_CUE_PORT = 8
STAGE_B_CUE_PORT = 9
STAGE_A_TOKEN_PORT = 0
STAGE_B_TOKEN_PORT = 1
STAGE_A_CARRIER = 8
STAGE_B_CARRIER = 9
ACTION_NODE_A = 10
ACTION_NODE_B = 11
VALUE_NODE = 12
EDGE_A_TO_ACTION_A = 0
EDGE_A_TO_ACTION_B = 1
EDGE_B_TO_ACTION_A = 2
EDGE_B_TO_ACTION_B = 3


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    subjects: int = 32
    training_episodes: int = 48
    hidden_ticks: int = 2
    action_bias: float = 1.5
    action_output_gate: float = 4.0
    eligibility_decay: float = 0.85
    eligibility_clip: float = 4.0
    eligibility_max_age_ticks: int = 16
    plasticity_step_scale: float = 0.05
    node_bias_delta_clip: float = 0.20
    edge_gate_delta_clip: float = 0.20
    parameter_bound: float = 4.0
    max_l1_delta_per_tick: float = 0.50
    controlled_value_gate: float = 1.0
    pair_action_exposure_floor: float = 0.95
    # Formal-only thresholds are zero in development.  A preregistered target
    # must replace them with positive frozen values before formal assessment.
    causal_gain_floor: float = 0.0
    attribution_margin_floor: float = 0.0
    causal_edge_alignment_floor: float = 0.0
    control_gain_abs_ceiling: float = 1.0
    noncausal_gain_abs_ceiling: float = 1.0
    required_source_count: int = 0

    def validate(self, *, formal: bool = False) -> None:
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("SG-30 seeds must be nonempty and unique")
        if self.subjects != 32 or self.subjects % 4:
            raise ValueError("SG-30 subject panel changed")
        if self.training_episodes != 48 or self.hidden_ticks != 2:
            raise ValueError("SG-30 temporal training contract changed")
        if (self.action_bias, self.action_output_gate) != (1.5, 4.0):
            raise ValueError("SG-30 symmetric Action exposure fixture changed")
        if (self.eligibility_decay, self.eligibility_clip, self.eligibility_max_age_ticks) != (0.85, 4.0, 16):
            raise ValueError("SG-30 eligibility contract changed")
        if (
            self.plasticity_step_scale,
            self.node_bias_delta_clip,
            self.edge_gate_delta_clip,
            self.parameter_bound,
            self.max_l1_delta_per_tick,
        ) != (0.05, 0.20, 0.20, 4.0, 0.50):
            raise ValueError("SG-30 plasticity contract changed")
        if self.controlled_value_gate != 1.0 or self.pair_action_exposure_floor != 0.95:
            raise ValueError("SG-30 controlled-value/exposure contract changed")
        if formal:
            if len(self.seeds) != 8:
                raise ValueError("SG-30 formal panel requires eight independent sources")
            if any(seed in DEVELOPMENT_SEEDS for seed in self.seeds):
                raise ValueError("SG-30 formal target reuses a development source")
            if not 1 <= self.required_source_count <= len(self.seeds):
                raise ValueError("SG-30 formal required-source count is invalid")
            for value in (
                self.causal_gain_floor,
                self.attribution_margin_floor,
                self.causal_edge_alignment_floor,
                self.control_gain_abs_ceiling,
                self.noncausal_gain_abs_ceiling,
            ):
                if not np.isfinite(value) or value < 0.0:
                    raise ValueError("SG-30 formal thresholds must be finite and non-negative")


def _subject_vm(base: Any, p: Parameters, seed: int, arm: str) -> Any:
    g0_arm = "zero-recall-content" if arm == "zero-recall-content" else "intact"
    svm = _subject_vm_config(base, G0Parameters(seeds=(int(seed),)), g0_arm)
    svm = replace(
        svm,
        eligibility=replace(
            svm.eligibility,
            decay=float(p.eligibility_decay),
            clip=float(p.eligibility_clip),
            max_age_ticks=int(p.eligibility_max_age_ticks),
        ),
        feedback_plasticity=replace(
            svm.feedback_plasticity,
            modulation_readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
            step_scale=float(p.plasticity_step_scale),
            node_bias_delta_clip=float(p.node_bias_delta_clip),
            edge_forward_gate_delta_clip=float(p.edge_gate_delta_clip),
            node_bias_bound=float(p.parameter_bound),
            edge_forward_gate_bound=float(p.parameter_bound),
            max_l1_delta_per_tick=float(p.max_l1_delta_per_tick),
        ),
    )
    validate_subject_vm_config(svm)
    return svm


def _configure_graph(runtime: SubjectVMRuntime, rows: np.ndarray, p: Parameters, recoding: str) -> None:
    storage = runtime.storage
    if storage is None or storage.node_capacity < 13 or storage.edge_capacity < 4:
        raise ValueError("SG-30 requires existing G0 graph capacity")
    if recoding not in RECODINGS:
        raise ValueError(recoding)
    action_a, action_b = RECODINGS[recoding]
    _clear_graph(storage, rows)
    storage.node_modulation_gate[rows] = np.float32(0.0)
    storage.node_eligibility_temporal_mix[rows] = np.float32(0.0)
    storage.edge_eligibility_temporal_mix[rows] = np.float32(0.0)

    for node, input_port, recall_port, trace_port in (
        (STAGE_A_CARRIER, STAGE_A_CUE_PORT, STAGE_A_TOKEN_PORT, STAGE_A_TOKEN_PORT),
        (STAGE_B_CARRIER, STAGE_B_CUE_PORT, STAGE_B_TOKEN_PORT, STAGE_B_TOKEN_PORT),
    ):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, node] = np.uint16(0)
        storage.node_input_port[rows, node] = np.int16(input_port)
        storage.node_input_gate[rows, node] = np.float32(1.0)
        # Keep the existing single-recall-ingress contract. The stage fixture
        # exposes exactly one ordinary ThoughtEvent recall port at a time; the
        # routing is fixed by episode phase and is identical in A/B-causal
        # worlds, so it cannot carry outcome or causal-stage information.
        storage.node_recall_port[rows, node] = np.int16(-1)
        storage.node_recall_gate[rows, node] = np.float32(0.0)
        storage.node_trace_port[rows, node] = np.int16(trace_port)
        storage.node_trace_gate[rows, node] = np.float32(1.0)

    for node, action in ((ACTION_NODE_A, action_a), (ACTION_NODE_B, action_b)):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, node] = np.uint16(1)
        storage.node_bias[rows, node] = np.float32(p.action_bias)
        storage.node_output_port[rows, node] = np.int16(action)
        storage.node_output_gate[rows, node] = np.float32(p.action_output_gate)

    for edge, source, target in (
        (EDGE_A_TO_ACTION_A, STAGE_A_CARRIER, ACTION_NODE_A),
        (EDGE_A_TO_ACTION_B, STAGE_A_CARRIER, ACTION_NODE_B),
        (EDGE_B_TO_ACTION_A, STAGE_B_CARRIER, ACTION_NODE_A),
        (EDGE_B_TO_ACTION_B, STAGE_B_CARRIER, ACTION_NODE_B),
    ):
        storage.edge_expressed[rows, edge] = True
        storage.edge_source[rows, edge] = np.int32(source)
        storage.edge_target[rows, edge] = np.int32(target)
        storage.edge_forward_gate[rows, edge] = np.float32(0.0)
        storage.edge_learned_forward_gate_delta[rows, edge] = np.float32(0.0)
        storage.edge_delay[rows, edge] = np.uint16(0)
        storage.edge_bandwidth[rows, edge] = np.float32(4.0)
        storage.edge_phase_mask[rows, edge] = np.uint8(ACTIVATION_PHASE_MASK)
        storage.edge_eligibility_gate[rows, edge] = np.float32(1.0)
        storage.plasticity_flags[rows, edge] = np.uint8(LOCAL_ELIGIBILITY_FLAG)

    # Explicit controlled-value middleware.  The objective resource delta is
    # value-neutral world data; this fixed graph-owned readout sign is supplied
    # only to isolate attribution from value-system formation.
    storage.node_expressed[rows, VALUE_NODE] = True
    storage.node_operator_id[rows, VALUE_NODE] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, VALUE_NODE] = np.uint16(0)
    storage.node_feedback_port[rows, VALUE_NODE] = np.int16(RESOURCE_DELTA_0_FEEDBACK_PORT)
    storage.node_feedback_gate[rows, VALUE_NODE] = np.float32(p.controlled_value_gate)
    storage.node_modulation_gate[rows, VALUE_NODE] = np.float32(1.0)
    storage.validate_internal()


def _policy(cfg: Any) -> ParametricPolicy:
    return ParametricPolicy(cfg)


def _decide(
    policy: ParametricPolicy,
    cfg: Any,
    rows: np.ndarray,
    entity_ids: np.ndarray,
    *,
    seed: int,
    tick: int,
    potentials: np.ndarray,
):
    genotype = np.zeros((rows.size, ParametricPolicy.genome_size_for_config(cfg)), dtype=np.float32)
    info = replace(
        _empty_information(rows.size),
        partner_energy=np.full((rows.size, 1), 100.0, dtype=np.float32),
        partner_group_match=np.zeros((rows.size, 1), dtype=bool),
        partner_mask=np.ones((rows.size, 1), dtype=bool),
    )
    return policy.decide(
        active=rows,
        stable_ids=entity_ids,
        energy=np.full(rows.size, 100.0, dtype=np.float32),
        integrity=np.ones(rows.size, dtype=np.float32),
        fertility=np.ones(rows.size, dtype=np.float32),
        genotype=genotype,
        memory=np.zeros((rows.size, 4), dtype=np.float32),
        local_resources=np.zeros((rows.size, 4), dtype=np.float32),
        resource_gradient=(np.zeros(rows.size, dtype=np.float32), np.zeros(rows.size, dtype=np.float32)),
        danger_gradient=(np.zeros(rows.size, dtype=np.float32), np.zeros(rows.size, dtype=np.float32)),
        group_direction=(np.zeros(rows.size, dtype=np.float32), np.zeros(rows.size, dtype=np.float32)),
        partners=np.roll(rows, -1).reshape(rows.size, 1).astype(np.int32),
        info=info,
        run_seed=int(seed),
        tick=int(tick),
        subject_vm_potentials=potentials,
        position_x=np.zeros(rows.size, dtype=np.float32),
        position_y=np.zeros(rows.size, dtype=np.float32),
        capture_categorical_sampling_trace=True,
    )


def _inputs(count: int, *, stage: str | None = None, cues: np.ndarray | None = None) -> np.ndarray:
    values = np.zeros((count, 16), dtype=np.float32)
    values[:, 0] = np.float32(1.0)
    if stage is not None and cues is not None:
        port = STAGE_A_CUE_PORT if stage == "stage-a" else STAGE_B_CUE_PORT
        values[:, port] = np.asarray(cues, dtype=np.float32)
    return values


def _set_stage_recall(runtime: SubjectVMRuntime, rows: np.ndarray, stage: str | None) -> None:
    storage = runtime.storage
    assert storage is not None
    # Preserve the bounded single-latest/single-ingress bootstrap from G0.
    # Stage routing is an ordinary fixed temporal-context fixture and is never
    # conditioned on the later outcome or on which stage is causal.
    storage.node_recall_port[rows, STAGE_A_CARRIER] = np.int16(
        STAGE_A_TOKEN_PORT if stage == "stage-a" else -1
    )
    storage.node_recall_gate[rows, STAGE_A_CARRIER] = np.float32(1.0 if stage == "stage-a" else 0.0)
    storage.node_recall_port[rows, STAGE_B_CARRIER] = np.int16(
        STAGE_B_TOKEN_PORT if stage == "stage-b" else -1
    )
    storage.node_recall_gate[rows, STAGE_B_CARRIER] = np.float32(1.0 if stage == "stage-b" else 0.0)


def _event_ids(seed: int, recoding: str, arm: str, serial: int, count: int) -> np.ndarray:
    # Deliberately excludes causal_stage so A/B-causal worlds are exact before
    # the delayed outcome is chosen.
    prefix = int.from_bytes(hashlib.sha256(f"SG30|{seed}|{recoding}|{arm}".encode()).digest()[:4], "big")
    return (
        np.uint64(prefix) * np.uint64(1_000_000_000)
        + np.uint64(serial) * np.uint64(10_000)
        + np.arange(1, count + 1, dtype=np.uint64)
    )


def _objective_batch(
    runtime: SubjectVMRuntime,
    *,
    tick: int,
    event_ids: np.ndarray,
    actions: np.ndarray,
    probabilities: np.ndarray,
    outcome: np.ndarray | None = None,
) -> SubjectVMObjectiveEventBatch:
    storage = runtime.storage
    assert storage is not None
    rows = np.arange(event_ids.size, dtype=np.int32)
    resource = np.zeros((rows.size, 4), dtype=np.float32)
    if outcome is not None:
        resource[:, 0] = np.asarray(outcome, dtype=np.float32)
    return SubjectVMObjectiveEventBatch(
        tick=int(tick),
        rows=rows,
        event_ids=np.asarray(event_ids, dtype=np.uint64),
        entity_ids=storage.owner_entity_id[rows].copy(),
        subject_ids=storage.owner_subject_id[rows].copy(),
        action_ids=np.asarray(actions, dtype=np.int16),
        target_subject_ids=np.zeros(rows.size, dtype=np.uint64),
        success=np.ones(rows.size, dtype=bool),
        failure_reason=np.zeros(rows.size, dtype=np.uint8),
        sampled_probability=np.asarray(probabilities, dtype=np.float32),
        objective_delta=np.zeros((rows.size, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32),
        resolution_resource_delta=resource,
        resolution_internal_resource_delta=np.zeros((rows.size, 4), dtype=np.float32),
        resolution_energy_cost=np.zeros(rows.size, dtype=np.float32),
    )


def _reset_episode_transients(runtime: SubjectVMRuntime, rows: np.ndarray) -> None:
    storage = runtime.storage
    assert storage is not None
    storage.node_state[rows] = np.float32(0.0)
    storage.node_eligibility_value[rows] = np.float32(0.0)
    storage.node_eligibility_fast_value[rows] = np.float32(0.0)
    storage.node_policy_eligibility_value[rows] = np.float32(0.0)
    storage.node_policy_eligibility_fast_value[rows] = np.float32(0.0)
    storage.node_eligibility_age[rows] = np.uint16(0)
    storage.node_policy_eligibility_age[rows] = np.uint16(0)
    storage.eligibility_value[rows] = np.float32(0.0)
    storage.eligibility_fast_value[rows] = np.float32(0.0)
    storage.edge_policy_eligibility_value[rows] = np.float32(0.0)
    storage.edge_policy_eligibility_fast_value[rows] = np.float32(0.0)
    storage.eligibility_age[rows] = np.uint16(0)
    storage.edge_policy_eligibility_age[rows] = np.uint16(0)
    storage.eligibility_last_tick[rows] = np.int64(-1)
    if runtime.thought_event_arena is not None:
        runtime.thought_event_arena.clear_rows(rows)


def _cue_pair(seed: int, episode: int, entity_ids: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    # Exact 2x2 balanced cross-product each episode.  Assignment changes only by
    # source/episode/identity hash and is independent of any Action/outcome.
    keys = np.asarray(
        [
            int.from_bytes(hashlib.sha256(f"SG30|cue|{seed}|{episode}|{int(eid)}".encode()).digest()[:8], "big")
            for eid in entity_ids.tolist()
        ],
        dtype=np.uint64,
    )
    order = np.argsort(keys, kind="stable")
    quarter = entity_ids.size // 4
    stage_a = np.empty(entity_ids.size, dtype=np.float32)
    stage_b = np.empty(entity_ids.size, dtype=np.float32)
    patterns = ((1.0, 1.0), (1.0, -1.0), (-1.0, 1.0), (-1.0, -1.0))
    for index, (a, b) in enumerate(patterns):
        selection = order[index * quarter : (index + 1) * quarter]
        stage_a[selection] = np.float32(a)
        stage_b[selection] = np.float32(b)
    return stage_a, stage_b


def _holder_derangement(seed: int, episode: int, entity_ids: np.ndarray) -> np.ndarray:
    keys = np.asarray(
        [
            int.from_bytes(hashlib.sha256(f"SG30|holder|{seed}|{episode}|{int(eid)}".encode()).digest()[:8], "big")
            for eid in entity_ids.tolist()
        ],
        dtype=np.uint64,
    )
    order = np.argsort(keys, kind="stable")
    donor = np.empty(entity_ids.size, dtype=np.int32)
    donor[order] = np.roll(order, 1)
    if np.any(donor == np.arange(entity_ids.size, dtype=np.int32)):
        raise AssertionError("SG-30 holder shuffle must be a strict derangement")
    return donor


def _action_polarity(actions: np.ndarray, recoding: str) -> np.ndarray:
    action_a, action_b = RECODINGS[recoding]
    selected = np.asarray(actions, dtype=np.int16)
    polarity = np.zeros(selected.size, dtype=np.float32)
    polarity[selected == action_a] = np.float32(1.0)
    polarity[selected == action_b] = np.float32(-1.0)
    return polarity


def _stage_tick(
    runtime: SubjectVMRuntime,
    policy: ParametricPolicy,
    cfg: Any,
    rows: np.ndarray,
    entity_ids: np.ndarray,
    *,
    seed: int,
    recoding: str,
    arm: str,
    stage: str,
    tick: int,
    serial: int,
    cues: np.ndarray | None,
) -> tuple[Any, Any, int]:
    storage = runtime.storage
    assert storage is not None
    _set_stage_recall(runtime, rows, stage)
    storage.node_state[rows] = np.float32(0.0)
    activation = runtime.activate(
        rows=rows,
        input_values=_inputs(rows.size, stage=stage if cues is not None else None, cues=cues),
        tick=int(tick),
        output_width=len(Action),
        contribution_trace_rows=rows,
    )
    decision = _decide(policy, cfg, rows, entity_ids, seed=seed, tick=tick, potentials=activation.action_potentials)
    runtime.commit_policy_decision_eligibility(
        rows=rows,
        sampled_actions=np.asarray(decision.action, dtype=np.int16),
        logits=np.asarray(decision.logits, dtype=np.float32),
        action_mask=np.asarray(decision.action_mask, dtype=bool),
        temperature=float(cfg.policy.temperature),
        tick=int(tick),
    )
    runtime.commit_objective_events(
        _objective_batch(
            runtime,
            tick=tick,
            event_ids=_event_ids(seed, recoding, arm, serial, rows.size),
            actions=np.asarray(decision.action, dtype=np.int16),
            probabilities=np.asarray(decision.probability, dtype=np.float32),
            outcome=None,
        )
    )
    recalled = 0
    if activation.contribution_trace is not None:
        recalled = sum(int(record["recalled_event_id"]) != 0 for record in activation.contribution_trace.records)
    return activation, decision, recalled


def _history_sha(
    *,
    stage_a_cue: np.ndarray,
    stage_b_cue: np.ndarray,
    stage_a_action: np.ndarray,
    stage_b_action: np.ndarray,
    slow: np.ndarray,
    fast: np.ndarray,
) -> str:
    digest = hashlib.sha256()
    for values in (stage_a_cue, stage_b_cue, stage_a_action, stage_b_action, slow, fast):
        digest.update(np.ascontiguousarray(values).tobytes())
    return digest.hexdigest()


def _evaluate_stage(
    runtime: SubjectVMRuntime,
    cfg: Any,
    *,
    seed: int,
    recoding: str,
    arm: str,
    stage: str,
    p: Parameters,
    start_tick: int,
) -> dict[str, float | int]:
    probe = runtime.clone()
    storage = probe.storage
    assert storage is not None
    rows = np.flatnonzero(storage.occupied).astype(np.int32)
    entity_ids = storage.owner_entity_id[rows].copy()
    policy = _policy(cfg)
    matched: list[float] = []
    pair_exposure: list[float] = []
    recalled_terminal = 0
    serial = 800_000 + int(start_tick)
    action_a, action_b = RECODINGS[recoding]
    for offset, cue in enumerate((1.0, -1.0)):
        local = probe.clone()
        local_storage = local.storage
        assert local_storage is not None
        _reset_episode_transients(local, rows)
        tick = int(start_tick + offset * (p.hidden_ticks + 4))
        _stage_tick(
            local, policy, cfg, rows, entity_ids,
            seed=seed, recoding=recoding, arm=arm, stage=stage, tick=tick, serial=serial,
            cues=np.full(rows.size, np.float32(cue), dtype=np.float32),
        )
        serial += 1
        for _ in range(p.hidden_ticks):
            tick += 1
            _stage_tick(
                local, policy, cfg, rows, entity_ids,
                seed=seed, recoding=recoding, arm=arm, stage=stage, tick=tick, serial=serial,
                cues=None,
            )
            serial += 1
        tick += 1
        _set_stage_recall(local, rows, stage)
        local_storage.node_state[rows] = np.float32(0.0)
        activation = local.activate(
            rows=rows,
            input_values=_inputs(rows.size),
            tick=tick,
            output_width=len(Action),
            contribution_trace_rows=rows,
        )
        decision = _decide(policy, cfg, rows, entity_ids, seed=seed, tick=tick, potentials=activation.action_potentials)
        probs = _softmax(np.asarray(decision.logits), float(cfg.policy.temperature))
        matched_action = action_a if cue > 0.0 else action_b
        matched.extend(probs[:, matched_action].tolist())
        pair_exposure.extend((probs[:, action_a] + probs[:, action_b]).tolist())
        if activation.contribution_trace is not None:
            recalled_terminal += sum(int(record["recalled_event_id"]) != 0 for record in activation.contribution_trace.records)
    return {
        "matched_probability_mean": float(np.mean(matched, dtype=np.float64)),
        "matched_probability_min": float(np.min(matched)),
        "pair_probability_mean": float(np.mean(pair_exposure, dtype=np.float64)),
        "terminal_recall_rows": int(recalled_terminal),
        "expected_terminal_recall_rows": int(rows.size * 2),
    }


def _run_record(
    base: Any,
    *,
    seed: int,
    recoding: str,
    causal_stage: str,
    arm: str,
    p: Parameters,
) -> dict[str, Any]:
    svm = _subject_vm(base, p, seed, arm)
    cfg = replace(
        base,
        run=replace(base.run, seed=int(seed)),
        policy=replace(base.policy, temperature=1.0),
        subject_vm=svm,
    )
    rows = np.arange(p.subjects, dtype=np.int32)
    entity_ids = np.arange(seed * 100_000 + 1, seed * 100_000 + 1 + p.subjects, dtype=np.uint64)
    subject_ids = np.arange(seed * 1_000_000 + 1, seed * 1_000_000 + 1 + p.subjects, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        svm,
        entity_capacity=p.subjects,
        active_rows=rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    _configure_graph(runtime, rows, p, recoding)
    policy = _policy(cfg)
    storage = runtime.storage
    assert storage is not None

    pre = {
        stage: _evaluate_stage(runtime, cfg, seed=seed, recoding=recoding, arm=arm, stage=stage, p=p, start_tick=10 + i * 100)
        for i, stage in enumerate(CAUSAL_STAGES)
    }

    tick = 1_000
    serial = 1
    pre_outcome_hashes: list[str] = []
    pair_action_count = 0
    sampled_count = 0
    causal_nonzero_outcomes = 0
    feedback_routed_rows = 0
    nonzero_modulation_rows = 0
    updated_targets = 0
    plasticity_cost_units = 0
    terminal_recall = {"stage-a": 0, "stage-b": 0}

    for episode in range(p.training_episodes):
        _reset_episode_transients(runtime, rows)
        cue_a, cue_b = _cue_pair(seed, episode, entity_ids)
        terminal_action: dict[str, np.ndarray] = {}
        terminal_probability: dict[str, np.ndarray] = {}

        for stage, cues in (("stage-a", cue_a), ("stage-b", cue_b)):
            _stage_tick(
                runtime, policy, cfg, rows, entity_ids,
                seed=seed, recoding=recoding, arm=arm, stage=stage, tick=tick, serial=serial, cues=cues,
            )
            tick += 1; serial += 1
            for _ in range(p.hidden_ticks):
                _stage_tick(
                    runtime, policy, cfg, rows, entity_ids,
                    seed=seed, recoding=recoding, arm=arm, stage=stage, tick=tick, serial=serial, cues=None,
                )
                tick += 1; serial += 1

            _set_stage_recall(runtime, rows, stage)
            storage.node_state[rows] = np.float32(0.0)
            activation = runtime.activate(
                rows=rows,
                input_values=_inputs(p.subjects),
                tick=tick,
                output_width=len(Action),
                contribution_trace_rows=rows,
            )
            decision = _decide(policy, cfg, rows, entity_ids, seed=seed, tick=tick, potentials=activation.action_potentials)
            sampled = np.asarray(decision.action, dtype=np.int16)
            runtime.commit_policy_decision_eligibility(
                rows=rows,
                sampled_actions=sampled,
                logits=np.asarray(decision.logits, dtype=np.float32),
                action_mask=np.asarray(decision.action_mask, dtype=bool),
                temperature=float(cfg.policy.temperature),
                tick=tick,
            )
            terminal_action[stage] = sampled.copy()
            terminal_probability[stage] = np.asarray(decision.probability, dtype=np.float32).copy()
            action_a, action_b = RECODINGS[recoding]
            pair_action_count += int(np.count_nonzero((sampled == action_a) | (sampled == action_b)))
            sampled_count += int(sampled.size)
            if activation.contribution_trace is not None:
                terminal_recall[stage] += sum(int(record["recalled_event_id"]) != 0 for record in activation.contribution_trace.records)

            # Early terminal event carries zero value.  Late terminal event is
            # committed only after both decisions exist, below.
            if stage == "stage-a":
                runtime.commit_objective_events(
                    _objective_batch(
                        runtime,
                        tick=tick,
                        event_ids=_event_ids(seed, recoding, arm, serial, p.subjects),
                        actions=sampled,
                        probabilities=terminal_probability[stage],
                        outcome=None,
                    )
                )
                serial += 1
            tick += 1

        pre_outcome_hashes.append(
            _history_sha(
                stage_a_cue=cue_a,
                stage_b_cue=cue_b,
                stage_a_action=terminal_action["stage-a"],
                stage_b_action=terminal_action["stage-b"],
                slow=storage.edge_policy_eligibility_value[rows, :4],
                fast=storage.edge_policy_eligibility_fast_value[rows, :4],
            )
        )

        causal_cue = cue_a if causal_stage == "stage-a" else cue_b
        causal_action = terminal_action[causal_stage]
        outcome = causal_cue * _action_polarity(causal_action, recoding)
        causal_nonzero_outcomes += int(np.count_nonzero(outcome))
        if arm == "feedback-holder-shuffle":
            original = outcome.copy()
            outcome = outcome[_holder_derangement(seed, episode, entity_ids)]
            if not np.array_equal(np.sort(outcome), np.sort(original)):
                raise AssertionError("SG-30 holder shuffle changed consequence multiset")

        runtime.commit_objective_events(
            _objective_batch(
                runtime,
                tick=tick - 1,
                event_ids=_event_ids(seed, recoding, arm, serial, p.subjects),
                actions=terminal_action["stage-b"],
                probabilities=terminal_probability["stage-b"],
                outcome=outcome,
            )
        )
        serial += 1

        before = storage.edge_learned_forward_gate_delta[rows, :4].copy()
        _set_stage_recall(runtime, rows, None)
        storage.node_state[rows] = np.float32(0.0)
        feedback_activation = runtime.activate(
            rows=rows,
            input_values=_inputs(p.subjects),
            tick=tick,
            output_width=len(Action),
            contribution_trace_rows=rows,
        )
        plasticity = feedback_activation.feedback_plasticity
        if plasticity is None:
            raise RuntimeError("SG-30 expected ordinary feedback plasticity")
        feedback_routed_rows += int(np.count_nonzero(plasticity.feedback_routed))
        nonzero_modulation_rows += int(np.count_nonzero(plasticity.modulation))
        updated_targets += int(plasticity.total_updated_targets)
        plasticity_cost_units += int(plasticity.total_cost_units)
        if arm == "plasticity-write-cut":
            storage.edge_learned_forward_gate_delta[rows, :4] = before

        # The feedback activation is still an ordinary runtime activation.
        # Close its pending Action/ThoughtEvent metadata through the normal
        # post-sample eligibility + objective-event owners rather than by
        # clearing private runtime state.  Episode reset removes this neutral
        # tick's eligibility before the next training episode.
        feedback_decision = _decide(
            policy, cfg, rows, entity_ids, seed=seed, tick=tick,
            potentials=feedback_activation.action_potentials,
        )
        runtime.commit_policy_decision_eligibility(
            rows=rows,
            sampled_actions=np.asarray(feedback_decision.action, dtype=np.int16),
            logits=np.asarray(feedback_decision.logits, dtype=np.float32),
            action_mask=np.asarray(feedback_decision.action_mask, dtype=bool),
            temperature=float(cfg.policy.temperature),
            tick=tick,
        )
        runtime.commit_objective_events(
            _objective_batch(
                runtime,
                tick=tick,
                event_ids=_event_ids(seed, recoding, arm, serial, p.subjects),
                actions=np.asarray(feedback_decision.action, dtype=np.int16),
                probabilities=np.asarray(feedback_decision.probability, dtype=np.float32),
                outcome=None,
            )
        )
        serial += 1
        tick += 1

    post = {
        stage: _evaluate_stage(runtime, cfg, seed=seed, recoding=recoding, arm=arm, stage=stage, p=p, start_tick=tick + 100 + i * 100)
        for i, stage in enumerate(CAUSAL_STAGES)
    }
    learned = storage.edge_learned_forward_gate_delta[rows, :4].astype(np.float64)
    stage_alignment = {
        "stage-a": float(np.mean(learned[:, EDGE_A_TO_ACTION_A] - learned[:, EDGE_A_TO_ACTION_B], dtype=np.float64)),
        "stage-b": float(np.mean(learned[:, EDGE_B_TO_ACTION_A] - learned[:, EDGE_B_TO_ACTION_B], dtype=np.float64)),
    }
    gains = {
        stage: float(post[stage]["matched_probability_mean"] - pre[stage]["matched_probability_mean"])
        for stage in CAUSAL_STAGES
    }
    return {
        "schema": RECORD_SCHEMA,
        "seed": int(seed),
        "recoding": recoding,
        "causal_stage": causal_stage,
        "arm": arm,
        "subjects": int(p.subjects),
        "training_episodes": int(p.training_episodes),
        "hidden_ticks": int(p.hidden_ticks),
        "pre": pre,
        "post": post,
        "learning_gain": gains,
        "stage_edge_alignment": stage_alignment,
        "causal_gain": float(gains[causal_stage]),
        "noncausal_gain": float(gains["stage-b" if causal_stage == "stage-a" else "stage-a"]),
        "attribution_margin": float(gains[causal_stage] - gains["stage-b" if causal_stage == "stage-a" else "stage-a"]),
        "causal_edge_alignment": float(stage_alignment[causal_stage]),
        "noncausal_edge_alignment": float(stage_alignment["stage-b" if causal_stage == "stage-a" else "stage-a"]),
        "pair_action_exposure_fraction": float(pair_action_count / max(sampled_count, 1)),
        "causal_nonzero_outcome_fraction": float(causal_nonzero_outcomes / max(p.subjects * p.training_episodes, 1)),
        "feedback_routed_rows": int(feedback_routed_rows),
        "nonzero_modulation_rows": int(nonzero_modulation_rows),
        "plasticity_updated_targets": int(updated_targets),
        "plasticity_cost_units": int(plasticity_cost_units),
        "terminal_recall_rows": terminal_recall,
        "expected_terminal_recall_rows_per_stage": int(p.subjects * p.training_episodes),
        "first_pre_outcome_history_sha256": pre_outcome_hashes[0],
        # Subsequent histories are expected to diverge between A/B-causal
        # worlds after legitimate learning from earlier episodes.  Keep the
        # full-training digest descriptive only; qualification uses the first
        # feedback prehistory, where causal_stage has not yet affected state.
        "training_pre_outcome_history_sha256": hashlib.sha256("|".join(pre_outcome_hashes).encode()).hexdigest(),
        "learned_edge_delta_sha256": hashlib.sha256(np.asarray(learned, dtype=np.float32).tobytes()).hexdigest(),
        "controlled_value_middleware": True,
        "controlled_value_is_evolved_claim": False,
        "causal_stage_enters_subject_path": False,
        "observer_causal_truth_enters_subject_path": False,
        "subject_path_uses_a7_or_causal_resolver": False,
        "subject_path_uses_candidate_or_current_field": False,
        "subject_path_uses_target_binder": False,
        "subject_path_uses_correct_action_write": False,
        "all_eight_actions_available": True,
        "stage_locus_separation_is_fixed_context_fixture": True,
    }



def _record_key(seed: int, recoding: str, arm: str, causal_stage: str) -> str:
    return f"{int(seed)}__{recoding}__{arm}__{causal_stage}"


def _record_path(output_root: Path, seed: int, recoding: str, arm: str, causal_stage: str) -> Path:
    return output_root / "records" / f"{_record_key(seed, recoding, arm, causal_stage)}.json"


def _write_atomic_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def _run_record_job(job: tuple[str, int, Parameters, str, str, str, str]) -> tuple[int, str, str, str, dict[str, Any]]:
    config, seed, p, recoding, arm, causal_stage, output_root = job
    base = load_config(Path(config))
    record = _run_record(
        base,
        seed=int(seed),
        recoding=recoding,
        causal_stage=causal_stage,
        arm=arm,
        p=p,
    )
    path = _record_path(Path(output_root), int(seed), recoding, arm, causal_stage)
    _write_atomic_json(path, record)
    return int(seed), recoding, arm, causal_stage, record


def _load_completed_record(path: Path, *, seed: int, recoding: str, arm: str, causal_stage: str) -> dict[str, Any] | None:
    if not path.exists():
        return None
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if (
        record.get("schema") != RECORD_SCHEMA
        or int(record.get("seed", -1)) != int(seed)
        or record.get("recoding") != recoding
        or record.get("arm") != arm
        or record.get("causal_stage") != causal_stage
    ):
        return None
    return record

def _run_seed(job: tuple[str, int, Parameters]) -> dict[str, Any]:
    config, seed, p = job
    base = load_config(Path(config))
    records: dict[str, Any] = {}
    for recoding in RECODINGS:
        for arm in ARMS:
            for causal_stage in CAUSAL_STAGES:
                key = f"{recoding}|{arm}|{causal_stage}"
                records[key] = _run_record(
                    base,
                    seed=int(seed),
                    recoding=recoding,
                    causal_stage=causal_stage,
                    arm=arm,
                    p=p,
                )
    return records


def _source_assessment(seed: int, records: dict[str, Any], p: Parameters) -> dict[str, Any]:
    recoding_results: dict[str, Any] = {}
    all_qualified = True
    for recoding in RECODINGS:
        intact_a = records[f"{recoding}|intact|stage-a"]
        intact_b = records[f"{recoding}|intact|stage-b"]
        first_pre_feedback_exact = (
            intact_a["first_pre_outcome_history_sha256"]
            == intact_b["first_pre_outcome_history_sha256"]
        )
        worlds: dict[str, Any] = {}
        recoding_ok = first_pre_feedback_exact
        for causal_stage, intact in (("stage-a", intact_a), ("stage-b", intact_b)):
            noncausal = "stage-b" if causal_stage == "stage-a" else "stage-a"
            controls = {
                arm: records[f"{recoding}|{arm}|{causal_stage}"]
                for arm in ("feedback-holder-shuffle", "zero-recall-content", "plasticity-write-cut")
            }
            pair_exposure_ok = intact["pair_action_exposure_fraction"] >= p.pair_action_exposure_floor
            recall_ok = (
                intact["terminal_recall_rows"]["stage-a"] == intact["expected_terminal_recall_rows_per_stage"]
                and intact["terminal_recall_rows"]["stage-b"] == intact["expected_terminal_recall_rows_per_stage"]
            )
            causal_gain_ok = intact["causal_gain"] >= p.causal_gain_floor
            noncausal_gain_ok = abs(intact["noncausal_gain"]) <= p.noncausal_gain_abs_ceiling
            margin_ok = intact["attribution_margin"] >= p.attribution_margin_floor
            edge_ok = intact["causal_edge_alignment"] >= p.causal_edge_alignment_floor
            holder_ok = abs(controls["feedback-holder-shuffle"]["causal_gain"]) <= p.control_gain_abs_ceiling
            zero_recall_ok = abs(controls["zero-recall-content"]["causal_gain"]) <= p.control_gain_abs_ceiling
            write_cut_ok = abs(controls["plasticity-write-cut"]["causal_gain"]) <= 1.0e-12
            write_cut_retained_zero = controls["plasticity-write-cut"]["causal_edge_alignment"] == 0.0
            world_ok = all((
                pair_exposure_ok,
                recall_ok,
                causal_gain_ok,
                noncausal_gain_ok,
                margin_ok,
                edge_ok,
                holder_ok,
                zero_recall_ok,
                write_cut_ok,
                write_cut_retained_zero,
            ))
            worlds[causal_stage] = {
                "qualified": bool(world_ok),
                "causal_gain": float(intact["causal_gain"]),
                "noncausal_gain": float(intact["noncausal_gain"]),
                "attribution_margin": float(intact["attribution_margin"]),
                "causal_edge_alignment": float(intact["causal_edge_alignment"]),
                "noncausal_edge_alignment": float(intact["noncausal_edge_alignment"]),
                "pair_action_exposure_fraction": float(intact["pair_action_exposure_fraction"]),
                "holder_shuffle_causal_gain": float(controls["feedback-holder-shuffle"]["causal_gain"]),
                "zero_recall_causal_gain": float(controls["zero-recall-content"]["causal_gain"]),
                "write_cut_causal_gain": float(controls["plasticity-write-cut"]["causal_gain"]),
                "gates": {
                    "pair_exposure": bool(pair_exposure_ok),
                    "terminal_thought_recall": bool(recall_ok),
                    "causal_gain": bool(causal_gain_ok),
                    "noncausal_gain": bool(noncausal_gain_ok),
                    "attribution_margin": bool(margin_ok),
                    "causal_edge_alignment": bool(edge_ok),
                    "holder_shuffle": bool(holder_ok),
                    "zero_recall": bool(zero_recall_ok),
                    "write_cut": bool(write_cut_ok and write_cut_retained_zero),
                },
                "noncausal_stage": noncausal,
            }
            recoding_ok = recoding_ok and world_ok
        recoding_results[recoding] = {
            "qualified": bool(recoding_ok),
            "first_feedback_prehistory_exact_between_causal_worlds": bool(first_pre_feedback_exact),
            "full_training_history_expected_to_diverge_after_learning": True,
            "worlds": worlds,
        }
        all_qualified = all_qualified and recoding_ok
    return {
        "seed": int(seed),
        "qualified": bool(all_qualified),
        "recodings": recoding_results,
    }


def _assessment(report: dict[str, Any], p: Parameters, *, formal: bool) -> dict[str, Any]:
    sources = [
        _source_assessment(int(seed), report["records"][str(seed)], p)
        for seed in p.seeds
    ]
    qualified_count = sum(int(source["qualified"]) for source in sources)
    qualified = bool(formal and qualified_count >= p.required_source_count)
    status = (
        "QUALIFIED-CONTROLLED-VALUE-GRAPH-NATIVE-TEMPORAL-ATTRIBUTION"
        if qualified
        else ("DEVELOPMENT-OBSERVED" if not formal else "NOT-QUALIFIED-CONTROLLED-VALUE-GRAPH-NATIVE-TEMPORAL-ATTRIBUTION")
    )
    return {
        "schema": ASSESSMENT_SCHEMA,
        "status": status,
        "formal": bool(formal),
        "qualified": bool(qualified),
        "source_count": len(sources),
        "qualified_source_count": int(qualified_count),
        "required_source_count": int(p.required_source_count),
        "sources": sources,
        "controlled_value_middleware_used": True,
        "evolved_value_qualified": False,
        "autonomous_temporal_stage_attribution_qualified": bool(qualified),
        "unrestricted_historical_thought_event_attribution_qualified": False,
        "general_reinforcement_learning_qualified": False,
        "observer_output_enters_subject_path": False,
        "causal_stage_enters_subject_path": False,
        "runtime_scientific_mechanism_modified": False,
    }


def run(
    config: str | Path,
    output: str | Path,
    *,
    parameters: Parameters = Parameters(),
    max_workers: int = 1,
    target_identity: dict[str, Any] | None = None,
    overwrite: bool = False,
) -> dict[str, Any]:
    formal = target_identity is not None
    parameters.validate(formal=formal)
    config_path = Path(config).resolve()
    output_root = Path(output).resolve()
    record_count = len(parameters.seeds) * len(RECODINGS) * len(ARMS) * len(CAUSAL_STAGES)
    if not 1 <= int(max_workers) <= record_count:
        raise ValueError("SG-30 max_workers must be within record count")

    plan = {
        "schema": "se-subject-vm-controlled-value-temporal-attribution-sg30-execution-plan-v1",
        "project_version": __version__,
        "config_file": config_path.name,
        "config_file_sha256": _sha256_file(config_path),
        "experiment_source_sha256": _sha256_file(Path(__file__).resolve()),
        "parameters": asdict(parameters),
        "recodings": {name: list(pair) for name, pair in RECODINGS.items()},
        "causal_stages": list(CAUSAL_STAGES),
        "arms": list(ARMS),
        "target_identity": None if target_identity is None else dict(target_identity),
    }
    plan["plan_sha256"] = _canonical_sha256(plan)
    plan_path = output_root / "execution_plan.json"
    if output_root.exists() and overwrite:
        import shutil
        shutil.rmtree(output_root)
    output_root.mkdir(parents=True, exist_ok=True)
    if plan_path.exists():
        existing_plan = json.loads(plan_path.read_text(encoding="utf-8"))
        # JSON round-tripping converts tuple-valued dataclass fields (notably
        # seeds) to lists.  Resume identity is therefore the canonical plan
        # digest, not Python container-type equality.
        if existing_plan.get("plan_sha256") != plan.get("plan_sha256"):
            raise ValueError("SG-30 resume output belongs to a different execution plan")
    else:
        _write_atomic_json(plan_path, plan)

    records: dict[str, dict[str, Any]] = {str(seed): {} for seed in parameters.seeds}
    pending_jobs: list[tuple[str, int, Parameters, str, str, str, str]] = []
    resumed_count = 0
    for seed in parameters.seeds:
        for recoding in RECODINGS:
            for arm in ARMS:
                for causal_stage in CAUSAL_STAGES:
                    key = f"{recoding}|{arm}|{causal_stage}"
                    path = _record_path(output_root, int(seed), recoding, arm, causal_stage)
                    completed = _load_completed_record(
                        path, seed=int(seed), recoding=recoding, arm=arm, causal_stage=causal_stage
                    )
                    if completed is not None:
                        records[str(seed)][key] = completed
                        resumed_count += 1
                    else:
                        pending_jobs.append((
                            str(config_path), int(seed), parameters, recoding, arm, causal_stage, str(output_root)
                        ))

    if pending_jobs:
        if int(max_workers) == 1:
            completed_results = [_run_record_job(job) for job in pending_jobs]
        else:
            with ProcessPoolExecutor(
                max_workers=min(int(max_workers), len(pending_jobs)),
                mp_context=mp.get_context("spawn"),
            ) as pool:
                completed_results = list(pool.map(_run_record_job, pending_jobs))
        for seed, recoding, arm, causal_stage, record in completed_results:
            records[str(seed)][f"{recoding}|{arm}|{causal_stage}"] = record

    expected_per_source = len(RECODINGS) * len(ARMS) * len(CAUSAL_STAGES)
    for seed in parameters.seeds:
        if len(records[str(seed)]) != expected_per_source:
            raise RuntimeError(f"SG-30 incomplete source after execution: {seed}")

    report: dict[str, Any] = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "config": config_path.name,
        "config_file_sha256": _sha256_file(config_path),
        "parameters": asdict(parameters),
        "recodings": {name: list(pair) for name, pair in RECODINGS.items()},
        "causal_stages": list(CAUSAL_STAGES),
        "arms": list(ARMS),
        "records": records,
        "scientific_claim_scope": "controlled-value bounded graph-native temporal-stage attribution only",
        "observer_output_enters_subject_path": False,
        "causal_stage_enters_subject_path": False,
        "correct_action_enters_subject_path": False,
        "a7_or_historical_selector_enters_subject_path": False,
        "runtime_scientific_mechanism_modified": False,
    }
    if target_identity is not None:
        report["preregistered_target"] = dict(target_identity)
    report["assessment"] = _assessment(report, parameters, formal=formal)
    report["study_sha256"] = _canonical_sha256(report)
    report["execution"] = {
        "max_workers": int(max_workers),
        "granularity": "seed-recoding-arm-causal-stage",
        "record_count": int(record_count),
        "resumed_record_count": int(resumed_count),
        "executed_record_count": int(record_count - resumed_count),
        "scientific_target_identity_input": False,
    }
    _write_atomic_json(output_root / "study_report.json", report)
    _write_atomic_json(output_root / "assessment.json", report["assessment"])
    return report


def verify_target(target_path: str | Path) -> tuple[Parameters, dict[str, Any]]:
    target_file = Path(target_path).resolve()
    target = json.loads(target_file.read_text(encoding="utf-8"))
    if target.get("schema") != TARGET_SCHEMA or target.get("status") != "PREREGISTERED":
        raise ValueError("SG-30 target is not a preregistered compatible target")
    source_path = Path(__file__).resolve()
    config_path = Path(BASE_CONFIG).resolve()
    if target.get("experiment_source_sha256") != _sha256_file(source_path):
        raise ValueError("SG-30 source does not match preregistered target")
    if (
        target.get("config_file") != config_path.name
        or target.get("config_file_sha256") != _sha256_file(config_path)
    ):
        raise ValueError("SG-30 config does not match preregistered target")
    raw = dict(target["parameters"])
    raw["seeds"] = tuple(int(seed) for seed in target["formal_seeds"])
    p = Parameters(**raw)
    p.validate(formal=True)
    return p, {
        "target_file": target_file.name,
        "target_file_sha256": _sha256_file(target_file),
        "target_schema": TARGET_SCHEMA,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default=BASE_CONFIG)
    parser.add_argument("--output", required=True)
    parser.add_argument("--target")
    parser.add_argument("--max-workers", type=int, default=1)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    parameters = Parameters()
    target_identity = None
    if args.target:
        parameters, target_identity = verify_target(args.target)
    report = run(
        args.config,
        args.output,
        parameters=parameters,
        max_workers=max(1, int(args.max_workers)),
        target_identity=target_identity,
        overwrite=bool(args.overwrite),
    )
    print(json.dumps({"study_sha256": report["study_sha256"], "status": report["assessment"]["status"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
