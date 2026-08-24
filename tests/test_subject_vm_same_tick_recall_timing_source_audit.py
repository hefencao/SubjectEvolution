from __future__ import annotations

import inspect

import numpy as np

from se.runtime.subject_vm_activation import subject_vm_action_potentials
from se.subject_vm import SubjectVMThoughtEventRecallRequest
from se.subject_vm.runtime import SubjectVMRuntime
from se.subject_vm.thought_event import (
    SubjectVMThoughtEventAccounting,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventRecallAccounting,
    make_internal_thought_event_ids,
)
from tests.test_subject_vm_pred_qc0_cross_tick_query_carry import _prepared
from tests.test_subject_vm_r4_multi_evidence_activation import _runtime


def _request() -> SubjectVMThoughtEventRecallRequest:
    return SubjectVMThoughtEventRecallRequest(
        query_schema="partial-latent-token-cosine-query-v1",
        request_source="same-tick-timing-audit",
        requested=np.asarray([True]),
        query_tokens=np.asarray([[1.0, 0.0, 0.0, 0.0]], dtype=np.float32),
        query_coordinate_mask=np.asarray([[True, False, False, False]], dtype=bool),
    )


def test_current_observation_recall_and_activation_are_source_ordered() -> None:
    ingress = inspect.getsource(subject_vm_action_potentials)
    assert ingress.index("inputs = build_objective_input_ports(") < ingress.index(
        "carried_recall_request = runtime.consume_carried_recall_request("
    ) < ingress.index("result = runtime.activate(")

    activation = inspect.getsource(SubjectVMRuntime.activate)
    selector = min(
        activation.index("select_latent_token_query_prior("),
        activation.index("select_multi_evidence_latent_token_query_prior("),
    )
    assert selector < activation.index("read_latest_objective_feedback(")
    assert activation.index("read_latest_objective_feedback(") < activation.index(
        "result = execute_activation("
    )


def test_enabled_recall_is_frozen_to_one_tick_strict_prior() -> None:
    from se.subject_vm import config as subject_vm_config
    from se.subject_vm.thought_event import SubjectVMThoughtEventArena

    validation = inspect.getsource(subject_vm_config._validate_thought_event_recall)
    selector = inspect.getsource(SubjectVMThoughtEventArena.select_latent_token_query_prior)
    assert "cfg.min_age_ticks != 1" in validation
    assert "latest_allowed_tick = now - int(recall_cfg.min_age_ticks)" in selector
    assert "self.event_tick[row] <= np.int64(latest_allowed_tick)" in selector


def test_same_tick_internal_thought_event_is_not_recalled_until_next_tick() -> None:
    runtime = _runtime()
    arena = runtime.thought_event_arena
    assert arena is not None
    event_id = int(
        make_internal_thought_event_ids(
            np.asarray([11], dtype=np.uint64), tick=7, cognition_ordinal=1
        )[0]
    )
    arena.append(
        SubjectVMThoughtEventAppendBatch(
            tick=7,
            rows=np.asarray([0], dtype=np.int32),
            event_ids=np.asarray([event_id], dtype=np.uint64),
            entity_ids=np.asarray([11], dtype=np.uint64),
            subject_ids=np.asarray([21], dtype=np.uint64),
            emitted=np.asarray([True]),
            tokens=np.asarray([[1.0, 0.0, 0.0, 0.0]], dtype=np.float32),
            parent_count=np.asarray([0], dtype=np.uint8),
            parent_event_ids=np.zeros((1, 2), dtype=np.uint64),
            parent_weights=np.zeros((1, 2), dtype=np.float32),
            cognition_ordinals=np.asarray([1], dtype=np.uint8),
        ),
        owner_entity_ids=np.asarray([11], dtype=np.uint64),
        owner_subject_ids=np.asarray([21], dtype=np.uint64),
        accounting=SubjectVMThoughtEventAccounting(),
    )
    same_tick = arena.select_latent_token_query_prior(
        np.asarray([0], dtype=np.int32),
        tick=7,
        request=_request(),
        accounting=SubjectVMThoughtEventRecallAccounting(),
    )
    assert not bool(same_tick.selected[0])
    assert int(same_tick.event_ids[0]) == 0

    next_tick = arena.select_latent_token_query_prior(
        np.asarray([0], dtype=np.int32),
        tick=8,
        request=_request(),
        accounting=SubjectVMThoughtEventRecallAccounting(),
    )
    assert bool(next_tick.selected[0])
    assert int(next_tick.event_ids[0]) == event_id


def test_recall_carry_stages_after_commit_and_consumes_once_on_next_tick() -> None:
    commit = inspect.getsource(SubjectVMRuntime.commit_objective_events)
    internal_commit = inspect.getsource(SubjectVMRuntime.commit_internal_thought_events)
    event_commit = commit.index("self.thought_event_arena.append(")
    carry_stage = commit.index("self._stage_carried_recall_request(batch)")
    assert event_commit < carry_stage < commit.index("self._pending_thought_tokens = None")
    assert "_stage_carried_recall_request" not in internal_commit

    params, runtime, fixture, source_ids = _prepared(seed=71509)
    assert runtime.carried_recall_request is not None
    owners = runtime.storage.owner_entity_id  # type: ignore[union-attr]
    subjects = runtime.storage.owner_subject_id  # type: ignore[union-attr]

    assert runtime.consume_carried_recall_request(
        rows=fixture["rows"],
        entity_ids=owners,
        subject_ids=subjects,
        tick=params.activation_tick,
    ) is None
    assert runtime.carried_recall_request is not None

    carried = runtime.consume_carried_recall_request(
        rows=fixture["rows"],
        entity_ids=owners,
        subject_ids=subjects,
        tick=params.activation_tick + 1,
    )
    assert carried is not None
    assert np.array_equal(carried.excluded_event_ids, source_ids)
    assert runtime.carried_recall_request is None
    assert runtime.consume_carried_recall_request(
        rows=fixture["rows"],
        entity_ids=owners,
        subject_ids=subjects,
        tick=params.activation_tick + 1,
    ) is None


def test_carry_source_exclusion_and_age_guards_are_explicit() -> None:
    source = inspect.getsource(SubjectVMRuntime.consume_carried_recall_request)
    assert source.index("if age <= 0:") < source.index(
        "self.carried_recall_request = None"
    )
    assert "if age > int(carry_cfg.max_age_ticks):" in source
    assert "excluded[target_index] = normalized.source_event_ids[source_index]" in source
    assert "index_by_owner" in source and "ambiguous_owner_keys" in source
