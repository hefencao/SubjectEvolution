"""Focused contract tests for the default-off E6 per-match carrier lifetime."""
from __future__ import annotations

from dataclasses import asdict, replace
import importlib

import numpy as np
import pytest

from se.subject_vm import (
    SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
    SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA,
    SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_INDEXED,
    SubjectVMEmissionCreditCarrierBatch,
    SubjectVMRuntime,
    SubjectVMRecallRequestEmissionConfig,
    build_emission_credit_snapshot,
    load_subject_vm_config,
    strip_disabled_subject_vm_section,
    validate_subject_vm_config,
)
from se.subject_vm.config import (
    SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_DISABLED_SCHEMA,
)
from se.subject_vm.runtime import RUNTIME_SCHEMA_V23, RUNTIME_SCHEMA_V25
from tests.test_subject_vm_e6_production_scheduling import (
    _activate as _production_activate,
    _emit_and_stage,
    _event,
)
from tests.test_subject_vm_r5_stage_b_loop import (
    _config as _stage_b_config,
    _runtime as _stage_b_runtime,
)


def _lifecycle_config():
    base = _stage_b_config()
    cfg = replace(
        base,
        activation=replace(base.activation, emission_credit_capture_enabled=True),
        feedback_ingress=replace(base.feedback_ingress, max_ingress_paths=1),
        thought_event=replace(
            base.thought_event,
            recall=replace(
                base.thought_event.recall,
                min_age_ticks=1,
                max_ingress_paths=1,
                request_emission=SubjectVMRecallRequestEmissionConfig(),
            ),
        ),
        feedback_plasticity=replace(
            base.feedback_plasticity,
            emission_carrier_consumption_enabled=True,
            emission_credit_binding_enabled=True,
            emission_carrier_lifecycle_schema=SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA,
        ),
    )
    validate_subject_vm_config(cfg)
    return cfg


def _runtime():
    cfg = _lifecycle_config()
    return SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=2,
        active_rows=np.asarray([0, 1], dtype=np.int32),
        entity_ids=np.asarray([11, 12], dtype=np.uint64),
        subject_ids=np.asarray([101, 102], dtype=np.uint64),
    )


def _snapshot(runtime, *, tick: int = 4, ordinals=(1, 1)):
    node_capacity = int(runtime.storage.node_capacity)
    edge_capacity = int(runtime.storage.edge_capacity)
    before_node = np.zeros((2, node_capacity), dtype=np.float32)
    after_node = before_node.copy()
    after_node[0, 0] = 1.0
    after_node[1, 1] = 1.0
    return build_emission_credit_snapshot(
        tick=tick,
        rows=np.asarray([0, 1], dtype=np.int32),
        cognition_ordinals=np.asarray(ordinals, dtype=np.int32),
        before_node_eligibility=before_node,
        after_node_eligibility=after_node,
        before_node_eligibility_fast=np.zeros_like(before_node),
        after_node_eligibility_fast=np.zeros_like(after_node),
        before_edge_eligibility_gate=np.zeros((2, edge_capacity), dtype=np.float32),
        after_edge_eligibility_gate=np.zeros((2, edge_capacity), dtype=np.float32),
        structural_token_ports_rows=[[8], [9]],
        row_convention=SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_INDEXED,
    )


def _carrier(runtime, *, serial: int = 1, staged_tick: int = 4, matched=(0,)):
    snapshot = _snapshot(runtime, tick=staged_tick)
    indices = np.asarray(matched, dtype=np.int32)
    return SubjectVMEmissionCreditCarrierBatch(
        schema=SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA,
        serial=serial,
        staged_tick=staged_tick,
        snapshots=snapshot,
        matched_indices=indices,
        source_event_ids=np.arange(900, 900 + indices.size, dtype=np.uint64),
        owner_entity_ids=np.asarray([11, 12], dtype=np.uint64),
        owner_subject_ids=np.asarray([101, 102], dtype=np.uint64),
    ).normalized()


def _activate(runtime, *, tick: int, rows=(0, 1), cognition_ordinal: int = 1):
    rows_arr = np.asarray(rows, dtype=np.int32)
    result = runtime.activate(
        rows=rows_arr,
        input_values=np.zeros((rows_arr.size, 16), dtype=np.float32),
        tick=tick,
        output_width=8,
        cognition_ordinal=cognition_ordinal,
    )
    runtime.discard_pending_activation_metadata()
    return result


def test_default_off_keeps_legacy_route_and_disabled_payload():
    base = _stage_b_config()
    assert (
        base.feedback_plasticity.emission_carrier_lifecycle_schema
        == SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_DISABLED_SCHEMA
    )
    runtime = SubjectVMRuntime.initialize(
        base,
        entity_capacity=1,
        active_rows=np.asarray([0], dtype=np.int32),
        entity_ids=np.asarray([11], dtype=np.uint64),
        subject_ids=np.asarray([101], dtype=np.uint64),
    )
    assert not runtime.emission_carrier_lifecycle_enabled
    with pytest.raises(ValueError, match="approved schema"):
        runtime.stage_emission_carrier_lifecycle(_carrier(runtime))
    stripped = strip_disabled_subject_vm_section({"subject_vm": asdict(base)})
    plasticity = stripped["subject_vm"].get("feedback_plasticity", {})
    assert "emission_carrier_lifecycle_schema" not in plasticity


def test_loader_and_validation_require_both_legacy_gates():
    base = _stage_b_config()
    raw = asdict(
        replace(
            base,
            feedback_plasticity=replace(
                base.feedback_plasticity,
                emission_carrier_lifecycle_schema=SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA,
            ),
        )
    )
    with pytest.raises(ValueError, match="requires emission credit binding"):
        load_subject_vm_config(raw)
    cfg = _lifecycle_config()
    loaded = load_subject_vm_config(asdict(cfg))
    assert (
        loaded.feedback_plasticity.emission_carrier_lifecycle_schema
        == SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA
    )


def test_only_explicitly_matched_snapshot_rows_reach_e5(monkeypatch):
    runtime = _runtime()
    assert runtime.stage_emission_carrier_lifecycle(_carrier(runtime, matched=(0,)))
    module = importlib.import_module("se.subject_vm.runtime")
    original = module.execute_activation
    captured = {}

    def wrapped(*args, **kwargs):
        captured["node"] = np.asarray(kwargs["emission_support_node"]).copy()
        captured["edge"] = (
            None
            if kwargs["emission_support_edge"] is None
            else np.asarray(kwargs["emission_support_edge"]).copy()
        )
        return original(*args, **kwargs)

    monkeypatch.setattr(module, "execute_activation", wrapped)
    _activate(runtime, tick=5)
    assert captured["node"][0, 0] == 1.0
    assert float(np.sum(captured["node"][1])) == 0.0
    assert runtime.emission_carrier_lifecycle_accounting["consumed_rows"] == 1
    assert runtime._staged_emission_carrier_lifecycle is None


def test_runtime_settlement_stages_exact_match_and_consumes_next_tick():
    runtime = _stage_b_runtime(binding=True)
    cfg = replace(
        runtime.cfg,
        feedback_plasticity=replace(
            runtime.cfg.feedback_plasticity,
            emission_carrier_lifecycle_schema=SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA,
        ),
    )
    # The test helper has already built the graph/storage; both owners must
    # see the same opt-in config for this production-path exercise.
    runtime.cfg = cfg
    runtime.storage.cfg = cfg
    _emit_and_stage(runtime)
    before = runtime.storage.node_eligibility_value.copy()
    runtime.commit_objective_events(_event(runtime, tick=2, event_id=777, delta=0.4))
    pending = runtime._staged_emission_carrier_lifecycle
    assert pending is not None
    assert pending.matched_indices.tolist() == [0]
    assert pending.source_event_ids.tolist() == [777]
    assert runtime.emission_carrier_lifecycle_accounting["staged_rows"] == 1
    assert not np.array_equal(runtime.storage.node_eligibility_value, before)
    _production_activate(runtime, 3)
    assert runtime._staged_emission_carrier_lifecycle is None
    assert runtime.emission_carrier_lifecycle_accounting["consumed_rows"] == 1


@pytest.mark.parametrize(
    ("tick", "ordinal", "accounting_key"),
    [
        (4, 1, "same_tick_drops"),
        (6, 1, "expired_drops"),
    ],
)
def test_lifecycle_rejects_wrong_time_or_ordinal(tick, ordinal, accounting_key):
    runtime = _runtime()
    runtime.stage_emission_carrier_lifecycle(_carrier(runtime))
    _activate(runtime, tick=tick, cognition_ordinal=ordinal)
    assert runtime._staged_emission_carrier_lifecycle is None
    assert runtime.emission_carrier_lifecycle_accounting[accounting_key] == 1


def test_reordered_row_set_consumes_with_masks_realigned():
    """v0.283: batch-set identity became per-row owner identity."""
    runtime = _runtime()
    runtime.stage_emission_carrier_lifecycle(_carrier(runtime))
    result = _activate(runtime, tick=5, rows=(1, 0))
    assert runtime._staged_emission_carrier_lifecycle is None
    assert runtime.emission_carrier_lifecycle_accounting["consumed_batches"] == 1
    assert runtime.emission_carrier_lifecycle_accounting["consumed_rows"] == 1
    assert result.feedback_plasticity is not None


def test_remap_owner_row_is_dropped_and_unmatched_survivor_yields_nothing():
    runtime = _runtime()
    runtime.stage_emission_carrier_lifecycle(_carrier(runtime, matched=(0,)))
    runtime.storage.owner_entity_id[0] = np.uint64(99)
    _activate(runtime, tick=5, rows=(0, 1))
    assert runtime.emission_carrier_lifecycle_accounting["remap_drops"] == 1
    # The only matched row remapped; nothing enters support and the envelope
    # is discarded as a whole.
    assert runtime.emission_carrier_lifecycle_accounting["all_rows_absent_drops"] == 1
    assert runtime._staged_emission_carrier_lifecycle is None


def test_repeated_staging_does_not_overwrite_and_counts_overflow():
    runtime = _runtime()
    first = _carrier(runtime, serial=1)
    second = _carrier(runtime, serial=2, matched=(1,))
    assert runtime.stage_emission_carrier_lifecycle(first)
    assert not runtime.stage_emission_carrier_lifecycle(second)
    assert runtime._staged_emission_carrier_lifecycle.serial == 1
    assert runtime.emission_carrier_lifecycle_accounting["overflow_drops"] == 1


def test_checkpoint_restore_clone_and_v23_restore_drop_pending():
    runtime = _runtime()
    runtime.stage_emission_carrier_lifecycle(_carrier(runtime))
    payload = runtime.snapshot_state()
    restored = SubjectVMRuntime.restore(
        runtime.cfg,
        entity_capacity=2,
        payload=payload,
        alive=np.asarray([True, True]),
        entity_ids=np.asarray([11, 12], dtype=np.uint64),
        subject_ids=np.asarray([101, 102], dtype=np.uint64),
    )
    assert restored._staged_emission_carrier_lifecycle is not None
    assert restored._staged_emission_carrier_lifecycle.serial == 1
    cloned = runtime.clone()
    assert cloned._staged_emission_carrier_lifecycle is not None
    assert cloned._staged_emission_carrier_lifecycle.serial == 1

    v25_payload = dict(payload)
    v25_payload["schema"] = RUNTIME_SCHEMA_V25
    v25_payload.pop("legacy_emission_carrier_pending")
    v25_payload.pop("emission_credit_scheduling_accounting")
    v25_payload.pop("emission_carrier_accounting")
    v25 = SubjectVMRuntime.restore(
        runtime.cfg,
        entity_capacity=2,
        payload=v25_payload,
        alive=np.asarray([True, True]),
        entity_ids=np.asarray([11, 12], dtype=np.uint64),
        subject_ids=np.asarray([101, 102], dtype=np.uint64),
    )
    assert v25._staged_emission_carrier_lifecycle is not None
    assert v25._staged_emission_carrier_lifecycle.serial == 1

    old_payload = dict(payload)
    old_payload["schema"] = RUNTIME_SCHEMA_V23
    old_payload.pop("emission_carrier_lifecycle_pending", None)
    old_payload.pop("emission_carrier_lifecycle_accounting", None)
    old_payload.pop("emission_carrier_lifecycle_serial", None)
    old = SubjectVMRuntime.restore(
        runtime.cfg,
        entity_capacity=2,
        payload=old_payload,
        alive=np.asarray([True, True]),
        entity_ids=np.asarray([11, 12], dtype=np.uint64),
        subject_ids=np.asarray([101, 102], dtype=np.uint64),
    )
    assert old._staged_emission_carrier_lifecycle is None


def test_carrier_rejects_duplicate_source_or_candidate_identity():
    rt = _runtime()
    carrier = _carrier(rt)
    with pytest.raises(ValueError, match="source events"):
        replace(
            carrier,
            source_event_ids=np.asarray([900, 900], dtype=np.uint64),
            matched_indices=np.asarray([0, 1], dtype=np.int32),
        ).normalized()
    with pytest.raises(ValueError, match="matched indices"):
        replace(
            carrier,
            source_event_ids=np.asarray([900, 901], dtype=np.uint64),
            matched_indices=np.asarray([0, 0], dtype=np.int32),
        ).normalized()


def test_partial_absence_consumes_only_surviving_matched_row(monkeypatch):
    import importlib as _importlib

    runtime = _runtime()
    runtime.stage_emission_carrier_lifecycle(_carrier(runtime, matched=(0,)))
    module = _importlib.import_module("se.subject_vm.runtime")
    original = module.execute_activation
    captured = {}

    def wrapped(*args, **kwargs):
        captured["node"] = np.asarray(kwargs["emission_support_node"]).copy()
        return original(*args, **kwargs)

    monkeypatch.setattr(module, "execute_activation", wrapped)
    _activate(runtime, tick=5, rows=(0,))  # owner 12 absent
    assert runtime.emission_carrier_lifecycle_accounting["absent_owner_row_drops"] == 1
    assert runtime.emission_carrier_lifecycle_accounting["consumed_rows"] == 1
    assert float(np.sum(captured["node"][0])) > 0.0


def test_arbitrary_per_row_ordinals_no_longer_gate_consumption():
    runtime = _runtime()
    runtime.stage_emission_carrier_lifecycle(_carrier(runtime, matched=(0,)))
    _activate(runtime, tick=5, cognition_ordinal=7)
    assert runtime.emission_carrier_lifecycle_accounting["consumed_rows"] == 1
