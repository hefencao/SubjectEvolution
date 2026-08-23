from __future__ import annotations

from dataclasses import asdict, replace

import numpy as np

import se.runtime.subject_vm_activation as activation_adapter
from se.subject_vm import (
    SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_RESULT_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH,
    SUBJECT_VM_CANDIDATE_RESULT_FEATURE_WIDTH,
    SUBJECT_VM_ENTITY_REFERENCE_FEATURE_WIDTH,
    SUBJECT_VM_BASE_INPUT_PORT_WIDTH,
    build_objective_input_ports,
    subject_vm_input_port_names,
    subject_vm_input_port_width,
    load_subject_vm_config,
    SubjectVMEntityRelationWorkingSetOwner,
    validate_subject_vm_config,
)
from tests.test_subject_vm_candidate_result_persistence import (
    _integration_config,
    _integration_fixture,
    _run_integration_tick,
)


def _composite_config():
    base = _integration_config(candidate_results=True)
    activation = replace(
        base.activation,
        input_port_schema=SUBJECT_VM_ENTITY_RELATION_OBJECTIVE_ITEM_CANDIDATE_RESULT_INPUT_PORT_SCHEMA,
        objective_item_capacity=4,
        objective_item_reference_token_ports=(6, 7, 19, 21),
    )
    cfg = replace(base, activation=activation)
    validate_subject_vm_config(cfg)
    return cfg


def test_composite_schema_width_and_feature_order_are_mechanical() -> None:
    cfg = _composite_config()
    activation = cfg.activation
    width = subject_vm_input_port_width(activation)
    expected = (
        SUBJECT_VM_BASE_INPUT_PORT_WIDTH
        + activation.entity_reference_capacity * SUBJECT_VM_ENTITY_REFERENCE_FEATURE_WIDTH
        + activation.relation_reference_capacity * (2 + 2 * activation.entity_reference_capacity)
        + activation.entity_reference_capacity * SUBJECT_VM_CANDIDATE_RESULT_FEATURE_WIDTH
        + activation.objective_item_capacity * SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH
    )
    assert width == expected == 70
    names = subject_vm_input_port_names(activation)
    assert len(names) == width
    assert names[16].startswith("entity-reference-0-")
    candidate_start = 16 + activation.entity_reference_capacity * 6 + (
        2 + 2 * activation.entity_reference_capacity
    )
    assert names[candidate_start] == "entity-reference-0-result-present"
    item_start = candidate_start + activation.entity_reference_capacity * 4
    assert names[item_start] == "objective-item-0-item-present"
    assert len(set(names)) == width


def test_composite_runtime_exposes_candidate_result_and_objective_item_together(
    monkeypatch,
) -> None:
    cfg = _composite_config()
    runtime, simulation, information, rows = _integration_fixture(cfg)
    captured: list[np.ndarray] = []
    base_activate = runtime.activate

    def capture_activation(**kwargs):
        captured.append(np.asarray(kwargs["input_values"], dtype=np.float32).copy())
        return base_activate(**kwargs)

    monkeypatch.setattr(runtime, "activate", capture_activation)
    _run_integration_tick(runtime, simulation, information, rows)
    simulation.tick = 2
    _run_integration_tick(runtime, simulation, information, rows)
    assert captured
    assert all(values.shape == (1, 70) for values in captured)
    view = runtime.entity_relation_working_set_owner.view(rows, tick=2).normalized()
    assert np.any(view.candidate_result_valid[0])
    assert np.any(view.objective_item_valid[0])

    # The two neutral segments are both graph-visible at the next internal
    # activation; identity/Action/target sidecars are not additional floats.
    candidate_start = 16 + cfg.activation.entity_reference_capacity * 6 + (
        2 + 2 * cfg.activation.entity_reference_capacity
    )
    item_start = candidate_start + cfg.activation.entity_reference_capacity * 4
    assert any(np.any(values[0, candidate_start:item_start] != 0.0) for values in captured)
    assert any(np.any(values[0, item_start:] != 0.0) for values in captured)
    assert not any("entity-id" in name or "action" == name for name in subject_vm_input_port_names(cfg.activation))


def test_composite_builder_rejects_missing_owner_view() -> None:
    cfg = _composite_config()
    arrays = dict(
        energy=np.asarray([1.0], dtype=np.float32),
        max_energy=10.0,
        integrity=np.ones(1, dtype=np.float32),
        fertility=np.ones(1, dtype=np.float32),
        local_resources=np.zeros((1, 4), dtype=np.float32),
        resource_capacity=np.ones(4, dtype=np.float32),
        signals=np.zeros((1, 3), dtype=np.float32),
        uncertainty=np.zeros((1, 3), dtype=np.float32),
        retained_policy_state=np.zeros((1, 4), dtype=np.float32),
        activation_config=cfg.activation,
    )
    try:
        build_objective_input_ports(**arrays)
    except ValueError as exc:
        assert "working-set view" in str(exc)
    else:
        raise AssertionError("composite input must require the existing working-set owner view")


def test_composite_config_and_owner_snapshot_clone_round_trip() -> None:
    cfg = _composite_config()
    assert load_subject_vm_config(asdict(cfg)) == cfg
    runtime, simulation, information, rows = _integration_fixture(cfg)
    _run_integration_tick(runtime, simulation, information, rows)
    simulation.tick = 2
    _run_integration_tick(runtime, simulation, information, rows)
    owner = runtime.entity_relation_working_set_owner
    assert owner is not None
    snapshot = owner.snapshot_state()
    restored = SubjectVMEntityRelationWorkingSetOwner.from_snapshot(snapshot)
    cloned = owner.clone()
    expected = owner.view(rows, tick=2).normalized()
    np.testing.assert_array_equal(
        restored.view(rows, tick=2).normalized().candidate_result_valid,
        expected.candidate_result_valid,
    )
    np.testing.assert_array_equal(
        cloned.view(rows, tick=2).normalized().objective_item_valid,
        expected.objective_item_valid,
    )
