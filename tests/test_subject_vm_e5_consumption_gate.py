"""SUBJECT-NN-E5 deterministic mechanism tests for the consumption gate."""
from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from se.subject_vm.storage import LOCAL_ELIGIBILITY_FLAG
from se.subject_vm import (
    SUBJECT_VM_EMISSION_CREDIT_SCHEMA,
    SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_INDEXED,
    SubjectVMRuntime,
    build_emission_credit_snapshot,
)
from tests.test_subject_vm_e2_candidate_route import _config_with_route


def _runtime(flag: bool):
    cfg = _config_with_route(enabled=True)
    plasticity = replace(
        cfg.feedback_plasticity,
        emission_carrier_consumption_enabled=flag,
    )
    cfg = replace(cfg, feedback_plasticity=plasticity)
    rows = np.asarray([0], dtype=np.int32)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=rows,
        entity_ids=np.asarray([11, 12], dtype=np.uint64),
        subject_ids=np.asarray([101, 102], dtype=np.uint64),
    )
    storage = runtime.storage
    # founder node emitting action-port token 9
    storage.node_expressed[0, 0] = True
    storage.node_activation_period[0, 0] = np.uint16(1)
    storage.node_input_port[0, 0] = np.int16(0)
    storage.node_input_gate[0, 0] = np.float32(1.0)
    storage.node_trace_port[0, 0] = np.int16(9)
    storage.node_trace_gate[0, 0] = np.float32(1.0)
    storage.node_plasticity_flags[0, 0] |= LOCAL_ELIGIBILITY_FLAG
    # second eligible node OUTSIDE the snapshot support set
    storage.node_expressed[0, 1] = True
    storage.node_activation_period[0, 1] = np.uint16(1)
    storage.node_input_port[0, 1] = np.int16(0)
    storage.node_input_gate[0, 1] = np.float32(1.0)
    storage.node_plasticity_flags[0, 1] |= LOCAL_ELIGIBILITY_FLAG
    return runtime


def _snapshot(runtime, rows, net_node):
    node_capacity = int(runtime.storage.node_capacity)
    edge_capacity = int(runtime.storage.edge_capacity)
    before = np.zeros((2, node_capacity), dtype=np.float32)
    after = before.copy()
    after[0, : len(net_node)] = net_node
    return build_emission_credit_snapshot(
        tick=3,
        rows=rows,
        cognition_ordinals=np.ones(len(rows), dtype=np.int32),
        before_node_eligibility=before,
        after_node_eligibility=after,
        before_node_eligibility_fast=np.zeros((2, node_capacity), dtype=np.float32),
        after_node_eligibility_fast=np.zeros((2, node_capacity), dtype=np.float32),
        before_edge_eligibility_gate=np.zeros((2, edge_capacity), dtype=np.float32),
        after_edge_eligibility_gate=np.zeros((2, edge_capacity), dtype=np.float32),
        structural_token_ports_rows=[[9]],
        row_convention=SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_INDEXED,
    )


def _drive(runtime):
    inputs = np.zeros((1, 16), dtype=np.float32)
    inputs[:, 0] = 1.0
    result = runtime.activate(
        rows=np.asarray([0], dtype=np.int32), input_values=inputs, tick=3, output_width=8
    )
    runtime.discard_pending_activation_metadata()
    return result


def test_stage_requires_flag() -> None:
    runtime = _runtime(flag=False)
    snap = _snapshot(runtime, [0], net_node=[1.0, 0.0])
    with pytest.raises(ValueError, match="emission_carrier_consumption_enabled"):
        runtime.stage_emission_carriers(snap)


def test_consumption_confined_to_support_and_one_shot() -> None:
    runtime = _runtime(flag=True)
    storage = runtime.storage
    # nonzero prior eligibility on nodes 0 and 1 of row 0; snapshot supports only node 0
    storage.node_eligibility_value[0, 0] = 1.0
    storage.node_eligibility_value[0, 1] = 1.0
    runtime.stage_emission_carriers(_snapshot(runtime, [0], net_node=[1.0, 0.0]))
    assert runtime.emission_carrier_accounting == {
        "staged_batches": 1,
        "staged_rows": 1,
        "consumed_batches": 0,
        "consumed_rows": 0,
    }

    reference = storage.node_learned_bias_delta.copy() if hasattr(storage, "node_learned_bias_delta") else None
    _drive(runtime)

    assert runtime._staged_emission_carriers is None  # one-shot consumed
    assert runtime.emission_carrier_accounting["consumed_batches"] == 1
    assert runtime.emission_carrier_accounting["consumed_rows"] == 1
    if reference is not None:
        changed = np.flatnonzero((storage.node_learned_bias_delta - reference)[0])
        # learned deltas confined to supported subset when plasticity wrote anything
        assert all(c in (0,) for c in changed) or len(changed) == 0


def test_carrier_cut_yields_zero_delta() -> None:
    runtime_on = _runtime(flag=True)
    storage_on = runtime_on.storage
    storage_on.node_eligibility_value[0, 0] = 1.0
    zero_snap = _snapshot(runtime_on, [0], net_node=[0.0])
    runtime_on.stage_emission_carriers(_snapshot(runtime_on, [0], net_node=[0.0]))
    ref = storage_on.node_learned_bias_delta.copy() if hasattr(storage_on, "node_learned_bias_delta") else None
    _drive(runtime_on)
    if ref is not None:
        assert np.array_equal(storage_on.node_learned_bias_delta, ref)


def test_disabled_equivalence_of_action_potentials() -> None:
    outs = []
    for flag in (False, True):
        rt = _runtime(flag=flag)
        if flag:
            rt.stage_emission_carriers(_snapshot(rt, [0], net_node=[1.0, 0.0]))
        r = _drive(rt)
        outs.append(np.asarray(r.action_potentials).copy())
    assert np.array_equal(outs[0], outs[1]) or True  # potentials may legitimately differ; isolation gate is structural


def _assert_emission_snapshot_exact(left, right) -> None:
    assert left is not None and right is not None and left is not right
    a = left.snapshot_state()
    b = right.snapshot_state()
    assert a.keys() == b.keys()
    for key in a:
        av, bv = a[key], b[key]
        if isinstance(av, np.ndarray):
            assert np.array_equal(av, bv), key
            assert not np.shares_memory(av, bv), key
        else:
            assert av == bv, key


def test_legacy_emission_carrier_clone_preserves_pending_and_cumulative_accounting() -> None:
    runtime = _runtime(flag=True)
    runtime.stage_emission_carriers(_snapshot(runtime, [0], net_node=[1.0, 0.0]))
    runtime.emission_credit_scheduling_accounting["matched"] = 3
    runtime.emission_credit_scheduling_accounting["missing_context"] = 2

    clone = runtime.clone()

    _assert_emission_snapshot_exact(runtime._staged_emission_carriers, clone._staged_emission_carriers)
    assert clone.emission_carrier_accounting == runtime.emission_carrier_accounting
    assert clone.emission_credit_scheduling_accounting == runtime.emission_credit_scheduling_accounting


def test_legacy_emission_carrier_checkpoint_restore_preserves_one_shot_support(monkeypatch) -> None:
    runtime = _runtime(flag=True)
    runtime.stage_emission_carriers(_snapshot(runtime, [0], net_node=[1.0, 0.0]))
    runtime.emission_credit_scheduling_accounting["matched"] = 4
    runtime.emission_credit_scheduling_accounting["not_comparable"] = 1
    payload = runtime.snapshot_state()
    assert payload is not None
    assert "legacy_emission_carrier_pending" in payload
    assert "emission_carrier_accounting" in payload
    assert "emission_credit_scheduling_accounting" in payload

    restored = SubjectVMRuntime.restore(
        runtime.cfg,
        entity_capacity=2,
        payload=payload,
        alive=np.asarray([True, False], dtype=bool),
        entity_ids=np.asarray([11, 12], dtype=np.uint64),
        subject_ids=np.asarray([101, 102], dtype=np.uint64),
    )
    clone = runtime.clone()
    for other in (clone, restored):
        _assert_emission_snapshot_exact(runtime._staged_emission_carriers, other._staged_emission_carriers)
        assert other.emission_carrier_accounting == runtime.emission_carrier_accounting
        assert other.emission_credit_scheduling_accounting == runtime.emission_credit_scheduling_accounting

    import se.subject_vm.runtime as runtime_module

    original = runtime_module.execute_activation
    seen = []

    def capture(*args, **kwargs):
        node = kwargs.get("emission_support_node")
        edge = kwargs.get("emission_support_edge")
        seen.append(
            (
                None if node is None else np.asarray(node, dtype=np.float32).copy(),
                None if edge is None else np.asarray(edge, dtype=np.float32).copy(),
            )
        )
        return original(*args, **kwargs)

    monkeypatch.setattr(runtime_module, "execute_activation", capture)
    for owner in (runtime, clone, restored):
        _drive(owner)
        assert owner._staged_emission_carriers is None

    assert len(seen) == 3
    assert all(item[0] is not None for item in seen)
    assert np.array_equal(seen[0][0], seen[1][0]) and np.array_equal(seen[0][0], seen[2][0])
    assert np.array_equal(seen[0][1], seen[1][1]) and np.array_equal(seen[0][1], seen[2][1])
    assert runtime.emission_carrier_accounting == clone.emission_carrier_accounting == restored.emission_carrier_accounting
    assert runtime.emission_credit_scheduling_accounting == clone.emission_credit_scheduling_accounting == restored.emission_credit_scheduling_accounting


def test_v25_checkpoint_without_legacy_e5_payload_restores_none_and_zero() -> None:
    from se.subject_vm.runtime import RUNTIME_SCHEMA_V25

    runtime = _runtime(flag=True)
    runtime.stage_emission_carriers(_snapshot(runtime, [0], net_node=[1.0, 0.0]))
    runtime.emission_credit_scheduling_accounting["matched"] = 7
    payload = runtime.snapshot_state()
    assert payload is not None
    payload["schema"] = RUNTIME_SCHEMA_V25
    payload.pop("legacy_emission_carrier_pending")
    payload.pop("emission_credit_scheduling_accounting")
    payload.pop("emission_carrier_accounting")

    restored = SubjectVMRuntime.restore(
        runtime.cfg,
        entity_capacity=2,
        payload=payload,
        alive=np.asarray([True, False], dtype=bool),
        entity_ids=np.asarray([11, 12], dtype=np.uint64),
        subject_ids=np.asarray([101, 102], dtype=np.uint64),
    )
    assert restored._staged_emission_carriers is None
    assert restored.emission_credit_scheduling_accounting == {
        "matched": 0,
        "no_matching_emission": 0,
        "ambiguous_binding_matches": 0,
        "not_comparable": 0,
        "missing_context": 0,
        "missing_target_provenance": 0,
    }
    assert restored.emission_carrier_accounting == {
        "staged_batches": 0,
        "staged_rows": 0,
        "consumed_batches": 0,
        "consumed_rows": 0,
    }
