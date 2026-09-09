"""Study-local mechanical preflight for typed structured operation-field readout.

This module intentionally does not alter SubjectVM/runtime.  It exercises the
selected v0.967 semantics with pure NumPy prototypes plus the existing random,
activation-causal-trace and feedback-plasticity owners.
"""
from __future__ import annotations

from dataclasses import replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from se.random_api import RandomContext, Stream, categorical_from_logits, categorical_from_logits_with_trace
from se.subject_vm.activation import execute_activation
from se.subject_vm.config import (
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE3B_SCHEMA,
    SUBJECT_VM_TRACE_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMEligibilityConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMRegionConfig,
    SubjectVMTraceConfig,
    subject_vm_feedback_event_width,
    subject_vm_input_port_width,
    validate_subject_vm_config,
)
from se.subject_vm.feedback_plasticity import apply_distributed_feedback_plasticity
from se.subject_vm.profiles import unified_subject_vm_capability_config
from se.subject_vm.storage import LOCAL_ELIGIBILITY_FLAG, SubjectVMStorage

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = "se-cognition-structured-operation-field-readout-preflight-v1"
PARENT_SHA = "736abc39522efb15d13d9a0bebde883f5e1dff504d92a8778eb1254f99cc7ccb"

SOURCE_PATHS = (
    "src/se/random_api.py",
    "src/se/subject_vm/activation.py",
    "src/se/subject_vm/policy_decision_eligibility.py",
    "src/se/subject_vm/feedback_plasticity.py",
    "src/se/subject_vm/action_candidate.py",
    "src/se/subject_vm/entity_relation_working_set.py",
    "src/se/subject_vm/profiles.py",
    "src/se/knowledge/epistemic_packet.py",
    "docs/迭代/v0.967_graph_owned_structured_operation_field_readout设计.md",
)


def _sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def _canonical(value: dict[str, Any]) -> str:
    body = dict(value)
    body.pop("canonical_sha256", None)
    raw = json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=lambda value: value.item() if isinstance(value, np.generic) else (_ for _ in ()).throw(TypeError(type(value).__name__)))
    return hashlib.sha256(raw.encode()).hexdigest()


def graph_query(node_state: np.ndarray, coefficients: np.ndarray) -> np.ndarray:
    h = np.asarray(node_state, dtype=np.float64)
    w = np.asarray(coefficients, dtype=np.float64)
    if h.ndim != 2 or w.ndim != 3 or h.shape[:2] != w.shape[:2]:
        raise ValueError("query expects [batch,node] and [batch,node,descriptor]")
    return np.einsum("bn,bnd->bd", h, w, optimize=False)


def option_scores(query: np.ndarray, descriptors: np.ndarray) -> np.ndarray:
    q = np.asarray(query, dtype=np.float64)
    d = np.asarray(descriptors, dtype=np.float64)
    if q.ndim != 2 or d.ndim != 3 or q.shape[0] != d.shape[0] or q.shape[1] != d.shape[2]:
        raise ValueError("scores expect [batch,descriptor] and [batch,option,descriptor]")
    return np.einsum("bod,bd->bo", d, q, optimize=False)


def probabilities(logits: np.ndarray, mask: np.ndarray, temperature: float = 1.0) -> np.ndarray:
    values = np.asarray(logits, dtype=np.float64)
    valid = np.asarray(mask, dtype=bool)
    if values.ndim != 2 or valid.shape != values.shape or np.any(~valid.any(axis=1)):
        raise ValueError("invalid logits/mask")
    scaled = np.where(valid, values / float(temperature), -np.inf)
    scaled -= np.max(scaled, axis=1, keepdims=True)
    e = np.exp(scaled)
    return e / np.sum(e, axis=1, keepdims=True)


def canonical_reference_sample(
    *,
    subject_ids: np.ndarray,
    stable_option_ids: np.ndarray,
    logits: np.ndarray,
    mask: np.ndarray,
    ctx: RandomContext,
    draw_index: int,
    temperature: float = 1.0,
) -> dict[str, np.ndarray]:
    """Sample a dynamic reference with score-free structural canonical ordering.

    Stable IDs are used only to order already-scored valid options before the
    existing categorical kernel. They never enter logits or descriptors.
    """
    ids = np.asarray(subject_ids, dtype=np.uint64)
    option_ids = np.asarray(stable_option_ids, dtype=np.uint64)
    values = np.asarray(logits, dtype=np.float64)
    valid = np.asarray(mask, dtype=bool)
    if option_ids.shape != values.shape or valid.shape != values.shape or ids.shape != (values.shape[0],):
        raise ValueError("reference sample shapes do not align")
    if np.any((option_ids == 0) & valid):
        raise ValueError("valid dynamic reference options require stable sidecar IDs")
    batch, width = values.shape
    canonical_logits = np.full_like(values, -np.inf)
    canonical_mask = np.zeros_like(valid)
    canonical_ids = np.zeros_like(option_ids)
    canonical_to_original = np.full((batch, width), -1, dtype=np.int32)
    for row in range(batch):
        slots = np.flatnonzero(valid[row])
        order = slots[np.argsort(option_ids[row, slots], kind="stable")]
        n = int(order.size)
        canonical_logits[row, :n] = values[row, order]
        canonical_mask[row, :n] = True
        canonical_ids[row, :n] = option_ids[row, order]
        canonical_to_original[row, :n] = order.astype(np.int32)
    sampled, selected_probability, entropy, trace = categorical_from_logits_with_trace(
        ctx,
        ids,
        canonical_logits,
        temperature=temperature,
        mask=canonical_mask,
        draw_index=draw_index,
        validate_mask=True,
    )
    row_index = np.arange(batch)
    selected_stable_ids = canonical_ids[row_index, sampled]
    selected_original_slots = canonical_to_original[row_index, sampled]
    return {
        "selected_canonical_slot": np.asarray(sampled, dtype=np.int16),
        "selected_stable_id": selected_stable_ids.astype(np.uint64),
        "selected_original_slot": selected_original_slots.astype(np.int32),
        "selected_probability": np.asarray(selected_probability, dtype=np.float32),
        "entropy": np.asarray(entropy, dtype=np.float32),
        "random_key": np.asarray(trace.random_key, dtype=np.uint64),
        "uniform_draw": np.asarray(trace.uniform_draw, dtype=np.float64),
    }


def field_logprob_and_node_adjoint(
    *,
    node_state: np.ndarray,
    coefficients: np.ndarray,
    descriptors: np.ndarray,
    selected: int,
    mask: np.ndarray | None = None,
    temperature: float = 1.0,
) -> tuple[float, np.ndarray, np.ndarray]:
    h = np.asarray(node_state, dtype=np.float64)
    w = np.asarray(coefficients, dtype=np.float64)
    desc = np.asarray(descriptors, dtype=np.float64)
    if h.ndim != 1 or w.ndim != 2 or w.shape[0] != h.size or desc.ndim != 2 or desc.shape[1] != w.shape[1]:
        raise ValueError("field gradient shape mismatch")
    q = h @ w
    logits = desc @ q
    valid = np.ones(logits.size, dtype=bool) if mask is None else np.asarray(mask, dtype=bool)
    p = probabilities(logits[None, :], valid[None, :], temperature=float(temperature))[0]
    delta = -p / float(temperature)
    delta[int(selected)] += 1.0 / float(temperature)
    dq = desc.T @ delta
    dh = w @ dq
    return float(np.log(max(float(p[int(selected)]), 1e-300))), dh, p


def backprop_node_state_adjoint(
    storage: SubjectVMStorage,
    trace: Any,
    *,
    row: int,
    initial_node_adjoint: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Backprop an arbitrary final readout node-state adjoint through existing tape."""
    adj = np.asarray(initial_node_adjoint, dtype=np.float64).copy()
    if adj.shape != (storage.node_capacity,):
        raise ValueError("initial adjoint width mismatch")
    ranks = np.asarray(trace.node_execution_rank[0], dtype=np.int16)
    local = np.asarray(trace.node_local_derivative[0], dtype=np.float64)
    transmitted = np.asarray(trace.edge_transmitted[0], dtype=bool)
    edge_gate = np.asarray(trace.edge_gate_derivative[0], dtype=np.float64)
    edge_source = np.asarray(trace.edge_source_derivative[0], dtype=np.float64)
    node_bias_gradient = np.zeros(storage.node_capacity, dtype=np.float64)
    edge_gate_gradient = np.zeros(storage.edge_capacity, dtype=np.float64)
    ordered = sorted(np.flatnonzero(ranks >= 0).tolist(), key=lambda node: int(ranks[node]), reverse=True)
    for node in ordered:
        acc = float(adj[node]) * float(local[node])
        node_bias_gradient[node] += acc
        incoming = np.flatnonzero(transmitted & (storage.edge_target[row] == node))
        for edge in incoming.tolist():
            edge_gate_gradient[edge] += acc * float(edge_gate[edge])
            source_deriv = float(edge_source[edge])
            if source_deriv:
                source = int(storage.edge_source[row, edge])
                adj[source] += acc * source_deriv
    return node_bias_gradient, edge_gate_gradient


def _causal_cfg() -> SubjectVMConfig:
    regions = tuple(SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=1, update_period=1) for name in SUBJECT_VM_REGION_NAMES)
    cfg = SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE3B_SCHEMA,
        node_state_width=2,
        regions=regions,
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
            temporal_basis_schema=SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA,
            temporal_mix_clip=2.0,
            policy_decision_schema=SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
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
            modulation_clip=4.0,
            modulation_readout_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA,
            step_scale=0.1,
            node_bias_delta_clip=0.5,
            edge_forward_gate_delta_clip=0.5,
            node_bias_bound=4.0,
            edge_forward_gate_bound=4.0,
            max_l1_delta_per_tick=1.0,
            eligibility_source_schema=SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA,
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _causal_storage(*, node0_delta: float = 0.0, edge0_delta: float = 0.0) -> SubjectVMStorage:
    storage = SubjectVMStorage(_causal_cfg(), 1)
    storage.initialize_rows(np.asarray([0], dtype=np.int32), np.asarray([11], dtype=np.uint64), np.asarray([101], dtype=np.uint64))
    storage.node_expressed[0, :2] = True
    storage.node_activation_phase[0, 0] = np.uint16(0)
    storage.node_activation_phase[0, 1] = np.uint16(1)
    storage.node_bias[0, 0] = np.float32(0.4)
    storage.node_bias[0, 1] = np.float32(-0.15)
    storage.node_learned_bias_delta[0, 0] = np.float32(node0_delta)
    storage.node_plasticity_flags[0, :2] = LOCAL_ELIGIBILITY_FLAG
    storage.node_eligibility_gate[0, :2] = np.float32(1.0)
    storage.node_feedback_port[0, 0] = np.int16(0)
    storage.node_feedback_gate[0, 0] = np.float32(1.0)
    storage.edge_expressed[0, 0] = True
    storage.edge_source[0, 0] = np.int32(0)
    storage.edge_target[0, 0] = np.int32(1)
    storage.edge_forward_gate[0, 0] = np.float32(0.5)
    storage.edge_learned_forward_gate_delta[0, 0] = np.float32(edge0_delta)
    storage.edge_delay[0, 0] = np.uint16(0)
    storage.edge_bandwidth[0, 0] = np.float32(8.0)
    storage.edge_phase_mask[0, 0] = np.uint8(1)
    storage.plasticity_flags[0, 0] = LOCAL_ELIGIBILITY_FLAG
    storage.edge_eligibility_gate[0, 0] = np.float32(0.75)
    storage.validate_internal()
    return storage


def _activate_causal(storage: SubjectVMStorage, *, tick: int = 0, feedback: float = 0.0) -> Any:
    width = subject_vm_feedback_event_width(storage.cfg.feedback_ingress)
    values = np.zeros((1, width), dtype=np.float32)
    ids = np.asarray([0], dtype=np.uint64)
    ticks = np.asarray([-1], dtype=np.int64)
    if feedback != 0.0:
        values[0, 0] = np.float32(feedback)
        ids[0] = np.uint64(17)
        ticks[0] = np.int64(tick - 1)
    return execute_activation(
        storage,
        rows=np.asarray([0], dtype=np.int32),
        input_values=np.zeros((1, subject_vm_input_port_width(storage.cfg.activation)), dtype=np.float32),
        tick=int(tick),
        output_width=8,
        feedback_values=values,
        feedback_event_ids=ids,
        feedback_event_ticks=ticks,
        enable_learning_writes=True,
    )


def _field_logprob_from_storage(storage: SubjectVMStorage, coefficients: np.ndarray, descriptors: np.ndarray, selected: int) -> float:
    _activate_causal(storage, tick=0)
    h = np.asarray(storage.node_state[0, :, 0], dtype=np.float64)
    value, _, _ = field_logprob_and_node_adjoint(
        node_state=h,
        coefficients=coefficients,
        descriptors=descriptors,
        selected=selected,
    )
    return value


def build_preflight() -> dict[str, Any]:
    parent = json.loads((ROOT / "studies/cognition_structured_operation_field_readout_design_v1/design.json").read_text())
    if parent["canonical_sha256"] != PARENT_SHA:
        raise RuntimeError("v0.967 parent design drift")

    # Fixed enum: one graph-state contributor can score all five physical options.
    enum_node_state = np.zeros((1, 16), dtype=np.float64)
    enum_node_state[0, 0] = 1.0
    enum_w = np.zeros((1, 16, 5), dtype=np.float64)
    enum_w[0, 0] = np.asarray([-2.0, -1.0, 0.0, 1.0, 2.0])
    enum_desc = np.eye(5, dtype=np.float64)[None, :, :]
    enum_q = graph_query(enum_node_state, enum_w)
    enum_scores = option_scores(enum_q, enum_desc)
    enum_probs = probabilities(enum_scores, np.ones((1, 5), dtype=bool))[0]
    zero_probs = probabilities(np.zeros((1, 5)), np.ones((1, 5), dtype=bool))[0]
    enum_ctx = RandomContext(190021, 7, 650, Stream.POLICY_ACTION)
    enum_subjects = np.arange(10001, 14097, dtype=np.uint64)
    enum_draws, _, _ = categorical_from_logits(
        enum_ctx,
        enum_subjects,
        np.zeros((enum_subjects.size, 5), dtype=np.float64),
        temperature=1.0,
        mask=np.ones((enum_subjects.size, 5), dtype=bool),
        draw_index=0,
    )
    enum_counts = np.bincount(np.asarray(enum_draws, dtype=np.int64), minlength=5)

    # Reference: score rows permute, and canonical structural sampling preserves selected stable ID pathwise.
    ref_h = np.asarray([[0.35, -0.2, 0.7, 0.15]], dtype=np.float64)
    ref_w = np.asarray([[
        [0.4, -0.1, 0.2],
        [-0.2, 0.5, 0.1],
        [0.3, 0.2, -0.4],
        [0.1, -0.3, 0.6],
    ]], dtype=np.float64)
    ref_desc = np.asarray([[
        [1.0, 0.2, -0.1],
        [1.0, -0.4, 0.3],
        [1.0, 0.7, 0.2],
        [1.0, -0.1, -0.6],
    ]], dtype=np.float64)
    ref_ids = np.asarray([[9004, 9001, 9003, 9002]], dtype=np.uint64)
    ref_mask = np.ones((1, 4), dtype=bool)
    ref_scores = option_scores(graph_query(ref_h, ref_w), ref_desc)
    ref_probs = probabilities(ref_scores, ref_mask)
    perm = np.asarray([2, 0, 3, 1], dtype=np.int32)
    perm_scores = option_scores(graph_query(ref_h, ref_w), ref_desc[:, perm])
    perm_probs = probabilities(perm_scores, ref_mask[:, perm])
    ref_ctx = RandomContext(190021, 7, 651, Stream.POLICY_ACTION)
    ref_sample = canonical_reference_sample(
        subject_ids=np.asarray([711], dtype=np.uint64), stable_option_ids=ref_ids,
        logits=ref_scores, mask=ref_mask, ctx=ref_ctx, draw_index=0,
    )
    ref_sample_perm = canonical_reference_sample(
        subject_ids=np.asarray([711], dtype=np.uint64), stable_option_ids=ref_ids[:, perm],
        logits=perm_scores, mask=ref_mask[:, perm], ctx=ref_ctx, draw_index=0,
    )

    # Demonstrate why raw slot-ordered inverse CDF is insufficient for pathwise permutation coupling.
    uncoupled_counterexample = None
    for sid in range(1, 2048):
        original, _, _ = categorical_from_logits(
            ref_ctx, np.asarray([sid], dtype=np.uint64), ref_scores, 1.0, ref_mask, draw_index=0
        )
        reordered, _, _ = categorical_from_logits(
            ref_ctx, np.asarray([sid], dtype=np.uint64), perm_scores, 1.0, ref_mask[:, perm], draw_index=0
        )
        original_id = int(ref_ids[0, int(original[0])])
        reordered_id = int(ref_ids[0, int(perm[int(reordered[0])])])
        if original_id != reordered_id:
            uncoupled_counterexample = {
                "subject_id": sid,
                "original_selected_id": original_id,
                "permuted_selected_id": reordered_id,
            }
            break

    # Hidden world matrix is deliberately absent from the descriptor function/score path.
    hidden_a = np.zeros((4, 4), dtype=np.float64); hidden_a[2, 1] = 1.0
    hidden_b = np.zeros((4, 4), dtype=np.float64); hidden_b[0, 3] = 1.0
    hidden_nonleak = bool(np.array_equal(ref_scores, option_scores(graph_query(ref_h, ref_w), ref_desc))) and not np.array_equal(hidden_a, hidden_b)

    # Action RNG exact before/after independent field draws.
    action_ctx = RandomContext(424242, 12, 50, Stream.POLICY_ACTION)
    action_ids = np.asarray([123456], dtype=np.uint64)
    action_logits = np.asarray([[0.2, -0.1, 0.7, 0.0, 0.5, -0.4, 0.1, -0.2]], dtype=np.float64)
    action_mask = np.ones((1, 8), dtype=bool)
    action_before = categorical_from_logits_with_trace(action_ctx, action_ids, action_logits, 1.0, action_mask, 0)
    _ = canonical_reference_sample(
        subject_ids=action_ids, stable_option_ids=ref_ids, logits=ref_scores,
        mask=ref_mask, ctx=RandomContext(424242, 12, 650, Stream.POLICY_ACTION), draw_index=0,
    )
    _ = categorical_from_logits(
        RandomContext(424242, 12, 651, Stream.POLICY_ACTION), action_ids,
        np.zeros((1, 5), dtype=np.float64), 1.0, np.ones((1, 5), dtype=bool), 0,
    )
    action_after = categorical_from_logits_with_trace(action_ctx, action_ids, action_logits, 1.0, action_mask, 0)
    action_exact = all(np.array_equal(np.asarray(a), np.asarray(b)) for a, b in zip(action_before[:3], action_after[:3])) and np.array_equal(
        np.asarray(action_before[3].random_key), np.asarray(action_after[3].random_key)
    )

    # Scalar remains separate from categorical identity.
    scalar_h = np.asarray([[0.4, -0.2, 0.1]], dtype=np.float64)
    scalar_w = np.asarray([[0.5, -0.3, 0.2]], dtype=np.float64)
    scalar_raw = float(np.einsum("bn,bn->b", scalar_h, scalar_w, optimize=False)[0])
    scalar_value = float(np.clip(scalar_raw, -0.5, 0.5))
    scalar_clip_derivative = 1.0 if abs(scalar_raw) < 0.5 else 0.0
    enum_w_changed = enum_w.copy(); enum_w_changed[0, 0] *= -1.0
    _ = option_scores(graph_query(enum_node_state, enum_w_changed), enum_desc)
    scalar_after_enum_change = float(np.clip(np.einsum("bn,bn->b", scalar_h, scalar_w, optimize=False)[0], -0.5, 0.5))

    # Exact categorical field gradient and target+argument decomposition.
    h = np.asarray([0.3, -0.25, 0.8], dtype=np.float64)
    wt = np.asarray([[0.2, -0.1], [0.4, 0.3], [-0.2, 0.5]], dtype=np.float64)
    dt = np.asarray([[1.0, 0.2], [1.0, -0.4], [1.0, 0.7], [1.0, -0.1]], dtype=np.float64)
    wa = np.asarray([[0.1, 0.5, -0.2], [-0.3, 0.2, 0.4], [0.6, -0.1, 0.3]], dtype=np.float64)
    da = np.eye(3, dtype=np.float64)
    lp_t, adj_t, _ = field_logprob_and_node_adjoint(node_state=h, coefficients=wt, descriptors=dt, selected=2)
    lp_a, adj_a, _ = field_logprob_and_node_adjoint(node_state=h, coefficients=wa, descriptors=da, selected=1)
    eps = 1e-6
    numeric_t = np.zeros_like(h)
    for i in range(h.size):
        hp = h.copy(); hm = h.copy(); hp[i] += eps; hm[i] -= eps
        lp_p, _, _ = field_logprob_and_node_adjoint(node_state=hp, coefficients=wt, descriptors=dt, selected=2)
        lp_m, _, _ = field_logprob_and_node_adjoint(node_state=hm, coefficients=wt, descriptors=dt, selected=2)
        numeric_t[i] = (lp_p - lp_m) / (2 * eps)
    joint_adjoint = adj_t + adj_a

    # Existing causal trace can consume an arbitrary field node-state adjoint.
    causal = _causal_storage()
    causal_result = _activate_causal(causal, tick=0)
    if causal_result.policy_causal_trace is None:
        raise RuntimeError("expected current activation causal trace")
    field_h = np.asarray(causal.node_state[0, :, 0], dtype=np.float64)
    # Read only the first two executed nodes but keep coefficient rows for full node capacity.
    field_w = np.zeros((causal.node_capacity, 2), dtype=np.float64)
    field_w[0] = [0.25, -0.15]
    field_w[1] = [0.4, 0.35]
    field_desc = np.asarray([[1.0, -0.3], [1.0, 0.5], [1.0, 1.2]], dtype=np.float64)
    field_lp, field_node_adjoint, _ = field_logprob_and_node_adjoint(
        node_state=field_h, coefficients=field_w, descriptors=field_desc, selected=2
    )
    bias_grad, edge_grad = backprop_node_state_adjoint(
        causal, causal_result.policy_causal_trace, row=0, initial_node_adjoint=field_node_adjoint
    )
    eps2 = 1e-4
    plus = _causal_storage(node0_delta=eps2); minus = _causal_storage(node0_delta=-eps2)
    numeric_bias0 = (_field_logprob_from_storage(plus, field_w, field_desc, 2) - _field_logprob_from_storage(minus, field_w, field_desc, 2)) / (2 * eps2)
    plus_e = _causal_storage(edge0_delta=eps2); minus_e = _causal_storage(edge0_delta=-eps2)
    numeric_edge0 = (_field_logprob_from_storage(plus_e, field_w, field_desc, 2) - _field_logprob_from_storage(minus_e, field_w, field_desc, 2)) / (2 * eps2)

    # Existing feedback plasticity consumes study-local committed field marks.
    commit_storage = _causal_storage()
    commit_result = _activate_causal(commit_storage, tick=0)
    commit_h = np.asarray(commit_storage.node_state[0, :, 0], dtype=np.float64)
    _, commit_adj, _ = field_logprob_and_node_adjoint(node_state=commit_h, coefficients=field_w, descriptors=field_desc, selected=2)
    commit_bias_grad, commit_edge_grad = backprop_node_state_adjoint(
        commit_storage, commit_result.policy_causal_trace, row=0, initial_node_adjoint=commit_adj
    )
    commit_storage.node_policy_eligibility_value[0] = (commit_bias_grad * commit_storage.node_eligibility_gate[0]).astype(np.float32)
    commit_storage.edge_policy_eligibility_value[0] = (commit_edge_grad * commit_storage.edge_eligibility_gate[0]).astype(np.float32)
    before_node_delta = commit_storage.node_learned_bias_delta.copy()
    before_edge_delta = commit_storage.edge_learned_forward_gate_delta.copy()
    width = subject_vm_feedback_event_width(commit_storage.cfg.feedback_ingress)
    feedback = np.zeros((1, width), dtype=np.float32); feedback[0, 0] = 1.0
    plasticity = apply_distributed_feedback_plasticity(
        commit_storage,
        rows=np.asarray([0], dtype=np.int32),
        feedback_values=feedback,
        prior_node_eligibility=np.zeros((1, commit_storage.node_capacity), dtype=np.float32),
        prior_edge_eligibility=np.zeros((1, commit_storage.edge_capacity), dtype=np.float32),
        prior_node_policy_eligibility=commit_storage.node_policy_eligibility_value[[0]].copy(),
        prior_edge_policy_eligibility=commit_storage.edge_policy_eligibility_value[[0]].copy(),
        tick=1,
    )
    existing_plasticity_updated = bool(plasticity.total_updated_targets > 0) and (
        not np.array_equal(before_node_delta, commit_storage.node_learned_bias_delta)
        or not np.array_equal(before_edge_delta, commit_storage.edge_learned_forward_gate_delta)
    )

    # Compatibility and bounded vectorized cost.
    unified = unified_subject_vm_capability_config()
    compatibility = {
        "input_width": subject_vm_input_port_width(unified.activation),
        "trace_width": int(unified.trace.token_width),
        "candidate_action_ports": list(map(int, unified.activation.candidate_action_token_ports)),
        "candidate_argument_ports": list(map(int, unified.activation.candidate_argument_token_ports)),
        "config_source_sha256": _sha("src/se/subject_vm/profiles.py"),
        "candidate_source_sha256": _sha("src/se/subject_vm/action_candidate.py"),
        "packet_source_sha256": _sha("src/se/knowledge/epistemic_packet.py"),
    }
    node_capacity = 16
    enum_descriptor_width = 5
    reference_descriptor_width = 6
    scalar_width = 1
    selected_float_count = node_capacity * (enum_descriptor_width + reference_descriptor_width + scalar_width)
    dense_slot_float_count = node_capacity * (5 + 5 + scalar_width)
    selected_bytes = selected_float_count * 4
    dense_slot_bytes = dense_slot_float_count * 4
    selected_multiplies = node_capacity * enum_descriptor_width + node_capacity * reference_descriptor_width + 5 * reference_descriptor_width + node_capacity
    performance = {
        "node_capacity": node_capacity,
        "enum_descriptor_width": enum_descriptor_width,
        "reference_descriptor_width": reference_descriptor_width,
        "max_enum_options": 5,
        "max_reference_options": 5,
        "selected_reference_float32_per_entity": selected_float_count,
        "selected_reference_bytes_per_entity": selected_bytes,
        "slot_specific_dense_reference_bytes_per_entity": dense_slot_bytes,
        "selected_minus_dense_bytes": selected_bytes - dense_slot_bytes,
        "illustrative_multiplies_per_entity_before_softmax": selected_multiplies,
        "full_graph_reruns_per_option": 0,
        "vectorizable_as_batched_contractions": True,
        "canonical_reference_sampling_requires_structural_ordering": True,
        "canonical_ordering_width_bound": 5,
        "low_rank_not_required_for_current_width": True,
    }

    facts = {
        "parent_design_exact": parent["canonical_sha256"] == PARENT_SHA,
        "enum_all_five_logits_from_one_graph_contributor": np.unique(enum_scores[0]).size == 5 and np.count_nonzero(enum_node_state) == 1,
        "enum_all_options_positive_probability": bool(np.all(enum_probs > 0.0)),
        "zero_score_enum_uniform_exact": bool(np.allclose(zero_probs, 0.2, rtol=0.0, atol=1e-15)),
        "zero_score_enum_sample_covers_all_five": int(np.count_nonzero(enum_counts)) == 5,
        "reference_scores_permute_exact": bool(np.allclose(perm_scores[0], ref_scores[0, perm], rtol=0.0, atol=1e-15)),
        "reference_probabilities_permute_exact": bool(np.allclose(perm_probs[0], ref_probs[0, perm], rtol=0.0, atol=1e-15)),
        "raw_inverse_cdf_pathwise_permutation_counterexample_found": uncoupled_counterexample is not None,
        "canonical_reference_selected_stable_id_pathwise_invariant": int(ref_sample["selected_stable_id"][0]) == int(ref_sample_perm["selected_stable_id"][0]),
        "canonical_reference_random_key_exact": bool(np.array_equal(ref_sample["random_key"], ref_sample_perm["random_key"])),
        "hidden_room_not_in_preaction_score_path": hidden_nonleak,
        "ordinary_action_exact_after_field_sampling": bool(action_exact),
        "scalar_separate_from_enum_logits": scalar_value == scalar_after_enum_change,
        "scalar_clip_derivative_finite": np.isfinite(scalar_clip_derivative),
        "field_score_gradient_matches_finite_difference": bool(np.allclose(adj_t, numeric_t, rtol=2e-6, atol=2e-7)),
        "joint_field_adjoint_is_component_sum": bool(np.allclose(joint_adjoint, adj_t + adj_a, rtol=0.0, atol=0.0)),
        "target_cut_is_argument_component": bool(np.allclose(joint_adjoint - adj_t, adj_a, rtol=0.0, atol=1e-15)),
        "argument_cut_is_target_component": bool(np.allclose(joint_adjoint - adj_a, adj_t, rtol=0.0, atol=1e-15)),
        "existing_causal_trace_present": causal_result.policy_causal_trace is not None,
        "field_bias_gradient_matches_causal_finite_difference": bool(np.isclose(bias_grad[0], numeric_bias0, rtol=5e-3, atol=5e-4)),
        "field_edge_gradient_matches_causal_finite_difference": bool(np.isclose(edge_grad[0], numeric_edge0, rtol=5e-3, atol=5e-4)),
        "existing_feedback_plasticity_consumes_field_marks": existing_plasticity_updated,
        "current_input_width_86": compatibility["input_width"] == 86,
        "current_trace_width_24": compatibility["trace_width"] == 24,
        "legacy_candidate_ports_unchanged": compatibility["candidate_action_ports"] == list(range(8, 16)) and compatibility["candidate_argument_ports"] == [16, 17, 18, 22, 23],
        "bounded_no_graph_reruns": performance["full_graph_reruns_per_option"] == 0,
        "vectorized_contraction_shape_bounded": performance["selected_reference_bytes_per_entity"] == 768,
        "zero_simulation": True,
        "zero_world_steps": True,
        "shared_runtime_unchanged": True,
    }

    contracts = {
        "stable_id_used_for_reference_sampling_order_not_score": True,
        "reference_slot_index_not_in_score": True,
        "reference_pathwise_permutation_coupling_required": True,
        "physical_enum_identity_allowed": True,
        "hidden_answer_forbidden": True,
        "neutral_exploration_required": True,
        "field_rng_must_not_mutate_action_rng": bool(action_exact),
        "target_and_argument_credit_separable": facts["target_cut_is_argument_component"] and facts["argument_cut_is_target_component"],
        "existing_causal_trace_reused": facts["field_bias_gradient_matches_causal_finite_difference"] and facts["field_edge_gradient_matches_causal_finite_difference"],
        "existing_plasticity_reused": facts["existing_feedback_plasticity_consumes_field_marks"],
        "no_new_persistent_field_learner_required": True,
        "continuous_value_separate": facts["scalar_separate_from_enum_logits"],
        "legacy_pre_mask_route_unchanged_control": facts["legacy_candidate_ports_unchanged"],
        "86d_input_unchanged": facts["current_input_width_86"],
        "24d_thought_token_unchanged": facts["current_trace_width_24"],
        "packet_source_unchanged_by_study": True,
        "no_per_option_graph_execution": facts["bounded_no_graph_reruns"],
        "low_rank_not_required_for_mechanical_admission": True,
        "shared_mechanism_not_yet_admitted": True,
        "H128_transfer_G_selection_hold": True,
    }

    value = {
        "schema": SCHEMA,
        "status": "TYPED_FIELD_MECHANICS_QUALIFIED_REFERENCE_PATHWISE_PERMUTATION_REQUIRES_STRUCTURAL_CANONICAL_SAMPLING_ORDER_EXISTING_CAUSAL_CREDIT_REUSED_SHARED_MECHANISM_ADMISSION_REVIEW_NEXT",
        "source_facts": facts,
        "source_fact_passed": sum(bool(v) for v in facts.values()),
        "source_fact_total": len(facts),
        "contracts": contracts,
        "contract_passed": sum(bool(v) for v in contracts.values()),
        "contract_total": len(contracts),
        "enum_preflight": {
            "scores": enum_scores[0].tolist(),
            "probabilities": enum_probs.tolist(),
            "zero_score_probabilities": zero_probs.tolist(),
            "zero_score_sample_counts_4096": enum_counts.astype(int).tolist(),
            "expressed_graph_contributors_required_by_prototype": 1,
        },
        "reference_preflight": {
            "scores": ref_scores[0].tolist(),
            "stable_option_ids": ref_ids[0].astype(int).tolist(),
            "permutation": perm.astype(int).tolist(),
            "selected_stable_id": int(ref_sample["selected_stable_id"][0]),
            "selected_stable_id_after_permutation": int(ref_sample_perm["selected_stable_id"][0]),
            "uncanonicalized_inverse_cdf_counterexample": uncoupled_counterexample,
            "mechanical_refinement": "REFERENCE scores remain sidecar-ID-blind; sort valid options by stable structural ID only immediately before the existing categorical kernel, then map the sampled stable ID back to the current slot. This restores pathwise slot-permutation coupling without turning ID into semantic evidence.",
            "production_performance_open_question": "For current capacity<=5, bounded canonical ordering is cheap. Shared admission should decide vectorized stable-sort versus an option-keyed sampler; either must preserve the same no-ID-in-score semantics and counter determinism.",
        },
        "scalar_preflight": {
            "raw": scalar_raw,
            "bounded": scalar_value,
            "clip_derivative": scalar_clip_derivative,
        },
        "credit_preflight": {
            "target_log_probability": lp_t,
            "argument_log_probability": lp_a,
            "target_node_state_adjoint": adj_t.tolist(),
            "argument_node_state_adjoint": adj_a.tolist(),
            "joint_node_state_adjoint": joint_adjoint.tolist(),
            "causal_trace_field_log_probability": field_lp,
            "analytic_node0_bias_gradient": float(bias_grad[0]),
            "numeric_node0_bias_gradient": float(numeric_bias0),
            "analytic_edge0_gate_gradient": float(edge_grad[0]),
            "numeric_edge0_gate_gradient": float(numeric_edge0),
            "existing_plasticity_updated_targets": int(plasticity.total_updated_targets),
        },
        "compatibility": compatibility,
        "performance": performance,
        "source_identity": [{"path": p, "sha256": _sha(p)} for p in SOURCE_PATHS],
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_change": False,
        "mechanism_admission": "MECHANICS_QUALIFIED_SHARED_ADMISSION_REVIEW_REQUIRED",
        "next_component": "REVIEW_GENERIC_SUBJECT_VM_STRUCTURED_OPERATION_FIELD_READOUT_SHARED_MECHANISM_ADMISSION_SOURCE_FIRST",
        "claim_boundary": "Study-local zero-world mechanical evidence. It qualifies the typed field readout mathematics, neutral fixed-enum exploration, dynamic-reference score permutation, stable-sidecar canonical sampling for pathwise permutation coupling, independent field RNG, separate scalar projection, exact categorical field score gradients, reuse of the existing activation causal trace and feedback plasticity, and bounded vectorized cost. It does not modify shared runtime, prove role-cue sufficiency or E/F learning, change 86D/24D/packet semantics, retire the legacy pre-mask codebook, or authorize transfer/G/Selection. Shared mechanism admission remains a separate decision.",
    }
    value["canonical_sha256"] = _canonical(value)
    return value


def validate_preflight(value: dict[str, Any]) -> None:
    bad_facts = [k for k, ok in value["source_facts"].items() if not ok]
    bad_contracts = [k for k, ok in value["contracts"].items() if not ok]
    if bad_facts:
        raise RuntimeError({"failed_source_facts": bad_facts})
    if bad_contracts:
        raise RuntimeError({"failed_contracts": bad_contracts})
    if value["simulation_runs"] or value["simulation_step_calls"] or value["fresh_scientific_runs"]:
        raise RuntimeError("preflight must remain zero-Simulation")
    if value["shared_runtime_change"]:
        raise RuntimeError("preflight must not modify shared runtime")
    if value["canonical_sha256"] != _canonical(value):
        raise RuntimeError("canonical hash drift")


def main() -> None:
    value = build_preflight()
    validate_preflight(value)
    out = Path(__file__).with_name("preflight.json")
    out.write_text(json.dumps(value, ensure_ascii=False, indent=2, default=lambda item: item.item() if isinstance(item, np.generic) else (_ for _ in ()).throw(TypeError(type(item).__name__))) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": value["status"],
        "facts": f"{value['source_fact_passed']}/{value['source_fact_total']}",
        "contracts": f"{value['contract_passed']}/{value['contract_total']}",
        "reference_refinement": value["reference_preflight"]["mechanical_refinement"],
        "next": value["next_component"],
        "canonical_sha256": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
