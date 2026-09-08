from __future__ import annotations

from contextlib import AbstractContextManager
from dataclasses import dataclass
from types import SimpleNamespace
from typing import Any

import numpy as np

from se.knowledge.epistemic import KnowledgeEpistemicMixin
from se.runtime import sim as sim_module


DYNAMIC_FIELDS = (
    "node_state",
    "node_learned_bias_delta",
    "edge_learned_forward_gate_delta",
    "node_eligibility_value",
    "node_eligibility_fast_value",
    "eligibility_value",
    "eligibility_fast_value",
    "node_policy_eligibility_value",
    "node_policy_eligibility_fast_value",
    "edge_policy_eligibility_value",
    "edge_policy_eligibility_fast_value",
)

PRIMARY_FIELD = "node_state"


def _f32_bits(value: Any) -> np.ndarray:
    return np.asarray(value, dtype=np.float32).view(np.uint32)


def exact_float32_equal(left: Any, right: Any) -> bool:
    return bool(np.array_equal(_f32_bits(left), _f32_bits(right)))


def snapshot_dynamic_state(storage: Any, row: int) -> dict[str, np.ndarray]:
    return {
        name: np.asarray(getattr(storage, name)[int(row)]).copy()
        for name in DYNAMIC_FIELDS
    }


def _resolve_stable_receiver(
    simulation: Any,
    active_rows: np.ndarray,
    *,
    entity_id: int,
    subject_id: int,
) -> tuple[int | None, str | None]:
    active = np.asarray(active_rows, dtype=np.int32)
    entities = simulation.entities
    ids = np.asarray(entities.entity_id, dtype=np.uint64)
    subjects = np.asarray(entities.primary_subject_id, dtype=np.uint64)
    alive = np.asarray(entities.alive, dtype=bool)

    exact_world_rows = np.flatnonzero(ids == np.uint64(entity_id)).astype(np.int32)
    if exact_world_rows.size == 0:
        return None, "entity_absent"
    if exact_world_rows.size != 1:
        return None, "entity_identity_ambiguous"
    world_row = int(exact_world_rows[0])
    if not bool(alive[world_row]):
        return None, "entity_dead"
    if int(subjects[world_row]) != int(subject_id):
        return None, "subject_remap"
    positions = np.flatnonzero(active == world_row)
    if positions.size == 0:
        return None, None
    if positions.size != 1:
        return None, "active_row_ambiguous"
    return world_row, None


def _snapshot_response(
    simulation: Any,
    active_rows: np.ndarray,
    potentials: Any,
    *,
    row: int,
) -> dict[str, Any]:
    runtime = simulation.subject_vm
    storage = runtime.storage
    if storage is None:
        raise RuntimeError("future receiver observer requires SubjectVM storage")
    active = np.asarray(active_rows, dtype=np.int32)
    positions = np.flatnonzero(active == int(row))
    if positions.size != 1:
        raise RuntimeError("future receiver observer row is not unique in active batch")
    pos = int(positions[0])
    emitted, tokens = runtime.pending_thought_token_values(active)
    return {
        "tick": int(simulation.tick),
        "row": int(row),
        "dynamic": snapshot_dynamic_state(storage, int(row)),
        "action_potentials": (
            None
            if potentials is None
            else np.asarray(potentials[pos], dtype=np.float32).copy()
        ),
        "pending_emitted": bool(np.asarray(emitted, dtype=bool)[pos]),
        "pending_token": np.asarray(tokens[pos], dtype=np.float32).copy(),
    }


@dataclass
class _TrackedReceiver:
    source_action_event_id: int
    receiver_entity_id: int
    receiver_subject_id: int
    signal_event_id: int
    receipt_tick: int
    payload_q: np.ndarray
    first_response: dict[str, Any] | None = None
    future: list[dict[str, Any]] | None = None
    censor_reason: str | None = None

    def __post_init__(self) -> None:
        if self.future is None:
            self.future = []


class ReceiverFutureContentObserver(
    AbstractContextManager["ReceiverFutureContentObserver"]
):
    """Read-only stable-receiver internal-state observer for frozen packet events."""

    def __init__(self, target_action_event_ids: set[int] | frozenset[int]) -> None:
        self.target_action_event_ids = frozenset(int(v) for v in target_action_event_ids)
        self._saved: list[tuple[Any, str, Any]] = []
        self._pending_by_row: dict[int, _TrackedReceiver] = {}
        self.records: dict[tuple[int, int], _TrackedReceiver] = {}
        self.duplicate_pending = 0
        self.duplicate_key = 0
        self.last_graph_tick = -1

    def _patch(self, owner: Any, name: str, value: Any) -> None:
        self._saved.append((owner, name, getattr(owner, name)))
        setattr(owner, name, value)

    def __enter__(self) -> "ReceiverFutureContentObserver":
        original_receive = KnowledgeEpistemicMixin.receive_epistemic_packets
        original_graph = sim_module.subject_vm_action_potentials

        def receive(knowledge: Any, *args: Any, **kwargs: Any) -> Any:
            out = original_receive(knowledge, *args, **kwargs)
            ingress = getattr(knowledge, "epistemic_ingress", None)
            if ingress is None:
                return out
            normalized = ingress.normalized()
            entity_ids = np.asarray(kwargs["entity_ids"], dtype=np.uint64)
            subject_ids = np.asarray(kwargs["primary_subject_ids"], dtype=np.uint64)
            for index, row in enumerate(
                np.asarray(normalized.rows, dtype=np.int32).tolist()
            ):
                action_id = int(normalized.source_action_event_ids[index])
                if action_id not in self.target_action_event_ids:
                    continue
                if row in self._pending_by_row:
                    self.duplicate_pending += 1
                    raise RuntimeError(
                        "target receiver got another tracked packet before first graph response"
                    )
                self._pending_by_row[row] = _TrackedReceiver(
                    source_action_event_id=action_id,
                    receiver_entity_id=int(entity_ids[row]),
                    receiver_subject_id=int(subject_ids[row]),
                    signal_event_id=int(normalized.signal_event_ids[index]),
                    receipt_tick=int(normalized.tick),
                    payload_q=np.asarray(
                        normalized.payload_q[index], dtype=np.int16
                    ).copy(),
                )
            return out

        def graph(
            simulation: Any,
            active: np.ndarray,
            energy: np.ndarray,
            local_resources: np.ndarray,
            info: Any,
        ) -> Any:
            out = original_graph(simulation, active, energy, local_resources, info)
            self.last_graph_tick = max(self.last_graph_tick, int(simulation.tick))
            active_rows = np.asarray(active, dtype=np.int32)

            # The outer graph call returns only after the same-world bounded
            # cognition microsteps finish.  This is the first complete
            # world-boundary internal state after the accepted ingress.
            for row in [r for r in list(self._pending_by_row) if r in set(active_rows.tolist())]:
                tracked = self._pending_by_row.pop(row)
                actual_entity = int(simulation.entities.entity_id[row])
                actual_subject = int(simulation.entities.primary_subject_id[row])
                if (
                    actual_entity != tracked.receiver_entity_id
                    or actual_subject != tracked.receiver_subject_id
                ):
                    raise RuntimeError("tracked receiver identity changed before first response")
                key = (tracked.source_action_event_id, tracked.receiver_entity_id)
                if key in self.records:
                    self.duplicate_key += 1
                    raise RuntimeError(f"duplicate tracked receiver key {key}")
                tracked.first_response = _snapshot_response(
                    simulation, active_rows, out, row=int(row)
                )
                self.records[key] = tracked

            # Strict-later means a later world tick, never a same-tick internal
            # cognition microstep.  Resolve by stable entity+subject identity
            # every time; never trust the old physical row after lifecycle moves.
            for tracked in self.records.values():
                if tracked.censor_reason is not None or tracked.first_response is None:
                    continue
                if int(simulation.tick) <= int(tracked.first_response["tick"]):
                    continue
                row, reason = _resolve_stable_receiver(
                    simulation,
                    active_rows,
                    entity_id=tracked.receiver_entity_id,
                    subject_id=tracked.receiver_subject_id,
                )
                if reason is not None:
                    tracked.censor_reason = reason
                    continue
                if row is None:
                    continue
                tracked.future.append(
                    _snapshot_response(simulation, active_rows, out, row=int(row))
                )
            return out

        self._patch(KnowledgeEpistemicMixin, "receive_epistemic_packets", receive)
        self._patch(sim_module, "subject_vm_action_potentials", graph)
        return self

    def __exit__(self, *args: Any) -> None:
        while self._saved:
            owner, name, original = self._saved.pop()
            setattr(owner, name, original)
        return None

    def payload(self) -> dict[tuple[int, int], dict[str, Any]]:
        result: dict[tuple[int, int], dict[str, Any]] = {}
        for key, tracked in self.records.items():
            result[key] = {
                "source_action_event_id": tracked.source_action_event_id,
                "receiver_entity_id": tracked.receiver_entity_id,
                "receiver_subject_id": tracked.receiver_subject_id,
                "signal_event_id": tracked.signal_event_id,
                "receipt_tick": tracked.receipt_tick,
                "payload_q": tracked.payload_q.copy(),
                "first_response": tracked.first_response,
                "future": list(tracked.future or []),
                "censor_reason": tracked.censor_reason,
                "horizon_right_censored": bool(
                    tracked.first_response is not None
                    and not tracked.future
                    and tracked.censor_reason is None
                ),
            }
        return result


def compare_receiver_future_records(
    live: dict[tuple[int, int], dict[str, Any]],
    substitute: dict[tuple[int, int], dict[str, Any]],
) -> dict[str, Any]:
    live_keys = set(live)
    substitute_keys = set(substitute)
    common = sorted(live_keys & substitute_keys)
    first_state_divergent = 0
    future_evaluable = 0
    future_state_divergent = 0
    future_first_divergence: list[dict[str, int]] = []
    lifecycle_status_divergent = 0

    for key in common:
        left = live[key]
        right = substitute[key]
        lf = left["first_response"]
        rf = right["first_response"]
        if lf is None or rf is None:
            continue
        if not exact_float32_equal(
            lf["dynamic"][PRIMARY_FIELD], rf["dynamic"][PRIMARY_FIELD]
        ):
            first_state_divergent += 1

        left_by_tick = {int(v["tick"]): v for v in left["future"]}
        right_by_tick = {int(v["tick"]): v for v in right["future"]}
        common_ticks = sorted(set(left_by_tick) & set(right_by_tick))
        if common_ticks:
            future_evaluable += 1
        for tick in common_ticks:
            if not exact_float32_equal(
                left_by_tick[tick]["dynamic"][PRIMARY_FIELD],
                right_by_tick[tick]["dynamic"][PRIMARY_FIELD],
            ):
                future_state_divergent += 1
                future_first_divergence.append(
                    {
                        "source_action_event_id": int(key[0]),
                        "receiver_entity_id": int(key[1]),
                        "tick": int(tick),
                    }
                )
                break
        left_status = (
            left["censor_reason"], bool(left["horizon_right_censored"])
        )
        right_status = (
            right["censor_reason"], bool(right["horizon_right_censored"])
        )
        lifecycle_status_divergent += int(left_status != right_status)

    return {
        "live_keys": len(live_keys),
        "substitute_keys": len(substitute_keys),
        "common_keys": len(common),
        "live_only_keys": len(live_keys - substitute_keys),
        "substitute_only_keys": len(substitute_keys - live_keys),
        "first_response_internal_state_divergent": first_state_divergent,
        "strict_later_evaluable": future_evaluable,
        "strict_later_internal_state_divergent": future_state_divergent,
        "strict_later_first_divergence": future_first_divergence,
        "lifecycle_status_divergent": lifecycle_status_divergent,
    }


def synthetic_receiver_resolution_fixture() -> tuple[Any, np.ndarray]:
    """Small no-Simulation fixture used only by the mechanical preflight."""
    simulation = SimpleNamespace(
        entities=SimpleNamespace(
            entity_id=np.asarray([11, 22, 33], dtype=np.uint64),
            primary_subject_id=np.asarray([101, 202, 303], dtype=np.uint64),
            alive=np.asarray([True, True, True], dtype=bool),
        )
    )
    return simulation, np.asarray([2, 0, 1], dtype=np.int32)
