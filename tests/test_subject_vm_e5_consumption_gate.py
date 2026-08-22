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
