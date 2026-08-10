from __future__ import annotations

from se.subject_vm import (
    OBJECT_CUSTODY_RELATION_KIND,
    SubjectVMEffectEligibilityHistoryOwner,
)


def _observe(owner, *, event: int, tick: int, action: int = 0, relation: int = 7):
    return owner.observe_action_effect(
        event_id=event,
        tick=tick,
        entity_id=101,
        subject_id=201,
        action_id=action,
        relation_kind=OBJECT_CUSTODY_RELATION_KIND,
        relation_id=relation,
        endogenous=True,
        success=True,
        previous_state=(0, 0),
        resulting_state=(101, 2),
    )


def test_as_of_binding_rejects_post_consequence_same_tick_effect() -> None:
    owner=SubjectVMEffectEligibilityHistoryOwner(capacity_per_subject=4,max_age_ticks=2)
    old=_observe(owner,event=10,tick=4,action=1)
    new=_observe(owner,event=20,tick=5,action=2)
    assert old is not None and new is not None
    assert owner.candidate_for_relation(subject_id=201,tick=6,relation_kind=1,relation_id=7) == new
    selected=owner.candidate_for_relation_as_of_interaction(
        subject_id=201,reception_tick=6,interaction_tick=5,relation_kind=1,relation_id=7
    )
    assert selected == old


def test_as_of_binding_selects_pre_consequence_supersession() -> None:
    owner=SubjectVMEffectEligibilityHistoryOwner(capacity_per_subject=4,max_age_ticks=3)
    _observe(owner,event=10,tick=3,action=1)
    new=_observe(owner,event=20,tick=4,action=2)
    selected=owner.candidate_for_relation_as_of_interaction(
        subject_id=201,reception_tick=6,interaction_tick=5,relation_kind=1,relation_id=7
    )
    assert selected == new


def test_as_of_binding_expires_without_fallback_and_clone_preserves_history() -> None:
    owner=SubjectVMEffectEligibilityHistoryOwner(capacity_per_subject=4,max_age_ticks=2)
    old=_observe(owner,event=10,tick=2)
    _observe(owner,event=20,tick=3)
    clone=owner.clone()
    assert clone.historical_candidates(subject_id=201,tick=3) == owner.historical_candidates(subject_id=201,tick=3)
    assert clone.candidate_for_relation_as_of_interaction(
        subject_id=201,reception_tick=6,interaction_tick=5,relation_kind=1,relation_id=7
    ) is None
    audit=clone.audit_payload()
    assert audit['objective_conditioning_event_identity_consumer'] is False
    assert audit['reward_value_fitness_consumer'] is False
    assert audit['subject_graph_input'] is False
