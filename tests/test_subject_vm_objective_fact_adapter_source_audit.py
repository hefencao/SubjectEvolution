from __future__ import annotations

from inspect import signature

import numpy as np

from se.subject_vm import (
    OBJECTIVE_EVENT_DELTA_NAMES,
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_INPUT_PORTS,
    SUBJECT_VM_MODULATION_FACT_WIDTH,
    build_objective_input_ports,
)
from se.subject_vm.feedback_ingress import read_latest_objective_feedback
from se.subject_vm.modulation import objective_fact_vector
from se.subject_vm.prediction import project_predictions
from tests.test_subject_vm_feedback_ingress_fbi1 import (
    _event as feedback_event,
    _runtime as feedback_runtime,
)
from tests.test_subject_vm_prediction_error_ingress import _runtime as prediction_runtime


def test_objective_fact_vector_preserves_raw_coordinate_order_and_units() -> None:
    objective_delta = np.arange(len(OBJECTIVE_EVENT_DELTA_NAMES), dtype=np.float64) + 0.125
    resource_delta = np.asarray([101.5, -202.25, 303.75, -404.5], dtype=np.float64)
    internal_resource_delta = np.asarray([-11.25, 22.5, -33.75, 44.0], dtype=np.float64)

    actual = objective_fact_vector(
        objective_delta=objective_delta,
        resource_delta=resource_delta,
        internal_resource_delta=internal_resource_delta,
        energy_cost=505.25,
    )
    expected = np.concatenate(
        (objective_delta, resource_delta, internal_resource_delta, np.asarray([505.25]))
    )

    assert actual.shape == (SUBJECT_VM_MODULATION_FACT_WIDTH,)
    np.testing.assert_array_equal(actual, expected)


def test_global_fact_clip_collapses_distinct_raw_magnitudes() -> None:
    def observe(energy_delta: float, event_id: int) -> tuple[np.ndarray, np.ndarray]:
        runtime = feedback_runtime()
        runtime.commit_objective_events(
            feedback_event(
                runtime,
                tick=0,
                event_id=event_id,
                action_id=2,
                energy_delta=energy_delta,
            )
        )
        assert runtime.storage is not None
        raw = runtime.storage.feedback_fact[0].copy()
        visible = read_latest_objective_feedback(
            runtime.storage,
            rows=np.asarray([0], dtype=np.int32),
            tick=1,
            fact_clip=4.0,
        ).values.copy()
        return raw, visible

    raw_low, visible_low = observe(4.1, 7001)
    raw_high, visible_high = observe(400.0, 7002)

    assert raw_low[0] != raw_high[0]
    np.testing.assert_array_equal(visible_low, visible_high)
    assert visible_low[0, SUBJECT_VM_FEEDBACK_ACTION_WIDTH] == 4.0


def test_ordinary_objective_input_has_no_current_fact_argument_or_channel() -> None:
    parameter_names = set(signature(build_objective_input_ports).parameters)
    assert not parameter_names.intersection(
        {
            "current_facts",
            "objective_facts",
            "objective_delta",
            "resource_delta",
            "internal_resource_delta",
            "energy_cost",
            "fact_clip",
        }
    )
    assert all("fact" not in name and "objective" not in name for name in SUBJECT_VM_INPUT_PORTS)

    values = build_objective_input_ports(
        energy=np.asarray([1.0], dtype=np.float32),
        max_energy=2.0,
        integrity=np.asarray([0.75], dtype=np.float32),
        fertility=np.asarray([1.0], dtype=np.float32),
        local_resources=np.zeros((1, 4), dtype=np.float32),
        resource_capacity=np.ones(4, dtype=np.float32),
        signals=np.zeros((1, 3), dtype=np.float32),
        uncertainty=np.zeros((1, 3), dtype=np.float32),
        retained_policy_state=np.zeros((1, 4), dtype=np.float32),
    )
    assert values.shape == (1, len(SUBJECT_VM_INPUT_PORTS)) == (1, 16)
    assert values[0, 0] == 1.0
    assert values[0, 1] == 0.5


def test_prediction_projection_ignores_feedback_fact_sidecar_and_uses_graph_port() -> None:
    first = prediction_runtime(prediction_value=0.75, error_ingress=False)
    second = prediction_runtime(prediction_value=0.75, error_ingress=False)
    assert first.storage is not None and second.storage is not None
    first.storage.feedback_fact[0] = np.arange(SUBJECT_VM_MODULATION_FACT_WIDTH, dtype=np.float32)
    second.storage.feedback_fact[0] = -np.arange(
        SUBJECT_VM_MODULATION_FACT_WIDTH, dtype=np.float32
    )

    first_projection = project_predictions(
        first.storage,
        rows=np.asarray([0], dtype=np.int32),
        tick=0,
        sampled_actions=np.asarray([3], dtype=np.int16),
    )
    second_projection = project_predictions(
        second.storage,
        rows=np.asarray([0], dtype=np.int32),
        tick=0,
        sampled_actions=np.asarray([3], dtype=np.int16),
    )

    np.testing.assert_array_equal(first_projection.values, second_projection.values)
    assert first_projection.values[0, len(OBJECTIVE_EVENT_DELTA_NAMES)] == 0.75
