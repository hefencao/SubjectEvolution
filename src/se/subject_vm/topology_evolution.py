"""Role-neutral bounded Subject Graph birth evolution and maintenance cost.

SG-06A exposes generic graph structure as hereditary standing variation without
assigning semantics to node positions, ports, activation periods, base biases,
retained-state coefficients, modulation-readout gates, edge routes, outcomes, or action coordinates.  The module owns only accounting and content-independent physical
maintenance pricing; actual birth mutation is performed by ``lifecycle.py`` so
it shares the existing stable-owner inheritance boundary.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SubjectVMTopologyPhysicalCostBatch:
    """Content-independent maintenance cost for expressed graph structure."""

    tick: int
    rows: np.ndarray
    expressed_node_count: np.ndarray
    expressed_edge_count: np.ndarray
    counted_cost_units: np.ndarray
    energy_cost: np.ndarray

    @property
    def total_expressed_nodes(self) -> int:
        return int(np.sum(self.expressed_node_count, dtype=np.int64))

    @property
    def total_expressed_edges(self) -> int:
        return int(np.sum(self.expressed_edge_count, dtype=np.int64))

    @property
    def total_counted_cost_units(self) -> int:
        return int(np.sum(self.counted_cost_units, dtype=np.int64))

    @property
    def total_physical_energy(self) -> float:
        return float(np.sum(self.energy_cost, dtype=np.float64))


@dataclass
class SubjectVMTopologyEvolutionAccounting:
    inherited_births: int = 0
    mutated_births: int = 0
    node_expression_mutations: int = 0
    node_operator_mutations: int = 0
    node_phase_mutations: int = 0
    node_period_mutations: int = 0
    node_bias_mutations: int = 0
    node_input_mutations: int = 0
    node_input_presence_mutations: int = 0
    node_input_address_mutations: int = 0
    node_input_address_suppressed_by_presence: int = 0
    node_input_address_unbound_noops: int = 0
    node_input_address_same_noops: int = 0
    node_trace_mutations: int = 0
    node_output_mutations: int = 0
    node_modulation_mutations: int = 0
    node_structured_operation_field_readout_mutations: int = 0
    node_retention_mutations: int = 0
    edge_expression_mutations: int = 0
    edge_routing_mutations: int = 0
    edge_parameter_mutations: int = 0
    neutralized_nodes: int = 0
    neutralized_edges: int = 0
    neutralized_excess_nodes: int = 0
    neutralized_excess_edges: int = 0
    birth_mutation_cost_units: int = 0
    maintenance_batches: int = 0
    maintenance_rows: int = 0
    expressed_node_ticks: int = 0
    expressed_edge_ticks: int = 0
    maintenance_cost_units: int = 0
    physical_energy: float = 0.0

    def record_maintenance(self, batch: SubjectVMTopologyPhysicalCostBatch) -> None:
        self.maintenance_batches += 1
        self.maintenance_rows += int(batch.rows.size)
        self.expressed_node_ticks += batch.total_expressed_nodes
        self.expressed_edge_ticks += batch.total_expressed_edges
        self.maintenance_cost_units += batch.total_counted_cost_units
        self.physical_energy += batch.total_physical_energy


def build_topology_physical_cost_batch(
    storage: object, *, rows: np.ndarray, tick: int
) -> SubjectVMTopologyPhysicalCostBatch:
    """Price expressed nodes/edges without reading their ports, gates or values."""
    normalized = storage._rows(rows)
    node_counts = np.count_nonzero(
        storage.node_expressed[normalized], axis=1
    ).astype(np.uint16)
    edge_counts = np.count_nonzero(
        storage.edge_expressed[normalized], axis=1
    ).astype(np.uint16)
    cfg = storage.cfg.topology_evolution
    if cfg.enabled:
        if np.any(node_counts > int(cfg.max_expressed_nodes)):
            raise ValueError("subject_vm expressed node count exceeds topology bound")
        if np.any(edge_counts > int(cfg.max_expressed_edges)):
            raise ValueError("subject_vm expressed edge count exceeds topology bound")
    physical = cfg.physical_cost
    if physical.enabled:
        units = (
            node_counts.astype(np.int64) * int(physical.active_node_cost_units)
            + edge_counts.astype(np.int64) * int(physical.active_edge_cost_units)
        )
        energy = units.astype(np.float64) * float(physical.energy_per_cost_unit)
    else:
        units = np.zeros(normalized.size, dtype=np.int64)
        energy = np.zeros(normalized.size, dtype=np.float64)
    return SubjectVMTopologyPhysicalCostBatch(
        tick=int(tick),
        rows=normalized.copy(),
        expressed_node_count=node_counts,
        expressed_edge_count=edge_counts,
        counted_cost_units=units,
        energy_cost=energy,
    )


__all__ = [
    "SubjectVMTopologyEvolutionAccounting",
    "SubjectVMTopologyPhysicalCostBatch",
    "build_topology_physical_cost_batch",
]
