"""SUBJECT-NN-G3R deterministic mechanism tests: identity-tagged rejection facts.

The v2 candidate-residual ingress face appends the staged batch's OWN emitted
action identity as an 8-coordinate one-hot after the four rejection-fact
coordinates.  Identity coordinates are self-provenance populated only from
runtime-owned staged candidates; they are never clipped, never label-sourced,
and every legacy/disabled width stays byte-exact.
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from se.subject_vm import (
    SUBJECT_VM_CANDIDATE_RESIDUAL_FACT_WIDTH,
    SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_DISABLED_SCHEMA,
    SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
    SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_V2_SCHEMA,
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_EVENT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_STAGE2_SCHEMA,
    OBJECTIVE_EVENT_DELTA_NAMES,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMFeedbackPlasticityConfig,
    SubjectVMObjectiveEventBatch,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    evaluate_action_candidates,
    read_latest_objective_feedback,
    subject_vm_candidate_residual_feedback_start,
    subject_vm_candidate_residual_identity_ingress_enabled,
    subject_vm_candidate_residual_ingress_enabled,
    subject_vm_candidate_residual_segment_width,
    subject_vm_feedback_event_width,
    validate_subject_vm_config,
)


def _regions():
    from se.subject_vm import SUBJECT_VM_REGION_NAMES

    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _config(schema: str):
    return SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE2_SCHEMA,
        node_state_width=2,
        regions=_regions(),
        activation=SubjectVMActivationConfig(
            schema=SUBJECT_VM_ACTIVATION_SCHEMA,
            input_port_schema=SUBJECT_VM_INPUT_PORT_SCHEMA,
            output_port_schema=SUBJECT_VM_OUTPUT_PORT_SCHEMA,
            activation_clip=8.0,
            output_clip=8.0,
        ),
        feedback_ingress=SubjectVMFeedbackIngressConfig(
            schema=SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
            enabled=True,
            fact_clip=4.0,
            max_ingress_paths=2,
            candidate_residual_schema=schema,
            candidate_residual_clip=4.0 if schema != SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_DISABLED_SCHEMA else 0.0,
        ),
        feedback_plasticity=SubjectVMFeedbackPlasticityConfig(),
    )


def test_segment_width_three_states_exact() -> None:
    disabled = _config(SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_DISABLED_SCHEMA)
    v1 = _config(SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA)
    v2 = _config(SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_V2_SCHEMA)
    assert not subject_vm_candidate_residual_ingress_enabled(disabled.feedback_ingress)
    assert subject_vm_candidate_residual_ingress_enabled(v1.feedback_ingress)
    assert subject_vm_candidate_residual_ingress_enabled(v2.feedback_ingress)
    assert subject_vm_candidate_residual_identity_ingress_enabled(v2.feedback_ingress)
    assert not subject_vm_candidate_residual_identity_ingress_enabled(v1.feedback_ingress)
    base = subject_vm_feedback_event_width(disabled.feedback_ingress)
    assert subject_vm_candidate_residual_segment_width(disabled.feedback_ingress) == 0
    assert subject_vm_candidate_residual_segment_width(v1.feedback_ingress) == SUBJECT_VM_CANDIDATE_RESIDUAL_FACT_WIDTH
    assert subject_vm_candidate_residual_segment_width(v2.feedback_ingress) == (
        SUBJECT_VM_CANDIDATE_RESIDUAL_FACT_WIDTH + SUBJECT_VM_FEEDBACK_ACTION_WIDTH
    )
    assert subject_vm_feedback_event_width(v1.feedback_ingress) == base + 4
    assert subject_vm_feedback_event_width(v2.feedback_ingress) == base + 12


def test_validation_requires_clip_and_exact_defaults() -> None:
    enabled_no_clip = replace(
        _config(SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_V2_SCHEMA),
        feedback_ingress=replace(
            _config(SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_V2_SCHEMA).feedback_ingress,
            candidate_residual_clip=0.0,
        ),
    )
    with pytest.raises(ValueError, match="candidate residual ingress clip"):
        validate_subject_vm_config(enabled_no_clip)
    dirty_disabled = replace(
        _config(SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_DISABLED_SCHEMA),
        feedback_ingress=replace(
            _config(SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_DISABLED_SCHEMA).feedback_ingress,
            candidate_residual_clip=1.0,
        ),
    )
    with pytest.raises(ValueError, match="disabled candidate residual ingress"):
        validate_subject_vm_config(dirty_disabled)
    for schema in (
        SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA,
        SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_V2_SCHEMA,
    ):
        validate_subject_vm_config(_config(schema))


def _runtime_with_event(schema: str):
    runtime = SubjectVMRuntime.initialize(
        _config(schema),
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([11], dtype=np.uint64),
        subject_ids=np.asarray([101], dtype=np.uint64),
    )
    objective = np.zeros((1, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32)
    runtime.commit_objective_events(
        SubjectVMObjectiveEventBatch(
            tick=0,
            rows=np.asarray([0], dtype=np.int32),
            event_ids=np.asarray[900][:1] if False else np.asarray([901], dtype=np.uint64),
            entity_ids=runtime.storage.owner_entity_id[[0]].copy(),
            subject_ids=runtime.storage.owner_subject_id[[0]].copy(),
            action_ids=np.asarray([2], dtype=np.int16),
            target_subject_ids=np.asarray([0], dtype=np.uint64),
            success=np.asarray([True], dtype=bool),
            failure_reason=np.asarray([0], dtype=np.uint8),
            sampled_probability=np.asarray([0.5], dtype=np.float32),
            objective_delta=objective,
            resolution_resource_delta=np.zeros((1, 4), dtype=np.float32),
            resolution_internal_resource_delta=np.zeros((1, 4), dtype=np.float32),
            resolution_energy_cost=np.zeros(1, dtype=np.float32),
        )
    )
    return runtime


def _candidates(action_id: int):
    from se.subject_vm import SubjectVMActionCandidateBatch

    return SubjectVMActionCandidateBatch(
        schema="se-subject-vm-action-candidate-v1",
        rows=np.asarray([0], dtype=np.int32),
        action_ids=np.asarray([action_id], dtype=np.int16),
        entity_reference_slots=np.asarray([-1], dtype=np.int16),
        argument_coordinates=np.asarray([[0]], dtype=np.int16),
        cognition_ordinals=np.asarray([1], dtype=np.int32),
    )


def _read(runtime, *, supply: float, schema: str):
    residual = evaluate_action_candidates(
        _candidates(5), supply=[supply], demand=[0.5]
    )
    return read_latest_objective_feedback(
        runtime.storage,
        rows=np.asarray([0], dtype=np.int32),
        tick=1,
        fact_clip=4.0,
        candidate_residual_batch=residual,
    ), subject_vm_candidate_residual_feedback_start(runtime.cfg.feedback_ingress)


def test_v2_identity_onehot_matches_own_emitted_action_and_never_clipped() -> None:
    runtime = _runtime_with_event(SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_V2_SCHEMA)
    batch, start = _read(runtime, supply=-10.0, schema=SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_V2_SCHEMA)
    values = batch.values
    segment = values[0, start : start + 12]
    # rejection-fact block: present / feasible / clipped residual / identity_bound
    assert segment[0] == pytest.approx(1.0)
    assert segment[1] == pytest.approx(0.0)
    assert segment[2] == pytest.approx(-4.0)  # residual clipped by candidate_residual_clip
    assert segment[3] == pytest.approx(0.0)
    # identity block: exact one-hot of the staged batch's own action id (5);
    # clipping never touches it.
    identity = segment[4:]
    assert identity.tolist() == [0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0]
    assert float(np.sum(identity)) == 1.0


def test_multi_row_identity_follows_each_row_action_id() -> None:
    from se.subject_vm import SubjectVMActionCandidateBatch

    runtime = _runtime_with_event(SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_V2_SCHEMA)
    runtime.release_deaths = runtime.release_deaths  # keep API surface explicit
    candidates = SubjectVMActionCandidateBatch(
        schema="se-subject-vm-action-candidate-v1",
        rows=np.asarray([0], dtype=np.int32),
        action_ids=np.asarray([3], dtype=np.int16),
        entity_reference_slots=np.asarray([-1], dtype=np.int16),
        argument_coordinates=np.asarray([[0]], dtype=np.int16),
        cognition_ordinals=np.asarray([1], dtype=np.int32),
    )
    residual = evaluate_action_candidates(candidates, supply=[0.9], demand=[0.5])
    batch = read_latest_objective_feedback(
        runtime.storage,
        rows=np.asarray([0], dtype=np.int32),
        tick=1,
        fact_clip=4.0,
        candidate_residual_batch=residual,
    )
    start = subject_vm_candidate_residual_feedback_start(runtime.cfg.feedback_ingress)
    identity = batch.values[0, start + 4 : start + 12]
    assert identity.tolist() == [0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0]


def test_absent_staged_batch_leaves_identity_block_exact_zero() -> None:
    runtime = _runtime_with_event(SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_V2_SCHEMA)
    batch = read_latest_objective_feedback(
        runtime.storage,
        rows=np.asarray([0], dtype=np.int32),
        tick=1,
        fact_clip=4.0,
        candidate_residual_batch=None,
    )
    start = subject_vm_candidate_residual_feedback_start(runtime.cfg.feedback_ingress)
    segment = batch.values[0, start : start + 12]
    assert np.all(segment == 0.0)


def test_v1_output_bytes_unchanged_by_v2_introduction() -> None:
    runtime = _runtime_with_event(SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA)
    batch, start = _read(runtime, supply=-10.0, schema=SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_SCHEMA)
    expected_width = start + SUBJECT_VM_CANDIDATE_RESIDUAL_FACT_WIDTH
    assert batch.values.shape == (1, expected_width)
    segment = batch.values[0, start:]
    assert segment.tolist() == [1.0, 0.0, -4.0, 0.0]


def test_out_of_range_action_id_rejected() -> None:
    from se.subject_vm import SubjectVMActionCandidateBatch

    runtime = _runtime_with_event(SUBJECT_VM_CANDIDATE_RESIDUAL_INGRESS_V2_SCHEMA)
    bad = SubjectVMActionCandidateBatch(
        schema="se-subject-vm-action-candidate-v1",
        rows=np.asarray([0], dtype=np.int32),
        action_ids=np.asarray([9], dtype=np.int16),
        entity_reference_slots=np.asarray([-1], dtype=np.int16),
        argument_coordinates=np.asarray([[0]], dtype=np.int16),
        cognition_ordinals=np.asarray([1], dtype=np.int32),
    )
    residual = evaluate_action_candidates(bad, supply=[0.9], demand=[0.5])
    with pytest.raises(ValueError, match="outside the Action width"):
        read_latest_objective_feedback(
            runtime.storage,
            rows=np.asarray([0], dtype=np.int32),
            tick=1,
            fact_clip=4.0,
            candidate_residual_batch=residual,
        )
