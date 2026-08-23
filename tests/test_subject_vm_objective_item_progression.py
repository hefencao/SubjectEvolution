from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from se.subject_vm import (
    SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH,
    SubjectVMCognitionOperationBatch,
    SubjectVMEntityRelationWorkingSetOwner,
    SubjectVMRuntime,
    bind_operation_references,
    build_objective_input_ports,
    subject_vm_input_port_names,
    subject_vm_input_port_width,
    validate_subject_vm_config,
)
from tests.test_subject_vm_entity_relation_working_set import _r2_config
from tests.test_subject_vm_candidate_result_persistence import (
    _integration_config,
    _integration_fixture,
    _run_integration_tick,
)


ALIVE = np.asarray([True, True, True, False], dtype=bool)
ENTITY_IDS = np.asarray([101, 201, 301, 0], dtype=np.uint64)
SUBJECT_IDS = np.asarray([1101, 1201, 1301, 0], dtype=np.uint64)
ROWS = np.asarray([0], dtype=np.int32)


def _owner(*, capacity: int = 4, retention: int = 4) -> SubjectVMEntityRelationWorkingSetOwner:
    owner = SubjectVMEntityRelationWorkingSetOwner(
        entity_capacity=3,
        relation_capacity=1,
        retention_ticks=retention,
        row_capacity=4,
        objective_item_capacity=capacity,
    )
    owner.initialize_rows(ROWS, ENTITY_IDS[:1], SUBJECT_IDS[:1])
    owner.refresh_observations(
        rows=ROWS,
        owner_entity_ids=ENTITY_IDS[:1],
        owner_subject_ids=SUBJECT_IDS[:1],
        owner_energy_ratio=np.asarray([0.2], dtype=np.float32),
        observed_entity_ids=np.zeros((1, 1), dtype=np.uint64),
        observed_energy_ratio=np.zeros((1, 1), dtype=np.float32),
        observed_mask=np.zeros((1, 1), dtype=bool),
        alive=ALIVE,
        world_entity_ids=ENTITY_IDS,
        world_subject_ids=SUBJECT_IDS,
        tick=1,
    )
    return owner


def _emit(
    owner: SubjectVMEntityRelationWorkingSetOwner,
    *,
    target: int = 0,
    target_subject: int = 0,
    feasible: bool = False,
    residual: float = -0.2,
    ordinal: int = 1,
    item_id: int = 0,
    parent_id: int = 0,
    action_id: int = 6,
    tick: int = 1,
) -> None:
    coordinates = np.full(
        (1, SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH), -1, dtype=np.int16
    )
    values = np.zeros_like(coordinates, dtype=np.float32)
    coordinates[0, 0] = 0
    values[0, 0] = 0.5
    owner.record_objective_items(
        rows=ROWS,
        item_ids=np.asarray([item_id], dtype=np.uint64),
        parent_item_ids=np.asarray([parent_id], dtype=np.uint64),
        item_kinds=np.asarray([0], dtype=np.int16),
        target_entity_ids=np.asarray([target], dtype=np.uint64),
        target_subject_ids=np.asarray([target_subject], dtype=np.uint64),
        present=np.asarray([True], dtype=bool),
        feasible=np.asarray([feasible], dtype=bool),
        residuals=np.asarray([residual], dtype=np.float32),
        action_ids=np.asarray([action_id], dtype=np.int16),
        argument_coordinates=coordinates,
        argument_values=values,
        cognition_ordinals=np.asarray([ordinal], dtype=np.int32),
        alive=ALIVE,
        world_entity_ids=ENTITY_IDS,
        world_subject_ids=SUBJECT_IDS,
        tick=tick,
    )


def test_objective_items_coexist_in_emission_order_and_neural_values_are_neutral() -> None:
    owner = _owner(capacity=3)
    _emit(owner, residual=-0.3, ordinal=1)
    _emit(owner, target=201, target_subject=1201, residual=-0.2, ordinal=2)
    _emit(owner, target=301, target_subject=1301, feasible=True, residual=0.4, ordinal=3)

    view = owner.view(ROWS, tick=1).normalized()
    assert view.objective_item_valid.tolist() == [[True, True, True]]
    assert np.unique(view.objective_item_identity[0]).size == 3
    assert view.objective_item_target_entity_ids[0].tolist() == [0, 201, 301]
    assert view.objective_item_emission_sequences[0].tolist() == [1, 2, 3]

    values = view.neural_objective_item_values()
    assert values.shape == (1, 3 * SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH)
    np.testing.assert_allclose(
        values.reshape(1, 3, 4)[0],
        np.asarray(
            [[1.0, 0.0, -0.3, 0.0], [1.0, 0.0, -0.2, 0.0], [1.0, 1.0, 0.4, 0.0]],
            dtype=np.float32,
        ),
    )
    # Presence is intentionally one; the stable identities themselves (2, 3)
    # never appear as neural floats.
    assert not np.any(np.isin(values, view.objective_item_identity[0][1:]))
    assert owner.diagnostics()["candidate_result_comparison"] is False

    # Exact identity updates neutral facts without moving the emission slot or
    # changing structural target/Action/argument provenance.
    item_id = int(view.objective_item_identity[0, 1])
    _emit(
        owner,
        target=201,
        target_subject=1201,
        feasible=True,
        residual=0.25,
        ordinal=2,
        item_id=item_id,
        tick=2,
    )
    updated = owner.view(ROWS, tick=2).normalized()
    assert updated.objective_item_identity[0].tolist() == view.objective_item_identity[0].tolist()
    assert updated.objective_item_residual[0, 1] == pytest.approx(0.25)
    assert owner.accounting.objective_item_updates == 1


def test_objective_item_eviction_is_oldest_emission_order_and_parent_is_fail_closed() -> None:
    owner = _owner(capacity=2)
    _emit(owner, residual=100.0, ordinal=1)
    first = int(owner.view(ROWS, tick=1).objective_item_identity[0, 0])
    _emit(owner, residual=-100.0, ordinal=2)
    second = int(owner.view(ROWS, tick=1).objective_item_identity[0, 1])

    # The residual magnitudes are intentionally inverted: capacity eviction is
    # oldest-emission only, never a feasibility/residual comparison.
    _emit(owner, feasible=True, residual=-999.0, ordinal=3)
    retained = owner.view(ROWS, tick=1).normalized()
    assert first not in retained.objective_item_identity[0].tolist()
    assert second in retained.objective_item_identity[0].tolist()
    assert owner.accounting.objective_item_evictions == 1

    # A stale parent identity cannot be guessed or rebound to the newest item.
    _emit(owner, parent_id=999999, ordinal=4)
    assert owner.accounting.objective_item_parent_drops >= 1
    assert int(np.count_nonzero(owner.view(ROWS, tick=1).objective_item_valid)) == 2


def test_ordered_operation_can_address_exact_objective_item_sidecar() -> None:
    owner = _owner(capacity=3)
    _emit(owner, target=201, target_subject=1201, ordinal=1)
    _emit(owner, target=301, target_subject=1301, ordinal=2)
    view = owner.view(ROWS, tick=1).normalized()
    item_id = int(view.objective_item_identity[0, 1])

    base = _r2_config()
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
        objective_item_capacity=3,
        objective_item_reference_token_ports=(4, 5, 6),
    )
    validate_subject_vm_config(replace(base, activation=activation))
    operation_tokens = np.zeros((1, 8), dtype=np.float32)
    operation_tokens[0, 5] = 1.0
    query_mask = np.zeros_like(operation_tokens, dtype=bool)
    query_mask[0, 7] = True
    operation = SubjectVMCognitionOperationBatch(
        schema=SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
        operation_source="neutral-item-address-test",
        tick=1,
        rows=ROWS,
        cognition_ordinals=np.asarray([2], dtype=np.uint8),
        emitted=np.asarray([True], dtype=bool),
        operation_tokens=operation_tokens,
        query_coordinate_mask=query_mask,
    )
    bound = bind_operation_references(operation, view, activation_cfg=activation)
    assert bound.objective_item_reference_slots.tolist() == [1]
    assert bound.objective_item_reference_ids.tolist() == [item_id]
    assert bound.objective_item_target_entity_ids.tolist() == [301]
    assert bound.objective_item_target_subject_ids.tolist() == [1301]
    assert not hasattr(bound.as_recall_request(), "objective_item_reference_ids")

    ambiguous_tokens = operation_tokens.copy()
    ambiguous_tokens[0, 4] = 1.0
    ambiguous = bind_operation_references(
        replace(operation, operation_tokens=ambiguous_tokens),
        view,
        activation_cfg=activation,
    )
    assert ambiguous.objective_item_reference_slots.tolist() == [-1]
    assert ambiguous.objective_item_reference_ids.tolist() == [0]

    owner.refresh_observations(
        rows=ROWS,
        owner_entity_ids=ENTITY_IDS[:1],
        owner_subject_ids=SUBJECT_IDS[:1],
        owner_energy_ratio=np.asarray([0.2], dtype=np.float32),
        observed_entity_ids=np.zeros((1, 1), dtype=np.uint64),
        observed_energy_ratio=np.zeros((1, 1), dtype=np.float32),
        observed_mask=np.zeros((1, 1), dtype=bool),
        alive=ALIVE,
        world_entity_ids=ENTITY_IDS,
        world_subject_ids=SUBJECT_IDS,
        tick=6,
    )
    expired = owner.view(ROWS, tick=6).normalized()
    stale = bind_operation_references(operation, expired, activation_cfg=activation)
    assert stale.objective_item_reference_slots.tolist() == [-1]
    assert stale.objective_item_reference_ids.tolist() == [0]


def test_objective_item_parent_tree_and_target_lifecycle_fail_closed() -> None:
    owner = _owner(capacity=4, retention=3)
    _emit(owner, target=201, target_subject=1201, ordinal=1)
    parent = int(owner.view(ROWS, tick=1).objective_item_identity[0, 0])
    _emit(owner, target=301, target_subject=1301, parent_id=parent, ordinal=2)
    assert np.count_nonzero(owner.view(ROWS, tick=1).objective_item_valid) == 2

    # Remapping the target subject invalidates both the target item and any
    # descendant that relies on it through the retained parent identity.
    remapped_subjects = SUBJECT_IDS.copy()
    remapped_subjects[1] = 9999
    owner.refresh_observations(
        rows=ROWS,
        owner_entity_ids=ENTITY_IDS[:1],
        owner_subject_ids=SUBJECT_IDS[:1],
        owner_energy_ratio=np.asarray([0.2], dtype=np.float32),
        observed_entity_ids=np.zeros((1, 1), dtype=np.uint64),
        observed_energy_ratio=np.zeros((1, 1), dtype=np.float32),
        observed_mask=np.zeros((1, 1), dtype=bool),
        alive=ALIVE,
        world_entity_ids=ENTITY_IDS,
        world_subject_ids=remapped_subjects,
        tick=2,
    )
    assert not np.any(owner.view(ROWS, tick=2).objective_item_valid)
    assert owner.accounting.objective_item_drops >= 1

    # An expired item cannot be continued later, even if its old identity is
    # supplied exactly.
    owner = _owner(capacity=2, retention=2)
    _emit(owner, ordinal=1)
    old_id = int(owner.view(ROWS, tick=1).objective_item_identity[0, 0])
    owner.refresh_observations(
        rows=ROWS,
        owner_entity_ids=ENTITY_IDS[:1],
        owner_subject_ids=SUBJECT_IDS[:1],
        owner_energy_ratio=np.asarray([0.2], dtype=np.float32),
        observed_entity_ids=np.zeros((1, 1), dtype=np.uint64),
        observed_energy_ratio=np.zeros((1, 1), dtype=np.float32),
        observed_mask=np.zeros((1, 1), dtype=bool),
        alive=ALIVE,
        world_entity_ids=ENTITY_IDS,
        world_subject_ids=SUBJECT_IDS,
        tick=3,
    )
    assert not np.any(owner.view(ROWS, tick=3).objective_item_valid)
    _emit(owner, item_id=old_id, tick=3)
    assert owner.accounting.objective_item_drops >= 1


def test_objective_item_snapshot_clone_and_objective_schema_are_compatible() -> None:
    owner = _owner(capacity=2)
    _emit(owner, target=201, target_subject=1201, ordinal=1)
    restored = SubjectVMEntityRelationWorkingSetOwner.from_snapshot(owner.snapshot_state())
    cloned = owner.clone()
    np.testing.assert_array_equal(
        restored.view(ROWS, tick=1).objective_item_identity,
        owner.view(ROWS, tick=1).objective_item_identity,
    )
    np.testing.assert_array_equal(
        cloned.view(ROWS, tick=1).objective_item_emission_sequences,
        owner.view(ROWS, tick=1).objective_item_emission_sequences,
    )
    _emit(cloned, target=201, target_subject=1201, feasible=True, residual=0.5, ordinal=1,
          item_id=int(cloned.view(ROWS, tick=1).objective_item_identity[0, 0]), tick=2)
    assert owner.view(ROWS, tick=1).objective_item_feasible[0, 0] is np.False_
    assert bool(cloned.view(ROWS, tick=2).objective_item_feasible[0, 0])

    base = _r2_config()
    objective_activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
        objective_item_capacity=2,
    )
    cfg = replace(base, activation=objective_activation)
    validate_subject_vm_config(cfg)
    assert subject_vm_input_port_width(objective_activation) == 50
    names = subject_vm_input_port_names(objective_activation)
    assert len(names) == 50
    assert "objective-item-1-item-residual" in names
    assert "entity-reference-1-result-residual" not in names

    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=4,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([101, 201, 301, 0], dtype=np.uint64),
        subject_ids=np.asarray([1101, 1201, 1301, 0], dtype=np.uint64),
    )
    assert runtime.entity_relation_working_set_owner is not None
    assert runtime.entity_relation_working_set_owner.objective_item_capacity == 2

    inputs = build_objective_input_ports(
        energy=np.asarray([2.0], dtype=np.float32),
        max_energy=10.0,
        integrity=np.ones(1, dtype=np.float32),
        fertility=np.ones(1, dtype=np.float32),
        local_resources=np.zeros((1, 4), dtype=np.float32),
        resource_capacity=np.ones(4, dtype=np.float32),
        signals=np.zeros((1, 3), dtype=np.float32),
        uncertainty=np.zeros((1, 3), dtype=np.float32),
        retained_policy_state=np.zeros((1, 4), dtype=np.float32),
        activation_config=objective_activation,
        entity_relation_working_set=owner.view(ROWS, tick=1),
    )
    assert inputs.shape == (1, 50)


def test_ordered_pre_mask_candidates_are_recorded_as_multiple_objective_items() -> None:
    base = _integration_config(candidate_results=False)
    objective_activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
        objective_item_capacity=4,
    )
    cfg = replace(base, activation=objective_activation)
    validate_subject_vm_config(cfg)
    runtime, simulation, information, rows = _integration_fixture(cfg)
    result = _run_integration_tick(runtime, simulation, information, rows)
    assert result is not None
    view = runtime.entity_relation_working_set_owner.view(rows, tick=1).normalized()
    active = np.flatnonzero(view.objective_item_valid[0])
    assert active.size == 3
    assert view.objective_item_emission_sequences[0, active].tolist() == [1, 2, 3]
    assert view.objective_item_cognition_ordinals[0, active].tolist() == [1, 2, 3]
    assert view.objective_item_residual[0, active].tolist() == pytest.approx(
        [-1.0, -1.0, -1.0]
    )
    assert runtime.last_cognitive_microstep_trace["candidate_feedback_steps"]
