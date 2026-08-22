"""Focused contracts for the neutral parameterized SHARE world operator."""
from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import numpy as np

from se.cfg import load_config
from se.execution import ActionResolutionSnapshot, DeterministicActionConflictResolver
from se.intents import ActionIntentBatch, FailureReason, empty_resolutions
from se.policy import Action
from se.subject_vm import (
    SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
    SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
    SubjectVMActionCandidateBatch,
    SubjectVMRuntime,
    evaluate_action_candidates,
)
from tests.test_subject_vm_action_candidate_r3 import _config_with_ingress


def _runtime() -> SubjectVMRuntime:
    cfg = _config_with_ingress()
    cfg = replace(
        cfg,
        feedback_ingress=replace(
            cfg.feedback_ingress,
            candidate_residual_schema=SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
            candidate_residual_clip=10.0,
        ),
    )
    return SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=4,
        active_rows=np.asarray([0, 1, 2], dtype=np.int32),
        entity_ids=np.asarray([11, 12, 13, 14], dtype=np.uint64),
        subject_ids=np.asarray([101, 102, 103, 104], dtype=np.uint64),
    )


def _intent(
    owners: list[int],
    targets: list[int],
    *,
    coordinates: np.ndarray | None = None,
    values: np.ndarray | None = None,
) -> ActionIntentBatch:
    count = len(owners)
    return ActionIntentBatch(
        intent_id=np.arange(1, count + 1, dtype=np.uint64),
        carrier_index=np.asarray(owners, dtype=np.int32),
        carrier_id=(np.asarray(owners, dtype=np.uint64) + 10),
        action=np.full(count, int(Action.SHARE), dtype=np.int16),
        target_index=np.asarray(targets, dtype=np.int32),
        direction_x=np.zeros(count, dtype=np.float32),
        direction_y=np.zeros(count, dtype=np.float32),
        sampled_probability=np.ones(count, dtype=np.float32),
        submit_tick=3,
        argument_coordinates=coordinates,
        argument_values=values,
    )


def _snapshot(energy: list[float], *, alive: list[bool] | None = None, stores=None, capacities=None):
    count = len(energy)
    return ActionResolutionSnapshot(
        active=np.flatnonzero(np.asarray(alive if alive is not None else [True] * count)),
        cells=np.zeros(count, dtype=np.int32),
        entity_id=np.arange(100, 100 + count, dtype=np.uint64),
        alive=np.asarray(alive if alive is not None else [True] * count, dtype=bool),
        energy=np.asarray(energy, dtype=np.float32),
        fertility=np.ones(count, dtype=np.float32),
        primary_subject_id=np.zeros(count, dtype=np.uint64),
        free_slot_count=0,
        resource_store=None if stores is None else np.asarray(stores, dtype=np.float32),
        resource_store_capacity=(
            None if capacities is None else np.asarray(capacities, dtype=np.float32)
        ),
    )


def test_pre_mask_energy_deficit_is_a_fact_and_row_staging_preserves_it() -> None:
    candidates = SubjectVMActionCandidateBatch(
        schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        rows=np.asarray([1], dtype=np.int32),
        action_ids=np.asarray([int(Action.REPRODUCE)], dtype=np.int16),
        entity_reference_slots=np.asarray([-1], dtype=np.int16),
        argument_coordinates=np.full((1, 1), -1, dtype=np.int16),
        cognition_ordinals=np.asarray([1], dtype=np.int32),
    )
    residual = evaluate_action_candidates(
        candidates,
        supply=np.asarray([2.0], dtype=np.float32),
        demand=np.asarray([5.0], dtype=np.float32),
    )
    assert residual.feasible.tolist() == [False]
    assert residual.residuals.tolist() == [-3.0]

    runtime = _runtime()
    runtime.stage_candidate_residuals_for_rows(np.asarray([0, 1, 2], dtype=np.int32), residual)
    staged = runtime._staged_candidate_residuals
    assert staged is not None
    assert staged.rows.tolist() == [0, 1, 2]
    assert staged.present.tolist() == [False, True, False]
    assert staged.residuals.tolist() == [0.0, -3.0, 0.0]


def test_parameterized_target_permutation_uses_stable_ids_not_input_order() -> None:
    cfg = load_config("configs/mvp_small.json")
    snapshot = _snapshot([2.0, 4.0, 1.0])
    resolver = DeterministicActionConflictResolver(cfg)
    coordinates = np.zeros((2, 1), dtype=np.int16)
    values = np.full((2, 1), 1.0, dtype=np.float32)
    first = _intent([0, 2], [1, 1], coordinates=coordinates, values=values)
    second = _intent([2, 0], [1, 1], coordinates=coordinates[::-1], values=values[::-1])
    first_plan = resolver._resolve_shares(snapshot, first, empty_resolutions(first))
    second_plan = resolver._resolve_shares(snapshot, second, empty_resolutions(second))
    first_by_id = {
        int(first.carrier_id[row]): float(first_plan.amounts[index])
        for index, row in enumerate(first_plan.rows.tolist())
    }
    second_by_id = {
        int(second.carrier_id[row]): float(second_plan.amounts[index])
        for index, row in enumerate(second_plan.rows.tolist())
    }
    assert first_plan.rows.tolist() == [0, 1]
    assert second_plan.rows.tolist() == [1, 0]
    assert first_by_id == second_by_id


def test_stale_or_dead_parameterized_target_fails_closed() -> None:
    cfg = load_config("configs/mvp_small.json")
    intents = _intent(
        [0, 0],
        [2, 9],
        coordinates=np.zeros((2, 1), dtype=np.int16),
        values=np.ones((2, 1), dtype=np.float32),
    )
    resolutions = empty_resolutions(intents)
    plan = DeterministicActionConflictResolver(cfg)._resolve_shares(
        _snapshot([4.0, 1.0, 3.0], alive=[True, True, False]), intents, resolutions
    )
    assert not np.any(plan.success)
    assert np.all(resolutions.failure_reason[plan.rows] == int(FailureReason.INVALID_TARGET))
    assert np.all(plan.amounts == 0.0)


def test_invalid_target_precedes_invalid_argument_at_world_boundary() -> None:
    cfg = load_config("configs/mvp_small.json")
    intents = _intent(
        [0],
        [99],
        coordinates=np.asarray([[99]], dtype=np.int16),
        values=np.asarray([[1.0]], dtype=np.float32),
    )
    resolutions = empty_resolutions(intents)
    plan = DeterministicActionConflictResolver(cfg)._resolve_shares(
        _snapshot([3.0, 1.0]), intents, resolutions
    )
    assert not bool(plan.success[0])
    assert int(resolutions.failure_reason[plan.rows[0]]) == int(FailureReason.INVALID_TARGET)


def test_signed_exchange_commits_target_to_proposer_and_proposer_to_target() -> None:
    cfg = load_config("configs/mvp_small.json")
    intents = _intent(
        [0, 0],
        [1, 1],
        coordinates=np.zeros((2, 1), dtype=np.int16),
        values=np.asarray([[1.0], [-1.0]], dtype=np.float32),
    )
    resolutions = empty_resolutions(intents)
    plan = DeterministicActionConflictResolver(cfg)._resolve_shares(
        _snapshot([3.0, 3.0]), intents, resolutions
    )
    assert plan.source_indices.tolist() == [1, 0]
    assert plan.receiver_indices.tolist() == [0, 1]
    entities = SimpleNamespace(
        alive=np.asarray([True, True]),
        energy=np.asarray([3.0, 3.0], dtype=np.float32),
        shared_energy_received_total=np.zeros(2, dtype=np.float32),
    )
    from se.runtime.share_settlement import commit_shares

    committed, _ = commit_shares(
        entities=entities, social=None, social_connections_enabled=False, share=plan
    )
    assert committed > 0.0
    np.testing.assert_allclose(entities.energy, [3.0, 3.0], atol=1e-6)


def test_capacity_arbitration_bounds_total_outflow_and_receiver_room() -> None:
    cfg = load_config("configs/mvp_small.json")
    intents = _intent(
        [0, 2],
        [1, 1],
        coordinates=np.zeros((2, 1), dtype=np.int16),
        values=np.full((2, 1), 3.0, dtype=np.float32),
    )
    snapshot = _snapshot([4.0, 1.0, 4.0])
    plan = DeterministicActionConflictResolver(cfg)._resolve_shares(
        snapshot, intents, empty_resolutions(intents)
    )
    source_rows = np.asarray(plan.source_indices, dtype=np.int32)
    receiver_rows = np.asarray(plan.receiver_indices, dtype=np.int32)
    amounts = np.asarray(plan.amounts, dtype=np.float64)
    assert float(amounts[source_rows == 1].sum()) <= 3.5 + 1e-6
    for receiver in (0, 2):
        assert float(amounts[receiver_rows == receiver].sum()) <= 4.0 + 1e-6


def test_raw_resource_coordinate_uses_physical_source_and_receiver() -> None:
    cfg = load_config("configs/d3a_resource_metabolism_smoke.json")
    cfg = replace(
        cfg,
        social=replace(
            cfg.social,
            share_schema="energy-and-raw-resource-need-balanced-v1",
            resource_share_amount=0.5,
        ),
    )
    stores = np.zeros((2, 4), dtype=np.float32)
    stores[1, 0] = 1.0
    capacities = np.ones((2, 4), dtype=np.float32)
    intents = _intent(
        [0],
        [1],
        coordinates=np.asarray([[1]], dtype=np.int16),
        values=np.asarray([[0.5]], dtype=np.float32),
    )
    resolutions = empty_resolutions(intents)
    plan = DeterministicActionConflictResolver(cfg)._resolve_shares(
        _snapshot([1.0, 1.0], stores=stores, capacities=capacities), intents, resolutions
    )
    assert bool(plan.success[0])
    assert plan.source_indices.tolist() == [1]
    assert plan.receiver_indices.tolist() == [0]
    assert float(plan.resource_amounts[0, 0]) > 0.0


def test_legacy_share_without_arguments_is_unchanged() -> None:
    cfg = load_config("configs/mvp_small.json")
    snapshot = _snapshot([3.0, 1.0])
    legacy = _intent([0], [1])
    padded = _intent(
        [0], [1], coordinates=np.full((1, 1), -1, dtype=np.int16), values=np.zeros((1, 1))
    )
    resolver = DeterministicActionConflictResolver(cfg)
    legacy_plan = resolver._resolve_shares(snapshot, legacy, empty_resolutions(legacy))
    padded_plan = resolver._resolve_shares(snapshot, padded, empty_resolutions(padded))
    np.testing.assert_array_equal(legacy_plan.rows, padded_plan.rows)
    np.testing.assert_allclose(legacy_plan.amounts, padded_plan.amounts)
    np.testing.assert_array_equal(legacy_plan.success, padded_plan.success)


def test_mixed_legacy_and_parameterized_rows_keep_their_own_resolution_metadata() -> None:
    cfg = load_config("configs/mvp_small.json")
    intents = _intent(
        [0, 1],
        [1, 0],
        coordinates=np.asarray([[-1], [0]], dtype=np.int16),
        values=np.asarray([[0.0], [1.0]], dtype=np.float32),
    )
    plan = DeterministicActionConflictResolver(cfg)._resolve_shares(
        _snapshot([3.0, 3.0]), intents, empty_resolutions(intents)
    )
    assert set(plan.rows.tolist()) == {0, 1}
    metadata = {
        int(row): (int(plan.argument_coordinates[index]), float(plan.amounts[index]))
        for index, row in enumerate(plan.rows.tolist())
    }
    assert metadata[0][0] == -1
    assert metadata[1][0] == 0
    assert all(value[1] > 0.0 for value in metadata.values())


def test_parameterized_capacity_finalization_preserves_physical_direction() -> None:
    cfg = load_config("configs/mvp_small.json")
    intents = _intent(
        [0],
        [1],
        coordinates=np.asarray([[0]], dtype=np.int16),
        values=np.asarray([[1.0]], dtype=np.float32),
    )
    resolutions = empty_resolutions(intents)
    plan = DeterministicActionConflictResolver(cfg)._resolve_shares(
        _snapshot([3.0, 1.0]), intents, resolutions
    )
    from se.runtime.share_settlement import commit_shares, finalize_share_capacity

    entities = SimpleNamespace(
        alive=np.asarray([True, True]),
        energy=np.asarray([3.0, 1.0], dtype=np.float32),
        shared_energy_received_total=np.zeros(2, dtype=np.float32),
    )
    finalized = finalize_share_capacity(
        cfg=cfg,
        entities=entities,
        physiology_gene_start=0,
        neutralize_store_allocation=False,
        tick=3,
        share=plan,
        resolutions=resolutions,
    )
    assert finalized.source_indices.tolist() == [1]
    assert finalized.receiver_indices.tolist() == [0]
    commit_shares(
        entities=entities,
        social=None,
        social_connections_enabled=False,
        share=finalized,
    )
    assert entities.energy[0] > 3.0
    assert entities.energy[1] < 1.0


def test_row_drift_is_not_reindexed_into_a_different_entity() -> None:
    runtime = _runtime()
    candidate = SubjectVMActionCandidateBatch(
        schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        rows=np.asarray([99], dtype=np.int32),
        action_ids=np.asarray([int(Action.SHARE)], dtype=np.int16),
        entity_reference_slots=np.asarray([-1], dtype=np.int16),
        argument_coordinates=np.full((1, 1), -1, dtype=np.int16),
        cognition_ordinals=np.asarray([1], dtype=np.int32),
    )
    residual = evaluate_action_candidates(
        candidate,
        supply=np.asarray([1.0], dtype=np.float32),
        demand=np.asarray([0.0], dtype=np.float32),
    )
    runtime.stage_candidate_residuals_for_rows(np.asarray([0, 1], dtype=np.int32), residual)
    staged = runtime._staged_candidate_residuals
    assert staged is not None
    assert staged.present.tolist() == [False, False]
    assert staged.residuals.tolist() == [0.0, 0.0]
