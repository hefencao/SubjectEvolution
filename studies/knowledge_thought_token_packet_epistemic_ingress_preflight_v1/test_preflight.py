import dataclasses
import numpy as np

from se.policy import Action
from se.subjects.control import ControllerKind
from studies.knowledge_thought_token_packet_epistemic_ingress_preflight_v1.preflight import (
    EPISTEMIC_INGRESS_WIDTH,
    PAYLOAD_BYTES,
    TOKEN_CLIP,
    TOKEN_WIDTH,
    WIRE_BYTES,
    AcceptedPacket,
    DeliveredSignal,
    LocalReceivedPayloadStore,
    PacketSnapshot,
    PendingPacket,
    PendingPacketState,
    SourceIntentFixture,
    admit_delivered_packets,
    build_preflight,
    damage_packet_payload,
    dequantize_token,
    epistemic_ingress_sequence,
    exact_subjectvm_signal_owner,
    freeze_source_packet,
    quantize_token,
)


def _intent(**overrides) -> SourceIntentFixture:
    values = dict(
        action=int(Action.SIGNAL),
        carrier_entity_id=11,
        owner_entity_id=11,
        proposer_subject_id=101,
        owner_subject_id=101,
        controller_kind=int(ControllerKind.BODY),
        contributor_subject_ids=(101,),
        contributor_controller_kinds=(int(ControllerKind.BODY),),
        contribution_weights=(1.0,),
        heuristic_control=False,
        autonomy_control=False,
    )
    values.update(overrides)
    return SourceIntentFixture(**values)


def _token(offset: float = 0.0) -> np.ndarray:
    return np.linspace(-TOKEN_CLIP, TOKEN_CLIP, TOKEN_WIDTH, dtype=np.float32) + np.float32(offset)


def _packet(event_id: int, source_subject_id: int = 101, offset: float = 0.0) -> PacketSnapshot:
    return PacketSnapshot(event_id, source_subject_id, 1000 + event_id, quantize_token(_token(offset)))


def _signal(event_id: int, receiver_subject_id: int = 202, tick: int = 9) -> DeliveredSignal:
    return DeliveredSignal(event_id, receiver_subject_id, tick, 0.75)


def test_source_facts_close_current_owner_and_checkpoint_seams() -> None:
    result = build_preflight()
    assert result["source_fact_passed"] == result["source_fact_total"] == 12
    assert result["shared_runtime_change"] is False


def test_exact_subjectvm_owned_signal_is_required_and_mixed_control_fails_closed() -> None:
    assert exact_subjectvm_signal_owner(_intent())
    assert not exact_subjectvm_signal_owner(_intent(action=int(Action.SHARE)))
    assert not exact_subjectvm_signal_owner(_intent(controller_kind=int(ControllerKind.SOCIAL)))
    assert not exact_subjectvm_signal_owner(_intent(heuristic_control=True))
    assert not exact_subjectvm_signal_owner(_intent(autonomy_control=True))
    assert not exact_subjectvm_signal_owner(_intent(contributor_subject_ids=(101, 303), contributor_controller_kinds=(0, 1), contribution_weights=(0.5, 0.5)))
    assert not exact_subjectvm_signal_owner(_intent(proposer_subject_id=303))


def test_sender_failure_never_cancels_ordinary_signal_and_disabled_path_is_zero_cost_state_draw() -> None:
    disabled = freeze_source_packet(
        packet_enabled=False, ordinary_signal_enqueued=True, intent=_intent(),
        thought_token_emitted=True, thought_token=_token(), signal_event_id=77,
        source_action_event_id=7077, sender_energy=10.0,
        send_base_energy=1.0, send_energy_per_byte=0.01,
    )
    assert disabled.ordinary_signal_remains and disabled.packet is None
    assert disabled.charged_energy == 0.0 and disabled.damage_draws == 0
    poor = freeze_source_packet(
        packet_enabled=True, ordinary_signal_enqueued=True, intent=_intent(),
        thought_token_emitted=True, thought_token=_token(), signal_event_id=77,
        source_action_event_id=7077, sender_energy=0.5,
        send_base_energy=1.0, send_energy_per_byte=0.01,
    )
    assert poor.ordinary_signal_remains and poor.packet is None and poor.charged_energy == 0.0
    mixed = freeze_source_packet(
        packet_enabled=True, ordinary_signal_enqueued=True,
        intent=_intent(contribution_weights=(0.5, 0.5), contributor_subject_ids=(101, 303), contributor_controller_kinds=(0, 1)),
        thought_token_emitted=True, thought_token=_token(), signal_event_id=77,
        source_action_event_id=7077, sender_energy=10.0,
        send_base_energy=1.0, send_energy_per_byte=0.01,
    )
    assert mixed.ordinary_signal_remains and mixed.packet is None


def test_codec_is_exact_shape_64_bytes_and_within_frozen_quantization_bound() -> None:
    token = _token()
    q = quantize_token(token)
    decoded = dequantize_token(q)
    assert q.shape == (24,) and q.dtype == np.int16
    assert PAYLOAD_BYTES == 48 and WIRE_BYTES == 64
    packet = PacketSnapshot(88, 101, 8088, q)
    assert len(packet.payload_bytes()) == 48 and len(packet.wire_image()) == 64
    assert np.max(np.abs(decoded.astype(np.float64) - token.astype(np.float64))) <= TOKEN_CLIP / 32767.0 + 1e-7


def test_packet_damage_is_stateless_event_byte_keyed_and_never_changes_identity() -> None:
    packet = _packet(91)
    first = damage_packet_payload(packet, enabled=True, run_seed=42, emit_tick=5, probability_per_payload_byte=0.4)
    second = damage_packet_payload(packet, enabled=True, run_seed=42, emit_tick=5, probability_per_payload_byte=0.4)
    different_content = PacketSnapshot(91, 101, 1091, quantize_token(_token(3.0)))
    third = damage_packet_payload(different_content, enabled=True, run_seed=42, emit_tick=5, probability_per_payload_byte=0.4)
    assert first.damaged_byte_indices == second.damaged_byte_indices == third.damaged_byte_indices
    assert np.array_equal(first.packet.payload_q, second.packet.payload_q)
    assert first.random_draws == PAYLOAD_BYTES
    assert first.packet.signal_event_id == packet.signal_event_id
    assert first.packet.source_subject_id == packet.source_subject_id
    assert first.packet.source_action_event_id == packet.source_action_event_id
    no_damage = damage_packet_payload(packet, enabled=False, run_seed=42, emit_tick=5, probability_per_payload_byte=1.0)
    assert no_damage.random_draws == 0 and no_damage.damaged_byte_indices == ()
    assert np.array_equal(no_damage.packet.payload_q, packet.payload_q)


def test_missing_physical_event_makes_packet_impossible_without_erasing_real_signal() -> None:
    result = admit_delivered_packets(
        (_packet(11), _packet(12)), (_signal(12), _signal(99)),
        attention_slots=4, receive_byte_budget=256, receiver_energy=10.0,
        receive_energy_per_byte=0.001,
    )
    assert result.ordinary_delivered_event_ids == (12, 99)
    assert [x.packet.signal_event_id for x in result.accepted] == [12]
    assert result.rejected_missing_signal == 1


def test_attention_byte_and_energy_admission_are_whole_packet_content_neutral_and_order_invariant() -> None:
    p10, p20, p30 = _packet(10, offset=0.0), _packet(20, offset=3.0), _packet(30, offset=-3.0)
    signals = (_signal(30), _signal(10), _signal(20))
    a = admit_delivered_packets((p30, p10, p20), signals, attention_slots=2, receive_byte_budget=128, receiver_energy=100.0, receive_energy_per_byte=0.01)
    b = admit_delivered_packets((p20, p30, p10), tuple(reversed(signals)), attention_slots=2, receive_byte_budget=128, receiver_energy=100.0, receive_energy_per_byte=0.01)
    assert [x.packet.signal_event_id for x in a.accepted] == [10, 20]
    assert [x.packet.signal_event_id for x in b.accepted] == [10, 20]
    one_byte_short = admit_delivered_packets((p10, p20), (_signal(10), _signal(20)), attention_slots=2, receive_byte_budget=127, receiver_energy=100.0, receive_energy_per_byte=0.01)
    assert [x.packet.signal_event_id for x in one_byte_short.accepted] == [10]
    energy_short = admit_delivered_packets((p10, p20), (_signal(10), _signal(20)), attention_slots=2, receive_byte_budget=128, receiver_energy=0.64, receive_energy_per_byte=0.01)
    assert [x.packet.signal_event_id for x in energy_short.accepted] == [10]
    assert energy_short.ordinary_delivered_event_ids == (10, 20)


def test_receiver_local_dedup_occurs_only_after_receipt_and_preserves_copy_provenance() -> None:
    store = LocalReceivedPayloadStore()
    # Merely having a packet creates no receiver catalog/content state.
    packet_a = _packet(55, source_subject_id=101)
    packet_b = PacketSnapshot(56, 303, 9056, packet_a.payload_q.copy())
    assert not store.payloads and not store.copies
    result = admit_delivered_packets((packet_a, packet_b), (_signal(55), _signal(56)), attention_slots=2, receive_byte_budget=128, receiver_energy=10.0, receive_energy_per_byte=0.0)
    copies = [store.commit(item) for item in result.accepted]
    assert len(store.payloads) == 1 and len(store.copies) == 2
    assert copies[0].local_content_id == copies[1].local_content_id
    assert copies[0].source_subject_id == 101 and copies[1].source_subject_id == 303
    assert copies[0].signal_event_id != copies[1].signal_event_id


def test_epistemic_ingress_is_reusable_n_by_25_not_attention_times_vocabulary() -> None:
    for attention in (1, 2, 8):
        packets = tuple(_packet(100 + i, offset=float(i)) for i in range(attention))
        accepted = tuple(AcceptedPacket(p, _signal(p.signal_event_id), 0.0) for p in packets)
        values = epistemic_ingress_sequence(accepted)
        assert values.shape == (attention, EPISTEMIC_INGRESS_WIDTH)
        assert EPISTEMIC_INGRESS_WIDTH == 25
        assert np.all(values[:, 0] == 1.0)


def test_pending_delay_checkpoint_clone_is_exact_and_source_remap_cannot_rewrite_frozen_provenance() -> None:
    packet = _packet(222, source_subject_id=404)
    state = PendingPacketState([PendingPacket(packet, receiver_subject_id=505, scheduled_receive_tick=17)])
    clone = state.clone()
    restored = PendingPacketState.restore(state.checkpoint())
    for candidate in (clone, restored):
        p = candidate.pending[0]
        assert p.packet.signal_event_id == 222
        assert p.packet.source_subject_id == 404
        assert p.packet.source_action_event_id == 1222
        assert p.receiver_subject_id == 505 and p.scheduled_receive_tick == 17
        assert np.array_equal(p.packet.payload_q, packet.payload_q)
    # Simulated current row reuse/source death data is intentionally absent
    # from the packet API, so no current source lookup can rewrite provenance.
    assert not hasattr(restored.pending[0].packet, "source_row")


def test_packet_schema_has_no_remote_catalog_or_sender_content_id() -> None:
    names = {field.name for field in dataclasses.fields(PacketSnapshot)}
    assert names == {"signal_event_id", "source_subject_id", "source_action_event_id", "payload_q"}
    assert "content_id" not in names and "sender_content_id" not in names


def test_orphan_packet_half_fails_closed_and_no_partial_receiver_state_is_created() -> None:
    store = LocalReceivedPayloadStore()
    result = admit_delivered_packets((_packet(333),), (), attention_slots=1, receive_byte_budget=64, receiver_energy=10.0, receive_energy_per_byte=0.0)
    assert result.accepted == () and result.rejected_missing_signal == 1
    assert not store.payloads and not store.copies
