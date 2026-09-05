from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = "se-knowledge-packet-storage-epistemic-ingress-design-v1"
PACKET_SCHEMA = "subject-thought-token-packet-v1"
HEADER_BYTES = 16  # source_subject_id + source_action_event_id
INT16_MAX = 32767


@dataclass(frozen=True)
class PacketCandidate:
    signal_event_id: int
    source_subject_id: int
    source_action_event_id: int
    payload_q: np.ndarray

    @property
    def wire_bytes(self) -> int:
        return HEADER_BYTES + int(np.asarray(self.payload_q, dtype=np.int16).size) * 2


def quantize_token(token: np.ndarray, *, clip: float) -> np.ndarray:
    values = np.asarray(token, dtype=np.float64)
    if values.ndim != 1 or values.size == 0:
        raise ValueError("knowledge packet token must be one non-empty vector")
    if not np.all(np.isfinite(values)) or not float(clip) > 0.0:
        raise ValueError("knowledge packet token/clip must be finite and positive")
    clipped = np.clip(values, -float(clip), float(clip))
    scaled = np.rint(clipped * (INT16_MAX / float(clip)))
    return np.clip(scaled, -INT16_MAX, INT16_MAX).astype(np.int16)


def dequantize_token(payload_q: np.ndarray, *, clip: float) -> np.ndarray:
    values = np.asarray(payload_q, dtype=np.int16)
    if values.ndim != 1 or values.size == 0:
        raise ValueError("knowledge packet payload must be one non-empty vector")
    return (values.astype(np.float64) * (float(clip) / INT16_MAX)).astype(np.float32)


def packet_wire_bytes(token_width: int) -> int:
    width = int(token_width)
    if width <= 0:
        raise ValueError("knowledge packet token width must be positive")
    return HEADER_BYTES + 2 * width


def epistemic_ingress_width(token_width: int) -> int:
    """One presence coordinate plus one reusable role-neutral token block."""
    width = int(token_width)
    if width <= 0:
        raise ValueError("knowledge evidence token width must be positive")
    return 1 + width


def source_snapshot_eligible(*, emitted: bool, resolved_signal: bool, exact_subjectvm_owner: bool) -> bool:
    """Natural packet source requires current graph content and graph-owned communication."""
    return bool(emitted and resolved_signal and exact_subjectvm_owner)


def admit_delivered_packets(
    candidates: tuple[PacketCandidate, ...],
    *,
    delivered_signal_event_ids: np.ndarray,
    attention_slots: int,
    receive_byte_budget: int,
) -> tuple[PacketCandidate, ...]:
    """Content-neutral whole-packet admission after physical SignalEvent delivery.

    This prototype intentionally does not inspect payload values, source identity,
    correctness or outcomes.  It proves the ordering/resource contract only.
    """
    delivered = set(int(v) for v in np.asarray(delivered_signal_event_ids, dtype=np.uint64).tolist())
    slots = max(int(attention_slots), 0)
    budget = max(int(receive_byte_budget), 0)
    eligible = [c for c in candidates if int(c.signal_event_id) in delivered]
    eligible.sort(key=lambda c: int(c.signal_event_id))
    accepted: list[PacketCandidate] = []
    used = 0
    for candidate in eligible:
        if len(accepted) >= slots:
            break
        size = int(candidate.wire_bytes)
        if used + size > budget:
            continue
        accepted.append(candidate)
        used += size
    return tuple(accepted)


def _sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def build_design() -> dict[str, object]:
    profile = (ROOT / "src/se/subject_vm/profiles.py").read_text(encoding="utf-8")
    trace = (ROOT / "src/se/subject_vm/trace.py").read_text(encoding="utf-8")
    ancestry = (ROOT / "src/se/subject_vm/thought_event_causal_ancestry_v2.py").read_text(encoding="utf-8")
    runtime = (ROOT / "src/se/subject_vm/runtime.py").read_text(encoding="utf-8")
    information = (ROOT / "src/se/information.py").read_text(encoding="utf-8")
    capacity = (ROOT / "src/se/differentiation/capacity.py").read_text(encoding="utf-8")

    source_facts = {
        "production_token_width_24": "token_width=24" in profile,
        "production_token_clip_8": "token_clip=8.0" in profile,
        "thought_token_is_graph_produced": "Transient graph-produced token batch" in trace,
        "action_event_id_equals_committed_thought_event_id": "same immutable\nobjective event ID" in ancestry,
        "runtime_keeps_pending_thought_tokens_before_event_commit": "self._pending_thought_tokens" in runtime,
        "physical_received_signal_has_event_ids": "class ReceivedSignalEventBatch" in information and "event_ids" in information,
        "knowledge_capacity_and_attention_are_inherited": "knowledge_capacity_bytes" in capacity and "knowledge_attention_slots" in capacity,
    }
    if not all(source_facts.values()):
        raise AssertionError([k for k, v in source_facts.items() if not v])

    production_wire_bytes = packet_wire_bytes(24)
    production_ingress_width = epistemic_ingress_width(24)
    return {
        "schema": SCHEMA,
        "packet_schema": PACKET_SCHEMA,
        "simulation_runs": 0,
        "shared_runtime_change": False,
        "source_facts": source_facts,
        "packet": {
            "content_source": "current-pending-SubjectVM-ThoughtToken-for-exact-SubjectVM-owned-resolved-SIGNAL",
            "transport_binding": "same-physical-direct-SignalEvent-event-id",
            "payload_dtype": "int16-little-endian",
            "quantization": "symmetric-token-clip-to-[-32767,32767]-v1",
            "header_fields": ["source_subject_id:uint64", "source_action_event_id:uint64"],
            "header_bytes": HEADER_BYTES,
            "production_token_width": 24,
            "production_token_clip": 8.0,
            "production_payload_bytes": 48,
            "production_wire_bytes": production_wire_bytes,
            "content_id_transmitted": False,
            "sender_catalog_dereference_at_receiver": False,
            "partial_packet_admission": False,
        },
        "physical_owner": {
            "signal_event_owns": ["source", "receiver", "event_id", "emit/receive tick", "delay", "detection", "event capacity"],
            "packet_owns": ["encoded payload", "wire byte count", "payload damage result", "source thought provenance"],
            "sender_packet_failure_does_not_cancel_base_signal": True,
            "receiver_packet_failure_does_not_erase_received_signal": True,
            "payload_damage": "content-neutral-per-byte-damage-under-InformationSystem-no-retry-v1",
            "whole_packet_byte_budget": True,
        },
        "receiver": {
            "storage_copy_owner": "KnowledgeArena",
            "payload_store": "generic-local-received-payload-store-keyed-only-after-physical-receipt",
            "dedup_before_receipt": False,
            "dedup_after_receipt": True,
            "attention_owner": "inherited-knowledge_attention_slots",
            "ingress_schema": "single-reusable-epistemic-token-block-v1",
            "ingress_width": production_ingress_width,
            "ingress_width_scales_with_attention_slots": False,
            "neural_metadata": ["presence"],
            "structural_sidecars": ["signal_event_id", "source_subject_id", "source_action_event_id", "acquisition_tick", "transport_confidence"],
            "objective_fact_truth": False,
        },
        "natural_selection": {
            "runtime_random_held_copy_selector": False,
            "current_cognition_is_payload": True,
            "forwarding_model": "recall/integrate-old-evidence-into-current-cognition-then-SIGNAL-current-token",
            "mixed/non-SubjectVM-SIGNAL_packet": "fail-closed-in-v1",
        },
        "verification": {
            "legacy_local_outcome_verifier_reused_for_legacy_schema_only": True,
            "generic_received_token_runtime_truth_verification": False,
            "generic_usefulness_must_flow_through_subject_graph_and_ordinary_consequences": True,
        },
        "implementation_slices": [
            "A: source snapshot + event-bound packet + byte/damage/cost + receiver storage + immediate epistemic ingress",
            "B: held-copy content-addressed epistemic recall, only after A mechanical qualification",
        ],
        "paused_86d_disposition": {
            "reuse": ["fact-only world/objective ingress", "exact item-source structural provenance", "five-coordinate actuator repair"],
            "do_not_reuse_as_knowledge": ["Objective-Fact authority for transferred evidence", "fixed semantic knowledge expansion"],
            "adaptation": "feature-gated epistemic presence+token block beside fact-only input; exact disabled path retained",
        },
        "next_p0": "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_KNOWLEDGE_THOUGHT_TOKEN_PACKET_EPISTEMIC_INGRESS",
        "source_sha256": {
            path: _sha(path)
            for path in (
                "src/se/subject_vm/profiles.py",
                "src/se/subject_vm/trace.py",
                "src/se/subject_vm/thought_event_causal_ancestry_v2.py",
                "src/se/subject_vm/runtime.py",
                "src/se/information.py",
                "src/se/differentiation/capacity.py",
            )
        },
    }


def main() -> None:
    print(json.dumps(build_design(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
