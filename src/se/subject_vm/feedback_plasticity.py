"""Selector-free endogenous feedback plasticity for Subject VM.

This substrate deliberately does not select a historical event or a single
parameter target.  A feedback-bearing ordinary graph activation yields one
role-neutral modulation scalar through the configured graph readout; the scalar
is then applied in parallel to every still-live *prior* local eligibility carrier.

The feedback carrier itself is never interpreted as reward, value, utility or
polarity.  Its sign can affect learning only through ordinary graph routing and
state.  Updates happen after the current action potentials have been produced,
so they can influence only later behavior.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .config import (
    SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA,
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_EVENT_WIDTH,
    SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_FACT_CAUSAL_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA,
    SUBJECT_VM_MODULATION_FACT_WIDTH,
    subject_vm_prediction_error_feedback_start,
    subject_vm_prediction_error_ingress_enabled,
    subject_vm_recalled_prediction_error_feedback_start,
    subject_vm_recalled_prediction_error_ingress_enabled,
)
from .storage import LOCAL_ELIGIBILITY_FLAG, SubjectVMStorage


@dataclass(frozen=True)
class SubjectVMFeedbackPlasticityBatch:
    tick: int
    rows: np.ndarray
    feedback_routed: np.ndarray
    modulation: np.ndarray
    updated_nodes: np.ndarray
    updated_edges: np.ndarray
    applied_l1_delta: np.ndarray
    cost_units: np.ndarray
    energy_cost: np.ndarray

    @property
    def total_updated_targets(self) -> int:
        return int(np.sum(self.updated_nodes, dtype=np.int64) + np.sum(self.updated_edges, dtype=np.int64))

    @property
    def total_cost_units(self) -> int:
        return int(np.sum(self.cost_units, dtype=np.int64))


@dataclass
class SubjectVMFeedbackPlasticityAccounting:
    inherited_births: int = 0
    mutated_births: int = 0
    node_eligibility_mutations: int = 0
    edge_eligibility_mutations: int = 0
    node_temporal_mix_mutations: int = 0
    edge_temporal_mix_mutations: int = 0
    disabled_carriers: int = 0
    activation_rows: int = 0
    routed_feedback_rows: int = 0
    modulated_rows: int = 0
    updated_nodes: int = 0
    updated_edges: int = 0
    total_applied_l1_delta: float = 0.0
    counted_cost_units: int = 0

    def record(self, batch: SubjectVMFeedbackPlasticityBatch) -> None:
        self.activation_rows += int(batch.rows.size)
        self.routed_feedback_rows += int(np.count_nonzero(batch.feedback_routed))
        self.modulated_rows += int(np.count_nonzero(batch.modulation))
        self.updated_nodes += int(np.sum(batch.updated_nodes, dtype=np.int64))
        self.updated_edges += int(np.sum(batch.updated_edges, dtype=np.int64))
        self.total_applied_l1_delta += float(np.sum(batch.applied_l1_delta, dtype=np.float64))
        self.counted_cost_units += int(np.sum(batch.cost_units, dtype=np.int64))


def _feedback_is_routed(
    storage: SubjectVMStorage,
    *,
    row: int,
    feedback_row: np.ndarray,
) -> bool:
    nodes = np.flatnonzero(
        storage.node_expressed[row] & (storage.node_feedback_port[row] >= 0)
    )
    for node in nodes.tolist():
        port = int(storage.node_feedback_port[row, node])
        if float(feedback_row[port]) * float(storage.node_feedback_gate[row, node]) != 0.0:
            return True
    return False



def _fact_causal_modulation_nodes(
    storage: SubjectVMStorage, *, row: int, feedback_row: np.ndarray
) -> np.ndarray:
    """Return current-tick graph nodes causally rooted in non-Action feedback facts.

    Objective/fact carriers are facts, not values.  Their graph gates/operators
    still determine sign and interpretation.  Own-Action one-hot coordinates
    alone cannot seed this readout, but they may influence any downstream node
    that is also reached from an active fact path.
    """
    expressed = storage.node_expressed[row]
    causal = np.zeros(storage.node_capacity, dtype=bool)
    feedback_ports = storage.node_feedback_port[row]
    neutral_ports = (
        (feedback_ports >= SUBJECT_VM_FEEDBACK_ACTION_WIDTH)
        & (feedback_ports < SUBJECT_VM_FEEDBACK_EVENT_WIDTH)
    )
    if subject_vm_prediction_error_ingress_enabled(storage.cfg.feedback_ingress):
        error_start = subject_vm_prediction_error_feedback_start(storage.cfg.feedback_ingress)
        neutral_ports |= (
            (feedback_ports >= error_start)
            & (feedback_ports < error_start + SUBJECT_VM_MODULATION_FACT_WIDTH)
        )
    if subject_vm_recalled_prediction_error_ingress_enabled(storage.cfg.feedback_ingress):
        recalled_error_start = subject_vm_recalled_prediction_error_feedback_start(
            storage.cfg.feedback_ingress
        )
        neutral_ports |= (
            (feedback_ports >= recalled_error_start)
            & (
                feedback_ports
                < recalled_error_start + SUBJECT_VM_MODULATION_FACT_WIDTH
            )
        )
    seeds = np.flatnonzero(expressed & neutral_ports)
    for node in seeds.tolist():
        port = int(feedback_ports[node])
        if port >= int(feedback_row.size):
            continue
        if float(feedback_row[port]) * float(storage.node_feedback_gate[row, node]) != 0.0:
            causal[node] = True
    if not np.any(causal) or not storage.edge_capacity:
        return causal
    # Current-fact ownership only follows zero-delay, nonzero-gate graph paths.
    # Delayed edges consume prior state and therefore are not current-fact causal.
    changed = True
    while changed:
        changed = False
        for edge in np.flatnonzero(storage.edge_expressed[row]).tolist():
            if int(storage.edge_delay[row, edge]) != 0:
                continue
            source = int(storage.edge_source[row, edge])
            target = int(storage.edge_target[row, edge])
            if not causal[source] or causal[target] or not bool(expressed[target]):
                continue
            gate = float(
                storage.edge_forward_gate[row, edge]
                + storage.edge_learned_forward_gate_delta[row, edge]
            )
            if gate == 0.0:
                continue
            causal[target] = True
            changed = True
    return causal


def _feedback_modulation_state_mask(
    storage: SubjectVMStorage, *, row: int, feedback_row: np.ndarray
) -> np.ndarray:
    schema = storage.cfg.feedback_plasticity.modulation_readout_schema
    if schema == SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA:
        return storage.node_expressed[row].copy()
    if schema in {
        SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_FACT_CAUSAL_SCHEMA,
        SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    }:
        return _fact_causal_modulation_nodes(storage, row=row, feedback_row=feedback_row)
    raise ValueError("unsupported feedback plasticity modulation readout schema")

def _feedback_modulation_value(
    storage: SubjectVMStorage, *, row: int, readout_nodes: np.ndarray
) -> float:
    schema = storage.cfg.feedback_plasticity.modulation_readout_schema
    graph_state = storage.node_state[row, readout_nodes, 0].astype(np.float64)
    if schema in {
        SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA,
    SUBJECT_VM_MODULATION_FACT_WIDTH,
    subject_vm_prediction_error_feedback_start,
    subject_vm_prediction_error_ingress_enabled,
        SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_FACT_CAUSAL_SCHEMA,
    }:
        return float(np.mean(graph_state, dtype=np.float64))
    if schema == SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA:
        gates = storage.node_modulation_gate[row, readout_nodes].astype(np.float64)
        active = gates != 0.0
        if not np.any(active):
            return 0.0
        numerator = float(np.sum(gates[active] * graph_state[active], dtype=np.float64))
        denominator = float(np.sum(np.abs(gates[active]), dtype=np.float64))
        if denominator <= 0.0 or not np.isfinite(denominator):
            raise ValueError("feedback plasticity graph-owned readout normalization is invalid")
        return numerator / denominator
    raise ValueError("unsupported feedback plasticity modulation readout schema")


def apply_distributed_feedback_plasticity(
    storage: SubjectVMStorage,
    *,
    rows: np.ndarray,
    feedback_values: np.ndarray,
    prior_node_eligibility: np.ndarray,
    prior_edge_eligibility: np.ndarray,
    tick: int,
    prior_node_eligibility_fast: np.ndarray | None = None,
    prior_edge_eligibility_fast: np.ndarray | None = None,
    prior_node_policy_eligibility: np.ndarray | None = None,
    prior_node_policy_eligibility_fast: np.ndarray | None = None,
    prior_edge_policy_eligibility: np.ndarray | None = None,
    prior_edge_policy_eligibility_fast: np.ndarray | None = None,
    emission_support_node: np.ndarray | None = None,
    emission_support_edge: np.ndarray | None = None,
) -> SubjectVMFeedbackPlasticityBatch:
    """Apply graph-generated modulation to all prior local eligibility carriers.

    No threshold, winner, event identity or target identity is consulted.  The
    only sparsity comes from the graph's own inherited local-eligibility flags,
    expired/zero carriers, absent feedback routing, and numerical parameter
    bounds.  A global L1 envelope, when active, scales all surviving candidates
    proportionally instead of choosing among them.
    """
    cfg = storage.cfg.feedback_plasticity
    if not cfg.enabled:
        raise ValueError("subject_vm feedback plasticity is disabled")

    normalized = storage._rows(rows)
    feedback = np.asarray(feedback_values, dtype=np.float32)
    node_prior = np.asarray(prior_node_eligibility, dtype=np.float32)
    edge_prior = np.asarray(prior_edge_eligibility, dtype=np.float32)
    node_fast = np.zeros_like(node_prior) if prior_node_eligibility_fast is None else np.asarray(prior_node_eligibility_fast, dtype=np.float32)
    edge_fast = np.zeros_like(edge_prior) if prior_edge_eligibility_fast is None else np.asarray(prior_edge_eligibility_fast, dtype=np.float32)
    node_policy_prior = np.zeros_like(node_prior) if prior_node_policy_eligibility is None else np.asarray(prior_node_policy_eligibility, dtype=np.float32)
    node_policy_fast = np.zeros_like(node_prior) if prior_node_policy_eligibility_fast is None else np.asarray(prior_node_policy_eligibility_fast, dtype=np.float32)
    edge_policy_prior = np.zeros_like(edge_prior) if prior_edge_policy_eligibility is None else np.asarray(prior_edge_policy_eligibility, dtype=np.float32)
    edge_policy_fast = np.zeros_like(edge_prior) if prior_edge_policy_eligibility_fast is None else np.asarray(prior_edge_policy_eligibility_fast, dtype=np.float32)
    if feedback.ndim != 2 or feedback.shape[0] != normalized.size:
        raise ValueError("feedback plasticity feedback batch must align with rows")
    if node_prior.shape != (normalized.size, storage.node_capacity):
        raise ValueError("feedback plasticity prior node eligibility shape mismatch")
    if edge_prior.shape != (normalized.size, storage.edge_capacity):
        raise ValueError("feedback plasticity prior edge eligibility shape mismatch")
    if (
        node_fast.shape != node_prior.shape
        or edge_fast.shape != edge_prior.shape
        or node_policy_prior.shape != node_prior.shape
        or node_policy_fast.shape != node_prior.shape
        or edge_policy_prior.shape != edge_prior.shape
        or edge_policy_fast.shape != edge_prior.shape
    ):
        raise ValueError("feedback plasticity temporal basis shape mismatch")
    if emission_support_node is not None:
        support = np.asarray(emission_support_node, dtype=np.float32)
        if support.shape != node_prior.shape:
            raise ValueError("emission support node mask shape mismatch")
        node_prior = node_prior * support
        node_fast = node_fast * support
        node_policy_prior = node_policy_prior * support
        node_policy_fast = node_policy_fast * support
    if emission_support_edge is not None:
        support_e = np.asarray(emission_support_edge, dtype=np.float32)
        if support_e.shape != edge_prior.shape:
            raise ValueError("emission support edge mask shape mismatch")
        edge_prior = edge_prior * support_e
        edge_fast = edge_fast * support_e
        edge_policy_prior = edge_policy_prior * support_e
        edge_policy_fast = edge_policy_fast * support_e
    if (
        np.any(~np.isfinite(feedback))
        or np.any(~np.isfinite(node_prior))
        or np.any(~np.isfinite(edge_prior))
        or np.any(~np.isfinite(node_fast))
        or np.any(~np.isfinite(edge_fast))
        or np.any(~np.isfinite(node_policy_prior))
        or np.any(~np.isfinite(node_policy_fast))
        or np.any(~np.isfinite(edge_policy_prior))
        or np.any(~np.isfinite(edge_policy_fast))
    ):
        raise ValueError("feedback plasticity inputs must be finite")

    nrows = normalized.size
    routed = np.zeros(nrows, dtype=bool)
    modulation = np.zeros(nrows, dtype=np.float32)
    updated_nodes = np.zeros(nrows, dtype=np.uint32)
    updated_edges = np.zeros(nrows, dtype=np.uint32)
    applied_l1 = np.zeros(nrows, dtype=np.float32)
    cost_units = np.zeros(nrows, dtype=np.int64)
    energy_cost = np.zeros(nrows, dtype=np.float64)

    for batch_index, row in enumerate(normalized.tolist()):
        readout_nodes = _feedback_modulation_state_mask(
            storage, row=row, feedback_row=feedback[batch_index]
        )
        if storage.cfg.feedback_plasticity.modulation_readout_schema == SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_MEAN_EXPRESSED_SCHEMA:
            is_routed = _feedback_is_routed(storage, row=row, feedback_row=feedback[batch_index])
        else:
            is_routed = bool(np.any(readout_nodes))
        if not is_routed:
            continue
        routed[batch_index] = True
        if not np.any(readout_nodes):
            continue

        mod = _feedback_modulation_value(
            storage, row=row, readout_nodes=readout_nodes
        )
        mod = float(np.clip(mod, -float(cfg.modulation_clip), float(cfg.modulation_clip)))
        if not np.isfinite(mod):
            raise ValueError("feedback plasticity endogenous modulation must be finite")
        modulation[batch_index] = np.float32(mod)
        if mod == 0.0:
            continue

        expressed_nodes = storage.node_expressed[row]
        decision_source = (
            cfg.eligibility_source_schema
            == SUBJECT_VM_FEEDBACK_PLASTICITY_ELIGIBILITY_POLICY_DECISION_SCHEMA
        )
        node_effective = (
            node_policy_prior[batch_index].astype(np.float64)
            if decision_source
            else node_prior[batch_index].astype(np.float64)
        )
        edge_effective = (
            edge_policy_prior[batch_index].astype(np.float64)
            if decision_source
            else edge_prior[batch_index].astype(np.float64)
        )
        if storage.cfg.eligibility.temporal_basis_schema == SUBJECT_VM_ELIGIBILITY_TEMPORAL_BASIS_DUAL_SCHEMA:
            node_effective = node_effective + storage.node_eligibility_temporal_mix[row].astype(np.float64) * (
                node_policy_fast[batch_index].astype(np.float64)
                if decision_source
                else node_fast[batch_index].astype(np.float64)
            )
            edge_effective = edge_effective + storage.edge_eligibility_temporal_mix[row].astype(np.float64) * (
                edge_policy_fast[batch_index].astype(np.float64)
                if decision_source
                else edge_fast[batch_index].astype(np.float64)
            )
        node_mask = (
            expressed_nodes
            & ((storage.node_plasticity_flags[row] & LOCAL_ELIGIBILITY_FLAG) != 0)
            & (node_effective != 0.0)
        )
        edge_mask = (
            storage.edge_expressed[row]
            & ((storage.plasticity_flags[row] & LOCAL_ELIGIBILITY_FLAG) != 0)
            & (edge_effective != 0.0)
        )
        node_indices = np.flatnonzero(node_mask)
        edge_indices = np.flatnonzero(edge_mask)
        if node_indices.size == 0 and edge_indices.size == 0:
            continue

        node_delta = (
            node_effective[node_indices]
            * mod
            * float(cfg.step_scale)
        )
        edge_delta = (
            edge_effective[edge_indices]
            * mod
            * float(cfg.step_scale)
        )
        if node_delta.size:
            node_delta = np.clip(
                node_delta,
                -float(cfg.node_bias_delta_clip),
                float(cfg.node_bias_delta_clip),
            )
        if edge_delta.size:
            edge_delta = np.clip(
                edge_delta,
                -float(cfg.edge_forward_gate_delta_clip),
                float(cfg.edge_forward_gate_delta_clip),
            )

        l1 = float(np.sum(np.abs(node_delta), dtype=np.float64) + np.sum(np.abs(edge_delta), dtype=np.float64))
        scale = 1.0 if l1 == 0.0 or l1 <= float(cfg.max_l1_delta_per_tick) else float(cfg.max_l1_delta_per_tick) / l1
        node_delta *= scale
        edge_delta *= scale

        node_applied = 0
        edge_applied = 0
        row_l1 = 0.0
        for local_index, node in enumerate(node_indices.tolist()):
            base = float(storage.node_bias[row, node])
            learned = float(storage.node_learned_bias_delta[row, node])
            current = base + learned
            next_value = float(np.clip(
                current + float(node_delta[local_index]),
                -float(cfg.node_bias_bound),
                float(cfg.node_bias_bound),
            ))
            delta = next_value - current
            if delta == 0.0:
                continue
            storage.node_learned_bias_delta[row, node] = np.float32(next_value - base)
            node_applied += 1
            row_l1 += abs(delta)
        for local_index, edge in enumerate(edge_indices.tolist()):
            base = float(storage.edge_forward_gate[row, edge])
            learned = float(storage.edge_learned_forward_gate_delta[row, edge])
            current = base + learned
            next_value = float(np.clip(
                current + float(edge_delta[local_index]),
                -float(cfg.edge_forward_gate_bound),
                float(cfg.edge_forward_gate_bound),
            ))
            delta = next_value - current
            if delta == 0.0:
                continue
            storage.edge_learned_forward_gate_delta[row, edge] = np.float32(next_value - base)
            edge_applied += 1
            row_l1 += abs(delta)

        updated_nodes[batch_index] = np.uint32(node_applied)
        updated_edges[batch_index] = np.uint32(edge_applied)
        applied_l1[batch_index] = np.float32(row_l1)
        target_count = node_applied + edge_applied
        if target_count and cfg.physical_cost.enabled:
            units = int(cfg.physical_cost.update_base_cost_units) + target_count * int(
                cfg.physical_cost.per_updated_target_cost_units
            )
            cost_units[batch_index] = np.int64(units)
            energy_cost[batch_index] = float(units) * float(cfg.physical_cost.energy_per_cost_unit)

    return SubjectVMFeedbackPlasticityBatch(
        tick=int(tick),
        rows=normalized.copy(),
        feedback_routed=routed,
        modulation=modulation,
        updated_nodes=updated_nodes,
        updated_edges=updated_edges,
        applied_l1_delta=applied_l1,
        cost_units=cost_units,
        energy_cost=energy_cost,
    )


__all__ = [
    "SubjectVMFeedbackPlasticityAccounting",
    "SubjectVMFeedbackPlasticityBatch",
    "apply_distributed_feedback_plasticity",
]
