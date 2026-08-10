from __future__ import annotations

from se.subject_vm import OBJECT_CUSTODY_RELATION_KIND, SubjectVMEffectEligibilityOwner


def _observe(owner, *, event=10, tick=2, relation=7, changed=True, endogenous=True):
    return owner.observe_action_effect(
        event_id=event,
        tick=tick,
        entity_id=101,
        subject_id=201,
        action_id=0,
        relation_kind=OBJECT_CUSTODY_RELATION_KIND,
        relation_id=relation,
        endogenous=endogenous,
        success=True,
        previous_state=(0, 0),
        resulting_state=(101, 2) if changed else (0, 0),
    )


def test_effect_eligibility_requires_endogenous_state_change() -> None:
    owner = SubjectVMEffectEligibilityOwner(capacity_per_subject=4, max_age_ticks=2)
    assert _observe(owner, changed=False) is None
    assert _observe(owner, event=11, endogenous=False) is None
    assert owner.candidates(subject_id=201, tick=2) == ()
    candidate = _observe(owner, event=12)
    assert candidate is not None and candidate.event_id == 12
    assert owner.candidate_for_relation(
        subject_id=201, tick=2, relation_kind=OBJECT_CUSTODY_RELATION_KIND, relation_id=7
    ) == candidate


def test_effect_eligibility_expires_and_same_relation_supersedes() -> None:
    owner = SubjectVMEffectEligibilityOwner(capacity_per_subject=4, max_age_ticks=2)
    first = _observe(owner, event=10, tick=2)
    assert first is not None
    second = owner.observe_action_effect(
        event_id=20, tick=3, entity_id=101, subject_id=201, action_id=1,
        relation_kind=OBJECT_CUSTODY_RELATION_KIND, relation_id=7,
        endogenous=True, success=True, previous_state=(101, 2), resulting_state=(101, 1),
    )
    assert second is not None
    assert owner.candidates(subject_id=201, tick=3) == (second,)
    assert owner.accounting.superseded_candidates == 1
    assert owner.candidates(subject_id=201, tick=6) == ()
    assert owner.accounting.expired_candidates == 1


def test_effect_eligibility_snapshot_clone_preserves_candidates() -> None:
    owner = SubjectVMEffectEligibilityOwner(capacity_per_subject=4, max_age_ticks=2)
    candidate = _observe(owner, event=10, tick=2)
    assert candidate is not None
    clone = owner.clone()
    assert clone.candidates(subject_id=201, tick=3) == (candidate,)
    audit = clone.audit_payload()
    assert audit["delayed_consequence_consumer"] is False
    assert audit["objective_provenance_consumer"] is False
    assert audit["subject_graph_input"] is False
