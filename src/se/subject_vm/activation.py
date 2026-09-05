"""Deterministic CPU reference executor for Subject VM activation.

Stage 3A adds a graph-produced continuous token readout. Stage 3B-1 may leave
short-lived local eligibility on graph-selected executed nodes and transmitted
edges. The executor does not retain a persistent node/edge path, assign event
value, update parameters, feed eligibility into the same action, or consume
random numbers.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

import numpy as np

from .activation_contribution import (
    SubjectVMActivationContributionBatch,
)
from .config import (
    SUBJECT_VM_FEEDBACK_EVENT_WIDTH,
    SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH,
    SUBJECT_VM_INTERACTION_EVENT_ROUTING_PERMUTATION_INVARIANT_SUM_SCHEMA,
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
    subject_vm_feedback_event_width,
    subject_vm_input_port_width,
    subject_vm_recall_input_width,
)
from .binding import (
    SubjectVMTargetCandidateBatch,
    snapshot_pre_activation_target_candidates,
)
from .feedback_plasticity import (
    SubjectVMFeedbackPlasticityBatch,
    apply_distributed_feedback_plasticity,
)
from .eligibility import (
    SubjectVMLocalEligibilityUsage,
    advance_local_eligibility,
    mark_edge_eligibility,
    mark_node_eligibility,
)
from .recall_request import (
    SubjectVMCognitionOperationBatch,
    SubjectVMThoughtEventRecallRequest,
    emit_graph_token_cognition_operation,
    emit_graph_token_recall_request,
)
from .storage import ACTIVATION_PHASE_MASK, SubjectVMStorage
from .trace import SubjectVMThoughtTokenBatch

OP_LINEAR = 0
OP_TANH = 1
OP_RETAINED_LINEAR = 2
OP_RETAINED_TANH = 3


@dataclass(frozen=True)
class SubjectVMActivationUsage:
    tick: int
    active_rows: int
    structural_nodes: int
    structural_edges: int
    executed_nodes: int
    transmitted_edges: int
    cross_region_transmissions: int
    output_contributions: int
    token_contributions: int
    recall_ingress_contributions: int
    feedback_ingress_contributions: int
    retained_state_values: int


@dataclass(frozen=True)
class SubjectVMPolicyCausalTraceBatch:
    """Ephemeral same-tick Jacobian tape for a later sampled policy event.

    This tape contains only derivatives of the already executed SubjectVM graph.
    It is neither serialized nor inherited and contains no sampled Action, world
    outcome, feedback, reward/value, or phase/event identity.
    """

    tick: int
    rows: np.ndarray
    node_execution_rank: np.ndarray
    node_local_derivative: np.ndarray
    edge_transmitted: np.ndarray
    edge_gate_derivative: np.ndarray
    edge_source_derivative: np.ndarray
    output_clip_derivative: np.ndarray


@dataclass(frozen=True)
class SubjectVMActivationResult:
    action_potentials: np.ndarray
    usage: SubjectVMActivationUsage
    thought_tokens: SubjectVMThoughtTokenBatch | None = None
    emitted_cognition_operation: SubjectVMCognitionOperationBatch | None = None
    emitted_recall_request: SubjectVMThoughtEventRecallRequest | None = None
    eligibility_usage: SubjectVMLocalEligibilityUsage | None = None
    target_candidates: SubjectVMTargetCandidateBatch | None = None
    contribution_trace: SubjectVMActivationContributionBatch | None = None
    feedback_plasticity: SubjectVMFeedbackPlasticityBatch | None = None
    policy_causal_trace: SubjectVMPolicyCausalTraceBatch | None = None


def _feedback_port_value(
    storage: SubjectVMStorage,
    feedback_row: np.ndarray,
    feedback_port: int,
) -> float:
    """Resolve a hereditary feedback port without selecting an interaction event.

    In permutation-invariant interaction routing mode, any positional interaction
    port names only the low-semantic carrier coordinate (presence or signed delta).
    The port therefore reads the sum of that coordinate across every delivered
    all-event slot.  The reception owner still preserves every event and the raw
    feedback vector still stores every slot; only the hereditary route interpretation
    stops depending on arbitrary within-batch slot position.
    """
    port = int(feedback_port)
    cfg = storage.cfg.feedback_ingress
    slots = int(cfg.interaction_event_slots)
    start = int(SUBJECT_VM_FEEDBACK_EVENT_WIDTH)
    stop = start + slots * int(SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH)
    if (
        slots > 0
        and cfg.interaction_event_routing_schema
        == SUBJECT_VM_INTERACTION_EVENT_ROUTING_PERMUTATION_INVARIANT_SUM_SCHEMA
        and start <= port < stop
    ):
        coordinate = (port - start) % int(SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH)
        values = feedback_row[
            start + coordinate : stop : int(SUBJECT_VM_INTERACTION_EVENT_CARRIER_WIDTH)
        ]
        return float(np.sum(values, dtype=np.float64))
    return float(feedback_row[port])


def _operator_values(
    operator_id: int,
    accumulator: float,
    previous: float,
    retention: float,
    clip: float,
) -> tuple[float, float, float]:
    if operator_id == OP_LINEAR:
        argument = accumulator
        transformed = argument
    elif operator_id == OP_TANH:
        argument = accumulator
        transformed = clip * np.tanh(argument / clip)
    elif operator_id == OP_RETAINED_LINEAR:
        argument = retention * previous + accumulator
        transformed = argument
    elif operator_id == OP_RETAINED_TANH:
        argument = retention * previous + accumulator
        transformed = clip * np.tanh(argument / clip)
    else:
        raise ValueError(f"unsupported Subject VM operator ID: {operator_id}")
    value = float(np.clip(transformed, -clip, clip))
    return float(argument), float(transformed), value


def _operator_output(
    operator_id: int,
    accumulator: float,
    previous: float,
    retention: float,
    clip: float,
) -> float:
    return _operator_values(
        operator_id, accumulator, previous, retention, clip
    )[2]


def execute_activation(
    storage: SubjectVMStorage,
    *,
    rows: np.ndarray,
    input_values: np.ndarray,
    tick: int,
    output_width: int,
    contribution_trace_rows: np.ndarray | None = None,
    temporary_write_lineage_by_row: dict[int, list[dict[str, Any]]] | None = None,
    recalled_tokens: np.ndarray | None = None,
    recalled_event_ids: np.ndarray | None = None,
    recalled_event_ticks: np.ndarray | None = None,
    recall_content_mode: str | None = None,
    feedback_values: np.ndarray | None = None,
    feedback_event_ids: np.ndarray | None = None,
    feedback_event_ticks: np.ndarray | None = None,
    recalled_prediction_error_event_ids: np.ndarray | None = None,
    recalled_prediction_error_event_ticks: np.ndarray | None = None,
    cognition_ordinal: int = 1,
    enable_learning_writes: bool = True,
    enable_eligibility_writes: bool | None = None,
    enable_feedback_plasticity_writes: bool | None = None,
    emission_support_node: np.ndarray | None = None,
    emission_support_edge: np.ndarray | None = None,
    ownership_plan_by_row: Mapping[int, Any] | None = None,
) -> SubjectVMActivationResult:
    """Execute bounded activation and optional graph-defined token readout."""
    eligibility_writes = (
        bool(enable_learning_writes)
        if enable_eligibility_writes is None
        else bool(enable_eligibility_writes)
    )
    feedback_plasticity_writes = (
        bool(enable_learning_writes)
        if enable_feedback_plasticity_writes is None
        else bool(enable_feedback_plasticity_writes)
    )
    normalized_rows = storage._rows(rows)
    owner_plans = {} if ownership_plan_by_row is None else dict(ownership_plan_by_row)
    if owner_plans and set(owner_plans) != set(int(row) for row in normalized_rows.tolist()):
        raise ValueError("subject_vm ownership plan rows must exactly match activation rows")
    inputs = np.asarray(input_values, dtype=np.float32)
    if inputs.ndim != 2 or inputs.shape[0] != normalized_rows.size:
        raise ValueError("subject_vm input batch must align with active rows")
    if inputs.shape[1] != subject_vm_input_port_width(storage.cfg.activation):
        raise ValueError("subject_vm input batch does not match approved port width")
    if output_width != 8:
        raise ValueError("subject_vm output width does not match approved action ports")
    if np.any(~np.isfinite(inputs)):
        raise ValueError("subject_vm input batch must contain finite values")
    token_width = int(storage.cfg.trace.token_width) if storage.cfg.trace_enabled else 0
    recall_input_width = subject_vm_recall_input_width(
        token_width=token_width,
        recall=storage.cfg.thought_event.recall,
    ) if storage.cfg.thought_event_recall_enabled else token_width
    if recalled_tokens is None:
        recall_tokens = np.zeros((normalized_rows.size, recall_input_width), dtype=np.float32)
        recall_event_ids = np.zeros(normalized_rows.size, dtype=np.uint64)
        recall_event_ticks = np.full(normalized_rows.size, -1, dtype=np.int64)
        recall_mode = None
    else:
        recall_tokens = np.asarray(recalled_tokens, dtype=np.float32)
        recall_event_ids = np.asarray(recalled_event_ids, dtype=np.uint64)
        recall_event_ticks = np.asarray(recalled_event_ticks, dtype=np.int64)
        recall_mode = str(recall_content_mode)
        if not storage.cfg.thought_event_recall_enabled:
            raise ValueError("subject_vm activation received recall while recall is disabled")
        if recall_tokens.shape != (normalized_rows.size, recall_input_width):
            raise ValueError("subject_vm recalled token batch shape mismatch")
        if recall_event_ids.shape != (normalized_rows.size,) or recall_event_ticks.shape != (normalized_rows.size,):
            raise ValueError("subject_vm recalled event identity batch shape mismatch")
        if np.any(~np.isfinite(recall_tokens)):
            raise ValueError("subject_vm recalled token batch must be finite")
        selected = recall_event_ids != 0
        if np.any(recall_event_ticks[selected] >= int(tick)):
            raise ValueError("subject_vm recall parent must predate activation tick")
        if np.any(recall_event_ticks[~selected] != -1) or np.any(recall_tokens[~selected] != 0.0):
            raise ValueError("subject_vm missing recall parent requires zero content")
    feedback_width = subject_vm_feedback_event_width(storage.cfg.feedback_ingress)
    if feedback_values is None:
        feedback = np.zeros((normalized_rows.size, feedback_width), dtype=np.float32)
        feedback_ids = np.zeros(normalized_rows.size, dtype=np.uint64)
        feedback_ticks = np.full(normalized_rows.size, -1, dtype=np.int64)
    else:
        feedback = np.asarray(feedback_values, dtype=np.float32)
        feedback_ids = np.asarray(feedback_event_ids, dtype=np.uint64)
        feedback_ticks = np.asarray(feedback_event_ticks, dtype=np.int64)
        if not storage.cfg.feedback_ingress.enabled:
            raise ValueError("subject_vm activation received feedback while feedback ingress is disabled")
        if feedback.shape != (normalized_rows.size, feedback_width):
            raise ValueError("subject_vm feedback batch shape mismatch")
        if feedback_ids.shape != (normalized_rows.size,) or feedback_ticks.shape != (normalized_rows.size,):
            raise ValueError("subject_vm feedback event identity batch shape mismatch")
        if np.any(~np.isfinite(feedback)):
            raise ValueError("subject_vm feedback batch must be finite")
        selected_feedback = feedback_ids != 0
        if np.any(feedback_ticks[selected_feedback] >= int(tick)):
            raise ValueError("subject_vm feedback event must predate activation tick")
        if np.any(feedback_ticks[~selected_feedback] != -1):
            raise ValueError("subject_vm missing objective feedback event requires tick=-1")
        if np.any(
            feedback[~selected_feedback, :SUBJECT_VM_FEEDBACK_EVENT_WIDTH] != 0.0
        ):
            raise ValueError(
                "subject_vm missing objective feedback event requires zero objective content"
            )

    if recalled_prediction_error_event_ids is None:
        recalled_error_ids = np.zeros(normalized_rows.size, dtype=np.uint64)
        recalled_error_ticks = np.full(normalized_rows.size, -1, dtype=np.int64)
    else:
        recalled_error_ids = np.asarray(
            recalled_prediction_error_event_ids, dtype=np.uint64
        )
        recalled_error_ticks = np.asarray(
            recalled_prediction_error_event_ticks, dtype=np.int64
        )
        if (
            recalled_error_ids.shape != (normalized_rows.size,)
            or recalled_error_ticks.shape != (normalized_rows.size,)
        ):
            raise ValueError(
                "recalled prediction error event identity batch shape mismatch"
            )
        selected_recalled_error = recalled_error_ids != 0
        if np.any(recalled_error_ticks[selected_recalled_error] >= int(tick)):
            raise ValueError(
                "recalled prediction error event must predate activation tick"
            )
        if np.any(recalled_error_ticks[~selected_recalled_error] != -1):
            raise ValueError(
                "missing recalled prediction error requires tick=-1"
            )

    if normalized_rows.size and np.any(~storage.occupied[normalized_rows]):
        raise ValueError("subject_vm activation rows must be occupied")
    capture_rows = (
        None
        if contribution_trace_rows is None
        else storage._rows(contribution_trace_rows)
    )
    if capture_rows is not None and np.any(~np.isin(capture_rows, normalized_rows)):
        raise ValueError("subject_vm contribution trace rows must be active rows")
    capture_row_set = (
        frozenset() if capture_rows is None else frozenset(capture_rows.tolist())
    )
    lineage_by_row = temporary_write_lineage_by_row or {}
    storage.validate_internal()
    eligibility_usage = (
        advance_local_eligibility(storage, rows=normalized_rows, tick=int(tick))
        if eligibility_writes
        else None
    )
    prior_node_eligibility = (
        storage.node_eligibility_value[normalized_rows].copy()
        if feedback_plasticity_writes and storage.cfg.feedback_plasticity.enabled
        else None
    )
    prior_node_eligibility_fast = (
        storage.node_eligibility_fast_value[normalized_rows].copy()
        if feedback_plasticity_writes and storage.cfg.feedback_plasticity.enabled
        else None
    )
    prior_node_policy_eligibility = (
        storage.node_policy_eligibility_value[normalized_rows].copy()
        if feedback_plasticity_writes and storage.cfg.feedback_plasticity.enabled
        else None
    )
    prior_node_policy_eligibility_fast = (
        storage.node_policy_eligibility_fast_value[normalized_rows].copy()
        if feedback_plasticity_writes and storage.cfg.feedback_plasticity.enabled
        else None
    )
    prior_edge_policy_eligibility = (
        storage.edge_policy_eligibility_value[normalized_rows].copy()
        if feedback_plasticity_writes and storage.cfg.feedback_plasticity.enabled
        else None
    )
    prior_edge_policy_eligibility_fast = (
        storage.edge_policy_eligibility_fast_value[normalized_rows].copy()
        if feedback_plasticity_writes and storage.cfg.feedback_plasticity.enabled
        else None
    )
    prior_edge_eligibility = (
        storage.eligibility_value[normalized_rows].copy()
        if feedback_plasticity_writes and storage.cfg.feedback_plasticity.enabled
        else None
    )
    prior_edge_eligibility_fast = (
        storage.eligibility_fast_value[normalized_rows].copy()
        if feedback_plasticity_writes and storage.cfg.feedback_plasticity.enabled
        else None
    )
    target_candidates = (
        snapshot_pre_activation_target_candidates(
            storage,
            rows=normalized_rows,
            tick=int(tick),
            cfg=storage.cfg.target_binding,
        )
        if storage.cfg.target_binding_enabled
        else None
    )

    activation_cfg = storage.cfg.activation
    activation_clip = float(activation_cfg.activation_clip)
    output_clip = float(activation_cfg.output_clip)
    potentials = np.zeros((normalized_rows.size, output_width), dtype=np.float32)
    token_clip = float(storage.cfg.trace.token_clip) if storage.cfg.trace_enabled else 0.0
    tokens = (
        np.zeros((normalized_rows.size, token_width), dtype=np.float32)
        if token_width
        else None
    )
    emitted = (
        np.zeros(normalized_rows.size, dtype=bool) if token_width else None
    )

    structural_nodes = int(np.count_nonzero(storage.node_expressed[normalized_rows]))
    structural_edges = int(np.count_nonzero(storage.edge_expressed[normalized_rows]))
    executed_nodes = 0
    transmitted_edges = 0
    cross_region_transmissions = 0
    output_contributions = 0
    token_contributions = 0
    recall_ingress_contributions = 0
    feedback_ingress_contributions = 0
    contribution_records: list[dict[str, Any]] = []
    contribution_rows: list[int] = []
    capture_policy_causal_trace = (
        storage.cfg.eligibility.policy_decision_schema
        == SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA
    )
    policy_node_rank = (
        np.full((normalized_rows.size, storage.node_capacity), -1, dtype=np.int16)
        if capture_policy_causal_trace
        else None
    )
    policy_node_local_derivative = (
        np.zeros((normalized_rows.size, storage.node_capacity), dtype=np.float32)
        if capture_policy_causal_trace
        else None
    )
    policy_edge_transmitted = (
        np.zeros((normalized_rows.size, storage.edge_capacity), dtype=bool)
        if capture_policy_causal_trace
        else None
    )
    policy_edge_gate_derivative = (
        np.zeros((normalized_rows.size, storage.edge_capacity), dtype=np.float32)
        if capture_policy_causal_trace
        else None
    )
    policy_edge_source_derivative = (
        np.zeros((normalized_rows.size, storage.edge_capacity), dtype=np.float32)
        if capture_policy_causal_trace
        else None
    )
    policy_output_clip_derivative = (
        np.zeros((normalized_rows.size, output_width), dtype=bool)
        if capture_policy_causal_trace
        else None
    )

    for batch_index, row in enumerate(normalized_rows.tolist()):
        owner_plan = owner_plans.get(int(row))
        capture = row in capture_row_set
        node_records: list[dict[str, Any]] = []
        edge_records: list[dict[str, Any]] = []
        output_records: list[dict[str, Any]] = []
        expressed = storage.node_expressed[row]
        if not np.any(expressed):
            if capture:
                contribution_rows.append(int(row))
                contribution_records.append(
                    {
                        "world_row": int(row),
                        "input_values": [float(value) for value in inputs[batch_index]],
                        "recalled_event_id": int(recall_event_ids[batch_index]),
                        "recalled_event_tick": int(recall_event_ticks[batch_index]),
                        "recall_content_mode": recall_mode,
                        "feedback_event_id": int(feedback_ids[batch_index]),
                        "feedback_event_tick": int(feedback_ticks[batch_index]),
                        "recalled_prediction_error_event_id": int(recalled_error_ids[batch_index]),
                        "recalled_prediction_error_event_tick": int(recalled_error_ticks[batch_index]),
                        "temporary_write_lineage": list(lineage_by_row.get(int(row), [])),
                        "node_activations": [],
                        "edge_transmissions": [],
                        "output_contributions": [],
                        "raw_action_potentials": [0.0] * output_width,
                        "action_potentials": [0.0] * output_width,
                        "output_clip": output_clip,
                    }
                )
            continue
        previous = storage.node_state[row, :, 0].astype(np.float64, copy=True)
        current = previous.copy()
        policy_execution_counter = 0
        periods = storage.node_activation_period[row]
        due = np.zeros_like(expressed)
        expressed_nodes = np.flatnonzero(expressed)
        due[expressed_nodes] = (
            int(tick) % periods[expressed_nodes].astype(np.int64)
        ) == 0
        phases = np.unique(storage.node_activation_phase[row, due])

        for phase in np.sort(phases):
            phase_nodes = np.flatnonzero(
                due & (storage.node_activation_phase[row] == phase)
            )
            if owner_plan is not None:
                phase_nodes = owner_plan.canonical_node_order(phase_nodes)
            for node in phase_nodes.tolist():
                bias_value = float(
                    storage.node_bias[row, node]
                    + storage.node_learned_bias_delta[row, node]
                )
                accumulator = bias_value
                input_port = int(storage.node_input_port[row, node])
                input_value = 0.0
                input_gate = 0.0
                input_contribution = 0.0
                if input_port >= 0:
                    input_value = float(inputs[batch_index, input_port])
                    input_gate = float(storage.node_input_gate[row, node])
                    input_contribution = input_gate * input_value
                    accumulator += input_contribution

                recall_port = int(storage.node_recall_port[row, node])
                recall_value = 0.0
                recall_gate = 0.0
                recall_contribution = 0.0
                if recall_port >= 0:
                    recall_value = float(recall_tokens[batch_index, recall_port])
                    recall_gate = float(storage.node_recall_gate[row, node])
                    recall_contribution = recall_gate * recall_value
                    accumulator += recall_contribution
                    recall_ingress_contributions += 1

                feedback_port = int(storage.node_feedback_port[row, node])
                feedback_value = 0.0
                feedback_gate = 0.0
                feedback_contribution = 0.0
                if feedback_port >= 0:
                    feedback_value = _feedback_port_value(
                        storage, feedback[batch_index], feedback_port
                    )
                    feedback_gate = float(storage.node_feedback_gate[row, node])
                    feedback_contribution = feedback_gate * feedback_value
                    accumulator += feedback_contribution
                    feedback_ingress_contributions += 1

                incoming_total = 0.0
                if storage.edge_capacity:
                    incoming = np.flatnonzero(
                        storage.edge_expressed[row]
                        & (storage.edge_target[row] == node)
                        & (
                            storage.edge_phase_mask[row]
                            & ACTIVATION_PHASE_MASK
                            != 0
                        )
                    )
                    if owner_plan is not None:
                        incoming = owner_plan.canonical_edge_order(incoming)
                    for edge in incoming.tolist():
                        source = int(storage.edge_source[row, edge])
                        delay = int(storage.edge_delay[row, edge])
                        source_value = (
                            current[source] if delay == 0 else previous[source]
                        )
                        forward_gate = float(
                            storage.edge_forward_gate[row, edge]
                            + storage.edge_learned_forward_gate_delta[row, edge]
                        )
                        contribution = source_value * forward_gate
                        bandwidth = float(storage.edge_bandwidth[row, edge])
                        bounded_contribution = float(
                            np.clip(contribution, -bandwidth, bandwidth)
                        )
                        if capture_policy_causal_trace:
                            assert policy_node_rank is not None
                            assert policy_edge_transmitted is not None
                            assert policy_edge_gate_derivative is not None
                            assert policy_edge_source_derivative is not None
                            policy_edge_transmitted[batch_index, edge] = True
                            # Fail closed at the non-differentiable bandwidth boundary.
                            bandwidth_derivative = (
                                1.0 if abs(float(contribution)) < bandwidth else 0.0
                            )
                            policy_edge_gate_derivative[batch_index, edge] = np.float32(
                                float(source_value) * bandwidth_derivative
                            )
                            if (
                                delay == 0
                                and int(policy_node_rank[batch_index, source]) >= 0
                            ):
                                policy_edge_source_derivative[batch_index, edge] = np.float32(
                                    forward_gate * bandwidth_derivative
                                )
                        accumulator += bounded_contribution
                        incoming_total += bounded_contribution
                        transmitted_edges += 1
                        if capture:
                            edge_records.append(
                                {
                                    "edge_index": int(edge),
                                    "edge_id": int(storage.edge_id[row, edge]),
                                    "source_node_index": source,
                                    "source_node_id": int(storage.node_id[row, source]),
                                    "target_node_index": int(node),
                                    "target_node_id": int(storage.node_id[row, node]),
                                    "source_region": int(storage.node_region[row, source]),
                                    "target_region": int(storage.node_region[row, node]),
                                    "target_phase": int(phase),
                                    "delay": delay,
                                    "source_value": float(source_value),
                                    "forward_gate": forward_gate,
                                    "bandwidth": bandwidth,
                                    "raw_contribution": float(contribution),
                                    "bounded_contribution": bounded_contribution,
                                    "bandwidth_clip_applied": not np.isclose(
                                        contribution, bounded_contribution, rtol=0.0, atol=1e-12
                                    ),
                                }
                            )
                        if eligibility_writes and mark_edge_eligibility(
                            storage,
                            row=row,
                            edge=edge,
                            local_activity=bounded_contribution,
                        ):
                            assert eligibility_usage is not None
                            eligibility_usage.edge_marks += 1
                        if (
                            storage.node_region[row, source]
                            != storage.node_region[row, node]
                        ):
                            cross_region_transmissions += 1

                operator_id = int(storage.node_operator_id[row, node])
                retention = float(storage.node_retention[row, node])
                operator_argument, operator_transformed, node_value = _operator_values(
                    operator_id,
                    accumulator,
                    previous[node],
                    retention,
                    activation_clip,
                )
                current[node] = node_value
                if capture_policy_causal_trace:
                    assert policy_node_rank is not None
                    assert policy_node_local_derivative is not None
                    policy_node_rank[batch_index, node] = np.int16(policy_execution_counter)
                    policy_execution_counter += 1
                    if not np.isclose(operator_transformed, node_value, rtol=0.0, atol=1e-12):
                        local_derivative = 0.0
                    elif operator_id in {OP_LINEAR, OP_RETAINED_LINEAR}:
                        local_derivative = 1.0 if abs(float(node_value)) < activation_clip else 0.0
                    elif operator_id in {OP_TANH, OP_RETAINED_TANH}:
                        ratio = float(np.clip(operator_transformed / activation_clip, -1.0, 1.0))
                        local_derivative = max(0.0, 1.0 - ratio * ratio)
                    else:
                        raise ValueError(f"unsupported Subject VM operator ID: {operator_id}")
                    policy_node_local_derivative[batch_index, node] = np.float32(local_derivative)
                if capture:
                    node_records.append(
                        {
                            "node_index": int(node),
                            "node_id": int(storage.node_id[row, node]),
                            "region": int(storage.node_region[row, node]),
                            "phase": int(phase),
                            "operator_id": operator_id,
                            "previous_value": float(previous[node]),
                            "retention": retention,
                            "retention_contribution": (
                                retention * float(previous[node])
                                if operator_id in {OP_RETAINED_LINEAR, OP_RETAINED_TANH}
                                else 0.0
                            ),
                            "bias_value": bias_value,
                            "input_port": input_port,
                            "input_value": input_value if input_port >= 0 else None,
                            "input_gate": input_gate,
                            "input_contribution": input_contribution,
                            "recall_token_port": recall_port,
                            "recall_value": recall_value if recall_port >= 0 else None,
                            "recall_gate": recall_gate,
                            "recall_contribution": recall_contribution,
                            "feedback_port": feedback_port,
                            "feedback_value": feedback_value if feedback_port >= 0 else None,
                            "feedback_gate": feedback_gate,
                            "feedback_contribution": feedback_contribution,
                            "incoming_edge_contribution": float(incoming_total),
                            "accumulator": float(accumulator),
                            "operator_argument": operator_argument,
                            "operator_transformed": operator_transformed,
                            "node_value": float(node_value),
                            "activation_clip": activation_clip,
                            "activation_clip_applied": not np.isclose(
                                operator_transformed, node_value, rtol=0.0, atol=1e-12
                            ),
                        }
                    )
                executed_nodes += 1
                if eligibility_writes and mark_node_eligibility(
                    storage, row=row, node=node, local_activity=float(current[node])
                ):
                    assert eligibility_usage is not None
                    eligibility_usage.node_marks += 1

        storage.node_state[row, expressed, 0] = current[expressed].astype(np.float32)
        output_nodes = np.flatnonzero(expressed & (storage.node_output_port[row] >= 0))
        if owner_plan is not None:
            output_nodes = owner_plan.canonical_node_order(output_nodes)
        for node in output_nodes.tolist():
            port = int(storage.node_output_port[row, node])
            gate = float(storage.node_output_gate[row, node])
            raw_contribution = float(current[node]) * gate
            contribution = np.float32(raw_contribution)
            before = np.float32(potentials[batch_index, port])
            potentials[batch_index, port] += contribution
            after = np.float32(potentials[batch_index, port])
            if capture:
                output_records.append(
                    {
                        "node_index": int(node),
                        "node_id": int(storage.node_id[row, node]),
                        "region": int(storage.node_region[row, node]),
                        "action_port": port,
                        "node_value": float(current[node]),
                        "output_gate": gate,
                        "raw_contribution": raw_contribution,
                        "float32_contribution": float(contribution),
                        "port_running_sum_before": float(before),
                        "port_running_sum_after": float(after),
                    }
                )
            output_contributions += 1
        raw_action_potentials = potentials[batch_index].copy()
        if capture_policy_causal_trace:
            assert policy_output_clip_derivative is not None
            policy_output_clip_derivative[batch_index] = (
                np.abs(raw_action_potentials.astype(np.float64)) < output_clip
            )
        np.clip(
            potentials[batch_index],
            -output_clip,
            output_clip,
            out=potentials[batch_index],
        )

        if tokens is not None and emitted is not None:
            token_nodes = np.flatnonzero(
                expressed & (storage.node_trace_port[row] >= 0)
            )
            if owner_plan is not None:
                token_nodes = owner_plan.canonical_node_order(token_nodes)
            if token_nodes.size:
                emitted[batch_index] = True
            for node in token_nodes.tolist():
                port = int(storage.node_trace_port[row, node])
                tokens[batch_index, port] += np.float32(
                    current[node] * float(storage.node_trace_gate[row, node])
                )
                token_contributions += 1
            np.clip(
                tokens[batch_index],
                -token_clip,
                token_clip,
                out=tokens[batch_index],
            )

        if capture:
            contribution_rows.append(int(row))
            contribution_records.append(
                {
                    "world_row": int(row),
                    "input_values": [float(value) for value in inputs[batch_index]],
                    "recalled_event_id": int(recall_event_ids[batch_index]),
                    "recalled_event_tick": int(recall_event_ticks[batch_index]),
                    "recall_content_mode": recall_mode,
                    "feedback_event_id": int(feedback_ids[batch_index]),
                    "feedback_event_tick": int(feedback_ticks[batch_index]),
                    "recalled_prediction_error_event_id": int(recalled_error_ids[batch_index]),
                    "recalled_prediction_error_event_tick": int(recalled_error_ticks[batch_index]),
                    "temporary_write_lineage": list(lineage_by_row.get(int(row), [])),
                    "node_activations": node_records,
                    "edge_transmissions": edge_records,
                    "output_contributions": output_records,
                    "raw_action_potentials": [
                        float(value) for value in raw_action_potentials.tolist()
                    ],
                    "action_potentials": [
                        float(value) for value in potentials[batch_index].tolist()
                    ],
                    "output_clip": output_clip,
                }
            )

    feedback_plasticity = None
    if feedback_plasticity_writes and storage.cfg.feedback_plasticity.enabled:
        assert prior_node_eligibility is not None
        assert prior_edge_eligibility is not None
        feedback_plasticity = apply_distributed_feedback_plasticity(
            storage,
            rows=normalized_rows,
            feedback_values=feedback,
            prior_node_eligibility=prior_node_eligibility,
            prior_node_eligibility_fast=prior_node_eligibility_fast,
            prior_edge_eligibility=prior_edge_eligibility,
            prior_edge_eligibility_fast=prior_edge_eligibility_fast,
            prior_node_policy_eligibility=prior_node_policy_eligibility,
            prior_node_policy_eligibility_fast=prior_node_policy_eligibility_fast,
            prior_edge_policy_eligibility=prior_edge_policy_eligibility,
            prior_edge_policy_eligibility_fast=prior_edge_policy_eligibility_fast,
            emission_support_node=emission_support_node,
            emission_support_edge=emission_support_edge,
            tick=int(tick),
        )

    usage = SubjectVMActivationUsage(
        tick=int(tick),
        active_rows=int(normalized_rows.size),
        structural_nodes=structural_nodes,
        structural_edges=structural_edges,
        executed_nodes=executed_nodes,
        transmitted_edges=transmitted_edges,
        cross_region_transmissions=cross_region_transmissions,
        output_contributions=output_contributions,
        token_contributions=token_contributions,
        recall_ingress_contributions=recall_ingress_contributions,
        feedback_ingress_contributions=feedback_ingress_contributions,
        retained_state_values=int(np.count_nonzero(storage.node_state[normalized_rows])),
    )
    thought_tokens = None
    if tokens is not None and emitted is not None:
        thought_tokens = SubjectVMThoughtTokenBatch(
            tick=int(tick),
            rows=normalized_rows.copy(),
            emitted=emitted,
            tokens=tokens,
            action_potentials=potentials.copy(),
        )
    emitted_recall_request = emit_graph_token_recall_request(
        thought_tokens,
        cfg=storage.cfg.thought_event.recall.request_emission,
    ) if storage.cfg.thought_event_recall_enabled else None
    emitted_cognition_operation = emit_graph_token_cognition_operation(
        thought_tokens,
        cfg=storage.cfg.thought_event.recall.request_emission,
        cognition_ordinal=int(cognition_ordinal),
    ) if storage.cfg.thought_event_recall_enabled else None
    policy_causal_trace = None
    if capture_policy_causal_trace:
        assert policy_node_rank is not None
        assert policy_node_local_derivative is not None
        assert policy_edge_transmitted is not None
        assert policy_edge_gate_derivative is not None
        assert policy_edge_source_derivative is not None
        assert policy_output_clip_derivative is not None
        policy_causal_trace = SubjectVMPolicyCausalTraceBatch(
            tick=int(tick),
            rows=normalized_rows.copy(),
            node_execution_rank=policy_node_rank,
            node_local_derivative=policy_node_local_derivative,
            edge_transmitted=policy_edge_transmitted,
            edge_gate_derivative=policy_edge_gate_derivative,
            edge_source_derivative=policy_edge_source_derivative,
            output_clip_derivative=policy_output_clip_derivative,
        )

    contribution_trace = None
    if capture_rows is not None:
        contribution_trace = SubjectVMActivationContributionBatch(
            tick=int(tick),
            rows=np.asarray(contribution_rows, dtype=np.int32),
            records=tuple(contribution_records),
        )
    return SubjectVMActivationResult(
        action_potentials=potentials,
        usage=usage,
        thought_tokens=thought_tokens,
        emitted_cognition_operation=emitted_cognition_operation,
        emitted_recall_request=emitted_recall_request,
        eligibility_usage=eligibility_usage,
        target_candidates=target_candidates,
        contribution_trace=contribution_trace,
        feedback_plasticity=feedback_plasticity,
        policy_causal_trace=policy_causal_trace,
    )


__all__ = [
    "OP_LINEAR",
    "OP_RETAINED_LINEAR",
    "OP_RETAINED_TANH",
    "OP_TANH",
    "SubjectVMActivationResult",
    "SubjectVMPolicyCausalTraceBatch",
    "SubjectVMActivationUsage",
    "execute_activation",
]
