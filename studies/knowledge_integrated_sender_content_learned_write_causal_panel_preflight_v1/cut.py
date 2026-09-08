from __future__ import annotations

from contextlib import AbstractContextManager
from dataclasses import dataclass
from typing import Any

import numpy as np
import se.subject_vm.activation as activation_module


@dataclass
class LearnedWriteCutAccounting:
    calls: int = 0
    routed_rows: int = 0
    modulated_rows: int = 0
    prospective_updated_nodes: int = 0
    prospective_updated_edges: int = 0
    prospective_l1_delta: float = 0.0
    prospective_cost_units: int = 0
    prospective_energy_cost: float = 0.0


class LearnedWriteCut(AbstractContextManager["LearnedWriteCut"]):
    """Call the production writer, then restore only persistent learned arrays."""

    def __init__(self) -> None:
        self.accounting = LearnedWriteCutAccounting()
        self._original: Any = None

    def __enter__(self):
        original = activation_module.apply_distributed_feedback_plasticity
        self._original = original
        accounting = self.accounting

        def wrapped(storage, *args, **kwargs):
            rows = storage._rows(kwargs["rows"])
            before_node = np.asarray(storage.node_learned_bias_delta[rows]).copy()
            before_edge = np.asarray(storage.edge_learned_forward_gate_delta[rows]).copy()
            try:
                batch = original(storage, *args, **kwargs)
                accounting.calls += 1
                accounting.routed_rows += int(np.count_nonzero(batch.feedback_routed))
                accounting.modulated_rows += int(np.count_nonzero(batch.modulation))
                accounting.prospective_updated_nodes += int(np.sum(batch.updated_nodes, dtype=np.int64))
                accounting.prospective_updated_edges += int(np.sum(batch.updated_edges, dtype=np.int64))
                accounting.prospective_l1_delta += float(np.sum(batch.applied_l1_delta, dtype=np.float64))
                accounting.prospective_cost_units += int(np.sum(batch.cost_units, dtype=np.int64))
                accounting.prospective_energy_cost += float(np.sum(batch.energy_cost, dtype=np.float64))
                return batch
            finally:
                storage.node_learned_bias_delta[rows] = before_node
                storage.edge_learned_forward_gate_delta[rows] = before_edge

        activation_module.apply_distributed_feedback_plasticity = wrapped
        return self

    def __exit__(self, exc_type, exc, tb):
        if self._original is not None:
            activation_module.apply_distributed_feedback_plasticity = self._original
        return None
