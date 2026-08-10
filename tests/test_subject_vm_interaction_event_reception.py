from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import numpy as np

from se.policy import Action
from se.subject_vm import (
    SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SCHEMA,
    SubjectVMInteractionEventReceptionConfig,
    SubjectVMInteractionEventReceptionOwner,
    SubjectVMEffectEligibilityOwner,
)
from se.subjects.object_interaction_event import ReceivedObjectInteractionEventBatch
from se.subjects.object_interaction_intent import SubjectObjectIntentChoice
from se.experiments.catalytic_attribution_a5_interaction_event_substrate import (
    Parameters as A5Parameters,
    _cfg as _a5_cfg,
    _force_action,
    _ordinary_interaction,
    _set_intent_choice,
    _setup_contact,
)
from se.experiments.catalytic_attribution_a3_relation_association import _effect
from se.runtime.sim import Simulation


def _batch(*, event_ids=(9, 7), tick=20, subject=101, entity=11) -> ReceivedObjectInteractionEventBatch:
    ids=np.asarray(event_ids,dtype=np.uint64)
    n=ids.size
    return ReceivedObjectInteractionEventBatch(
        schema='carrier-side-object-interaction-event-v1',
        row_count=2,
        event_ids=ids,
        receiver_rows=np.zeros(n,dtype=np.int32),
        receiver_entity_ids=np.full(n,entity,dtype=np.uint64),
        receiver_subject_ids=np.full(n,subject,dtype=np.uint64),
        relation_ids=np.arange(1,n+1,dtype=np.uint64),
        interaction_ticks=np.full(n,tick,dtype=np.int64),
        carrier_values=np.column_stack((np.ones(n,dtype=np.float32),np.arange(n,dtype=np.float32))),
    )


def test_reception_owner_is_next_tick_bounded_stably_ordered_and_death_cleared() -> None:
    owner=SubjectVMInteractionEventReceptionOwner(capacity_per_subject=4,retention_ticks=2)
    owner.enqueue(_batch(),settle_tick=20)
    alive=np.array([True,True])
    entity=np.array([11,12],dtype=np.uint64)
    subject=np.array([101,102],dtype=np.uint64)
    assert owner.advance(tick=20,alive=alive,entity_ids=entity,subject_ids=subject).size == 0
    received=owner.advance(tick=21,alive=alive,entity_ids=entity,subject_ids=subject)
    assert received.event_ids.tolist() == [7,9]
    assert [r.event_id for r in owner.retained_for_subject(subject_id=101,tick=21)] == [7,9]
    assert [r.event_id for r in owner.retained_for_subject(subject_id=101,tick=22)] == [7,9]
    owner.advance(tick=23,alive=alive,entity_ids=entity,subject_ids=subject)
    assert owner.retained_for_subject(subject_id=101,tick=23) == ()
    owner.enqueue(_batch(event_ids=(20,),tick=23),settle_tick=23)
    owner.release_subjects(np.array([101],dtype=np.uint64))
    assert owner.retained_for_subject(subject_id=101,tick=24) == ()
    assert owner.accounting.death_cleared_events == 1


def _reception_cfg(seed:int):
    base=_a5_cfg(seed=seed,p=A5Parameters())
    reception=SubjectVMInteractionEventReceptionConfig(
        schema=SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SCHEMA,
        enabled=True,
        capacity_per_subject=4,
        retention_ticks=2,
    )
    return replace(base,subject_vm=replace(base.subject_vm,interaction_event_reception=reception))


def _prepare_contained_transfer(sim:Simulation):
    requester,responder,_=map(int,np.flatnonzero(sim.entities.alive)[:3])
    owner=SubjectVMEffectEligibilityOwner(capacity_per_subject=4,max_age_ticks=2)
    _effect(sim,owner,requester=requester,actor=responder,object_index=0,action=int(Action.REST))
    _ordinary_interaction(
        sim,requester=requester,responder=responder,object_index=0,transfer=True,material_amount=1.0
    )
    return requester,responder


def test_simulation_enqueues_a5_event_and_delivers_only_on_next_tick(tmp_path:Path) -> None:
    sim=Simulation(_reception_cfg(7441),tmp_path/'source',backend='cpu')
    requester,responder=_prepare_contained_transfer(sim)
    materialized=sim.last_subject_object_interaction_event_batch
    assert materialized.size == 1
    assert sim.subject_vm.last_interaction_event_reception is not None
    # The event was created during the just-completed tick and is not visible yet.
    assert int(materialized.interaction_ticks[0]) == sim.tick-1
    assert sim.subject_vm.last_interaction_event_reception.size == 0
    for row in range(3):
        _set_intent_choice(sim,row=row,choice=SubjectObjectIntentChoice.NONE,amount_bias=-4.0)
        _force_action(sim,row=row,action=int(Action.MOVE_RESOURCE))
    sim.step()
    received=sim.subject_vm.last_interaction_event_reception
    assert received is not None and received.size == 1
    assert int(received.event_ids[0]) == int(materialized.event_ids[0])
    assert int(received.receiver_subject_ids[0]) == int(sim.entities.primary_subject_id[responder])
    assert received.carrier_values.tolist() == materialized.carrier_values.tolist()


def test_pending_reception_roundtrips_clone_and_checkpoint(tmp_path:Path) -> None:
    sim=Simulation(_reception_cfg(7442),tmp_path/'source',backend='cpu')
    _prepare_contained_transfer(sim)
    assert sim.subject_vm.interaction_event_reception_owner is not None
    before=sim.subject_vm.interaction_event_reception_owner.snapshot_state()
    clone=sim.clone(tmp_path/'clone')
    assert clone.subject_vm.interaction_event_reception_owner is not None
    assert clone.subject_vm.interaction_event_reception_owner.snapshot_state() == before
    checkpoint=tmp_path/'a6.sechk'
    sim.save_full_checkpoint(checkpoint)
    restored=Simulation.from_checkpoint(checkpoint,tmp_path/'restored',backend='cpu')
    assert restored.subject_vm.interaction_event_reception_owner is not None
    assert restored.subject_vm.interaction_event_reception_owner.snapshot_state() == before
