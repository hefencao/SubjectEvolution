"""Neutral Objective-Fact prediction owner for the unified Subject Graph.

PRED-P1 owns the value-free, Action-neutral projection/commitment/error
lifecycle. PRED-G0 may additionally snapshot bounded commitment-time
derivatives for already-existing direct linear graph edges and write the same
coordinate-preserving prediction error into their lifetime learned deltas. No
second generalization network or topology owner is introduced here.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from .config import SUBJECT_VM_MODULATION_FACT_WIDTH, SubjectVMPredictionConfig
from .activation import OP_LINEAR
from .modulation import objective_fact_vector
from .storage import ACTIVATION_PHASE_MASK
from .trace import ACTION_PORT_WIDTH, SubjectVMObjectiveEventBatch

PREDICTION_OWNER_SCHEMA_V1 = "se-subject-vm-prediction-owner-v1"
PREDICTION_OWNER_SCHEMA_V2 = "se-subject-vm-prediction-owner-v2"
PREDICTION_OWNER_SCHEMA = "se-subject-vm-prediction-owner-v3"


@dataclass(frozen=True)
class SubjectVMPredictionProjectionBatch:
    tick: int
    rows: np.ndarray
    active_path_count: np.ndarray
    values: np.ndarray


@dataclass(frozen=True)
class SubjectVMPredictionCandidateProjectionBatch:
    """Read-only pre-sample neutral consequence surface on the canonical Action axis."""

    tick: int
    rows: np.ndarray
    action_ids: np.ndarray
    feasible: np.ndarray
    active_path_count: np.ndarray
    values: np.ndarray


@dataclass(frozen=True)
class SubjectVMPredictionSettlementBatch:
    tick: int
    rows: np.ndarray
    settled: np.ndarray
    commitment_serial: np.ndarray
    commitment_action_ids: np.ndarray
    event_ids: np.ndarray
    prediction_values: np.ndarray
    realized_values: np.ndarray
    error_values: np.ndarray
    write_applied: np.ndarray
    updated_node_count: np.ndarray
    updated_edge_count: np.ndarray


@dataclass
class SubjectVMPredictionAccounting:
    commitment_batches: int = 0
    committed_rows: int = 0
    settled_rows: int = 0
    write_rows: int = 0
    updated_nodes: int = 0
    updated_edges: int = 0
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
        self.updated_edges += int(np.sum(batch.updated_edge_count, dtype=np.int64))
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

    def __init__(self, entity_capacity: int, edge_capacity: int = 0) -> None:
        self.entity_capacity = int(entity_capacity)
        self.edge_capacity = int(edge_capacity)
        e = self.entity_capacity
        self.owner_entity_id = np.zeros(e, dtype=np.uint64)
        self.owner_subject_id = np.zeros(e, dtype=np.uint64)
        self.commitment_serial = np.zeros(e, dtype=np.uint64)
        self.commitment_valid = np.zeros(e, dtype=bool)
        self.commitment_tick = np.full(e, -1, dtype=np.int64)
        self.commitment_action_id = np.full(e, -1, dtype=np.int16)
        self.commitment_values = np.zeros(
            (e, SUBJECT_VM_MODULATION_FACT_WIDTH), dtype=np.float32
        )
        self.commitment_edge_fact_port = np.full((e, self.edge_capacity), -1, dtype=np.int16)
        self.commitment_edge_derivative = np.zeros((e, self.edge_capacity), dtype=np.float32)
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
            "commitment_action_id",
            "commitment_values",
            "commitment_edge_fact_port",
            "commitment_edge_derivative",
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
                array[normalized] = -1 if (name.endswith("_tick") or name in {"commitment_action_id", "commitment_edge_fact_port"}) else 0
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
            "edge_capacity": self.edge_capacity,
            "arrays": {
                name: getattr(self, name).copy() for name in self.snapshot_array_names()
            },
        }

    @classmethod
    def from_snapshot(
        cls, entity_capacity: int, payload: dict[str, Any], *, edge_capacity: int | None = None
    ) -> "SubjectVMPredictionOwner":
        schema = payload.get("schema")
        if schema not in {PREDICTION_OWNER_SCHEMA_V1, PREDICTION_OWNER_SCHEMA_V2, PREDICTION_OWNER_SCHEMA}:
            raise ValueError("unsupported prediction owner snapshot schema")
        if int(payload.get("entity_capacity", -1)) != int(entity_capacity):
            raise ValueError("prediction owner checkpoint capacity mismatch")
        stored_edge_capacity = int(payload.get("edge_capacity", 0))
        resolved_edge_capacity = stored_edge_capacity if edge_capacity is None else int(edge_capacity)
        if stored_edge_capacity not in {0, resolved_edge_capacity}:
            raise ValueError("prediction owner checkpoint edge capacity mismatch")
        arrays = payload.get("arrays")
        if not isinstance(arrays, dict):
            raise ValueError("prediction owner checkpoint arrays missing")
        result = cls(entity_capacity, resolved_edge_capacity)
        legacy_optional = {"commitment_edge_fact_port", "commitment_edge_derivative"}
        v3_optional = {"commitment_action_id"}
        for name in result.snapshot_array_names():
            if name not in arrays:
                if schema == PREDICTION_OWNER_SCHEMA_V1 and name in legacy_optional:
                    continue
                if schema in {PREDICTION_OWNER_SCHEMA_V1, PREDICTION_OWNER_SCHEMA_V2} and name in v3_optional:
                    continue
                raise ValueError(f"prediction owner checkpoint missing array {name}")
            expected = getattr(result, name)
            restored = np.asarray(arrays[name], dtype=expected.dtype)
            if restored.shape != expected.shape:
                raise ValueError(f"prediction owner checkpoint shape mismatch for {name}")
            setattr(result, name, restored.copy())
        return result

    def clone(self) -> "SubjectVMPredictionOwner":
        return type(self).from_snapshot(self.entity_capacity, self.snapshot_state(), edge_capacity=self.edge_capacity)


def _normalize_sampled_actions(
    storage: object, rows: np.ndarray, sampled_actions: np.ndarray | None
) -> np.ndarray | None:
    cfg: SubjectVMPredictionConfig = storage.cfg.prediction
    if not cfg.action_conditioning_enabled:
        if sampled_actions is not None:
            raise ValueError("subject_vm prediction received sampled Actions while Action conditioning is disabled")
        return None
    if sampled_actions is None:
        raise ValueError("subject_vm Action-conditioned prediction requires sampled Actions")
    actions = np.asarray(sampled_actions, dtype=np.int16)
    if actions.shape != rows.shape:
        raise ValueError("subject_vm prediction sampled Actions must align with rows")
    if np.any(actions < 0) or np.any(actions >= 8):
        raise ValueError("subject_vm prediction sampled Action is outside the approved Action width")
    return actions


def _prediction_direct_edges(storage: object, row: int, node: int) -> np.ndarray:
    return np.flatnonzero(
        storage.edge_expressed[row]
        & (storage.edge_target[row] == node)
        & ((storage.edge_phase_mask[row] & ACTIVATION_PHASE_MASK) != 0)
    )


def _conditioned_linear_signal(
    storage: object, *, row: int, node: int, sampled_action: int
) -> tuple[float, dict[int, float]]:
    if int(storage.node_operator_id[row, node]) != OP_LINEAR:
        raise ValueError("Action-conditioned prediction requires linear prediction readout nodes")
    for port_name in ("node_input_port", "node_recall_port", "node_feedback_port"):
        array = getattr(storage, port_name, None)
        if array is not None and int(array[row, node]) >= 0:
            raise ValueError("Action-conditioned prediction readout must use direct graph-edge ingress only")
    for port_name in ("node_trace_port", "node_signal_port", "node_target_port"):
        array = getattr(storage, port_name, None)
        if array is not None and int(array[row, node]) >= 0:
            raise ValueError("Action-conditioned prediction readout must remain a terminal neutral readout")
    for gate_name in ("node_trace_gate", "node_signal_gate", "node_target_gate", "node_eligibility_gate"):
        array = getattr(storage, gate_name, None)
        if array is not None and float(array[row, node]) != 0.0:
            raise ValueError("Action-conditioned prediction readout must remain a terminal neutral readout")
    outgoing = np.flatnonzero(
        storage.edge_expressed[row]
        & (storage.edge_source[row] == node)
        & ((storage.edge_phase_mask[row] & ACTIVATION_PHASE_MASK) != 0)
    )
    if outgoing.size:
        raise ValueError("Action-conditioned prediction readout cannot drive downstream activation edges")
    signal = float(storage.node_bias[row, node] + storage.node_learned_bias_delta[row, node])
    derivatives: dict[int, float] = {}
    for edge in _prediction_direct_edges(storage, row, node).tolist():
        if int(storage.edge_delay[row, edge]) != 0:
            raise ValueError("Action-conditioned prediction requires zero-delay direct incoming edges")
        source = int(storage.edge_source[row, edge])
        source_action = int(storage.node_output_port[row, source])
        if source_action >= 0 and source_action != int(sampled_action):
            continue
        source_value = float(storage.node_state[row, source, 0])
        effective_gate = float(
            storage.edge_forward_gate[row, edge]
            + storage.edge_learned_forward_gate_delta[row, edge]
        )
        bandwidth = float(storage.edge_bandwidth[row, edge])
        raw = source_value * effective_gate
        signal += float(np.clip(raw, -bandwidth, bandwidth))
        derivatives[int(edge)] = source_value * (1.0 if abs(raw) < bandwidth else 0.0)
    return signal, derivatives


def project_candidate_predictions(
    storage: object, *, rows: np.ndarray, tick: int, action_mask: np.ndarray
) -> SubjectVMPredictionCandidateProjectionBatch:
    """Project every feasible canonical Action without committing or writing state.

    PRED-CF0 deliberately stops at a neutral Objective-Fact surface.  The
    caller supplies only the ordinary feasibility mask; this function does not
    inspect logits, sampled Actions, value/reward, future events, or policy
    state and has no write/accounting side effect.
    """
    normalized = storage._rows(rows)
    cfg: SubjectVMPredictionConfig = storage.cfg.prediction
    if not cfg.enabled or not cfg.candidate_projection_enabled:
        raise RuntimeError("subject_vm prediction candidate projection is not enabled")
    if not cfg.action_conditioning_enabled:
        raise RuntimeError("subject_vm prediction candidate projection requires Action conditioning")
    mask = np.asarray(action_mask, dtype=bool)
    expected_shape = (int(normalized.size), int(ACTION_PORT_WIDTH))
    if mask.shape != expected_shape:
        raise ValueError("subject_vm prediction candidate Action mask shape mismatch")
    count = int(normalized.size)
    values = np.zeros(
        (count, int(ACTION_PORT_WIDTH), SUBJECT_VM_MODULATION_FACT_WIDTH),
        dtype=np.float32,
    )
    path_count = np.zeros((count, int(ACTION_PORT_WIDTH)), dtype=np.uint16)
    for index, row in enumerate(normalized.tolist()):
        active = np.flatnonzero(
            storage.node_expressed[row]
            & (storage.node_prediction_port[row] >= 0)
            & (storage.node_prediction_gate[row] != 0.0)
        )
        if active.size > int(cfg.max_active_paths):
            raise ValueError("subject_vm prediction path count exceeds config")
        for action in np.flatnonzero(mask[index]).tolist():
            path_count[index, action] = np.uint16(active.size)
            for node in active.tolist():
                port = int(storage.node_prediction_port[row, node])
                if not 0 <= port < SUBJECT_VM_MODULATION_FACT_WIDTH:
                    raise ValueError("subject_vm prediction port is outside Objective-Fact width")
                signal, _ = _conditioned_linear_signal(
                    storage, row=row, node=node, sampled_action=int(action)
                )
                values[index, action, port] += np.float32(
                    float(storage.node_prediction_gate[row, node]) * signal
                )
    np.clip(values, -float(cfg.prediction_clip), float(cfg.prediction_clip), out=values)
    return SubjectVMPredictionCandidateProjectionBatch(
        tick=int(tick),
        rows=normalized.copy(),
        action_ids=np.arange(ACTION_PORT_WIDTH, dtype=np.int16),
        feasible=mask.copy(),
        active_path_count=path_count,
        values=values,
    )


def project_predictions(
    storage: object, *, rows: np.ndarray, tick: int, sampled_actions: np.ndarray | None = None
) -> SubjectVMPredictionProjectionBatch:
    normalized = storage._rows(rows)
    cfg: SubjectVMPredictionConfig = storage.cfg.prediction
    actions = _normalize_sampled_actions(storage, normalized, sampled_actions)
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
            if actions is None:
                signal = (
                    float(storage.node_state[row, node, 0])
                    + float(storage.node_bias[row, node])
                    + float(storage.node_learned_bias_delta[row, node])
                )
            else:
                signal, _ = _conditioned_linear_signal(
                    storage, row=row, node=node, sampled_action=int(actions[index])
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
    sampled_actions: np.ndarray | None = None,
) -> SubjectVMPredictionProjectionBatch:
    cfg: SubjectVMPredictionConfig = storage.cfg.prediction
    normalized = storage._rows(rows)
    actions = _normalize_sampled_actions(storage, normalized, sampled_actions)
    batch = project_predictions(
        storage, rows=normalized, tick=tick, sampled_actions=None if actions is None else actions
    )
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
        owner.commitment_action_id[row] = np.int16(-1 if actions is None else int(actions[index]))
        owner.commitment_values[row] = batch.values[index]
        if owner.edge_capacity:
            owner.commitment_edge_fact_port[row] = np.int16(-1)
            owner.commitment_edge_derivative[row] = np.float32(0.0)
        if cfg.edge_write_enabled:
            if owner.edge_capacity != int(storage.edge_capacity):
                raise ValueError("prediction owner edge capacity differs from graph storage")
            active_prediction_nodes = np.flatnonzero(
                storage.node_expressed[row]
                & (storage.node_prediction_port[row] >= 0)
                & (storage.node_prediction_gate[row] != 0.0)
            )
            edge_paths = 0
            for node in active_prediction_nodes.tolist():
                if int(storage.node_operator_id[row, node]) != OP_LINEAR:
                    raise ValueError("prediction edge learning currently requires linear prediction readout nodes")
                port = int(storage.node_prediction_port[row, node])
                pred_gate = float(storage.node_prediction_gate[row, node])
                conditioned_derivatives: dict[int, float] | None = None
                if actions is not None:
                    _, conditioned_derivatives = _conditioned_linear_signal(
                        storage, row=row, node=node, sampled_action=int(actions[index])
                    )
                for edge in _prediction_direct_edges(storage, row, node).tolist():
                    source = int(storage.edge_source[row, edge])
                    source_action = int(storage.node_output_port[row, source])
                    if actions is not None:
                        if source_action >= 0 and source_action != int(actions[index]):
                            continue
                        if source_action < 0 and not cfg.action_conditioned_shared_write_enabled:
                            continue
                        if source_action >= 0 and not cfg.action_binding_write_enabled:
                            continue
                        assert conditioned_derivatives is not None
                        derivative = pred_gate * float(conditioned_derivatives.get(int(edge), 0.0))
                    else:
                        if int(storage.edge_delay[row, edge]) != 0:
                            raise ValueError("prediction edge learning requires zero-delay direct incoming edges")
                        source_value = float(storage.node_state[row, source, 0])
                        effective_gate = float(
                            storage.edge_forward_gate[row, edge]
                            + storage.edge_learned_forward_gate_delta[row, edge]
                        )
                        bandwidth = float(storage.edge_bandwidth[row, edge])
                        raw = source_value * effective_gate
                        clip_derivative = 1.0 if abs(raw) < bandwidth else 0.0
                        derivative = pred_gate * source_value * clip_derivative
                    if abs(float(batch.values[index, port])) >= float(cfg.prediction_clip):
                        derivative = 0.0
                    owner.commitment_edge_fact_port[row, edge] = np.int16(port)
                    owner.commitment_edge_derivative[row, edge] = np.float32(derivative)
                    edge_paths += 1
            if edge_paths > int(cfg.max_edge_write_paths):
                raise ValueError("subject_vm prediction edge write path count exceeds config")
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
    commitment_actions = np.full(count, -1, dtype=np.int16)
    event_actions = np.asarray(batch.action_ids, dtype=np.int16)
    if event_actions.shape != (count,):
        raise ValueError("prediction settlement Action batch shape mismatch")
    predictions = np.zeros_like(realized)
    errors = np.zeros_like(realized)
    write_applied = np.zeros(count, dtype=bool)
    updated_node_count = np.zeros(count, dtype=np.uint16)
    updated_edge_count = np.zeros(count, dtype=np.uint16)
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
        commitment_actions[index] = owner.commitment_action_id[row]
        if cfg.action_conditioning_enabled and int(commitment_actions[index]) != int(event_actions[index]):
            raise ValueError("prediction settlement Action differs from committed sampled Action")
        predictions[index] = predicted
        errors[index] = error
        owner.error_valid[row] = True
        owner.error_event_id[row] = event_ids[index]
        owner.error_tick[row] = np.int64(batch.tick)
        owner.error_values[row] = error
        owner.commitment_valid[row] = False
        owner.commitment_tick[row] = np.int64(-1)
        owner.commitment_action_id[row] = np.int16(-1)
        owner.commitment_values[row] = np.float32(0.0)

        edge_ports = (
            owner.commitment_edge_fact_port[row].copy()
            if owner.edge_capacity
            else np.empty(0, dtype=np.int16)
        )
        edge_derivatives = (
            owner.commitment_edge_derivative[row].copy()
            if owner.edge_capacity
            else np.empty(0, dtype=np.float32)
        )
        if owner.edge_capacity:
            owner.commitment_edge_fact_port[row] = np.int16(-1)
            owner.commitment_edge_derivative[row] = np.float32(0.0)

        if bool(cfg.edge_write_enabled):
            updated_edges = 0
            for edge in np.flatnonzero(edge_ports >= 0).tolist():
                port = int(edge_ports[edge])
                derivative = float(edge_derivatives[edge])
                if derivative == 0.0:
                    continue
                step = float(cfg.edge_learning_rate) * float(error[port]) * derivative
                current = float(storage.edge_learned_forward_gate_delta[row, edge])
                updated_value = float(np.clip(
                    current + step,
                    -float(cfg.edge_learned_delta_clip),
                    float(cfg.edge_learned_delta_clip),
                ))
                storage.edge_learned_forward_gate_delta[row, edge] = np.float32(updated_value)
                updated_edges += 1
            if updated_edges:
                write_applied[index] = True
                updated_edge_count[index] = np.uint16(updated_edges)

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
        commitment_action_ids=commitment_actions,
        event_ids=event_ids.copy(),
        prediction_values=predictions,
        realized_values=realized,
        error_values=errors,
        write_applied=write_applied,
        updated_node_count=updated_node_count,
        updated_edge_count=updated_edge_count,
    )


__all__ = [
    "PREDICTION_OWNER_SCHEMA",
    "PREDICTION_OWNER_SCHEMA_V1",
    "PREDICTION_OWNER_SCHEMA_V2",
    "SubjectVMPredictionAccounting",
    "SubjectVMPredictionOwner",
    "SubjectVMPredictionProjectionBatch",
    "SubjectVMPredictionSettlementBatch",
    "commit_predictions",
    "project_predictions",
    "settle_predictions",
]
