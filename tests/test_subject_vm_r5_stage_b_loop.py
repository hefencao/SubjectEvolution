"""SUBJECT-NN-R5 stage-b sim-level credit-consumption loop mechanism tests.

Verifies the closed loop through public runtime APIs only: graph-produced
candidates (E2 route) are evaluated pre-mask (R3), a viable candidate is
executed as ordinary fixture physics whose ObjectiveEvent is committed to the
runtime, the settled event is reduced to the E4 binary sign-consistency fact,
written into the E3 emission carrier, staged once, and consumed by the E5-gated
existing plasticity owner on the next same-row activation with learned deltas
confined to the captured net support.  No reward scalar, correct label or
residual-as-value enters any subject path.
"""
from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))

from se.subject_vm import (
    OBJECTIVE_EVENT_DELTA_NAMES,
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMObjectiveEventBatch,
    SubjectVMRecallRequestEmissionConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMSettlementFact,
    SubjectVMThoughtEventConfig,
    SubjectVMThoughtEventRecallConfig,
    SubjectVMTraceConfig,
    apply_matched_settlement_credit,
    bind_settlement_to_emission,
    evaluate_action_candidates,
    subject_vm_candidate_residual_feedback_start,
)
from se.subject_vm.storage import ACTIVATION_PHASE_MASK, LOCAL_ELIGIBILITY_FLAG

TOKEN_WIDTH = 24
ACTION_PORTS = tuple(range(8, 16))
ARGUMENT_PORTS = (16, 17, 18)
INTENT_A = 0
INTENT_B = 1
DEMAND = 0.5
SUPPLY_A = 0.15
SUPPLY_B = 0.90

N_SEL, N_LEARN, N_A, N_B, N_MOD, N_ARG = range(6)


def _regions():
    from se.subject_vm import SUBJECT_VM_REGION_NAMES

    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=3, edge_capacity=3, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _config():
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
            candidate_action_token_ports=ACTION_PORTS,
            candidate_argument_token_ports=ARGUMENT_PORTS,
            emission_credit_capture_enabled=True,
        ),
        trace=SubjectVMTraceConfig(
            schema=SUBJECT_VM_TRACE_SCHEMA,
            event_schema=SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
            token_width=TOKEN_WIDTH,
            token_clip=8.0,
            capacity_per_subject=8,
            retention_ticks=64,
        ),
        eligibility=SubjectVMEligibilityConfig(
            schema=SUBJECT_VM_ELIGIBILITY_SCHEMA,
            decay=0.9,
            clip=8.0,
            max_age_ticks=32,
        ),
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
            enabled=True,
            fact_clip=4.0,
            max_ingress_paths=2,
            candidate_residual_schema=SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
            candidate_residual_clip=4.0,
        ),
        feedback_plasticity=SubjectVMFeedbackPlasticityConfig(
            schema=SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
            enabled=True,
            modulation_clip=1.0,
            step_scale=0.5,
            node_bias_delta_clip=0.5,
            edge_forward_gate_delta_clip=0.5,
            node_bias_bound=2.0,
            edge_forward_gate_bound=4.0,
            max_l1_delta_per_tick=16.0,
            modulation_readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
            emission_carrier_consumption_enabled=True,
        ),
        thought_event=SubjectVMThoughtEventConfig(
            schema=SUBJECT_VM_THOUGHT_EVENT_SCHEMA,
            enabled=True,
            capacity_per_subject=8,
            max_parent_count=2,
            retention_ticks=64,
            recall=SubjectVMThoughtEventRecallConfig(
                schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_SCHEMA,
                enabled=True,
                request_emission=SubjectVMRecallRequestEmissionConfig(
                    enabled=True,
                    schema=SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
                    query_token_ports=(20,),
                ),
            ),
        ),
    )


def _runtime(binding: bool = False):
    cfg = _config()
    if binding:
        cfg = replace(
            cfg,
            feedback_plasticity=replace(
                cfg.feedback_plasticity,
                emission_credit_binding_enabled=True,
            ),
        )
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([11], dtype=np.uint64),
        subject_ids=np.asarray([101], dtype=np.uint64),
    )
    storage = runtime.storage

    def express(node, *, bias, trace_port=-1, elig=False, mod_gate=False, phase=0):
        storage.node_expressed[0, node] = True
        storage.node_operator_id[0, node] = OP_LINEAR
        storage.node_activation_period[0, node] = np.uint16(1)
        storage.node_activation_phase[0, node] = phase
        storage.node_bias[0, node] = np.float32(bias)
        if trace_port >= 0:
            storage.node_trace_port[0, node] = np.int16(trace_port)
            storage.node_trace_gate[0, node] = np.float32(1.0)
        if elig:
            storage.node_plasticity_flags[0, node] |= LOCAL_ELIGIBILITY_FLAG
            storage.node_eligibility_gate[0, node] = np.float32(1.0)
        if mod_gate:
            storage.node_modulation_gate[0, node] = np.float32(1.0)

    r_coord = subject_vm_candidate_residual_feedback_start(
        runtime.cfg.feedback_ingress
    ) + 2

    express(N_SEL, bias=0.20, phase=0)
    storage.node_feedback_port[0, N_SEL] = np.int16(r_coord)
    storage.node_feedback_gate[0, N_SEL] = np.float32(1.0)
    express(N_LEARN, bias=0.03, elig=True, phase=1)
    express(N_A, bias=0.02, trace_port=ACTION_PORTS[INTENT_A], phase=2)
    express(N_B, bias=-0.01, trace_port=ACTION_PORTS[INTENT_B], elig=True, phase=2)
    express(N_MOD, bias=0.0, elig=True, mod_gate=True, phase=3)
    storage.node_feedback_port[0, N_MOD] = np.int16(len(ACTION_PORTS))
    storage.node_feedback_gate[0, N_MOD] = np.float32(1.0)
    express(N_ARG, bias=0.50, trace_port=ARGUMENT_PORTS[0])

    def edge(src, dst, gate):
        free = int(np.flatnonzero(~storage.edge_expressed[0])[0])
        storage.edge_expressed[0, free] = True
        storage.edge_source[0, free] = src
        storage.edge_target[0, free] = dst
        storage.edge_delay[0, free] = 0
        storage.edge_forward_gate[0, free] = np.float32(gate)
        storage.edge_bandwidth[0, free] = np.float32(8.0)
        storage.edge_phase_mask[0, free] = ACTIVATION_PHASE_MASK

    edge(N_SEL, N_LEARN, -1.0)
    edge(N_LEARN, N_A, -1.0)
    edge(N_LEARN, N_B, 0.5)
    storage.validate_internal()
    return runtime


def _activate(runtime, tick):
    result = runtime.activate(
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=tick,
        output_width=8,
    )
    candidates = runtime.last_emitted_action_candidates
    runtime.discard_pending_activation_metadata()
    return result, candidates


def _settle(runtime, *, tick, event_id, residual_batch):
    delta = float(residual_batch.residuals[0])
    objective = np.zeros((1, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32)
    objective[0, 0] = np.float32(delta)
    candidates = runtime.last_emitted_action_candidates
    runtime.commit_objective_events(
        SubjectVMObjectiveEventBatch(
            tick=int(tick),
            rows=np.asarray([0], dtype=np.int32),
            event_ids=np.asarray([event_id], dtype=np.uint64),
            entity_ids=runtime.storage.owner_entity_id[[0]].copy(),
            subject_ids=runtime.storage.owner_subject_id[[0]].copy(),
            action_ids=np.asarray(candidates.action_ids, dtype=np.int16).copy(),
            target_subject_ids=np.asarray([0], dtype=np.uint64),
            success=np.asarray([True], dtype=bool),
            failure_reason=np.asarray([0], dtype=np.uint8),
            sampled_probability=np.asarray([1.0], dtype=np.float32),
            objective_delta=objective,
            resolution_resource_delta=np.zeros((1, 4), dtype=np.float32),
            resolution_internal_resource_delta=np.zeros((1, 4), dtype=np.float32),
            resolution_energy_cost=np.zeros(1, dtype=np.float32),
        )
    )
    snapshots = runtime.last_emission_credit_snapshots
    binding = bind_settlement_to_emission(
        candidates=candidates,
        settlement=SubjectVMSettlementFact(
            row=0,
            target_entity_id=int(runtime.storage.owner_entity_id[0]),
            argument_coordinate=int(candidates.argument_coordinates[0, 0]),
            signed_delta=float(delta),
        ),
        row_world_entity_ids=runtime.storage.owner_entity_id[
            np.asarray(candidates.rows, dtype=np.int32)
        ].copy(),
        emitted_residuals=np.asarray(residual_batch.residuals, dtype=np.float32),
    )
    assert binding.matched_index >= 0 and binding.score == 1.0
    apply_matched_settlement_credit(
        runtime.storage,
        snapshots=snapshots,
        candidates=candidates,
        result=binding,
        emitted_residuals=np.asarray(residual_batch.residuals, dtype=np.float32),
        settled_signed_delta=float(delta),
    )
    runtime.stage_emission_carriers(snapshots)
    return snapshots


def _run_episode(runtime, *, ep, supply_b=SUPPLY_B):
    """Return the ordinal at which a viable candidate executed (None if not)."""
    for step in (1, 2):
        tick = ep * 10 + step
        _, candidates = _activate(runtime, tick)
        if candidates is None or candidates.rows.size == 0:
            continue
        intent = int(candidates.action_ids[0])
        supply = SUPPLY_A if intent == INTENT_A else supply_b
        residual_batch = evaluate_action_candidates(
            candidates, supply=[supply], demand=[DEMAND]
        )
        if not bool(residual_batch.feasible[0]):
            runtime.stage_candidate_residuals(residual_batch)
        else:
            _settle(runtime, tick=tick + 1, event_id=9000 + ep * 10 + step, residual_batch=residual_batch)
            runtime.clear_staged_candidate_residuals()
            return step
    return None


def test_loop_consumes_staged_carrier_with_confined_support() -> None:
    runtime = _runtime()
    assert _run_episode(runtime, ep=0) == 2  # deep chain: A fails, B executes

    # The staged emission carrier confines the next same-row activation's
    # plasticity updates to the captured net support.
    staged = runtime._staged_emission_carriers
    assert staged is not None and staged.size == 1
    support = set(np.flatnonzero(staged.net_node_eligibility[0]).tolist())
    assert support, "emission carrier must capture a nonzero net support"

    before = runtime.storage.node_learned_bias_delta.copy()
    result, _ = _activate(runtime, 11)
    after = runtime.storage.node_learned_bias_delta
    changed = np.flatnonzero((after - before)[0])
    assert result.feedback_plasticity is not None
    assert int(result.feedback_plasticity.total_updated_targets) > 0
    assert set(changed.tolist()) <= support
    assert runtime._staged_emission_carriers is None  # one-shot consumption


def test_training_compresses_deep_chain_and_holds_held_out() -> None:
    runtime = _runtime()
    ordinals = [_run_episode(runtime, ep=ep) for ep in range(12)]
    deep_start = sum(1 for value in ordinals if value == 2)
    compressed_after = [value for value in ordinals if value is not None and deep_start > 0][deep_start:] if deep_start else []
    assert all(value == 1 for value in compressed_after), ordinals
    probe = _run_episode(runtime, ep=len(ordinals) + 1)
    assert probe == 1  # held-out completion at the compressed depth
