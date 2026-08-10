from __future__ import annotations

from dataclasses import fields

from se.subjects.object_interaction_event import (
    ReceivedObjectInteractionEventBatch,
    interaction_event_audit_payload,
)


def test_interaction_event_schema_excludes_privileged_consequence_fields() -> None:
    names={f.name for f in fields(ReceivedObjectInteractionEventBatch)}
    forbidden={
        'requester_id','requester_entity_id','requester_subject_id','requested_amount',
        'failure_reason','requester_integrity_damage','conditioning_custody_event_id',
        'conditioning_custody_event_tick','conditioning_actor_subject_id','action_id','reward','value','fitness',
    }
    assert names.isdisjoint(forbidden)
    audit=interaction_event_audit_payload()
    assert audit['relation_id_subject_visible'] is False
    assert audit['conditioning_custody_event_identity_carrier'] is False
    assert audit['requester_integrity_damage_carrier'] is False
    assert audit['reward_value_fitness_carrier'] is False
    assert audit['subject_graph_consumer'] is False
    assert audit['modulation_or_live_write'] is False


def test_empty_interaction_event_batch_is_canonical() -> None:
    batch=ReceivedObjectInteractionEventBatch.empty(4)
    assert batch.size == 0
    assert batch.carrier_values.shape == (0,2)
