"""Host-authoritative receive/store/ingress owner for natural ThoughtToken packets."""
from __future__ import annotations

import copy
from typing import Any

import numpy as np

from ..cfg import KNOWLEDGE_EPISTEMIC_SCHEMA
from .epistemic_packet import (
    EpistemicIngressBatch,
    WIRE_BYTES,
    damage_packet_payload,
)
from .epistemic_storage import ThoughtTokenPayloadStore
from .types import (
    ACQUISITION_TRANSFER,
    KnowledgeObservationPlan,
    KnowledgeStepStats,
)


class KnowledgeEpistemicMixin:
    """Keep packet receive semantics separate from legacy semantic knowledge."""

    def _epistemic_enabled(self) -> bool:
        return bool(
            self.kcfg.schema == KNOWLEDGE_EPISTEMIC_SCHEMA
            and self.kcfg.epistemic_packet.enabled
        )

    def _initialize_epistemic_state(self, tick: int = 0) -> None:
        self.epistemic_payload_store = (
            ThoughtTokenPayloadStore() if self._epistemic_enabled() else None
        )
        self.epistemic_ingress = (
            EpistemicIngressBatch.empty(tick) if self._epistemic_enabled() else None
        )
        # Step-local audit only; not checkpoint state.  Ordinary signalling
        # resets it before each emission batch.
        self.last_epistemic_sender_energy = 0.0
        self.last_epistemic_reception_stats = KnowledgeStepStats()

    def _epistemic_active_copy_ids(self) -> np.ndarray:
        rows = np.flatnonzero(self.arena.active[: self.arena.size])
        return np.asarray(self.arena.copy_id[rows], dtype=np.uint64)

    def _reconcile_epistemic_payload_store(self) -> None:
        if self.epistemic_payload_store is not None:
            self.epistemic_payload_store.reconcile_active_copy_ids(
                self._epistemic_active_copy_ids()
            )

    def _validate_epistemic_payload_store(self, active_rows: np.ndarray) -> None:
        """Validate the receiver-local content authority for all active copies."""
        if not self._epistemic_enabled():
            return
        store = self.epistemic_payload_store
        if store is None:
            raise AssertionError("epistemic knowledge requires a payload store")
        rows = np.asarray(active_rows, dtype=np.int64)
        active_copy_ids = {
            int(value) for value in self.arena.copy_id[rows].astype(np.uint64).tolist()
        }
        if set(store.copy_provenance) != active_copy_ids:
            raise AssertionError(
                "epistemic payload provenance must match active knowledge copies exactly"
            )
        referenced_content: set[int] = set()
        for row in rows.tolist():
            copy_id = int(self.arena.copy_id[row])
            content_id = int(self.arena.content_id[row])
            holder = int(self.arena.holder_subject_id[row])
            source = int(self.arena.source_subject_id[row])
            record = store.copy_provenance.get(copy_id)
            if record is None:
                raise AssertionError("epistemic knowledge copy is missing provenance")
            if (
                record.local_content_id != content_id
                or record.holder_subject_id != holder
                or record.source_subject_id != source
            ):
                raise AssertionError(
                    "epistemic knowledge copy disagrees with payload provenance"
                )
            if content_id not in store.payload_q:
                raise AssertionError("epistemic knowledge copy references missing payload")
            if store.holder_subject_id.get(content_id) != holder:
                raise AssertionError("epistemic payload holder authority drifted")
            payload = np.asarray(store.payload_q[content_id])
            if payload.shape != (24,) or payload.dtype != np.int16:
                raise AssertionError("epistemic payload must remain 24D int16")
            if int(self.arena.encoded_bytes[row]) != WIRE_BYTES:
                raise AssertionError("epistemic copy accounting must remain 64 bytes")
            referenced_content.add(content_id)
        if referenced_content != set(store.payload_q):
            raise AssertionError("epistemic payload store contains unreferenced content")
        if not (
            set(store.payload_q)
            == set(store.holder_subject_id)
            == set(store.digest)
        ):
            raise AssertionError("epistemic payload store index sets drifted")

    def _publish_knowledge_observation(self, tick: int) -> KnowledgeObservationPlan:
        if not self._epistemic_enabled():
            return self.arena.publish(self.catalog, tick)
        self._reconcile_epistemic_payload_store()
        # Natural ThoughtToken copies never masquerade as legacy
        # context/action/outcome observations.
        return KnowledgeObservationPlan.empty(tick)

    def receive_epistemic_packets(
        self,
        events: Any,
        *,
        active_rows: np.ndarray,
        entity_ids: np.ndarray,
        alive: np.ndarray,
        primary_subject_ids: np.ndarray,
        energy: np.ndarray,
        attention_capacities: np.ndarray,
        knowledge_capacities: np.ndarray,
        run_seed: int,
        tick: int,
    ) -> KnowledgeStepStats:
        """Commit physically delivered packet sidecars before policy execution."""
        stats = KnowledgeStepStats()
        self.last_epistemic_reception_stats = stats
        if not self._epistemic_enabled():
            return stats
        self.epistemic_ingress = EpistemicIngressBatch.empty(tick)
        sidecar = getattr(events, "epistemic_packets", None)
        if sidecar is None or not events.size:
            return stats
        sidecar = sidecar.normalized(int(events.size))
        packet_positions = np.flatnonzero(sidecar.present).astype(np.int32, copy=False)
        stats.transfer_attempts = int(packet_positions.size)
        stats.transfer_delivered = int(packet_positions.size)
        if packet_positions.size == 0:
            return stats

        active = np.asarray(active_rows, dtype=np.int32)
        stable = np.asarray(entity_ids, dtype=np.uint64)
        living = np.asarray(alive, dtype=bool)
        subjects = np.asarray(primary_subject_ids, dtype=np.uint64)
        energy_values = np.asarray(energy)
        attention = np.asarray(attention_capacities, dtype=np.int64)
        capacity = np.asarray(knowledge_capacities, dtype=np.int64)
        if not (
            stable.shape == living.shape == subjects.shape == energy_values.shape
            == attention.shape == capacity.shape
        ):
            raise ValueError("epistemic packet receiver world arrays must align")
        if int(getattr(events, "row_count")) != active.size:
            raise ValueError("epistemic packet receiver active row count drifted")

        event_ids = np.asarray(events.event_ids, dtype=np.uint64)
        receiver_positions = np.asarray(events.receiver_rows, dtype=np.int32)
        receiver_ids = np.asarray(events.receiver_ids, dtype=np.uint64)
        emit_ticks = np.asarray(events.emit_ticks, dtype=np.int64)
        reception_confidence = np.asarray(events.reception_confidences, dtype=np.float32)
        order = np.lexsort(
            (event_ids[packet_positions], receiver_positions[packet_positions])
        )
        packet_positions = packet_positions[order]
        used_attention: dict[int, int] = {}
        used_bytes: dict[int, int] = {}
        immediate_rows: list[int] = []
        immediate_events: list[int] = []
        immediate_content: list[int] = []
        immediate_subjects: list[int] = []
        immediate_actions: list[int] = []
        immediate_payload: list[np.ndarray] = []
        immediate_seen: set[int] = set()
        packet_cfg = self.kcfg.epistemic_packet
        receive_cost = float(packet_cfg.receive_energy_per_byte) * WIRE_BYTES
        byte_budget = int(packet_cfg.receive_byte_budget_per_tick)

        for pos in packet_positions.tolist():
            local_receiver = int(receiver_positions[pos])
            if local_receiver < 0 or local_receiver >= active.size:
                raise RuntimeError("epistemic packet receiver row is outside active observation")
            world_row = int(active[local_receiver])
            if (
                world_row < 0
                or world_row >= stable.size
                or not bool(living[world_row])
                or int(stable[world_row]) != int(receiver_ids[pos])
                or int(subjects[world_row]) <= 0
            ):
                # The physical receiver owner already resolved stable identity;
                # any later lifecycle drift fails closed for the packet only.
                continue
            holder = int(subjects[world_row])
            if used_attention.get(world_row, 0) >= int(attention[world_row]):
                stats.attention_rejected += 1
                continue
            if used_bytes.get(world_row, 0) + WIRE_BYTES > byte_budget:
                # Keep this distinct from KnowledgeArena capacity: bandwidth is
                # a per-tick physical resource, storage is persistent capacity.
                stats.transfer_lost += 1
                continue
            if self.arena.holder_bytes(holder) + WIRE_BYTES > int(capacity[world_row]):
                stats.transfer_capacity_rejected += 1
                continue
            if float(energy_values[world_row]) + 1e-12 < receive_cost:
                stats.transfer_energy_rejected += 1
                continue

            damaged_payload, damaged_indices = damage_packet_payload(
                sidecar.payload_q[pos],
                signal_event_id=int(event_ids[pos]),
                run_seed=int(run_seed),
                emit_tick=int(emit_ticks[pos]),
                probability_per_payload_byte=float(
                    packet_cfg.damage_probability_per_payload_byte
                ),
            )
            if damaged_indices.size:
                stats.transfer_corrupted += 1
            if receive_cost:
                energy_values[world_row] = np.float32(
                    float(energy_values[world_row]) - receive_cost
                )
            stats.receiver_energy += receive_cost
            used_attention[world_row] = used_attention.get(world_row, 0) + 1
            used_bytes[world_row] = used_bytes.get(world_row, 0) + WIRE_BYTES

            store = self.epistemic_payload_store
            if store is None:
                raise RuntimeError("epistemic packet payload store is unavailable")
            local_content_id = store.intern(
                holder_subject_id=holder, payload_q=damaged_payload
            )
            copy_id = self.arena.append(
                holder_subject_id=holder,
                content_id=local_content_id,
                source_subject_id=int(sidecar.source_subject_ids[pos]),
                confidence=0.0,
                sample_count=0,
                created_tick=int(tick),
                last_verified_tick=0,
                encoded_bytes=WIRE_BYTES,
                acquisition_kind=ACQUISITION_TRANSFER,
            )
            store.record_copy(
                copy_id=copy_id,
                local_content_id=local_content_id,
                holder_subject_id=holder,
                source_subject_id=int(sidecar.source_subject_ids[pos]),
                source_action_event_id=int(sidecar.source_action_event_ids[pos]),
                physical_signal_event_id=int(event_ids[pos]),
                receive_tick=int(tick),
                transport_confidence=float(reception_confidence[pos]),
            )
            stats.transfer_committed += 1
            stats.transfer_committed_bytes += WIRE_BYTES
            if world_row not in immediate_seen:
                immediate_seen.add(world_row)
                immediate_rows.append(world_row)
                immediate_events.append(int(event_ids[pos]))
                immediate_content.append(local_content_id)
                immediate_subjects.append(int(sidecar.source_subject_ids[pos]))
                immediate_actions.append(int(sidecar.source_action_event_ids[pos]))
                immediate_payload.append(damaged_payload.copy())

        self.epistemic_ingress = EpistemicIngressBatch(
            tick=int(tick),
            rows=np.asarray(immediate_rows, dtype=np.int32),
            signal_event_ids=np.asarray(immediate_events, dtype=np.uint64),
            local_content_ids=np.asarray(immediate_content, dtype=np.uint64),
            source_subject_ids=np.asarray(immediate_subjects, dtype=np.uint64),
            source_action_event_ids=np.asarray(immediate_actions, dtype=np.uint64),
            payload_q=(
                np.asarray(immediate_payload, dtype=np.int16).reshape(-1, 24)
                if immediate_payload
                else np.empty((0, 24), dtype=np.int16)
            ),
        ).normalized()
        return stats

    def _snapshot_epistemic_state(self) -> dict[str, Any] | None:
        if not self._epistemic_enabled():
            return None
        return {
            "payload_store": copy.deepcopy(self.epistemic_payload_store),
            "ingress": copy.deepcopy(self.epistemic_ingress),
        }

    def _restore_epistemic_state(self, state: dict[str, Any] | None, *, tick: int) -> None:
        if not self._epistemic_enabled():
            self.epistemic_payload_store = None
            self.epistemic_ingress = None
            self.last_epistemic_sender_energy = 0.0
            self.last_epistemic_reception_stats = KnowledgeStepStats()
            return
        state = {} if state is None else state
        self.epistemic_payload_store = copy.deepcopy(
            state.get("payload_store", ThoughtTokenPayloadStore())
        )
        self.epistemic_ingress = copy.deepcopy(
            state.get("ingress", EpistemicIngressBatch.empty(tick))
        )
        self.last_epistemic_sender_energy = 0.0
        self.last_epistemic_reception_stats = KnowledgeStepStats()


__all__ = ["KnowledgeEpistemicMixin"]
