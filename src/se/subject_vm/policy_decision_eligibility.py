"""Role-neutral sampled-policy causal eligibility for Subject VM policy events.

The owner runs only after the ordinary categorical policy draw has committed an
Action.  Two compatible schemas are supported:

* ``sampled-categorical-output-score-v1`` retains the v13 local output-node
  bias score carrier.
* ``sampled-categorical-causal-ancestry-score-v1`` follows the exact same-tick
  causal Jacobian recorded by activation through mutable node-bias and edge
  forward-gate parameters.

Neither schema reads world outcomes, feedback, reward/value, response/contest
phase labels, or historical event identity.  The sampled Action is a committed
physical-control fact, not a designer credit label, and the resulting trace
cannot affect the Action that created it.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .activation import (
    OP_LINEAR,
    OP_RETAINED_LINEAR,
    OP_RETAINED_TANH,
    OP_TANH,
    SubjectVMPolicyCausalTraceBatch,
)
from .config import (
    SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA,
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA,
)
from .storage import LOCAL_ELIGIBILITY_FLAG, SubjectVMStorage


@dataclass(frozen=True)
class SubjectVMPolicyNodeStateAdjointEligibilityBatch:
    """One additive categorical-field component projected through the causal tape."""

    tick: int
    rows: np.ndarray
    eligible_causal_nodes: np.ndarray
    marked_causal_nodes: np.ndarray
    eligible_causal_edges: np.ndarray
    marked_causal_edges: np.ndarray
    node_state_adjoint_abs_sum: np.ndarray
    mark_abs_sum: np.ndarray


@dataclass(frozen=True)
class SubjectVMPolicyDecisionEligibilityBatch:
    tick: int
    rows: np.ndarray
    sampled_actions: np.ndarray
    eligible_output_nodes: np.ndarray
    marked_output_nodes: np.ndarray
    eligible_causal_nodes: np.ndarray
    marked_causal_nodes: np.ndarray
    eligible_causal_edges: np.ndarray
    marked_causal_edges: np.ndarray
    score_abs_sum: np.ndarray
    mark_abs_sum: np.ndarray


def _categorical_probabilities(
    logits: np.ndarray, mask: np.ndarray, *, temperature: float
) -> np.ndarray:
    if not np.isfinite(temperature) or temperature <= 0.0:
        raise ValueError("subject_vm policy-decision eligibility temperature must be positive")
    raw = np.asarray(logits, dtype=np.float64)
    valid = np.asarray(mask, dtype=bool)
    if raw.ndim != 2 or valid.shape != raw.shape:
        raise ValueError("subject_vm policy-decision logits/mask shape mismatch")
    if np.any(~np.isfinite(raw)):
        raise ValueError("subject_vm policy-decision logits must be finite")
    if np.any(~valid.any(axis=1)):
        raise ValueError("subject_vm policy-decision rows require a valid Action")
    scaled = np.where(valid, raw / float(temperature), -np.inf)
    maximum = np.max(scaled, axis=1, keepdims=True)
    exp_values = np.exp(scaled - maximum)
    return exp_values / np.sum(exp_values, axis=1, keepdims=True)


def _node_bias_local_derivative(
    storage: SubjectVMStorage, *, row: int, node: int, tick: int
) -> float:
    """v13 local derivative of this tick's output-node value wrt learned bias."""
    if int(tick) % int(storage.node_activation_period[row, node]) != 0:
        return 0.0
    value = float(storage.node_state[row, node, 0])
    clip = float(storage.cfg.activation.activation_clip)
    operator = int(storage.node_operator_id[row, node])
    if operator in {OP_LINEAR, OP_RETAINED_LINEAR}:
        return 1.0 if abs(value) < clip else 0.0
    if operator in {OP_TANH, OP_RETAINED_TANH}:
        ratio = float(np.clip(value / clip, -1.0, 1.0))
        return max(0.0, 1.0 - ratio * ratio)
    raise ValueError(f"unsupported Subject VM operator ID: {operator}")


def _accumulate_policy_mark(
    slow_values: np.ndarray,
    fast_values: np.ndarray,
    ages: np.ndarray,
    index: int,
    *,
    mark: float,
    clip: float,
    dual: bool,
) -> bool:
    if mark == 0.0:
        return False
    if not np.isfinite(mark):
        raise ValueError("subject_vm sampled-policy eligibility mark must be finite")
    slow_values[index] = np.float32(
        np.clip(float(slow_values[index]) + float(mark), -clip, clip)
    )
    if dual:
        fast_values[index] = np.float32(
            np.clip(float(fast_values[index]) + float(mark), -clip, clip)
        )
    ages[index] = np.uint16(0)
    return True


def _validate_causal_trace(
    storage: SubjectVMStorage,
    *,
    normalized: np.ndarray,
    tick: int,
    causal_trace: SubjectVMPolicyCausalTraceBatch | None,
) -> SubjectVMPolicyCausalTraceBatch:
    if causal_trace is None:
        raise ValueError("sampled-policy causal ancestry eligibility requires activation causal trace")
    if int(causal_trace.tick) != int(tick):
        raise ValueError("sampled-policy causal ancestry trace tick mismatch")
    if not np.array_equal(np.asarray(causal_trace.rows, dtype=np.int32), normalized):
        raise ValueError("sampled-policy causal ancestry trace rows mismatch")
    nrows = normalized.size
    if causal_trace.node_execution_rank.shape != (nrows, storage.node_capacity):
        raise ValueError("sampled-policy causal ancestry node-rank shape mismatch")
    if causal_trace.node_local_derivative.shape != (nrows, storage.node_capacity):
        raise ValueError("sampled-policy causal ancestry node-derivative shape mismatch")
    for values in (
        causal_trace.edge_transmitted,
        causal_trace.edge_gate_derivative,
        causal_trace.edge_source_derivative,
    ):
        if values.shape != (nrows, storage.edge_capacity):
            raise ValueError("sampled-policy causal ancestry edge trace shape mismatch")
    if causal_trace.output_clip_derivative.shape != (nrows, 8):
        raise ValueError("sampled-policy causal ancestry output derivative shape mismatch")
    if (
        np.any(~np.isfinite(causal_trace.node_local_derivative))
        or np.any(~np.isfinite(causal_trace.edge_gate_derivative))
        or np.any(~np.isfinite(causal_trace.edge_source_derivative))
    ):
        raise ValueError("sampled-policy causal ancestry trace must be finite")
    return causal_trace


def commit_policy_node_state_adjoint_eligibility(
    storage: SubjectVMStorage,
    *,
    rows: np.ndarray,
    node_state_adjoint: np.ndarray,
    tick: int,
    causal_trace: SubjectVMPolicyCausalTraceBatch | None,
) -> SubjectVMPolicyNodeStateAdjointEligibilityBatch:
    """Add one post-sample categorical field score component to existing eligibility.

    ``node_state_adjoint`` is d(log p(field))/d(final node state).  The current
    activation tape supplies the remaining chain rule through mutable node-bias
    and edge-forward-gate parameters.  No outcome, reward, or new persistent
    learner participates in this commit.
    """
    cfg = storage.cfg.eligibility
    if cfg.policy_decision_schema != SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA:
        raise ValueError("structured field eligibility requires sampled-policy causal ancestry")
    normalized = storage._rows(rows)
    initial = np.asarray(node_state_adjoint, dtype=np.float64)
    if initial.shape != (normalized.size, storage.node_capacity):
        raise ValueError("subject_vm node-state adjoint must align with rows/nodes")
    if np.any(~np.isfinite(initial)):
        raise ValueError("subject_vm node-state adjoint must be finite")
    trace = _validate_causal_trace(
        storage, normalized=normalized, tick=int(tick), causal_trace=causal_trace
    )
    nrows = normalized.size
    eligible_node_counts = np.zeros(nrows, dtype=np.uint32)
    marked_node_counts = np.zeros(nrows, dtype=np.uint32)
    eligible_edge_counts = np.zeros(nrows, dtype=np.uint32)
    marked_edge_counts = np.zeros(nrows, dtype=np.uint32)
    adjoint_abs_sum = np.sum(np.abs(initial), axis=1, dtype=np.float64)
    mark_abs_sum = np.zeros(nrows, dtype=np.float64)
    clip = float(cfg.clip)
    dual = cfg.temporal_basis_schema == SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA

    for batch_index, row in enumerate(normalized.tolist()):
        ranks = np.asarray(trace.node_execution_rank[batch_index], dtype=np.int16)
        local = np.asarray(trace.node_local_derivative[batch_index], dtype=np.float64)
        transmitted = np.asarray(trace.edge_transmitted[batch_index], dtype=bool)
        edge_gate = np.asarray(trace.edge_gate_derivative[batch_index], dtype=np.float64)
        edge_source = np.asarray(trace.edge_source_derivative[batch_index], dtype=np.float64)
        eligible_nodes = (
            storage.node_expressed[row]
            & (ranks >= 0)
            & ((storage.node_plasticity_flags[row] & LOCAL_ELIGIBILITY_FLAG) != 0)
        )
        eligible_edges = (
            storage.edge_expressed[row]
            & transmitted
            & ((storage.plasticity_flags[row] & LOCAL_ELIGIBILITY_FLAG) != 0)
        )
        eligible_node_counts[batch_index] = np.uint32(np.count_nonzero(eligible_nodes))
        eligible_edge_counts[batch_index] = np.uint32(np.count_nonzero(eligible_edges))

        adjoint = initial[batch_index].copy()
        ordered = sorted(
            np.flatnonzero(ranks >= 0).tolist(),
            key=lambda node: int(ranks[node]),
            reverse=True,
        )
        for node in ordered:
            adj_value = float(adjoint[node])
            if adj_value == 0.0:
                continue
            adj_accumulator = adj_value * float(local[node])
            if adj_accumulator == 0.0:
                continue
            if bool(eligible_nodes[node]):
                node_mark = adj_accumulator * float(storage.node_eligibility_gate[row, node])
                if _accumulate_policy_mark(
                    storage.node_policy_eligibility_value[row],
                    storage.node_policy_eligibility_fast_value[row],
                    storage.node_policy_eligibility_age[row],
                    node,
                    mark=node_mark,
                    clip=clip,
                    dual=dual,
                ):
                    marked_node_counts[batch_index] += np.uint32(1)
                    mark_abs_sum[batch_index] += abs(node_mark)
            incoming = np.flatnonzero(
                transmitted & (storage.edge_target[row] == node)
            )
            for edge in incoming.tolist():
                if bool(eligible_edges[edge]):
                    edge_mark = (
                        adj_accumulator
                        * float(edge_gate[edge])
                        * float(storage.edge_eligibility_gate[row, edge])
                    )
                    if _accumulate_policy_mark(
                        storage.edge_policy_eligibility_value[row],
                        storage.edge_policy_eligibility_fast_value[row],
                        storage.edge_policy_eligibility_age[row],
                        edge,
                        mark=edge_mark,
                        clip=clip,
                        dual=dual,
                    ):
                        marked_edge_counts[batch_index] += np.uint32(1)
                        mark_abs_sum[batch_index] += abs(edge_mark)
                source_derivative = float(edge_source[edge])
                if source_derivative != 0.0:
                    source = int(storage.edge_source[row, edge])
                    adjoint[source] += adj_accumulator * source_derivative

    return SubjectVMPolicyNodeStateAdjointEligibilityBatch(
        tick=int(tick),
        rows=normalized.copy(),
        eligible_causal_nodes=eligible_node_counts,
        marked_causal_nodes=marked_node_counts,
        eligible_causal_edges=eligible_edge_counts,
        marked_causal_edges=marked_edge_counts,
        node_state_adjoint_abs_sum=adjoint_abs_sum,
        mark_abs_sum=mark_abs_sum,
    )


def commit_sampled_policy_eligibility(
    storage: SubjectVMStorage,
    *,
    rows: np.ndarray,
    sampled_actions: np.ndarray,
    logits: np.ndarray,
    action_mask: np.ndarray,
    temperature: float,
    tick: int,
    causal_trace: SubjectVMPolicyCausalTraceBatch | None = None,
) -> SubjectVMPolicyDecisionEligibilityBatch:
    """Commit decision-conditioned eligibility after the ordinary Action sample."""
    cfg = storage.cfg.eligibility
    schema = cfg.policy_decision_schema
    if schema not in {
        SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA,
        SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
    }:
        raise ValueError("sampled-policy eligibility commit is not enabled")
    normalized = storage._rows(rows)
    action = np.asarray(sampled_actions, dtype=np.int16)
    if action.shape != (normalized.size,):
        raise ValueError("subject_vm sampled-policy Actions must align with rows")
    raw_logits = np.asarray(logits, dtype=np.float64)
    mask = np.asarray(action_mask, dtype=bool)
    if raw_logits.shape[0] != normalized.size or mask.shape != raw_logits.shape:
        raise ValueError("subject_vm sampled-policy decision batch must align with rows")
    if raw_logits.shape[1] != 8:
        raise ValueError("subject_vm sampled-policy eligibility requires eight Action logits")
    if np.any(action < 0) or np.any(action >= raw_logits.shape[1]):
        raise ValueError("subject_vm sampled-policy Action is outside policy width")
    if np.any(~mask[np.arange(normalized.size), action]):
        raise ValueError("subject_vm sampled-policy Action must be valid under its mask")

    probs = _categorical_probabilities(raw_logits, mask, temperature=float(temperature))
    scores = -probs / float(temperature)
    scores[np.arange(normalized.size), action.astype(np.int64)] += 1.0 / float(temperature)

    nrows = normalized.size
    eligible_output_counts = np.zeros(nrows, dtype=np.uint32)
    marked_output_counts = np.zeros(nrows, dtype=np.uint32)
    eligible_node_counts = np.zeros(nrows, dtype=np.uint32)
    marked_node_counts = np.zeros(nrows, dtype=np.uint32)
    eligible_edge_counts = np.zeros(nrows, dtype=np.uint32)
    marked_edge_counts = np.zeros(nrows, dtype=np.uint32)
    score_abs_sum = np.sum(np.abs(scores), axis=1, dtype=np.float64)
    mark_abs_sum = np.zeros(nrows, dtype=np.float64)
    output_clip = float(storage.cfg.activation.output_clip)
    clip = float(cfg.clip)
    dual = cfg.temporal_basis_schema == SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA

    if schema == SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA:
        trace = _validate_causal_trace(
            storage, normalized=normalized, tick=int(tick), causal_trace=causal_trace
        )
    else:
        trace = None

    for batch_index, row in enumerate(normalized.tolist()):
        all_output_nodes = np.flatnonzero(
            storage.node_expressed[row] & (storage.node_output_port[row] >= 0)
        )
        output_nodes = np.flatnonzero(
            storage.node_expressed[row]
            & (storage.node_output_port[row] >= 0)
            & ((storage.node_plasticity_flags[row] & LOCAL_ELIGIBILITY_FLAG) != 0)
        )
        eligible_output_counts[batch_index] = np.uint32(output_nodes.size)

        if trace is None:
            eligible_node_counts[batch_index] = np.uint32(output_nodes.size)
            if output_nodes.size == 0:
                continue
            raw_by_port = np.zeros(raw_logits.shape[1], dtype=np.float64)
            for node in all_output_nodes.tolist():
                port = int(storage.node_output_port[row, node])
                raw_by_port[port] += (
                    float(storage.node_state[row, node, 0])
                    * float(storage.node_output_gate[row, node])
                )
            unclipped_port = np.abs(raw_by_port) < output_clip
            for node in output_nodes.tolist():
                port = int(storage.node_output_port[row, node])
                if not bool(unclipped_port[port]):
                    continue
                local_derivative = _node_bias_local_derivative(
                    storage, row=row, node=node, tick=int(tick)
                )
                if local_derivative == 0.0:
                    continue
                mark = (
                    float(scores[batch_index, port])
                    * float(storage.node_output_gate[row, node])
                    * local_derivative
                    * float(storage.node_eligibility_gate[row, node])
                )
                if _accumulate_policy_mark(
                    storage.node_policy_eligibility_value[row],
                    storage.node_policy_eligibility_fast_value[row],
                    storage.node_policy_eligibility_age[row],
                    node,
                    mark=mark,
                    clip=clip,
                    dual=dual,
                ):
                    marked_output_counts[batch_index] += np.uint32(1)
                    marked_node_counts[batch_index] += np.uint32(1)
                    mark_abs_sum[batch_index] += abs(mark)
            continue

        # v14 ancestry schema: differentiate the already executed current-tick
        # SubjectVM graph.  No outcome or delayed feedback participates here.
        ranks = trace.node_execution_rank[batch_index]
        local_derivative = trace.node_local_derivative[batch_index].astype(np.float64)
        transmitted = trace.edge_transmitted[batch_index]
        edge_gate_derivative = trace.edge_gate_derivative[batch_index].astype(np.float64)
        edge_source_derivative = trace.edge_source_derivative[batch_index].astype(np.float64)
        output_derivative = trace.output_clip_derivative[batch_index].astype(np.float64)

        eligible_nodes = (
            storage.node_expressed[row]
            & (ranks >= 0)
            & ((storage.node_plasticity_flags[row] & LOCAL_ELIGIBILITY_FLAG) != 0)
        )
        eligible_edges = (
            storage.edge_expressed[row]
            & transmitted
            & ((storage.plasticity_flags[row] & LOCAL_ELIGIBILITY_FLAG) != 0)
        )
        eligible_node_counts[batch_index] = np.uint32(np.count_nonzero(eligible_nodes))
        eligible_edge_counts[batch_index] = np.uint32(np.count_nonzero(eligible_edges))

        node_value_adjoint = np.zeros(storage.node_capacity, dtype=np.float64)
        for node in all_output_nodes.tolist():
            port = int(storage.node_output_port[row, node])
            if output_derivative[port] == 0.0:
                continue
            node_value_adjoint[node] += (
                float(scores[batch_index, port])
                * float(storage.node_output_gate[row, node])
                * output_derivative[port]
            )

        executed_nodes = np.flatnonzero(ranks >= 0)
        ordered_nodes = sorted(
            executed_nodes.tolist(), key=lambda node: int(ranks[node]), reverse=True
        )
        for node in ordered_nodes:
            adj_value = float(node_value_adjoint[node])
            if adj_value == 0.0:
                continue
            adj_accumulator = adj_value * float(local_derivative[node])
            if adj_accumulator == 0.0:
                continue

            if bool(eligible_nodes[node]):
                node_mark = adj_accumulator * float(storage.node_eligibility_gate[row, node])
                if _accumulate_policy_mark(
                    storage.node_policy_eligibility_value[row],
                    storage.node_policy_eligibility_fast_value[row],
                    storage.node_policy_eligibility_age[row],
                    node,
                    mark=node_mark,
                    clip=clip,
                    dual=dual,
                ):
                    marked_node_counts[batch_index] += np.uint32(1)
                    if int(storage.node_output_port[row, node]) >= 0:
                        marked_output_counts[batch_index] += np.uint32(1)
                    mark_abs_sum[batch_index] += abs(node_mark)

            if storage.edge_capacity:
                incoming = np.flatnonzero(
                    transmitted & (storage.edge_target[row] == node)
                )
                for edge in incoming.tolist():
                    if bool(eligible_edges[edge]):
                        edge_mark = (
                            adj_accumulator
                            * float(edge_gate_derivative[edge])
                            * float(storage.edge_eligibility_gate[row, edge])
                        )
                        if _accumulate_policy_mark(
                            storage.edge_policy_eligibility_value[row],
                            storage.edge_policy_eligibility_fast_value[row],
                            storage.edge_policy_eligibility_age[row],
                            edge,
                            mark=edge_mark,
                            clip=clip,
                            dual=dual,
                        ):
                            marked_edge_counts[batch_index] += np.uint32(1)
                            mark_abs_sum[batch_index] += abs(edge_mark)
                    source_derivative = float(edge_source_derivative[edge])
                    if source_derivative != 0.0:
                        source = int(storage.edge_source[row, edge])
                        node_value_adjoint[source] += adj_accumulator * source_derivative

    return SubjectVMPolicyDecisionEligibilityBatch(
        tick=int(tick),
        rows=normalized.copy(),
        sampled_actions=action.copy(),
        eligible_output_nodes=eligible_output_counts,
        marked_output_nodes=marked_output_counts,
        eligible_causal_nodes=eligible_node_counts,
        marked_causal_nodes=marked_node_counts,
        eligible_causal_edges=eligible_edge_counts,
        marked_causal_edges=marked_edge_counts,
        score_abs_sum=score_abs_sum,
        mark_abs_sum=mark_abs_sum,
    )


__all__ = [
    "SubjectVMPolicyDecisionEligibilityBatch",
    "SubjectVMPolicyNodeStateAdjointEligibilityBatch",
    "commit_policy_node_state_adjoint_eligibility",
    "commit_sampled_policy_eligibility",
]
