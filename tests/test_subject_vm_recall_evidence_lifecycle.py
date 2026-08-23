from __future__ import annotations

from dataclasses import replace
from dataclasses import asdict

import numpy as np

from se.policy import Action
from se.runtime.subject_vm_activation import _extend_lifecycle_request_history
from se.subject_vm import (
    SUBJECT_VM_RECALL_REQUEST_CARRY_EVIDENCE_LIFECYCLE_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_EMISSION_GRAPH_TOKEN_SCHEMA,
    SubjectVMObjectiveEventBatch,
    SubjectVMRecallRequestCarryConfig,
    SubjectVMRecallRequestEmissionConfig,
    SubjectVMThoughtEventRecallRequest,
    load_subject_vm_config,
    validate_subject_vm_config,
)
from tests.test_subject_vm_r4_multi_evidence_activation import _append, _runtime


def _enable_lifecycle(runtime, *, capacity: int = 4):
    base = runtime.cfg
    emission = SubjectVMRecallRequestEmissionConfig(
        schema=SUBJECT_VM_RECALL_REQUEST_EMISSION_GRAPH_TOKEN_SCHEMA,
        enabled=True,
        request_token_port=0,
        request_threshold=0.5,
        query_token_ports=(1,),
    )
    carry = SubjectVMRecallRequestCarryConfig(
        schema=SUBJECT_VM_RECALL_REQUEST_CARRY_EVIDENCE_LIFECYCLE_SCHEMA,
        enabled=True,
        max_age_ticks=1,
        exclude_source_event=True,
        exclusion_history_capacity=capacity,
        exclusion_history_cost_units=1,
    )
    recall = replace(
        base.thought_event.recall,
        request_emission=emission,
        request_carry=carry,
    )
    cfg = replace(base, thought_event=replace(base.thought_event, recall=recall))
    validate_subject_vm_config(cfg)
    runtime.cfg = cfg
    runtime.storage.cfg = cfg  # type: ignore[union-attr]
    runtime.thought_event_arena.cfg = cfg  # type: ignore[union-attr]
    return runtime


def _request() -> SubjectVMThoughtEventRecallRequest:
    return SubjectVMThoughtEventRecallRequest(
        query_schema="partial-latent-token-cosine-query-v1",
        request_source="lifecycle-test",
        requested=np.asarray([True]),
        query_tokens=np.asarray([[1.0, 0.0, 0.0, 0.0]], dtype=np.float32),
        query_coordinate_mask=np.asarray([[True, False, False, False]], dtype=bool),
    )


def _objective(runtime, *, tick: int, event_id: int) -> SubjectVMObjectiveEventBatch:
    storage = runtime.storage
    assert storage is not None
    return SubjectVMObjectiveEventBatch(
        tick=tick,
        rows=np.asarray([0], dtype=np.int32),
        event_ids=np.asarray([event_id], dtype=np.uint64),
        entity_ids=storage.owner_entity_id[[0]].copy(),
        subject_ids=storage.owner_subject_id[[0]].copy(),
        action_ids=np.asarray([int(Action.HARVEST)], dtype=np.int16),
        target_subject_ids=np.zeros(1, dtype=np.uint64),
        success=np.zeros(1, dtype=bool),
        failure_reason=np.asarray([""], dtype=object),
        sampled_probability=np.ones(1, dtype=np.float32),
        objective_delta=np.zeros(1, dtype=np.float32),
        resolution_resource_delta=np.zeros((1, 1), dtype=np.float32),
        resolution_internal_resource_delta=np.zeros(1, dtype=np.float32),
        resolution_energy_cost=np.zeros(1, dtype=np.float32),
    )


def _stage(runtime, *, selected_ids: tuple[int, ...], source_event_id: int, tick: int):
    request = _request().normalized(row_count=1, token_width=4)
    arena = runtime.thought_event_arena
    assert arena is not None
    selection = arena.select_multi_evidence_latent_token_query_prior(
        np.asarray([0], dtype=np.int32),
        tick=tick,
        request=request,
        accounting=runtime.thought_event_recall_accounting,
    )
    # The selection is supplied by the shared arena; this assertion keeps the
    # test independent of row density and ensures exact IDs are exercised.
    assert tuple(int(v) for v in selection.multi_event_ids[0] if int(v)) == selected_ids
    runtime.last_normalized_thought_event_recall_request = request
    runtime.last_normalized_thought_event_recall_rows = np.asarray([0], dtype=np.int32)
    runtime.last_thought_event_recall_selection = selection
    runtime.last_emitted_thought_event_recall_request = request
    runtime.last_emitted_thought_event_recall_rows = np.asarray([0], dtype=np.int32)
    runtime._stage_carried_recall_request(
        _objective(runtime, tick=tick, event_id=source_event_id)
    )


def test_lifecycle_selection_excludes_bounded_multi_history() -> None:
    runtime = _enable_lifecycle(_runtime())
    _append(runtime, 100, 2, 1.0)
    _append(runtime, 101, 3, 1.0)
    _append(runtime, 102, 4, 1.0)
    request = _request()
    request = replace(
        request,
        excluded_event_id_history=np.asarray([[101, 100, 0, 0]], dtype=np.uint64),
    )
    selection = runtime.thought_event_arena.select_multi_evidence_latent_token_query_prior(  # type: ignore[union-attr]
        np.asarray([0], dtype=np.int32),
        tick=5,
        request=request,
        accounting=runtime.thought_event_recall_accounting,
    )
    assert selection.multi_event_ids is not None
    assert selection.multi_event_ids.tolist() == [[102, 0]]


def test_ordered_continuation_carries_all_selected_ids_not_only_primary() -> None:
    runtime = _enable_lifecycle(_runtime())
    request = _request()
    selection = type(
        "Selection",
        (),
        {
            "rows": np.asarray([0], dtype=np.int32),
            "selected": np.asarray([True]),
            "event_ids": np.asarray([102], dtype=np.uint64),
            "multi_event_ids": np.asarray([[102, 101]], dtype=np.uint64),
        },
    )()
    continued = _extend_lifecycle_request_history(
        runtime,
        request,
        target_rows=np.asarray([0], dtype=np.int32),
        selection=selection,
    )
    assert continued.excluded_event_id_history.tolist() == [[102, 101, 0, 0]]


def test_lifecycle_config_is_opt_in_and_bounded() -> None:
    runtime = _enable_lifecycle(_runtime(), capacity=4)
    restored = load_subject_vm_config(asdict(runtime.cfg))
    assert restored.thought_event.recall.request_carry == runtime.cfg.thought_event.recall.request_carry
    invalid = replace(
        runtime.cfg,
        thought_event=replace(
            runtime.cfg.thought_event,
            recall=replace(
                runtime.cfg.thought_event.recall,
                request_carry=replace(
                    runtime.cfg.thought_event.recall.request_carry,
                    exclusion_history_capacity=17,
                ),
            ),
        ),
    )
    try:
        validate_subject_vm_config(invalid)
    except ValueError as exc:
        assert "capacity" in str(exc)
    else:
        raise AssertionError("lifecycle history capacity must remain bounded")


def test_lifecycle_carry_preserves_exact_ids_across_row_mapping_and_checkpoint() -> None:
    runtime = _enable_lifecycle(_runtime())
    _append(runtime, 100, 2, 1.0)
    _append(runtime, 101, 3, 1.0)
    _append(runtime, 102, 4, 1.0)
    _stage(runtime, selected_ids=(102, 101), source_event_id=999, tick=5)
    assert runtime.carried_recall_request is not None
    carried = runtime.carried_recall_request
    assert carried.carry_serial == 1
    assert carried.request.excluded_event_id_history.tolist() == [[102, 101, 0, 0]]

    payload = runtime.snapshot_state()
    assert payload is not None
    assert payload["recall_carry_serial"] == 1
    clone = runtime.clone()
    restored = type(runtime).restore(
        runtime.cfg,
        entity_capacity=1,
        payload=payload,
        alive=np.asarray([True]),
        entity_ids=runtime.storage.owner_entity_id.copy(),  # type: ignore[union-attr]
        subject_ids=runtime.storage.owner_subject_id.copy(),  # type: ignore[union-attr]
    )
    assert clone.carried_recall_request is not None
    assert restored.carried_recall_request is not None
    assert clone.carried_recall_request.request.excluded_event_id_history.tolist() == [
        [102, 101, 0, 0]
    ]
    assert restored.carried_recall_request.request.excluded_event_id_history.tolist() == [
        [102, 101, 0, 0]
    ]

    request = runtime.consume_carried_recall_request(
        rows=np.asarray([0], dtype=np.int32),
        entity_ids=runtime.storage.owner_entity_id,  # type: ignore[union-attr]
        subject_ids=runtime.storage.owner_subject_id,  # type: ignore[union-attr]
        tick=6,
        alive=np.asarray([True]),
    )
    assert request is not None
    assert request.excluded_event_ids.tolist() == [999]
    assert request.excluded_event_id_history.tolist() == [[102, 101, 0, 0]]
    selection = runtime.thought_event_arena.select_multi_evidence_latent_token_query_prior(  # type: ignore[union-attr]
        np.asarray([0], dtype=np.int32),
        tick=6,
        request=request,
        accounting=runtime.thought_event_recall_accounting,
    )
    assert selection.multi_event_ids.tolist() == [[100, 0]]

    assert runtime.carried_recall_request is None


def test_lifecycle_owner_fails_closed_on_tick_gap_and_remap_and_records_cost() -> None:
    runtime = _enable_lifecycle(_runtime(), capacity=2)
    _append(runtime, 100, 2, 1.0)
    _append(runtime, 101, 3, 1.0)
    _append(runtime, 102, 4, 1.0)
    _stage(runtime, selected_ids=(102, 101), source_event_id=999, tick=5)
    assert runtime.carried_recall_request is not None
    owners = runtime.storage.owner_entity_id.copy()  # type: ignore[union-attr]
    subjects = runtime.storage.owner_subject_id.copy()  # type: ignore[union-attr]
    assert runtime.consume_carried_recall_request(
        rows=np.asarray([0], dtype=np.int32),
        entity_ids=owners,
        subject_ids=subjects,
        tick=5,
        alive=np.asarray([True]),
    ) is None
    assert runtime.carried_recall_request is not None
    wrong_subjects = subjects.copy()
    wrong_subjects[0] += np.uint64(1000)
    request = runtime.consume_carried_recall_request(
        rows=np.asarray([0], dtype=np.int32),
        entity_ids=owners,
        subject_ids=wrong_subjects,
        tick=6,
        alive=np.asarray([True]),
    )
    assert request is not None and not bool(request.requested[0])
    assert runtime.evidence_lifecycle_accounting.identity_drops == 1

    _stage(runtime, selected_ids=(102, 101), source_event_id=1000, tick=7)
    assert runtime.carried_recall_request is not None
    assert runtime.consume_carried_recall_request(
        rows=np.asarray([0], dtype=np.int32),
        entity_ids=owners,
        subject_ids=subjects,
        tick=9,
        alive=np.asarray([True]),
    ) is None
    assert runtime.carried_recall_request is None
    assert runtime.evidence_lifecycle_accounting.tick_gap_drops >= 1
    assert runtime.evidence_lifecycle_accounting.counted_cost_units > 0


def test_lifecycle_capacity_eviction_is_explicit_and_deterministic() -> None:
    runtime = _enable_lifecycle(_runtime(), capacity=2)
    _append(runtime, 100, 2, 1.0)
    _append(runtime, 101, 3, 1.0)
    _append(runtime, 102, 4, 1.0)
    _stage(runtime, selected_ids=(102, 101), source_event_id=999, tick=5)
    carried = runtime.consume_carried_recall_request(
        rows=np.asarray([0], dtype=np.int32),
        entity_ids=runtime.storage.owner_entity_id,  # type: ignore[union-attr]
        subject_ids=runtime.storage.owner_subject_id,  # type: ignore[union-attr]
        tick=6,
        alive=np.asarray([True]),
    )
    assert carried is not None
    selection = runtime.thought_event_arena.select_multi_evidence_latent_token_query_prior(  # type: ignore[union-attr]
        np.asarray([0], dtype=np.int32),
        tick=6,
        request=carried,
        accounting=runtime.thought_event_recall_accounting,
    )
    assert selection.multi_event_ids.tolist() == [[100, 0]]
    runtime.last_normalized_thought_event_recall_request = carried
    runtime.last_normalized_thought_event_recall_rows = np.asarray([0], dtype=np.int32)
    runtime.last_thought_event_recall_selection = selection
    runtime.last_emitted_thought_event_recall_request = carried
    runtime.last_emitted_thought_event_recall_rows = np.asarray([0], dtype=np.int32)
    runtime._stage_carried_recall_request(_objective(runtime, tick=6, event_id=1000))
    assert runtime.carried_recall_request is not None
    assert runtime.carried_recall_request.request.excluded_event_id_history.tolist() == [
        [101, 100]
    ]
    assert runtime.evidence_lifecycle_accounting.history_evictions == 1
