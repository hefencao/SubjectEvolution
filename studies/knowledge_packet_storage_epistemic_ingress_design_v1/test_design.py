import numpy as np

from studies.knowledge_packet_storage_epistemic_ingress_design_v1.design import (
    PacketCandidate,
    admit_delivered_packets,
    build_design,
    dequantize_token,
    epistemic_ingress_width,
    packet_wire_bytes,
    quantize_token,
    source_snapshot_eligible,
)


def _candidate(event_id: int, value: int, width: int = 24) -> PacketCandidate:
    return PacketCandidate(
        signal_event_id=event_id,
        source_subject_id=100 + event_id,
        source_action_event_id=1000 + event_id,
        payload_q=np.full(width, value, dtype=np.int16),
    )


def test_production_packet_is_64_bytes_and_quantization_is_role_neutral_bounded() -> None:
    token = np.linspace(-8.0, 8.0, 24, dtype=np.float32)
    q = quantize_token(token, clip=8.0)
    decoded = dequantize_token(q, clip=8.0)
    assert packet_wire_bytes(24) == 64
    assert q.shape == (24,) and q.dtype == np.int16
    assert np.max(np.abs(decoded.astype(np.float64) - token.astype(np.float64))) <= 8.0 / 32767.0
    assert build_design()["packet"]["content_id_transmitted"] is False


def test_packet_cannot_arrive_without_its_physical_signal_event() -> None:
    packets = (_candidate(11, 1), _candidate(12, 2))
    accepted = admit_delivered_packets(
        packets,
        delivered_signal_event_ids=np.array([12], dtype=np.uint64),
        attention_slots=4,
        receive_byte_budget=256,
    )
    assert [item.signal_event_id for item in accepted] == [12]


def test_admission_is_content_neutral_order_invariant_and_whole_packet_only() -> None:
    a, b, c = _candidate(30, 300), _candidate(10, -200), _candidate(20, 7)
    delivered = np.array([30, 10, 20], dtype=np.uint64)
    first = admit_delivered_packets((a, b, c), delivered_signal_event_ids=delivered, attention_slots=2, receive_byte_budget=128)
    second = admit_delivered_packets((c, a, b), delivered_signal_event_ids=delivered[::-1], attention_slots=2, receive_byte_budget=128)
    assert [x.signal_event_id for x in first] == [10, 20]
    assert [x.signal_event_id for x in second] == [10, 20]
    # One byte short cannot partially admit a second 64-byte packet.
    limited = admit_delivered_packets((b, c), delivered_signal_event_ids=delivered, attention_slots=2, receive_byte_budget=127)
    assert [x.signal_event_id for x in limited] == [10]


def test_ingress_width_is_one_reusable_block_not_attention_slots_times_token_width() -> None:
    assert epistemic_ingress_width(24) == 25
    design = build_design()
    assert design["receiver"]["ingress_width"] == 25
    assert design["receiver"]["ingress_width_scales_with_attention_slots"] is False


def test_natural_source_requires_graph_content_resolved_signal_and_exact_subjectvm_owner() -> None:
    assert source_snapshot_eligible(emitted=True, resolved_signal=True, exact_subjectvm_owner=True)
    assert not source_snapshot_eligible(emitted=False, resolved_signal=True, exact_subjectvm_owner=True)
    assert not source_snapshot_eligible(emitted=True, resolved_signal=False, exact_subjectvm_owner=True)
    assert not source_snapshot_eligible(emitted=True, resolved_signal=True, exact_subjectvm_owner=False)
