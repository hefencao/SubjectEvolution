"""Role-neutral sampled-policy causal eligibility for Subject VM outputs.

This owner runs only after the ordinary categorical policy draw has committed an
Action.  It records the local score-function derivative of that sampled policy
event with respect to Subject VM output-node bias parameters.  It does not read
world outcomes, feedback, reward/value, response/contest phases, or historical
event identity, and it cannot affect the Action that created the mark.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .activation import OP_LINEAR, OP_RETAINED_LINEAR, OP_RETAINED_TANH, OP_TANH
from .config import (
    SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA,
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA,
)
from .storage import LOCAL_ELIGIBILITY_FLAG, SubjectVMStorage


@dataclass(frozen=True)
class SubjectVMPolicyDecisionEligibilityBatch:
    tick: int
    rows: np.ndarray
    sampled_actions: np.ndarray
    eligible_output_nodes: np.ndarray
    marked_output_nodes: np.ndarray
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
    """Derivative of this tick's output-node value wrt its learned bias.

    Only nodes executed on this tick receive a current decision mark.  For
    linear operators the derivative is one away from the activation clip.  For
    tanh operators the derivative is reconstructed from the bounded current
    state.  This is a local causal derivative, not backpropagation through
    upstream graph structure.
    """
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


def commit_sampled_policy_eligibility(
    storage: SubjectVMStorage,
    *,
    rows: np.ndarray,
    sampled_actions: np.ndarray,
    logits: np.ndarray,
    action_mask: np.ndarray,
    temperature: float,
    tick: int,
) -> SubjectVMPolicyDecisionEligibilityBatch:
    """Commit decision-conditioned output-node eligibility after Action sample."""
    cfg = storage.cfg.eligibility
    if cfg.policy_decision_schema != SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA:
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

    eligible_counts = np.zeros(normalized.size, dtype=np.uint32)
    marked_counts = np.zeros(normalized.size, dtype=np.uint32)
    score_abs_sum = np.sum(np.abs(scores), axis=1, dtype=np.float64)
    mark_abs_sum = np.zeros(normalized.size, dtype=np.float64)
    output_clip = float(storage.cfg.activation.output_clip)
    clip = float(cfg.clip)
    dual = cfg.temporal_basis_schema == SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA

    for batch_index, row in enumerate(normalized.tolist()):
        all_output_nodes = np.flatnonzero(
            storage.node_expressed[row] & (storage.node_output_port[row] >= 0)
        )
        output_nodes = np.flatnonzero(
            storage.node_expressed[row]
            & (storage.node_output_port[row] >= 0)
            & ((storage.node_plasticity_flags[row] & LOCAL_ELIGIBILITY_FLAG) != 0)
        )
        eligible_counts[batch_index] = np.uint32(output_nodes.size)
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
            if mark == 0.0:
                continue
            if not np.isfinite(mark):
                raise ValueError("subject_vm sampled-policy eligibility mark must be finite")
            slow = float(storage.node_policy_eligibility_value[row, node]) + mark
            storage.node_policy_eligibility_value[row, node] = np.float32(
                np.clip(slow, -clip, clip)
            )
            if dual:
                fast = float(storage.node_policy_eligibility_fast_value[row, node]) + mark
                storage.node_policy_eligibility_fast_value[row, node] = np.float32(
                    np.clip(fast, -clip, clip)
                )
            storage.node_policy_eligibility_age[row, node] = np.uint16(0)
            marked_counts[batch_index] += np.uint32(1)
            mark_abs_sum[batch_index] += abs(mark)

    return SubjectVMPolicyDecisionEligibilityBatch(
        tick=int(tick),
        rows=normalized.copy(),
        sampled_actions=action.copy(),
        eligible_output_nodes=eligible_counts,
        marked_output_nodes=marked_counts,
        score_abs_sum=score_abs_sum,
        mark_abs_sum=mark_abs_sum,
    )


__all__ = [
    "SubjectVMPolicyDecisionEligibilityBatch",
    "commit_sampled_policy_eligibility",
]
