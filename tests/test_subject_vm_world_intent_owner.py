"""Neutral graph-candidate -> ordinary world-intent owner checks."""
from __future__ import annotations

import numpy as np
from types import SimpleNamespace

from se.execution import (
    ActionResolutionSnapshot,
    materialize_intent_targets,
)
from se.intents import build_intents, empty_resolutions
from se.policy import Action, PolicyDecision
from se.subject_vm.action_candidate import (
    SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
    SubjectVMActionCandidateBatch,
)
from se.subject_vm.config import (
    SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
    SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_DISABLED_SCHEMA,
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
)
from se.runtime.sim import Simulation
from se.runtime.subject_vm_activation import subject_vm_action_potentials


def _decision(*, action: Action, target: int = -1) -> PolicyDecision:
    return PolicyDecision(
        action=np.asarray([int(action)], dtype=np.int16),
        probability=np.ones(1, dtype=np.float32),
        entropy=np.zeros(1, dtype=np.float32),
        direction_x=np.zeros(1, dtype=np.float32),
        direction_y=np.zeros(1, dtype=np.float32),
        selected_partner=np.asarray([target], dtype=np.int32),
        logits=np.zeros((1, len(Action)), dtype=np.float32),
    )


def _candidate(
    *,
    action: Action,
    target_id: int,
    ordinal: int = 2,
    parent_id: int = 0,
    relation: tuple[int, int, int, int, int, int] | None = None,
) -> SubjectVMActionCandidateBatch:
    relation = relation or (-1, 0, 0, 0, 0, 0)
    return SubjectVMActionCandidateBatch(
        schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        rows=np.asarray([0], dtype=np.int32),
        action_ids=np.asarray([int(action)], dtype=np.int16),
        entity_reference_slots=np.asarray([1 if target_id else -1], dtype=np.int16),
        argument_coordinates=np.asarray([[0]], dtype=np.int16),
        argument_values=np.asarray([[0.25]], dtype=np.float32),
        cognition_ordinals=np.asarray([ordinal], dtype=np.int32),
        entity_reference_entity_ids=np.asarray([target_id], dtype=np.uint64),
        objective_item_parent_ids=np.asarray([parent_id], dtype=np.uint64),
        relation_reference_slots=np.asarray([relation[0]], dtype=np.int16),
        relation_reference_event_ids=np.asarray([relation[1]], dtype=np.uint64),
        relation_source_entity_ids=np.asarray([relation[2]], dtype=np.uint64),
        relation_target_entity_ids=np.asarray([relation[3]], dtype=np.uint64),
        relation_source_subject_ids=np.asarray([relation[4]], dtype=np.uint64),
        relation_target_subject_ids=np.asarray([relation[5]], dtype=np.uint64),
    )


def test_parameterized_route_reuses_policy_event_identity_without_hash_collision() -> None:
    # Regression vector for the former provenance-hash namespace: row 0's old
    # parameterized hash exactly equaled row 1's ordinary carrier^tick ID.
    tick = 7
    former_colliding_carrier = 17585515330469843242
    active = np.asarray([0, 1], dtype=np.int32)
    stable_ids = np.asarray([101, former_colliding_carrier], dtype=np.uint64)
    count = active.size
    decision = PolicyDecision(
        action=np.full(count, int(Action.SHARE), dtype=np.int16),
        probability=np.ones(count, dtype=np.float32),
        entropy=np.zeros(count, dtype=np.float32),
        direction_x=np.zeros(count, dtype=np.float32),
        direction_y=np.zeros(count, dtype=np.float32),
        selected_partner=np.full(count, -1, dtype=np.int32),
        logits=np.zeros((count, len(Action)), dtype=np.float32),
    )
    intents = build_intents(
        active,
        stable_ids,
        decision,
        tick,
        parameterized_candidates=_candidate(
            action=Action.SHARE, target_id=0, ordinal=4
        ),
    )

    assert intents.policy_intent_id is not None
    assert bool(intents.candidate_route[0])
    assert not bool(intents.candidate_route[1])
    assert np.all(intents.intent_id == intents.policy_intent_id)
    assert np.all(intents.intent_id != 0)
    assert np.unique(intents.intent_id).size == intents.intent_id.size


def test_action_intent_identity_fails_closed_before_zero_reaches_event_owner() -> None:
    import pytest

    tick = 7
    stable_ids = np.asarray([tick << 32], dtype=np.uint64)
    with pytest.raises(RuntimeError, match="unique and non-zero"):
        build_intents(
            np.asarray([0], dtype=np.int32),
            stable_ids,
            _decision(action=Action.REST),
            tick,
        )


def test_parameterized_route_preserves_canonical_policy_identity() -> None:
    intents = build_intents(
        np.asarray([0, 1], dtype=np.int32),
        np.asarray([101, 202], dtype=np.uint64),
        PolicyDecision(
            action=np.full(2, int(Action.SHARE), dtype=np.int16),
            probability=np.ones(2, dtype=np.float32),
            entropy=np.zeros(2, dtype=np.float32),
            direction_x=np.zeros(2, dtype=np.float32),
            direction_y=np.zeros(2, dtype=np.float32),
            selected_partner=np.full(2, -1, dtype=np.int32),
            logits=np.zeros((2, len(Action)), dtype=np.float32),
        ),
        7,
        parameterized_candidates=_candidate(
            action=Action.SHARE, target_id=0, ordinal=4
        ),
    )

    assert intents.policy_intent_id is not None
    assert np.array_equal(intents.intent_id, intents.policy_intent_id)
    assert np.unique(intents.intent_id).size == 2
    assert np.all(intents.intent_id != 0)


def test_parameterized_candidate_preserves_target_argument_and_ordinal() -> None:
    active = np.asarray([0], dtype=np.int32)
    stable_ids = np.asarray([101, 202, 303], dtype=np.uint64)
    intents = build_intents(
        active,
        stable_ids,
        _decision(action=Action.SHARE, target=1),
        7,
        parameterized_candidates=_candidate(
            action=Action.SHARE, target_id=303, ordinal=4
        ),
    )

    assert intents.candidate_route is not None and bool(intents.candidate_route[0])
    assert int(intents.action[0]) == int(Action.SHARE)
    assert int(intents.target_index[0]) == 2
    assert int(intents.target_entity_id[0]) == 303
    assert intents.argument_coordinates.tolist() == [[0]]
    assert intents.argument_values.tolist() == [[0.25]]
    assert int(intents.cognition_ordinal[0]) == 4
    assert int(intents.intent_id[0]) == int(intents.policy_intent_id[0])


def test_parameterized_candidate_preserves_relation_identity_and_endpoint_subjects() -> None:
    intents = build_intents(
        np.asarray([0], dtype=np.int32),
        np.asarray([101, 202, 303], dtype=np.uint64),
        _decision(action=Action.SHARE, target=2),
        7,
        parameterized_candidates=_candidate(
            action=Action.SHARE,
            target_id=303,
            relation=(0, 9001, 202, 303, 1202, 1303),
        ),
    )
    assert intents.relation_reference_slots.tolist() == [0]
    assert intents.relation_reference_event_ids.tolist() == [9001]
    assert intents.relation_source_entity_ids.tolist() == [202]
    assert intents.relation_target_entity_ids.tolist() == [303]
    assert intents.relation_source_subject_ids.tolist() == [1202]
    assert intents.relation_target_subject_ids.tolist() == [1303]


def test_candidate_action_disagreement_does_not_become_hidden_selector() -> None:
    active = np.asarray([0], dtype=np.int32)
    stable_ids = np.asarray([101, 202], dtype=np.uint64)
    policy = build_intents(
        active,
        stable_ids,
        _decision(action=Action.REST),
        7,
        parameterized_candidates=_candidate(action=Action.SHARE, target_id=202),
    )

    assert not bool(policy.candidate_route[0])
    assert int(policy.action[0]) == int(Action.REST)
    assert int(policy.target_index[0]) == -1
    assert int(policy.candidate_action_id[0]) == int(Action.SHARE)
    assert policy.relation_reference_slots.tolist() == [-1]
    assert policy.relation_reference_event_ids.tolist() == [0]


def test_stale_stable_target_fails_closed_without_owner_fallback() -> None:
    active = np.asarray([0], dtype=np.int32)
    stable_ids = np.asarray([101, 202], dtype=np.uint64)
    intents = build_intents(
        active,
        stable_ids,
        _decision(action=Action.SHARE),
        7,
        parameterized_candidates=_candidate(action=Action.SHARE, target_id=999),
    )
    snapshot = ActionResolutionSnapshot(
        active=active,
        cells=np.asarray([0], dtype=np.int32),
        entity_id=stable_ids,
        alive=np.asarray([True, True]),
        energy=np.asarray([1.0, 1.0], dtype=np.float32),
        fertility=np.asarray([1.0, 1.0], dtype=np.float32),
        primary_subject_id=np.asarray([11, 22], dtype=np.uint64),
        free_slot_count=0,
    )
    materialized = materialize_intent_targets(snapshot, intents)
    assert int(materialized.target_index[0]) == -1
    assert int(materialized.target_entity_id[0]) == 999


def test_world_feedback_fallback_preserves_objective_item_parent_provenance() -> None:
    """Settlement fallback must not erase the exact continuation ancestry."""

    candidate = _candidate(
        action=Action.SHARE,
        target_id=303,
        ordinal=4,
        parent_id=0xABC,
        relation=(0, 9001, 202, 303, 1202, 1303),
    )
    intents = build_intents(
        np.asarray([0], dtype=np.int32),
        np.asarray([101, 202, 303], dtype=np.uint64),
        _decision(action=Action.SHARE, target=2),
        7,
        parameterized_candidates=candidate,
    )
    resolutions = empty_resolutions(intents)
    resolutions.success[0] = True

    class _Runtime:
        cfg = SimpleNamespace(
            activation=SimpleNamespace(
                input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA
            ),
            feedback_ingress=SimpleNamespace(
                candidate_residual_schema=SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA
            )
        )

        def __init__(self) -> None:
            self.last_emitted_action_candidates = candidate
            self._staged_candidate_residuals = None
            self.last_staged_candidate_residuals = None
            self.entity_relation_working_set_enabled = True
            self.feedback_calls = []

        def record_objective_item_feedback(self, **kwargs) -> None:
            self.feedback_calls.append(kwargs)

        def stage_candidate_residuals(self, batch) -> None:
            self._staged_candidate_residuals = batch
            self.last_staged_candidate_residuals = batch

    runtime = _Runtime()
    Simulation._stage_subject_vm_world_candidate_residuals(
        SimpleNamespace(subject_vm=runtime), intents, resolutions
    )

    staged = runtime.last_staged_candidate_residuals
    assert staged is not None
    assert staged.objective_item_parent_ids.tolist() == [0xABC]
    assert staged.relation_reference_event_ids.tolist() == [9001]
    assert staged.relation_source_subject_ids.tolist() == [1202]
    assert staged.relation_target_subject_ids.tolist() == [1303]
    assert len(runtime.feedback_calls) == 1
    assert runtime.feedback_calls[0]["rows"].tolist() == [0]
    assert runtime.feedback_calls[0]["parent_item_ids"].tolist() == [0xABC]
    assert runtime.feedback_calls[0]["event_ids"].tolist() == intents.intent_id.tolist()
    assert runtime.feedback_calls[0]["success"].tolist() == [True]


def test_world_feedback_context_does_not_require_candidate_residual_ingress() -> None:
    candidate = _candidate(
        action=Action.SHARE,
        target_id=303,
        ordinal=4,
        parent_id=0xABC,
    )
    intents = build_intents(
        np.asarray([0], dtype=np.int32),
        np.asarray([101, 202, 303], dtype=np.uint64),
        _decision(action=Action.SHARE, target=2),
        7,
        parameterized_candidates=candidate,
    )
    resolutions = empty_resolutions(intents)

    class _Runtime:
        cfg = SimpleNamespace(
            activation=SimpleNamespace(
                input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA
            ),
            feedback_ingress=SimpleNamespace(
                candidate_residual_schema=SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_DISABLED_SCHEMA
            ),
        )

        def __init__(self) -> None:
            self.last_emitted_action_candidates = candidate
            self._staged_candidate_residuals = None
            self.last_staged_candidate_residuals = None
            self.entity_relation_working_set_enabled = True
            self.feedback_calls = []

        def record_objective_item_feedback(self, **kwargs) -> None:
            self.feedback_calls.append(kwargs)

    runtime = _Runtime()
    Simulation._stage_subject_vm_world_candidate_residuals(
        SimpleNamespace(subject_vm=runtime), intents, resolutions
    )
    assert len(runtime.feedback_calls) == 1
    assert runtime.feedback_calls[0]["parent_item_ids"].tolist() == [0xABC]
    assert runtime.last_staged_candidate_residuals is None


def test_absent_candidate_emission_clears_stale_residual_state() -> None:
    class _Runtime:
        def __init__(self) -> None:
            self.last_emitted_action_candidates = None
            self._staged_candidate_residuals = object()
            self.last_staged_candidate_residuals = object()

        def clear_staged_candidate_residuals(self) -> None:
            self._staged_candidate_residuals = None
            self.last_staged_candidate_residuals = None

    runtime = _Runtime()
    Simulation._stage_subject_vm_world_candidate_residuals(
        SimpleNamespace(subject_vm=runtime), None, None
    )
    assert runtime._staged_candidate_residuals is None
    assert runtime.last_staged_candidate_residuals is None


def test_disabled_parameterization_keeps_legacy_sidecars_absent() -> None:
    intents = build_intents(
        np.asarray([0], dtype=np.int32),
        np.asarray([101, 202], dtype=np.uint64),
        _decision(action=Action.SHARE, target=1),
        7,
    )
    assert intents.target_entity_id is None
    assert intents.argument_coordinates is None
    assert intents.candidate_route is None
    assert intents.policy_intent_id is None


def test_silent_graph_tick_clears_previous_candidate_sidecar() -> None:
    class _Runtime:
        def __init__(self) -> None:
            self.last_emitted_action_candidates = object()
            self.last_emission_credit_snapshots = object()
            self.cleared_staged = False

        def advance_interaction_event_reception(self, **_kwargs):
            return None

        def advance_thought_events(self, *_args, **_kwargs):
            return None

        def clear_recall_physical_cost_batch(self):
            return None

        def has_expressed_graph(self, _active):
            return False

        def clear_staged_candidate_residuals(self):
            self.cleared_staged = True

    runtime = _Runtime()
    simulation = SimpleNamespace(
        subject_vm=runtime,
        tick=3,
        entities=SimpleNamespace(
            alive=np.asarray([True]),
            entity_id=np.asarray([101], dtype=np.uint64),
            primary_subject_id=np.asarray([11], dtype=np.uint64),
        ),
        _stage_subject_vm_activation_contribution_trace=lambda _batch: None,
    )
    result = subject_vm_action_potentials(
        simulation,
        np.asarray([0], dtype=np.int32),
        np.asarray([1.0], dtype=np.float32),
        np.zeros((1, 4), dtype=np.float32),
        SimpleNamespace(),
    )
    assert result is None
    assert runtime.last_emitted_action_candidates is None
    assert runtime.last_emission_credit_snapshots is None
    assert runtime.cleared_staged
