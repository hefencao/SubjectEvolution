"""P1 neutral Objective-Fact prediction owner for the unified Subject Graph.

This component is deliberately value-free and Action-neutral.  Graph nodes may
opt into one Objective-Fact coordinate through explicit prediction ports.  A
bounded commitment is made before an ordinary objective settlement; the next
settlement for the same subject produces a coordinate-preserving residual and,
when enabled, a local lifetime update to the existing node learned-bias delta.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from .config import SUBJECT_VM_MODULATION_FACT_WIDTH, SubjectVMPredictionConfig
from .modulation import objective_fact_vector
from .trace import SubjectVMObjectiveEventBatch

PREDICTION_OWNER_SCHEMA = "se-subject-vm-prediction-owner-v1"


@dataclass(frozen=True)
class SubjectVMPredictionProjectionBatch:
    tick: int
    rows: np.ndarray
    active_path_count: np.ndarray
    values: np.ndarray


@dataclass(frozen=True)
class SubjectVMPredictionSettlementBatch:
    tick: int
    rows: np.ndarray
    settled: np.ndarray
    commitment_serial: np.ndarray
    event_ids: np.ndarray
    prediction_values: np.ndarray
    realized_values: np.ndarray
    error_values: np.ndarray
    write_applied: np.ndarray
    updated_node_count: np.ndarray


@dataclass
class SubjectVMPredictionAccounting:
    commitment_batches: int = 0
    committed_rows: int = 0
    settled_rows: int = 0
    write_rows: int = 0
    updated_nodes: int = 0
    absolute_error_sum: float = 0.0
    squared_error_sum: float = 0.0

    def record_commitment(self, batch: SubjectVMPredictionProjectionBatch) -> None:
        self.commitment_batches += 1
        self.committed_rows += int(batch.rows.size)

    def record_settlement(self, batch: SubjectVMPredictionSettlementBatch) -> None:
        selected = np.asarray(batch.settled, dtype=bool)
        self.settled_rows += int(np.count_nonzero(selected))
        self.write_rows += int(np.count_nonzero(batch.write_applied))
        self.updated_nodes += int(np.sum(batch.updated_node_count, dtype=np.int64))
        if np.any(selected):
            errors = np.asarray(batch.error_values[selected], dtype=np.float64)
            self.absolute_error_sum += float(np.sum(np.abs(errors), dtype=np.float64))
            self.squared_error_sum += float(np.sum(errors * errors, dtype=np.float64))


class SubjectVMPredictionOwner:
    """Per-entity pending commitment and last settled error state.

    Structural prediction ownership lives in ``SubjectVMStorage`` through
    ``node_prediction_port/gate``.  This owner carries only lifetime dynamic
    state.  It is checkpoint/clone identity and resets on birth.
    """

    def __init__(self, entity_capacity: int) -> None:
        self.entity_capacity = int(entity_capacity)
        e = self.entity_capacity
        self.owner_entity_id = np.zeros(e, dtype=np.uint64)
        self.owner_subject_id = np.zeros(e, dtype=np.uint64)
        self.commitment_serial = np.zeros(e, dtype=np.uint64)
        self.commitment_valid = np.zeros(e, dtype=bool)
        self.commitment_tick = np.full(e, -1, dtype=np.int64)
        self.commitment_values = np.zeros(
            (e, SUBJECT_VM_MODULATION_FACT_WIDTH), dtype=np.float32
        )
        self.error_valid = np.zeros(e, dtype=bool)
        self.error_event_id = np.zeros(e, dtype=np.uint64)
        self.error_tick = np.full(e, -1, dtype=np.int64)
        self.error_values = np.zeros(
            (e, SUBJECT_VM_MODULATION_FACT_WIDTH), dtype=np.float32
        )

    @staticmethod
    def snapshot_array_names() -> tuple[str, ...]:
        return (
            "owner_entity_id",
            "owner_subject_id",
            "commitment_serial",
            "commitment_valid",
            "commitment_tick",
            "commitment_values",
            "error_valid",
            "error_event_id",
            "error_tick",
            "error_values",
        )

    def _rows(self, rows: np.ndarray | list[int] | tuple[int, ...]) -> np.ndarray:
        normalized = np.asarray(rows, dtype=np.int32)
        if normalized.ndim != 1:
            raise ValueError("prediction owner rows must be one-dimensional")
        if normalized.size and (
            np.any(normalized < 0)
            or np.any(normalized >= self.entity_capacity)
            or np.unique(normalized).size != normalized.size
        ):
            raise ValueError("prediction owner rows must be unique in-capacity indices")
        return normalized

    def initialize_rows(
        self, rows: np.ndarray, entity_ids: np.ndarray, subject_ids: np.ndarray
    ) -> None:
        normalized = self._rows(rows)
        entity_ids = np.asarray(entity_ids, dtype=np.uint64)
        subject_ids = np.asarray(subject_ids, dtype=np.uint64)
        if entity_ids.shape != normalized.shape or subject_ids.shape != normalized.shape:
            raise ValueError("prediction owner identity arrays must match rows")
        self.clear_rows(normalized)
        self.owner_entity_id[normalized] = entity_ids
        self.owner_subject_id[normalized] = subject_ids

    def clear_rows(self, rows: np.ndarray) -> None:
        normalized = self._rows(rows)
        if normalized.size == 0:
            return
        for name in self.snapshot_array_names():
            array = getattr(self, name)
            if array.dtype == bool:
                array[normalized] = False
            elif np.issubdtype(array.dtype, np.signedinteger):
                array[normalized] = -1 if name.endswith("_tick") else 0
            else:
                array[normalized] = 0

    def move_rows(self, source_rows: np.ndarray, destination_rows: np.ndarray) -> None:
        sources = self._rows(source_rows)
        destinations = self._rows(destination_rows)
        if sources.shape != destinations.shape:
            raise ValueError("prediction owner compaction row arrays must match")
        if sources.size == 0:
            return
        if np.intersect1d(sources, destinations).size:
            raise ValueError("prediction owner source/destination rows must differ")
        for name in self.snapshot_array_names():
            array = getattr(self, name)
            array[destinations] = array[sources]
        self.clear_rows(sources)

    def validate_owners(
        self, alive: np.ndarray, entity_ids: np.ndarray, subject_ids: np.ndarray
    ) -> None:
        alive = np.asarray(alive, dtype=bool)
        if alive.shape != (self.entity_capacity,):
            raise ValueError("prediction owner alive shape mismatch")
        entity_ids = np.asarray(entity_ids, dtype=np.uint64)
        subject_ids = np.asarray(subject_ids, dtype=np.uint64)
        if entity_ids.shape != alive.shape or subject_ids.shape != alive.shape:
            raise ValueError("prediction owner identity shape mismatch")
        if not np.array_equal(self.owner_entity_id[alive], entity_ids[alive]):
            raise ValueError("prediction owner entity identity is stale")
        if not np.array_equal(self.owner_subject_id[alive], subject_ids[alive]):
            raise ValueError("prediction owner subject identity is stale")
        dead = ~alive
        if np.any(self.commitment_valid[dead]) or np.any(self.error_valid[dead]):
            raise ValueError("prediction owner retains dynamic state on dead rows")

    def snapshot_state(self) -> dict[str, Any]:
        return {
            "schema": PREDICTION_OWNER_SCHEMA,
            "entity_capacity": self.entity_capacity,
            "arrays": {
                name: getattr(self, name).copy() for name in self.snapshot_array_names()
            },
        }

    @classmethod
    def from_snapshot(
        cls, entity_capacity: int, payload: dict[str, Any]
    ) -> "SubjectVMPredictionOwner":
        if payload.get("schema") != PREDICTION_OWNER_SCHEMA:
            raise ValueError("unsupported prediction owner snapshot schema")
        if int(payload.get("entity_capacity", -1)) != int(entity_capacity):
            raise ValueError("prediction owner checkpoint capacity mismatch")
        arrays = payload.get("arrays")
        if not isinstance(arrays, dict):
            raise ValueError("prediction owner checkpoint arrays missing")
        result = cls(entity_capacity)
        for name in result.snapshot_array_names():
            if name not in arrays:
                raise ValueError(f"prediction owner checkpoint missing array {name}")
            expected = getattr(result, name)
            restored = np.asarray(arrays[name], dtype=expected.dtype)
            if restored.shape != expected.shape:
                raise ValueError(f"prediction owner checkpoint shape mismatch for {name}")
            setattr(result, name, restored.copy())
        return result

    def clone(self) -> "SubjectVMPredictionOwner":
        return type(self).from_snapshot(self.entity_capacity, self.snapshot_state())


def project_predictions(
    storage: object, *, rows: np.ndarray, tick: int
) -> SubjectVMPredictionProjectionBatch:
    normalized = storage._rows(rows)
    cfg: SubjectVMPredictionConfig = storage.cfg.prediction
    count = int(normalized.size)
    values = np.zeros((count, SUBJECT_VM_MODULATION_FACT_WIDTH), dtype=np.float32)
    path_count = np.zeros(count, dtype=np.uint16)
    for index, row in enumerate(normalized.tolist()):
        active = np.flatnonzero(
            storage.node_expressed[row]
            & (storage.node_prediction_port[row] >= 0)
            & (storage.node_prediction_gate[row] != 0.0)
        )
        if active.size > int(cfg.max_active_paths):
            raise ValueError("subject_vm prediction path count exceeds config")
        path_count[index] = np.uint16(active.size)
        for node in active.tolist():
            port = int(storage.node_prediction_port[row, node])
            if not 0 <= port < SUBJECT_VM_MODULATION_FACT_WIDTH:
                raise ValueError("subject_vm prediction port is outside Objective-Fact width")
            gate = float(storage.node_prediction_gate[row, node])
            signal = (
                float(storage.node_state[row, node, 0])
                + float(storage.node_bias[row, node])
                + float(storage.node_learned_bias_delta[row, node])
            )
            values[index, port] += np.float32(gate * signal)
    np.clip(values, -float(cfg.prediction_clip), float(cfg.prediction_clip), out=values)
    return SubjectVMPredictionProjectionBatch(
        tick=int(tick),
        rows=normalized.copy(),
        active_path_count=path_count,
        values=values,
    )


def commit_predictions(
    storage: object,
    owner: SubjectVMPredictionOwner,
    *,
    rows: np.ndarray,
    tick: int,
) -> SubjectVMPredictionProjectionBatch:
    batch = project_predictions(storage, rows=rows, tick=tick)
    for index, row in enumerate(batch.rows.tolist()):
        if bool(owner.commitment_valid[row]):
            raise RuntimeError("subject_vm prediction already has a pending commitment")
        if int(owner.owner_entity_id[row]) != int(storage.owner_entity_id[row]):
            raise ValueError("prediction owner entity identity is stale")
        if int(owner.owner_subject_id[row]) != int(storage.owner_subject_id[row]):
            raise ValueError("prediction owner subject identity is stale")
        owner.commitment_serial[row] = np.uint64(int(owner.commitment_serial[row]) + 1)
        owner.commitment_valid[row] = True
        owner.commitment_tick[row] = np.int64(tick)
        owner.commitment_values[row] = batch.values[index]
    return batch


def _objective_facts_for_batch(batch: SubjectVMObjectiveEventBatch) -> np.ndarray:
    count = int(np.asarray(batch.rows).size)
    result = np.zeros((count, SUBJECT_VM_MODULATION_FACT_WIDTH), dtype=np.float32)
    for index in range(count):
        result[index] = objective_fact_vector(
            objective_delta=np.asarray(batch.objective_delta[index], dtype=np.float32),
            resource_delta=np.asarray(batch.resolution_resource_delta[index], dtype=np.float32),
            internal_resource_delta=np.asarray(
                batch.resolution_internal_resource_delta[index], dtype=np.float32
            ),
            energy_cost=float(batch.resolution_energy_cost[index]),
        ).astype(np.float32)
    return result


def settle_predictions(
    storage: object,
    owner: SubjectVMPredictionOwner,
    batch: SubjectVMObjectiveEventBatch,
) -> SubjectVMPredictionSettlementBatch:
    cfg: SubjectVMPredictionConfig = storage.cfg.prediction
    rows = storage._rows(batch.rows)
    count = int(rows.size)
    event_ids = np.asarray(batch.event_ids, dtype=np.uint64)
    entity_ids = np.asarray(batch.entity_ids, dtype=np.uint64)
    subject_ids = np.asarray(batch.subject_ids, dtype=np.uint64)
    if event_ids.shape != (count,) or entity_ids.shape != (count,) or subject_ids.shape != (count,):
        raise ValueError("prediction settlement identity batch shape mismatch")
    realized = _objective_facts_for_batch(batch)
    settled = np.zeros(count, dtype=bool)
    serials = np.zeros(count, dtype=np.uint64)
    predictions = np.zeros_like(realized)
    errors = np.zeros_like(realized)
    write_applied = np.zeros(count, dtype=bool)
    updated_node_count = np.zeros(count, dtype=np.uint16)
    for index, row in enumerate(rows.tolist()):
        if not bool(owner.commitment_valid[row]):
            continue
        if int(owner.owner_entity_id[row]) != int(entity_ids[index]) or int(storage.owner_entity_id[row]) != int(entity_ids[index]):
            raise ValueError("prediction settlement entity ownership is stale")
        if int(owner.owner_subject_id[row]) != int(subject_ids[index]) or int(storage.owner_subject_id[row]) != int(subject_ids[index]):
            raise ValueError("prediction settlement subject ownership is stale")
        if int(owner.commitment_tick[row]) > int(batch.tick):
            raise ValueError("prediction commitment cannot postdate objective settlement")
        predicted = np.asarray(owner.commitment_values[row], dtype=np.float32).copy()
        error = np.clip(
            realized[index].astype(np.float64) - predicted.astype(np.float64),
            -float(cfg.error_clip),
            float(cfg.error_clip),
        ).astype(np.float32)
        settled[index] = True
        serials[index] = owner.commitment_serial[row]
        predictions[index] = predicted
        errors[index] = error
        owner.error_valid[row] = True
        owner.error_event_id[row] = event_ids[index]
        owner.error_tick[row] = np.int64(batch.tick)
        owner.error_values[row] = error
        owner.commitment_valid[row] = False
        owner.commitment_tick[row] = np.int64(-1)
        owner.commitment_values[row] = np.float32(0.0)

        if not bool(cfg.write_enabled):
            continue
        active = np.flatnonzero(
            storage.node_expressed[row]
            & (storage.node_prediction_port[row] >= 0)
            & (storage.node_prediction_gate[row] != 0.0)
        )
        by_port: dict[int, list[int]] = {}
        for node in active.tolist():
            port = int(storage.node_prediction_port[row, node])
            by_port.setdefault(port, []).append(node)
        updated = 0
        for port, nodes in by_port.items():
            gates = np.asarray(
                [float(storage.node_prediction_gate[row, node]) for node in nodes],
                dtype=np.float64,
            )
            denom = float(np.sum(gates * gates, dtype=np.float64))
            if denom <= 0.0:
                continue
            for node, gate in zip(nodes, gates.tolist(), strict=True):
                step = float(cfg.learning_rate) * float(error[port]) * float(gate) / denom
                current = float(storage.node_learned_bias_delta[row, node])
                updated_value = float(np.clip(
                    current + step,
                    -float(cfg.learned_delta_clip),
                    float(cfg.learned_delta_clip),
                ))
                storage.node_learned_bias_delta[row, node] = np.float32(updated_value)
                updated += 1
        if updated:
            write_applied[index] = True
            updated_node_count[index] = np.uint16(updated)

    return SubjectVMPredictionSettlementBatch(
        tick=int(batch.tick),
        rows=rows.copy(),
        settled=settled,
        commitment_serial=serials,
        event_ids=event_ids.copy(),
        prediction_values=predictions,
        realized_values=realized,
        error_values=errors,
        write_applied=write_applied,
        updated_node_count=updated_node_count,
    )


__all__ = [
    "PREDICTION_OWNER_SCHEMA",
    "SubjectVMPredictionAccounting",
    "SubjectVMPredictionOwner",
    "SubjectVMPredictionProjectionBatch",
    "SubjectVMPredictionSettlementBatch",
    "commit_predictions",
    "project_predictions",
    "settle_predictions",
]
