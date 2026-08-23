from __future__ import annotations

from dataclasses import replace
import numpy as np
import pytest

import se.runtime.subject_vm_activation as activation_adapter
from se.subject_vm import (
    SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_DISABLED_SCHEMA,
    SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH,
    SubjectVMCognitionOperationBatch,
    SubjectVMEntityRelationWorkingSetOwner,
    SubjectVMRuntime,
    validate_subject_vm_config,
)
from tests.test_subject_vm_candidate_result_persistence import (
    _integration_config,
    _integration_fixture,
)


def _objective_config():
    base = _integration_config(candidate_results=False)
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
        objective_item_capacity=4,
    )
    cfg = replace(base, activation=activation)
    validate_subject_vm_config(cfg)
    return cfg


def _operation(
    *,
    rows: tuple[int, ...] = (0,),
    ordinals: tuple[int, ...] = (1,),
    emitted: tuple[bool, ...] = (True,),
    action_ports: tuple[int, ...] = (),
    entity_ids: tuple[int, ...] | None = None,
    subject_ids: tuple[int, ...] | None = None,
    item_slots: tuple[int, ...] | None = None,
    item_ids: tuple[int, ...] | None = None,
    item_targets: tuple[int, ...] | None = None,
    item_target_subjects: tuple[int, ...] | None = None,
    invalid_items: tuple[bool, ...] | None = None,
) -> SubjectVMCognitionOperationBatch:
    count = len(rows)
    tokens = np.zeros((count, 24), dtype=np.float32)
    for row_index, port in enumerate(action_ports):
        tokens[row_index, port] = 1.0
    query_mask = np.zeros_like(tokens, dtype=bool)
    query_mask[:, 20] = True
    return SubjectVMCognitionOperationBatch(
        schema=SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
        operation_source="test-neutral-cognition-item",
        tick=1,
        rows=np.asarray(rows, dtype=np.int32),
        cognition_ordinals=np.asarray(ordinals, dtype=np.int32),
        emitted=np.asarray(emitted, dtype=bool),
        operation_tokens=tokens,
        query_coordinate_mask=query_mask,
        entity_reference_slots=(
            np.full(count, -1, dtype=np.int16)
            if entity_ids is None
            else np.zeros(count, dtype=np.int16)
        ),
        entity_reference_entity_ids=np.zeros(count, dtype=np.uint64)
        if entity_ids is None
        else np.asarray(entity_ids, dtype=np.uint64),
        entity_reference_subject_ids=np.zeros(count, dtype=np.uint64)
        if subject_ids is None
        else np.asarray(subject_ids, dtype=np.uint64),
        objective_item_reference_slots=(
            np.full(count, -1, dtype=np.int16)
            if item_slots is None
            else np.asarray(item_slots, dtype=np.int16)
        ),
        objective_item_reference_ids=np.zeros(count, dtype=np.uint64)
        if item_ids is None
        else np.asarray(item_ids, dtype=np.uint64),
        objective_item_target_entity_ids=np.zeros(count, dtype=np.uint64)
        if item_targets is None
        else np.asarray(item_targets, dtype=np.uint64),
        objective_item_target_subject_ids=np.zeros(count, dtype=np.uint64)
        if item_target_subjects is None
        else np.asarray(item_target_subjects, dtype=np.uint64),
        objective_item_reference_invalid=np.zeros(count, dtype=bool)
        if invalid_items is None
        else np.asarray(invalid_items, dtype=bool),
    )


def _record(simulation, operation, *, evaluated=None, candidates=None) -> None:
    activation_adapter._record_objective_item_operations(
        simulation,
        operation=operation,
        evaluated=evaluated,
        candidates=candidates,
    )


def _refresh_owner(runtime, simulation, rows) -> None:
    owner = runtime.entity_relation_working_set_owner
    assert owner is not None
    owner.refresh_observations(
        rows=rows,
        owner_entity_ids=simulation.entities.entity_id[rows],
        owner_subject_ids=simulation.entities.primary_subject_id[rows],
        owner_energy_ratio=np.ones(rows.size, dtype=np.float32) * 0.1,
        observed_entity_ids=np.asarray([[201]], dtype=np.uint64)[: rows.size],
        observed_energy_ratio=np.ones((rows.size, 1), dtype=np.float32) * 0.5,
        observed_mask=np.ones((rows.size, 1), dtype=bool),
        alive=simulation.entities.alive,
        world_entity_ids=simulation.entities.entity_id,
        world_subject_ids=simulation.entities.primary_subject_id,
        tick=1,
    )


def test_live_no_action_operation_persists_neutral_owner_item() -> None:
    cfg = _objective_config()
    runtime, simulation, _information, rows = _integration_fixture(cfg)
    # Keep the graph-emitted cognition token but remove the fixture's Action
    # trace.  This exercises the production pre-mask seam with no candidate.
    storage = runtime.storage
    assert storage is not None
    storage.node_trace_gate[0, 0] = np.float32(0.0)

    activation_adapter.subject_vm_action_potentials(
        simulation,
        rows,
        np.asarray([1.0], dtype=np.float32),
        np.zeros((1, 4), dtype=np.float32),
        _information,
    )
    assert runtime.last_emitted_action_candidates is None
    view = runtime.entity_relation_working_set_owner.view(rows, tick=1).normalized()
    active = np.flatnonzero(view.objective_item_valid[0])
    neutral = active[view.objective_item_action_ids[0, active] == -1]
    assert neutral.size >= 1
    slot = int(neutral[-1])
    assert not bool(view.objective_item_feasible[0, slot])
    assert float(view.objective_item_residual[0, slot]) == 0.0
    features = view.neural_objective_item_values().reshape(1, 4, -1)[0]
    assert any(np.allclose(row, [1.0, 0.0, 0.0, 0.0]) for row in features)


def test_live_no_action_item_does_not_depend_on_pre_mask_residual_route() -> None:
    """The generic item carrier remains active when the narrow residual route is off."""

    base = _integration_config(candidate_results=False)
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_INPUT_PORT_SCHEMA,
        objective_item_capacity=4,
        pre_mask_candidate_evaluation_enabled=False,
    )
    feedback_ingress = replace(
        base.feedback_ingress,
        candidate_residual_schema=SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_DISABLED_SCHEMA,
        candidate_residual_clip=0.0,
    )
    cfg = replace(base, activation=activation, feedback_ingress=feedback_ingress)
    validate_subject_vm_config(cfg)
    runtime, simulation, _information, rows = _integration_fixture(cfg)
    storage = runtime.storage
    assert storage is not None
    # Keep one content-bearing operation while removing every Action trace;
    # the production adapter must still assign an owner-issued item.
    storage.node_trace_gate[0, 0] = np.float32(0.0)

    result = activation_adapter.subject_vm_action_potentials(
        simulation,
        rows,
        np.asarray([1.0], dtype=np.float32),
        np.zeros((1, 4), dtype=np.float32),
        _information,
    )
    assert result is not None
    view = runtime.entity_relation_working_set_owner.view(rows, tick=1).normalized()
    active = np.flatnonzero(view.objective_item_valid[0])
    assert active.size == 3
    assert np.all(view.objective_item_action_ids[0, active] == -1)
    assert np.allclose(view.objective_item_residual[0, active], 0.0)


def test_no_action_continuation_uses_exact_parent_and_target_sidecar() -> None:
    cfg = _objective_config()
    runtime, simulation, _information, rows = _integration_fixture(cfg)
    _refresh_owner(runtime, simulation, rows)
    first = _operation(entity_ids=(201,), subject_ids=(1201,), ordinals=(1,))
    _record(simulation, first)
    owner = runtime.entity_relation_working_set_owner
    first_view = owner.view(rows, tick=1).normalized()
    first_slot = int(np.flatnonzero(first_view.objective_item_valid[0])[0])
    first_id = int(first_view.objective_item_identity[0, first_slot])

    child = _operation(
        ordinals=(2,),
        entity_ids=(201,),
        subject_ids=(1201,),
        item_slots=(first_slot,),
        item_ids=(first_id,),
        item_targets=(201,),
        item_target_subjects=(1201,),
    )
    _record(simulation, child)
    retained = owner.view(rows, tick=1).normalized()
    child_slots = np.flatnonzero(
        retained.objective_item_valid[0]
        & (retained.objective_item_parent_identity[0] == np.uint64(first_id))
    )
    assert child_slots.size == 1
    child_slot = int(child_slots[0])
    assert int(retained.objective_item_target_entity_ids[0, child_slot]) == 201
    assert int(retained.objective_item_target_subject_ids[0, child_slot]) == 1201


def test_invalid_no_action_identity_and_row_drift_fail_closed() -> None:
    cfg = _objective_config()
    runtime, simulation, _information, rows = _integration_fixture(cfg)
    _refresh_owner(runtime, simulation, rows)
    invalid = _operation(invalid_items=(True,))
    _record(simulation, invalid)
    assert not np.any(runtime.entity_relation_working_set_owner.view(rows, tick=1).objective_item_valid)
    stale = _operation(entity_ids=(999,), subject_ids=(999,))
    _record(simulation, stale)
    remapped = _operation(entity_ids=(201,), subject_ids=(999,))
    _record(simulation, remapped)
    assert not np.any(runtime.entity_relation_working_set_owner.view(rows, tick=1).objective_item_valid)

    drifted = _operation(rows=(1,))
    with pytest.raises(ValueError, match="initialized owner row"):
        _record(simulation, drifted)


def test_disabled_objective_item_schema_does_not_persist_neutral_items() -> None:
    cfg = _integration_config(candidate_results=False)
    runtime, simulation, _information, rows = _integration_fixture(cfg)
    _refresh_owner(runtime, simulation, rows)
    _record(simulation, _operation())
    owner = runtime.entity_relation_working_set_owner
    assert owner is not None
    assert not np.any(owner.view(rows, tick=1).objective_item_valid)


def test_no_action_eviction_and_expiry_retain_owner_lifecycle_contract() -> None:
    owner = SubjectVMEntityRelationWorkingSetOwner(
        entity_capacity=2,
        relation_capacity=1,
        retention_ticks=2,
        row_capacity=2,
        objective_item_capacity=1,
    )
    rows = np.asarray([0], dtype=np.int32)
    world_ids = np.asarray([101, 201], dtype=np.uint64)
    subject_ids = np.asarray([1101, 1201], dtype=np.uint64)
    alive = np.asarray([True, True], dtype=bool)
    owner.initialize_rows(rows, world_ids[:1], subject_ids[:1])
    owner.refresh_observations(
        rows=rows,
        owner_entity_ids=world_ids[:1],
        owner_subject_ids=subject_ids[:1],
        owner_energy_ratio=np.asarray([0.1], dtype=np.float32),
        observed_entity_ids=np.asarray([[201]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[0.5]], dtype=np.float32),
        observed_mask=np.asarray([[True]], dtype=bool),
        alive=alive,
        world_entity_ids=world_ids,
        world_subject_ids=subject_ids,
        tick=1,
    )
    args = np.full((1, SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH), -1, dtype=np.int16)
    values = np.zeros_like(args, dtype=np.float32)
    owner.record_objective_items(
        rows=rows,
        item_ids=np.zeros(1, dtype=np.uint64),
        parent_item_ids=np.zeros(1, dtype=np.uint64),
        item_kinds=np.zeros(1, dtype=np.int16),
        target_entity_ids=np.zeros(1, dtype=np.uint64),
        target_subject_ids=np.zeros(1, dtype=np.uint64),
        present=np.ones(1, dtype=bool),
        feasible=np.zeros(1, dtype=bool),
        residuals=np.zeros(1, dtype=np.float32),
        action_ids=np.full(1, -1, dtype=np.int16),
        argument_coordinates=args,
        argument_values=values,
        cognition_ordinals=np.ones(1, dtype=np.int32),
        alive=alive,
        world_entity_ids=world_ids,
        world_subject_ids=subject_ids,
        tick=1,
    )
    assert np.any(owner.view(rows, tick=1).objective_item_valid)
    owner.record_objective_items(
        rows=rows,
        item_ids=np.zeros(1, dtype=np.uint64),
        parent_item_ids=np.zeros(1, dtype=np.uint64),
        item_kinds=np.zeros(1, dtype=np.int16),
        target_entity_ids=np.zeros(1, dtype=np.uint64),
        target_subject_ids=np.zeros(1, dtype=np.uint64),
        present=np.ones(1, dtype=bool),
        feasible=np.zeros(1, dtype=bool),
        residuals=np.zeros(1, dtype=np.float32),
        action_ids=np.full(1, -1, dtype=np.int16),
        argument_coordinates=args,
        argument_values=values,
        cognition_ordinals=np.asarray([2], dtype=np.int32),
        alive=alive,
        world_entity_ids=world_ids,
        world_subject_ids=subject_ids,
        tick=2,
    )
    retained = owner.view(rows, tick=2).normalized()
    assert retained.objective_item_cognition_ordinals[0].tolist() == [2]
    owner.refresh_observations(
        rows=rows,
        owner_entity_ids=world_ids[:1],
        owner_subject_ids=subject_ids[:1],
        owner_energy_ratio=np.asarray([0.1], dtype=np.float32),
        observed_entity_ids=np.asarray([[201]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[0.5]], dtype=np.float32),
        observed_mask=np.asarray([[True]], dtype=bool),
        alive=alive,
        world_entity_ids=world_ids,
        world_subject_ids=subject_ids,
        tick=4,
    )
    expired = owner.view(rows, tick=4).normalized()
    assert not np.any(expired.objective_item_valid)
