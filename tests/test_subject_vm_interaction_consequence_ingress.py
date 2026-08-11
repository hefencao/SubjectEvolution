from __future__ import annotations

from dataclasses import asdict, replace
from pathlib import Path
import json

import numpy as np

from se.checkpointing import config_sha256
from se.cfg import load_config
from se.policy import Action
from se.runtime.sim import Simulation
from se.subject_vm import SubjectVMEffectEligibilityOwner
from se.subject_vm.config import (
    SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SCHEMA,
    SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SIGNED_CARRIER_SCHEMA,
    SubjectVMInteractionEventReceptionConfig,
)
from se.subjects.object_interaction_intent import SubjectObjectIntentChoice
from se.experiments.catalytic_attribution_a5_interaction_event_substrate import (
    Parameters as A5Parameters,
    _cfg as _a5_cfg,
    _force_action,
    _ordinary_interaction,
    _set_intent_choice,
)
from se.experiments.catalytic_attribution_a3_relation_association import _effect


LEGACY_A6_CONFIG_SHA_7441 = "d622e048479a2b6a713e26a540ebfe9a87d3d49b4d039f4f6eebaf9831916333"


def _cfg(seed: int, *, signed: bool):
    base = _a5_cfg(seed=seed, p=A5Parameters())
    kwargs = {}
    if signed:
        kwargs["carrier_schema"] = SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SIGNED_CARRIER_SCHEMA
    reception = SubjectVMInteractionEventReceptionConfig(
        schema=SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SCHEMA,
        enabled=True,
        capacity_per_subject=4,
        retention_ticks=2,
        **kwargs,
    )
    return replace(base, subject_vm=replace(base.subject_vm, interaction_event_reception=reception))


def _prepare_exposed_transfer(sim: Simulation) -> tuple[int, int]:
    requester, responder, _ = map(int, np.flatnonzero(sim.entities.alive)[:3])
    owner = SubjectVMEffectEligibilityOwner(capacity_per_subject=4, max_age_ticks=2)
    _effect(sim, owner, requester=requester, actor=responder, object_index=0, action=int(Action.SIGNAL))
    _ordinary_interaction(
        sim,
        requester=requester,
        responder=responder,
        object_index=0,
        transfer=True,
        material_amount=1.0,
    )
    return requester, responder


def _advance_without_interaction(sim: Simulation) -> None:
    for row in range(3):
        _set_intent_choice(sim, row=row, choice=SubjectObjectIntentChoice.NONE, amount_bias=-4.0)
        _force_action(sim, row=row, action=int(Action.MOVE_RESOURCE))
    sim.step()


def test_legacy_a6_reception_config_identity_is_unchanged() -> None:
    assert config_sha256(_cfg(7441, signed=False)) == LEGACY_A6_CONFIG_SHA_7441


def test_resolved_config_roundtrips_legacy_and_signed_reception_schema(tmp_path: Path) -> None:
    for index, signed in enumerate((False, True)):
        cfg = _cfg(7450 + index, signed=signed)
        resolved = tmp_path / f"resolved-{index}.json"
        resolved.write_text(
            json.dumps(asdict(cfg), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        loaded = load_config(resolved)
        assert loaded.subject_vm.trace == cfg.subject_vm.trace
        assert (
            loaded.subject_vm.interaction_event_reception.carrier_schema
            == cfg.subject_vm.interaction_event_reception.carrier_schema
        )
        assert config_sha256(loaded) == config_sha256(cfg)


def test_ordinary_runtime_signed_stream_enqueues_and_delivers_next_tick(tmp_path: Path) -> None:
    sim = Simulation(_cfg(9441, signed=True), tmp_path / "source", backend="cpu")
    _, responder = _prepare_exposed_transfer(sim)
    legacy = sim.last_subject_object_interaction_event_batch
    signed = sim.last_subject_object_interaction_consequence_batch
    assert legacy.size == signed.size == 1
    assert legacy.carrier_values[0, 1] > 0.0
    assert signed.carrier_values[0, 1] < 0.0
    assert sim.subject_vm.last_interaction_event_reception is not None
    assert sim.subject_vm.last_interaction_event_reception.size == 0
    _advance_without_interaction(sim)
    received = sim.subject_vm.last_interaction_event_reception
    assert received is not None and received.size == 1
    assert int(received.receiver_subject_ids[0]) == int(sim.entities.primary_subject_id[responder])
    assert received.carrier_values.tolist() == signed.carrier_values.tolist()


def test_pending_signed_reception_roundtrips_clone_and_checkpoint(tmp_path: Path) -> None:
    sim = Simulation(_cfg(9442, signed=True), tmp_path / "source", backend="cpu")
    _prepare_exposed_transfer(sim)
    owner = sim.subject_vm.interaction_event_reception_owner
    assert owner is not None
    pending = owner.snapshot_state()
    clone = sim.clone(tmp_path / "clone")
    checkpoint = tmp_path / "signed-a9.sechk"
    sim.save_full_checkpoint(checkpoint)
    restored = Simulation.from_checkpoint(checkpoint, tmp_path / "restored", backend="cpu")
    assert clone.subject_vm.interaction_event_reception_owner is not None
    assert restored.subject_vm.interaction_event_reception_owner is not None
    assert clone.subject_vm.interaction_event_reception_owner.snapshot_state() == pending
    assert restored.subject_vm.interaction_event_reception_owner.snapshot_state() == pending
    for current in (sim, clone, restored):
        _advance_without_interaction(current)
        received = current.subject_vm.last_interaction_event_reception
        assert received is not None and received.size == 1
        assert received.carrier_values[0, 1] < 0.0


def test_signed_carrier_selection_is_observer_only_for_world_state(tmp_path: Path) -> None:
    legacy = Simulation(_cfg(9443, signed=False), tmp_path / "legacy", backend="cpu")
    signed = Simulation(_cfg(9443, signed=True), tmp_path / "signed", backend="cpu")
    _prepare_exposed_transfer(legacy)
    _prepare_exposed_transfer(signed)
    _advance_without_interaction(legacy)
    _advance_without_interaction(signed)
    for name in ("alive", "x", "y", "vx", "vy", "energy", "integrity", "fertility", "resource_store"):
        assert np.array_equal(getattr(legacy.entities, name), getattr(signed.entities, name))
    assert np.array_equal(legacy.environment.object_store.material_state, signed.environment.object_store.material_state)
    assert legacy.last_subject_object_interaction_event_batch.carrier_values.tolist() == signed.last_subject_object_interaction_event_batch.carrier_values.tolist()
    assert legacy.subject_vm.last_interaction_event_reception is not None
    assert signed.subject_vm.last_interaction_event_reception is not None
    assert legacy.subject_vm.last_interaction_event_reception.carrier_values[0, 1] > 0.0
    assert signed.subject_vm.last_interaction_event_reception.carrier_values[0, 1] < 0.0
