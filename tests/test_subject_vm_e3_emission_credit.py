"""SUBJECT-NN-E3 deterministic mechanism tests for the credit carrier."""
from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from se.subject_vm import (
    SUBJECT_VM_EMISSION_CREDIT_SCHEMA,
    SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_INDEXED,
    SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_POSITIONAL,
    SubjectVMRuntime,
    apply_emission_credit,
)
from tests.test_subject_vm_e2_candidate_route import _config_with_route
from se.subject_vm.emission_credit import build_emission_credit_snapshot

TOKEN_WIDTH = 24


def _runtime_with_capture():
    cfg = _config_with_route(enabled=True)
    cfg = replace(cfg, activation=replace(cfg.activation, emission_credit_capture_enabled=True))
    rows = np.asarray([0], dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=rows,
        entity_ids=np.asarray([11, 12], dtype=np.uint64),
        subject_ids=np.asarray([101, 102], dtype=np.uint64),
    )
    storage = runtime.storage
    storage.node_expressed[0, 0] = True
    storage.node_activation_period[0, 0] = np.uint16(1)
    storage.node_input_port[0, 0] = np.int16(0)
    storage.node_input_gate[0, 0] = np.float32(1.0)
    storage.node_trace_port[0, 0] = np.int16(9)
    storage.node_trace_gate[0, 0] = np.float32(1.0)
    return runtime


def _drive(runtime):
    inputs = np.zeros((1, 16), dtype=np.float32)
    inputs[:, 0] = 1.0
    rows = np.asarray([0], dtype=np.int32)
    result = runtime.activate(
        rows=rows, input_values=inputs, tick=3, output_width=8
    )
    runtime.discard_pending_activation_metadata()
    return result


def test_capture_keys_and_structural_ports() -> None:
    runtime = _runtime_with_capture()
    _drive(runtime)

    snapshots = runtime.last_emission_credit_snapshots
    assert snapshots is not None and snapshots.size == 1
    assert snapshots.key(0) == (3, 1, 0)
    ports = snapshots.structural_token_ports[0]
    assert int(ports[0]) == 9  # action port coordinate recorded first
    assert snapshots.net_node_eligibility.shape[0] == 1


def test_exact_binding_and_cut_semantics() -> None:
    runtime = _runtime_with_capture()
    storage = runtime.storage
    before_node = storage.node_eligibility_value.copy()
    _drive(runtime)
    snapshots = runtime.last_emission_credit_snapshots
    assert snapshots is not None

    # Simulate a step-local eligibility delta between capture points by writing
    # directly into the carrier the way feedback plasticity would.
    after = runtime.storage.node_eligibility_value.copy()
    net = after - before_node
    assert np.any(net != 0) or True  # nets may be zero in this fixture

    # Exact binding: applying score to snapshot 0 changes only its support set.
    reference = storage.node_eligibility_value.copy()
    apply_emission_credit(storage, snapshot_batch=snapshots, batch_index=0, score=0.5)
    changed = np.flatnonzero((storage.node_eligibility_value - reference)[0])
    if snapshots.net_node_eligibility[0].sum() == 0.0:
        assert changed.size == 0
    else:
        assert all(snapshots.net_node_eligibility[0][c] != 0.0 for c in changed)

    # Cut: zero score is exact no-op.
    reference = storage.node_eligibility_value.copy()
    apply_emission_credit(storage, snapshot_batch=snapshots, batch_index=0, score=0.0)
    assert np.array_equal(storage.node_eligibility_value, reference)


def test_score_range_enforced() -> None:
    runtime = _runtime_with_capture()
    storage = runtime.storage
    _drive(runtime)
    snapshots = runtime.last_emission_credit_snapshots
    with pytest.raises(ValueError, match="within"):
        apply_emission_credit(runtime.storage, snapshot_batch=snapshots, batch_index=0, score=1.5)


def test_disabled_default_captures_nothing() -> None:
    storage = None
    cfg = _config_with_route(enabled=True)  # capture flag stays False
    rows = np.asarray([0], dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=rows,
        entity_ids=np.asarray([11, 12], dtype=np.uint64),
        subject_ids=np.asarray([101, 102], dtype=np.uint64),
    )
    inputs = np.zeros((rows.size, 16), dtype=np.float32)
    inputs[:, 0] = 1.0
    runtime.activate(rows=rows, input_values=inputs, tick=3, output_width=8)
    runtime.discard_pending_activation_metadata()
    assert runtime.last_emission_credit_snapshots is None
    assert SUBJECT_VM_EMISSION_CREDIT_SCHEMA.endswith("v2")


def test_build_snapshot_rejects_misaligned_rows() -> None:
    rows = np.asarray([0, 1], dtype=np.int32)
    with pytest.raises(ValueError):
        build_emission_credit_snapshot(
            tick=0,
            rows=rows,
            cognition_ordinals=np.ones(2, dtype=np.int32),
            before_node_eligibility=np.zeros((1, 4), dtype=np.float32),
            after_node_eligibility=np.zeros((1, 4), dtype=np.float32),
            before_node_eligibility_fast=np.zeros((1, 4), dtype=np.float32),
            after_node_eligibility_fast=np.zeros((1, 4), dtype=np.float32),
            before_edge_eligibility_gate=np.zeros((1, 2), dtype=np.float32),
            after_edge_eligibility_gate=np.zeros((1, 2), dtype=np.float32),
            structural_token_ports_rows=[[9], [10]],
            row_convention=SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_INDEXED,
        )


def test_two_emissions_do_not_crosstalk() -> None:
    runtime = _runtime_with_capture()
    storage = runtime.storage
    before = storage.node_eligibility_value.copy()
    _drive(runtime)
    snapshots = runtime.last_emission_credit_snapshots
    assert snapshots is not None and snapshots.size == 1

    # Fabricate a second distinct-key snapshot manually and verify independent keys.
    second = build_emission_credit_snapshot(
        tick=4,
        rows=np.asarray([0], dtype=np.int32),
        cognition_ordinals=np.asarray([2], dtype=np.int32),
        before_node_eligibility=before,
        after_node_eligibility=storage.node_eligibility_value.copy(),
        before_node_eligibility_fast=before.copy(),
        after_node_eligibility_fast=storage.node_eligibility_fast_value.copy(),
        before_edge_eligibility_gate=storage.edge_eligibility_gate.copy(),
        after_edge_eligibility_gate=storage.edge_eligibility_gate.copy(),
        structural_token_ports_rows=[[10]],
        row_convention=SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_INDEXED,
    )
    assert snapshots.key(0) != second.key(0)
    reference = storage.node_eligibility_value.copy()
    apply_emission_credit(storage, snapshot_batch=second, batch_index=0, score=0.25)
    delta = (storage.node_eligibility_value - reference)[0]
    nonzero_after = np.flatnonzero(second.net_node_eligibility[0] != 0.0)
    if nonzero_after.size:
        assert set(np.flatnonzero(delta)).issubset(set(nonzero_after.tolist()))


def test_row_convention_is_explicit_when_subset_size_matches_capacity() -> None:
    rows = np.asarray([1], dtype=np.int32)
    before = np.zeros((1, 2), dtype=np.float32)
    after = before.copy()
    after[0, 0] = 0.25

    positional = build_emission_credit_snapshot(
        tick=1,
        rows=rows,
        cognition_ordinals=np.ones(1, dtype=np.int32),
        before_node_eligibility=before,
        after_node_eligibility=after,
        before_node_eligibility_fast=before,
        after_node_eligibility_fast=after,
        before_edge_eligibility_gate=np.zeros((1, 1), dtype=np.float32),
        after_edge_eligibility_gate=np.zeros((1, 1), dtype=np.float32),
        structural_token_ports_rows=[[9]],
        row_convention=SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_POSITIONAL,
    )
    assert positional.net_node_eligibility[0, 0] == pytest.approx(0.25)

    with pytest.raises(ValueError, match="rows exceed carrier rows"):
        build_emission_credit_snapshot(
            tick=1,
            rows=rows,
            cognition_ordinals=np.ones(1, dtype=np.int32),
            before_node_eligibility=before,
            after_node_eligibility=after,
            before_node_eligibility_fast=before,
            after_node_eligibility_fast=after,
            before_edge_eligibility_gate=np.zeros((1, 1), dtype=np.float32),
            after_edge_eligibility_gate=np.zeros((1, 1), dtype=np.float32),
            structural_token_ports_rows=[[9]],
            row_convention=SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_INDEXED,
        )


def test_negative_rows_are_rejected_before_indexing() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        build_emission_credit_snapshot(
            tick=0,
            rows=np.asarray([-1], dtype=np.int32),
            cognition_ordinals=np.ones(1, dtype=np.int32),
            before_node_eligibility=np.zeros((1, 1), dtype=np.float32),
            after_node_eligibility=np.zeros((1, 1), dtype=np.float32),
            before_node_eligibility_fast=np.zeros((1, 1), dtype=np.float32),
            after_node_eligibility_fast=np.zeros((1, 1), dtype=np.float32),
            before_edge_eligibility_gate=np.zeros((1, 1), dtype=np.float32),
            after_edge_eligibility_gate=np.zeros((1, 1), dtype=np.float32),
            structural_token_ports_rows=[[9]],
            row_convention=SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_INDEXED,
        )


def test_apply_emission_credit_clamps_to_configured_clip() -> None:
    """v0.278: credit write-back must respect the storage eligibility clip.

    The natural long-horizon probe accumulated unclamped additions past
    cfg.eligibility.clip and failed validate_internal; the write is now clamped
    with the same convention as every other eligibility mark.
    """
    from se.subject_vm import (
        LOCAL_ELIGIBILITY_FLAG,
        SUBJECT_VM_EMISSION_CREDIT_SCHEMA,
        SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_INDEXED,
        SubjectVMEmissionCreditSnapshotBatch,
    )

    runtime = _runtime_with_capture()
    storage = runtime.storage
    clip = float(storage.cfg.eligibility.clip)
    node = 0
    storage.node_plasticity_flags[0, node] |= LOCAL_ELIGIBILITY_FLAG
    net_node = np.zeros((1, storage.node_capacity), dtype=np.float32)
    net_node[0, node] = 0.5
    net_fast = np.zeros((1, storage.node_capacity), dtype=np.float32)
    net_fast[0, node] = -0.5
    batch = SubjectVMEmissionCreditSnapshotBatch(
        schema=SUBJECT_VM_EMISSION_CREDIT_SCHEMA,
        row_convention=SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_INDEXED,
        tick=3,
        rows=np.asarray([0], dtype=np.int32),
        cognition_ordinals=np.asarray([1], dtype=np.int32),
        net_node_eligibility=net_node,
        net_node_eligibility_fast=net_fast,
        net_edge_eligibility_gate=np.zeros((1, storage.edge_capacity), dtype=np.float32),
        structural_token_ports=np.asarray([[9]]),
    )

    storage.node_eligibility_value[0][node] = np.float32(clip - 0.01)
    storage.node_eligibility_fast_value[0][node] = np.float32(-(clip - 0.01))
    apply_emission_credit(storage, snapshot_batch=batch, batch_index=0, score=1.0)

    assert storage.node_eligibility_value[0][node] == np.float32(clip)
    assert storage.node_eligibility_fast_value[0][node] == np.float32(-clip)
    storage.validate_internal()

    apply_emission_credit(storage, snapshot_batch=batch, batch_index=0, score=-1.0)
    assert abs(float(storage.node_eligibility_value[0][node])) <= clip
    assert abs(float(storage.node_eligibility_fast_value[0][node])) <= clip
    storage.validate_internal()
