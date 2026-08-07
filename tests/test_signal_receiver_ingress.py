from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import numpy as np

from se.cfg import load_config
from se.epochs import _filter_pending_messages
from se.information import (
    InformationSystem,
    PendingMessageBatch,
    SIGNAL_RECEIVER_EVENT_SCHEMA,
)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (
    ROOT
    / "studies"
    / "d1s_replicated_material_circuits_v1"
    / "frozen"
    / "probe"
    / "source_config.json"
)


def _cfg(*, classification_error: float = 0.0):
    base = load_config(SOURCE)
    return replace(
        base,
        information=replace(
            base.information,
            channel_loss=0.0,
            receiver_noise=0.0,
            classification_error=classification_error,
            source_noise=0.0,
            max_signal_delay=0,
            direct_message_capacity=4,
        ),
    )


def _emit_one(system: InformationSystem, *, receiver_id: int = 202, tick: int = 5) -> None:
    emitted = system.emit_direct(
        np.asarray([101], dtype=np.uint64),
        np.asarray([receiver_id], dtype=np.uint64),
        np.asarray([[1.0, 2.0, 4.0]], dtype=np.float32),
        np.asarray([0.7], dtype=np.float32),
        run_seed=19,
        tick=tick,
    )
    assert emitted == 1


def test_neutral_receiver_batch_precedes_legacy_classification() -> None:
    system = InformationSystem(_cfg(classification_error=2.0))
    _emit_one(system)
    active = np.asarray([0, 1], dtype=np.int32)
    stable_ids = np.asarray([101, 202], dtype=np.uint64)
    sensor_quality = np.asarray([2.0, 2.0], dtype=np.float32)

    events = system._receive_direct_events(
        active, stable_ids, sensor_quality, run_seed=19, tick=6
    )
    assert events.schema == SIGNAL_RECEIVER_EVENT_SCHEMA
    assert events.size == 1
    assert events.receiver_rows.tolist() == [1]
    assert events.receiver_ids.tolist() == [202]
    assert events.source_ids.tolist() == [101]
    assert events.emit_ticks.tolist() == [5]
    assert events.ages.tolist() == [1]
    assert np.allclose(events.carrier_values, [[1.0, 2.0, 4.0]])
    assert events.event_ids[0] != 0

    legacy = system._legacy_direct_message_plan(events, run_seed=19, tick=6)
    payload, mask, age, confidence, source, corruption = legacy.materialize()
    assert mask[1, 0]
    assert age[1, 0] == 1
    assert source[1, 0] == 101
    assert corruption[1, 0] == 1
    # source 101 gives a legacy rotation by two coordinates.  The neutral
    # carrier event remains untouched above.
    assert np.allclose(payload[1, 0], [2.0, 4.0, 1.0])
    assert confidence[1, 0] == 1.0


def test_signal_event_key_is_deterministic_and_source_receiver_tick_specific() -> None:
    def event_key(receiver: int, tick: int) -> int:
        system = InformationSystem(_cfg())
        _emit_one(system, receiver_id=receiver, tick=tick)
        stable_ids = np.asarray([101, receiver], dtype=np.uint64)
        events = system._receive_direct_events(
            np.asarray([0, 1], dtype=np.int32),
            stable_ids,
            np.asarray([2.0, 2.0], dtype=np.float32),
            run_seed=19,
            tick=tick + 1,
        )
        return int(events.event_ids[0])

    assert event_key(202, 5) == event_key(202, 5)
    assert event_key(202, 5) != event_key(203, 5)
    assert event_key(202, 5) != event_key(202, 6)


def test_observe_exposes_neutral_events_while_preserving_legacy_summary() -> None:
    system = InformationSystem(_cfg(classification_error=0.0))
    _emit_one(system)
    active = np.asarray([0, 1], dtype=np.int32)
    stable_ids = np.asarray([101, 202], dtype=np.uint64)
    observed = system.observe(
        active=active,
        stable_ids=stable_ids,
        cell_ids=np.asarray([0, 1], dtype=np.int64),
        partners=np.empty((2, 0), dtype=np.int32),
        energy=np.asarray([1.0, 1.0], dtype=np.float32),
        group_id=np.zeros(2, dtype=np.uint64),
        sensor_quality=np.asarray([2.0, 2.0], dtype=np.float32),
        run_seed=19,
        tick=6,
    )
    assert observed.received_signal_events is not None
    assert observed.received_signal_events.size == 1
    assert observed.message_mask[1, 0]
    assert np.allclose(observed.messages[1, 0], [1.0, 2.0, 4.0])
    # The existing policy-facing summary is unchanged: one direct message is
    # folded into the historical three carrier channels.
    assert np.allclose(observed.signals[1], [1.0, 2.0, 4.0])


def test_regional_branch_filter_preserves_signal_event_identity() -> None:
    pending = [
        PendingMessageBatch(
            event_ids=np.asarray([11, 12], dtype=np.uint64),
            source_ids=np.asarray([101, 303], dtype=np.uint64),
            receiver_ids=np.asarray([202, 404], dtype=np.uint64),
            payloads=np.asarray([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]], dtype=np.float64),
            confidences=np.asarray([0.5, 0.6], dtype=np.float64),
            emit_tick=5,
            receive_tick=7,
        )
    ]
    filtered = _filter_pending_messages(
        pending, np.asarray([101, 202], dtype=np.uint64)
    )
    assert len(filtered) == 1
    assert filtered[0].event_ids.tolist() == [11]
    assert filtered[0].source_ids.tolist() == [101]
    assert filtered[0].receiver_ids.tolist() == [202]
