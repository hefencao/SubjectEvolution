from __future__ import annotations

from dataclasses import replace
import numpy as np

import se.runtime.subject_vm_activation as activation_adapter
from se.subject_vm import (
    SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_RELATION_CONTEXT_INPUT_PORT_SCHEMA,
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_FEATURE_WIDTH,
    SubjectVMCognitionOperationBatch,
    build_objective_input_ports,
    SubjectVMEntityRelationWorkingSetOwner,
    derive_action_candidates,
    evaluate_action_candidates,
    subject_vm_input_port_names,
    subject_vm_input_port_width,
    validate_subject_vm_config,
)
from tests.test_subject_vm_entity_relation_working_set import _r2_config
from tests.test_subject_vm_neutral_cognition_item_persistence import (
    _objective_config,
    _integration_fixture,
    _refresh_owner,
)


ROWS = np.asarray([0], dtype=np.int32)
ALIVE = np.asarray([True, True, True], dtype=bool)
ENTITY_IDS = np.asarray([101, 201, 301], dtype=np.uint64)
SUBJECT_IDS = np.asarray([1101, 1201, 1301], dtype=np.uint64)


def _relation_owner(*, relation_capacity: int = 2, item_capacity: int = 1):
    owner = SubjectVMEntityRelationWorkingSetOwner(
        entity_capacity=3,
        relation_capacity=relation_capacity,
        retention_ticks=5,
        row_capacity=1,
        objective_item_capacity=item_capacity,
    )
    owner.initialize_rows(ROWS, ENTITY_IDS[:1], SUBJECT_IDS[:1])
    owner.refresh_observations(
        rows=ROWS,
        owner_entity_ids=ENTITY_IDS[:1],
        owner_subject_ids=SUBJECT_IDS[:1],
        owner_energy_ratio=np.asarray([0.2], dtype=np.float32),
        observed_entity_ids=np.asarray([[201, 301]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[0.4, 0.7]], dtype=np.float32),
        observed_mask=np.ones((1, 2), dtype=bool),
        alive=ALIVE,
        world_entity_ids=ENTITY_IDS,
        world_subject_ids=SUBJECT_IDS,
        tick=1,
    )
    owner.record_relation_references(
        rows=ROWS,
        event_ids=np.asarray([7001], dtype=np.uint64),
        event_ticks=np.asarray([1], dtype=np.int64),
        source_entity_ids=np.asarray([201], dtype=np.uint64),
        target_entity_ids=np.asarray([301], dtype=np.uint64),
        present=np.ones(1, dtype=bool),
        tick=1,
    )
    if relation_capacity > 1:
        owner.record_relation_references(
            rows=ROWS,
            event_ids=np.asarray([7002], dtype=np.uint64),
            event_ticks=np.asarray([1], dtype=np.int64),
            source_entity_ids=np.asarray([301], dtype=np.uint64),
            target_entity_ids=np.asarray([201], dtype=np.uint64),
            present=np.ones(1, dtype=bool),
            tick=1,
        )
    return owner


def _emit_item(owner, *, relation_slot: int = -1, relation_event_id: int = 0):
    coordinates = np.full(
        (1, SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH), -1, dtype=np.int16
    )
    values = np.zeros_like(coordinates, dtype=np.float32)
    kwargs = {}
    if relation_slot >= 0 or relation_event_id != 0:
        kwargs = {
            "relation_reference_slots": np.asarray([relation_slot], dtype=np.int16),
            "relation_reference_event_ids": np.asarray(
                [relation_event_id], dtype=np.uint64
            ),
        }
    owner.record_objective_items(
        rows=ROWS,
        item_ids=np.zeros(1, dtype=np.uint64),
        parent_item_ids=np.zeros(1, dtype=np.uint64),
        item_kinds=np.zeros(1, dtype=np.int16),
        target_entity_ids=np.asarray([201], dtype=np.uint64),
        target_subject_ids=np.asarray([1201], dtype=np.uint64),
        present=np.ones(1, dtype=bool),
        feasible=np.asarray([False], dtype=bool),
        residuals=np.asarray([-0.25], dtype=np.float32),
        action_ids=np.asarray([2], dtype=np.int16),
        argument_coordinates=coordinates,
        argument_values=values,
        cognition_ordinals=np.asarray([1], dtype=np.int32),
        alive=ALIVE,
        world_entity_ids=ENTITY_IDS,
        world_subject_ids=SUBJECT_IDS,
        tick=1,
        **kwargs,
    )


def test_relation_context_schema_is_cumulative_and_old_widths_are_unchanged():
    base = _r2_config().activation
    relation = replace(
        base,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_RELATION_CONTEXT_INPUT_PORT_SCHEMA,
        relation_reference_capacity=2,
        relation_reference_token_ports=(3, 4),
        objective_item_capacity=2,
        objective_item_reference_token_ports=(5, 6),
    )
    validate_subject_vm_config(replace(_r2_config(), activation=relation))
    assert subject_vm_input_port_width(relation) == 50 + 2 * (
        4 + 3 + 2 + SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_FEATURE_WIDTH + 2
    )
    names = subject_vm_input_port_names(relation)
    assert names[-2:] == (
        "objective-item-1-relation-reference-slot-0",
        "objective-item-1-relation-reference-slot-1",
    )
    assert subject_vm_input_port_width(base) == 42


def test_relation_slot_context_distinguishes_same_neutral_item_and_no_relation_is_zero():
    first = _relation_owner()
    second = _relation_owner()
    _emit_item(first, relation_slot=0, relation_event_id=7001)
    _emit_item(second, relation_slot=1, relation_event_id=7002)
    first_view = first.view(ROWS, tick=1).normalized()
    second_view = second.view(ROWS, tick=1).normalized()

    np.testing.assert_allclose(
        first_view.neural_objective_item_values(),
        second_view.neural_objective_item_values(),
    )
    first_features = first_view.neural_objective_item_values(
        include_relation_context=True
    ).reshape(1, 1, -1)[0, 0]
    second_features = second_view.neural_objective_item_values(
        include_relation_context=True
    ).reshape(1, 1, -1)[0, 0]
    np.testing.assert_allclose(first_features[:4], second_features[:4])
    np.testing.assert_array_equal(first_features[4:], [1.0, 0.0])
    np.testing.assert_array_equal(second_features[4:], [0.0, 1.0])

    no_relation = _relation_owner()
    _emit_item(no_relation)
    no_relation_features = no_relation.view(ROWS, tick=1).normalized().neural_objective_item_values(
        include_relation_context=True
    )
    np.testing.assert_array_equal(no_relation_features.reshape(1, 1, -1)[0, 0, 4:], 0.0)


def test_relation_event_mismatch_and_out_of_range_address_fail_closed():
    owner = _relation_owner()
    _emit_item(owner, relation_slot=0, relation_event_id=7001)
    view = owner.view(ROWS, tick=1).normalized()

    mismatched = replace(
        view,
        objective_item_relation_event_ids=np.asarray([[9999]], dtype=np.uint64),
    )
    mismatch_features = mismatched.neural_objective_item_values(
        include_relation_context=True
    )
    np.testing.assert_array_equal(mismatch_features.reshape(1, 1, -1)[0, 0, 4:], 0.0)

    out_of_range = replace(
        view,
        objective_item_relation_reference_slots=np.asarray([[99]], dtype=np.int16),
    )
    out_of_range_features = out_of_range.neural_objective_item_values(
        include_relation_context=True
    )
    np.testing.assert_array_equal(
        out_of_range_features.reshape(1, 1, -1)[0, 0, 4:], 0.0
    )


def test_relation_eviction_clears_bound_item_and_snapshot_clone_preserves_live_binding():
    owner = _relation_owner(relation_capacity=1)
    _emit_item(owner, relation_slot=0, relation_event_id=7001)
    snapshot = owner.clone()
    original = owner.view(ROWS, tick=1).normalized()
    cloned = snapshot.view(ROWS, tick=1).normalized()
    np.testing.assert_array_equal(
        original.objective_item_relation_event_ids,
        cloned.objective_item_relation_event_ids,
    )
    np.testing.assert_allclose(
        original.neural_objective_item_values(include_relation_context=True),
        cloned.neural_objective_item_values(include_relation_context=True),
    )

    owner.record_relation_references(
        rows=ROWS,
        event_ids=np.asarray([7002], dtype=np.uint64),
        event_ticks=np.asarray([2], dtype=np.int64),
        source_entity_ids=np.asarray([201], dtype=np.uint64),
        target_entity_ids=np.asarray([301], dtype=np.uint64),
        present=np.ones(1, dtype=bool),
        tick=2,
    )
    evicted = owner.view(ROWS, tick=2).normalized()
    assert evicted.objective_item_relation_reference_slots.tolist() == [[-1]]
    assert evicted.objective_item_relation_event_ids.tolist() == [[0]]
    np.testing.assert_array_equal(
        evicted.neural_objective_item_values(include_relation_context=True).reshape(
            1, 1, -1
        )[0, 0, 4:],
        0.0,
    )
    assert owner.accounting.objective_item_relation_drops == 1


def test_candidate_route_relation_sidecar_reaches_objective_item_owner():
    cfg = _objective_config()
    runtime, simulation, _information, rows = _integration_fixture(cfg)
    _refresh_owner(runtime, simulation, rows)
    owner = runtime.entity_relation_working_set_owner
    assert owner is not None
    owner.record_relation_references(
        rows=rows,
        event_ids=np.asarray([9001], dtype=np.uint64),
        event_ticks=np.asarray([1], dtype=np.int64),
        source_entity_ids=np.asarray([101], dtype=np.uint64),
        target_entity_ids=np.asarray([201], dtype=np.uint64),
        present=np.ones(1, dtype=bool),
        tick=1,
    )
    tokens = np.zeros((1, 24), dtype=np.float32)
    tokens[0, 8] = 1.0
    tokens[0, 16] = 0.5
    operation = SubjectVMCognitionOperationBatch(
        schema=SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
        operation_source="relation-sidecar-candidate-test",
        tick=1,
        rows=rows,
        cognition_ordinals=np.asarray([1], dtype=np.uint8),
        emitted=np.ones(1, dtype=bool),
        operation_tokens=tokens,
        query_coordinate_mask=np.pad(
            np.asarray([[True]], dtype=bool), ((0, 0), (20, 3)), constant_values=False
        ),
        relation_reference_slots=np.asarray([0], dtype=np.int16),
        relation_reference_event_ids=np.asarray([9001], dtype=np.uint64),
        relation_source_entity_ids=np.asarray([101], dtype=np.uint64),
        relation_target_entity_ids=np.asarray([201], dtype=np.uint64),
        relation_source_subject_ids=np.asarray([1101], dtype=np.uint64),
        relation_target_subject_ids=np.asarray([1201], dtype=np.uint64),
    )
    normalized_operation = operation.normalized(row_count=1, token_width=24)
    candidates, _ = derive_action_candidates(
        operation_tokens=normalized_operation.operation_tokens,
        emitted=normalized_operation.emitted,
        action_ports=tuple(range(8, 16)),
        argument_ports=(16, 17, 18),
        rows=normalized_operation.rows,
        cognition_ordinals=normalized_operation.cognition_ordinals,
        relation_reference_slots=normalized_operation.relation_reference_slots,
        relation_reference_event_ids=normalized_operation.relation_reference_event_ids,
        relation_source_entity_ids=normalized_operation.relation_source_entity_ids,
        relation_target_entity_ids=normalized_operation.relation_target_entity_ids,
        relation_source_subject_ids=normalized_operation.relation_source_subject_ids,
        relation_target_subject_ids=normalized_operation.relation_target_subject_ids,
    )
    assert candidates is not None
    evaluated = evaluate_action_candidates(
        candidates, supply=np.asarray([0.0]), demand=np.asarray([0.5])
    )
    activation_adapter._record_objective_item_operations(
        simulation,
        operation=normalized_operation,
        evaluated=evaluated,
        candidates=candidates,
    )
    retained = owner.view(rows, tick=1).normalized()
    active = np.flatnonzero(retained.objective_item_valid[0])
    assert active.size == 1
    slot = int(active[0])
    assert int(retained.objective_item_relation_reference_slots[0, slot]) == 0
    assert int(retained.objective_item_relation_event_ids[0, slot]) == 9001



def _context_feedback_activation(schema: str):
    base = _r2_config()
    activation = replace(
        base.activation,
        input_port_schema=schema,
        relation_reference_capacity=2,
        relation_reference_token_ports=(3, 4),
        objective_item_capacity=1,
        objective_item_reference_token_ports=(5,),
    )
    cfg = replace(base, activation=activation)
    validate_subject_vm_config(cfg)
    return cfg, activation


def _input_ports_for_view(activation, view):
    return build_objective_input_ports(
        energy=np.asarray([1.0], dtype=np.float32),
        max_energy=1.0,
        integrity=np.asarray([1.0], dtype=np.float32),
        fertility=np.asarray([1.0], dtype=np.float32),
        local_resources=np.zeros((1, 4), dtype=np.float32),
        resource_capacity=(1.0, 1.0, 1.0, 1.0),
        signals=np.zeros((1, 3), dtype=np.float32),
        uncertainty=np.zeros((1, 3), dtype=np.float32),
        retained_policy_state=np.zeros((1, 4), dtype=np.float32),
        activation_config=activation,
        entity_relation_working_set=view,
    )


def _view_with_world_feedback(success: bool):
    owner = _relation_owner(relation_capacity=2, item_capacity=1)
    _emit_item(owner, relation_slot=0, relation_event_id=7001)
    before = owner.view(ROWS, tick=1).normalized()
    item_id = int(before.objective_item_identity[0, 0])
    owner.record_objective_item_feedback(
        rows=ROWS,
        parent_item_ids=np.asarray([item_id], dtype=np.uint64),
        event_ids=np.asarray([9001], dtype=np.uint64),
        success=np.asarray([success], dtype=bool),
        tick=2,
    )
    return owner.view(ROWS, tick=2).normalized()


def test_context_feedback_schema_is_strict_cumulative_superset_of_relation_context() -> None:
    _, old_relation = _context_feedback_activation(
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_RELATION_CONTEXT_INPUT_PORT_SCHEMA
    )
    _, combined = _context_feedback_activation(
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_INPUT_PORT_SCHEMA
    )
    # One ObjectiveItem gains exactly the existing three neutral world-feedback
    # features; all existing rich context fields retain their order after it.
    assert subject_vm_input_port_width(combined) == subject_vm_input_port_width(old_relation) + 3
    old_names = subject_vm_input_port_names(old_relation)
    new_names = subject_vm_input_port_names(combined)
    feedback_names = (
        "objective-item-0-world-feedback-present",
        "objective-item-0-world-feedback-success",
        "objective-item-0-world-feedback-age-fraction",
    )
    start = new_names.index(feedback_names[0])
    assert new_names[start : start + 3] == feedback_names
    old_objective_start = old_names.index("objective-item-0-item-present")
    new_objective_start = new_names.index("objective-item-0-item-present")
    assert old_names[:old_objective_start] == new_names[:new_objective_start]
    assert (
        new_names[new_objective_start:start]
        + new_names[start + 3 :]
        == old_names[old_objective_start:]
    )


def test_context_feedback_schema_exposes_exact_world_result_without_changing_rich_context() -> None:
    failed = _view_with_world_feedback(False)
    succeeded = _view_with_world_feedback(True)
    _, old_relation = _context_feedback_activation(
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_RELATION_CONTEXT_INPUT_PORT_SCHEMA
    )
    _, combined = _context_feedback_activation(
        SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CONTEXT_FEEDBACK_INPUT_PORT_SCHEMA
    )

    # Legacy rich schema remains byte-exact: this engineering unit must not
    # silently alter any previously frozen input ABI.
    old_failed = _input_ports_for_view(old_relation, failed)
    old_succeeded = _input_ports_for_view(old_relation, succeeded)
    np.testing.assert_array_equal(old_failed, old_succeeded)

    new_failed = _input_ports_for_view(combined, failed)
    new_succeeded = _input_ports_for_view(combined, succeeded)
    names = subject_vm_input_port_names(combined)
    changed = np.flatnonzero(new_failed[0] != new_succeeded[0])
    assert changed.tolist() == [names.index("objective-item-0-world-feedback-success")]
    assert new_failed[0, changed[0]] == 0.0
    assert new_succeeded[0, changed[0]] == 1.0
