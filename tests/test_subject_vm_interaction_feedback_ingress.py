from __future__ import annotations

from dataclasses import asdict, replace

import numpy as np
import pytest

from se.subject_vm import (
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_FEEDBACK_EVENT_WIDTH,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_INTERACTION_EVENT_ROUTING_PERMUTATION_INVARIANT_SUM_SCHEMA,
    SUBJECT_VM_INTERACTION_EVENT_ROUTING_POSITIONAL_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE2_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
)
from se.subject_vm.config import (
    SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SCHEMA,
    SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SIGNED_CARRIER_SCHEMA,
    SubjectVMInteractionEventReceptionConfig,
    subject_vm_feedback_event_width,
    strip_disabled_subject_vm_section,
    validate_subject_vm_config,
)
from se.subject_vm.interaction_event_reception import SubjectVMInteractionReceptionBatch


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=2, edge_capacity=2, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _cfg(*, slots: int = 2, capacity: int = 2) -> SubjectVMConfig:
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
            max_ingress_paths=4,
            interaction_event_slots=slots,
        ),
        interaction_event_reception=SubjectVMInteractionEventReceptionConfig(
            schema=SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SCHEMA,
            enabled=True,
            capacity_per_subject=capacity,
            retention_ticks=2,
            carrier_schema=SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SIGNED_CARRIER_SCHEMA,
        ),
    )


def _runtime() -> SubjectVMRuntime:
    return SubjectVMRuntime.initialize(
        _cfg(),
        entity_capacity=1,
        active_rows=np.array([0], dtype=np.int32),
        entity_ids=np.array([11], dtype=np.uint64),
        subject_ids=np.array([101], dtype=np.uint64),
    )


def _batch() -> SubjectVMInteractionReceptionBatch:
    # Deliberately unordered input. The ordinary reception owner sorts by
    # (interaction_tick, event_id), and feedback ingress exposes every delivered
    # carrier in exactly that owner order without event/relation identity.
    return SubjectVMInteractionReceptionBatch(
        tick=5,
        event_ids=np.array([202, 101], dtype=np.uint64),
        relation_ids=np.array([9002, 9001], dtype=np.uint64),
        receiver_entity_ids=np.array([11, 11], dtype=np.uint64),
        receiver_subject_ids=np.array([101, 101], dtype=np.uint64),
        interaction_ticks=np.array([5, 5], dtype=np.int64),
        carrier_values=np.array([[1.0, 0.25], [1.0, -0.5]], dtype=np.float32),
    )


def _express_interaction_feedback_readout(runtime: SubjectVMRuntime) -> None:
    storage = runtime.storage
    assert storage is not None
    storage.node_expressed[0, :4] = True
    storage.node_operator_id[0, :4] = OP_LINEAR
    storage.node_activation_phase[0, :4] = 0
    for node in range(4):
        storage.node_feedback_port[0, node] = SUBJECT_VM_FEEDBACK_EVENT_WIDTH + node
        storage.node_feedback_gate[0, node] = 1.0
        storage.node_output_port[0, node] = node
        storage.node_output_gate[0, node] = 1.0
    storage.validate_internal()


def test_delivered_interaction_carriers_enter_graph_without_objective_event_or_selector() -> None:
    runtime = _runtime()
    _express_interaction_feedback_readout(runtime)

    runtime.enqueue_interaction_events(_batch(), settle_tick=5)
    received = runtime.advance_interaction_event_reception(
        tick=6,
        alive=np.array([True]),
        entity_ids=np.array([11], dtype=np.uint64),
        subject_ids=np.array([101], dtype=np.uint64),
    )
    assert received is not None
    assert received.event_ids.tolist() == [101, 202]

    result = runtime.activate(
        rows=np.array([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=6,
        output_width=8,
        contribution_trace_rows=np.array([0], dtype=np.int32),
    )
    assert result.action_potentials[0, :4].tolist() == pytest.approx(
        [1.0, -0.5, 1.0, 0.25]
    )
    assert runtime.storage is not None
    assert not bool(runtime.storage.feedback_valid[0])
    assert result.contribution_trace is not None
    record = result.contribution_trace.records[0]
    # The graph sees carrier coordinates, not A7/objective attribution identity.
    assert record["feedback_event_id"] == 0
    assert [node["feedback_port"] for node in record["node_activations"][:4]] == [
        SUBJECT_VM_FEEDBACK_EVENT_WIDTH + offset for offset in range(4)
    ]


def test_interaction_feedback_slots_are_all_or_none_capacity_not_hidden_top_k() -> None:
    validate_subject_vm_config(_cfg(slots=2, capacity=2))
    with pytest.raises(ValueError, match="must equal reception capacity"):
        validate_subject_vm_config(_cfg(slots=1, capacity=2))
    with pytest.raises(ValueError, match="require enabled feedback ingress and interaction reception"):
        validate_subject_vm_config(
            replace(_cfg(), interaction_event_reception=SubjectVMInteractionEventReceptionConfig())
        )


def test_dynamic_feedback_width_accepts_all_carrier_ports_and_preserves_zero_slot_identity() -> None:
    cfg = _cfg(slots=2, capacity=2)
    assert subject_vm_feedback_event_width(cfg.feedback_ingress) == SUBJECT_VM_FEEDBACK_EVENT_WIDTH + 4
    runtime = _runtime()
    assert runtime.storage is not None
    runtime.storage.node_expressed[0, 0] = True
    runtime.storage.node_feedback_port[0, 0] = SUBJECT_VM_FEEDBACK_EVENT_WIDTH + 3
    runtime.storage.node_feedback_gate[0, 0] = 0.5
    runtime.storage.validate_internal()

    legacy = replace(
        cfg,
        feedback_ingress=replace(cfg.feedback_ingress, interaction_event_slots=0),
        interaction_event_reception=SubjectVMInteractionEventReceptionConfig(),
    )
    stripped = strip_disabled_subject_vm_section({"subject_vm": asdict(legacy)})
    feedback = stripped["subject_vm"]["feedback_ingress"]
    assert "interaction_event_slots" not in feedback


def test_interaction_carrier_paths_use_existing_content_independent_feedback_cost() -> None:
    runtime = _runtime()
    assert runtime.storage is not None
    runtime.storage.node_expressed[0, :2] = True
    runtime.storage.node_feedback_port[0, 0] = SUBJECT_VM_FEEDBACK_EVENT_WIDTH
    runtime.storage.node_feedback_port[0, 1] = SUBJECT_VM_FEEDBACK_EVENT_WIDTH + 1
    runtime.storage.node_feedback_gate[0, :2] = 1.0
    # Existing FB-I2 accounting is path-count based and does not inspect carrier sign/content.
    from se.subject_vm.feedback_ingress import build_feedback_physical_cost_batch

    cost = build_feedback_physical_cost_batch(
        runtime.storage, rows=np.array([0], dtype=np.int32), tick=6
    )
    assert cost.active_path_count.tolist() == [2]


def test_interaction_routing_config_preserves_legacy_default_and_serializes_opt_in_mode() -> None:
    positional = _cfg(slots=2, capacity=2)
    assert (
        positional.feedback_ingress.interaction_event_routing_schema
        == SUBJECT_VM_INTERACTION_EVENT_ROUTING_POSITIONAL_SCHEMA
    )
    stripped_positional = strip_disabled_subject_vm_section(
        {"subject_vm": asdict(positional)}
    )
    assert (
        "interaction_event_routing_schema"
        not in stripped_positional["subject_vm"]["feedback_ingress"]
    )

    invariant = replace(
        positional,
        feedback_ingress=replace(
            positional.feedback_ingress,
            interaction_event_routing_schema=(
                SUBJECT_VM_INTERACTION_EVENT_ROUTING_PERMUTATION_INVARIANT_SUM_SCHEMA
            ),
        ),
    )
    validate_subject_vm_config(invariant)
    stripped_invariant = strip_disabled_subject_vm_section(
        {"subject_vm": asdict(invariant)}
    )
    assert (
        stripped_invariant["subject_vm"]["feedback_ingress"][
            "interaction_event_routing_schema"
        ]
        == SUBJECT_VM_INTERACTION_EVENT_ROUTING_PERMUTATION_INVARIANT_SUM_SCHEMA
    )

    with pytest.raises(ValueError, match="interaction_event_routing_schema is unsupported"):
        validate_subject_vm_config(
            replace(
                positional,
                feedback_ingress=replace(
                    positional.feedback_ingress,
                    interaction_event_routing_schema="designer-route-v1",
                ),
            )
        )


def test_permutation_invariant_interaction_routing_reads_all_events_without_selecting_one() -> None:
    cfg = _cfg(slots=2, capacity=2)
    cfg = replace(
        cfg,
        feedback_ingress=replace(
            cfg.feedback_ingress,
            interaction_event_routing_schema=SUBJECT_VM_INTERACTION_EVENT_ROUTING_PERMUTATION_INVARIANT_SUM_SCHEMA,
        ),
    )
    validate_subject_vm_config(cfg)
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=1,
        active_rows=np.array([0], dtype=np.int32),
        entity_ids=np.array([11], dtype=np.uint64),
        subject_ids=np.array([101], dtype=np.uint64),
    )
    assert runtime.storage is not None
    storage = runtime.storage
    storage.node_expressed[0, :2] = True
    storage.node_operator_id[0, :2] = OP_LINEAR
    storage.node_activation_phase[0, :2] = 0
    # Deliberately route through the second positional slot.  In invariant mode
    # the slot index is neutral: each port names only presence or signed delta.
    storage.node_feedback_port[0, 0] = SUBJECT_VM_FEEDBACK_EVENT_WIDTH + 2
    storage.node_feedback_port[0, 1] = SUBJECT_VM_FEEDBACK_EVENT_WIDTH + 3
    storage.node_feedback_gate[0, :2] = 1.0
    storage.node_output_port[0, 0] = 0
    storage.node_output_port[0, 1] = 1
    storage.node_output_gate[0, :2] = 1.0
    storage.validate_internal()

    runtime.enqueue_interaction_events(_batch(), settle_tick=5)
    runtime.advance_interaction_event_reception(
        tick=6,
        alive=np.array([True]),
        entity_ids=np.array([11], dtype=np.uint64),
        subject_ids=np.array([101], dtype=np.uint64),
    )
    result = runtime.activate(
        rows=np.array([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=6,
        output_width=8,
    )
    # Both delivered events contribute; there is no top-k/latest/winner.
    assert result.action_potentials[0, :2].tolist() == pytest.approx([2.0, -0.25])

def test_permutation_invariant_interaction_routing_hits_even_when_only_other_slot_is_occupied() -> None:
    cfg = _cfg(slots=2, capacity=2)
    cfg = replace(
        cfg,
        feedback_ingress=replace(
            cfg.feedback_ingress,
            interaction_event_routing_schema=SUBJECT_VM_INTERACTION_EVENT_ROUTING_PERMUTATION_INVARIANT_SUM_SCHEMA,
        ),
    )
    runtime = SubjectVMRuntime.initialize(
        cfg,
        entity_capacity=1,
        active_rows=np.array([0], dtype=np.int32),
        entity_ids=np.array([11], dtype=np.uint64),
        subject_ids=np.array([101], dtype=np.uint64),
    )
    assert runtime.storage is not None
    storage = runtime.storage
    storage.node_expressed[0, 0] = True
    storage.node_operator_id[0, 0] = OP_LINEAR
    storage.node_activation_phase[0, 0] = 0
    storage.node_feedback_port[0, 0] = SUBJECT_VM_FEEDBACK_EVENT_WIDTH + 2
    storage.node_feedback_gate[0, 0] = 1.0
    storage.node_output_port[0, 0] = 0
    storage.node_output_gate[0, 0] = 1.0
    storage.validate_internal()
    one = SubjectVMInteractionReceptionBatch(
        tick=5,
        event_ids=np.array([101], dtype=np.uint64),
        relation_ids=np.array([9001], dtype=np.uint64),
        receiver_entity_ids=np.array([11], dtype=np.uint64),
        receiver_subject_ids=np.array([101], dtype=np.uint64),
        interaction_ticks=np.array([5], dtype=np.int64),
        carrier_values=np.array([[1.0, -0.5]], dtype=np.float32),
    )
    runtime.enqueue_interaction_events(one, settle_tick=5)
    runtime.advance_interaction_event_reception(
        tick=6,
        alive=np.array([True]),
        entity_ids=np.array([11], dtype=np.uint64),
        subject_ids=np.array([101], dtype=np.uint64),
    )
    result = runtime.activate(
        rows=np.array([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=6,
        output_width=8,
    )
    assert result.action_potentials[0, 0] == pytest.approx(1.0)

def test_pending_interaction_feedback_and_dynamic_ports_survive_runtime_snapshot_restore() -> None:
    runtime = _runtime()
    _express_interaction_feedback_readout(runtime)
    runtime.enqueue_interaction_events(_batch(), settle_tick=5)
    payload = runtime.snapshot_state()
    assert payload is not None
    restored = SubjectVMRuntime.restore(
        _cfg(),
        entity_capacity=1,
        payload=payload,
        alive=np.array([True]),
        entity_ids=np.array([11], dtype=np.uint64),
        subject_ids=np.array([101], dtype=np.uint64),
    )
    received = restored.advance_interaction_event_reception(
        tick=6,
        alive=np.array([True]),
        entity_ids=np.array([11], dtype=np.uint64),
        subject_ids=np.array([101], dtype=np.uint64),
    )
    assert received is not None and received.event_ids.tolist() == [101, 202]
    result = restored.activate(
        rows=np.array([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=6,
        output_width=8,
    )
    assert result.action_potentials[0, :4].tolist() == pytest.approx(
        [1.0, -0.5, 1.0, 0.25]
    )
