from __future__ import annotations

import numpy as np

from se.subject_vm import (
    OBJECT_CUSTODY_RELATION_KIND,
    SubjectVMEffectEligibilityHistoryOwner,
    SubjectVMInteractionAttributionBinder,
    SubjectVMInteractionReceptionBatch,
)


def _observe(owner, *, event: int, tick: int, action: int):
    return owner.observe_action_effect(
        event_id=event,tick=tick,entity_id=101,subject_id=201,action_id=action,
        relation_kind=OBJECT_CUSTODY_RELATION_KIND,relation_id=7,endogenous=True,success=True,
        previous_state=(0,0),resulting_state=(101,2),
    )


def test_binding_uses_interaction_time_not_current_candidate() -> None:
    owner=SubjectVMEffectEligibilityHistoryOwner(capacity_per_subject=4,max_age_ticks=2)
    _observe(owner,event=10,tick=4,action=1)
    _observe(owner,event=20,tick=5,action=2)
    reception=SubjectVMInteractionReceptionBatch(
        tick=6,
        event_ids=np.asarray([900],dtype=np.uint64),
        relation_ids=np.asarray([7],dtype=np.uint64),
        receiver_entity_ids=np.asarray([101],dtype=np.uint64),
        receiver_subject_ids=np.asarray([201],dtype=np.uint64),
        interaction_ticks=np.asarray([5],dtype=np.int64),
        carrier_values=np.asarray([[1.0,0.0]],dtype=np.float32),
    )
    binder=SubjectVMInteractionAttributionBinder()
    bound=binder.bind(reception=reception,effect_history_owner=owner)
    assert bound.candidate_event_ids.tolist() == [10]
    assert bound.candidate_action_ids.tolist() == [1]
    audit=binder.audit_payload()
    assert audit['conditioning_event_identity_selector_input'] is False
    assert audit['requester_damage_selector_input'] is False
    assert audit['credit_magnitude_or_sign'] is False
    assert audit['modulation_or_live_write'] is False
