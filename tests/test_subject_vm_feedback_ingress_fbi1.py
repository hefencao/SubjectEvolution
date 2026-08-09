from __future__ import annotations

from dataclasses import asdict, replace

import numpy as np
import pytest

from se.cfg import load_config
from se.config_identity import strip_inactive_extensions
from se.runtime.sim import Simulation
from se.subject_vm import (
    OBJECTIVE_EVENT_DELTA_NAMES,
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_EVENT_WIDTH,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE2_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMObjectiveEventBatch,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
    SubjectVMStorage,
    read_latest_objective_feedback,
)
from se.subject_vm.storage import STORAGE_SCHEMA_V7


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(
            name=name,
            node_capacity=2,
            edge_capacity=2,
            update_period=1,
        )
        for name in SUBJECT_VM_REGION_NAMES
    )


def _feedback_config(*, max_paths: int = 2) -> SubjectVMConfig:
    return SubjectVMConfig(
        enabled=True,
        schema=SUBJECT_VM_STAGE2_SCHEMA,
        node_state_width=3,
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
            max_ingress_paths=max_paths,
        ),
    )


def _runtime(capacity: int = 1) -> SubjectVMRuntime:
    entity_ids = np.arange(11, 11 + capacity, dtype=np.uint64)
    subject_ids = np.arange(101, 101 + capacity, dtype=np.uint64)
    return SubjectVMRuntime.initialize(
        _feedback_config(),
        entity_capacity=capacity,
        active_rows=np.arange(capacity, dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )


def _event(
    runtime: SubjectVMRuntime,
    *,
    tick: int,
    event_id: int,
    action_id: int,
    energy_delta: float,
) -> SubjectVMObjectiveEventBatch:
    assert runtime.storage is not None
    objective = np.zeros((1, len(OBJECTIVE_EVENT_DELTA_NAMES)), dtype=np.float32)
    objective[0, 0] = np.float32(energy_delta)
    return SubjectVMObjectiveEventBatch(
        tick=tick,
        rows=np.array([0], dtype=np.int32),
        event_ids=np.array([event_id], dtype=np.uint64),
        entity_ids=runtime.storage.owner_entity_id[[0]].copy(),
        subject_ids=runtime.storage.owner_subject_id[[0]].copy(),
        action_ids=np.array([action_id], dtype=np.int16),
        target_subject_ids=np.array([0], dtype=np.uint64),
        success=np.array([True]),
        failure_reason=np.array([0], dtype=np.uint8),
        sampled_probability=np.array([0.5], dtype=np.float32),
        objective_delta=objective,
        resolution_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_internal_resource_delta=np.zeros((1, 4), dtype=np.float32),
        resolution_energy_cost=np.zeros(1, dtype=np.float32),
    )


def _express_feedback_graph(runtime: SubjectVMRuntime) -> None:
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, :2] = True
    storage.node_operator_id[0, :2] = OP_LINEAR
    storage.node_activation_phase[0, :2] = 0
    # Node 0 reads the actual prior sampled Action=2 one-hot coordinate.
    storage.node_feedback_port[0, 0] = 2
    storage.node_feedback_gate[0, 0] = 1.0
    storage.node_output_port[0, 0] = 0
    storage.node_output_gate[0, 0] = 1.0
    # Node 1 reads Objective-Fact coordinate 0 (energy delta), offset by 8 actions.
    storage.node_feedback_port[0, 1] = SUBJECT_VM_FEEDBACK_ACTION_WIDTH
    storage.node_feedback_gate[0, 1] = 1.0
    storage.node_output_port[0, 1] = 1
    storage.node_output_gate[0, 1] = 1.0
    storage.validate_internal()


def _small_sim_config(subject_vm: SubjectVMConfig):
    cfg = load_config("configs/mvp_small.json")
    return replace(
        cfg,
        run=replace(
            cfg.run,
            ticks=3,
            metrics_period=100,
            checkpoint_period=100,
            full_checkpoint_enabled=False,
        ),
        world=replace(cfg.world, initial_entities=32, max_entities=64),
        subject_vm=subject_vm,
    )


def test_feedback_config_is_role_neutral_and_does_not_require_token_trace() -> None:
    cfg = _feedback_config()
    assert cfg.activation_enabled
    assert not cfg.trace_enabled
    assert cfg.feedback_ingress.enabled
    payload = asdict(cfg)
    assert "reward" not in str(payload).lower()
    assert "value" not in str(payload).lower()
    assert "confidence" not in str(payload).lower()

    disabled = strip_inactive_extensions(asdict(replace(cfg, feedback_ingress=SubjectVMFeedbackIngressConfig())))
    assert "feedback_ingress" not in disabled["subject_vm"] if "subject_vm" in disabled else True


def test_previous_settled_action_and_objective_fact_enter_next_tick_graph() -> None:
    runtime = _runtime()
    _express_feedback_graph(runtime)
    inputs = np.zeros((1, 16), dtype=np.float32)

    first = runtime.activate(
        rows=np.array([0], dtype=np.int32),
        input_values=inputs,
        tick=0,
        output_width=8,
        contribution_trace_rows=np.array([0], dtype=np.int32),
    )
    assert np.count_nonzero(first.action_potentials) == 0
    assert first.usage.feedback_ingress_contributions == 2
    assert first.contribution_trace is not None
    assert first.contribution_trace.records[0]["feedback_event_id"] == 0

    # No ThoughtEvent/token trace exists, yet objective feedback is committed.
    assert runtime.trace_storage is None
    runtime.commit_objective_events(
        _event(runtime, tick=0, event_id=901, action_id=2, energy_delta=0.75)
    )
    assert runtime.storage is not None and runtime.storage.feedback_valid[0]

    second = runtime.activate(
        rows=np.array([0], dtype=np.int32),
        input_values=inputs,
        tick=1,
        output_width=8,
        contribution_trace_rows=np.array([0], dtype=np.int32),
    )
    assert second.action_potentials[0, 0] == pytest.approx(1.0)
    assert second.action_potentials[0, 1] == pytest.approx(0.75)
    assert np.count_nonzero(second.action_potentials) == 2
    assert second.contribution_trace is not None
    record = second.contribution_trace.records[0]
    assert record["feedback_event_id"] == 901
    assert record["feedback_event_tick"] == 0
    nodes = record["node_activations"]
    assert nodes[0]["feedback_port"] == 2
    assert nodes[0]["feedback_value"] == pytest.approx(1.0)
    assert nodes[1]["feedback_port"] == SUBJECT_VM_FEEDBACK_ACTION_WIDTH
    assert nodes[1]["feedback_value"] == pytest.approx(0.75)


def test_feedback_is_strictly_prior_one_step_and_overwrites_without_history_growth() -> None:
    runtime = _runtime()
    assert runtime.storage is not None
    runtime.commit_objective_events(
        _event(runtime, tick=3, event_id=1001, action_id=4, energy_delta=9.0)
    )
    with pytest.raises(ValueError, match="strictly predate"):
        read_latest_objective_feedback(
            runtime.storage,
            rows=np.array([0], dtype=np.int32),
            tick=3,
            fact_clip=4.0,
        )
    first = read_latest_objective_feedback(
        runtime.storage,
        rows=np.array([0], dtype=np.int32),
        tick=4,
        fact_clip=4.0,
    )
    assert first.selected.tolist() == [True]
    assert first.event_ids.tolist() == [1001]
    assert first.action_ids.tolist() == [4]
    assert first.values.shape == (1, SUBJECT_VM_FEEDBACK_EVENT_WIDTH)
    assert first.values[0, 4] == pytest.approx(1.0)
    assert first.values[0, SUBJECT_VM_FEEDBACK_ACTION_WIDTH] == pytest.approx(4.0)

    runtime.commit_objective_events(
        _event(runtime, tick=4, event_id=1002, action_id=1, energy_delta=-0.5)
    )
    second = read_latest_objective_feedback(
        runtime.storage,
        rows=np.array([0], dtype=np.int32),
        tick=5,
        fact_clip=4.0,
    )
    assert second.event_ids.tolist() == [1002]
    assert second.action_ids.tolist() == [1]
    assert second.values[0, 1] == pytest.approx(1.0)
    assert second.values[0, 4] == pytest.approx(0.0)
    assert second.values[0, SUBJECT_VM_FEEDBACK_ACTION_WIDTH] == pytest.approx(-0.5)


def test_feedback_structure_inherits_but_lifetime_carrier_resets_and_compacts() -> None:
    runtime = _runtime(capacity=3)
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, 0] = True
    storage.node_feedback_port[0, 0] = 7
    storage.node_feedback_gate[0, 0] = -0.25
    runtime.commit_objective_events(
        _event(runtime, tick=0, event_id=901, action_id=2, energy_delta=0.25)
    )

    # Row 2 is occupied in the helper; release it before using it as a child.
    runtime.release_deaths(
        np.array([2], dtype=np.int32),
        storage.owner_entity_id.copy(),
        storage.owner_subject_id.copy(),
    )
    entity_ids = storage.owner_entity_id.copy()
    subject_ids = storage.owner_subject_id.copy()
    entity_ids[2] = np.uint64(99)
    subject_ids[2] = np.uint64(199)
    runtime.inherit_births(
        np.array([0], dtype=np.int32),
        np.array([2], dtype=np.int32),
        entity_ids,
        subject_ids,
    )
    assert storage.node_feedback_port[2, 0] == 7
    assert storage.node_feedback_gate[2, 0] == pytest.approx(-0.25)
    assert not storage.feedback_valid[2]
    assert storage.feedback_event_id[2] == 0
    assert storage.feedback_event_tick[2] == -1
    assert storage.feedback_action_id[2] == -1
    assert not np.any(storage.feedback_fact[2])

    runtime.release_deaths(
        np.array([1], dtype=np.int32),
        storage.owner_entity_id.copy(),
        storage.owner_subject_id.copy(),
    )
    runtime.compact_rows(
        np.array([0], dtype=np.int32), np.array([1], dtype=np.int32)
    )
    assert storage.feedback_valid[1]
    assert storage.feedback_event_id[1] == 901
    assert not storage.feedback_valid[0]


def test_storage_v8_roundtrip_preserves_feedback_and_v7_defaults_it_off() -> None:
    runtime = _runtime()
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, 0] = True
    storage.node_feedback_port[0, 0] = 3
    storage.node_feedback_gate[0, 0] = 0.5
    runtime.commit_objective_events(
        _event(runtime, tick=2, event_id=777, action_id=3, energy_delta=0.125)
    )
    payload = storage.snapshot_state()
    restored = SubjectVMStorage.from_snapshot(_feedback_config(), 1, payload)
    assert restored.node_feedback_port[0, 0] == 3
    assert restored.node_feedback_gate[0, 0] == pytest.approx(0.5)
    assert restored.feedback_valid[0]
    assert restored.feedback_event_id[0] == 777
    assert restored.feedback_event_tick[0] == 2
    assert restored.feedback_action_id[0] == 3
    np.testing.assert_array_equal(restored.feedback_fact[0], storage.feedback_fact[0])

    legacy = dict(payload)
    legacy["schema"] = STORAGE_SCHEMA_V7
    legacy["arrays"] = {
        name: payload["arrays"][name]
        for name in storage.stage7_snapshot_array_names()
    }
    migrated = SubjectVMStorage.from_snapshot(_feedback_config(), 1, legacy)
    assert np.all(migrated.node_feedback_port == -1)
    assert not np.any(migrated.node_feedback_gate)
    assert not np.any(migrated.feedback_valid)


def test_simulation_commits_feedback_each_tick_without_thought_event_trace(tmp_path) -> None:
    simulation = Simulation(
        _small_sim_config(_feedback_config()), tmp_path / "feedback", backend="cpu"
    )
    assert simulation.subject_vm.trace_storage is None
    assert simulation.subject_vm.storage is not None
    simulation.step()
    storage = simulation.subject_vm.storage
    alive = np.flatnonzero(simulation.entities.alive)
    assert alive.size > 0
    assert np.any(storage.feedback_valid[alive])
    assert np.all(storage.feedback_event_tick[storage.feedback_valid] == 0)
    simulation.step()
    assert np.max(storage.feedback_event_tick[storage.feedback_valid]) == 1


def test_feedback_carrier_survives_clone_and_full_checkpoint(tmp_path) -> None:
    cfg = _small_sim_config(_feedback_config())
    source = Simulation(cfg, tmp_path / "source", backend="cpu")
    source.step()
    assert source.subject_vm.storage is not None
    before = source.subject_vm.storage
    clone = source.clone(tmp_path / "clone")
    assert clone.subject_vm.storage is not None
    for name in (
        "feedback_valid",
        "feedback_event_id",
        "feedback_event_tick",
        "feedback_action_id",
        "feedback_fact",
    ):
        np.testing.assert_array_equal(
            getattr(clone.subject_vm.storage, name), getattr(before, name)
        )

    checkpoint = tmp_path / "feedback.sechk"
    source.save_full_checkpoint(checkpoint)
    restored = Simulation.from_checkpoint(
        checkpoint, tmp_path / "restored", backend="cpu"
    )
    assert restored.subject_vm.storage is not None
    for name in (
        "feedback_valid",
        "feedback_event_id",
        "feedback_event_tick",
        "feedback_action_id",
        "feedback_fact",
    ):
        np.testing.assert_array_equal(
            getattr(restored.subject_vm.storage, name), getattr(before, name)
        )


def test_fbi1_decision_identity_and_authorization() -> None:
    import hashlib
    import json
    from pathlib import Path

    path = Path("protocols/decisions/subject_vm_feedback_ingress_fbi1_v1.json")
    payload = json.loads(path.read_text(encoding="utf-8"))
    recorded = payload.pop("decision_sha256")
    raw = json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    assert recorded == hashlib.sha256(raw).hexdigest()
    assert payload["authorization"]["subject_vm_feedback_ingress_substrate"] is True
    assert payload["authorization"]["feedback_path_birth_mutation"] is False
    assert payload["authorization"]["feedback_path_physical_cost"] is False
    assert payload["authorization"]["long_horizon_feedback_evolution"] is False
    assert payload["authorization"]["reinforcement_learning"] is False


def test_feedback_path_count_and_disabled_port_contract_are_bounded() -> None:
    entity_ids = np.array([11], dtype=np.uint64)
    subject_ids = np.array([101], dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        _feedback_config(max_paths=1),
        entity_capacity=1,
        active_rows=np.array([0], dtype=np.int32),
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, :2] = True
    storage.node_feedback_port[0, :2] = (0, 1)
    storage.node_feedback_gate[0, :2] = 1.0
    with pytest.raises(ValueError, match="path count"):
        storage.validate_internal()
    storage.node_feedback_port[0, 1] = -1
    storage.node_feedback_gate[0, 1] = 0.25
    with pytest.raises(ValueError, match="requires zero gate"):
        storage.validate_internal()
