from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from se.cfg import (
    DIRECT_MESSAGE_INGRESS_LEGACY_SCHEMA,
    DIRECT_MESSAGE_INGRESS_SUBJECT_VM_ROLE_NEUTRAL_SCHEMA,
    SIGNAL_ACTION_EMISSION_LEGACY_SCHEMA,
    SIGNAL_ACTION_EMISSION_ROLE_NEUTRAL_DIRECT_ONLY_SCHEMA,
    load_config,
    validate_config,
)
from se.env.gpu import DeviceInformationField
from se.experiments.subject_vm_communication_sender_c3 import (
    Parameters as C3Parameters,
    _projection_config,
)
from se.experiments.subject_vm_thought_chain_action_prerequisite import (
    Parameters as ChainParameters,
    _arm_subject_vm,
    _configure_graph,
)
from se.information import InformationSystem
from se.runtime.signalling import emit_actor_signals
from se.runtime.sim import Simulation

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "configs" / "mvp_short_subject_vm_thought_event_t8_chain_dynamics.json"


def _cfg(*, role_neutral: bool):
    base = load_config(BASE)
    svm = replace(
        _arm_subject_vm(base, "intact-chain"),
        signal_projection=_projection_config(C3Parameters()),
    )
    return replace(
        base,
        subject_vm=svm,
        information=replace(
            base.information,
            channel_loss=0.0,
            receiver_noise=0.0,
            classification_error=1.0 if role_neutral else 0.0,
            source_noise=0.0,
            max_signal_delay=0,
            direct_message_capacity=max(int(base.information.direct_message_capacity), 4),
            signal_action_emission_schema=(
                SIGNAL_ACTION_EMISSION_ROLE_NEUTRAL_DIRECT_ONLY_SCHEMA
                if role_neutral
                else SIGNAL_ACTION_EMISSION_LEGACY_SCHEMA
            ),
            direct_message_ingress_schema=(
                DIRECT_MESSAGE_INGRESS_SUBJECT_VM_ROLE_NEUTRAL_SCHEMA
                if role_neutral
                else DIRECT_MESSAGE_INGRESS_LEGACY_SCHEMA
            ),
        ),
    )


def _configure_sender_projection(sim: Simulation, senders: np.ndarray) -> np.ndarray:
    _configure_graph(sim.subject_vm, replace(ChainParameters(), subjects=int(senders.size)))
    storage = sim.subject_vm.storage
    assert storage is not None
    storage.node_signal_port[senders, 8] = np.arange(senders.size, dtype=np.int16) % 3
    storage.node_signal_gate[senders, 8] = np.float32(1.0)
    values = np.asarray([0.25, 0.5, 0.75, 1.0], dtype=np.float32)[: senders.size]
    storage.node_state[senders, 8, 0] = values
    storage.validate_internal()
    return values


def test_role_neutral_direct_only_requires_projection_and_subject_vm_ingress() -> None:
    base = load_config(BASE)
    bad_ingress = replace(
        base,
        information=replace(
            base.information,
            signal_action_emission_schema=SIGNAL_ACTION_EMISSION_ROLE_NEUTRAL_DIRECT_ONLY_SCHEMA,
        ),
    )
    with pytest.raises(ValueError, match="role-neutral Subject-VM ingress"):
        validate_config(bad_ingress)

    bad_projection = replace(
        base,
        information=replace(
            base.information,
            signal_action_emission_schema=SIGNAL_ACTION_EMISSION_ROLE_NEUTRAL_DIRECT_ONLY_SCHEMA,
            direct_message_ingress_schema=DIRECT_MESSAGE_INGRESS_SUBJECT_VM_ROLE_NEUTRAL_SCHEMA,
        ),
    )
    with pytest.raises(ValueError, match="signal projection"):
        validate_config(bad_projection)


def test_role_neutral_signal_action_emits_only_subject_graph_direct_carriers(tmp_path: Path) -> None:
    cfg = _cfg(role_neutral=True)
    validate_config(cfg)
    sim = Simulation(cfg, tmp_path / "sim", backend="cpu")
    senders = np.arange(4, dtype=np.int32)
    receivers = np.arange(4, 8, dtype=np.int32)
    values = _configure_sender_projection(sim, senders)
    cells = sim.spatial.cell_ids(sim.entities.x[senders], sim.entities.y[senders])
    local = sim.environment.cell_values(cells)
    energy_before = sim.entities.energy[senders].astype(np.float64).copy()

    plan, direct_count, total_energy, projection = emit_actor_signals(
        sim, senders, cells, local, receivers, np.ones(4, dtype=np.float32)
    )
    assert plan.batches == ()
    assert direct_count == 4
    assert projection is not None
    expected = np.zeros((4, 3), dtype=np.float32)
    expected[np.arange(4), np.arange(4) % 3] = values
    assert np.array_equal(projection.carriers, expected)
    pending = np.concatenate([item.payloads for item in sim.information.pending_messages])
    assert np.array_equal(pending, expected)

    base_cost = np.full(4, float(cfg.entities.signal_cost), dtype=np.float64)
    projection_cost = np.asarray(projection.physical_energy, dtype=np.float64)
    debit = energy_before - sim.entities.energy[senders].astype(np.float64)
    assert np.allclose(debit, base_cost + projection_cost, atol=2e-7)
    assert np.isclose(total_energy, float(np.sum(base_cost + projection_cost)))


def test_legacy_signal_action_public_plan_and_direct_fallback_remain_unchanged(tmp_path: Path) -> None:
    base = load_config(BASE)
    # Explicit legacy fields must be behavior-identical to omitted/default fields.
    explicit = replace(
        base,
        information=replace(
            base.information,
            signal_action_emission_schema=SIGNAL_ACTION_EMISSION_LEGACY_SCHEMA,
            direct_message_ingress_schema=DIRECT_MESSAGE_INGRESS_LEGACY_SCHEMA,
        ),
    )
    for name, cfg in (("default", base), ("explicit", explicit)):
        sim = Simulation(cfg, tmp_path / name, backend="cpu")
        senders = np.arange(3, dtype=np.int32)
        receivers = np.arange(3, 6, dtype=np.int32)
        cells = sim.spatial.cell_ids(sim.entities.x[senders], sim.entities.y[senders])
        local = sim.environment.cell_values(cells)
        plan, direct_count, _, projection = emit_actor_signals(
            sim, senders, cells, local, receivers, np.ones(3, dtype=np.float32)
        )
        assert [batch.channel for batch in plan.batches] == [0, 1, 2]
        assert [batch.emitter for batch in plan.batches] == [
            "actor-resource", "actor-danger", "actor-social"
        ]
        assert direct_count == 3
        assert projection is None
        payloads = np.concatenate([item.payloads for item in sim.information.pending_messages])
        if name == "default":
            default_plan = [(b.channel, b.emitter, b.strengths.copy()) for b in plan.batches]
            default_payloads = payloads.copy()
        else:
            assert all(
                a[0] == b.channel and a[1] == b.emitter and np.array_equal(a[2], b.strengths)
                for a, b in zip(default_plan, plan.batches, strict=True)
            )
            assert np.array_equal(default_payloads, payloads)


def test_role_neutral_direct_carrier_bypasses_legacy_semantic_classification(tmp_path: Path) -> None:
    cfg = _cfg(role_neutral=True)
    info = InformationSystem(cfg)
    source_ids = np.asarray([101], dtype=np.uint64)
    receiver_ids = np.asarray([202], dtype=np.uint64)
    carrier = np.asarray([[1.0, 2.0, 4.0]], dtype=np.float32)
    assert info.emit_direct(source_ids, receiver_ids, carrier, np.ones(1, dtype=np.float32), 19, 0) == 1
    stable_ids = np.asarray([101, 202], dtype=np.uint64)
    active = np.asarray([0, 1], dtype=np.int32)
    observed = info.observe(
        active=active,
        stable_ids=stable_ids,
        cell_ids=np.asarray([0, 1], dtype=np.int64),
        partners=np.empty((2, 0), dtype=np.int32),
        energy=np.ones(2, dtype=np.float32),
        group_id=np.zeros(2, dtype=np.uint64),
        sensor_quality=np.full(2, 2.0, dtype=np.float32),
        run_seed=19,
        tick=1,
    )
    # No public field exists, so the inherited semantic policy sees no signal.
    assert np.array_equal(observed.signals, np.zeros((2, 3), dtype=np.float32))
    assert observed.subject_vm_signals is not None
    assert np.array_equal(observed.subject_vm_signals[1], carrier[0])
    # The compatibility message view may still apply the historical semantic
    # classification rotation; it is diagnostics/legacy data, not Subject-VM ingress.
    assert observed.message_mask[1, 0]
    assert not np.array_equal(observed.messages[1, 0], carrier[0])


def test_numpy_device_role_neutral_ingress_matches_cpu_carrier_split() -> None:
    cfg = _cfg(role_neutral=True)
    info = InformationSystem(cfg)
    carrier = np.asarray([[1.0, 2.0, 4.0]], dtype=np.float32)
    info.emit_direct(
        np.asarray([101], dtype=np.uint64),
        np.asarray([202], dtype=np.uint64),
        carrier,
        np.ones(1, dtype=np.float32),
        19,
        0,
    )
    active = np.asarray([0, 1], dtype=np.int32)
    stable_ids = np.asarray([101, 202], dtype=np.uint64)
    quality = np.full(2, 2.0, dtype=np.float32)
    events = info._receive_direct_events(active, stable_ids, quality, 19, 1)
    neutral_plan = info._role_neutral_direct_message_plan(events)
    device = DeviceInformationField(cfg, backend="cpu")
    observed = device.observe(
        stable_ids=stable_ids,
        cell_ids=np.asarray([0, 1], dtype=np.int64),
        partners=np.empty((2, 0), dtype=np.int32),
        energy=np.ones(2, dtype=np.float32),
        group_id=np.zeros(2, dtype=np.uint64),
        own_group_id=np.zeros(2, dtype=np.uint64),
        sensor_quality=quality,
        direct_message_plan=neutral_plan,
        run_seed=19,
        tick=1,
    )
    assert np.array_equal(observed.signals, np.zeros((2, 3), dtype=np.float32))
    assert observed.subject_vm_signals is not None
    assert np.array_equal(observed.subject_vm_signals[1], carrier[0])
