"""SUBJECT-NN-E6 Part B mechanism tests: runtime-owned credit scheduling.

With ``emission_credit_binding_enabled`` the runtime itself executes the E4
exact binding at the settlement seam: every settled ObjectiveEvent row joins
at most one emitted candidate (whose residuals were staged through the R3
ingress), matched evidence is written once and its carriers staged for E5
consumption, and zero-match/ambiguous/non-comparable settlements are only
counted.  Fixed objective schedule: no thresholds, rates or reward.  Flag off
keeps every byte unchanged.
"""
from __future__ import annotations

import sys
from pathlib import Path
from dataclasses import replace

import numpy as np
import pytest

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))

from se.subject_vm import (
    OBJECTIVE_EVENT_DELTA_NAMES,
    SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_POSITIONAL,
    SubjectVMObjectiveEventBatch,
    evaluate_action_candidates,
)
from tests.test_subject_vm_r5_stage_b_loop import (
    DEMAND,
    INTENT_A,
    SUPPLY_A,
    _activate,
    _runtime,
)


def _event(runtime, *, tick, event_id, delta):
    objective = np.zeros((1, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32)
    objective[0, 0] = np.float32(delta)
    return SubjectVMObjectiveEventBatch(
        tick=int(tick),
        rows=np.asarray([0], dtype=np.int32),
        event_ids=np.asarray([event_id], dtype=np.uint64),
        entity_ids=runtime.storage.owner_entity_id[[0]].copy(),
        subject_ids=runtime.storage.owner_subject_id[[0]].copy(),
        action_ids=np.asarray([INTENT_A], dtype=np.int16),
        target_subject_ids=np.asarray([0], dtype=np.uint64),
        target_entity_ids=np.asarray([201], dtype=np.uint64),
        success=np.asarray([True], dtype=bool),
        failure_reason=np.asarray([0], dtype=np.uint8),
        sampled_probability=np.asarray([1.0], dtype=np.float32),
        objective_delta=objective,
        resolution_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_internal_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_energy_cost=np.zeros(1, dtype=np.float32),
    )


def _emit_and_stage(runtime):
    """One activation emitting intent A; stage its non-zero residual."""
    _, candidates = _activate(runtime, 1)
    assert candidates is not None and int(candidates.action_ids[0]) == INTENT_A
    # P0 contract: the synthetic candidate carries an explicit stable target
    # sidecar; the settlement seam must not infer it from the owner row.
    runtime.last_emitted_action_candidates = replace(
        candidates,
        entity_reference_slots=np.asarray([1], dtype=np.int16),
        entity_reference_entity_ids=np.asarray([201], dtype=np.uint64),
    ).normalized()
    candidates = runtime.last_emitted_action_candidates
    residual_batch = evaluate_action_candidates(
        candidates, supply=[SUPPLY_A], demand=[DEMAND]
    )
    assert float(residual_batch.residuals[0]) != 0.0
    runtime.stage_candidate_residuals(residual_batch)
    return residual_batch


def test_flag_off_writes_nothing() -> None:
    runtime = _runtime(binding=False)
    _emit_and_stage(runtime)
    before = runtime.storage.node_eligibility_value.copy()
    runtime.commit_objective_events(_event(runtime, tick=2, event_id=900, delta=0.40))
    assert runtime.storage.node_eligibility_value.tolist() == before.tolist()
    assert all(v == 0 for v in runtime.emission_credit_scheduling_accounting.values())
    assert runtime._staged_emission_carriers is None


def test_matching_settlement_binds_once_and_stages_carriers() -> None:
    runtime = _runtime(binding=True)
    residual_batch = _emit_and_stage(runtime)
    snapshots = runtime.last_emission_credit_snapshots
    support = set(np.flatnonzero(snapshots.net_node_eligibility[0]).tolist())
    assert support

    before = runtime.storage.node_eligibility_value.copy()
    runtime.commit_objective_events(_event(runtime, tick=2, event_id=901, delta=0.40))

    accounting = runtime.emission_credit_scheduling_accounting
    assert accounting["matched"] == 1
    after = runtime.storage.node_eligibility_value
    changed = np.flatnonzero((after - before)[0])
    assert changed.size and set(changed.tolist()) <= support
    # carriers staged once for E5 consumption; next same-row activation consumes them
    staged = runtime._staged_emission_carriers
    assert staged is not None and staged.size == 1
    assert runtime.emission_carrier_accounting["staged_batches"] == 1
    assert runtime.emission_carrier_accounting["staged_rows"] == 1


def test_staged_carriers_consumed_one_shot_by_next_activation() -> None:
    runtime = _runtime(binding=True)
    residual_batch = _emit_and_stage(runtime)
    runtime.commit_objective_events(_event(runtime, tick=2, event_id=902, delta=-0.30))
    assert runtime._staged_emission_carriers is not None

    result, _ = _activate(runtime, 11)  # tick strictly later than the settlement
    assert runtime._staged_emission_carriers is None
    assert runtime.emission_carrier_accounting["consumed_batches"] == 1
    assert runtime.emission_carrier_accounting["consumed_rows"] == 1
    assert result.feedback_plasticity is not None


def test_zero_delta_only_counted() -> None:
    runtime = _runtime(binding=True)
    _emit_and_stage(runtime)
    before = runtime.storage.node_eligibility_value.copy()
    runtime.commit_objective_events(_event(runtime, tick=2, event_id=903, delta=0.0))
    accounting = runtime.emission_credit_scheduling_accounting
    assert accounting["not_comparable"] == 1 and accounting["matched"] == 0
    assert runtime.storage.node_eligibility_value.tolist() == before.tolist()


def test_missing_context_counted_without_crash() -> None:
    runtime = _runtime(binding=True)
    # No emission/staging at all: the scheduling face must count, not crash.
    before = runtime.storage.node_eligibility_value.copy()
    runtime.commit_objective_events(_event(runtime, tick=2, event_id=904, delta=0.40))
    accounting = runtime.emission_credit_scheduling_accounting
    assert accounting["missing_context"] >= 1 and accounting["matched"] == 0
    assert runtime.storage.node_eligibility_value.tolist() == before.tolist()


def test_row_mismatch_counted_as_missing_context() -> None:
    from se.subject_vm import SubjectVMActionCandidateBatch

    runtime = _runtime(binding=True)
    _emit_and_stage(runtime)
    # Simulate stale emission context from a foreign row-set.
    runtime.last_emitted_action_candidates = SubjectVMActionCandidateBatch(
        schema="se-subject-vm-action-candidate-v1",
        rows=np.asarray([7], dtype=np.int32),
        action_ids=np.asarray([INTENT_A], dtype=np.int16),
        entity_reference_slots=np.asarray([-1], dtype=np.int16),
        argument_coordinates=np.asarray([[0]], dtype=np.int16),
        cognition_ordinals=np.asarray([1], dtype=np.int32),
    )
    before = runtime.storage.node_eligibility_value.copy()
    runtime.commit_objective_events(_event(runtime, tick=2, event_id=905, delta=0.40))
    accounting = runtime.emission_credit_scheduling_accounting
    assert accounting["missing_context"] >= 1 and accounting["matched"] == 0
    assert runtime.storage.node_eligibility_value.tolist() == before.tolist()


def test_settlement_target_never_falls_back_to_owner_entity() -> None:
    runtime = _runtime(binding=True)
    _emit_and_stage(runtime)
    owner_id = int(runtime.storage.owner_entity_id[0])
    assert owner_id != 201
    event = _event(runtime, tick=2, event_id=906, delta=0.40)
    event = replace(event, target_entity_ids=np.asarray([owner_id], dtype=np.uint64))
    before = runtime.storage.node_eligibility_value.copy()
    runtime.commit_objective_events(event)
    accounting = runtime.emission_credit_scheduling_accounting
    assert accounting["matched"] == 0
    assert accounting["no_matching_emission"] >= 1
    assert runtime._staged_emission_carriers is None
    assert np.array_equal(runtime.storage.node_eligibility_value, before)


def test_snapshot_supports_positional_row_subsets() -> None:
    """Production multi-entity emissions pass pre-selected carrier rows."""
    from se.subject_vm import build_emission_credit_snapshot

    rows = np.asarray([5], dtype=np.int32)  # entity row 5 among many actives
    before = np.zeros((1, 3), dtype=np.float32)
    after = before.copy()
    after[0, 1] = 0.25
    snapshots = build_emission_credit_snapshot(
        tick=9,
        rows=rows,
        cognition_ordinals=np.asarray([1], dtype=np.int32),
        before_node_eligibility=before,
        after_node_eligibility=after,
        before_node_eligibility_fast=np.zeros((1, 3), dtype=np.float32),
        after_node_eligibility_fast=np.zeros((1, 3), dtype=np.float32),
        before_edge_eligibility_gate=np.zeros((1, 2), dtype=np.float32),
        after_edge_eligibility_gate=np.zeros((1, 2), dtype=np.float32),
        structural_token_ports_rows=[[8]],
        row_convention=SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_POSITIONAL,
    )
    assert snapshots.key(0) == (9, 1, 5)
    assert snapshots.net_node_eligibility[0, 1] == pytest.approx(0.25)
