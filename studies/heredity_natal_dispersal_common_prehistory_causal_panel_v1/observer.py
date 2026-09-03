from __future__ import annotations

import hashlib
import statistics
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any, Iterator

import numpy as np

from se.evolution.lifecycle import genetic_parentage_request_indices, joint_reproduction_birth_request_indices
from se.subject_vm.storage import SubjectVMStorage
import se.runtime.state as state_module


@dataclass
class NatalSettlementAudit:
    calls: int = 0
    rows: int = 0
    nonzero_realized_rows: int = 0
    requested_distance_sum: float = 0.0
    affordable_distance_sum: float = 0.0
    realized_distance_sum: float = 0.0
    energy_debit_sum: float = 0.0

    def payload(self) -> dict[str, Any]:
        denom = self.rows if self.rows else 1
        return {
            'calls': int(self.calls),
            'rows': int(self.rows),
            'nonzero_realized_rows': int(self.nonzero_realized_rows),
            'requested_distance_sum': float(self.requested_distance_sum),
            'affordable_distance_sum': float(self.affordable_distance_sum),
            'realized_distance_sum': float(self.realized_distance_sum),
            'energy_debit_sum': float(self.energy_debit_sum),
            'requested_distance_mean_per_row': float(self.requested_distance_sum / denom) if self.rows else 0.0,
            'realized_distance_mean_per_row': float(self.realized_distance_sum / denom) if self.rows else 0.0,
            'energy_debit_mean_per_row': float(self.energy_debit_sum / denom) if self.rows else 0.0,
        }

    def add(self, other: 'NatalSettlementAudit') -> None:
        self.calls += other.calls
        self.rows += other.rows
        self.nonzero_realized_rows += other.nonzero_realized_rows
        self.requested_distance_sum += other.requested_distance_sum
        self.affordable_distance_sum += other.affordable_distance_sum
        self.realized_distance_sum += other.realized_distance_sum
        self.energy_debit_sum += other.energy_debit_sum


@contextmanager
def recording_natal_settlement() -> Iterator[NatalSettlementAudit]:
    audit = NatalSettlementAudit()
    original = state_module.settle_natal_dispersal

    def wrapped(**kwargs):
        result = original(**kwargs)
        requested = np.asarray(result.requested_distance, dtype=np.float64)
        affordable = np.asarray(result.affordable_distance, dtype=np.float64)
        realized = np.asarray(result.realized_distance, dtype=np.float64)
        debit = np.asarray(result.energy_debit, dtype=np.float64)
        rows = int(requested.size)
        audit.calls += 1
        audit.rows += rows
        audit.nonzero_realized_rows += int(np.count_nonzero(realized > 1e-12))
        audit.requested_distance_sum += float(requested.sum(dtype=np.float64))
        audit.affordable_distance_sum += float(affordable.sum(dtype=np.float64))
        audit.realized_distance_sum += float(realized.sum(dtype=np.float64))
        audit.energy_debit_sum += float(debit.sum(dtype=np.float64))
        return result

    state_module.settle_natal_dispersal = wrapped
    try:
        yield audit
    finally:
        state_module.settle_natal_dispersal = original


def _structural_signature(storage: SubjectVMStorage, row: int) -> str:
    h = hashlib.sha256()
    for name in SubjectVMStorage.structural_array_names():
        value = np.asarray(getattr(storage, name)[row])
        h.update(name.encode('utf-8'))
        h.update(value.dtype.str.encode('utf-8'))
        h.update(str(value.shape).encode('utf-8'))
        h.update(value.tobytes())
    return h.hexdigest()


def structural_signature_by_entity(simulation: Any) -> dict[int, str]:
    storage = simulation.subject_vm.storage
    if storage is None:
        raise RuntimeError('spatial structural observer requires SubjectVM storage')
    alive = np.flatnonzero(simulation.entities.alive).astype(np.int32)
    return {
        int(simulation.entities.entity_id[row]): _structural_signature(storage, int(row))
        for row in alive.tolist()
    }


def _cells(simulation: Any, rows: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    cfg = simulation.cfg
    x = np.asarray(simulation.entities.x[rows], dtype=np.float64)
    y = np.asarray(simulation.entities.y[rows], dtype=np.float64)
    gx, gy = int(cfg.world.grid_x), int(cfg.world.grid_y)
    cx = np.floor(x / float(cfg.world.width) * gx).astype(np.int64) % gx
    cy = np.floor(y / float(cfg.world.height) * gy).astype(np.int64) % gy
    return cx, cy


def _cheb_pair(cx: np.ndarray, cy: np.ndarray, i: int, j: int, gx: int, gy: int) -> int:
    dx = min((int(cx[i]) - int(cx[j])) % gx, (int(cx[j]) - int(cx[i])) % gx)
    dy = min((int(cy[i]) - int(cy[j])) % gy, (int(cy[j]) - int(cy[i])) % gy)
    return max(dx, dy)


def _summary(values: list[float]) -> dict[str, Any]:
    if not values:
        return {'count': 0, 'min': None, 'median': None, 'mean': None, 'max': None}
    return {
        'count': len(values),
        'min': float(min(values)),
        'median': float(statistics.median(values)),
        'mean': float(statistics.mean(values)),
        'max': float(max(values)),
    }


def spatial_snapshot(simulation: Any, physical_parent_by_child: dict[int, int] | None = None) -> dict[str, Any]:
    alive = np.flatnonzero(simulation.entities.alive).astype(np.int32)
    if alive.size == 0:
        raise RuntimeError('spatial endpoint requires at least one alive entity')
    storage = simulation.subject_vm.storage
    if storage is None:
        raise RuntimeError('spatial endpoint requires SubjectVM storage')
    ids = np.asarray(simulation.entities.entity_id[alive], dtype=np.uint64)
    sigs = [_structural_signature(storage, int(row)) for row in alive.tolist()]
    classes: dict[str, int] = {}
    for sig in sigs:
        classes[sig] = classes.get(sig, 0) + 1
    cx, cy = _cells(simulation, alive)
    gx, gy = int(simulation.cfg.world.grid_x), int(simulation.cfg.world.grid_y)
    different_neighbor = np.zeros(alive.size, dtype=bool)
    same_edges = 0
    local_edges = 0
    nearest: list[float] = []
    for i in range(alive.size):
        nearest_i: int | None = None
        for j in range(alive.size):
            if i == j or sigs[i] == sigs[j]:
                continue
            d = _cheb_pair(cx, cy, i, j, gx, gy)
            nearest_i = d if nearest_i is None else min(nearest_i, d)
            if d <= 1:
                different_neighbor[i] = True
        if nearest_i is not None:
            nearest.append(float(nearest_i))
        for j in range(i + 1, alive.size):
            if _cheb_pair(cx, cy, i, j, gx, gy) <= 1:
                local_edges += 1
                same_edges += int(sigs[i] == sigs[j])
    n = int(alive.size)
    counts = np.asarray(list(classes.values()), dtype=np.float64)
    expected = float(np.sum(counts * (counts - 1.0)) / (n * (n - 1.0))) if n > 1 else 0.0
    same_fraction = float(same_edges / local_edges) if local_edges else 0.0

    parent_child_distances: list[float] = []
    age_bins = {
        '0_63': [], '64_127': [], '128_255': [], '256_511': [], '512_1024': [], '1025_plus': []
    }
    if physical_parent_by_child:
        id_to_local = {int(eid): i for i, eid in enumerate(ids.tolist())}
        id_to_row = {int(eid): int(row) for eid, row in zip(ids.tolist(), alive.tolist(), strict=True)}
        for child_id, parent_id in physical_parent_by_child.items():
            if child_id not in id_to_local or parent_id not in id_to_local:
                continue
            ci, pi = id_to_local[child_id], id_to_local[parent_id]
            d = float(_cheb_pair(cx, cy, ci, pi, gx, gy))
            parent_child_distances.append(d)
            age = int(simulation.entities.age[id_to_row[child_id]])
            if age <= 63: key='0_63'
            elif age <= 127: key='64_127'
            elif age <= 255: key='128_255'
            elif age <= 511: key='256_511'
            elif age <= 1024: key='512_1024'
            else: key='1025_plus'
            age_bins[key].append(d)
    age_payload = {
        key: {
            'pair_count': len(vals),
            'distance_median_cells': float(statistics.median(vals)) if vals else None,
            'within_one_cell_fraction': float(sum(v <= 1 for v in vals) / len(vals)) if vals else None,
        }
        for key, vals in age_bins.items()
    }
    return {
        'alive_count': n,
        'structural_class_count': len(classes),
        'alive_different_structural_class_neighbor_fraction_within_one_cell': float(different_neighbor.mean()),
        'local_edge_count': int(local_edges),
        'same_structural_class_local_edge_fraction': same_fraction,
        'random_label_same_class_expectation': expected,
        'same_structural_class_local_edge_excess': float(same_fraction - expected),
        'nearest_different_structural_class_cell_distance': _summary(nearest),
        'post_landmark_alive_physical_parent_child_distance': _summary(parent_child_distances),
        'post_landmark_alive_physical_parent_child_by_age': age_payload,
    }


def acting_parent_entity_ids(allocation: Any) -> list[int]:
    requests = allocation.requests
    count = int(allocation.size)
    if count == 0:
        return []
    joint = requests.joint_participation
    joint_rows: set[int] = set()
    result: set[int] = set()
    if joint is not None:
        indices = joint_reproduction_birth_request_indices(joint, expected_birth_count=count)
        joint_rows.update(int(v) for v in indices.tolist())
        result.update(int(v) for v in np.asarray(joint.participant_a_entity_ids, dtype=np.uint64).tolist())
        result.update(int(v) for v in np.asarray(joint.participant_b_entity_ids, dtype=np.uint64).tolist())
    for i, eid in enumerate(np.asarray(requests.parent_entity_ids, dtype=np.uint64).tolist()):
        if i not in joint_rows:
            result.add(int(eid))
    return sorted(result)


def record_physical_parent_map(allocation: Any, mapping: dict[int, int]) -> None:
    if not allocation.size:
        return
    children = np.asarray(allocation.offspring_entity_ids, dtype=np.uint64)
    parents = np.asarray(allocation.requests.parent_entity_ids, dtype=np.uint64)
    if children.shape != parents.shape:
        raise RuntimeError('physical parent map allocation mismatch')
    for child, parent in zip(children.tolist(), parents.tolist(), strict=True):
        mapping[int(child)] = int(parent)


def cross_structural_two_parent_birth_count(allocation: Any, pre_structure_by_entity: dict[int, str]) -> tuple[int, int]:
    parentage = allocation.requests.genetic_parentage
    if parentage is None:
        return 0, 0
    indices = genetic_parentage_request_indices(parentage, expected_birth_count=int(allocation.size))
    total = int(indices.size)
    cross = 0
    for a, b in zip(
        np.asarray(parentage.parent_a_entity_ids, dtype=np.uint64).tolist(),
        np.asarray(parentage.parent_b_entity_ids, dtype=np.uint64).tolist(),
        strict=True,
    ):
        a_i, b_i = int(a), int(b)
        if a_i not in pre_structure_by_entity or b_i not in pre_structure_by_entity:
            raise RuntimeError('two-parent structural observer missing pre-step parent')
        cross += int(pre_structure_by_entity[a_i] != pre_structure_by_entity[b_i])
    return total, cross


__all__ = [
    'NatalSettlementAudit', 'recording_natal_settlement', 'structural_signature_by_entity',
    'spatial_snapshot', 'acting_parent_entity_ids', 'record_physical_parent_map',
    'cross_structural_two_parent_birth_count',
]
