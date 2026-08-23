from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest

import se.runtime.subject_vm_activation as activation_adapter
from tests.test_subject_vm_entity_relation_working_set import _r2_config
from se.subject_vm import (
    SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
    SUBJECT_VM_CANDIDATE_RESULT_ARGUMENT_WIDTH,
    SUBJECT_VM_ENTITY_RELATION_CANDIDATE_RESULT_INPUT_PORT_SCHEMA,
    SUBJECT_VM_ENTITY_RELATION_WORKING_SET_INPUT_PORT_SCHEMA,
    SubjectVMEntityRelationWorkingSetOwner,
    SubjectVMRuntime,
    build_objective_input_ports,
    subject_vm_input_port_names,
    subject_vm_input_port_width,
    validate_subject_vm_config,
)


def _world() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    return (
        np.asarray([True, True, True, False], dtype=bool),
        np.asarray([101, 201, 301, 0], dtype=np.uint64),
        np.asarray([1101, 1201, 1301, 0], dtype=np.uint64),
    )


def _args(coordinate: int = -1, value: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
    coordinates = np.full(
        (1, SUBJECT_VM_CANDIDATE_RESULT_ARGUMENT_WIDTH), -1, dtype=np.int16
    )
    values = np.zeros_like(coordinates, dtype=np.float32)
    if coordinate >= 0:
        coordinates[0, 0] = np.int16(coordinate)
        values[0, 0] = np.float32(value)
    return coordinates, values


def _owner() -> SubjectVMEntityRelationWorkingSetOwner:
    alive, entity_ids, subject_ids = _world()
    owner = SubjectVMEntityRelationWorkingSetOwner(
        entity_capacity=3, relation_capacity=1, retention_ticks=4, row_capacity=4
    )
    rows = np.asarray([0], dtype=np.int32)
    owner.initialize_rows(rows, entity_ids[:1], subject_ids[:1])
    owner.refresh_observations(
        rows=rows,
        owner_entity_ids=entity_ids[:1],
        owner_subject_ids=subject_ids[:1],
        owner_energy_ratio=np.asarray([0.2], dtype=np.float32),
        observed_entity_ids=np.zeros((1, 1), dtype=np.uint64),
        observed_energy_ratio=np.zeros((1, 1), dtype=np.float32),
        observed_mask=np.zeros((1, 1), dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=1,
    )
    owner.record_candidate_references(
        rows=rows,
        target_entity_ids=np.asarray([201], dtype=np.uint64),
        target_subject_ids=np.asarray([1201], dtype=np.uint64),
        present=np.asarray([True], dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=1,
    )
    owner.record_candidate_references(
        rows=rows,
        target_entity_ids=np.asarray([301], dtype=np.uint64),
        target_subject_ids=np.asarray([1301], dtype=np.uint64),
        present=np.asarray([True], dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=1,
    )
    return owner


def _write_result(
    owner: SubjectVMEntityRelationWorkingSetOwner,
    *,
    slot: int,
    target_id: int,
    residual: float,
    feasible: bool,
    ordinal: int,
    coordinate: int = 0,
) -> None:
    alive, entity_ids, subject_ids = _world()
    coordinates, values = _args(coordinate, 0.5)
    owner.record_candidate_results(
        rows=np.asarray([0], dtype=np.int32),
        present=np.asarray([True], dtype=bool),
        feasible=np.asarray([feasible], dtype=bool),
        residuals=np.asarray([residual], dtype=np.float32),
        action_ids=np.asarray([6], dtype=np.int16),
        entity_reference_slots=np.asarray([slot], dtype=np.int16),
        entity_reference_entity_ids=np.asarray([target_id], dtype=np.uint64),
        argument_coordinates=coordinates,
        argument_values=values,
        cognition_ordinals=np.asarray([ordinal], dtype=np.int32),
        tick=2,
    )


def test_candidate_results_keep_goal_like_owner_and_A_B_facts_without_comparison() -> None:
    owner = _owner()
    view = owner.view(np.asarray([0], dtype=np.int32), tick=1).normalized()
    a_slot = int(np.flatnonzero(view.entity_ids[0] == np.uint64(201))[0])
    b_slot = int(np.flatnonzero(view.entity_ids[0] == np.uint64(301))[0])

    # The owner-local result is the rejected reproduction/candidate state.  A
    # and B occupy their own existing addresses; no result is selected as a
    # winner and no semantic Goal label is introduced.
    _write_result(owner, slot=-1, target_id=0, residual=-0.3, feasible=False, ordinal=1)
    _write_result(owner, slot=a_slot, target_id=201, residual=-0.2, feasible=False, ordinal=2)
    _write_result(owner, slot=b_slot, target_id=301, residual=0.4, feasible=True, ordinal=3)

    retained = owner.view(np.asarray([0], dtype=np.int32), tick=2).normalized()
    assert retained.candidate_result_valid.tolist() == [[True, True, True]]
    assert retained.candidate_result_residual[0].tolist() == pytest.approx(
        [-0.3, -0.2, 0.4]
    )
    assert retained.candidate_result_feasible[0].tolist() == [False, False, True]
    assert retained.candidate_result_cognition_ordinals[0].tolist() == [1, 2, 3]
    assert owner.diagnostics()["candidate_result_comparison"] is False

    features = retained.neural_input_values(include_candidate_results=True)
    assert features.shape[1] == 3 * 6 + 1 * (2 + 2 * 3) + 3 * 4
    np.testing.assert_allclose(
        features[0, -12:].reshape(3, 4),
        np.asarray(
            [
                [1.0, 0.0, -0.3, 0.0],
                [1.0, 0.0, -0.2, 0.0],
                [1.0, 1.0, 0.4, 0.0],
            ],
            dtype=np.float32,
        ),
    )


def test_candidate_result_refresh_expiry_and_slot_eviction_clear_facts() -> None:
    owner = _owner()
    view = owner.view(np.asarray([0], dtype=np.int32), tick=1).normalized()
    a_slot = int(np.flatnonzero(view.entity_ids[0] == np.uint64(201))[0])
    _write_result(owner, slot=a_slot, target_id=201, residual=-0.2, feasible=False, ordinal=1)
    alive, entity_ids, subject_ids = _world()

    # Refresh the addressed entity without touching the result timestamp; this
    # separates entity-address retention from candidate-result expiry.
    owner.refresh_observations(
        rows=np.asarray([0], dtype=np.int32),
        owner_entity_ids=entity_ids[:1],
        owner_subject_ids=subject_ids[:1],
        owner_energy_ratio=np.asarray([0.2], dtype=np.float32),
        observed_entity_ids=np.asarray([[201]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[0.2]], dtype=np.float32),
        observed_mask=np.asarray([[True]], dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=3,
    )

    expired = owner.refresh_observations(
        rows=np.asarray([0], dtype=np.int32),
        owner_entity_ids=entity_ids[:1],
        owner_subject_ids=subject_ids[:1],
        owner_energy_ratio=np.asarray([0.2], dtype=np.float32),
        observed_entity_ids=np.asarray([[201]], dtype=np.uint64),
        observed_energy_ratio=np.asarray([[0.2]], dtype=np.float32),
        observed_mask=np.asarray([[True]], dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=6,
    ).normalized()
    assert not np.any(expired.candidate_result_valid)
    assert owner.accounting.candidate_result_expired == 1

    # In a separate one-external-slot owner, normal entity eviction must clear
    # the linked result as well.
    evict_owner = SubjectVMEntityRelationWorkingSetOwner(
        entity_capacity=2, relation_capacity=1, retention_ticks=4, row_capacity=4
    )
    rows = np.asarray([0], dtype=np.int32)
    evict_owner.initialize_rows(rows, entity_ids[:1], subject_ids[:1])
    evict_owner.refresh_observations(
        rows=rows,
        owner_entity_ids=entity_ids[:1],
        owner_subject_ids=subject_ids[:1],
        owner_energy_ratio=np.asarray([0.2], dtype=np.float32),
        observed_entity_ids=np.zeros((1, 1), dtype=np.uint64),
        observed_energy_ratio=np.zeros((1, 1), dtype=np.float32),
        observed_mask=np.zeros((1, 1), dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=7,
    )
    evict_owner.record_candidate_references(
        rows=np.asarray([0], dtype=np.int32),
        target_entity_ids=np.asarray([201], dtype=np.uint64),
        target_subject_ids=np.asarray([1201], dtype=np.uint64),
        present=np.asarray([True], dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=7,
    )
    view = evict_owner.view(np.asarray([0], dtype=np.int32), tick=7).normalized()
    a_slot = int(np.flatnonzero(view.entity_ids[0] == np.uint64(201))[0])
    _write_result(evict_owner, slot=a_slot, target_id=201, residual=-0.2, feasible=False, ordinal=2)
    evict_owner.record_candidate_references(
        rows=np.asarray([0], dtype=np.int32),
        target_entity_ids=np.asarray([301], dtype=np.uint64),
        target_subject_ids=np.asarray([1301], dtype=np.uint64),
        present=np.asarray([True], dtype=bool),
        alive=alive,
        world_entity_ids=entity_ids,
        world_subject_ids=subject_ids,
        tick=8,
    )
    after_eviction = evict_owner.view(np.asarray([0], dtype=np.int32), tick=8).normalized()
    assert 201 not in after_eviction.entity_ids[0].tolist()
    assert not np.any(after_eviction.candidate_result_valid[:, 1:])


def test_candidate_result_input_schema_is_opt_in_and_checkpoint_compatible() -> None:
    base = _r2_config()
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_CANDIDATE_RESULT_INPUT_PORT_SCHEMA,
        entity_reference_capacity=3,
        relation_reference_capacity=1,
        reference_retention_ticks=4,
        entity_reference_token_ports=(0, 1, 2),
        relation_reference_token_ports=(3,),
    )
    cfg = replace(base, activation=activation)
    validate_subject_vm_config(cfg)
    assert subject_vm_input_port_width(activation) == 54
    names = subject_vm_input_port_names(activation)
    assert len(names) == 54
    assert "entity-reference-1-result-residual" in names

    owner = _owner()
    view = owner.view(np.asarray([0], dtype=np.int32), tick=1)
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
        activation_config=activation,
        entity_relation_working_set=view,
    )
    assert inputs.shape == (1, 54)


def _integration_config(*, candidate_results: bool):
    base = _r2_config()
    activation = replace(
        base.activation,
        input_port_schema=(
            SUBJECT_VM_ENTITY_RELATION_CANDIDATE_RESULT_INPUT_PORT_SCHEMA
            if candidate_results
            else SUBJECT_VM_ENTITY_RELATION_WORKING_SET_INPUT_PORT_SCHEMA
        ),
        candidate_action_token_ports=tuple(range(8, 16)),
        candidate_argument_token_ports=(16, 17, 18),
        pre_mask_candidate_evaluation_enabled=True,
    )
    feedback_ingress = replace(
        base.feedback_ingress,
        candidate_residual_schema=SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
        candidate_residual_clip=8.0,
    )
    cfg = replace(
        base,
        activation=activation,
        trace=replace(base.trace, token_width=24),
        feedback_ingress=feedback_ingress,
    )
    validate_subject_vm_config(cfg)
    return cfg


def _integration_fixture(cfg):
    rows = np.asarray([0], dtype=np.int32)
    entity_ids = np.asarray([101, 201], dtype=np.uint64)
    subject_ids = np.asarray([1101, 1201], dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    storage = runtime.storage
    assert storage is not None
    # Two graph nodes emit one canonical REPRODUCE action (port 14 = action 6)
    # and one ordinary argument coordinate.  No target or winner is supplied.
    for node, trace_port in ((0, 14), (1, 16)):
        storage.node_expressed[0, node] = True
        storage.node_activation_period[0, node] = np.uint16(1)
        storage.node_input_port[0, node] = np.int16(0)
        storage.node_input_gate[0, node] = np.float32(1.0)
        storage.node_trace_port[0, node] = np.int16(trace_port)
        storage.node_trace_gate[0, node] = np.float32(1.0)
    storage.validate_internal()

    class Entities:
        pass

    entities = Entities()
    entities.alive = np.asarray([True, True], dtype=bool)
    entities.entity_id = entity_ids
    entities.primary_subject_id = subject_ids
    entities.integrity = np.ones(2, dtype=np.float32)
    entities.fertility = np.ones(2, dtype=np.float32)
    entities.memory = np.zeros((2, 4), dtype=np.float32)
    entities.genotype = np.zeros((2, 7), dtype=np.float32)
    entities.energy = np.asarray([1.0, 5.0], dtype=np.float32)
    entities.resource_store = np.zeros((2, 4), dtype=np.float32)
    sim_cfg = SimpleNamespace(
        entities=SimpleNamespace(
            max_energy=10.0,
            reproduction_schema="legacy-fixed-threshold-loss-v1",
            reproduction_cost=1.0,
            reproduction_threshold=2.0,
            reproduction_parent_reserve=0.0,
            reproduction_investment_levels=(0.0,),
        ),
        environment=SimpleNamespace(
            resource_capacity=np.ones(4, dtype=np.float32) * 10.0
        ),
        social=SimpleNamespace(
            share_schema="energy-and-raw-resource-need-balanced-v1"
        ),
    )
    simulation = SimpleNamespace(
        subject_vm=runtime,
        tick=1,
        execution_backend="cpu",
        requested_backend="cpu",
        cfg=sim_cfg,
        entities=entities,
        knowledge=SimpleNamespace(observation=None),
        _stage_subject_vm_activation_contribution_trace=lambda _value: None,
        _subject_vm_activation_contribution_rows=lambda active: np.asarray(
            active, dtype=np.int32
        ),
    )
    information = SimpleNamespace(
        signals=np.zeros((1, 3), dtype=np.float32),
        subject_vm_signals=None,
        uncertainty=np.zeros((1, 3), dtype=np.float32),
        partner_energy=np.asarray([[5.0]], dtype=np.float32),
        partner_mask=np.asarray([[True]], dtype=bool),
        partner_entity_id=np.asarray([[201]], dtype=np.uint64),
    )
    return runtime, simulation, information, rows


def _run_integration_tick(runtime, simulation, information, rows):
    result = activation_adapter.subject_vm_action_potentials(
        simulation,
        rows,
        np.asarray([1.0], dtype=np.float32),
        np.zeros((1, 4), dtype=np.float32),
        information,
    )
    runtime.discard_pending_activation_metadata()
    return result


def test_runtime_candidate_result_flows_from_graph_to_next_tick_and_legacy_isolated(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cfg = _integration_config(candidate_results=True)
    runtime, simulation, information, rows = _integration_fixture(cfg)
    first_inputs: list[np.ndarray] = []
    first_activate = runtime.activate

    def capture_first(**kwargs):
        first_inputs.append(np.asarray(kwargs["input_values"], dtype=np.float32).copy())
        return first_activate(**kwargs)

    monkeypatch.setattr(runtime, "activate", capture_first)
    result = _run_integration_tick(runtime, simulation, information, rows)
    assert result is not None and result.shape == (1, 8)
    candidates = runtime.last_emitted_action_candidates
    assert candidates is not None
    assert candidates.rows.tolist() == [0]
    assert candidates.action_ids.tolist() == [6]
    assert candidates.argument_coordinates.tolist() == [[0]]
    assert candidates.cognition_ordinals.tolist() == [3]
    retained = runtime.entity_relation_working_set_owner.view(rows, tick=1).normalized()
    assert retained.candidate_result_valid[0, 0]
    assert not bool(retained.candidate_result_feasible[0, 0])
    assert retained.candidate_result_residual[0, 0] == pytest.approx(-1.0)
    assert first_inputs and first_inputs[0].shape == (1, 54)

    # The next world tick reads the previous result before the new candidate is
    # evaluated.  All microsteps reuse this same immutable view.
    simulation.tick = 2
    next_views: list[object] = []
    next_inputs: list[np.ndarray] = []
    next_activate = runtime.activate

    def capture_next(**kwargs):
        next_views.append(kwargs["entity_relation_working_set"])
        next_inputs.append(np.asarray(kwargs["input_values"], dtype=np.float32).copy())
        return next_activate(**kwargs)

    monkeypatch.setattr(runtime, "activate", capture_next)
    _run_integration_tick(runtime, simulation, information, rows)
    assert len(next_views) >= 2
    assert all(view is next_views[0] for view in next_views)
    assert next_views[0].candidate_result_valid[0, 0]
    assert next_views[0].candidate_result_residual[0, 0] == pytest.approx(-1.0)
    np.testing.assert_allclose(
        next_inputs[0][0, -12:-8],
        np.asarray([1.0, 0.0, -1.0, 0.25], dtype=np.float32),
    )

    # Switching back to the legacy R2 schema keeps the same graph candidate
    # and ordinary 42-wide ingress, but the optional result facts stay absent.
    legacy_cfg = _integration_config(candidate_results=False)
    legacy_runtime, legacy_simulation, legacy_information, legacy_rows = _integration_fixture(
        legacy_cfg
    )
    legacy_inputs: list[np.ndarray] = []
    legacy_base_activate = legacy_runtime.activate

    def capture_legacy(**kwargs):
        legacy_inputs.append(np.asarray(kwargs["input_values"], dtype=np.float32).copy())
        return legacy_base_activate(**kwargs)

    monkeypatch.setattr(legacy_runtime, "activate", capture_legacy)
    _run_integration_tick(
        legacy_runtime, legacy_simulation, legacy_information, legacy_rows
    )
    assert legacy_inputs and legacy_inputs[0].shape == (1, 42)
    legacy_view = legacy_runtime.entity_relation_working_set_owner.view(
        legacy_rows, tick=1
    ).normalized()
    assert not np.any(legacy_view.candidate_result_valid)
    np.testing.assert_allclose(legacy_inputs[0], first_inputs[0][:, :42])


def test_ordered_candidate_residual_is_available_to_each_next_activation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Each ordered graph emission gets the ordinary residual ingress seam.

    This is deliberately a transport/lifecycle assertion, not a candidate
    winner assertion: all emitted rows remain in cognition order and the
    staged batch is merely consumed by the next activation.
    """

    cfg = _integration_config(candidate_results=True)
    runtime, simulation, information, rows = _integration_fixture(cfg)
    observed_staged: list[tuple[np.ndarray, np.ndarray] | None] = []
    base_activate = runtime.activate

    def capture_activation(**kwargs):
        staged = runtime._staged_candidate_residuals
        observed_staged.append(
            None
            if staged is None
            else (
                np.asarray(staged.rows, dtype=np.int32).copy(),
                np.asarray(staged.residuals, dtype=np.float32).copy(),
            )
        )
        return base_activate(**kwargs)

    monkeypatch.setattr(runtime, "activate", capture_activation)
    _run_integration_tick(runtime, simulation, information, rows)

    # The initial activation has no prior candidate; each bounded internal
    # activation sees the residual staged by its predecessor.
    assert len(observed_staged) == 3
    assert observed_staged[0] is None
    for staged in observed_staged[1:]:
        assert staged is not None
        staged_rows, staged_residuals = staged
        np.testing.assert_array_equal(staged_rows, np.asarray([0], dtype=np.int32))
        np.testing.assert_allclose(staged_residuals, np.asarray([-1.0], dtype=np.float32))

    trace = runtime.last_cognitive_microstep_trace
    assert trace is not None
    candidate_steps = trace["candidate_feedback_steps"]
    assert len(candidate_steps) == 3
    assert [step["cognition_ordinals"] for step in candidate_steps] == [
        (1,),
        (2,),
        (3,),
    ]
    assert all(step["feasible"] == (False,) for step in candidate_steps)
