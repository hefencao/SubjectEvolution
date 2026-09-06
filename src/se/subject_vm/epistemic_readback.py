"""Dedicated same-graph epistemic query projection and physical-cost batches."""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np

from .storage import SubjectVMStorage

EPISTEMIC_QUERY_WIDTH = 24


@dataclass(frozen=True)
class SubjectVMEpistemicQueryProjectionBatch:
    rows: np.ndarray
    query_values: np.ndarray
    request_values: np.ndarray
    requested: np.ndarray
    query_path_count: np.ndarray
    request_path_count: np.ndarray
    projection_cost_units: np.ndarray
    physical_energy: np.ndarray


@dataclass(frozen=True)
class SubjectVMEpistemicReadbackPhysicalCostBatch:
    tick: int
    rows: np.ndarray
    projection_cost_units: np.ndarray
    search_cost_units: np.ndarray
    read_cost_units: np.ndarray
    ingress_cost_units: np.ndarray
    total_cost_units: np.ndarray
    energy_cost: np.ndarray

    def normalized(self) -> "SubjectVMEpistemicReadbackPhysicalCostBatch":
        rows = np.asarray(self.rows, dtype=np.int32)
        count = int(rows.size)
        arrays = tuple(
            np.asarray(value, dtype=np.int64)
            for value in (
                self.projection_cost_units,
                self.search_cost_units,
                self.read_cost_units,
                self.ingress_cost_units,
                self.total_cost_units,
            )
        )
        energy = np.asarray(self.energy_cost, dtype=np.float64)
        if int(self.tick) < 0 or np.unique(rows).size != count:
            raise ValueError("epistemic readback cost batch tick/rows are invalid")
        if any(value.shape != (count,) for value in arrays) or energy.shape != (count,):
            raise ValueError("epistemic readback cost batch arrays do not align")
        projection, search, read, ingress, total = arrays
        if any(np.any(value < 0) for value in arrays) or np.any(~np.isfinite(energy)) or np.any(energy < 0.0):
            raise ValueError("epistemic readback physical cost cannot be negative/nonfinite")
        if not np.array_equal(total, projection + search + read + ingress):
            raise ValueError("epistemic readback total cost does not reconstruct")
        return SubjectVMEpistemicReadbackPhysicalCostBatch(
            tick=int(self.tick), rows=rows.copy(),
            projection_cost_units=projection.copy(), search_cost_units=search.copy(),
            read_cost_units=read.copy(), ingress_cost_units=ingress.copy(),
            total_cost_units=total.copy(), energy_cost=energy.copy(),
        )

    @classmethod
    def empty(cls, tick: int, rows: np.ndarray) -> "SubjectVMEpistemicReadbackPhysicalCostBatch":
        normalized = np.asarray(rows, dtype=np.int32)
        zeros = np.zeros(normalized.size, dtype=np.int64)
        return cls(
            tick=int(tick), rows=normalized.copy(),
            projection_cost_units=zeros.copy(), search_cost_units=zeros.copy(),
            read_cost_units=zeros.copy(), ingress_cost_units=zeros.copy(),
            total_cost_units=zeros.copy(), energy_cost=np.zeros(normalized.size, dtype=np.float64),
        ).normalized()


@dataclass
class SubjectVMEpistemicReadbackAccounting:
    projection_calls: int = 0
    projected_rows: int = 0
    query_path_units: int = 0
    request_path_units: int = 0
    projection_cost_units: int = 0
    search_cost_units: int = 0
    read_cost_units: int = 0
    ingress_cost_units: int = 0
    physical_energy: float = 0.0
    selected_contents: int = 0
    inherited_births: int = 0
    mutated_births: int = 0
    port_mutations: int = 0
    query_gate_mutations: int = 0
    request_gate_mutations: int = 0

    def record_projection(self, batch: SubjectVMEpistemicQueryProjectionBatch) -> None:
        self.projection_calls += 1
        self.projected_rows += int(batch.rows.size)
        self.query_path_units += int(np.sum(batch.query_path_count, dtype=np.int64))
        self.request_path_units += int(np.sum(batch.request_path_count, dtype=np.int64))

    def record_settled_cost(self, batch: SubjectVMEpistemicReadbackPhysicalCostBatch) -> None:
        value = batch.normalized()
        self.projection_cost_units += int(np.sum(value.projection_cost_units, dtype=np.int64))
        self.search_cost_units += int(np.sum(value.search_cost_units, dtype=np.int64))
        self.read_cost_units += int(np.sum(value.read_cost_units, dtype=np.int64))
        self.ingress_cost_units += int(np.sum(value.ingress_cost_units, dtype=np.int64))
        self.physical_energy += float(np.sum(value.energy_cost, dtype=np.float64))


def project_epistemic_query(
    storage: SubjectVMStorage,
    rows: np.ndarray,
) -> SubjectVMEpistemicQueryProjectionBatch:
    cfg = storage.cfg.epistemic_readback
    if not cfg.enabled:
        raise RuntimeError("subject_vm epistemic readback is not enabled")
    normalized = np.asarray(rows, dtype=np.int32)
    if normalized.ndim != 1 or (
        normalized.size and (
            np.any(normalized < 0)
            or np.any(normalized >= storage.entity_capacity)
            or np.unique(normalized).size != normalized.size
        )
    ):
        raise ValueError("epistemic query rows must be unique in-capacity indices")
    if normalized.size and np.any(~storage.occupied[normalized]):
        raise ValueError("epistemic query requires occupied SubjectVM rows")

    query = np.zeros((normalized.size, EPISTEMIC_QUERY_WIDTH), dtype=np.float32)
    request = np.zeros(normalized.size, dtype=np.float32)
    query_counts = np.zeros(normalized.size, dtype=np.uint16)
    request_counts = np.zeros(normalized.size, dtype=np.uint16)
    for out, row in enumerate(normalized.tolist()):
        query_nodes = np.flatnonzero(
            storage.node_expressed[row] & (storage.node_epistemic_query_port[row] >= 0)
        )
        request_nodes = np.flatnonzero(
            storage.node_expressed[row] & (storage.node_epistemic_request_gate[row] != 0.0)
        )
        if query_nodes.size > int(cfg.max_query_paths) or request_nodes.size > int(cfg.max_request_paths):
            raise ValueError("epistemic readback projection path count exceeds config")
        query_counts[out] = np.uint16(query_nodes.size)
        request_counts[out] = np.uint16(request_nodes.size)
        for node in query_nodes.tolist():
            port = int(storage.node_epistemic_query_port[row, node])
            query[out, port] += np.float32(
                float(storage.node_state[row, node, 0])
                * float(storage.node_epistemic_query_gate[row, node])
            )
        if request_nodes.size:
            request[out] = np.float32(np.sum(
                storage.node_state[row, request_nodes, 0].astype(np.float64)
                * storage.node_epistemic_request_gate[row, request_nodes].astype(np.float64),
                dtype=np.float64,
            ))
    np.clip(query, -float(cfg.query_clip), float(cfg.query_clip), out=query)
    np.clip(request, -float(cfg.query_clip), float(cfg.query_clip), out=request)
    requested = np.abs(request.astype(np.float64)) >= float(cfg.request_threshold)
    physical = cfg.physical_cost
    if physical.enabled:
        units = (
            query_counts.astype(np.int64) + request_counts.astype(np.int64)
        ) * int(physical.projection_path_cost_units)
        energy = units.astype(np.float64) * float(physical.energy_per_cost_unit)
    else:
        units = np.zeros(normalized.size, dtype=np.int64)
        energy = np.zeros(normalized.size, dtype=np.float64)
    return SubjectVMEpistemicQueryProjectionBatch(
        rows=normalized.copy(), query_values=query, request_values=request,
        requested=requested.astype(bool), query_path_count=query_counts,
        request_path_count=request_counts, projection_cost_units=units,
        physical_energy=energy,
    )


__all__ = [
    "EPISTEMIC_QUERY_WIDTH",
    "SubjectVMEpistemicQueryProjectionBatch",
    "SubjectVMEpistemicReadbackAccounting",
    "SubjectVMEpistemicReadbackPhysicalCostBatch",
    "project_epistemic_query",
]
