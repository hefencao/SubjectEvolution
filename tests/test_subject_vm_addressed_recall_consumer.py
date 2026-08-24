from __future__ import annotations

from dataclasses import replace

import numpy as np

from se.experiments import subject_vm_prediction_query_emission as qe0
from se.subject_vm import (
    SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
    SubjectVMCognitionOperationBatch,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventRecallRequest,
)
from se.subject_vm.recall_request import SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA
from se.subject_vm.thought_event import SubjectVMThoughtEventAccounting


def _runtime_with_addressed_history():
    runtime = qe0._runtime(qe0.Parameters())
    arena = runtime.thought_event_arena
    storage = runtime.storage
    assert arena is not None and storage is not None
    for tick, event_id, token in (
        (14, 801, [1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]),
        (15, 802, [1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]),
    ):
        arena.append(
            SubjectVMThoughtEventAppendBatch(
                tick=tick,
                rows=np.asarray([0], dtype=np.int32),
                event_ids=np.asarray([event_id], dtype=np.uint64),
                entity_ids=storage.owner_entity_id[:1].copy(),
                subject_ids=storage.owner_subject_id[:1].copy(),
                emitted=np.asarray([True], dtype=bool),
                tokens=np.asarray([token], dtype=np.float32),
                parent_count=np.asarray([0], dtype=np.uint8),
                parent_event_ids=np.zeros((1, arena.max_parent_count), dtype=np.uint64),
                parent_weights=np.zeros((1, arena.max_parent_count), dtype=np.float32),
                address_keys=np.zeros((1, arena.address_width), dtype=np.float32),
            ),
            owner_entity_ids=storage.owner_entity_id,
            owner_subject_ids=storage.owner_subject_id,
            accounting=SubjectVMThoughtEventAccounting(),
        )
    arena.tag_event_entities(0, 801, [9901])
    arena.tag_event_relations(
        0,
        802,
        relation_event_ids=[8802],
        relation_event_ticks=[15],
        source_entity_ids=[int(storage.owner_entity_id[0])],
        target_entity_ids=[9901],
        source_subject_ids=[int(storage.owner_subject_id[0])],
        target_subject_ids=[9902],
    )
    return runtime


def _request(**addresses) -> SubjectVMThoughtEventRecallRequest:
    return SubjectVMThoughtEventRecallRequest(
        query_schema=SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
        request_source="address-consumer-test",
        requested=np.asarray([True], dtype=bool),
        query_tokens=np.asarray([[1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]], dtype=np.float32),
        query_coordinate_mask=np.asarray([[True, False, False, False, False, False, False, False]], dtype=bool),
        **addresses,
    )


def test_addressed_operation_retains_structural_sidecars_only_when_opted_in() -> None:
    operation = SubjectVMCognitionOperationBatch(
        schema=SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
        operation_source="addressed-test",
        tick=16,
        rows=np.asarray([0], dtype=np.int32),
        cognition_ordinals=np.asarray([1], dtype=np.uint8),
        emitted=np.asarray([True], dtype=bool),
        operation_tokens=np.asarray([[1.0, 0.0]], dtype=np.float32),
        query_coordinate_mask=np.asarray([[True, False]], dtype=bool),
        entity_reference_slots=np.asarray([1], dtype=np.int16),
        entity_reference_entity_ids=np.asarray([9901], dtype=np.uint64),
        entity_reference_subject_ids=np.asarray([9902], dtype=np.uint64),
        relation_reference_slots=np.asarray([0], dtype=np.int16),
        relation_reference_event_ids=np.asarray([8802], dtype=np.uint64),
        relation_source_entity_ids=np.asarray([1], dtype=np.uint64),
        relation_target_entity_ids=np.asarray([9901], dtype=np.uint64),
        relation_source_subject_ids=np.asarray([2], dtype=np.uint64),
        relation_target_subject_ids=np.asarray([9902], dtype=np.uint64),
    )
    legacy = operation.as_recall_request()
    addressed = operation.as_recall_request(include_structural_references=True)
    assert not np.any(legacy.address_entity_ids)
    assert addressed.address_entity_ids.tolist() == [9901]
    assert addressed.address_relation_event_ids.tolist() == [8802]


def test_entity_and_relation_addresses_filter_the_same_strict_prior_event() -> None:
    runtime = _runtime_with_addressed_history()
    arena = runtime.thought_event_arena
    assert arena is not None
    accounting = runtime.thought_event_recall_accounting
    entity = arena.select_latent_token_query_prior(
        np.asarray([0], dtype=np.int32), tick=17,
        request=_request(address_entity_ids=np.asarray([9901], dtype=np.uint64), address_entity_subject_ids=np.asarray([9902], dtype=np.uint64)),
        accounting=accounting,
    )
    relation = arena.select_latent_token_query_prior(
        np.asarray([0], dtype=np.int32), tick=17,
        request=_request(address_relation_event_ids=np.asarray([8802], dtype=np.uint64)),
        accounting=accounting,
    )
    intersection = arena.select_latent_token_query_prior(
        np.asarray([0], dtype=np.int32), tick=17,
        request=_request(
            address_entity_ids=np.asarray([9901], dtype=np.uint64),
            address_entity_subject_ids=np.asarray([9902], dtype=np.uint64),
            address_relation_event_ids=np.asarray([8802], dtype=np.uint64),
        ),
        accounting=accounting,
    )
    assert entity.event_ids.tolist() == [801]
    assert relation.event_ids.tolist() == [802]
    assert intersection.event_ids.tolist() == [0]


def test_unresolved_address_fails_closed_in_single_and_multi_evidence_recall() -> None:
    runtime = _runtime_with_addressed_history()
    arena = runtime.thought_event_arena
    assert arena is not None
    request = _request(address_invalid=np.asarray([True], dtype=bool))
    single = arena.select_latent_token_query_prior(
        np.asarray([0], dtype=np.int32), tick=17, request=request,
        accounting=runtime.thought_event_recall_accounting,
    )
    multi_cfg = replace(
        runtime.cfg,
        thought_event=replace(
            runtime.cfg.thought_event,
            recall=replace(
                runtime.cfg.thought_event.recall,
                schema=SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
                multi_evidence_max_results=4,
            ),
        ),
    )
    runtime.cfg = multi_cfg
    arena.cfg = multi_cfg
    multi = arena.select_multi_evidence_latent_token_query_prior(
        np.asarray([0], dtype=np.int32), tick=17, request=request,
        accounting=runtime.thought_event_recall_accounting,
    )
    assert single.event_ids.tolist() == [0]
    assert multi.multi_event_ids is not None
    assert multi.multi_event_ids.tolist() == [[0, 0, 0, 0]]
