from __future__ import annotations

from contextlib import AbstractContextManager
from typing import Any

import numpy as np

from se.information import InformationSystem
from se.knowledge.epistemic import KnowledgeEpistemicMixin
from se.policy import Action
from se.runtime import signalling as signalling_module
from se.runtime import sim as sim_module
from se.subject_vm.config import SUBJECT_VM_FEEDBACK_ACTION_WIDTH, SUBJECT_VM_FEEDBACK_EVENT_WIDTH


def _nonzero_rows(values: np.ndarray) -> np.ndarray:
    arr = np.asarray(values)
    if arr.ndim != 2:
        raise RuntimeError("sender-content observer expects a 2D token array")
    return np.any(arr != 0, axis=1)


def _learned_rows(storage: Any, rows: np.ndarray) -> np.ndarray:
    idx = np.asarray(rows, dtype=np.int32)
    node = np.asarray(storage.node_learned_bias_delta[idx], dtype=np.float64)
    edge = np.asarray(storage.edge_learned_forward_gate_delta[idx], dtype=np.float64)
    return np.any(np.abs(node) > 1.0e-12, axis=1) | np.any(np.abs(edge) > 1.0e-12, axis=1)


class IntegratedSenderContentObserver(AbstractContextManager["IntegratedSenderContentObserver"]):
    """Read-only observer for the natural sender-content funnel."""

    STAGES = (
        "ACTIVE_FACT_FEEDBACK",
        "ACTIVE_ELIGIBILITY",
        "ACTIVE_FACT_FEEDBACK_AND_ELIGIBILITY",
        "ACTIVE_LEARNED_STATE",
        "PENDING_TOKEN",
        "PENDING_FLOAT_NONZERO",
        "FINAL_SIGNAL",
        "FINAL_SIGNAL_PENDING",
        "FINAL_SIGNAL_PENDING_FLOAT_NONZERO",
        "PACKET_FREEZE",
        "PACKET_FREEZE_FLOAT_NONZERO",
        "PACKET_FREEZE_QUANTIZED_NONZERO",
        "PACKET_FREEZE_SENDER_LEARNED_STATE",
        "PACKET_FREEZE_QUANTIZED_NONZERO_AND_SENDER_LEARNED_STATE",
        "PHYSICAL_DELIVERY",
        "RECEIVER_INGRESS",
    )

    def __init__(self) -> None:
        self._saved: list[tuple[Any, str, Any]] = []
        self.stage_counts = {name: 0 for name in self.STAGES}
        self.stage_entities = {name: set() for name in self.STAGES}
        self.call_counts = {"graph": 0, "freeze": 0, "delivery": 0, "receive": 0}
        self.packet_actions: dict[int, dict[str, Any]] = {}
        self.physical_events: dict[int, int] = {}
        self.join_misses = {"delivery_without_freeze": 0, "ingress_without_delivery": 0}

    def _patch(self, owner: Any, name: str, value: Any) -> None:
        self._saved.append((owner, name, getattr(owner, name)))
        setattr(owner, name, value)

    def _record(self, stage: str, entity_ids: np.ndarray | list[int]) -> None:
        values = np.asarray(entity_ids, dtype=np.uint64).reshape(-1)
        self.stage_counts[stage] += int(values.size)
        self.stage_entities[stage].update(int(v) for v in values.tolist())

    def __enter__(self):
        original_graph = sim_module.subject_vm_action_potentials
        original_freeze = signalling_module._freeze_epistemic_signal_packets
        original_delivery = InformationSystem._receive_direct_events
        original_receive = KnowledgeEpistemicMixin.receive_epistemic_packets

        def graph(simulation, active, energy, local_resources, info):
            result = original_graph(simulation, active, energy, local_resources, info)
            self.call_counts["graph"] += 1
            rows = np.asarray(active, dtype=np.int32)
            emitted, tokens = simulation.subject_vm.pending_thought_token_values(rows)
            emitted = np.asarray(emitted, dtype=bool)
            if tokens.shape != (rows.size, 24):
                raise RuntimeError("pending ThoughtToken width drifted")
            entity_ids = np.asarray(simulation.entities.entity_id[rows], dtype=np.uint64)
            storage = simulation.subject_vm.storage
            if storage is not None and rows.size:
                node = np.asarray(storage.node_expressed[rows], dtype=bool)
                feedback_port = np.asarray(storage.node_feedback_port[rows], dtype=np.int16)
                feedback_gate = np.asarray(storage.node_feedback_gate[rows], dtype=np.float64)
                fact_feedback = np.any(
                    node
                    & (feedback_port >= SUBJECT_VM_FEEDBACK_ACTION_WIDTH)
                    & (feedback_port < SUBJECT_VM_FEEDBACK_EVENT_WIDTH)
                    & (np.abs(feedback_gate) > 1.0e-8),
                    axis=1,
                )
                node_eligibility = np.any(
                    node
                    & ((np.asarray(storage.node_plasticity_flags[rows]) & 1) != 0)
                    & (np.abs(np.asarray(storage.node_eligibility_gate[rows], dtype=np.float64)) > 1.0e-8),
                    axis=1,
                )
                edge = np.asarray(storage.edge_expressed[rows], dtype=bool)
                edge_eligibility = np.any(
                    edge
                    & ((np.asarray(storage.plasticity_flags[rows]) & 1) != 0)
                    & (np.abs(np.asarray(storage.edge_eligibility_gate[rows], dtype=np.float64)) > 1.0e-8),
                    axis=1,
                )
                eligibility = node_eligibility | edge_eligibility
                learned = _learned_rows(storage, rows)
                if np.any(fact_feedback):
                    self._record("ACTIVE_FACT_FEEDBACK", entity_ids[fact_feedback])
                if np.any(eligibility):
                    self._record("ACTIVE_ELIGIBILITY", entity_ids[eligibility])
                joint = fact_feedback & eligibility
                if np.any(joint):
                    self._record("ACTIVE_FACT_FEEDBACK_AND_ELIGIBILITY", entity_ids[joint])
                if np.any(learned):
                    self._record("ACTIVE_LEARNED_STATE", entity_ids[learned])
            if np.any(emitted):
                self._record("PENDING_TOKEN", entity_ids[emitted])
            nonzero = emitted & _nonzero_rows(tokens)
            if np.any(nonzero):
                self._record("PENDING_FLOAT_NONZERO", entity_ids[nonzero])
            return result

        def freeze(simulation, *args, **kwargs):
            self.call_counts["freeze"] += 1
            actors = np.asarray(kwargs.get("actors", ()), dtype=np.int32)
            intents = kwargs.get("intents")
            positions = kwargs.get("intent_positions")
            if actors.size:
                emitted, tokens = simulation.subject_vm.pending_thought_token_values(actors)
                emitted = np.asarray(emitted, dtype=bool)
                token_nonzero = emitted & _nonzero_rows(tokens)
                entity_ids = np.asarray(simulation.entities.entity_id[actors], dtype=np.uint64)
                final_signal = np.zeros(actors.size, dtype=bool)
                if intents is not None and positions is not None:
                    pos = np.asarray(positions, dtype=np.int32)
                    if pos.shape != (actors.size,):
                        raise RuntimeError("sender-content observer intent positions drifted")
                    actions = np.asarray(intents.action, dtype=np.int16)
                    final_signal = actions[pos] == int(Action.SIGNAL)
                if np.any(final_signal):
                    self._record("FINAL_SIGNAL", entity_ids[final_signal])
                signal_pending = final_signal & emitted
                if np.any(signal_pending):
                    self._record("FINAL_SIGNAL_PENDING", entity_ids[signal_pending])
                signal_nonzero = final_signal & token_nonzero
                if np.any(signal_nonzero):
                    self._record("FINAL_SIGNAL_PENDING_FLOAT_NONZERO", entity_ids[signal_nonzero])
            sidecar = original_freeze(simulation, *args, **kwargs)
            if sidecar is None or actors.size == 0:
                return sidecar
            sidecar = sidecar.normalized(actors.size)
            present = np.asarray(sidecar.present, dtype=bool)
            if not np.any(present):
                return sidecar
            emitted, tokens = simulation.subject_vm.pending_thought_token_values(actors)
            entity_ids = np.asarray(simulation.entities.entity_id[actors], dtype=np.uint64)
            learned = _learned_rows(simulation.subject_vm.storage, actors)
            float_nonzero = _nonzero_rows(tokens)
            quantized_nonzero = _nonzero_rows(sidecar.payload_q)
            self._record("PACKET_FREEZE", entity_ids[present])
            self._record("PACKET_FREEZE_FLOAT_NONZERO", entity_ids[present & float_nonzero])
            self._record("PACKET_FREEZE_QUANTIZED_NONZERO", entity_ids[present & quantized_nonzero])
            self._record("PACKET_FREEZE_SENDER_LEARNED_STATE", entity_ids[present & learned])
            self._record(
                "PACKET_FREEZE_QUANTIZED_NONZERO_AND_SENDER_LEARNED_STATE",
                entity_ids[present & quantized_nonzero & learned],
            )
            for local in np.flatnonzero(present).tolist():
                action_id = int(sidecar.source_action_event_ids[local])
                self.packet_actions[action_id] = {
                    "entity_id": int(entity_ids[local]),
                    "float_nonzero": bool(float_nonzero[local]),
                    "quantized_nonzero": bool(quantized_nonzero[local]),
                    "sender_learned_state": bool(learned[local]),
                }
            return sidecar

        def delivery(info, *args, **kwargs):
            events = original_delivery(info, *args, **kwargs)
            self.call_counts["delivery"] += 1
            sidecar = getattr(events, "epistemic_packets", None)
            if sidecar is None or not int(events.size):
                return events
            sidecar = sidecar.normalized(int(events.size))
            for pos in np.flatnonzero(np.asarray(sidecar.present, dtype=bool)).tolist():
                aid = int(sidecar.source_action_event_ids[pos])
                eid = int(events.event_ids[pos])
                source = self.packet_actions.get(aid)
                if source is None:
                    self.join_misses["delivery_without_freeze"] += 1
                else:
                    self._record("PHYSICAL_DELIVERY", [source["entity_id"]])
                self.physical_events[eid] = aid
            return events

        def receive(knowledge, *args, **kwargs):
            stats = original_receive(knowledge, *args, **kwargs)
            self.call_counts["receive"] += 1
            ingress = getattr(knowledge, "epistemic_ingress", None)
            if ingress is None:
                return stats
            ingress = ingress.normalized()
            for eid in np.asarray(ingress.signal_event_ids, dtype=np.uint64).tolist():
                aid = self.physical_events.get(int(eid))
                source = None if aid is None else self.packet_actions.get(aid)
                if source is None:
                    self.join_misses["ingress_without_delivery"] += 1
                else:
                    self._record("RECEIVER_INGRESS", [source["entity_id"]])
            return stats

        self._patch(sim_module, "subject_vm_action_potentials", graph)
        self._patch(signalling_module, "_freeze_epistemic_signal_packets", freeze)
        self._patch(InformationSystem, "_receive_direct_events", delivery)
        self._patch(KnowledgeEpistemicMixin, "receive_epistemic_packets", receive)
        return self

    def __exit__(self, exc_type, exc, tb):
        while self._saved:
            owner, name, value = self._saved.pop()
            setattr(owner, name, value)
        return None

    def payload(self) -> dict[str, Any]:
        return {
            "stage_counts": dict(self.stage_counts),
            "stage_unique_sender_entities": {
                name: len(values) for name, values in self.stage_entities.items()
            },
            "stage_support": {
                name: bool(self.stage_counts[name] > 0) for name in self.STAGES
            },
            "call_counts": dict(self.call_counts),
            "packet_action_records": len(self.packet_actions),
            "physical_event_records": len(self.physical_events),
            "join_misses": dict(self.join_misses),
            "learned_state_is_colocation_not_causal_attribution": True,
        }
