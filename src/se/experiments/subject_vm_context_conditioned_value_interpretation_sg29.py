"""SG-29 controlled context-conditioned graph-owned value interpretation component.

The same objective ``resolution_energy_cost`` fact is supplied to every row.
No experiment-side helper computes or writes a value sign.  Instead the ordinary
``body-energy-ratio`` input and the Objective-Fact meet inside a zero-delay
fact-causal Subject Graph node whose inherited graph parameters own the
modulation readout.  Existing sampled-policy eligibility and feedback
plasticity then change later Action probabilities.

This is deliberately a downstream capability component.  The controlled graph
parameters prove expressivity only; they are not an evolved value authority and
do not qualify de-novo context-value formation.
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
    SubjectVMObjectiveEventBatch,
    SubjectVMRuntime,
    build_objective_input_ports,
)
from ..subject_vm.config import (
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    validate_subject_vm_config,
)
from ..subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG
from ..subject_vm.trace import OBJECTIVE_EVENT_DELTA_NAMES
from .subject_vm_short_paired_study import _canonical_sha256, _sha256_file, _write_json
from .subject_vm_thought_chain_action_prerequisite import _empty_information
from .subject_vm_unified_graph_delayed_learning_g0 import (
    Parameters as G0Parameters,
    _clear_graph,
    _softmax,
    _subject_vm_config,
)

STUDY_SCHEMA = "se-subject-vm-context-conditioned-value-interpretation-sg29-study-v1"
TARGET_SCHEMA = "se-subject-vm-context-conditioned-value-interpretation-sg29-target-v1"
ARM_SCHEMA = "se-subject-vm-context-conditioned-value-interpretation-sg29-arm-v1"
ASSESSMENT_SCHEMA = "se-subject-vm-context-conditioned-value-interpretation-sg29-assessment-v1"
BASE_CONFIG = "configs/mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"
ARMS = ("intact", "context-input-cut", "fact-path-cut", "plasticity-write-cut")

BODY_ENERGY_RATIO_PORT = 1
REPRODUCTION_FACT_INDEX = len(OBJECTIVE_EVENT_DELTA_NAMES) + 8
REPRODUCTION_FACT_PORT = 8 + REPRODUCTION_FACT_INDEX
LOW_FEATURE_NODE = 8
HIGH_FEATURE_NODE = 9
ACTION_A_NODE = 10
ACTION_B_NODE = 11
FACT_NODE = 12
READOUT_NODE = 13
FACT_TO_READOUT_EDGE = 4
ACTION_A = int(Action.MOVE_RESOURCE)
ACTION_B = int(Action.MOVE_SOCIAL)


@dataclass(frozen=True)
class Parameters:
    seeds: tuple[int, ...]
    subjects: int = 128
    low_context: float = 0.25
    high_context: float = 0.75
    context_cut_value: float = 0.50
    objective_energy_cost_fact: float = 1.0
    context_feature_gate: float = 2.0
    action_bias: float = 1.5
    action_output_gate: float = 4.0
    fact_feedback_gate: float = 1.0
    fact_to_readout_gate: float = 0.25
    readout_context_gate: float = 4.0
    readout_bias: float = -2.25
    readout_modulation_gate: float = 1.0
    pair_action_exposure_floor: float = 0.95
    exact_tolerance: float = 1.0e-9

    def validate(self) -> None:
        if not self.seeds or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("SG-29 seeds must be nonempty and unique")
        if self.subjects != 128 or self.subjects % 2:
            raise ValueError("SG-29 subject panel changed")
        if (self.low_context, self.high_context, self.context_cut_value) != (0.25, 0.75, 0.50):
            raise ValueError("SG-29 context panel changed")
        if self.objective_energy_cost_fact != 1.0:
            raise ValueError("SG-29 Objective-Fact value changed")
        if (
            self.context_feature_gate,
            self.action_bias,
            self.action_output_gate,
            self.fact_feedback_gate,
            self.fact_to_readout_gate,
            self.readout_context_gate,
            self.readout_bias,
            self.readout_modulation_gate,
        ) != (2.0, 1.5, 4.0, 1.0, 0.25, 4.0, -2.25, 1.0):
            raise ValueError("SG-29 controlled graph fixture changed")
        if self.pair_action_exposure_floor != 0.95 or self.exact_tolerance != 1.0e-9:
            raise ValueError("SG-29 qualification contract changed")


def _subject_vm(base: Any, p: Parameters, seed: int) -> Any:
    svm = _subject_vm_config(base, G0Parameters(seeds=(int(seed),)), "intact")
    svm = replace(
        svm,
        feedback_plasticity=replace(
            svm.feedback_plasticity,
            modulation_readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
        ),
    )
    validate_subject_vm_config(svm)
    return svm


def _context_ratios(seed: int, entity_ids: np.ndarray, p: Parameters) -> np.ndarray:
    keys = np.asarray(
        [
            int.from_bytes(hashlib.sha256(f"SG29|context|{seed}|{int(eid)}".encode()).digest()[:8], "big")
            for eid in entity_ids.tolist()
        ],
        dtype=np.uint64,
    )
    order = np.argsort(keys, kind="stable")
    ratios = np.full(entity_ids.size, np.float32(p.low_context), dtype=np.float32)
    ratios[order[entity_ids.size // 2 :]] = np.float32(p.high_context)
    return ratios


def _objective_inputs(ratios: np.ndarray) -> np.ndarray:
    ratios = np.asarray(ratios, dtype=np.float32)
    n = ratios.size
    return build_objective_input_ports(
        energy=ratios * np.float32(100.0),
        max_energy=100.0,
        integrity=np.ones(n, dtype=np.float32),
        fertility=np.ones(n, dtype=np.float32),
        local_resources=np.zeros((n, 4), dtype=np.float32),
        resource_capacity=(1.0, 1.0, 1.0, 1.0),
        signals=np.zeros((n, 3), dtype=np.float32),
        uncertainty=np.zeros((n, 1), dtype=np.float32),
        retained_policy_state=np.zeros((n, 4), dtype=np.float32),
    )


def _configure_graph(runtime: SubjectVMRuntime, rows: np.ndarray, p: Parameters, *, fact_path_cut: bool) -> None:
    storage = runtime.storage
    if storage is None or storage.node_capacity < 14 or storage.edge_capacity < 5:
        raise ValueError("SG-29 requires the existing G0 graph capacity")
    rows = np.asarray(rows, dtype=np.int32)
    _clear_graph(storage, rows)

    # Two ordinary body-state features.  At the preregistered 0.25 / 0.75
    # context points these become exactly (1,0) / (0,1); no helper computes a
    # sign or target Action.
    for node, bias, input_gate in (
        (LOW_FEATURE_NODE, 1.5, -p.context_feature_gate),
        (HIGH_FEATURE_NODE, -0.5, p.context_feature_gate),
    ):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, node] = np.uint16(0)
        storage.node_bias[rows, node] = np.float32(bias)
        storage.node_input_port[rows, node] = np.int16(BODY_ENERGY_RATIO_PORT)
        storage.node_input_gate[rows, node] = np.float32(input_gate)

    # Symmetric two-Action readout.  The common bias raises pair exposure while
    # keeping all eight ordinary Actions available and without naming a correct
    # member of the pair.
    for node, action in ((ACTION_A_NODE, ACTION_A), (ACTION_B_NODE, ACTION_B)):
        storage.node_expressed[rows, node] = True
        storage.node_operator_id[rows, node] = np.uint16(OP_LINEAR)
        storage.node_activation_phase[rows, node] = np.uint16(1)
        storage.node_bias[rows, node] = np.float32(p.action_bias)
        storage.node_output_port[rows, node] = np.int16(action)
        storage.node_output_gate[rows, node] = np.float32(p.action_output_gate)

    for edge, (source, target) in enumerate(
        (
            (LOW_FEATURE_NODE, ACTION_A_NODE),
            (HIGH_FEATURE_NODE, ACTION_A_NODE),
            (LOW_FEATURE_NODE, ACTION_B_NODE),
            (HIGH_FEATURE_NODE, ACTION_B_NODE),
        )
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

    # The Objective-Fact root is value-neutral.  A downstream fact-causal node
    # also reads ordinary body energy and owns the modulation readout.  With the
    # frozen graph fixture, the same +1 energy-cost fact yields -1 / +1 current
    # graph state at low/high contexts.  This mapping is a controlled substrate
    # fixture, not a world-defined good/bad label or a claim of evolution.
    storage.node_expressed[rows, FACT_NODE] = True
    storage.node_operator_id[rows, FACT_NODE] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, FACT_NODE] = np.uint16(0)
    storage.node_feedback_port[rows, FACT_NODE] = np.int16(REPRODUCTION_FACT_PORT)
    storage.node_feedback_gate[rows, FACT_NODE] = np.float32(p.fact_feedback_gate)
    storage.node_modulation_gate[rows, FACT_NODE] = np.float32(0.0)

    storage.node_expressed[rows, READOUT_NODE] = True
    storage.node_operator_id[rows, READOUT_NODE] = np.uint16(OP_LINEAR)
    storage.node_activation_phase[rows, READOUT_NODE] = np.uint16(1)
    storage.node_bias[rows, READOUT_NODE] = np.float32(p.readout_bias)
    storage.node_input_port[rows, READOUT_NODE] = np.int16(BODY_ENERGY_RATIO_PORT)
    storage.node_input_gate[rows, READOUT_NODE] = np.float32(p.readout_context_gate)
    storage.node_modulation_gate[rows, READOUT_NODE] = np.float32(p.readout_modulation_gate)

    storage.edge_expressed[rows, FACT_TO_READOUT_EDGE] = True
    storage.edge_source[rows, FACT_TO_READOUT_EDGE] = np.int32(FACT_NODE)
    storage.edge_target[rows, FACT_TO_READOUT_EDGE] = np.int32(READOUT_NODE)
    storage.edge_forward_gate[rows, FACT_TO_READOUT_EDGE] = np.float32(
        0.0 if fact_path_cut else p.fact_to_readout_gate
    )
    storage.edge_delay[rows, FACT_TO_READOUT_EDGE] = np.uint16(0)
    storage.edge_bandwidth[rows, FACT_TO_READOUT_EDGE] = np.float32(4.0)
    storage.edge_phase_mask[rows, FACT_TO_READOUT_EDGE] = np.uint8(ACTIVATION_PHASE_MASK)
    storage.validate_internal()


def _policy_decision(
    cfg: Any,
    runtime: SubjectVMRuntime,
    rows: np.ndarray,
    entity_ids: np.ndarray,
    ratios: np.ndarray,
    *,
    seed: int,
    tick: int,
    potentials: np.ndarray,
):
    policy = ParametricPolicy(cfg)
    count = rows.size
    genotype = np.zeros((count, ParametricPolicy.genome_size_for_config(cfg)), dtype=np.float32)
    info = replace(
        _empty_information(count),
        partner_energy=np.full((count, 1), 100.0, dtype=np.float32),
        partner_group_match=np.zeros((count, 1), dtype=bool),
        partner_mask=np.ones((count, 1), dtype=bool),
    )
    return policy.decide(
        active=rows,
        stable_ids=entity_ids,
        energy=np.asarray(ratios, dtype=np.float32) * np.float32(100.0),
        integrity=np.ones(count, dtype=np.float32),
        fertility=np.ones(count, dtype=np.float32),
        genotype=genotype,
        memory=np.zeros((count, 4), dtype=np.float32),
        local_resources=np.zeros((count, 4), dtype=np.float32),
        resource_gradient=(np.zeros(count, dtype=np.float32), np.zeros(count, dtype=np.float32)),
        danger_gradient=(np.zeros(count, dtype=np.float32), np.zeros(count, dtype=np.float32)),
        group_direction=(np.zeros(count, dtype=np.float32), np.zeros(count, dtype=np.float32)),
        partners=np.roll(rows, -1).reshape(count, 1).astype(np.int32),
        info=info,
        run_seed=int(seed),
        tick=int(tick),
        subject_vm_potentials=potentials,
        position_x=np.zeros(count, dtype=np.float32),
        position_y=np.zeros(count, dtype=np.float32),
        capture_categorical_sampling_trace=True,
    )


def _objective_batch(
    runtime: SubjectVMRuntime,
    *,
    seed: int,
    arm: str,
    tick: int,
    actions: np.ndarray,
    probabilities: np.ndarray,
    fact_value: float,
) -> SubjectVMObjectiveEventBatch:
    storage = runtime.storage
    assert storage is not None
    rows = np.arange(actions.size, dtype=np.int32)
    prefix = int.from_bytes(hashlib.sha256(f"SG29|event|{seed}|{arm}".encode()).digest()[:4], "big")
    event_ids = np.uint64(prefix) * np.uint64(1_000_000) + np.arange(1, rows.size + 1, dtype=np.uint64)
    return SubjectVMObjectiveEventBatch(
        tick=int(tick),
        rows=rows,
        event_ids=event_ids,
        entity_ids=storage.owner_entity_id[rows].copy(),
        subject_ids=storage.owner_subject_id[rows].copy(),
        action_ids=np.asarray(actions, dtype=np.int16),
        target_subject_ids=np.zeros(rows.size, dtype=np.uint64),
        success=np.ones(rows.size, dtype=bool),
        failure_reason=np.zeros(rows.size, dtype=np.uint8),
        sampled_probability=np.asarray(probabilities, dtype=np.float32),
        objective_delta=np.zeros((rows.size, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32),
        resolution_resource_delta=np.zeros((rows.size, 4), dtype=np.float32),
        resolution_internal_resource_delta=np.zeros((rows.size, 4), dtype=np.float32),
        resolution_energy_cost=np.full(rows.size, np.float32(fact_value), dtype=np.float32),
    )


def _fresh_evaluation_probabilities(
    *,
    svm: Any,
    cfg: Any,
    seed: int,
    p: Parameters,
    entity_ids: np.ndarray,
    subject_ids: np.ndarray,
    ratios: np.ndarray,
    learned_delta: np.ndarray,
    fact_path_cut: bool,
) -> np.ndarray:
    rows = np.arange(p.subjects, dtype=np.int32)
    probe = SubjectVMRuntime.initialize(
        svm,
        entity_capacity=p.subjects,
        active_rows=rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    _configure_graph(probe, rows, p, fact_path_cut=fact_path_cut)
    storage = probe.storage
    assert storage is not None
    storage.edge_learned_forward_gate_delta[rows, :4] = np.asarray(learned_delta, dtype=np.float32)
    storage.node_state[rows] = np.float32(0.0)
    activation = probe.activate(
        rows=rows,
        input_values=_objective_inputs(ratios),
        tick=20,
        output_width=len(Action),
        contribution_trace_rows=rows,
    )
    decision = _policy_decision(
        cfg, probe, rows, entity_ids, ratios,
        seed=seed, tick=20, potentials=activation.action_potentials,
    )
    return _softmax(np.asarray(decision.logits), float(cfg.policy.temperature))


def _delta_sha256(values: np.ndarray) -> str:
    return hashlib.sha256(np.asarray(values, dtype=np.float32).tobytes(order="C")).hexdigest()


def _run_arm(base: Any, *, seed: int, arm: str, p: Parameters) -> dict[str, Any]:
    fact_path_cut = arm == "fact-path-cut"
    context_cut = arm == "context-input-cut"
    write_cut = arm == "plasticity-write-cut"
    svm = _subject_vm(base, p, seed)
    cfg = replace(
        base,
        run=replace(base.run, seed=int(seed)),
        policy=replace(base.policy, temperature=1.0),
        subject_vm=svm,
    )
    rows = np.arange(p.subjects, dtype=np.int32)
    entity_ids = np.arange(seed * 1_000 + 1, seed * 1_000 + 1 + p.subjects, dtype=np.uint64)
    subject_ids = np.arange(seed * 10_000 + 1, seed * 10_000 + 1 + p.subjects, dtype=np.uint64)
    ratios = _context_ratios(seed, entity_ids, p)
    runtime = SubjectVMRuntime.initialize(
        svm,
        entity_capacity=p.subjects,
        active_rows=rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    _configure_graph(runtime, rows, p, fact_path_cut=fact_path_cut)
    storage = runtime.storage
    assert storage is not None

    storage.node_state[rows] = np.float32(0.0)
    activation = runtime.activate(
        rows=rows,
        input_values=_objective_inputs(ratios),
        tick=10,
        output_width=len(Action),
        contribution_trace_rows=rows,
    )
    decision = _policy_decision(
        cfg, runtime, rows, entity_ids, ratios,
        seed=seed, tick=10, potentials=activation.action_potentials,
    )
    action_mask = np.asarray(decision.action_mask, dtype=bool)
    sampled = np.asarray(decision.action, dtype=np.int16)
    pre_probs = _softmax(np.asarray(decision.logits), float(cfg.policy.temperature))
    runtime.commit_policy_decision_eligibility(
        rows=rows,
        sampled_actions=sampled,
        logits=np.asarray(decision.logits, dtype=np.float32),
        action_mask=action_mask,
        temperature=float(cfg.policy.temperature),
        tick=10,
    )
    runtime.commit_objective_events(
        _objective_batch(
            runtime,
            seed=seed,
            arm=arm,
            tick=10,
            actions=sampled,
            probabilities=np.asarray(decision.probability, dtype=np.float32),
            fact_value=p.objective_energy_cost_fact,
        )
    )

    before = storage.edge_learned_forward_gate_delta[rows, :4].copy()
    feedback_ratios = np.full(p.subjects, np.float32(p.context_cut_value), dtype=np.float32) if context_cut else ratios
    storage.node_state[rows] = np.float32(0.0)
    feedback_activation = runtime.activate(
        rows=rows,
        input_values=_objective_inputs(feedback_ratios),
        tick=11,
        output_width=len(Action),
        contribution_trace_rows=rows,
    )
    plasticity = feedback_activation.feedback_plasticity
    if plasticity is None:
        raise RuntimeError("SG-29 expected ordinary feedback plasticity")
    raw_delta = storage.edge_learned_forward_gate_delta[rows, :4].astype(np.float32) - before.astype(np.float32)
    if write_cut:
        storage.edge_learned_forward_gate_delta[rows, :4] = before
    retained_delta = storage.edge_learned_forward_gate_delta[rows, :4].astype(np.float32)

    same_probs = _fresh_evaluation_probabilities(
        svm=svm, cfg=cfg, seed=seed, p=p,
        entity_ids=entity_ids, subject_ids=subject_ids,
        ratios=ratios, learned_delta=retained_delta,
        fact_path_cut=fact_path_cut,
    )
    opposite_ratios = np.where(
        ratios < np.float32(p.context_cut_value),
        np.float32(p.high_context),
        np.float32(p.low_context),
    ).astype(np.float32)
    opposite_probs = _fresh_evaluation_probabilities(
        svm=svm, cfg=cfg, seed=seed, p=p,
        entity_ids=entity_ids, subject_ids=subject_ids,
        ratios=opposite_ratios, learned_delta=retained_delta,
        fact_path_cut=fact_path_cut,
    )

    index = np.arange(p.subjects, dtype=np.int32)
    pair = np.isin(sampled, np.asarray([ACTION_A, ACTION_B], dtype=np.int16))
    low = ratios < np.float32(p.context_cut_value)
    high = ratios > np.float32(p.context_cut_value)
    selected_pre = pre_probs[index, sampled]
    selected_same = same_probs[index, sampled]
    selected_opposite = opposite_probs[index, sampled]
    same_delta = selected_same - selected_pre
    opposite_delta = selected_opposite - selected_pre

    def _range(mask: np.ndarray, values: np.ndarray) -> dict[str, float | int]:
        selected_values = np.asarray(values[mask], dtype=np.float64)
        return {
            "count": int(selected_values.size),
            "min": float(np.min(selected_values)) if selected_values.size else 0.0,
            "max": float(np.max(selected_values)) if selected_values.size else 0.0,
            "mean": float(np.mean(selected_values)) if selected_values.size else 0.0,
        }

    modulation = np.asarray(plasticity.modulation, dtype=np.float64)
    return {
        "schema": ARM_SCHEMA,
        "seed": int(seed),
        "arm": arm,
        "subjects": int(p.subjects),
        "objective_fact_coordinate": "resolution_energy_cost",
        "objective_fact_value_all_rows": float(p.objective_energy_cost_fact),
        "objective_fact_encodes_good_bad": False,
        "context_port": "body-energy-ratio",
        "context_values": {"low": p.low_context, "high": p.high_context},
        "balanced_context_counts": {"low": int(np.count_nonzero(low)), "high": int(np.count_nonzero(high))},
        "subject_path_uses_context_sign_helper": False,
        "subject_path_uses_correct_action": False,
        "subject_path_uses_outcome_selector": False,
        "controlled_graph_fixture_is_evolved_value_claim": False,
        "all_eight_actions_available": bool(np.all(action_mask)),
        "sampled_actions": sampled.astype(int).tolist(),
        "initial_logits_sha256": hashlib.sha256(np.asarray(decision.logits, dtype=np.float32).tobytes()).hexdigest(),
        "pair_action_exposure_fraction": float(np.mean(pair, dtype=np.float64)),
        "pair_action_exposure_count": int(np.count_nonzero(pair)),
        "feedback_routed_rows": int(np.count_nonzero(plasticity.feedback_routed)),
        "modulation_nonzero_rows": int(np.count_nonzero(modulation)),
        "modulation_abs_max": float(np.max(np.abs(modulation))) if modulation.size else 0.0,
        "low_modulation": _range(low, modulation),
        "high_modulation": _range(high, modulation),
        "raw_learned_edge_delta_l1": float(np.sum(np.abs(raw_delta), dtype=np.float64)),
        "raw_learned_edge_delta_sha256": _delta_sha256(raw_delta),
        "retained_learned_edge_delta_l1": float(np.sum(np.abs(retained_delta), dtype=np.float64)),
        "retained_learned_edge_delta_sha256": _delta_sha256(retained_delta),
        "plasticity_updated_targets": int(plasticity.total_updated_targets),
        "plasticity_cost_units": int(plasticity.total_cost_units),
        "same_context_selected_probability_delta_low_pair": _range(low & pair, same_delta),
        "same_context_selected_probability_delta_high_pair": _range(high & pair, same_delta),
        "opposite_context_selected_probability_delta_pair": _range(pair, opposite_delta),
        "post_same_selected_probability_delta_abs_max": float(np.max(np.abs(same_delta))) if same_delta.size else 0.0,
        "post_opposite_selected_probability_delta_abs_max": float(np.max(np.abs(opposite_delta))) if opposite_delta.size else 0.0,
    }


def _run_seed(job: tuple[str, int, Parameters]) -> dict[str, Any]:
    config, seed, p = job
    base = load_config(config)
    return {arm: _run_arm(base, seed=int(seed), arm=arm, p=p) for arm in ARMS}


def _source_assessment(seed: int, arms: dict[str, dict[str, Any]], p: Parameters) -> dict[str, Any]:
    intact = arms["intact"]
    context_cut = arms["context-input-cut"]
    fact_cut = arms["fact-path-cut"]
    write_cut = arms["plasticity-write-cut"]
    tol = float(p.exact_tolerance)
    initial_identity_exact = bool(
        len({arm["initial_logits_sha256"] for arm in arms.values()}) == 1
        and all(arm["sampled_actions"] == intact["sampled_actions"] for arm in arms.values())
    )
    balanced = all(arm["balanced_context_counts"] == {"low": p.subjects // 2, "high": p.subjects // 2} for arm in arms.values())
    path_boundary = all(
        arm["all_eight_actions_available"]
        and not arm["subject_path_uses_context_sign_helper"]
        and not arm["subject_path_uses_correct_action"]
        and not arm["subject_path_uses_outcome_selector"]
        and arm["objective_fact_value_all_rows"] == p.objective_energy_cost_fact
        for arm in arms.values()
    )
    exposure = all(arm["pair_action_exposure_fraction"] >= p.pair_action_exposure_floor for arm in arms.values())
    intact_modulation = bool(
        abs(float(intact["low_modulation"]["min"]) + 1.0) <= tol
        and abs(float(intact["low_modulation"]["max"]) + 1.0) <= tol
        and abs(float(intact["high_modulation"]["min"]) - 1.0) <= tol
        and abs(float(intact["high_modulation"]["max"]) - 1.0) <= tol
        and intact["feedback_routed_rows"] == p.subjects
    )
    controls_silent = bool(
        context_cut["modulation_abs_max"] <= tol
        and fact_cut["modulation_abs_max"] <= tol
        and context_cut["raw_learned_edge_delta_l1"] <= tol
        and fact_cut["raw_learned_edge_delta_l1"] <= tol
        and context_cut["post_same_selected_probability_delta_abs_max"] <= tol
        and fact_cut["post_same_selected_probability_delta_abs_max"] <= tol
    )
    write_cut_exact = bool(
        write_cut["raw_learned_edge_delta_sha256"] == intact["raw_learned_edge_delta_sha256"]
        and abs(write_cut["retained_learned_edge_delta_l1"]) <= tol
        and write_cut["post_same_selected_probability_delta_abs_max"] <= tol
        and write_cut["post_opposite_selected_probability_delta_abs_max"] <= tol
    )
    behavior_direction = bool(
        int(intact["same_context_selected_probability_delta_low_pair"]["count"]) > 0
        and int(intact["same_context_selected_probability_delta_high_pair"]["count"]) > 0
        and float(intact["same_context_selected_probability_delta_low_pair"]["max"]) < -tol
        and float(intact["same_context_selected_probability_delta_high_pair"]["min"]) > tol
        and float(intact["opposite_context_selected_probability_delta_pair"]["max"]) <= tol
        and float(intact["opposite_context_selected_probability_delta_pair"]["min"]) >= -tol
        and intact["raw_learned_edge_delta_l1"] > tol
    )
    qualified = bool(
        initial_identity_exact
        and balanced
        and path_boundary
        and exposure
        and intact_modulation
        and controls_silent
        and write_cut_exact
        and behavior_direction
    )
    return {
        "seed": int(seed),
        "qualified": qualified,
        "initial_identity_exact": initial_identity_exact,
        "balanced_contexts": balanced,
        "subject_path_boundary_healthy": path_boundary,
        "pair_action_exposure_qualified": exposure,
        "intact_context_conditioned_modulation_qualified": intact_modulation,
        "context_and_fact_controls_silent": controls_silent,
        "write_cut_exact_after_equal_update": write_cut_exact,
        "context_localized_future_behavior_qualified": behavior_direction,
    }


def assess(report: dict[str, Any]) -> dict[str, Any]:
    raw = dict(report["parameters"])
    raw["seeds"] = tuple(int(v) for v in raw["seeds"])
    p = Parameters(**raw)
    p.validate()
    sources = []
    for source in report["sources"]:
        sources.append(_source_assessment(int(source["seed"]), source["arms"], p))
    qualified_count = sum(bool(source["qualified"]) for source in sources)
    qualified = qualified_count == len(sources) == len(p.seeds)
    return {
        "schema": ASSESSMENT_SCHEMA,
        "status": (
            "QUALIFIED-CONTEXT-CONDITIONED-GRAPH-OWNED-VALUE-INTERPRETATION-COMPONENT"
            if qualified
            else "NOT-QUALIFIED-CONTEXT-CONDITIONED-GRAPH-OWNED-VALUE-INTERPRETATION-COMPONENT"
        ),
        "formal": True,
        "source_count": len(sources),
        "qualified_source_count": qualified_count,
        "qualified": bool(qualified),
        "sources": sources,
        "claim_scope": (
            "Existing unified Subject Graph computation can make the same Objective-Fact produce context-dependent graph-owned modulation, route that modulation through existing sampled-policy eligibility/plasticity, and produce context-localized later Action-probability changes. The controlled graph mapping is not an evolved value system."
            if qualified else None
        ),
        "evolved_context_value_qualified": False,
        "designer_reward_used": False,
        "correct_action_used_in_subject_path": False,
    }


def verify_target(target_path: str | Path) -> tuple[Parameters, dict[str, Any]]:
    path = Path(target_path).resolve()
    target = json.loads(path.read_text(encoding="utf-8"))
    if target.get("schema") != TARGET_SCHEMA or target.get("status") != "PREREGISTERED":
        raise ValueError("SG-29 target is not a preregistered compatible target")
    source_path = Path(__file__).resolve()
    config_path = Path(BASE_CONFIG).resolve()
    if target.get("experiment_source_sha256") != _sha256_file(source_path):
        raise ValueError("SG-29 experiment source does not match preregistered target")
    if target.get("config_file") != config_path.name or target.get("config_file_sha256") != _sha256_file(config_path):
        raise ValueError("SG-29 config does not match preregistered target")
    raw = dict(target["parameters"])
    raw["seeds"] = tuple(int(v) for v in target["formal_seeds"])
    p = Parameters(**raw)
    p.validate()
    return p, {
        "target_file": path.name,
        "target_file_sha256": _sha256_file(path),
        "target_schema": TARGET_SCHEMA,
    }


def run_formal(
    *,
    target_path: str | Path,
    output: str | Path,
    max_workers: int,
    overwrite: bool = False,
) -> dict[str, Any]:
    p, target_identity = verify_target(target_path)
    if not 1 <= int(max_workers) <= len(p.seeds):
        raise ValueError("SG-29 max_workers must be within formal source count")
    root = Path(output).resolve()
    if root.exists():
        if not overwrite:
            raise FileExistsError(root)
        import shutil
        shutil.rmtree(root)
    root.mkdir(parents=True)
    jobs = [(str(Path(BASE_CONFIG).resolve()), int(seed), p) for seed in p.seeds]
    if int(max_workers) == 1:
        grouped = [_run_seed(job) for job in jobs]
    else:
        with ProcessPoolExecutor(
            max_workers=min(int(max_workers), len(jobs)),
            mp_context=mp.get_context("spawn"),
        ) as pool:
            grouped = list(pool.map(_run_seed, jobs))
    sources = [{"seed": int(seed), "arms": arms} for seed, arms in zip(p.seeds, grouped, strict=True)]
    report = {
        "schema": STUDY_SCHEMA,
        "project_version": __version__,
        "formal": True,
        "config": Path(BASE_CONFIG).name,
        "config_file_sha256": _sha256_file(Path(BASE_CONFIG)),
        "parameters": asdict(p),
        "preregistered_target": target_identity,
        "arms": list(ARMS),
        "sources": sources,
        "shared_runtime_changed": False,
        "observer_output_enters_subject_path": False,
        "controlled_graph_fixture_is_evolved_value_claim": False,
        "execution": {"max_workers": int(max_workers)},
    }
    report["study_sha256"] = _canonical_sha256(report)
    assessment = assess(report)
    _write_json(root / "sg29_formal_report.json", report)
    _write_json(root / "sg29_formal_assessment.json", assessment)
    return {"report": report, "assessment": assessment}


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("verify-target")
    verify.add_argument("--target", required=True)
    formal = sub.add_parser("formal")
    formal.add_argument("--target", required=True)
    formal.add_argument("--output", required=True)
    formal.add_argument("--max-workers", type=int, required=True)
    formal.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    if args.command == "verify-target":
        p, identity = verify_target(args.target)
        print(json.dumps({"parameters": asdict(p), "target": identity}, ensure_ascii=False, indent=2))
        return
    result = run_formal(
        target_path=args.target,
        output=args.output,
        max_workers=int(args.max_workers),
        overwrite=bool(args.overwrite),
    )
    print(json.dumps(result["assessment"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
