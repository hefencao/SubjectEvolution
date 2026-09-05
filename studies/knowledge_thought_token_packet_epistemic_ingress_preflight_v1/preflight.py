"""Study-local mechanical preflight for unified ThoughtToken knowledge packets.

This module deliberately does not modify or monkey-patch shared runtime.  It
turns the v0.615 design into executable value-neutral mechanics so a later
shared-implementation admission review can distinguish an ABI/lifecycle seam
from an unresolved scientific owner.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import copy
import hashlib
import json
from pathlib import Path
import struct
from typing import Iterable

import numpy as np

from se.policy import Action
from se.random_api import RandomContext, Stream, bernoulli
from se.subjects.control import ControllerKind

SCHEMA = "se-knowledge-thought-token-packet-epistemic-ingress-preflight-v1"
PACKET_SCHEMA = "subject-thought-token-packet-v1"
TOKEN_WIDTH = 24
TOKEN_CLIP = 8.0
PROVENANCE_HEADER_BYTES = 16
PAYLOAD_BYTES = TOKEN_WIDTH * 2
WIRE_BYTES = PROVENANCE_HEADER_BYTES + PAYLOAD_BYTES
EPISTEMIC_INGRESS_WIDTH = 1 + TOKEN_WIDTH
PACKET_DAMAGE_PHASE = 194


@dataclass(frozen=True)
class SourceIntentFixture:
    """Minimal exact-controller provenance needed to attach a packet."""

    action: int
    carrier_entity_id: int
    owner_entity_id: int
    proposer_subject_id: int
    owner_subject_id: int
    controller_kind: int
    contributor_subject_ids: tuple[int, ...]
    contributor_controller_kinds: tuple[int, ...]
    contribution_weights: tuple[float, ...]
    heuristic_control: bool = False
    autonomy_control: bool = False


def exact_subjectvm_signal_owner(intent: SourceIntentFixture) -> bool:
    """Mirror the current canonical body-owner fail-closed provenance rule."""
    if (
        int(intent.action) != int(Action.SIGNAL)
        or intent.carrier_entity_id <= 0
        or intent.owner_entity_id <= 0
        or intent.proposer_subject_id <= 0
        or intent.owner_subject_id <= 0
        or int(intent.carrier_entity_id) != int(intent.owner_entity_id)
        or int(intent.proposer_subject_id) != int(intent.owner_subject_id)
        or int(intent.controller_kind) != int(ControllerKind.BODY)
        or bool(intent.heuristic_control)
        or bool(intent.autonomy_control)
    ):
        return False
    if not (
        len(intent.contributor_subject_ids)
        == len(intent.contributor_controller_kinds)
        == len(intent.contribution_weights)
    ):
        return False
    nonzero = [i for i, weight in enumerate(intent.contribution_weights) if float(weight) > 0.0]
    if len(nonzero) != 1:
        return False
    i = nonzero[0]
    return bool(
        np.isfinite(float(intent.contribution_weights[i]))
        and float(intent.contribution_weights[i]) == 1.0
        and int(intent.contributor_subject_ids[i]) == int(intent.proposer_subject_id)
        and int(intent.contributor_controller_kinds[i]) == int(ControllerKind.BODY)
    )


def quantize_token(token: np.ndarray, *, clip: float = TOKEN_CLIP) -> np.ndarray:
    values = np.asarray(token, dtype=np.float32)
    if values.shape != (TOKEN_WIDTH,) or np.any(~np.isfinite(values)):
        raise ValueError("ThoughtToken must be one finite production-width vector")
    if not np.isfinite(clip) or clip <= 0.0:
        raise ValueError("token clip must be positive and finite")
    bounded = np.clip(values.astype(np.float64), -float(clip), float(clip))
    return np.rint(bounded * (32767.0 / float(clip))).astype(np.int16)


def dequantize_token(payload_q: np.ndarray, *, clip: float = TOKEN_CLIP) -> np.ndarray:
    q = np.asarray(payload_q, dtype=np.int16)
    if q.shape != (TOKEN_WIDTH,):
        raise ValueError("packet payload must contain one production-width int16 token")
    return (q.astype(np.float64) * (float(clip) / 32767.0)).astype(np.float32)


@dataclass(frozen=True)
class PacketSnapshot:
    """Packet sidecar keyed to one physical SignalEvent.

    ``signal_event_id`` is a local join key owned by the physical transport and
    is not counted in the packet wire bytes.  Only the two source-provenance
    uint64 fields plus the int16 token payload form the 64-byte packet.
    """

    signal_event_id: int
    source_subject_id: int
    source_action_event_id: int
    payload_q: np.ndarray

    def __post_init__(self) -> None:
        payload = np.asarray(self.payload_q, dtype=np.int16)
        if (
            self.signal_event_id <= 0
            or self.source_subject_id <= 0
            or self.source_action_event_id <= 0
            or payload.shape != (TOKEN_WIDTH,)
        ):
            raise ValueError("packet snapshot contains invalid identity/payload")
        object.__setattr__(self, "payload_q", payload.copy())

    @property
    def wire_bytes(self) -> int:
        return WIRE_BYTES

    def payload_bytes(self) -> bytes:
        return np.asarray(self.payload_q, dtype="<i2").tobytes(order="C")

    def wire_image(self) -> bytes:
        return struct.pack("<QQ", self.source_subject_id, self.source_action_event_id) + self.payload_bytes()


@dataclass(frozen=True)
class SenderPacketResult:
    ordinary_signal_remains: bool
    packet: PacketSnapshot | None
    charged_energy: float
    damage_draws: int = 0


def freeze_source_packet(
    *,
    packet_enabled: bool,
    ordinary_signal_enqueued: bool,
    intent: SourceIntentFixture,
    thought_token_emitted: bool,
    thought_token: np.ndarray,
    signal_event_id: int,
    source_action_event_id: int,
    sender_energy: float,
    send_base_energy: float,
    send_energy_per_byte: float,
) -> SenderPacketResult:
    """Attach current cognition only when exact owner and physical signal exist."""
    if not ordinary_signal_enqueued:
        return SenderPacketResult(False, None, 0.0)
    if not packet_enabled:
        return SenderPacketResult(True, None, 0.0)
    if (
        not thought_token_emitted
        or signal_event_id <= 0
        or source_action_event_id <= 0
        or not exact_subjectvm_signal_owner(intent)
    ):
        return SenderPacketResult(True, None, 0.0)
    cost = float(send_base_energy) + float(send_energy_per_byte) * WIRE_BYTES
    if not np.isfinite(cost) or cost < 0.0:
        raise ValueError("packet send energy contract is invalid")
    if float(sender_energy) + 1e-12 < cost:
        return SenderPacketResult(True, None, 0.0)
    packet = PacketSnapshot(
        signal_event_id=int(signal_event_id),
        source_subject_id=int(intent.owner_subject_id),
        source_action_event_id=int(source_action_event_id),
        payload_q=quantize_token(thought_token),
    )
    return SenderPacketResult(True, packet, cost)


@dataclass(frozen=True)
class PacketDamageResult:
    packet: PacketSnapshot
    damaged_byte_indices: tuple[int, ...]
    random_draws: int


def damage_packet_payload(
    packet: PacketSnapshot,
    *,
    enabled: bool,
    run_seed: int,
    emit_tick: int,
    probability_per_payload_byte: float,
) -> PacketDamageResult:
    """Stateless content-neutral byte damage without a second delivery draw.

    The keyed domain is frozen for the preflight as
    ``Stream.KNOWLEDGE_DAMAGE / phase=194``.  The physical signal event ID is
    the random key and byte position is the draw index.  Provenance/event
    identity is not mutated; only payload bytes can be damaged.
    """
    probability = float(probability_per_payload_byte)
    if not 0.0 <= probability <= 1.0:
        raise ValueError("packet damage probability must be in [0,1]")
    if not enabled or probability == 0.0:
        return PacketDamageResult(copy.deepcopy(packet), (), 0)
    raw = np.frombuffer(packet.payload_bytes(), dtype=np.uint8).copy()
    indices = np.arange(raw.size, dtype=np.uint64)
    event_keys = np.full(raw.size, np.uint64(packet.signal_event_id), dtype=np.uint64)
    ctx = RandomContext(int(run_seed), int(emit_tick), phase=PACKET_DAMAGE_PHASE, stream=Stream.KNOWLEDGE_DAMAGE)
    damaged = np.asarray(bernoulli(ctx, event_keys, probability, draw_index=indices), dtype=bool)
    # Fixed low-bit flip is content-independent; the random decision reads only
    # event identity and byte position.
    raw[damaged] ^= np.uint8(0x01)
    q = np.frombuffer(raw.tobytes(), dtype="<i2").astype(np.int16, copy=True)
    result = PacketSnapshot(
        signal_event_id=packet.signal_event_id,
        source_subject_id=packet.source_subject_id,
        source_action_event_id=packet.source_action_event_id,
        payload_q=q,
    )
    return PacketDamageResult(
        packet=result,
        damaged_byte_indices=tuple(int(i) for i in np.flatnonzero(damaged).tolist()),
        random_draws=int(raw.size),
    )


@dataclass(frozen=True)
class DeliveredSignal:
    event_id: int
    receiver_subject_id: int
    receive_tick: int
    reception_confidence: float

    def __post_init__(self) -> None:
        if self.event_id <= 0 or self.receiver_subject_id <= 0 or self.receive_tick < 0:
            raise ValueError("delivered signal identity is invalid")
        if not 0.0 <= float(self.reception_confidence) <= 1.0:
            raise ValueError("reception confidence must be in [0,1]")


@dataclass(frozen=True)
class AcceptedPacket:
    packet: PacketSnapshot
    signal: DeliveredSignal
    receive_energy: float


@dataclass(frozen=True)
class ReceiverAdmissionResult:
    ordinary_delivered_event_ids: tuple[int, ...]
    accepted: tuple[AcceptedPacket, ...]
    rejected_missing_signal: int
    rejected_attention: int
    rejected_byte_budget: int
    rejected_energy: int
    charged_energy: float


def admit_delivered_packets(
    packets: Iterable[PacketSnapshot],
    delivered_signals: Iterable[DeliveredSignal],
    *,
    attention_slots: int,
    receive_byte_budget: int,
    receiver_energy: float,
    receive_energy_per_byte: float,
) -> ReceiverAdmissionResult:
    """Join by physical event ID and apply content-neutral whole-packet limits."""
    if attention_slots < 0 or receive_byte_budget < 0 or receiver_energy < 0.0:
        raise ValueError("receiver packet limits must be non-negative")
    per_packet_energy = float(receive_energy_per_byte) * WIRE_BYTES
    if not np.isfinite(per_packet_energy) or per_packet_energy < 0.0:
        raise ValueError("packet receive energy contract is invalid")
    signals = tuple(delivered_signals)
    signal_by_event = {int(x.event_id): x for x in signals}
    if len(signal_by_event) != len(signals):
        raise ValueError("physical delivered signal event IDs must be unique")
    packet_seq = tuple(packets)
    if len({int(x.signal_event_id) for x in packet_seq}) != len(packet_seq):
        raise ValueError("packet event join keys must be unique")
    ordinary = tuple(sorted(signal_by_event))
    matched: list[tuple[PacketSnapshot, DeliveredSignal]] = []
    missing = 0
    for packet in packet_seq:
        signal = signal_by_event.get(int(packet.signal_event_id))
        if signal is None:
            missing += 1
        else:
            matched.append((packet, signal))
    # Packet resource arbitration may use the stable physical event identity,
    # never packet bytes/source usefulness/confidence.
    matched.sort(key=lambda item: int(item[1].event_id))
    accepted: list[AcceptedPacket] = []
    attention_rejected = byte_rejected = energy_rejected = 0
    used_bytes = 0
    used_energy = 0.0
    for packet, signal in matched:
        if len(accepted) >= int(attention_slots):
            attention_rejected += 1
            continue
        if used_bytes + packet.wire_bytes > int(receive_byte_budget):
            byte_rejected += 1
            continue
        if used_energy + per_packet_energy > float(receiver_energy) + 1e-12:
            energy_rejected += 1
            continue
        used_bytes += packet.wire_bytes
        used_energy += per_packet_energy
        accepted.append(AcceptedPacket(packet, signal, per_packet_energy))
    return ReceiverAdmissionResult(
        ordinary_delivered_event_ids=ordinary,
        accepted=tuple(accepted),
        rejected_missing_signal=missing,
        rejected_attention=attention_rejected,
        rejected_byte_budget=byte_rejected,
        rejected_energy=energy_rejected,
        charged_energy=float(used_energy),
    )


@dataclass(frozen=True)
class ReceiverCopy:
    copy_id: int
    local_content_id: int
    source_subject_id: int
    source_action_event_id: int
    signal_event_id: int
    acquisition_tick: int
    transport_confidence: float


@dataclass
class LocalReceivedPayloadStore:
    """Receiver-local payload dedup plus copy provenance after physical receipt."""

    payloads: dict[int, np.ndarray] = field(default_factory=dict)
    digest_to_content_id: dict[str, int] = field(default_factory=dict)
    copies: list[ReceiverCopy] = field(default_factory=list)
    next_content_id: int = 1
    next_copy_id: int = 1

    def commit(self, accepted: AcceptedPacket) -> ReceiverCopy:
        raw = accepted.packet.payload_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        content_id = self.digest_to_content_id.get(digest)
        if content_id is None:
            content_id = self.next_content_id
            self.next_content_id += 1
            self.digest_to_content_id[digest] = content_id
            self.payloads[content_id] = accepted.packet.payload_q.copy()
        copy_row = ReceiverCopy(
            copy_id=self.next_copy_id,
            local_content_id=content_id,
            source_subject_id=accepted.packet.source_subject_id,
            source_action_event_id=accepted.packet.source_action_event_id,
            signal_event_id=accepted.packet.signal_event_id,
            acquisition_tick=accepted.signal.receive_tick,
            transport_confidence=float(accepted.signal.reception_confidence),
        )
        self.next_copy_id += 1
        self.copies.append(copy_row)
        return copy_row

    def clone(self) -> "LocalReceivedPayloadStore":
        return copy.deepcopy(self)


@dataclass(frozen=True)
class PendingPacket:
    packet: PacketSnapshot
    receiver_subject_id: int
    scheduled_receive_tick: int


@dataclass
class PendingPacketState:
    """Study model of packet sidecars sharing InformationSystem persistence."""

    pending: list[PendingPacket] = field(default_factory=list)

    def clone(self) -> "PendingPacketState":
        return copy.deepcopy(self)

    def checkpoint(self) -> "PendingPacketState":
        return copy.deepcopy(self)

    @classmethod
    def restore(cls, snapshot: "PendingPacketState") -> "PendingPacketState":
        return copy.deepcopy(snapshot)


def epistemic_ingress_block(packet: PacketSnapshot) -> np.ndarray:
    values = np.empty(EPISTEMIC_INGRESS_WIDTH, dtype=np.float32)
    values[0] = np.float32(1.0)
    values[1:] = dequantize_token(packet.payload_q)
    return values


def epistemic_ingress_sequence(accepted: Iterable[AcceptedPacket]) -> np.ndarray:
    rows = tuple(accepted)
    if not rows:
        return np.empty((0, EPISTEMIC_INGRESS_WIDTH), dtype=np.float32)
    return np.stack([epistemic_ingress_block(item.packet) for item in rows], axis=0)


def _read(path: str) -> str:
    root = Path(__file__).resolve().parents[2]
    return (root / path).read_text(encoding="utf-8")


def _sha(path: str) -> str:
    root = Path(__file__).resolve().parents[2]
    return hashlib.sha256((root / path).read_bytes()).hexdigest()


def source_facts() -> dict[str, bool]:
    profiles = _read("src/se/subject_vm/profiles.py")
    trace = _read("src/se/subject_vm/trace.py")
    runtime = _read("src/se/subject_vm/runtime.py")
    ancestry = _read("src/se/subject_vm/thought_event_causal_ancestry_v2.py")
    intents = _read("src/se/intents.py")
    canonical = _read("src/se/subject_vm/canonical_decision_ancestry.py")
    information = _read("src/se/information.py")
    checkpointing = _read("src/se/runtime/checkpointing.py")
    capacity = _read("src/se/differentiation/capacity.py")
    ownership = _read("src/se/subject_vm/ownership.py")
    storage = _read("src/se/knowledge/storage.py")
    return {
        "production_token_width_24_clip_8": "token_width=24" in profiles and "token_clip=8.0" in profiles,
        "thought_token_is_graph_produced": "Transient graph-produced token batch" in trace,
        "runtime_holds_pending_thought_token_before_commit": "self._pending_thought_tokens" in runtime,
        "action_event_identity_is_final_thought_event_root": "source_action_event_id == committed final ThoughtEvent event_id" in ancestry or "same immutable" in ancestry,
        "intent_carries_complete_controller_provenance": all(x in intents for x in ("proposer_subject_id", "controller_kind", "contributor_subject_ids", "contribution_weights", "heuristic_control", "autonomy_control")),
        "canonical_body_binding_is_fail_closed": all(x in canonical for x in ("nonzero.size != 1", "float(row_weights[source]) != 1.0", "heuristic_values", "autonomy_values", "body_controller_kind")),
        "physical_transport_generates_stable_event_ids_and_queues_stable_ids": all(x in information for x in ("_signal_event_ids", "event_ids=event_ids[selected]", "source_ids=source_ids[selected]", "receiver_ids=receiver_ids[selected]")),
        "physical_receiver_owns_delivery_detection_capacity": "delivery timing, receiver resolution, detection" in information and "capacity arbitration" in information,
        "information_pending_queue_is_checkpoint_and_clone_persistent": '"information": copy.deepcopy(self.information)' in checkpointing and "branch.information = copy.deepcopy(self.information)" in checkpointing,
        "knowledge_capacity_attention_are_inherited": "knowledge_capacity_bytes" in capacity and "knowledge_attention_slots" in capacity,
        "knowledge_arena_has_receiver_local_copy_capacity_owner": "class KnowledgeArena" in storage and "holder_subject_id" in storage and "encoded_bytes" in storage,
        "parallel_action_routers_are_forbidden_under_subjectvm": "active Subject VM is the sole optional action-routing owner" in ownership,
    }


def build_preflight() -> dict[str, object]:
    facts = source_facts()
    return {
        "schema": SCHEMA,
        "classification": "THOUGHT_TOKEN_PACKET_EPISTEMIC_INGRESS_MECHANICALLY_QUALIFIED_SHARED_IMPLEMENTATION_ADMISSION_REVIEW_NEXT",
        "simulation_runs": 0,
        "shared_runtime_change": False,
        "packet_schema": PACKET_SCHEMA,
        "mechanical_contract_count": 12,
        "source_facts": facts,
        "source_fact_passed": int(sum(bool(v) for v in facts.values())),
        "source_fact_total": len(facts),
        "frozen_contract": {
            "token_width": TOKEN_WIDTH,
            "token_clip": TOKEN_CLIP,
            "payload_dtype": "int16-little-endian",
            "payload_bytes": PAYLOAD_BYTES,
            "provenance_header_bytes": PROVENANCE_HEADER_BYTES,
            "wire_bytes": WIRE_BYTES,
            "epistemic_ingress_width": EPISTEMIC_INGRESS_WIDTH,
            "damage_stream": int(Stream.KNOWLEDGE_DAMAGE),
            "damage_phase": PACKET_DAMAGE_PHASE,
            "damage_key": "physical-signal-event-id",
            "damage_draw_index": "payload-byte-index",
            "content_id_transmitted": False,
            "partial_packet_admission": False,
            "ordinary_signal_cancelled_by_packet_failure": False,
            "runtime_random_held_copy_selector": False,
            "received_content_is_objective_fact_truth": False,
        },
        "source_sha256": {
            path: _sha(path)
            for path in (
                "src/se/subject_vm/profiles.py",
                "src/se/subject_vm/trace.py",
                "src/se/subject_vm/runtime.py",
                "src/se/subject_vm/thought_event_causal_ancestry_v2.py",
                "src/se/intents.py",
                "src/se/subject_vm/canonical_decision_ancestry.py",
                "src/se/information.py",
                "src/se/runtime/checkpointing.py",
                "src/se/differentiation/capacity.py",
                "src/se/knowledge/storage.py",
                "src/se/subject_vm/ownership.py",
            )
        },
        "next_p0": "REVIEW_UNIFIED_SUBJECT_GRAPH_KNOWLEDGE_THOUGHT_TOKEN_PACKET_SHARED_IMPLEMENTATION_ADMISSION",
    }


def main() -> None:
    print(json.dumps(build_preflight(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
