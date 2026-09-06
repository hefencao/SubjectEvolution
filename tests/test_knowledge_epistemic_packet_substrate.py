from types import SimpleNamespace
from pathlib import Path

import numpy as np
import pytest

from se.knowledge.epistemic_packet import (
    EpistemicPacketSidecarBatch,
    PACKET_DAMAGE_PHASE,
    PAYLOAD_BYTES,
    TOKEN_CLIP,
    TOKEN_WIDTH,
    WIRE_BYTES,
    damage_packet_payload,
    dequantize_thought_token,
    quantize_thought_token,
)
from se.knowledge.epistemic_storage import ThoughtTokenPayloadStore
from se.random_api import Stream
from se.subject_vm.canonical_decision_ancestry import exact_body_owned_intent_mask
from se.subjects.control import ControllerKind


def _intent(**overrides):
    values = dict(
        intent_id=np.asarray([11], dtype=np.uint64),
        carrier_index=np.asarray([3], dtype=np.int32),
        carrier_id=np.asarray([101], dtype=np.uint64),
        action=np.asarray([6], dtype=np.int16),
        proposer_subject_id=np.asarray([501], dtype=np.uint64),
        controller_kind=np.asarray([int(ControllerKind.BODY)], dtype=np.uint8),
        contributor_subject_ids=np.asarray([[501, 0]], dtype=np.uint64),
        contributor_controller_kinds=np.asarray(
            [[int(ControllerKind.BODY), 0]], dtype=np.uint8
        ),
        contribution_weights=np.asarray([[1.0, 0.0]], dtype=np.float32),
        heuristic_control=np.asarray([False]),
        autonomy_control=np.asarray([False]),
    )
    values.update(overrides)
    return SimpleNamespace(**values)


def test_exact_body_owner_helper_is_single_authority_and_fails_closed() -> None:
    assert exact_body_owned_intent_mask(
        _intent(), body_controller_kind=int(ControllerKind.BODY)
    ).tolist() == [True]
    assert not exact_body_owned_intent_mask(
        _intent(contribution_weights=np.asarray([[0.5, 0.5]], dtype=np.float32)),
        body_controller_kind=int(ControllerKind.BODY),
    )[0]
    assert not exact_body_owned_intent_mask(
        _intent(heuristic_control=np.asarray([True])),
        body_controller_kind=int(ControllerKind.BODY),
    )[0]
    assert not exact_body_owned_intent_mask(
        _intent(proposer_subject_id=None),
        body_controller_kind=int(ControllerKind.BODY),
    )[0]


def test_packet_codec_is_64_bytes_and_within_quantization_bound() -> None:
    token = np.linspace(-TOKEN_CLIP, TOKEN_CLIP, TOKEN_WIDTH, dtype=np.float32)
    payload = quantize_thought_token(token)
    decoded = dequantize_thought_token(payload)
    assert PAYLOAD_BYTES == 48
    assert WIRE_BYTES == 64
    assert payload.dtype == np.int16 and payload.shape == (24,)
    assert np.max(np.abs(decoded.astype(np.float64) - token.astype(np.float64))) <= (
        TOKEN_CLIP / 32767.0 + 1e-7
    )


def test_packet_sidecar_absence_has_zero_payload_and_subsets_exactly() -> None:
    batch = EpistemicPacketSidecarBatch(
        present=np.asarray([True, False]),
        source_subject_ids=np.asarray([10, 0], dtype=np.uint64),
        source_action_event_ids=np.asarray([20, 0], dtype=np.uint64),
        payload_q=np.vstack(
            [np.arange(TOKEN_WIDTH, dtype=np.int16), np.zeros(TOKEN_WIDTH, dtype=np.int16)]
        ),
    ).normalized(2)
    selected = batch.subset(np.asarray([True, False]))
    assert selected.size == 1
    assert selected.source_subject_ids.tolist() == [10]
    assert np.array_equal(selected.payload_q[0], np.arange(TOKEN_WIDTH, dtype=np.int16))


def test_damage_is_event_byte_keyed_not_content_keyed() -> None:
    first = np.arange(TOKEN_WIDTH, dtype=np.int16)
    second = (first * -7 + 13).astype(np.int16)
    damaged_a, index_a = damage_packet_payload(
        first,
        signal_event_id=77,
        run_seed=42,
        emit_tick=5,
        probability_per_payload_byte=0.4,
    )
    damaged_b, index_b = damage_packet_payload(
        second,
        signal_event_id=77,
        run_seed=42,
        emit_tick=5,
        probability_per_payload_byte=0.4,
    )
    assert PACKET_DAMAGE_PHASE == 194
    assert int(Stream.KNOWLEDGE_DAMAGE) == 93
    assert index_a.tolist() == index_b.tolist()
    assert damaged_a.shape == damaged_b.shape == (TOKEN_WIDTH,)
    unchanged, no_damage = damage_packet_payload(
        first,
        signal_event_id=77,
        run_seed=42,
        emit_tick=5,
        probability_per_payload_byte=0.0,
    )
    assert not no_damage.size and np.array_equal(unchanged, first)


def test_payload_store_dedups_only_within_receiver_and_records_copy_provenance() -> None:
    store = ThoughtTokenPayloadStore()
    payload = np.arange(TOKEN_WIDTH, dtype=np.int16)
    a = store.intern(holder_subject_id=101, payload_q=payload)
    b = store.intern(holder_subject_id=101, payload_q=payload.copy())
    c = store.intern(holder_subject_id=202, payload_q=payload.copy())
    assert a == b and c != a
    record = store.record_copy(
        copy_id=9,
        local_content_id=a,
        holder_subject_id=101,
        source_subject_id=303,
        source_action_event_id=404,
        physical_signal_event_id=505,
        receive_tick=6,
        transport_confidence=0.75,
    )
    assert record.copy_id == 9 and record.local_content_id == a
    assert record.source_action_event_id == 404
    store.reconcile_active_copy_ids(np.asarray([], dtype=np.uint64))
    assert store.copy_count == 0
    assert store.content_count == 0


def test_information_queue_binds_packet_to_same_event_and_delay() -> None:
    from dataclasses import replace
    from pathlib import Path
    from se.cfg import load_config
    from se.information import InformationSystem

    source = (
        Path(__file__).resolve().parents[1]
        / "studies/d1s_replicated_material_circuits_v1/frozen/probe/source_config.json"
    )
    base = load_config(source)
    cfg = replace(
        base,
        information=replace(
            base.information,
            channel_loss=0.0,
            receiver_noise=0.0,
            source_noise=0.0,
            max_signal_delay=0,
            direct_message_capacity=4,
        ),
    )
    info = InformationSystem(cfg)
    packet = EpistemicPacketSidecarBatch(
        present=np.asarray([True]),
        source_subject_ids=np.asarray([501], dtype=np.uint64),
        source_action_event_ids=np.asarray([7001], dtype=np.uint64),
        payload_q=np.arange(TOKEN_WIDTH, dtype=np.int16)[None, :],
    )
    emitted = info.emit_direct(
        np.asarray([101], dtype=np.uint64),
        np.asarray([202], dtype=np.uint64),
        np.asarray([[1.0, 1.0, 1.0]], dtype=np.float32),
        np.asarray([1.0], dtype=np.float32),
        run_seed=19,
        tick=5,
        epistemic_packets=packet,
    )
    assert emitted == 1
    assert len(info.pending_messages) == 1
    pending = info.pending_messages[0]
    assert pending.epistemic_packets is not None
    events = info._receive_direct_events(
        np.asarray([0, 1], dtype=np.int32),
        np.asarray([101, 202], dtype=np.uint64),
        np.asarray([2.0, 2.0], dtype=np.float32),
        run_seed=19,
        tick=6,
    )
    assert events.size == 1 and events.epistemic_packets is not None
    assert events.epistemic_packets.present.tolist() == [True]
    assert events.epistemic_packets.source_subject_ids.tolist() == [501]
    assert events.epistemic_packets.source_action_event_ids.tolist() == [7001]
    assert np.array_equal(events.epistemic_packets.payload_q[0], packet.payload_q[0])
    assert int(events.event_ids[0]) == int(pending.event_ids[0])


def _epistemic_cfg_for_unit(tmp_path):
    from dataclasses import replace
    from pathlib import Path
    from se.cfg import (
        EPISTEMIC_PACKET_SCHEMA,
        KNOWLEDGE_EPISTEMIC_SCHEMA,
        EpistemicPacketConfig,
        load_config,
    )
    source = (
        Path(__file__).resolve().parents[1]
        / "studies/d1s_replicated_material_circuits_v1/frozen/probe/source_config.json"
    )
    base = load_config(source)
    return replace(
        base,
        knowledge=replace(
            base.knowledge,
            enabled=True,
            schema=KNOWLEDGE_EPISTEMIC_SCHEMA,
            initial_content_count=0,
            initial_holders_fraction=0.0,
            holder_capacity_bytes=max(256, int(base.differentiation.knowledge_max_bytes)),
            attention_slots_per_tick=4,
            transfer_probability=0.0,
            learning_enabled=False,
            policy_influence_enabled=False,
            latent_policy_enabled=False,
            routing_cost_enabled=False,
            working_memory_enabled=False,
            sparse_selection_enabled=False,
            sparse_selection_capacity_schema="fixed-config-topk-v1",
            candidate_tracking_enabled=False,
            epistemic_packet=EpistemicPacketConfig(
                schema=EPISTEMIC_PACKET_SCHEMA,
                enabled=True,
                receive_energy_per_byte=0.01,
                receive_byte_budget_per_tick=128,
                damage_probability_per_payload_byte=0.0,
            ),
        ),
        policy=replace(base.policy, schema="inherited-linear-policy-v1"),
        differentiation=replace(
            base.differentiation,
            working_memory_min_dimensions=0,
            working_memory_max_dimensions=0,
            maintenance_energy_per_working_memory_dimension=0.0,
            development_energy_per_working_memory_dimension=0.0,
        ),
    )


def test_receiver_commits_after_physical_receipt_and_rejects_storage_without_eviction(tmp_path) -> None:
    from se.information import ReceivedSignalEventBatch, SIGNAL_RECEIVER_EVENT_SCHEMA
    from se.knowledge.system import KnowledgeSystem

    cfg = _epistemic_cfg_for_unit(tmp_path)
    knowledge = KnowledgeSystem(
        cfg,
        tmp_path,
        initial_entity_ids=np.asarray([101, 202], dtype=np.uint64),
        initial_subject_ids=np.asarray([501, 502], dtype=np.uint64),
        initial_knowledge_capacities=np.asarray([256, 256], dtype=np.int32),
    )
    sidecar = EpistemicPacketSidecarBatch(
        present=np.asarray([True, True]),
        source_subject_ids=np.asarray([501, 503], dtype=np.uint64),
        source_action_event_ids=np.asarray([7001, 7002], dtype=np.uint64),
        payload_q=np.vstack([
            np.arange(TOKEN_WIDTH, dtype=np.int16),
            np.arange(TOKEN_WIDTH, dtype=np.int16) + 10,
        ]),
    )
    events = ReceivedSignalEventBatch(
        schema=SIGNAL_RECEIVER_EVENT_SCHEMA,
        row_count=2,
        capacity=4,
        event_ids=np.asarray([20, 10], dtype=np.uint64),
        receiver_rows=np.asarray([1, 1], dtype=np.int32),
        receiver_ids=np.asarray([202, 202], dtype=np.uint64),
        slots=np.asarray([0, 1], dtype=np.int32),
        source_ids=np.asarray([303, 101], dtype=np.uint64),
        emit_ticks=np.asarray([5, 5], dtype=np.int64),
        scheduled_receive_ticks=np.asarray([6, 6], dtype=np.int64),
        receive_tick=6,
        carrier_values=np.ones((2, 3), dtype=np.float32),
        ages=np.ones(2, dtype=np.uint32),
        transport_confidences=np.ones(2, dtype=np.float32),
        reception_confidences=np.asarray([0.6, 0.9], dtype=np.float32),
        receiver_quality=np.ones(2, dtype=np.float32),
        epistemic_packets=sidecar,
    )
    energy = np.asarray([10.0, 10.0], dtype=np.float32)
    stats = knowledge.receive_epistemic_packets(
        events,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=np.asarray([101, 202], dtype=np.uint64),
        alive=np.asarray([True, True]),
        primary_subject_ids=np.asarray([501, 502], dtype=np.uint64),
        energy=energy,
        attention_capacities=np.asarray([4, 4], dtype=np.int32),
        knowledge_capacities=np.asarray([256, 128], dtype=np.int32),
        run_seed=19,
        tick=6,
    )
    assert stats.transfer_delivered == 2
    assert stats.transfer_committed == 2
    assert knowledge.arena.active_count == 2
    assert knowledge.arena.active_bytes == 128
    assert np.isclose(energy[1], 10.0 - 1.28)
    # Immediate ingress is first by stable physical event identity, not payload/source.
    assert knowledge.epistemic_ingress.signal_event_ids.tolist() == [10]
    assert knowledge.epistemic_ingress.source_action_event_ids.tolist() == [7002]
    # No room for another full copy: reject without evicting either prior copy.
    before_ids = knowledge.arena.copy_id[: knowledge.arena.size].copy()
    one = ReceivedSignalEventBatch(
        schema=SIGNAL_RECEIVER_EVENT_SCHEMA,
        row_count=2,
        capacity=4,
        event_ids=np.asarray([30], dtype=np.uint64),
        receiver_rows=np.asarray([1], dtype=np.int32),
        receiver_ids=np.asarray([202], dtype=np.uint64),
        slots=np.asarray([0], dtype=np.int32),
        source_ids=np.asarray([404], dtype=np.uint64),
        emit_ticks=np.asarray([6], dtype=np.int64),
        scheduled_receive_ticks=np.asarray([7], dtype=np.int64),
        receive_tick=7,
        carrier_values=np.ones((1, 3), dtype=np.float32),
        ages=np.ones(1, dtype=np.uint32),
        transport_confidences=np.ones(1, dtype=np.float32),
        reception_confidences=np.ones(1, dtype=np.float32),
        receiver_quality=np.ones(1, dtype=np.float32),
        epistemic_packets=EpistemicPacketSidecarBatch(
            present=np.asarray([True]),
            source_subject_ids=np.asarray([504], dtype=np.uint64),
            source_action_event_ids=np.asarray([8001], dtype=np.uint64),
            payload_q=np.zeros((1, TOKEN_WIDTH), dtype=np.int16),
        ),
    )
    rejected = knowledge.receive_epistemic_packets(
        one,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=np.asarray([101, 202], dtype=np.uint64),
        alive=np.asarray([True, True]),
        primary_subject_ids=np.asarray([501, 502], dtype=np.uint64),
        energy=energy,
        attention_capacities=np.asarray([4, 4], dtype=np.int32),
        knowledge_capacities=np.asarray([256, 128], dtype=np.int32),
        run_seed=19,
        tick=7,
    )
    assert rejected.transfer_capacity_rejected == 1
    assert knowledge.arena.active_count == 2
    assert np.array_equal(knowledge.arena.copy_id[: knowledge.arena.size], before_ids)
    alive = np.asarray([True, True], dtype=bool)
    subjects = np.asarray([501, 502], dtype=np.uint64)
    knowledge.validate(alive, subjects)
    store = knowledge.epistemic_payload_store
    assert store is not None
    corrupted_content = next(iter(store.payload_q))
    payload = store.payload_q.pop(corrupted_content)
    with pytest.raises(AssertionError, match="references missing payload"):
        knowledge.validate(alive, subjects)
    store.payload_q[corrupted_content] = payload
    knowledge.validate(alive, subjects)


def test_epistemic_snapshot_is_conditional_and_legacy_checkpoint_shape_stays_unchanged(tmp_path) -> None:
    from se.knowledge.system import KnowledgeSystem
    from dataclasses import replace
    from pathlib import Path
    from se.cfg import load_config

    source = (
        Path(__file__).resolve().parents[1]
        / "studies/d1s_replicated_material_circuits_v1/frozen/probe/source_config.json"
    )
    legacy_cfg = load_config(source)
    legacy = KnowledgeSystem(
        legacy_cfg,
        tmp_path / "legacy",
        initial_entity_ids=np.asarray([1], dtype=np.uint64),
        initial_subject_ids=np.asarray([1], dtype=np.uint64),
        initial_knowledge_capacities=np.asarray([0], dtype=np.int32),
    )
    legacy_state = legacy.snapshot_state()
    assert "epistemic" not in legacy_state

    cfg = _epistemic_cfg_for_unit(tmp_path)
    epistemic = KnowledgeSystem(
        cfg,
        tmp_path / "epistemic",
        initial_entity_ids=np.asarray([1], dtype=np.uint64),
        initial_subject_ids=np.asarray([1], dtype=np.uint64),
        initial_knowledge_capacities=np.asarray([256], dtype=np.int32),
    )
    state = epistemic.snapshot_state()
    assert "epistemic" in state
    # Historical/missing new field restores as an empty local store, not a guessed copy.
    state.pop("epistemic")
    epistemic.restore_state(state)
    assert epistemic.epistemic_payload_store.content_count == 0
    assert epistemic.epistemic_ingress.rows.size == 0


def test_epistemic_config_cross_gate_requires_exclusive_schema_and_24d_trace(tmp_path) -> None:
    from dataclasses import replace
    from se.cfg import validate_config
    from se.subject_vm.config import (
        SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
        SubjectVMEpistemicIngressConfig,
    )
    from se.subject_vm.profiles import unified_subject_vm_capability_config

    base = _epistemic_cfg_for_unit(tmp_path)
    vm = unified_subject_vm_capability_config()
    vm = replace(
        vm,
        activation=replace(
            vm.activation,
            epistemic_ingress=SubjectVMEpistemicIngressConfig(
                schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
                enabled=True,
            ),
        ),
    )
    valid = replace(base, subject_vm=vm)
    validate_config(valid)
    with np.testing.assert_raises_regex(ValueError, "requires SubjectVM epistemic ingress"):
        validate_config(replace(valid, subject_vm=unified_subject_vm_capability_config()))
    with np.testing.assert_raises_regex(ValueError, "24D clip-8"):
        validate_config(replace(valid, subject_vm=replace(vm, trace=replace(vm.trace, token_width=23))))
    legacy = replace(valid, knowledge=replace(valid.knowledge, schema="dynamic-knowledge-k1-v1", epistemic_packet=type(valid.knowledge.epistemic_packet)()))
    with np.testing.assert_raises_regex(ValueError, "SubjectVM epistemic ingress requires"):
        validate_config(legacy)


def test_sender_packet_freeze_requires_exact_signal_owner_and_affordability(tmp_path) -> None:
    from types import SimpleNamespace
    from se.policy import Action
    from se.runtime.signalling import _freeze_epistemic_signal_packets

    cfg = _epistemic_cfg_for_unit(tmp_path)
    cfg = __import__('dataclasses').replace(
        cfg,
        knowledge=__import__('dataclasses').replace(
            cfg.knowledge,
            epistemic_packet=__import__('dataclasses').replace(
                cfg.knowledge.epistemic_packet,
                send_base_energy_cost=1.0,
                send_energy_per_byte=0.01,
            ),
        ),
    )
    token = np.linspace(-8.0, 8.0, TOKEN_WIDTH, dtype=np.float32)
    storage = SimpleNamespace(
        owner_entity_id=np.asarray([101], dtype=np.uint64),
        owner_subject_id=np.asarray([501], dtype=np.uint64),
    )
    runtime = SimpleNamespace(
        storage=storage,
        pending_thought_token_values=lambda rows: (
            np.asarray([True]), token[None, :].copy()
        ),
    )
    entities = SimpleNamespace(
        energy=np.asarray([10.0], dtype=np.float32),
        entity_id=np.asarray([101], dtype=np.uint64),
    )
    knowledge = SimpleNamespace(last_epistemic_sender_energy=0.0)
    sim = SimpleNamespace(cfg=cfg, subject_vm=runtime, entities=entities, knowledge=knowledge)
    intent = _intent(action=np.asarray([int(Action.SIGNAL)], dtype=np.int16))
    signal_energy = np.asarray([2.0], dtype=np.float64)
    packet = _freeze_epistemic_signal_packets(
        sim,
        actors=np.asarray([0], dtype=np.int32),
        valid_target=np.asarray([True]),
        intents=intent,
        intent_positions=np.asarray([0], dtype=np.int32),
        signal_energy=signal_energy,
    )
    expected_cost = 1.0 + 0.01 * WIRE_BYTES
    assert packet is not None and packet.present.tolist() == [True]
    assert packet.source_subject_ids.tolist() == [501]
    assert packet.source_action_event_ids.tolist() == [11]
    assert np.isclose(float(entities.energy[0]), 10.0 - expected_cost)
    assert np.isclose(signal_energy[0], 2.0 + expected_cost)
    assert np.isclose(knowledge.last_epistemic_sender_energy, expected_cost)

    # Mixed ownership does not consume packet energy or erase ordinary SIGNAL.
    entities.energy[:] = 10.0
    signal_energy[:] = 2.0
    mixed = _intent(
        action=np.asarray([int(Action.SIGNAL)], dtype=np.int16),
        contributor_subject_ids=np.asarray([[501, 777]], dtype=np.uint64),
        contributor_controller_kinds=np.asarray(
            [[int(ControllerKind.BODY), int(ControllerKind.SOCIAL)]], dtype=np.uint8
        ),
        contribution_weights=np.asarray([[0.5, 0.5]], dtype=np.float32),
    )
    packet = _freeze_epistemic_signal_packets(
        sim, actors=np.asarray([0], dtype=np.int32), valid_target=np.asarray([True]),
        intents=mixed, intent_positions=np.asarray([0], dtype=np.int32),
        signal_energy=signal_energy,
    )
    assert packet is not None and packet.present.tolist() == [False]
    assert float(entities.energy[0]) == 10.0 and signal_energy[0] == 2.0
    assert knowledge.last_epistemic_sender_energy == 0.0

    # Packet shortage is packet-only failure after ordinary signal costs.
    entities.energy[:] = 0.5
    signal_energy[:] = 2.0
    packet = _freeze_epistemic_signal_packets(
        sim, actors=np.asarray([0], dtype=np.int32), valid_target=np.asarray([True]),
        intents=intent, intent_positions=np.asarray([0], dtype=np.int32),
        signal_energy=signal_energy,
    )
    assert packet is not None and packet.present.tolist() == [False]
    assert float(entities.energy[0]) == 0.5 and signal_energy[0] == 2.0
    assert knowledge.last_epistemic_sender_energy == 0.0

    # Generic owner helper alone is not enough: non-SIGNAL actions fail closed here.
    entities.energy[:] = 10.0
    wrong_action = _intent(action=np.asarray([int(Action.SHARE)], dtype=np.int16))
    packet = _freeze_epistemic_signal_packets(
        sim, actors=np.asarray([0], dtype=np.int32), valid_target=np.asarray([True]),
        intents=wrong_action, intent_positions=np.asarray([0], dtype=np.int32),
        signal_energy=np.asarray([2.0], dtype=np.float64),
    )
    assert packet is not None and packet.present.tolist() == [False]


def test_expressed_subject_vm_reads_epistemic_suffix_without_mutating_objective_builder(monkeypatch) -> None:
    from dataclasses import replace
    from types import SimpleNamespace
    import se.runtime.subject_vm_activation as adapter
    from se.experiments import subject_vm_prediction_query_emission as qe0
    from se.knowledge.epistemic_packet import EpistemicIngressBatch
    from se.subject_vm import (
        SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
        SubjectVMEpistemicIngressConfig,
        validate_subject_vm_config,
    )

    p = qe0.Parameters()
    runtime = qe0._runtime(p)
    runtime.cfg = replace(
        runtime.cfg,
        activation=replace(
            runtime.cfg.activation,
            epistemic_ingress=SubjectVMEpistemicIngressConfig(
                schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
                enabled=True,
            ),
        ),
    )
    validate_subject_vm_config(runtime.cfg)
    assert runtime.storage is not None
    runtime.storage.cfg = runtime.cfg
    rows = np.arange(p.subjects, dtype=np.int32)
    entity_ids = runtime.storage.owner_entity_id.copy()
    subject_ids = runtime.storage.owner_subject_id.copy()
    payload = quantize_thought_token(
        np.linspace(-8.0, 8.0, TOKEN_WIDTH, dtype=np.float32)
    )
    ingress = EpistemicIngressBatch(
        tick=p.activation_tick,
        rows=np.asarray([0], dtype=np.int32),
        signal_event_ids=np.asarray([9001], dtype=np.uint64),
        local_content_ids=np.asarray([1], dtype=np.uint64),
        source_subject_ids=np.asarray([777], dtype=np.uint64),
        source_action_event_ids=np.asarray([8001], dtype=np.uint64),
        payload_q=payload[None, :],
    ).normalized()
    simulation = SimpleNamespace(
        subject_vm=runtime,
        tick=p.activation_tick,
        execution_backend="cpu",
        requested_backend="cpu",
        cfg=SimpleNamespace(
            entities=SimpleNamespace(max_energy=10.0),
            environment=SimpleNamespace(resource_capacity=np.ones(4, dtype=np.float32) * 10.0),
        ),
        entities=SimpleNamespace(
            alive=np.ones(p.subjects, dtype=bool),
            entity_id=entity_ids,
            primary_subject_id=subject_ids,
            integrity=np.ones(p.subjects, dtype=np.float32),
            fertility=np.ones(p.subjects, dtype=np.float32),
            memory=np.zeros((p.subjects, 4), dtype=np.float32),
        ),
        knowledge=SimpleNamespace(observation=None, epistemic_ingress=ingress),
        _stage_subject_vm_activation_contribution_trace=lambda _value: None,
        _subject_vm_activation_contribution_rows=lambda active: np.asarray(active, dtype=np.int32),
    )
    information = SimpleNamespace(
        signals=np.zeros((p.subjects, 3), dtype=np.float32),
        subject_vm_signals=None,
        uncertainty=np.zeros((p.subjects, 3), dtype=np.float32),
    )
    captured = []
    original_activate = runtime.activate

    def capture_activate(**kwargs):
        captured.append(np.asarray(kwargs["input_values"], dtype=np.float32).copy())
        return original_activate(**kwargs)

    monkeypatch.setattr(runtime, "activate", capture_activate)
    result = adapter.subject_vm_action_potentials(
        simulation,
        rows,
        np.ones(p.subjects, dtype=np.float32) * 5.0,
        np.zeros((p.subjects, 4), dtype=np.float32),
        information,
    )
    assert result is not None and captured
    first = captured[0]
    assert first.shape == (p.subjects, 16 + 25)
    expected = dequantize_thought_token(payload)
    assert first[0, 16] == 1.0
    assert np.allclose(first[0, 17:], expected)
    assert np.count_nonzero(first[1:, 16:]) == 0
    runtime.discard_pending_activation_metadata()


def test_current_unified_profile_composes_86d_fact_with_25d_epistemic_suffix() -> None:
    from dataclasses import replace
    from se.subject_vm import (
        SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
        SubjectVMEpistemicIngressConfig,
        subject_vm_input_port_names,
        subject_vm_input_port_width,
        validate_subject_vm_config,
    )
    from se.subject_vm.profiles import unified_subject_vm_capability_config

    base = unified_subject_vm_capability_config()
    assert subject_vm_input_port_width(base.activation) == 86
    active = replace(
        base,
        activation=replace(
            base.activation,
            epistemic_ingress=SubjectVMEpistemicIngressConfig(
                schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
                enabled=True,
            ),
        ),
    )
    validate_subject_vm_config(active)
    names = subject_vm_input_port_names(active.activation)
    assert subject_vm_input_port_width(active.activation) == len(names) == 111
    assert names[86] == "epistemic-packet-present"
    assert names[-1] == "epistemic-thought-token-23"


def test_delayed_packet_sidecar_deepcopy_preserves_physical_join_identity(tmp_path) -> None:
    import copy
    from dataclasses import replace
    from pathlib import Path
    from se.cfg import load_config
    from se.information import InformationSystem

    source = (
        Path(__file__).resolve().parents[1]
        / "studies/d1s_replicated_material_circuits_v1/frozen/probe/source_config.json"
    )
    base = load_config(source)
    cfg = replace(
        base,
        information=replace(
            base.information,
            channel_loss=0.0,
            receiver_noise=0.0,
            source_noise=0.0,
            max_signal_delay=2,
            direct_message_capacity=4,
        ),
    )
    info = InformationSystem(cfg)
    packet = EpistemicPacketSidecarBatch(
        present=np.asarray([True]),
        source_subject_ids=np.asarray([501], dtype=np.uint64),
        source_action_event_ids=np.asarray([7001], dtype=np.uint64),
        payload_q=np.arange(TOKEN_WIDTH, dtype=np.int16)[None, :],
    )
    assert info.emit_direct(
        np.asarray([101], dtype=np.uint64), np.asarray([202], dtype=np.uint64),
        np.ones((1, 3), dtype=np.float32), np.ones(1, dtype=np.float32),
        run_seed=19, tick=5, epistemic_packets=packet,
    ) == 1
    cloned = copy.deepcopy(info)
    assert len(cloned.pending_messages) == len(info.pending_messages) == 1
    original = info.pending_messages[0]
    copied = cloned.pending_messages[0]
    assert np.array_equal(copied.event_ids, original.event_ids)
    assert copied.receive_tick == original.receive_tick
    assert copied.epistemic_packets is not None
    assert copied.epistemic_packets.source_subject_ids.tolist() == [501]
    assert copied.epistemic_packets.source_action_event_ids.tolist() == [7001]
    assert np.array_equal(copied.epistemic_packets.payload_q, packet.payload_q)


def _epistemic_sim_cfg_for_unit(tmp_path):
    from dataclasses import replace
    from se.cfg import validate_config
    from se.subject_vm.config import (
        SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
        SubjectVMEpistemicIngressConfig,
    )
    from se.subject_vm.profiles import unified_subject_vm_capability_config

    base = _epistemic_cfg_for_unit(tmp_path)
    vm = unified_subject_vm_capability_config()
    vm = replace(
        vm,
        activation=replace(
            vm.activation,
            epistemic_ingress=SubjectVMEpistemicIngressConfig(
                schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
                enabled=True,
            ),
        ),
    )
    cfg = replace(
        base,
        subject_vm=vm,
        information=replace(
            base.information,
            channel_loss=0.0,
            receiver_noise=0.0,
            source_noise=0.0,
            max_signal_delay=0,
            direct_message_capacity=max(4, int(base.information.direct_message_capacity)),
        ),
    )
    validate_config(cfg)
    return cfg


def test_cpu_gpu_epistemic_packet_receive_parity(tmp_path) -> None:
    import pytest
    from se.backend import BackendUnavailableError
    from se.runtime.sim import Simulation

    cfg = _epistemic_sim_cfg_for_unit(tmp_path)
    simulations = []
    cpu = Simulation(cfg, tmp_path / "cpu", backend="cpu")
    simulations.append(cpu)
    try:
        gpu = Simulation(cfg, tmp_path / "gpu", backend="gpu")
    except BackendUnavailableError:
        pytest.skip("CUDA/CuPy unavailable for epistemic packet parity")
    simulations.append(gpu)

    snapshots = []
    for sim in simulations:
        sender, receiver = 0, 1
        # Make physical direct detection deterministic without changing packet content.
        sim.entities.genotype[[sender, receiver], 0] = 1.0
        for name in ("oxygenation", "tissue_condition", "structure_condition"):
            if hasattr(sim.entities, name):
                getattr(sim.entities, name)[[sender, receiver]] = 1.0
        if hasattr(sim.entities, "physiology_sensor_multiplier"):
            sim.entities.physiology_sensor_multiplier[[sender, receiver]] = 2.0
        sim.entities.knowledge_capacity_bytes[receiver] = 256
        sim.entities.knowledge_attention_capacity[receiver] = 4
        if sim.gpu_runtime is not None:
            sim.gpu_runtime.sync_entity_from_host(
                sim.entities, sim.social, sim.entity_device_version
            )
        source_subject = int(sim.entities.primary_subject_id[sender])
        payload = quantize_thought_token(
            np.linspace(-4.0, 4.0, TOKEN_WIDTH, dtype=np.float32)
        )
        packet = EpistemicPacketSidecarBatch(
            present=np.asarray([True]),
            source_subject_ids=np.asarray([source_subject], dtype=np.uint64),
            source_action_event_ids=np.asarray([777001], dtype=np.uint64),
            payload_q=payload[None, :],
        )
        assert sim.information.emit_direct(
            np.asarray([sim.entities.entity_id[sender]], dtype=np.uint64),
            np.asarray([sim.entities.entity_id[receiver]], dtype=np.uint64),
            np.full((1, 3), 100.0, dtype=np.float32),
            np.ones(1, dtype=np.float32),
            run_seed=cfg.run.seed,
            tick=sim.tick,
            epistemic_packets=packet,
        ) == 1
        step_stats = sim.step()
        reception = sim.knowledge.last_epistemic_reception_stats
        assert reception.transfer_committed == 1
        assert step_stats.knowledge.transfer_committed >= 1
        assert sim.knowledge.epistemic_ingress is not None
        assert sim.knowledge.epistemic_ingress.rows.tolist() == [receiver]
        store = sim.knowledge.epistemic_payload_store
        assert store is not None and store.copy_count == 1
        provenance = next(iter(store.copy_provenance.values()))
        snapshots.append(
            (
                int(sim.knowledge.epistemic_ingress.signal_event_ids[0]),
                int(provenance.source_subject_id),
                int(provenance.source_action_event_id),
                int(provenance.physical_signal_event_id),
                int(provenance.receive_tick),
                store.payload(provenance.local_content_id),
                float(sim.entities.energy[receiver]),
            )
        )

    cpu_snapshot, gpu_snapshot = snapshots
    assert cpu_snapshot[:5] == gpu_snapshot[:5]
    assert np.array_equal(cpu_snapshot[5], gpu_snapshot[5])
    assert np.isclose(cpu_snapshot[6], gpu_snapshot[6], atol=1e-5, rtol=0.0)


def test_default_off_epistemic_extensions_preserve_frozen_config_identity(tmp_path) -> None:
    from dataclasses import asdict, replace
    from se.cfg import EPISTEMIC_PACKET_SCHEMA, EpistemicPacketConfig, load_config
    from se.checkpointing import config_sha256
    from se.config_identity import strip_inactive_extensions
    from se.subject_vm.config import (
        SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA,
        SubjectVMEpistemicIngressConfig,
    )
    from se.subject_vm.profiles import unified_subject_vm_capability_config

    legacy = load_config(Path(__file__).resolve().parents[1] / "configs" / "mvp_small.json")
    assert config_sha256(legacy) == (
        "48b69bdc4969cda87359ca1f49d4127ddf5467c4b3b7a66047bb72c1984e922b"
    )
    stripped = strip_inactive_extensions(asdict(legacy))
    assert "epistemic_packet" not in stripped["knowledge"]

    vm = unified_subject_vm_capability_config()
    vm_payload = strip_inactive_extensions({"subject_vm": asdict(vm)})["subject_vm"]
    assert "epistemic_ingress" not in vm_payload["activation"]

    enabled_packet = replace(
        legacy,
        knowledge=replace(
            legacy.knowledge,
            epistemic_packet=EpistemicPacketConfig(
                schema=EPISTEMIC_PACKET_SCHEMA,
                enabled=True,
                receive_byte_budget_per_tick=64,
            ),
        ),
    )
    packet_payload = strip_inactive_extensions(asdict(enabled_packet))
    assert packet_payload["knowledge"]["epistemic_packet"]["enabled"] is True

    enabled_vm = replace(
        vm,
        activation=replace(
            vm.activation,
            epistemic_ingress=SubjectVMEpistemicIngressConfig(
                schema=SUBJECT_VM_EPISTEMIC_INGRESS_SCHEMA, enabled=True
            ),
        ),
    )
    enabled_vm_payload = strip_inactive_extensions(
        {"subject_vm": asdict(enabled_vm)}
    )["subject_vm"]
    assert enabled_vm_payload["activation"]["epistemic_ingress"]["enabled"] is True


def test_catalog_empty_epistemic_transfer_has_no_legacy_root_presence(tmp_path) -> None:
    from se.knowledge.system import KnowledgeSystem
    from se.knowledge.types import ACQUISITION_TRANSFER

    cfg = _epistemic_cfg_for_unit(tmp_path)
    knowledge = KnowledgeSystem(
        cfg,
        tmp_path / "epistemic-root-diagnostic",
        initial_entity_ids=np.asarray([101, 202], dtype=np.uint64),
        initial_subject_ids=np.asarray([501, 502], dtype=np.uint64),
        initial_knowledge_capacities=np.asarray([256, 256], dtype=np.int32),
    )
    store = knowledge.epistemic_payload_store
    assert store is not None
    local_content_id = store.intern(
        holder_subject_id=502,
        payload_q=quantize_thought_token(np.arange(TOKEN_WIDTH, dtype=np.float32)),
    )
    copy_id = knowledge.arena.append(
        holder_subject_id=502,
        content_id=local_content_id,
        source_subject_id=501,
        confidence=0.0,
        sample_count=0,
        created_tick=1,
        last_verified_tick=0,
        encoded_bytes=WIRE_BYTES,
        acquisition_kind=ACQUISITION_TRANSFER,
    )
    store.record_copy(
        copy_id=copy_id,
        local_content_id=local_content_id,
        holder_subject_id=502,
        source_subject_id=501,
        source_action_event_id=77,
        physical_signal_event_id=88,
        receive_tick=1,
        transport_confidence=1.0,
    )
    assert knowledge.catalog.size == 0
    entities, roots = knowledge.active_transferred_root_presence(
        alive=np.asarray([True, True]),
        primary_subject_ids=np.asarray([501, 502], dtype=np.uint64),
    )
    assert entities.dtype == np.int32 and entities.size == 0
    assert roots.dtype == np.uint64 and roots.size == 0


def test_catalog_backed_transfer_root_presence_remains_exact(tmp_path) -> None:
    from dataclasses import replace
    from se.cfg import load_config
    from se.knowledge.system import KnowledgeSystem
    from se.knowledge.types import ACQUISITION_TRANSFER, OUTCOME_WIDTH

    base = load_config(Path(__file__).resolve().parents[1] / "configs" / "mvp_small.json")
    cfg = replace(
        base,
        knowledge=replace(
            base.knowledge,
            enabled=True,
            initial_content_count=0,
            initial_holders_fraction=0.0,
        ),
    )
    knowledge = KnowledgeSystem(
        cfg,
        tmp_path / "legacy-root-diagnostic",
        initial_entity_ids=np.asarray([101], dtype=np.uint64),
        initial_subject_ids=np.asarray([501], dtype=np.uint64),
    )
    root = knowledge.catalog.append(
        parent_content_id=0,
        context_key=3,
        action_id=1,
        outcome_vector=np.zeros(OUTCOME_WIDTH, dtype=np.float32),
        encoded_bytes=64,
        created_tick=0,
        source_subject_id=401,
    )
    knowledge.arena.append(
        holder_subject_id=501,
        content_id=root,
        source_subject_id=401,
        confidence=1.0,
        sample_count=0,
        created_tick=1,
        last_verified_tick=1,
        encoded_bytes=64,
        acquisition_kind=ACQUISITION_TRANSFER,
    )
    entities, roots = knowledge.active_transferred_root_presence(
        alive=np.asarray([True]),
        primary_subject_ids=np.asarray([501], dtype=np.uint64),
    )
    assert entities.tolist() == [0]
    assert roots.tolist() == [int(root)]
