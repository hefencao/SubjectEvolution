"""SG-11G0 controlled graph-native delayed-learning prerequisite.

This study deliberately does *not* qualify evolved value, autonomous historical
ThoughtEvent selection, or full reinforcement learning.  It asks one narrower
question required by the realigned Subject Graph program:

    given an explicit low-semantic outcome carrier and the existing global
    modulation baseline, can the *existing* Subject Graph close a delayed
    observation -> ThoughtEvent recall -> sampled Action -> feedback ->
    eligibility/plasticity -> future Action loop without any attribution
    selector/binder/current-field in the subject path?

The cue is an ordinary signal input.  The root ThoughtEvent is graph-produced,
not appended by the harness.  Hidden ticks remove the cue and clear node state,
so the terminal decision can only retain cue information through ordinary
ThoughtEvent recall.  The sampled Action is committed through the ordinary
policy-decision eligibility owner.  A one-step-later objective resource delta
is routed through FB-I1 and the existing mean(graph_state) modulation baseline.
No observer result is fed back into the subject.

The fixed sign of the controlled resource consequence is intentionally a
component-test fixture.  Therefore a positive result only qualifies the
post-value delayed-learning substrate.  It must not be interpreted as an
endogenously evolved value system; the catalytic selection experiment remains
responsible for that later capability.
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
from ..subject_vm import (
    OP_LINEAR,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_PHYSICAL_COST_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SubjectVMAssociationConfig,
    SubjectVMEvaluationConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMFeedbackPlasticityPhysicalCostConfig,
    SubjectVMLiveWriteConfig,
    SubjectVMModulationConfig,
    SubjectVMObjectiveEventBatch,
    SubjectVMRuntime,
    SubjectVMTargetBindingConfig,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
    SubjectVMTransactionConfig,
    SubjectVMUpdateSafetyConfig,
    SubjectVMEligibilityConfig,
    validate_subject_vm_config,
)
from ..subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG
from ..subject_vm.trace import OBJECTIVE_EVENT_DELTA_NAMES
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_chain_action_prerequisite import _empty_information
from .subject_vm_sg04_multi_history_physical_cost import SAFE_ENERGY_PER_COST_UNIT

STUDY_SCHEMA = "se-subject-vm-unified-graph-delayed-learning-g0-study-v1"
TARGET_SCHEMA = "se-subject-vm-unified-graph-delayed-learning-g0-target-v1"
RECORD_SCHEMA = "se-subject-vm-unified-graph-delayed-learning-g0-record-v1"
ARMS = (
    "intact",
    "plasticity-write-cut-equal-update",
    "zero-recall-content",
    "feedback-holder-shuffle",
)
DEVELOPMENT_SEEDS = (17101, 17102)

# FB-I1 = 8 Action one-hot coordinates followed by 21 objective facts.  The
# first resource-resolution delta follows the 12 objective-delta coordinates.
RESOURCE_DELTA_0_FEEDBACK_PORT = 8 + len(OBJECTIVE_EVENT_DELTA_NAMES)
CUE_INPUT_PORT = 8  # ordinary signal-0 input
THOUGHT_TOKEN_PORT = 0
ACTION_A = int(Action.MOVE_RESOURCE)
ACTION_B = int(Action.MOVE_SOCIAL)


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...] = DEVELOPMENT_SEEDS
    subjects: int = 12
    training_episodes: int = 24
    hidden_ticks: tuple[int, ...] = (4, 8)
    token_width: int = 8
    thought_retention_ticks: int = 12
    feedback_fact_clip: float = 4.0
    feedback_gate: float = 8.0
    action_output_gate: float = 4.0
    temperature: float = 1.0
    eligibility_decay: float = 0.75
    eligibility_clip: float = 4.0
    eligibility_max_age_ticks: int = 12
    plasticity_step_scale: float = 0.10
    node_bias_delta_clip: float = 0.20
    edge_gate_delta_clip: float = 0.20
    parameter_bound: float = 4.0
    max_l1_delta_per_tick: float = 0.50
    plasticity_update_base_cost_units: int = 1
    plasticity_per_target_cost_units: int = 1
    energy_per_cost_unit: float = SAFE_ENERGY_PER_COST_UNIT

    def validate(self) -> None:
        if len(self.seeds) < 1 or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("SG-11G0 seeds must be nonempty and unique")
        if self.subjects != 12 or self.training_episodes != 24:
            raise ValueError("SG-11G0 development population/training contract changed")
        if self.hidden_ticks != (4, 8):
            raise ValueError("SG-11G0 hidden-tick panel changed")
        if self.token_width != 8 or self.thought_retention_ticks != 12:
            raise ValueError("SG-11G0 ThoughtEvent contract changed")
        if (self.feedback_fact_clip, self.feedback_gate) != (4.0, 8.0):
            raise ValueError("SG-11G0 controlled feedback carrier contract changed")
        if (self.action_output_gate, self.temperature) != (4.0, 1.0):
            raise ValueError("SG-11G0 policy contract changed")
        if (self.eligibility_decay, self.eligibility_clip, self.eligibility_max_age_ticks) != (0.75, 4.0, 12):
            raise ValueError("SG-11G0 eligibility contract changed")
        if (
            self.plasticity_step_scale,
            self.node_bias_delta_clip,
            self.edge_gate_delta_clip,
            self.parameter_bound,
            self.max_l1_delta_per_tick,
        ) != (0.10, 0.20, 0.20, 4.0, 0.50):
            raise ValueError("SG-11G0 plasticity contract changed")
        if (self.plasticity_update_base_cost_units, self.plasticity_per_target_cost_units) != (1, 1):
            raise ValueError("SG-11G0 plasticity operation-cost contract changed")
        if self.energy_per_cost_unit != SAFE_ENERGY_PER_COST_UNIT:
            raise ValueError("SG-11G0 plasticity energy quantum changed")


def _thought_event_config(p: Parameters, arm: str) -> SubjectVMThoughtEventConfig:
    mode = "zero-content-control" if arm == "zero-recall-content" else "identity"
    return SubjectVMThoughtEventConfig(
        schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
        enabled=True,
        capacity_per_subject=16,
        max_parent_count=4,
        retention_ticks=p.thought_retention_ticks,
        emission_base_cost_units=1,
        emission_per_coordinate_cost_units=1,
        parent_link_cost_units=1,
        retention_per_event_tick_cost_units=1,
        recall=SubjectVMThoughtEventRecallConfig(
            schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
            enabled=True,
            content_mode=mode,
            min_age_ticks=1,
            max_ingress_paths=1,
            search_per_slot_cost_units=1,
            read_base_cost_units=1,
            read_per_coordinate_cost_units=1,
            ingress_per_path_cost_units=1,
        ),
    )


def _subject_vm_config(base: Any, p: Parameters, arm: str) -> Any:
    cfg = replace(
        base.subject_vm,
        schema=SUBJECT_VM_STAGE3B_SCHEMA,
        trace=replace(
            base.subject_vm.trace,
            token_width=p.token_width,
            token_clip=8.0,
            capacity_per_subject=16,
            retention_ticks=p.thought_retention_ticks,
        ),
        thought_event=_thought_event_config(p, arm),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
            decay=p.eligibility_decay,
            clip=p.eligibility_clip,
            max_age_ticks=p.eligibility_max_age_ticks,
            policy_decision_schema=SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
        ),
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
            enabled=True,
            fact_clip=p.feedback_fact_clip,
            max_ingress_paths=1,
        ),
        feedback_plasticity=SubjectVMFeedbackPlasticityConfig(
            schema=SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
            enabled=True,
            modulation_clip=4.0,
            step_scale=p.plasticity_step_scale,
            node_bias_delta_clip=p.node_bias_delta_clip,
            edge_forward_gate_delta_clip=p.edge_gate_delta_clip,
            node_bias_bound=p.parameter_bound,
            edge_forward_gate_bound=p.parameter_bound,
            max_l1_delta_per_tick=p.max_l1_delta_per_tick,
            eligibility_source_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA,
            physical_cost=SubjectVMFeedbackPlasticityPhysicalCostConfig(
                schema=SUBJECT_VM_FEEDBACK_PLASTICITY_PHYSICAL_COST_SCHEMA,
                enabled=True,
                update_base_cost_units=p.plasticity_update_base_cost_units,
                per_updated_target_cost_units=p.plasticity_per_target_cost_units,
                energy_per_cost_unit=p.energy_per_cost_unit,
            ),
        ),
        # Explicitly remove legacy attribution/write machinery from the subject path.
        association=SubjectVMAssociationConfig(),
        modulation=SubjectVMModulationConfig(),
        target_binding=SubjectVMTargetBindingConfig(),
        update_safety=SubjectVMUpdateSafetyConfig(),
        transaction=SubjectVMTransactionConfig(),
        live_write=SubjectVMLiveWriteConfig(),
        evaluation=SubjectVMEvaluationConfig(),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _clear_graph(storage: Any, rows: np.ndarray) -> None:
    storage.node_expressed[rows] = False
    storage.edge_expressed[rows] = False
    storage.node_state[rows] = np.float32(0.0)
    storage.node_bias[rows] = np.float32(0.0)
    storage.node_learned_bias_delta[rows] = np.float32(0.0)
    storage.node_retention[rows] = np.float32(0.0)
    storage.node_plasticity_flags[rows] = np.uint8(0)
    storage.node_eligibility_gate[rows] = np.float32(0.0)
    storage.node_eligibility_value[rows] = np.float32(0.0)
    storage.node_eligibility_fast_value[rows] = np.float32(0.0)
    storage.node_policy_eligibility_value[rows] = np.float32(0.0)
    storage.node_policy_eligibility_fast_value[rows] = np.float32(0.0)
    storage.node_eligibility_age[rows] = np.uint16(0)
    storage.node_policy_eligibility_age[rows] = np.uint16(0)
    for name in (
        "node_input_port", "node_output_port", "node_trace_port", "node_signal_port",
        "node_target_port", "node_recall_port", "node_feedback_port",
    ):
        getattr(storage, name)[rows] = np.int16(-1)
    for name in (
        "node_input_gate", "node_output_gate", "node_trace_gate", "node_signal_gate",
        "node_target_gate", "node_recall_gate", "node_feedback_gate",
    ):
        getattr(storage, name)[rows] = np.float32(0.0)
    storage.edge_source[rows] = np.int32(-1)
    storage.edge_target[rows] = np.int32(-1)
    storage.edge_forward_gate[rows] = np.float32(0.0)
    storage.edge_learned_forward_gate_delta[rows] = np.float32(0.0)
    storage.edge_delay[rows] = np.uint16(0)
    storage.edge_bandwidth[rows] = np.float32(0.0)
    storage.edge_phase_mask[rows] = np.uint8(0)
    storage.edge_eligibility_gate[rows] = np.float32(0.0)
    storage.eligibility_value[rows] = np.float32(0.0)
    storage.eligibility_fast_value[rows] = np.float32(0.0)
    storage.edge_policy_eligibility_value[rows] = np.float32(0.0)
    storage.edge_policy_eligibility_fast_value[rows] = np.float32(0.0)
    storage.eligibility_age[rows] = np.uint16(0)
    storage.edge_policy_eligibility_age[rows] = np.uint16(0)
    storage.plasticity_flags[rows] = np.uint8(0)
    storage.eligibility_last_tick[rows] = np.int64(-1)


def _configure_graph(runtime: SubjectVMRuntime, rows: np.ndarray, p: Parameters) -> None:
    storage = runtime.storage
    if storage is None or storage.node_capacity < 12 or storage.edge_capacity < 2:
        raise ValueError("SG-11G0 requires at least 12 graph nodes and two edges")
    _clear_graph(storage, rows)

    # Node 8 is the ordinary signal->ThoughtEvent->recall carrier.  It reads
    # current signal-0 at the episode root and the latest Thought token later.
    carrier = 8
    storage.node_expressed[rows, carrier] = True
    storage.node_operator_id[rows, carrier] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, carrier] = np.uint16(0)
    storage.node_input_port[rows, carrier] = np.int16(CUE_INPUT_PORT)
    storage.node_input_gate[rows, carrier] = np.float32(1.0)
    storage.node_recall_port[rows, carrier] = np.int16(THOUGHT_TOKEN_PORT)
    storage.node_recall_gate[rows, carrier] = np.float32(1.0)
    storage.node_trace_port[rows, carrier] = np.int16(THOUGHT_TOKEN_PORT)
    storage.node_trace_gate[rows, carrier] = np.float32(1.0)

    # Two symmetric action readouts.  The learnable gates start at exactly zero;
    # the sampled-policy causal Jacobian can still mark their gate derivatives.
    for node, action, phase in ((9, ACTION_A, 1), (10, ACTION_B, 1)):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, node] = np.uint16(phase)
        storage.node_output_port[rows, node] = np.int16(action)
        storage.node_output_gate[rows, node] = np.float32(p.action_output_gate)

    for edge, target in ((0, 9), (1, 10)):
        storage.edge_expressed[rows, edge] = True
        storage.edge_source[rows, edge] = np.int32(carrier)
        storage.edge_target[rows, edge] = np.int32(target)
        storage.edge_forward_gate[rows, edge] = np.float32(0.0)
        storage.edge_learned_forward_gate_delta[rows, edge] = np.float32(0.0)
        storage.edge_delay[rows, edge] = np.uint16(0)
        storage.edge_bandwidth[rows, edge] = np.float32(4.0)
        storage.edge_phase_mask[rows, edge] = np.uint8(ACTIVATION_PHASE_MASK)
        storage.edge_eligibility_gate[rows, edge] = np.float32(1.0)
        storage.plasticity_flags[rows, edge] = np.uint8(LOCAL_ELIGIBILITY_FLAG)

    # A feedback-only node maps the ordinary physical resource delta into the
    # existing mean(graph_state) modulation baseline.  This fixed sign is a
    # component-test fixture, not an evolved value claim.
    feedback_node = 11
    storage.node_expressed[rows, feedback_node] = True
    storage.node_operator_id[rows, feedback_node] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, feedback_node] = np.uint16(0)
    storage.node_feedback_port[rows, feedback_node] = np.int16(RESOURCE_DELTA_0_FEEDBACK_PORT)
    storage.node_feedback_gate[rows, feedback_node] = np.float32(p.feedback_gate)

    storage.validate_internal()


def _policy(cfg: Any) -> ParametricPolicy:
    return ParametricPolicy(cfg)


def _decide(
    policy: ParametricPolicy,
    cfg: Any,
    runtime: SubjectVMRuntime,
    rows: np.ndarray,
    entity_ids: np.ndarray,
    *,
    tick: int,
    seed: int,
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
        # Keep the ordinary eight-Action policy surface available.  The study
        # does not narrow the action space through a bespoke mask; high energy,
        # fertility and a generic partner only satisfy the policy's normal
        # physical availability conditions for SIGNAL/SHARE/REPRODUCE.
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


def _event_ids(seed: int, arm: str, serial: int, count: int) -> np.ndarray:
    prefix = int.from_bytes(hashlib.sha256(f"SG11G0|{seed}|{arm}".encode()).digest()[:4], "big")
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
    if storage is None:
        raise ValueError("SG-11G0 requires Subject VM storage")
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
    if runtime.thought_event_arena is not None:
        runtime.thought_event_arena.clear_rows(rows)


def _identity_hash_order(namespace: str, seed: int, episode: int, entity_ids: np.ndarray) -> np.ndarray:
    keys = np.asarray(
        [
            int.from_bytes(
                hashlib.sha256(f"SG11G0|{namespace}|{seed}|{episode}|{int(eid)}".encode()).digest()[:8],
                "big",
            )
            for eid in entity_ids.tolist()
        ],
        dtype=np.uint64,
    )
    return np.argsort(keys, kind="stable").astype(np.int32)


def _cue_vector(seed: int, episode: int, entity_ids: np.ndarray) -> np.ndarray:
    # Every adjacent episode pair uses one result-independent balanced identity
    # partition and its exact inverse.  Each subject therefore sees both signs,
    # while the partition changes across episode pairs instead of collapsing to
    # two permanently correlated subject phases.
    pair = int(episode) // 2
    order = _identity_hash_order("cue", seed, pair, entity_ids)
    sign = np.full(entity_ids.size, -1.0, dtype=np.float32)
    sign[order[: entity_ids.size // 2]] = np.float32(1.0)
    if int(episode) & 1:
        sign *= np.float32(-1.0)
    return sign


def _feedback_holder_permutation(seed: int, episode: int, entity_ids: np.ndarray) -> np.ndarray:
    # Content-independent strict derangement.  The permutation is determined
    # only by source identity + episode and never inspects cue, Action, outcome,
    # correctness, graph state, or observer causal truth.  It preserves the
    # exact feedback-value multiset while breaking holder correspondence.
    if entity_ids.size < 2:
        raise ValueError("SG-11G0 holder shuffle requires at least two subjects")
    order = _identity_hash_order("holder", seed, int(episode), entity_ids)
    donor_for_receiver = np.empty(entity_ids.size, dtype=np.int32)
    donor_for_receiver[order] = np.roll(order, 1)
    if np.any(donor_for_receiver == np.arange(entity_ids.size, dtype=np.int32)):
        raise AssertionError("SG-11G0 holder permutation must be a strict derangement")
    return donor_for_receiver


def _inputs(cues: np.ndarray | None, count: int) -> np.ndarray:
    values = np.zeros((count, 16), dtype=np.float32)
    values[:, 0] = 1.0
    if cues is not None:
        values[:, CUE_INPUT_PORT] = np.asarray(cues, dtype=np.float32)
    return values


def _run_tick(
    runtime: SubjectVMRuntime,
    policy: ParametricPolicy,
    cfg: Any,
    rows: np.ndarray,
    entity_ids: np.ndarray,
    *,
    tick: int,
    seed: int,
    inputs: np.ndarray,
    serial: int,
    arm: str,
    outcome: np.ndarray | None = None,
):
    storage = runtime.storage
    assert storage is not None
    storage.node_state[rows] = np.float32(0.0)
    activation = runtime.activate(
        rows=rows,
        input_values=inputs,
        tick=int(tick),
        output_width=len(Action),
        contribution_trace_rows=rows,
    )
    decision = _decide(
        policy, cfg, runtime, rows, entity_ids,
        tick=int(tick), seed=int(seed), potentials=activation.action_potentials,
    )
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
            tick=int(tick),
            event_ids=_event_ids(seed, arm, serial, rows.size),
            actions=np.asarray(decision.action, dtype=np.int16),
            probabilities=np.asarray(decision.probability, dtype=np.float32),
            outcome=outcome,
        )
    )
    return activation, decision


def _softmax(logits: np.ndarray, temperature: float) -> np.ndarray:
    scaled = np.asarray(logits, dtype=np.float64) / float(temperature)
    scaled -= np.max(scaled, axis=1, keepdims=True)
    exp = np.exp(scaled)
    return exp / np.sum(exp, axis=1, keepdims=True)


def _evaluate(
    runtime: SubjectVMRuntime,
    cfg: Any,
    *,
    seed: int,
    arm: str,
    hidden_ticks: int,
    start_tick: int,
) -> dict[str, float | int]:
    source_storage = runtime.storage
    assert source_storage is not None
    source_rows = np.arange(source_storage.owner_entity_id.size, dtype=np.int32)
    source_rows = source_rows[source_storage.occupied[source_rows]]
    correct_probabilities: list[float] = []
    recall_rows = 0
    serial = 900_000 + start_tick
    for offset, cue in enumerate((1.0, -1.0)):
        probe = runtime.clone()
        storage = probe.storage
        assert storage is not None
        rows = source_rows.copy()
        entity_ids = storage.owner_entity_id[rows].copy()
        policy = _policy(cfg)
        _reset_episode_transients(probe, rows)
        tick = int(start_tick + offset * (hidden_ticks + 3))
        _run_tick(
            probe, policy, cfg, rows, entity_ids,
            tick=tick, seed=seed, inputs=_inputs(np.full(rows.size, cue, dtype=np.float32), rows.size),
            serial=serial, arm=arm,
        )
        serial += 1
        for _ in range(hidden_ticks):
            tick += 1
            activation, _decision = _run_tick(
                probe, policy, cfg, rows, entity_ids,
                tick=tick, seed=seed, inputs=_inputs(None, rows.size), serial=serial, arm=arm,
            )
            serial += 1
            if activation.contribution_trace is not None:
                recall_rows += sum(int(record["recalled_event_id"]) != 0 for record in activation.contribution_trace.records)
        tick += 1
        storage.node_state[rows] = np.float32(0.0)
        activation = probe.activate(
            rows=rows,
            input_values=_inputs(None, rows.size),
            tick=tick,
            output_width=len(Action),
            contribution_trace_rows=rows,
        )
        decision = _decide(policy, cfg, probe, rows, entity_ids, tick=tick, seed=seed, potentials=activation.action_potentials)
        if not bool(np.all(np.asarray(decision.action_mask, dtype=bool))):
            raise AssertionError("SG-11G0 evaluation unexpectedly narrowed the eight-Action policy surface")
        probs = _softmax(np.asarray(decision.logits), float(cfg.policy.temperature))
        action = ACTION_A if cue > 0 else ACTION_B
        correct_probabilities.extend(probs[:, action].tolist())
    return {
        "correct_probability_mean": float(np.mean(correct_probabilities, dtype=np.float64)),
        "correct_probability_min": float(np.min(correct_probabilities)),
        "recalled_hidden_rows": int(recall_rows),
    }


def _run_arm(base: Any, *, seed: int, arm: str, hidden_ticks: int, p: Parameters) -> dict[str, Any]:
    svm = _subject_vm_config(base, p, arm)
    cfg = replace(
        base,
        run=replace(base.run, seed=int(seed)),
        policy=replace(base.policy, temperature=p.temperature),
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
    _configure_graph(runtime, rows, p)
    policy = _policy(cfg)
    pre = _evaluate(runtime, cfg, seed=seed, arm=arm, hidden_ticks=hidden_ticks, start_tick=1)

    tick = 100
    serial = 1
    correct_count = 0
    total_count = 0
    routed_updates = 0
    nonzero_modulation = 0
    terminal_recall_rows = 0
    update_cost_units = 0
    update_energy_cost = 0.0
    updated_targets = 0
    for episode in range(p.training_episodes):
        _reset_episode_transients(runtime, rows)
        cues = _cue_vector(seed, episode, entity_ids)

        # Root: cue is present as ordinary signal-0 and the resulting token is
        # materialized by the ordinary objective-event commit.
        _run_tick(
            runtime, policy, cfg, rows, entity_ids,
            tick=tick, seed=seed, inputs=_inputs(cues, p.subjects), serial=serial, arm=arm,
        )
        tick += 1; serial += 1

        # Hidden chain: current cue is absent and node_state is cleared before
        # each activation, so only ThoughtEvent recall can preserve cue content.
        for _ in range(hidden_ticks):
            _run_tick(
                runtime, policy, cfg, rows, entity_ids,
                tick=tick, seed=seed, inputs=_inputs(None, p.subjects), serial=serial, arm=arm,
            )
            tick += 1; serial += 1

        # Terminal sampled decision with no current cue.
        storage = runtime.storage
        assert storage is not None
        storage.node_state[rows] = np.float32(0.0)
        activation = runtime.activate(
            rows=rows,
            input_values=_inputs(None, p.subjects),
            tick=tick,
            output_width=len(Action),
            contribution_trace_rows=rows,
        )
        decision = _decide(policy, cfg, runtime, rows, entity_ids, tick=tick, seed=seed, potentials=activation.action_potentials)
        if not bool(np.all(np.asarray(decision.action_mask, dtype=bool))):
            raise AssertionError("SG-11G0 training unexpectedly narrowed the eight-Action policy surface")
        runtime.commit_policy_decision_eligibility(
            rows=rows,
            sampled_actions=np.asarray(decision.action, dtype=np.int16),
            logits=np.asarray(decision.logits, dtype=np.float32),
            action_mask=np.asarray(decision.action_mask, dtype=bool),
            temperature=float(cfg.policy.temperature),
            tick=tick,
        )
        if activation.contribution_trace is not None:
            terminal_recall_rows += sum(int(record["recalled_event_id"]) != 0 for record in activation.contribution_trace.records)

        expected = np.where(cues > 0.0, ACTION_A, ACTION_B).astype(np.int16)
        selected = np.asarray(decision.action, dtype=np.int16)
        correct = selected == expected
        correct_count += int(np.count_nonzero(correct))
        total_count += int(correct.size)
        outcome = np.where(correct, 1.0, -1.0).astype(np.float32)
        if arm == "feedback-holder-shuffle":
            original_outcome = outcome.copy()
            permutation = _feedback_holder_permutation(seed, episode, entity_ids)
            outcome = outcome[permutation]
            if not np.array_equal(np.sort(outcome), np.sort(original_outcome)):
                raise AssertionError("SG-11G0 holder shuffle changed feedback-value multiset")
        runtime.commit_objective_events(
            _objective_batch(
                runtime,
                tick=tick,
                event_ids=_event_ids(seed, arm, serial, p.subjects),
                actions=selected,
                probabilities=np.asarray(decision.probability, dtype=np.float32),
                outcome=outcome,
            )
        )
        tick += 1; serial += 1

        # One-step-later feedback activation applies existing plasticity to the
        # already committed policy eligibility.  This is the only learning step.
        before_delta = storage.edge_learned_forward_gate_delta[rows, :2].copy()
        feedback_activation, _feedback_decision = _run_tick(
            runtime, policy, cfg, rows, entity_ids,
            tick=tick, seed=seed, inputs=_inputs(None, p.subjects), serial=serial, arm=arm,
        )
        batch = feedback_activation.feedback_plasticity
        if batch is not None:
            routed_updates += int(np.count_nonzero(batch.feedback_routed))
            nonzero_modulation += int(np.count_nonzero(batch.modulation))
            update_cost_units += int(batch.total_cost_units)
            update_energy_cost += float(np.sum(batch.energy_cost, dtype=np.float64))
            updated_targets += int(batch.total_updated_targets)
        after_delta = storage.edge_learned_forward_gate_delta[rows, :2].copy()
        if arm == "plasticity-write-cut-equal-update":
            # Perform the identical update first, then remove only the acquired
            # delta so accounting/eligibility work is preserved.
            storage.edge_learned_forward_gate_delta[rows, :2] = np.float32(0.0)
        tick += 1; serial += 1

        if arm == "intact" and not np.any(after_delta != before_delta):
            raise RuntimeError("SG-11G0 intact arm produced no learned edge update")

    post = _evaluate(runtime, cfg, seed=seed, arm=arm, hidden_ticks=hidden_ticks, start_tick=tick + 100)
    storage = runtime.storage
    assert storage is not None
    learned = storage.edge_learned_forward_gate_delta[rows, :2].astype(np.float64)
    return {
        "schema": RECORD_SCHEMA,
        "seed": int(seed),
        "arm": arm,
        "hidden_ticks": int(hidden_ticks),
        "subjects": p.subjects,
        "training_episodes": p.training_episodes,
        "pre": pre,
        "post": post,
        "correct_action_fraction_during_training": float(correct_count / max(total_count, 1)),
        "learning_gain": float(post["correct_probability_mean"] - pre["correct_probability_mean"]),
        "terminal_recall_rows": int(terminal_recall_rows),
        "expected_terminal_recall_rows": int(p.subjects * p.training_episodes),
        "feedback_routed_rows": int(routed_updates),
        "nonzero_modulation_rows": int(nonzero_modulation),
        "plasticity_updated_targets": int(updated_targets),
        "plasticity_cost_units": int(update_cost_units),
        "plasticity_accounted_energy_cost": float(update_energy_cost),
        "learned_edge_a_mean": float(np.mean(learned[:, 0], dtype=np.float64)),
        "learned_edge_b_mean": float(np.mean(learned[:, 1], dtype=np.float64)),
        "learned_edge_abs_mean": float(np.mean(np.abs(learned), dtype=np.float64)),
        "subject_path_uses_attribution_selector": False,
        "subject_path_uses_a7_or_causal_resolver": False,
        "subject_path_uses_candidate_credit_field": False,
        "root_thought_is_graph_produced": True,
        "current_cue_removed_before_terminal_decision": True,
        "node_state_cleared_between_hidden_activations": True,
        "all_eight_actions_remain_in_policy_space": True,
        "fixed_feedback_sign_is_component_fixture_not_evolved_value": True,
        "feedback_holder_shuffle_contract_is_content_independent_derangement": True,
    }


def _parameters_from_target(target_path: str | Path, config_path: Path) -> tuple[Parameters, dict[str, Any]]:
    path = Path(target_path).resolve()
    target = json.loads(path.read_text(encoding="utf-8"))
    if target.get("schema") != TARGET_SCHEMA or target.get("status") != "PREREGISTERED":
        raise ValueError("SG-11G0 target is not a preregistered compatible target")
    expected_source_sha = _sha256_file(Path(__file__).resolve())
    if target.get("experiment_source_sha256") != expected_source_sha:
        raise ValueError("SG-11G0 experiment source does not match preregistered target")
    if target.get("config_file") != config_path.name or target.get("config_file_sha256") != _sha256_file(config_path):
        raise ValueError("SG-11G0 config does not match preregistered target")
    raw = dict(target.get("parameters", {}))
    raw["seeds"] = tuple(int(v) for v in target.get("formal_seeds", ()))
    if "hidden_ticks" in raw:
        raw["hidden_ticks"] = tuple(int(v) for v in raw["hidden_ticks"])
    parameters = Parameters(**raw)
    parameters.validate()
    if any(seed in DEVELOPMENT_SEEDS for seed in parameters.seeds):
        raise ValueError("SG-11G0 formal target reuses a development seed")
    target_identity = {
        "target_file": path.name,
        "target_file_sha256": _sha256_file(path),
        "target_schema": TARGET_SCHEMA,
    }
    return parameters, target_identity


def _run_seed_worker(job: tuple[str, int, Parameters]) -> list[dict[str, Any]]:
    config_path, seed, parameters = job
    base = load_config(Path(config_path))
    return [
        _run_arm(base, seed=int(seed), arm=arm, hidden_ticks=hidden, p=parameters)
        for hidden in parameters.hidden_ticks
        for arm in ARMS
    ]


def run(
    config: str | Path,
    output: str | Path,
    *,
    parameters: Parameters = Parameters(),
    max_workers: int = 1,
    target_identity: dict[str, Any] | None = None,
    overwrite: bool = False,
) -> dict[str, Any]:
    parameters.validate()
    if not 1 <= int(max_workers) <= len(parameters.seeds):
        raise ValueError("SG-11G0 max_workers must be within source count")
    config_path = Path(config).resolve()
    output_root = Path(output).resolve()
    if output_root.exists():
        if not overwrite:
            raise FileExistsError(output_root)
        import shutil
        shutil.rmtree(output_root)
    output_root.mkdir(parents=True)
    if int(max_workers) == 1:
        base = load_config(config_path)
        records = [
            _run_arm(base, seed=seed, arm=arm, hidden_ticks=hidden, p=parameters)
            for seed in parameters.seeds
            for hidden in parameters.hidden_ticks
            for arm in ARMS
        ]
    else:
        jobs = [(str(config_path), int(seed), parameters) for seed in parameters.seeds]
        with ProcessPoolExecutor(
            max_workers=min(int(max_workers), len(jobs)),
            mp_context=mp.get_context("spawn"),
        ) as pool:
            grouped = list(pool.map(_run_seed_worker, jobs))
        records = [record for group in grouped for record in group]
    report = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "config": config_path.name,
        "config_file_sha256": _sha256_file(config_path),
        "parameters": asdict(parameters),
        "arms": list(ARMS),
        "records": records,
        "scientific_claim_scope": "post-value graph-native delayed-learning prerequisite only",
        "autonomous_attribution_qualified": False,
        "evolved_value_qualified": False,
        "reinforcement_learning_qualified": False,
        "observer_output_enters_subject_path": False,
        "runtime_scientific_mechanism_modified": False,
    }
    if target_identity is not None:
        report["preregistered_target"] = dict(target_identity)
    report["study_sha256"] = _canonical_sha256(report)
    report["execution"] = {
        "max_workers": int(max_workers),
        "scientific_target_identity_input": False,
    }
    _write_json(output_root / "study_report.json", report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--target")
    parser.add_argument("--max-workers", type=int, default=1)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    config_path = Path(args.config).resolve()
    parameters = Parameters()
    target_identity = None
    if args.target:
        parameters, target_identity = _parameters_from_target(args.target, config_path)
    result = run(
        config_path, args.output, parameters=parameters, max_workers=max(1, int(args.max_workers)),
        target_identity=target_identity, overwrite=args.overwrite,
    )
    print(json.dumps({"study_sha256": result["study_sha256"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
