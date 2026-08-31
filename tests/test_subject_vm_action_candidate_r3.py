"""SUBJECT-NN-R3 deterministic mechanism tests.

Covers the frozen v0.203 contract: default-off candidate ABI, pre-mask
objective residual evaluation, one-shot residual ingress into the same graph
activation, and strict legacy isolation when the schema stays disabled.
The harness never supplies correct A/B answers: supply/demand are plain
objective quantities assembled from existing facts.
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from se.subject_vm import (
    SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
    SUBJECT_VM_CANDIDATE_RESIDUAL_FACT_WIDTH,
    SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
    SubjectVMActionCandidateBatch,
    SubjectVMCandidateResidualBatch,
    SubjectVMRuntime,
    evaluate_action_candidates,
    subject_vm_candidate_residual_feedback_start,
    subject_vm_candidate_residual_ingress_enabled,
    subject_vm_feedback_event_width,
)
from se.subject_vm.feedback_ingress import read_latest_objective_feedback
from se.subject_vm.runtime import RUNTIME_SCHEMA_V24
from tests.test_subject_vm_prediction_error_ingress import _cfg as _base_config


def _config_with_ingress():
    return _base_config(error_ingress=False)


def _candidates(rows=(0,), actions=(2,), slots=(-1,), args=((-1,),), ordinals=(1,)):
    return SubjectVMActionCandidateBatch(
        schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        rows=np.asarray(rows, dtype=np.int32),
        action_ids=np.asarray(actions, dtype=np.int16),
        entity_reference_slots=np.asarray(slots, dtype=np.int16),
        argument_coordinates=np.asarray(args, dtype=np.int16)
        .reshape(1, -1)
        .repeat(len(rows), axis=0),
        cognition_ordinals=np.asarray(ordinals, dtype=np.int32)
        .reshape(1)
        .repeat(len(rows)),
    )


def _residual_batch(rows=(0,), feasible=(False,), residuals=(-0.5,)):
    return SubjectVMCandidateResidualBatch(
        schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        rows=np.asarray(rows, dtype=np.int32),
        present=np.ones(len(rows), dtype=bool),
        feasible=np.asarray(feasible, dtype=bool),
        residuals=np.asarray(residuals, dtype=np.float32),
        identity_bound=np.zeros(len(rows), dtype=bool),
        action_ids=np.zeros(len(rows), dtype=np.int16),
        entity_reference_slots=np.full(len(rows), -1, dtype=np.int16),
        cognition_ordinals=np.ones(len(rows), dtype=np.int32),
    )


def test_candidate_abi_validation_rejects_malformed_batches() -> None:
    with pytest.raises(ValueError, match="schema"):
        SubjectVMActionCandidateBatch(
            schema="bogus",
            rows=np.zeros(1, dtype=np.int32),
            action_ids=np.zeros(1, dtype=np.int16),
            entity_reference_slots=np.full(1, -1, dtype=np.int16),
            argument_coordinates=np.full((1, 1), -1, dtype=np.int16),
            cognition_ordinals=np.ones(1, dtype=np.int32),
        ).normalized()
    with pytest.raises(ValueError, match="unique"):
        _candidates(rows=(0, 0)).normalized()
    with pytest.raises(ValueError, match=">= -1"):
        _candidates(slots=(-2,)).normalized()


def test_pre_mask_evaluation_returns_objective_residuals_without_ranking() -> None:
    batch = _candidates(rows=(0, 1), actions=(6, 6), slots=(1, 2))
    result = evaluate_action_candidates(batch, supply=[0.10, 0.80], demand=[0.50, 0.50])
    assert isinstance(result, SubjectVMCandidateResidualBatch)
    assert not result.feasible[0] and result.feasible[1]
    assert result.residuals[0] == pytest.approx(-0.40, abs=1e-6)
    assert result.residuals[1] == pytest.approx(+0.30, abs=1e-6)
    assert list(result.identity_bound) == [True, True]

    values = result.feedback_values()
    assert values.shape == (2, SUBJECT_VM_CANDIDATE_RESIDUAL_FACT_WIDTH)
    assert values[0][0] == 1.0 and values[0][1] == 0.0 and values[0][3] == 1.0

    with pytest.raises(ValueError, match="align"):
        evaluate_action_candidates(_candidates(), supply=[0.1, 0.2], demand=[0.1])
    with pytest.raises(ValueError, match="finite"):
        evaluate_action_candidates(
            _candidates(), supply=[float("nan")], demand=[0.1]
        )


def test_candidate_and_residual_preserve_explicit_relation_provenance() -> None:
    candidate = SubjectVMActionCandidateBatch(
        schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        rows=np.asarray([3], dtype=np.int32),
        action_ids=np.asarray([2], dtype=np.int16),
        entity_reference_slots=np.asarray([1], dtype=np.int16),
        entity_reference_entity_ids=np.asarray([202], dtype=np.uint64),
        argument_coordinates=np.asarray([[-1]], dtype=np.int16),
        cognition_ordinals=np.asarray([4], dtype=np.int32),
        relation_reference_slots=np.asarray([0], dtype=np.int16),
        relation_reference_event_ids=np.asarray([9001], dtype=np.uint64),
        relation_source_entity_ids=np.asarray([101], dtype=np.uint64),
        relation_target_entity_ids=np.asarray([202], dtype=np.uint64),
        relation_source_subject_ids=np.asarray([11], dtype=np.uint64),
        relation_target_subject_ids=np.asarray([22], dtype=np.uint64),
    ).normalized()

    residual = evaluate_action_candidates(candidate, supply=[0.25], demand=[0.5])
    assert residual.relation_reference_slots.tolist() == [0]
    assert residual.relation_reference_event_ids.tolist() == [9001]
    assert residual.relation_source_entity_ids.tolist() == [101]
    assert residual.relation_target_entity_ids.tolist() == [202]
    assert residual.relation_source_subject_ids.tolist() == [11]
    assert residual.relation_target_subject_ids.tolist() == [22]


def test_relation_provenance_rejects_partial_or_self_endpoints() -> None:
    base = dict(
        schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        rows=np.asarray([0], dtype=np.int32),
        action_ids=np.asarray([1], dtype=np.int16),
        entity_reference_slots=np.asarray([-1], dtype=np.int16),
        argument_coordinates=np.asarray([[-1]], dtype=np.int16),
        cognition_ordinals=np.asarray([1], dtype=np.int32),
        relation_reference_slots=np.asarray([0], dtype=np.int16),
        relation_reference_event_ids=np.asarray([9001], dtype=np.uint64),
        relation_source_entity_ids=np.asarray([101], dtype=np.uint64),
        relation_target_entity_ids=np.asarray([101], dtype=np.uint64),
        relation_source_subject_ids=np.asarray([11], dtype=np.uint64),
        relation_target_subject_ids=np.asarray([11], dtype=np.uint64),
    )
    with pytest.raises(ValueError, match="endpoints must differ"):
        SubjectVMActionCandidateBatch(**base).normalized()
    base["relation_target_entity_ids"] = np.asarray([0], dtype=np.uint64)
    with pytest.raises(ValueError, match="incomplete"):
        SubjectVMActionCandidateBatch(**base).normalized()
    base["relation_target_entity_ids"] = np.asarray([101], dtype=np.uint64)
    base["relation_source_subject_ids"] = np.asarray([0], dtype=np.uint64)
    base["relation_target_subject_ids"] = np.asarray([11], dtype=np.uint64)
    with pytest.raises(ValueError, match="incomplete"):
        SubjectVMActionCandidateBatch(**base).normalized()


def test_row_expanded_residual_staging_keeps_relation_sidecar_on_real_row() -> None:
    runtime = _runtime(enabled=True)
    residual = SubjectVMCandidateResidualBatch(
        schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        rows=np.asarray([3], dtype=np.int32),
        present=np.asarray([True], dtype=bool),
        feasible=np.asarray([False], dtype=bool),
        residuals=np.asarray([-0.25], dtype=np.float32),
        identity_bound=np.asarray([True], dtype=bool),
        action_ids=np.asarray([2], dtype=np.int16),
        entity_reference_slots=np.asarray([1], dtype=np.int16),
        entity_reference_entity_ids=np.asarray([202], dtype=np.uint64),
        cognition_ordinals=np.asarray([4], dtype=np.int32),
        argument_coordinates=np.asarray([[-1]], dtype=np.int16),
        argument_values=np.asarray([[0.0]], dtype=np.float32),
        relation_reference_slots=np.asarray([0], dtype=np.int16),
        relation_reference_event_ids=np.asarray([9001], dtype=np.uint64),
        relation_source_entity_ids=np.asarray([101], dtype=np.uint64),
        relation_target_entity_ids=np.asarray([202], dtype=np.uint64),
        relation_source_subject_ids=np.asarray([11], dtype=np.uint64),
        relation_target_subject_ids=np.asarray([22], dtype=np.uint64),
    )
    runtime.stage_candidate_residuals_for_rows(
        np.asarray([0, 3], dtype=np.int32), residual
    )
    staged = runtime.last_staged_candidate_residuals
    assert staged is not None
    assert staged.rows.tolist() == [0, 3]
    assert staged.relation_reference_slots.tolist() == [-1, 0]
    assert staged.relation_reference_event_ids.tolist() == [0, 9001]
    assert staged.relation_source_subject_ids.tolist() == [0, 11]
    assert staged.relation_target_subject_ids.tolist() == [0, 22]


def test_feedback_width_gating() -> None:
    disabled = _config_with_ingress()
    assert not subject_vm_candidate_residual_ingress_enabled(disabled.feedback_ingress)
    enabled_ingress = replace(
        disabled.feedback_ingress,
        candidate_residual_schema=SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
        candidate_residual_clip=1.0,
    )
    enabled = replace(disabled, feedback_ingress=enabled_ingress)
    assert subject_vm_candidate_residual_ingress_enabled(enabled.feedback_ingress)
    base = subject_vm_feedback_event_width(disabled.feedback_ingress)
    assert (
        subject_vm_feedback_event_width(enabled.feedback_ingress)
        == base + SUBJECT_VM_CANDIDATE_RESIDUAL_FACT_WIDTH
    )


def _runtime(enabled: bool):
    cfg = _config_with_ingress()
    if enabled:
        ingress = replace(
            cfg.feedback_ingress,
            candidate_residual_schema=SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
            candidate_residual_clip=1.0,
        )
        cfg = replace(cfg, feedback_ingress=ingress)
    return SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=4,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=np.asarray([11, 12, 13, 14], dtype=np.uint64),
        subject_ids=np.asarray([101, 102, 103, 104], dtype=np.uint64),
    )


def test_stage_requires_enabled_schema_and_rows_in_capacity() -> None:
    disabled = _runtime(enabled=False)
    with pytest.raises(ValueError, match="candidate_residual_schema"):
        disabled.stage_candidate_residuals(_residual_batch())

    runtime = _runtime(enabled=True)
    with pytest.raises(ValueError, match="capacity"):
        runtime.stage_candidate_residuals(_residual_batch(rows=(9,)))
    runtime.stage_candidate_residuals(_residual_batch())
    runtime.clear_staged_candidate_residuals()
    assert runtime._staged_candidate_residuals is None


def test_residual_ingress_writes_segment_and_consumes_once() -> None:
    runtime = _runtime(enabled=True)
    rows = np.asarray([0, 1], dtype=np.int32)
    batch = evaluate_action_candidates(
        _candidates(rows=(0, 1), actions=(6, 6), slots=(1, 2)),
        supply=[0.10, 0.90],
        demand=[0.50, 0.50],
    )
    runtime.stage_candidate_residuals(batch)

    tick = 5
    baseline_selection = read_latest_objective_feedback(
        runtime.storage,
        rows=rows,
        tick=tick,
        fact_clip=float(runtime.cfg.feedback_ingress.fact_clip),
    )
    staged_selection = read_latest_objective_feedback(
        runtime.storage,
        rows=rows,
        tick=tick,
        fact_clip=float(runtime.cfg.feedback_ingress.fact_clip),
        candidate_residual_batch=batch,
    )

    start = subject_vm_candidate_residual_feedback_start(runtime.cfg.feedback_ingress)
    stop = start + SUBJECT_VM_CANDIDATE_RESIDUAL_FACT_WIDTH
    assert subject_vm_feedback_event_width(runtime.cfg.feedback_ingress) == stop

    baseline_values = np.asarray(baseline_selection.values, dtype=np.float32)
    staged_values = np.asarray(staged_selection.values, dtype=np.float32)
    assert np.all(baseline_values[:, start:stop] == 0.0)
    assert staged_values[0, start] == 1.0 and staged_values[0, start + 1] == 0.0
    assert staged_values[0, start + 2] == pytest.approx(-0.40, abs=1e-6)
    assert staged_values[1, start + 1] == 1.0
    assert staged_values[1, start + 2] == pytest.approx(+0.40, abs=1e-6)

    inputs = np.zeros((rows.size, 16), dtype=np.float32)
    inputs[:, 0] = 1.0
    runtime.stage_candidate_residuals(batch)
    runtime.activate(rows=rows, input_values=inputs, tick=tick, output_width=8)
    assert runtime._staged_candidate_residuals is None


def test_residual_ingress_discards_stale_row_set_without_reindexing() -> None:
    runtime = _runtime(enabled=True)
    batch = evaluate_action_candidates(
        _candidates(rows=(0,), actions=(6,), slots=(-1,)),
        supply=[0.10],
        demand=[0.50],
    )
    runtime.stage_candidate_residuals(batch)

    # A birth/death can change the active cohort before the one-shot batch is
    # consumed.  The stale row must fail closed rather than being broadcast
    # or reindexed onto row 1.
    runtime.activate(
        rows=np.asarray([0, 1], dtype=np.int32),
        input_values=np.zeros((2, 16), dtype=np.float32),
        tick=6,
        output_width=8,
    )
    assert runtime._staged_candidate_residuals is None
    assert runtime.last_staged_candidate_residuals is None


def test_reciprocal_binding_swap_follows_supply_not_labels() -> None:
    batch_a = _candidates(rows=(0,), actions=(6,), slots=(1,))
    batch_b = _candidates(rows=(0,), actions=(6,), slots=(2,))
    supply_by_slot = {1: 0.10, 2: 0.90}
    demand_value = 0.50

    first = evaluate_action_candidates(
        batch_a, supply=[supply_by_slot[1]], demand=[demand_value]
    )
    second = evaluate_action_candidates(
        batch_b, supply=[supply_by_slot[2]], demand=[demand_value]
    )
    swapped = evaluate_action_candidates(
        batch_b, supply=[supply_by_slot[1]], demand=[demand_value]
    )
    assert not first.feasible[0] and second.feasible[0]
    assert swapped.feasible[0] == first.feasible[0]
    assert swapped.residuals[0] == pytest.approx(first.residuals[0])



def _assert_snapshot_exact(left, right, path="snapshot") -> None:
    if isinstance(left,np.ndarray) or isinstance(right,np.ndarray):
        assert isinstance(left,np.ndarray) and isinstance(right,np.ndarray), path
        assert left.dtype==right.dtype and left.shape==right.shape and np.array_equal(left,right), path
        return
    if isinstance(left,dict) or isinstance(right,dict):
        assert isinstance(left,dict) and isinstance(right,dict) and left.keys()==right.keys(), path
        for key in left: _assert_snapshot_exact(left[key],right[key],f"{path}.{key}")
        return
    if isinstance(left,(list,tuple)) or isinstance(right,(list,tuple)):
        assert type(left) is type(right) and len(left)==len(right), path
        for index,(a,b) in enumerate(zip(left,right,strict=True)): _assert_snapshot_exact(a,b,f"{path}[{index}]")
        return
    assert left==right, path


def _assert_residual_batch_exact(left, right) -> None:
    assert left is not None and right is not None
    left = left.normalized(); right = right.normalized()
    for name in (
        "rows", "present", "feasible", "residuals", "identity_bound",
        "action_ids", "entity_reference_slots", "cognition_ordinals",
        "entity_reference_entity_ids", "argument_coordinates", "argument_values",
        "objective_item_parent_ids", "relation_reference_slots",
        "relation_reference_event_ids", "relation_source_entity_ids",
        "relation_target_entity_ids", "relation_source_subject_ids",
        "relation_target_subject_ids",
    ):
        a=np.asarray(getattr(left,name)); b=np.asarray(getattr(right,name))
        assert a.dtype==b.dtype and a.shape==b.shape and np.array_equal(a,b), name


def test_candidate_residual_clone_preserves_pending_and_last_staged_without_aliasing() -> None:
    runtime=_runtime(enabled=True)
    batch=evaluate_action_candidates(
        _candidates(rows=(0,1), actions=(6,6), slots=(1,2)),
        supply=[0.10,0.90], demand=[0.50,0.50],
    )
    runtime.stage_candidate_residuals(batch)
    clone=runtime.clone()

    _assert_residual_batch_exact(runtime._staged_candidate_residuals, clone._staged_candidate_residuals)
    _assert_residual_batch_exact(runtime.last_staged_candidate_residuals, clone.last_staged_candidate_residuals)
    assert not np.shares_memory(runtime._staged_candidate_residuals.residuals, clone._staged_candidate_residuals.residuals)
    assert not np.shares_memory(runtime.last_staged_candidate_residuals.rows, clone.last_staged_candidate_residuals.rows)
    source_payload=runtime.snapshot_state(); clone_payload=clone.snapshot_state()
    assert source_payload is not None and clone_payload is not None
    assert source_payload.keys()==clone_payload.keys()
    for key in ("candidate_residual_pending", "candidate_residual_last_staged"):
        assert key in source_payload and key in clone_payload
        left=source_payload[key]; right=clone_payload[key]
        assert left.keys()==right.keys()
        for field in left:
            a,b=left[field],right[field]
            if isinstance(a,np.ndarray):
                assert np.array_equal(a,b), (key,field)
            else:
                assert a==b, (key,field)


def test_candidate_residual_checkpoint_restore_preserves_pending_until_one_shot_consumption() -> None:
    runtime=_runtime(enabled=True)
    rows=np.asarray([0,1],dtype=np.int32)
    batch=evaluate_action_candidates(
        _candidates(rows=(0,1), actions=(6,6), slots=(1,2)),
        supply=[0.10,0.90], demand=[0.50,0.50],
    )
    runtime.stage_candidate_residuals(batch)
    payload=runtime.snapshot_state(); assert payload is not None
    restored=SubjectVMRuntime.restore(
        runtime.cfg, entity_capacity=4, payload=payload,
        alive=np.asarray([True,True,False,False],dtype=bool),
        entity_ids=np.asarray([11,12,13,14],dtype=np.uint64),
        subject_ids=np.asarray([101,102,103,104],dtype=np.uint64),
    )
    clone=runtime.clone()
    for other in (clone,restored):
        _assert_residual_batch_exact(runtime._staged_candidate_residuals, other._staged_candidate_residuals)
        _assert_residual_batch_exact(runtime.last_staged_candidate_residuals, other.last_staged_candidate_residuals)

    inputs=np.zeros((2,16),dtype=np.float32); inputs[:,0]=1.0
    outputs=[]
    for owner in (runtime,clone,restored):
        result=owner.activate(rows=rows,input_values=inputs,tick=5,output_width=8)
        outputs.append(np.asarray(result.action_potentials,dtype=np.float32).copy())
        assert owner._staged_candidate_residuals is None
    assert np.array_equal(outputs[0],outputs[1]) and np.array_equal(outputs[0],outputs[2])
    base=runtime.storage.snapshot_state()
    for owner in (clone,restored):
        _assert_snapshot_exact(base,owner.storage.snapshot_state(),"storage")


def test_v25_checkpoint_preserves_candidate_residual_payload_without_v26_legacy_fields() -> None:
    from se.subject_vm.runtime import RUNTIME_SCHEMA_V25

    runtime=_runtime(enabled=True)
    runtime.stage_candidate_residuals(_residual_batch(rows=(0,1),feasible=(False,True),residuals=(-0.25,0.25)))
    payload=runtime.snapshot_state(); assert payload is not None
    payload["schema"]=RUNTIME_SCHEMA_V25
    payload.pop("legacy_emission_carrier_pending")
    payload.pop("emission_credit_scheduling_accounting")
    payload.pop("emission_carrier_accounting")
    restored=SubjectVMRuntime.restore(
        runtime.cfg, entity_capacity=4, payload=payload,
        alive=np.asarray([True,True,False,False],dtype=bool),
        entity_ids=np.asarray([11,12,13,14],dtype=np.uint64),
        subject_ids=np.asarray([101,102,103,104],dtype=np.uint64),
    )
    _assert_residual_batch_exact(runtime._staged_candidate_residuals, restored._staged_candidate_residuals)
    _assert_residual_batch_exact(runtime.last_staged_candidate_residuals, restored.last_staged_candidate_residuals)


def test_v24_checkpoint_without_candidate_residual_payload_restores_none() -> None:
    runtime=_runtime(enabled=True)
    runtime.stage_candidate_residuals(_residual_batch(rows=(0,1),feasible=(False,True),residuals=(-0.25,0.25)))
    payload=runtime.snapshot_state(); assert payload is not None
    payload["schema"]=RUNTIME_SCHEMA_V24
    payload.pop("candidate_residual_pending")
    payload.pop("candidate_residual_last_staged")
    restored=SubjectVMRuntime.restore(
        runtime.cfg, entity_capacity=4, payload=payload,
        alive=np.asarray([True,True,False,False],dtype=bool),
        entity_ids=np.asarray([11,12,13,14],dtype=np.uint64),
        subject_ids=np.asarray([101,102,103,104],dtype=np.uint64),
    )
    assert restored._staged_candidate_residuals is None
    assert restored.last_staged_candidate_residuals is None
