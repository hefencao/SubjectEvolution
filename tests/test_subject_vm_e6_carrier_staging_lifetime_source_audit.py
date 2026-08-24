from __future__ import annotations

import inspect

import numpy as np

from se.subject_vm import (
    SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
    SubjectVMActionCandidateBatch,
    SubjectVMCandidateResidualBatch,
    SubjectVMRuntime,
    build_emission_credit_snapshot,
)
from tests.test_subject_vm_e5_consumption_gate import _snapshot
from tests.test_subject_vm_e6_production_scheduling import _event, _runtime


def test_single_match_currently_stages_the_whole_snapshot_batch() -> None:
    """Record the P1 gap: a matched row promotes unmatched snapshot rows too."""

    runtime = _runtime(binding=True)
    candidates = SubjectVMActionCandidateBatch(
        schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        rows=np.asarray([0, 7], dtype=np.int32),
        action_ids=np.asarray([0, 0], dtype=np.int16),
        entity_reference_slots=np.asarray([1, 1], dtype=np.int16),
        entity_reference_entity_ids=np.asarray([201, 202], dtype=np.uint64),
        argument_coordinates=np.asarray([[0], [0]], dtype=np.int16),
        cognition_ordinals=np.asarray([1, 2], dtype=np.int32),
    ).normalized()
    residuals = SubjectVMCandidateResidualBatch(
        schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        rows=np.asarray([0, 7], dtype=np.int32),
        present=np.asarray([True, True]),
        feasible=np.asarray([False, False]),
        residuals=np.asarray([0.2, 0.3], dtype=np.float32),
        identity_bound=np.asarray([True, True]),
        action_ids=candidates.action_ids,
        entity_reference_slots=candidates.entity_reference_slots,
        cognition_ordinals=candidates.cognition_ordinals,
        entity_reference_entity_ids=candidates.entity_reference_entity_ids,
        argument_coordinates=candidates.argument_coordinates,
    ).normalized()
    node_capacity = int(runtime.storage.node_capacity)
    edge_capacity = int(runtime.storage.edge_capacity)
    before_node = np.zeros((2, node_capacity), dtype=np.float32)
    after_node = before_node.copy()
    after_node[0, 0] = 1.0
    after_node[1, 0] = 1.0
    snapshots = build_emission_credit_snapshot(
        tick=1,
        rows=np.asarray([0, 7], dtype=np.int32),
        cognition_ordinals=np.asarray([1, 2], dtype=np.int32),
        before_node_eligibility=before_node,
        after_node_eligibility=after_node,
        before_node_eligibility_fast=np.zeros_like(before_node),
        after_node_eligibility_fast=np.zeros_like(after_node),
        before_edge_eligibility_gate=np.zeros((2, edge_capacity), dtype=np.float32),
        after_edge_eligibility_gate=np.zeros((2, edge_capacity), dtype=np.float32),
        structural_token_ports_rows=[[8], [9]],
        row_convention="positional",
    )
    runtime.last_emitted_action_candidates = candidates
    runtime.last_staged_candidate_residuals = residuals
    runtime.last_emission_credit_snapshots = snapshots
    captured: list[object] = []
    runtime.stage_emission_carriers = lambda batch: captured.append(batch)  # type: ignore[method-assign]
    runtime._auto_bind_emission_credit(_event(runtime, tick=2, event_id=990, delta=0.4))

    assert runtime.emission_credit_scheduling_accounting["matched"] == 1
    assert len(captured) == 1
    staged = captured[0]
    assert np.array_equal(staged.rows, np.asarray([0, 7], dtype=np.int32))

    source = inspect.getsource(SubjectVMRuntime._auto_bind_emission_credit)
    assert source.index("matched_any = False") < source.index(
        "stage_emission_carriers(snapshots)"
    )
    assert "matched_indices" not in source
    assert "stage_emission_carriers(snapshots)" in source


def test_staging_is_single_slot_and_repeated_staging_overwrites_pending_batch() -> None:
    runtime = _runtime(binding=True)
    first = _snapshot(runtime, [0], net_node=[1.0, 0.0])
    second = _snapshot(runtime, [0], net_node=[0.0, 1.0])

    runtime.stage_emission_carriers(first)
    runtime.stage_emission_carriers(second)

    pending = runtime._staged_emission_carriers
    assert pending is not None
    assert np.array_equal(pending.net_node_eligibility[0], second.net_node_eligibility[0])
    assert not np.array_equal(pending.net_node_eligibility[0], first.net_node_eligibility[0])
    assert runtime.emission_carrier_accounting["staged_batches"] == 2

    source = inspect.getsource(SubjectVMRuntime.stage_emission_carriers)
    assert "self._staged_emission_carriers = normalized" in source
    assert "append(" not in source and "deque" not in source


def test_e6_consumption_checks_rows_but_not_snapshot_age_or_ordinal() -> None:
    activation = inspect.getsource(SubjectVMRuntime.activate)
    start = activation.index(
        "self.cfg.feedback_plasticity.emission_carrier_consumption_enabled"
    )
    stop = activation.index("result = execute_activation(", start)
    consume = activation[start:stop]

    assert "staged.rows" in consume
    assert "staged.tick" not in consume
    assert "staged.cognition_ordinals" not in consume
    assert "staged emission carriers rows must match activation rows" in consume
    assert "self._staged_emission_carriers = None" in consume


def test_settlement_schedules_carrier_stage_before_final_event_append() -> None:
    commit = inspect.getsource(SubjectVMRuntime.commit_objective_events)
    assert commit.index("self._auto_bind_emission_credit(batch)") < commit.index(
        "self.thought_event_arena.append("
    )
