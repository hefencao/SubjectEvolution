from __future__ import annotations

from dataclasses import asdict, replace
from types import SimpleNamespace

import numpy as np
import pytest

import se.runtime.subject_vm_activation as adapter
from se.experiments import subject_vm_prediction_query_emission as qe0
from se.subject_vm import (
    SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
    SUBJECT_VM_COGNITIVE_MICROSTEP_ORDERED_BUDGET_SCHEMA,
    SUBJECT_VM_COGNITIVE_MICROSTEP_SCHEMA,
    SUBJECT_VM_INTERMEDIATE_THOUGHT_EVENT_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
    SubjectVMCognitiveMicrostepConfig,
    SubjectVMRecallRequestEmissionConfig,
    load_subject_vm_config,
    validate_subject_vm_config,
)


def _ordered_emission() -> SubjectVMRecallRequestEmissionConfig:
    return SubjectVMRecallRequestEmissionConfig(
        schema=SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
        enabled=True,
        request_token_port=-1,
        request_threshold=0.0,
        query_token_ports=(1, 3, 5),
    )


def _enable_ordered(
    runtime,
    *,
    max_microsteps: int = 2,
    persist_intermediate: bool = False,
):
    microstep = SubjectVMCognitiveMicrostepConfig(
        schema=SUBJECT_VM_COGNITIVE_MICROSTEP_ORDERED_BUDGET_SCHEMA,
        enabled=True,
        max_microsteps=max_microsteps,
        exclude_previous_recalled_event=True,
        intermediate_thought_event_schema=(
            SUBJECT_VM_INTERMEDIATE_THOUGHT_EVENT_SCHEMA
            if persist_intermediate
            else "disabled"
        ),
        persist_intermediate_thought_events=persist_intermediate,
    )
    recall = replace(
        runtime.cfg.thought_event.recall,
        request_emission=_ordered_emission(),
        cognitive_microstep=microstep,
    )
    cfg = replace(
        runtime.cfg,
        thought_event=replace(runtime.cfg.thought_event, recall=recall),
    )
    validate_subject_vm_config(cfg)
    runtime.cfg = cfg
    assert runtime.storage is not None
    runtime.storage.cfg = cfg
    return runtime


def _simulation(runtime, parameters: qe0.Parameters):
    rows = np.arange(parameters.subjects, dtype=np.int32)
    assert runtime.storage is not None
    simulation = SimpleNamespace(
        subject_vm=runtime,
        tick=parameters.activation_tick,
        execution_backend="cpu",
        requested_backend="cpu",
        cfg=SimpleNamespace(
            entities=SimpleNamespace(max_energy=10.0),
            environment=SimpleNamespace(
                resource_capacity=np.ones(4, dtype=np.float32) * 10.0
            ),
        ),
        entities=SimpleNamespace(
            alive=np.ones(parameters.subjects, dtype=bool),
            entity_id=runtime.storage.owner_entity_id.copy(),
            primary_subject_id=runtime.storage.owner_subject_id.copy(),
            integrity=np.ones(parameters.subjects, dtype=np.float32),
            fertility=np.ones(parameters.subjects, dtype=np.float32),
            memory=np.zeros((parameters.subjects, 2), dtype=np.float32),
        ),
        knowledge=SimpleNamespace(observation=None),
        _stage_subject_vm_activation_contribution_trace=lambda _value: None,
        _subject_vm_activation_contribution_rows=lambda active: np.asarray(
            active, dtype=np.int32
        ),
    )
    return simulation, rows


def test_ordered_operation_config_roundtrips_and_matches_scheduler() -> None:
    base = qe0._config(qe0.Parameters())
    ordered = replace(
        base,
        thought_event=replace(
            base.thought_event,
            recall=replace(
                base.thought_event.recall,
                request_emission=_ordered_emission(),
                cognitive_microstep=SubjectVMCognitiveMicrostepConfig(
                    schema=SUBJECT_VM_COGNITIVE_MICROSTEP_ORDERED_BUDGET_SCHEMA,
                    enabled=True,
                    max_microsteps=2,
                    exclude_previous_recalled_event=True,
                ),
            ),
        ),
    )
    validate_subject_vm_config(ordered)
    assert load_subject_vm_config(asdict(ordered)) == ordered

    legacy_scheduler = replace(
        ordered,
        thought_event=replace(
            ordered.thought_event,
            recall=replace(
                ordered.thought_event.recall,
                cognitive_microstep=replace(
                    ordered.thought_event.recall.cognitive_microstep,
                    schema=SUBJECT_VM_COGNITIVE_MICROSTEP_SCHEMA,
                ),
            ),
        ),
    )
    with pytest.raises(ValueError, match="emission schema does not match"):
        validate_subject_vm_config(legacy_scheduler)

    with pytest.raises(ValueError, match="cannot configure request control/threshold"):
        validate_subject_vm_config(
            replace(
                ordered,
                thought_event=replace(
                    ordered.thought_event,
                    recall=replace(
                        ordered.thought_event.recall,
                        request_emission=replace(
                            _ordered_emission(),
                            request_token_port=0,
                            request_threshold=0.5,
                        ),
                    ),
                ),
            )
        )


def test_activation_emits_ordered_operation_without_request_or_priority_fields() -> None:
    parameters = qe0.Parameters()
    runtime = _enable_ordered(qe0._runtime(parameters), max_microsteps=1)
    fixture = qe0._fixture(runtime, 74601, parameters)
    initial_request = qe0._initial_request(
        fixture, parameters, source="neutral-initial-query"
    )
    result = runtime.activate(
        rows=fixture["rows"],
        input_values=np.zeros((parameters.subjects, 16), dtype=np.float32),
        tick=parameters.activation_tick,
        output_width=len(qe0.Action),
        thought_event_recall_request=initial_request,
    )
    operation = result.emitted_cognition_operation
    assert operation is not None
    assert operation.schema == SUBJECT_VM_COGNITION_OPERATION_SCHEMA
    assert operation.cognition_ordinals.tolist() == [1] * parameters.subjects
    assert operation.emitted.tolist() == [True] * parameters.subjects
    assert operation.query_coordinate_mask[:, [1, 3, 5]].all()
    assert not hasattr(operation, "requested")
    assert not hasattr(operation, "priority")
    assert result.emitted_recall_request is None

    recall_request = operation.as_recall_request()
    assert recall_request.requested.tolist() == [True] * parameters.subjects
    assert recall_request.request_source == "graph-token-ordered-operation"
    runtime.discard_pending_activation_metadata()


def test_ordered_operation_rejects_ordinal_wraparound() -> None:
    parameters = qe0.Parameters()
    runtime = _enable_ordered(qe0._runtime(parameters), max_microsteps=1)
    fixture = qe0._fixture(runtime, 74603, parameters)
    with pytest.raises(ValueError, match="ordinal is outside bounded range"):
        runtime.activate(
            rows=fixture["rows"],
            input_values=np.zeros((parameters.subjects, 16), dtype=np.float32),
            tick=parameters.activation_tick,
            output_width=len(qe0.Action),
            cognition_ordinal=257,
        )
    runtime.discard_pending_activation_metadata()


def test_ordered_scheduler_runs_full_budget_without_request_row_gating(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    parameters = qe0.Parameters()
    runtime = _enable_ordered(
        qe0._runtime(parameters), max_microsteps=2, persist_intermediate=True
    )
    fixture = qe0._fixture(runtime, 74602, parameters)
    initial_request = qe0._initial_request(
        fixture, parameters, source="neutral-initial-query"
    )
    assert runtime.storage is not None
    runtime.storage.node_trace_port[0, :] = np.int16(-1)
    runtime.storage.validate_internal()

    monkeypatch.setattr(
        runtime, "consume_carried_recall_request", lambda **_kwargs: initial_request
    )
    monkeypatch.setattr(
        adapter,
        "build_objective_input_ports",
        lambda **_kwargs: np.zeros((parameters.subjects, 16), dtype=np.float32),
    )
    simulation, rows = _simulation(runtime, parameters)
    before_calls = runtime.activation_accounting.activation_calls
    potentials = adapter.subject_vm_action_potentials(
        simulation,
        rows,
        np.ones(parameters.subjects, dtype=np.float32) * 5.0,
        np.zeros((parameters.subjects, 4), dtype=np.float32),
        SimpleNamespace(
            signals=np.zeros((parameters.subjects, 1), dtype=np.float32),
            subject_vm_signals=None,
            uncertainty=np.zeros(parameters.subjects, dtype=np.float32),
        ),
    )
    assert potentials is not None
    assert runtime.activation_accounting.activation_calls - before_calls == 3
    trace = runtime.last_cognitive_microstep_trace
    assert trace is not None
    assert trace["executed_microsteps"] == 2
    assert trace["executed_rows_by_step"] == (
        parameters.subjects,
        parameters.subjects,
    )
    assert trace["emitted_operation_rows_by_step"] == (
        parameters.subjects - 1,
        parameters.subjects - 1,
    )
    assert trace["operation_ordinals_by_step"] == (1, 2)
    assert trace["requested_rows_by_step"] == ()
    assert trace["stopped_no_request"] is False
    assert trace["budget_exhausted"] is True
    assert trace["termination_reason"] == "cognition_budget_exhausted"
    assert trace["world_boundary_yield"] is True
    assert all(
        all(event_id != 0 for event_id in ids[1:])
        for ids in trace["internal_thought_event_ids_by_step"]
    )
    assert runtime.last_emitted_cognition_operation is not None
    assert runtime.last_emitted_cognition_operation.cognition_ordinals.tolist() == [
        3
    ] * parameters.subjects
    assert runtime.last_emitted_thought_event_recall_request is None


def test_ordered_scheduler_offers_exactly_two_epistemic_readback_transitions(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Readback is attached to the two existing transitions, never after internal2."""
    parameters = qe0.Parameters()
    runtime = _enable_ordered(
        qe0._runtime(parameters), max_microsteps=2, persist_intermediate=True
    )
    fixture = qe0._fixture(runtime, 74612, parameters)
    initial_request = qe0._initial_request(
        fixture, parameters, source="neutral-initial-query"
    )
    assert runtime.storage is not None
    runtime.storage.node_trace_port[0, :] = np.int16(-1)
    runtime.storage.validate_internal()
    monkeypatch.setattr(
        runtime, "consume_carried_recall_request", lambda **_kwargs: initial_request
    )
    monkeypatch.setattr(
        adapter,
        "build_objective_input_ports",
        lambda **_kwargs: np.zeros((parameters.subjects, 16), dtype=np.float32),
    )
    monkeypatch.setattr(
        type(runtime), "epistemic_readback_enabled", property(lambda _self: True)
    )

    calls: list[tuple[np.ndarray, np.ndarray]] = []

    def fake_readback(_simulation, *, rows, input_values, available_energy, excluded_content_ids):
        rows = np.asarray(rows, dtype=np.int32)
        energy = np.asarray(available_energy, dtype=np.float64)
        calls.append((rows.copy(), energy.copy()))
        count = int(rows.size)
        zeros = np.zeros(count, dtype=np.int64)
        return SimpleNamespace(
            remaining_energy=energy.copy(),
            excluded_content_ids=tuple(excluded_content_ids),
            input_values=np.asarray(input_values, dtype=np.float32).copy(),
            exposed=np.zeros(count, dtype=bool),
            selected_content_ids=np.zeros(count, dtype=np.uint64),
            cost_batch=SimpleNamespace(
                projection_cost_units=zeros.copy(),
                search_cost_units=zeros.copy(),
                read_cost_units=zeros.copy(),
                ingress_cost_units=zeros.copy(),
            ),
        )

    monkeypatch.setattr(adapter, "prepare_epistemic_readback_transition", fake_readback)
    simulation, rows = _simulation(runtime, parameters)
    adapter.subject_vm_action_potentials(
        simulation,
        rows,
        np.ones(parameters.subjects, dtype=np.float32) * 5.0,
        np.zeros((parameters.subjects, 4), dtype=np.float32),
        SimpleNamespace(
            signals=np.zeros((parameters.subjects, 1), dtype=np.float32),
            subject_vm_signals=None,
            uncertainty=np.zeros(parameters.subjects, dtype=np.float32),
        ),
    )

    assert len(calls) == 2
    assert all(np.array_equal(call_rows, rows) for call_rows, _ in calls)
    trace = runtime.last_cognitive_microstep_trace
    assert trace is not None
    assert trace["executed_microsteps"] == 2
    assert trace["epistemic_readback_exposed_rows_by_step"] == (0, 0)
    assert trace["epistemic_readback_cost_units_by_step"] == (
        (0, 0, 0, 0),
        (0, 0, 0, 0),
    )
