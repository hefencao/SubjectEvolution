from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from se.subject_vm import (
    SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_ADDRESS_INPUT_PORT_SCHEMA,
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_ANCESTRY_INPUT_PORT_SCHEMA,
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURES_PER_SLOT,
    SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURE_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_FEATURE_WIDTH,
    SubjectVMCognitionOperationBatch,
    SubjectVMEntityRelationWorkingSetOwner,
    SubjectVMRuntime,
    bind_operation_references,
    build_objective_input_ports,
    derive_action_candidates,
    evaluate_action_candidates,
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
    argument_coordinate: int = 0,
    argument_value: float = 0.5,
    tick: int = 1,
    rows: np.ndarray = ROWS,
) -> None:
    coordinates = np.full(
        (1, SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH), -1, dtype=np.int16
    )
    values = np.zeros_like(coordinates, dtype=np.float32)
    coordinates[0, 0] = argument_coordinate
    if argument_coordinate >= 0:
        values[0, 0] = argument_value
    owner.record_objective_items(
        rows=rows,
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


def test_world_feedback_context_binds_exact_parent_without_overwriting_pre_mask_fact() -> None:
    owner = _owner(capacity=2)
    _emit(owner, target=201, target_subject=1201, feasible=False, residual=-0.4)
    item_id = int(owner.view(ROWS, tick=1).objective_item_identity[0, 0])

    owner.record_objective_item_feedback(
        rows=ROWS,
        parent_item_ids=np.asarray([item_id], dtype=np.uint64),
        event_ids=np.asarray([9001], dtype=np.uint64),
        success=np.asarray([False], dtype=bool),
        tick=1,
    )
    view = owner.view(ROWS, tick=1).normalized()
    assert view.objective_item_residual[0, 0] == pytest.approx(-0.4)
    assert view.objective_item_feedback_valid.tolist() == [[True, False]]
    assert view.objective_item_feedback_event_ids[0, 0] == 9001
    assert not bool(view.objective_item_feedback_success[0, 0])

    features = view.neural_objective_item_values(include_world_feedback=True)
    assert features.shape == (
        1,
        2 * (SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH + SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_WIDTH),
    )
    first = features.reshape(1, 2, -1)[0, 0]
    np.testing.assert_allclose(first, [1.0, 0.0, -0.4, 0.0, 1.0, 0.0, 0.0])

    # A parent from another row or a missing identity cannot be rebound to the
    # current row; the previous exact context remains untouched.
    owner.record_objective_item_feedback(
        rows=ROWS,
        parent_item_ids=np.asarray([item_id + 1], dtype=np.uint64),
        event_ids=np.asarray([9002], dtype=np.uint64),
        success=np.asarray([True], dtype=bool),
        tick=2,
    )
    owner.record_objective_item_feedback(
        rows=ROWS,
        parent_item_ids=np.asarray([item_id], dtype=np.uint64),
        event_ids=np.asarray([9003], dtype=np.uint64),
        success=np.asarray([True], dtype=bool),
        tick=0,
    )
    retained = owner.view(ROWS, tick=2).normalized()
    assert retained.objective_item_feedback_event_ids[0, 0] == 9001
    assert not bool(retained.objective_item_feedback_success[0, 0])
    assert owner.accounting.objective_item_feedback_drops == 2

    restored = SubjectVMEntityRelationWorkingSetOwner.from_snapshot(owner.snapshot_state())
    restored_view = restored.view(ROWS, tick=2).normalized()
    np.testing.assert_array_equal(
        restored_view.objective_item_feedback_event_ids,
        retained.objective_item_feedback_event_ids,
    )


def test_objective_item_feedback_schema_is_opt_in_and_width_is_schema_derived() -> None:
    base = _r2_config()
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_FEEDBACK_INPUT_PORT_SCHEMA,
        objective_item_capacity=2,
        objective_item_reference_token_ports=(4, 5),
    )
    cfg = replace(base, activation=activation)
    validate_subject_vm_config(cfg)
    assert subject_vm_input_port_width(activation) == 42 + 2 * (
        SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH
        + SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_WIDTH
    )
    names = subject_vm_input_port_names(activation)
    assert "objective-item-0-world-feedback-present" in names
    assert "objective-item-1-world-feedback-success" in names
    assert names[-1] == "objective-item-1-world-feedback-age-fraction"


def test_objective_item_target_address_schema_exposes_neutral_slot_binding() -> None:
    base = _r2_config()
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_ADDRESS_INPUT_PORT_SCHEMA,
        objective_item_capacity=2,
        objective_item_reference_token_ports=(4, 5),
    )
    cfg = replace(base, activation=activation)
    validate_subject_vm_config(cfg)
    assert subject_vm_input_port_width(activation) == 42 + 2 * (4 + 3)
    names = subject_vm_input_port_names(activation)
    assert "objective-item-0-target-reference-slot-1" in names
    assert names[-1] == "objective-item-1-target-reference-slot-2"

    def addressed_values(target: int, target_subject: int) -> np.ndarray:
        owner = _owner(capacity=2)
        for entity_id, subject_id in ((201, 1201), (301, 1301)):
            owner.record_candidate_references(
                rows=ROWS,
                target_entity_ids=np.asarray([entity_id], dtype=np.uint64),
                target_subject_ids=np.asarray([subject_id], dtype=np.uint64),
                present=np.asarray([True], dtype=bool),
                alive=ALIVE,
                world_entity_ids=ENTITY_IDS,
                world_subject_ids=SUBJECT_IDS,
                tick=1,
            )
        _emit(
            owner,
            target=target,
            target_subject=target_subject,
            residual=-0.2,
        )
        view = owner.view(ROWS, tick=1).normalized()
        return view.neural_objective_item_values(include_target_addresses=True)

    target_a = addressed_values(201, 1201).reshape(1, 2, -1)
    target_b = addressed_values(301, 1301).reshape(1, 2, -1)
    np.testing.assert_allclose(target_a[0, 0, :4], target_b[0, 0, :4])
    np.testing.assert_allclose(target_a[0, 0, 4:], [0.0, 1.0, 0.0])
    np.testing.assert_allclose(target_b[0, 0, 4:], [0.0, 0.0, 1.0])
    np.testing.assert_allclose(target_a[0, 1], target_b[0, 1])


def test_objective_item_target_address_invalid_identity_is_fail_closed() -> None:
    owner = _owner(capacity=2)
    for entity_id, subject_id in ((201, 1201), (301, 1301)):
        owner.record_candidate_references(
            rows=ROWS,
            target_entity_ids=np.asarray([entity_id], dtype=np.uint64),
            target_subject_ids=np.asarray([subject_id], dtype=np.uint64),
            present=np.asarray([True], dtype=bool),
            alive=ALIVE,
            world_entity_ids=ENTITY_IDS,
            world_subject_ids=SUBJECT_IDS,
            tick=1,
        )
    _emit(owner, target=201, target_subject=1201)
    view = owner.view(ROWS, tick=1).normalized()

    def target_features(target_entity: int, target_subject: int) -> np.ndarray:
        targets = view.objective_item_target_entity_ids.copy()
        subjects = view.objective_item_target_subject_ids.copy()
        targets[0, 0] = np.uint64(target_entity)
        subjects[0, 0] = np.uint64(target_subject)
        invalid_view = replace(
            view,
            objective_item_target_entity_ids=targets,
            objective_item_target_subject_ids=subjects,
        )
        return invalid_view.neural_objective_item_values(
            include_target_addresses=True
        ).reshape(1, 2, -1)

    # A live entity paired with a different subject is not a valid identity.
    mismatch = target_features(201, 9999)
    np.testing.assert_allclose(mismatch[0, 0, 4:], 0.0)

    # An entity absent from the current view represents stale/dead target data;
    # the sidecar is retained for diagnostics but cannot bind a neural slot.
    stale_or_dead = target_features(9999, 9999)
    np.testing.assert_allclose(stale_or_dead[0, 0, 4:], 0.0)

    # Duplicate current slots make the address ambiguous.  No slot is chosen
    # merely because one occurrence happens to be earlier in the row.
    duplicate_ids = view.entity_ids.copy()
    duplicate_subjects = view.subject_ids.copy()
    duplicate_ids[0, 2] = duplicate_ids[0, 1]
    duplicate_subjects[0, 2] = duplicate_subjects[0, 1]
    ambiguous_view = replace(
        view,
        entity_ids=duplicate_ids,
        subject_ids=duplicate_subjects,
    )
    ambiguous = ambiguous_view.neural_objective_item_values(
        include_target_addresses=True
    ).reshape(1, 2, -1)
    np.testing.assert_allclose(ambiguous[0, 0, 4:], 0.0)


def test_objective_item_ancestry_schema_exposes_neutral_parent_slot_binding() -> None:
    base = _r2_config()
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_ANCESTRY_INPUT_PORT_SCHEMA,
        objective_item_capacity=3,
        objective_item_reference_token_ports=(4, 5, 6),
    )
    cfg = replace(base, activation=activation)
    validate_subject_vm_config(cfg)
    assert subject_vm_input_port_width(activation) == 42 + 3 * (4 + 3 + 3)
    names = subject_vm_input_port_names(activation)
    assert "objective-item-0-target-reference-slot-1" in names
    assert "objective-item-1-parent-reference-item-0" in names
    assert names[-1] == "objective-item-2-parent-reference-item-2"

    owner = _owner(capacity=3)
    for entity_id, subject_id in ((201, 1201), (301, 1301)):
        owner.record_candidate_references(
            rows=ROWS,
            target_entity_ids=np.asarray([entity_id], dtype=np.uint64),
            target_subject_ids=np.asarray([subject_id], dtype=np.uint64),
            present=np.asarray([True], dtype=bool),
            alive=ALIVE,
            world_entity_ids=ENTITY_IDS,
            world_subject_ids=SUBJECT_IDS,
            tick=1,
        )
    _emit(owner, target=201, target_subject=1201, ordinal=1)
    parent_id = int(owner.view(ROWS, tick=1).objective_item_identity[0, 0])
    _emit(
        owner,
        target=301,
        target_subject=1301,
        parent_id=parent_id,
        ordinal=2,
    )
    view = owner.view(ROWS, tick=1).normalized()
    values = view.neural_objective_item_values(
        include_target_addresses=True,
        include_parent_addresses=True,
    ).reshape(1, 3, -1)

    # Feature order is facts + target entity slots + parent item slots.  The
    # parent binding follows logical emission order, not a reused physical slot.
    np.testing.assert_allclose(values[0, 0, 4:7], [0.0, 1.0, 0.0])
    np.testing.assert_allclose(values[0, 0, 7:], 0.0)
    np.testing.assert_allclose(values[0, 1, 4:7], [0.0, 0.0, 1.0])
    np.testing.assert_allclose(values[0, 1, 7:], [1.0, 0.0, 0.0])
    np.testing.assert_allclose(values[0, 2], 0.0)

    # A parentless item remains structurally empty in the parent segment; no
    # item is selected merely because it is newest or has a larger residual.
    _emit(owner, target=201, target_subject=1201, ordinal=3)
    refreshed = owner.view(ROWS, tick=1).normalized().neural_objective_item_values(
        include_target_addresses=True,
        include_parent_addresses=True,
    ).reshape(1, 3, -1)
    np.testing.assert_allclose(refreshed[0, 2, 7:], 0.0)

    # A malformed/stale parent sidecar is tolerated only by the neural
    # fail-closed path: strict view normalization still rejects it, while the
    # corresponding parent segment remains all zero rather than guessing.
    refreshed_view = owner.view(ROWS, tick=1).normalized()
    stale_parent = refreshed_view.objective_item_parent_identity.copy()
    stale_parent[0, 1] = np.uint64(999999)
    stale_view = replace(
        refreshed_view,
        objective_item_parent_identity=stale_parent,
    )
    with pytest.raises(ValueError, match="parent must be retained"):
        stale_view.normalized()
    stale_values = stale_view.neural_objective_item_values(
        include_target_addresses=True,
        include_parent_addresses=True,
    ).reshape(1, 3, -1)
    np.testing.assert_allclose(stale_values[0, 1, 7:], 0.0)

    self_parent = refreshed_view.objective_item_parent_identity.copy()
    self_parent[0, 0] = refreshed_view.objective_item_identity[0, 0]
    self_parent_view = replace(
        refreshed_view,
        objective_item_parent_identity=self_parent,
    )
    self_parent_values = self_parent_view.neural_objective_item_values(
        include_target_addresses=True,
        include_parent_addresses=True,
    ).reshape(1, 3, -1)
    np.testing.assert_allclose(self_parent_values[0, 0, 7:], 0.0)

    # Duplicate retained identities make an exact parent address ambiguous;
    # the neural adapter must preserve the ambiguity as an all-zero segment.
    ambiguous_ids = refreshed_view.objective_item_identity.copy()
    ambiguous_ids[0, 0] = ambiguous_ids[0, 1]
    ambiguous_parents = refreshed_view.objective_item_parent_identity.copy()
    ambiguous_parents[0, 2] = ambiguous_ids[0, 1]
    ambiguous_view = replace(
        refreshed_view,
        objective_item_identity=ambiguous_ids,
        objective_item_parent_identity=ambiguous_parents,
    )
    ambiguous_values = ambiguous_view.neural_objective_item_values(
        include_target_addresses=True,
        include_parent_addresses=True,
    ).reshape(1, 3, -1)
    np.testing.assert_allclose(ambiguous_values[0, 2, 7:], 0.0)

    # A parent identity carried from another row must not bind to a coincident
    # local slot, even when malformed data duplicates the owner-global ID.
    second_rows = np.asarray([1], dtype=np.int32)
    owner.initialize_rows(second_rows, ENTITY_IDS[2:3], SUBJECT_IDS[2:3])
    owner.refresh_observations(
        rows=second_rows,
        owner_entity_ids=ENTITY_IDS[2:3],
        owner_subject_ids=SUBJECT_IDS[2:3],
        owner_energy_ratio=np.asarray([0.2], dtype=np.float32),
        observed_entity_ids=np.zeros((1, 1), dtype=np.uint64),
        observed_energy_ratio=np.zeros((1, 1), dtype=np.float32),
        observed_mask=np.zeros((1, 1), dtype=bool),
        alive=ALIVE,
        world_entity_ids=ENTITY_IDS,
        world_subject_ids=SUBJECT_IDS,
        tick=1,
    )
    _emit(owner, ordinal=9, rows=second_rows)
    multi_view = owner.view(np.asarray([0, 1], dtype=np.int32), tick=1).normalized()
    cross_row_id = int(multi_view.objective_item_identity[1, 0])
    cross_row_ids = multi_view.objective_item_identity.copy()
    cross_row_ids[0, 0] = np.uint64(cross_row_id)
    cross_row_parents = multi_view.objective_item_parent_identity.copy()
    cross_row_parents[0, 1] = np.uint64(cross_row_id)
    cross_row_view = replace(
        multi_view,
        objective_item_identity=cross_row_ids,
        objective_item_parent_identity=cross_row_parents,
    )
    cross_row_values = cross_row_view.neural_objective_item_values(
        include_target_addresses=True,
        include_parent_addresses=True,
    ).reshape(2, 3, -1)
    np.testing.assert_allclose(cross_row_values[0, 1, 7:], 0.0)

    # The public builder must preserve the same segment order and parent
    # binding; this guards the runtime adapter seam rather than only the view
    # helper.
    built = build_objective_input_ports(
        energy=np.asarray([1.0], dtype=np.float32),
        max_energy=10.0,
        integrity=np.ones(1, dtype=np.float32),
        fertility=np.ones(1, dtype=np.float32),
        local_resources=np.zeros((1, 4), dtype=np.float32),
        resource_capacity=np.ones(4, dtype=np.float32),
        signals=np.zeros((1, 3), dtype=np.float32),
        uncertainty=np.zeros((1, 3), dtype=np.float32),
        retained_policy_state=np.zeros((1, 4), dtype=np.float32),
        activation_config=activation,
        entity_relation_working_set=owner.view(ROWS, tick=1).normalized(),
    )
    assert built.shape == (1, subject_vm_input_port_width(activation))
    objective_start = 42
    item_width = 4 + 3 + 3
    np.testing.assert_allclose(
        built[0, objective_start + item_width + 7 : objective_start + item_width + 10],
        [1.0, 0.0, 0.0],
    )


def test_objective_item_candidate_context_exposes_action_and_arguments_without_narrow_selection() -> None:
    base = _r2_config()
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_INPUT_PORT_SCHEMA,
        objective_item_capacity=2,
        objective_item_reference_token_ports=(4, 5),
    )
    cfg = replace(base, activation=activation)
    validate_subject_vm_config(cfg)
    item_width = (
        SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH
        + activation.entity_reference_capacity
        + activation.objective_item_capacity
        + SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_FEATURE_WIDTH
    )
    assert subject_vm_input_port_width(activation) == 42 + activation.objective_item_capacity * item_width
    names = subject_vm_input_port_names(activation)
    assert len(names) == subject_vm_input_port_width(activation)
    assert "objective-item-0-candidate-action-0" in names
    assert "objective-item-1-candidate-argument-1-coordinate-2" in names
    assert names[-1] == "objective-item-1-candidate-argument-7-value"
    assert (
        SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_WIDTH
        + SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURE_WIDTH
        == SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_FEATURE_WIDTH
    )

    def candidate_values(
        *, child_action: int, child_coordinate: int, child_value: float
    ) -> tuple[np.ndarray, np.ndarray]:
        owner = _owner(capacity=2)
        for entity_id, subject_id in ((201, 1201), (301, 1301)):
            owner.record_candidate_references(
                rows=ROWS,
                target_entity_ids=np.asarray([entity_id], dtype=np.uint64),
                target_subject_ids=np.asarray([subject_id], dtype=np.uint64),
                present=np.asarray([True], dtype=bool),
                alive=ALIVE,
                world_entity_ids=ENTITY_IDS,
                world_subject_ids=SUBJECT_IDS,
                tick=1,
            )
        _emit(
            owner,
            target=201,
            target_subject=1201,
            action_id=1,
            argument_coordinate=0,
            argument_value=0.25,
            ordinal=1,
        )
        parent_id = int(owner.view(ROWS, tick=1).objective_item_identity[0, 0])
        _emit(
            owner,
            target=301,
            target_subject=1301,
            parent_id=parent_id,
            action_id=child_action,
            argument_coordinate=child_coordinate,
            argument_value=child_value,
            ordinal=2,
        )
        view = owner.view(ROWS, tick=1).normalized()
        neutral = view.neural_objective_item_values(
            include_target_addresses=True,
            include_parent_addresses=True,
        ).reshape(1, 2, -1)
        candidate = view.neural_objective_item_values(
            include_target_addresses=True,
            include_parent_addresses=True,
            include_candidate_context=True,
        ).reshape(1, 2, -1)
        return neutral, candidate

    neutral_a, candidate_a = candidate_values(
        child_action=2, child_coordinate=1, child_value=0.4
    )
    neutral_b, candidate_b = candidate_values(
        child_action=3, child_coordinate=2, child_value=-0.8
    )
    # Action/argument changes are invisible to the old neutral facts, while
    # the new context segment makes the candidate records distinguishable.
    np.testing.assert_allclose(neutral_a, neutral_b)
    np.testing.assert_allclose(candidate_a[0, 0], candidate_b[0, 0])
    candidate_start = (
        SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH
        + activation.entity_reference_capacity
        + activation.objective_item_capacity
    )
    np.testing.assert_array_equal(
        candidate_a[0, 1, candidate_start : candidate_start + 8],
        np.eye(8, dtype=np.float32)[2],
    )
    np.testing.assert_array_equal(
        candidate_b[0, 1, candidate_start : candidate_start + 8],
        np.eye(8, dtype=np.float32)[3],
    )
    argument_start = candidate_start + SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_WIDTH
    np.testing.assert_allclose(
        candidate_a[
            0,
            1,
            argument_start : argument_start + SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURES_PER_SLOT,
        ],
        [0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.4],
    )
    np.testing.assert_allclose(
        candidate_b[
            0,
            1,
            argument_start : argument_start + SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURES_PER_SLOT,
        ],
        [0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, -0.8],
    )

    # Invalid structural values are not coerced into an Action/argument or a
    # dense-row fallback.  The candidate segment remains exact zero.
    owner = _owner(capacity=2)
    _emit(owner, target=201, target_subject=1201, ordinal=1)
    parent_id = int(owner.view(ROWS, tick=1).objective_item_identity[0, 0])
    _emit(owner, target=301, target_subject=1301, parent_id=parent_id, ordinal=2)
    view = owner.view(ROWS, tick=1).normalized()
    invalid_actions = view.objective_item_action_ids.copy()
    invalid_coordinates = view.objective_item_argument_coordinates.copy()
    invalid_values = view.objective_item_argument_values.copy()
    invalid_actions[0, 1] = np.int16(99)
    invalid_coordinates[0, 1, 0] = np.int16(99)
    invalid_values[0, 1, 0] = np.float32(7.0)
    invalid_view = replace(
        view,
        objective_item_action_ids=invalid_actions,
        objective_item_argument_coordinates=invalid_coordinates,
        objective_item_argument_values=invalid_values,
    )
    invalid = invalid_view.neural_objective_item_values(
        include_target_addresses=True,
        include_parent_addresses=True,
        include_candidate_context=True,
    ).reshape(1, 2, -1)
    np.testing.assert_allclose(invalid[0, 1, candidate_start:], 0.0)

    built = build_objective_input_ports(
        energy=np.asarray([1.0], dtype=np.float32),
        max_energy=10.0,
        integrity=np.ones(1, dtype=np.float32),
        fertility=np.ones(1, dtype=np.float32),
        local_resources=np.zeros((1, 4), dtype=np.float32),
        resource_capacity=np.ones(4, dtype=np.float32),
        signals=np.zeros((1, 3), dtype=np.float32),
        uncertainty=np.zeros((1, 3), dtype=np.float32),
        retained_policy_state=np.zeros((1, 4), dtype=np.float32),
        activation_config=activation,
        entity_relation_working_set=invalid_view,
    )
    assert built.shape == (1, subject_vm_input_port_width(activation))
    np.testing.assert_allclose(
        built[0, -SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_FEATURE_WIDTH :],
        invalid[0, 1, -SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_FEATURE_WIDTH :],
    )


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
    assert ambiguous.objective_item_reference_invalid.tolist() == [True]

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
    assert stale.objective_item_reference_invalid.tolist() == [True]


def test_objective_item_reference_ports_follow_emission_order_after_eviction() -> None:
    owner = _owner(capacity=3)
    _emit(owner, residual=-0.1, ordinal=1)
    first = owner.view(ROWS, tick=1).normalized()
    first_id = int(first.objective_item_identity[0, 0])
    _emit(owner, residual=-0.2, ordinal=2)
    second = owner.view(ROWS, tick=1).normalized()
    second_id = int(second.objective_item_identity[0, 1])
    _emit(owner, residual=-0.3, ordinal=3)
    _emit(owner, residual=-0.4, ordinal=4)

    view = owner.view(ROWS, tick=1).normalized()
    assert first_id not in view.objective_item_identity[0].tolist()
    assert second_id in view.objective_item_identity[0].tolist()
    # Neural features are ordered by emission sequence, while storage slots
    # are reused after eviction.  The first logical port therefore addresses
    # the retained second item, not the newly reused physical slot zero.
    logical_features = view.neural_objective_item_values().reshape(1, 3, -1)[0]
    np.testing.assert_allclose(logical_features[:, 2], [-0.2, -0.3, -0.4])

    base = _r2_config()
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
        objective_item_capacity=3,
        objective_item_reference_token_ports=(4, 5, 6),
    )
    operation_tokens = np.zeros((1, 8), dtype=np.float32)
    operation_tokens[0, 4] = 1.0  # logical emission-order item position zero
    operation = SubjectVMCognitionOperationBatch(
        schema=SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
        operation_source="neutral-item-emission-order-test",
        tick=1,
        rows=ROWS,
        cognition_ordinals=np.asarray([2], dtype=np.uint8),
        emitted=np.asarray([True], dtype=bool),
        operation_tokens=operation_tokens,
        query_coordinate_mask=np.asarray(
            [[False, False, False, False, False, False, False, True]],
            dtype=bool,
        ),
    )
    bound = bind_operation_references(operation, view, activation_cfg=activation)
    assert bound.objective_item_reference_slots.tolist() == [1]
    assert bound.objective_item_reference_ids.tolist() == [second_id]


def test_exact_item_continuation_becomes_ordinary_candidate_with_parent_provenance() -> None:
    owner = _owner(capacity=3)
    owner.record_candidate_references(
        rows=ROWS,
        target_entity_ids=np.asarray([301], dtype=np.uint64),
        target_subject_ids=np.asarray([1301], dtype=np.uint64),
        present=np.asarray([True], dtype=bool),
        alive=ALIVE,
        world_entity_ids=ENTITY_IDS,
        world_subject_ids=SUBJECT_IDS,
        tick=1,
    )
    _emit(owner, target=301, target_subject=1301, ordinal=1)
    view = owner.view(ROWS, tick=1).normalized()
    item_id = int(view.objective_item_identity[0, 0])
    base = _r2_config()
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
        objective_item_capacity=3,
        objective_item_reference_token_ports=(4, 5, 6),
    )

    # The graph emits a fresh ordinary Action/argument together with an exact
    # retained-item address.  The item supplies only structural target and
    # parent provenance; no item feature is interpreted as Action semantics.
    tokens = np.zeros((1, 20), dtype=np.float32)
    tokens[0, 5] = 1.0  # ObjectiveItem slot 1? zero-based port enumeration -> slot 1.
    tokens[0, 8] = 1.0  # first ordinary Action port
    tokens[0, 16] = 0.75  # first ordinary argument port
    operation = SubjectVMCognitionOperationBatch(
        schema=SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
        operation_source="neutral-item-continuation-test",
        tick=1,
        rows=ROWS,
        cognition_ordinals=np.asarray([2], dtype=np.uint8),
        emitted=np.asarray([True], dtype=bool),
        operation_tokens=tokens,
        query_coordinate_mask=np.pad(
            np.asarray([[True]], dtype=bool), ((0, 0), (7, 12)), constant_values=False
        ),
    )
    bound = bind_operation_references(operation, view, activation_cfg=activation)
    # Port 5 addresses item slot 1, so first create a second item and use it.
    _emit(owner, target=301, target_subject=1301, ordinal=2)
    view = owner.view(ROWS, tick=1).normalized()
    item_id = int(view.objective_item_identity[0, 1])
    bound = bind_operation_references(operation, view, activation_cfg=activation)
    assert bound.objective_item_reference_ids.tolist() == [item_id]
    assert bound.entity_reference_entity_ids.tolist() == [301]

    candidates, accounting = derive_action_candidates(
        operation_tokens=bound.operation_tokens,
        emitted=bound.emitted,
        action_ports=tuple(range(8, 16)),
        argument_ports=(16, 17, 18),
        rows=bound.rows,
        cognition_ordinals=bound.cognition_ordinals,
        entity_reference_slots=bound.entity_reference_slots,
        entity_reference_entity_ids=bound.entity_reference_entity_ids,
        objective_item_parent_ids=bound.objective_item_reference_ids,
        objective_item_target_entity_ids=bound.objective_item_target_entity_ids,
    )
    assert candidates is not None
    assert candidates.action_ids.tolist() == [0]
    assert candidates.entity_reference_entity_ids.tolist() == [301]
    assert candidates.objective_item_parent_ids.tolist() == [item_id]
    assert accounting.objective_item_continuation_rows == 1
    assert accounting.objective_item_continuation_drops == 0

    evaluated = evaluate_action_candidates(candidates, supply=np.asarray([1.0]), demand=np.asarray([0.25]))
    owner.record_objective_items(
        rows=evaluated.rows,
        item_ids=np.zeros(1, dtype=np.uint64),
        parent_item_ids=evaluated.objective_item_parent_ids,
        item_kinds=np.zeros(1, dtype=np.int16),
        target_entity_ids=evaluated.entity_reference_entity_ids,
        target_subject_ids=np.asarray([1301], dtype=np.uint64),
        present=evaluated.present,
        feasible=evaluated.feasible,
        residuals=evaluated.residuals,
        action_ids=evaluated.action_ids,
        argument_coordinates=np.pad(
            evaluated.argument_coordinates, ((0, 0), (0, 7)), constant_values=-1
        ),
        argument_values=np.pad(
            evaluated.argument_values, ((0, 0), (0, 7)), constant_values=0.0
        ),
        cognition_ordinals=evaluated.cognition_ordinals,
        alive=ALIVE,
        world_entity_ids=ENTITY_IDS,
        world_subject_ids=SUBJECT_IDS,
        tick=2,
    )
    child_view = owner.view(ROWS, tick=2).normalized()
    child_slots = np.flatnonzero(child_view.objective_item_valid[0])
    child_slot = int(child_slots[-1])
    assert int(child_view.objective_item_parent_identity[0, child_slot]) == item_id

    # A simultaneous direct entity address to a different target is an
    # ambiguous continuation, not a reason to choose one target.
    conflict_tokens = tokens.copy()
    conflict_tokens[0, 0] = 1.0  # direct owner entity slot
    conflict = bind_operation_references(
        replace(operation, operation_tokens=conflict_tokens), view, activation_cfg=activation
    )
    rejected, conflict_accounting = derive_action_candidates(
        operation_tokens=conflict.operation_tokens,
        emitted=conflict.emitted,
        action_ports=tuple(range(8, 16)),
        argument_ports=(16, 17, 18),
        rows=conflict.rows,
        cognition_ordinals=conflict.cognition_ordinals,
        entity_reference_slots=conflict.entity_reference_slots,
        entity_reference_entity_ids=conflict.entity_reference_entity_ids,
        objective_item_parent_ids=conflict.objective_item_reference_ids,
        objective_item_target_entity_ids=conflict.objective_item_target_entity_ids,
    )
    assert rejected is None
    assert conflict_accounting.objective_item_target_conflicts == 1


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


def test_ordered_runtime_transports_item_target_to_candidate_and_child_parent() -> None:
    """Exercise the generic item-address seam through the live ordered runtime.

    The fixture seeds one neutral item only to make an exact structural
    address available.  The graph emits an ordinary Action, one argument and
    the configured item-reference port; the runtime must carry the item's
    live target into the ordinary candidate and preserve that item identity as
    the parent of the next retained item.  No target comparison or winner is
    involved.
    """

    base = _integration_config(candidate_results=False)
    objective_activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
        objective_item_capacity=4,
        objective_item_reference_token_ports=(4, 5, 6, 7),
    )
    cfg = replace(base, activation=objective_activation)
    validate_subject_vm_config(cfg)
    runtime, simulation, information, rows = _integration_fixture(cfg)
    owner = runtime.entity_relation_working_set_owner
    assert owner is not None

    # The node-level trace is ordinary graph output: action port 14 is the
    # canonical action id 6, argument port 16 is the first argument, and item
    # port 4 addresses the only seeded item (slot 0).
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, 2] = True
    storage.node_activation_period[0, 2] = np.uint16(1)
    storage.node_input_port[0, 2] = np.int16(0)
    storage.node_input_gate[0, 2] = np.float32(1.0)
    storage.node_trace_port[0, 2] = np.int16(4)
    storage.node_trace_gate[0, 2] = np.float32(1.0)

    # The integration fixture has not refreshed the owner yet.  Seed a live,
    # target-bearing neutral item exactly as an ordinary middleware fact would
    # be recorded; the item identity is owner-issued.
    owner.refresh_observations(
        rows=rows,
        owner_entity_ids=simulation.entities.entity_id[:1],
        owner_subject_ids=simulation.entities.primary_subject_id[:1],
        owner_energy_ratio=np.asarray([0.1], dtype=np.float32),
        observed_entity_ids=np.asarray([[201]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[0.5]], dtype=np.float32),
        observed_mask=np.asarray([[True]], dtype=bool),
        alive=simulation.entities.alive,
        world_entity_ids=simulation.entities.entity_id,
        world_subject_ids=simulation.entities.primary_subject_id,
        tick=1,
    )
    item_coordinates = np.full(
        (1, SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH), -1, dtype=np.int16
    )
    item_values = np.zeros_like(item_coordinates, dtype=np.float32)
    owner.record_objective_items(
        rows=rows,
        item_ids=np.zeros(1, dtype=np.uint64),
        parent_item_ids=np.zeros(1, dtype=np.uint64),
        item_kinds=np.zeros(1, dtype=np.int16),
        target_entity_ids=np.asarray([201], dtype=np.uint64),
        target_subject_ids=np.asarray([1201], dtype=np.uint64),
        present=np.asarray([True], dtype=bool),
        feasible=np.asarray([False], dtype=bool),
        residuals=np.asarray([-1.0], dtype=np.float32),
        action_ids=np.asarray([6], dtype=np.int16),
        argument_coordinates=item_coordinates,
        argument_values=item_values,
        cognition_ordinals=np.asarray([1], dtype=np.int32),
        alive=simulation.entities.alive,
        world_entity_ids=simulation.entities.entity_id,
        world_subject_ids=simulation.entities.primary_subject_id,
        tick=1,
    )
    seeded_id = int(owner.view(rows, tick=1).normalized().objective_item_identity[0, 0])

    _run_integration_tick(runtime, simulation, information, rows)

    candidates = runtime.last_emitted_action_candidates
    assert candidates is not None
    assert candidates.entity_reference_entity_ids.tolist() == [201]
    assert candidates.objective_item_parent_ids.tolist() == [seeded_id]
    assert runtime.last_candidate_route_accounting is not None
    assert runtime.last_candidate_route_accounting.objective_item_continuation_rows == 1
    assert runtime.last_candidate_route_accounting.objective_item_continuation_drops == 0

    retained = owner.view(rows, tick=1).normalized()
    child_slots = np.flatnonzero(
        retained.objective_item_valid[0]
        & (retained.objective_item_parent_identity[0] == np.uint64(seeded_id))
    )
    assert child_slots.size >= 1
    assert np.all(retained.objective_item_target_entity_ids[0, child_slots] == 201)
