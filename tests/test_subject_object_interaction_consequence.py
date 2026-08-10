from __future__ import annotations

from pathlib import Path

import numpy as np

from se.policy import Action
from se.runtime.sim import Simulation
from se.subjects.object_interaction_consequence import (
    build_carrier_side_object_interaction_consequence_content,
    interaction_consequence_content_audit_payload,
)
from se.subjects.object_interaction_event import build_carrier_side_object_interaction_events
from se.subjects.object_interaction_intent import SubjectObjectIntentChoice
from se.experiments.catalytic_attribution_a3_relation_association import (
    SubjectVMEffectEligibilityOwner,
    _effect,
    _setup_contact,
)
from se.experiments.catalytic_attribution_a5_interaction_event_substrate import (
    Parameters,
    _cfg,
    _force_action,
    _set_intent_choice,
)


def _settle(tmp_path: Path, choice: SubjectObjectIntentChoice):
    p = Parameters()
    sim = Simulation(_cfg(seed=8800 + int(choice), p=p), tmp_path / choice.name, backend="cpu")
    requester, responder, _ = map(int, np.flatnonzero(sim.entities.alive)[:3])
    sim.tick = 880_000 + int(choice) * 100
    owner = SubjectVMEffectEligibilityOwner(capacity_per_subject=4, max_age_ticks=2)
    _effect(sim, owner, requester=requester, actor=responder, object_index=0, action=int(Action.SIGNAL))
    _setup_contact(sim, requester=requester, carrier=responder, object_index=0)
    sim.environment.object_store.material_state[0, :] = np.float32(0.0)
    sim.entities.resource_store[requester, :] = np.float32(0.0)
    if choice == SubjectObjectIntentChoice.TRANSFER:
        sim.environment.object_store.material_state[0, 0] = np.float32(1.0)
    else:
        sim.entities.resource_store[requester, 0] = np.float32(1.0)
    for row in range(3):
        _set_intent_choice(sim, row=row, choice=SubjectObjectIntentChoice.NONE, amount_bias=-4.0)
        _force_action(sim, row=row, action=int(Action.MOVE_RESOURCE))
    _set_intent_choice(sim, row=requester, choice=choice, amount_bias=-4.0)
    sim.step()
    base = build_carrier_side_object_interaction_events(
        intents=sim.last_subject_object_interaction_intents,
        resolution=sim.last_subject_object_interaction_resolution,
        entities=sim.entities,
        origin="subject-intent-owner",
    )
    signed = build_carrier_side_object_interaction_consequence_content(
        intents=sim.last_subject_object_interaction_intents,
        resolution=sim.last_subject_object_interaction_resolution,
        entities=sim.entities,
        origin="subject-intent-owner",
    )
    return sim, base, signed


def test_signed_content_separates_equal_transfer_and_deposit_without_value(tmp_path: Path) -> None:
    transfer_sim, transfer_base, transfer = _settle(tmp_path, SubjectObjectIntentChoice.TRANSFER)
    deposit_sim, deposit_base, deposit = _settle(tmp_path, SubjectObjectIntentChoice.DEPOSIT)
    assert transfer.size == deposit.size == 1
    assert transfer_base.carrier_values.tolist() == deposit_base.carrier_values.tolist()
    t = float(transfer.carrier_values[0, 1])
    d = float(deposit.carrier_values[0, 1])
    assert t < 0.0 < d
    assert np.isclose(abs(t), abs(d), rtol=0.0, atol=1e-9)
    assert np.isclose(
        t,
        float(np.sum(transfer_sim.last_subject_object_interaction_resolution.object_material_delta[0])),
        rtol=0.0,
        atol=1e-9,
    )
    assert np.isclose(
        d,
        float(np.sum(deposit_sim.last_subject_object_interaction_resolution.object_material_delta[0])),
        rtol=0.0,
        atol=1e-9,
    )


def test_signed_content_staging_is_inert_and_audit_has_no_credit_fields(tmp_path: Path) -> None:
    sim, _base, _signed = _settle(tmp_path, SubjectObjectIntentChoice.TRANSFER)
    staging = build_carrier_side_object_interaction_consequence_content(
        intents=sim.last_subject_object_interaction_intents,
        resolution=sim.last_subject_object_interaction_resolution,
        entities=sim.entities,
        origin="explicit-staging",
    )
    assert staging.size == 0
    audit = interaction_consequence_content_audit_payload()
    assert audit["signed_direction_is_value_semantics"] is False
    assert audit["interaction_kind_or_failure_reason_carrier"] is False
    assert audit["requester_integrity_damage_carrier"] is False
    assert audit["conditioning_custody_event_identity_carrier"] is False
    assert audit["canonical_action_identity_carrier"] is False
    assert audit["reward_value_fitness_carrier"] is False
    assert audit["credit_magnitude_or_sign"] is False
    assert audit["subject_graph_consumer"] is False
