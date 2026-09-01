from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest

import se.runtime.subject_vm_activation as adapter
from se.experiments import subject_vm_prediction_query_emission as qe0
from se.subject_vm import (
    SUBJECT_VM_COGNITIVE_MICROSTEP_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_CARRY_NEXT_ACTIVATION_SCHEMA,
    SubjectVMCognitiveMicrostepConfig,
    SubjectVMRecallRequestCarryConfig,
    SubjectVMPredictionSettlementBatch,
    SubjectVMThoughtTokenBatch,
    validate_subject_vm_config,
)


def _enable_microstep(runtime, *, max_microsteps: int = 1, carry: bool = False):
    micro = SubjectVMCognitiveMicrostepConfig(
        schema=SUBJECT_VM_COGNITIVE_MICROSTEP_SCHEMA,
        enabled=True,
        max_microsteps=max_microsteps,
        exclude_previous_recalled_event=True,
    )
    recall = replace(
        runtime.cfg.thought_event.recall,
        cognitive_microstep=micro,
        request_carry=(
            SubjectVMRecallRequestCarryConfig(
                schema=SUBJECT_VM_RECALL_REQUEST_CARRY_NEXT_ACTIVATION_SCHEMA,
                enabled=True,
                max_age_ticks=1,
                exclude_source_event=True,
            )
            if carry
            else runtime.cfg.thought_event.recall.request_carry
        ),
    )
    cfg = replace(runtime.cfg, thought_event=replace(runtime.cfg.thought_event, recall=recall))
    validate_subject_vm_config(cfg)
    runtime.cfg = cfg
    assert runtime.storage is not None
    runtime.storage.cfg = cfg
    return runtime


def _simulation(runtime, p: qe0.Parameters):
    rows = np.arange(p.subjects, dtype=np.int32)
    assert runtime.storage is not None
    return SimpleNamespace(
        subject_vm=runtime,
        tick=p.activation_tick,
        execution_backend="cpu",
        requested_backend="cpu",
        cfg=SimpleNamespace(
            entities=SimpleNamespace(max_energy=10.0),
            environment=SimpleNamespace(resource_capacity=np.ones(4, dtype=np.float32) * 10.0),
        ),
        entities=SimpleNamespace(
            alive=np.ones(p.subjects, dtype=bool),
            entity_id=runtime.storage.owner_entity_id.copy(),
            primary_subject_id=runtime.storage.owner_subject_id.copy(),
            integrity=np.ones(p.subjects, dtype=np.float32),
            fertility=np.ones(p.subjects, dtype=np.float32),
            memory=np.zeros((p.subjects, 2), dtype=np.float32),
        ),
        knowledge=SimpleNamespace(observation=None),
        _stage_subject_vm_activation_contribution_trace=lambda _x: None,
        _subject_vm_activation_contribution_rows=lambda active: np.asarray(active, dtype=np.int32),
    ), rows


def test_ms0_config_is_default_off_and_bounded() -> None:
    p = qe0.Parameters()
    cfg = qe0._config(p)
    assert cfg.thought_event.recall.cognitive_microstep == SubjectVMCognitiveMicrostepConfig()
    for bad in (0, 5):
        micro = SubjectVMCognitiveMicrostepConfig(
            schema=SUBJECT_VM_COGNITIVE_MICROSTEP_SCHEMA,
            enabled=True,
            max_microsteps=bad,
            exclude_previous_recalled_event=True,
        )
        changed = replace(
            cfg,
            thought_event=replace(
                cfg.thought_event,
                recall=replace(cfg.thought_event.recall, cognitive_microstep=micro),
            ),
        )
        with pytest.raises(ValueError, match="max_microsteps"):
            validate_subject_vm_config(changed)


def test_ms0_consumes_qe0_request_same_tick_before_any_world_step(monkeypatch: pytest.MonkeyPatch) -> None:
    p = qe0.Parameters()
    rt = _enable_microstep(qe0._runtime(p), max_microsteps=1)
    fixture = qe0._fixture(rt, 71701, p)
    initial = qe0._initial_request(fixture, p, source="neutral-predictor")
    # QC0 carry consumer is the ordinary initial request seam.  For this test we
    # inject the frozen initial LRQ0 request without any world mutation.
    monkeypatch.setattr(rt, "consume_carried_recall_request", lambda **_kwargs: initial)
    monkeypatch.setattr(
        adapter,
        "build_objective_input_ports",
        lambda **_kwargs: np.zeros((p.subjects, 16), dtype=np.float32),
    )
    sim, rows = _simulation(rt, p)
    before_calls = rt.activation_accounting.activation_calls
    before_tick = sim.tick
    potentials = adapter.subject_vm_action_potentials(
        sim,
        rows,
        np.ones(p.subjects, dtype=np.float32) * 5.0,
        np.zeros((p.subjects, 4), dtype=np.float32),
        SimpleNamespace(
            signals=np.zeros((p.subjects, 1), dtype=np.float32),
            subject_vm_signals=None,
            uncertainty=np.zeros(p.subjects, dtype=np.float32),
        ),
    )
    assert potentials is not None
    assert sim.tick == before_tick
    assert rt.activation_accounting.activation_calls - before_calls == 2
    trace = rt.last_cognitive_microstep_trace
    assert trace is not None
    assert trace["executed_microsteps"] == 1
    assert trace["requested_rows_by_step"] == (p.subjects,)
    assert trace["selected_rows_by_step"] == (p.subjects,)
    assert trace["stopped_no_request"] is False
    assert trace["budget_exhausted"] is False
    selection = rt.last_thought_event_recall_selection
    assert selection is not None
    np.testing.assert_array_equal(selection.event_ids, fixture["target_ids"])
    # Only the final activation remains pending for ordinary ObjectiveEvent commit.
    assert rt.has_pending_thought_tokens


def test_ms0_previous_recalled_event_exclusion_is_applied(monkeypatch: pytest.MonkeyPatch) -> None:
    p = qe0.Parameters()
    rt = _enable_microstep(qe0._runtime(p), max_microsteps=1)
    fixture = qe0._fixture(rt, 71702, p)
    initial = qe0._initial_request(fixture, p, source="general-solver")
    monkeypatch.setattr(rt, "consume_carried_recall_request", lambda **_kwargs: initial)
    monkeypatch.setattr(adapter, "build_objective_input_ports", lambda **_kwargs: np.zeros((p.subjects, 16), np.float32))
    sim, rows = _simulation(rt, p)
    adapter.subject_vm_action_potentials(
        sim, rows, np.ones(p.subjects, np.float32) * 5,
        np.zeros((p.subjects, 4), np.float32),
        SimpleNamespace(signals=np.zeros((p.subjects,1),np.float32), subject_vm_signals=None, uncertainty=np.zeros(p.subjects,np.float32)),
    )
    selection = rt.last_thought_event_recall_selection
    assert selection is not None
    np.testing.assert_array_equal(selection.event_ids, fixture["target_ids"])
    assert not np.any(selection.event_ids == fixture["match_ids"])


def test_ms0_internal_activation_suppresses_learning_writes() -> None:
    p = qe0.Parameters()
    rt = _enable_microstep(qe0._runtime(p), max_microsteps=1)
    fixture = qe0._fixture(rt, 71703, p)
    rows = np.arange(p.subjects, dtype=np.int32)
    request = qe0._initial_request(fixture, p, source="neutral-predictor")
    result = rt.activate(
        rows=rows,
        input_values=np.zeros((p.subjects,16),np.float32),
        tick=p.activation_tick,
        output_width=len(qe0.Action),
        thought_event_recall_request=request,
        internal_microstep=True,
    )
    assert result.eligibility_usage is None
    assert result.feedback_plasticity is None
    rt.discard_pending_activation_metadata()


def test_ms0_budget_exhaustion_can_fall_back_to_qc0_next_tick_carry(monkeypatch: pytest.MonkeyPatch) -> None:
    p = qe0.Parameters()
    rt = _enable_microstep(qe0._runtime(p), max_microsteps=1, carry=True)
    fixture = qe0._fixture(rt, 71704, p)
    # Add PFE0-style prediction evidence to the otherwise arena-only target event.
    # This makes the one allowed microstep emit another valid request, forcing
    # budget exhaustion without changing query geometry or selector semantics.
    assert rt.trace_storage is not None and rt.storage is not None
    rows = np.arange(p.subjects, dtype=np.int32)
    target_batch = qe0._objective(rt, tick=p.target_event_tick, ids=fixture["target_ids"])
    target_tokens = SubjectVMThoughtTokenBatch(
        tick=p.target_event_tick,
        rows=rows,
        emitted=np.ones(p.subjects, dtype=bool),
        tokens=fixture["target"].copy(),
        action_potentials=np.zeros((p.subjects, len(qe0.Action)), dtype=np.float32),
    )
    rt.trace_storage.append(
        target_batch,
        target_tokens,
        owner_entity_ids=rt.storage.owner_entity_id,
        owner_subject_ids=rt.storage.owner_subject_id,
        accounting=rt.trace_accounting,
    )
    predicted = np.zeros((p.subjects, 21), dtype=np.float32)
    error = np.zeros_like(predicted)
    error[:, 0] = np.float32(p.historical_error_value)
    rt.trace_storage.record_prediction_settlement(
        SubjectVMPredictionSettlementBatch(
            tick=p.target_event_tick,
            rows=rows,
            settled=np.ones(p.subjects, dtype=bool),
            commitment_serial=fixture["target_ids"] + np.uint64(100),
            commitment_action_ids=np.full(p.subjects, int(qe0.Action.HARVEST), dtype=np.int16),
            event_ids=fixture["target_ids"].copy(),
            prediction_values=predicted,
            realized_values=predicted + error,
            error_values=error,
            write_applied=np.zeros(p.subjects, dtype=bool),
            updated_node_count=np.zeros(p.subjects, dtype=np.uint16),
            updated_edge_count=np.zeros(p.subjects, dtype=np.uint16),
        )
    )
    initial = qe0._initial_request(fixture, p, source="neutral-predictor")
    monkeypatch.setattr(rt, "consume_carried_recall_request", lambda **_kwargs: initial)
    monkeypatch.setattr(adapter, "build_objective_input_ports", lambda **_kwargs: np.zeros((p.subjects, 16), np.float32))
    sim, active = _simulation(rt, p)
    adapter.subject_vm_action_potentials(
        sim, active, np.ones(p.subjects, np.float32) * 5,
        np.zeros((p.subjects, 4), np.float32),
        SimpleNamespace(signals=np.zeros((p.subjects,1),np.float32), subject_vm_signals=None, uncertainty=np.zeros(p.subjects,np.float32)),
    )
    trace = rt.last_cognitive_microstep_trace
    assert trace is not None and trace["executed_microsteps"] == 1
    assert trace["budget_exhausted"] is True
    assert rt.last_emitted_thought_event_recall_request is not None
    # Ordinary current event commit stages that remaining emitted request into QC0.
    current_ids = fixture["dist_ids"] + np.uint64(10_000_000)
    rt.commit_objective_events(qe0._objective(rt, tick=p.activation_tick, ids=current_ids))
    assert rt.carried_recall_request is not None
    carried = rt.consume_carried_recall_request(
        rows=active,
        entity_ids=rt.storage.owner_entity_id,
        subject_ids=rt.storage.owner_subject_id,
        tick=p.activation_tick + 1,
    )
    assert carried is not None
    assert np.all(carried.requested)


def test_ms0_mixed_request_rows_only_execute_internal_step(monkeypatch: pytest.MonkeyPatch) -> None:
    p = qe0.Parameters()
    base = qe0._runtime(p)
    fixture = qe0._fixture(base, 71705, p)
    rows = np.arange(p.subjects, dtype=np.int32)
    requesting = rows[::2]
    stopped = rows[1::2]
    assert base.storage is not None
    # Preserve the same initial LRQ0 selection for every row, but remove the
    # historical-error ingress that drives QE0 request emission on half of them.
    base.storage.node_feedback_gate[stopped, 0] = np.float32(0.0)
    base.storage.validate_internal()

    enabled = _enable_microstep(base.clone(), max_microsteps=1)
    disabled = base.clone()
    initial_enabled = qe0._initial_request(fixture, p, source="neutral-predictor")
    initial_disabled = qe0._initial_request(fixture, p, source="neutral-predictor")
    monkeypatch.setattr(enabled, "consume_carried_recall_request", lambda **_kwargs: initial_enabled)
    monkeypatch.setattr(disabled, "consume_carried_recall_request", lambda **_kwargs: initial_disabled)
    monkeypatch.setattr(
        adapter,
        "build_objective_input_ports",
        lambda **_kwargs: np.zeros((p.subjects, 16), dtype=np.float32),
    )
    sim_enabled, active = _simulation(enabled, p)
    sim_disabled, _ = _simulation(disabled, p)
    info = SimpleNamespace(
        signals=np.zeros((p.subjects, 1), np.float32),
        subject_vm_signals=None,
        uncertainty=np.zeros(p.subjects, np.float32),
    )
    pot_enabled = adapter.subject_vm_action_potentials(
        sim_enabled, active, np.ones(p.subjects, np.float32) * 5,
        np.zeros((p.subjects, 4), np.float32), info,
    )
    pot_disabled = adapter.subject_vm_action_potentials(
        sim_disabled, active, np.ones(p.subjects, np.float32) * 5,
        np.zeros((p.subjects, 4), np.float32), info,
    )
    assert pot_enabled is not None and pot_disabled is not None
    trace = enabled.last_cognitive_microstep_trace
    assert trace is not None
    assert trace["executed_microsteps"] == 1
    assert trace["requested_rows_by_step"] == (requesting.size,)
    assert trace["executed_rows_by_step"] == (requesting.size,)
    assert trace["extra_activation_row_count"] == requesting.size
    # Rows that did not request another cognitive step stay byte-identical to
    # the one-activation control, rather than being dragged through the batch.
    np.testing.assert_array_equal(pot_enabled[stopped], pot_disabled[stopped])
    assert enabled._pending_thought_tokens is not None
    assert disabled._pending_thought_tokens is not None
    np.testing.assert_array_equal(
        enabled._pending_thought_tokens.tokens[stopped],
        disabled._pending_thought_tokens.tokens[stopped],
    )
    # Final pending lineage is row-local: continued rows end at the target
    # recall, stopped rows retain their original matching-failure parent.
    assert enabled._pending_thought_event_recall is not None
    final_selection, _weights = enabled._pending_thought_event_recall
    np.testing.assert_array_equal(final_selection.event_ids[requesting], fixture["target_ids"][requesting])
    np.testing.assert_array_equal(final_selection.event_ids[stopped], fixture["match_ids"][stopped])


def test_ms0_mixed_budget_stages_only_remaining_requested_rows_to_qc0(monkeypatch: pytest.MonkeyPatch) -> None:
    p = qe0.Parameters()
    rt = _enable_microstep(qe0._runtime(p), max_microsteps=1, carry=True)
    fixture = qe0._fixture(rt, 71706, p)
    rows = np.arange(p.subjects, dtype=np.int32)
    requesting = rows[::2]
    # Make the target memory produce another request, so the one allowed
    # microstep exhausts its budget for only the rows that entered it.
    assert rt.trace_storage is not None and rt.storage is not None
    target_batch = qe0._objective(rt, tick=p.target_event_tick, ids=fixture["target_ids"])
    target_tokens = SubjectVMThoughtTokenBatch(
        tick=p.target_event_tick,
        rows=rows,
        emitted=np.ones(p.subjects, dtype=bool),
        tokens=fixture["target"].copy(),
        action_potentials=np.zeros((p.subjects, len(qe0.Action)), dtype=np.float32),
    )
    rt.trace_storage.append(
        target_batch,
        target_tokens,
        owner_entity_ids=rt.storage.owner_entity_id,
        owner_subject_ids=rt.storage.owner_subject_id,
        accounting=rt.trace_accounting,
    )
    predicted = np.zeros((p.subjects, 21), dtype=np.float32)
    error = np.zeros_like(predicted)
    error[:, 0] = np.float32(p.historical_error_value)
    rt.trace_storage.record_prediction_settlement(
        SubjectVMPredictionSettlementBatch(
            tick=p.target_event_tick,
            rows=rows,
            settled=np.ones(p.subjects, dtype=bool),
            commitment_serial=fixture["target_ids"] + np.uint64(100),
            commitment_action_ids=np.full(p.subjects, int(qe0.Action.HARVEST), dtype=np.int16),
            event_ids=fixture["target_ids"].copy(),
            prediction_values=predicted,
            realized_values=predicted + error,
            error_values=error,
            write_applied=np.zeros(p.subjects, dtype=bool),
            updated_node_count=np.zeros(p.subjects, dtype=np.uint16),
            updated_edge_count=np.zeros(p.subjects, dtype=np.uint16),
        )
    )
    initial = qe0._initial_request(fixture, p, source="neutral-predictor")
    requested = np.zeros(p.subjects, dtype=bool)
    requested[requesting] = True
    initial = type(initial)(
        query_schema=initial.query_schema,
        request_source=initial.request_source,
        requested=requested,
        query_tokens=initial.query_tokens,
        query_coordinate_mask=initial.query_coordinate_mask,
        excluded_event_ids=initial.excluded_event_ids,
    )
    monkeypatch.setattr(rt, "consume_carried_recall_request", lambda **_kwargs: initial)
    monkeypatch.setattr(adapter, "build_objective_input_ports", lambda **_kwargs: np.zeros((p.subjects, 16), np.float32))
    sim, active = _simulation(rt, p)
    adapter.subject_vm_action_potentials(
        sim, active, np.ones(p.subjects, np.float32) * 5,
        np.zeros((p.subjects, 4), np.float32),
        SimpleNamespace(signals=np.zeros((p.subjects,1),np.float32), subject_vm_signals=None, uncertainty=np.zeros(p.subjects,np.float32)),
    )
    trace = rt.last_cognitive_microstep_trace
    assert trace is not None
    assert trace["executed_rows_by_step"] == (requesting.size,)
    assert trace["budget_exhausted"] is True
    current_ids = fixture["dist_ids"] + np.uint64(20_000_000)
    rt.commit_objective_events(qe0._objective(rt, tick=p.activation_tick, ids=current_ids))
    assert rt.carried_recall_request is not None
    np.testing.assert_array_equal(rt.carried_recall_request.rows, requesting)
    carried = rt.consume_carried_recall_request(
        rows=active,
        entity_ids=rt.storage.owner_entity_id,
        subject_ids=rt.storage.owner_subject_id,
        tick=p.activation_tick + 1,
    )
    assert carried is not None
    expected = np.zeros(p.subjects, dtype=bool)
    expected[requesting] = True
    np.testing.assert_array_equal(carried.requested, expected)


def test_ms0_internal_microstep_preserves_primary_world_settlement_batches(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    p = qe0.Parameters()
    rt = _enable_microstep(qe0._runtime(p), max_microsteps=1)
    fixture = qe0._fixture(rt, 71707, p)
    initial = qe0._initial_request(fixture, p, source="neutral-predictor")
    monkeypatch.setattr(rt, "consume_carried_recall_request", lambda **_kwargs: initial)
    monkeypatch.setattr(
        adapter,
        "build_objective_input_ports",
        lambda **_kwargs: np.zeros((p.subjects, 16), dtype=np.float32),
    )
    primary_batches = {
        "last_recall_physical_cost_batch": object(),
        "last_topology_physical_cost_batch": object(),
        "last_feedback_physical_cost_batch": object(),
        "last_feedback_plasticity_batch": object(),
    }
    original_activate = rt.activate
    primary_calls = 0

    def wrapped_activate(**kwargs):
        nonlocal primary_calls
        result = original_activate(**kwargs)
        if not bool(kwargs.get("internal_microstep", False)):
            primary_calls += 1
            for name, value in primary_batches.items():
                setattr(rt, name, value)
        return result

    monkeypatch.setattr(rt, "activate", wrapped_activate)
    sim, rows = _simulation(rt, p)
    adapter.subject_vm_action_potentials(
        sim,
        rows,
        np.ones(p.subjects, dtype=np.float32) * 5.0,
        np.zeros((p.subjects, 4), dtype=np.float32),
        SimpleNamespace(
            signals=np.zeros((p.subjects, 1), dtype=np.float32),
            subject_vm_signals=None,
            uncertainty=np.zeros(p.subjects, dtype=np.float32),
        ),
    )
    assert primary_calls == 1
    trace = rt.last_cognitive_microstep_trace
    assert trace is not None and trace["executed_microsteps"] == 1
    for name, value in primary_batches.items():
        assert getattr(rt, name) is value
