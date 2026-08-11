from __future__ import annotations

from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import pytest

from se.cfg import load_config, validate_config
from se.knowledge.types import KnowledgeObservationPlan
from se.subject_vm import (
    OP_LINEAR,
    SUBJECT_VM_ACTIVATION_SCHEMA,
    SUBJECT_VM_FEEDBACK_EVENT_WIDTH,
    SUBJECT_VM_FEEDBACK_INGRESS_SCHEMA,
    SUBJECT_VM_INPUT_PORT_SCHEMA,
    SUBJECT_VM_KNOWLEDGE_RESPONSE_CARRIER_WIDTH,
    SUBJECT_VM_KNOWLEDGE_RESPONSE_CONTEXT_BITS,
    SUBJECT_VM_KNOWLEDGE_RESPONSE_INGRESS_SCHEMA,
    SUBJECT_VM_OUTPUT_PORT_SCHEMA,
    SUBJECT_VM_REGION_NAMES,
    SUBJECT_VM_STAGE2_SCHEMA,
    SubjectVMActivationConfig,
    SubjectVMConfig,
    SubjectVMFeedbackIngressConfig,
    SubjectVMRegionConfig,
    SubjectVMRuntime,
)
from se.subject_vm.config import subject_vm_feedback_event_width, strip_disabled_subject_vm_section


def _regions() -> tuple[SubjectVMRegionConfig, ...]:
    return tuple(
        SubjectVMRegionConfig(name=name, node_capacity=4, edge_capacity=4, update_period=1)
        for name in SUBJECT_VM_REGION_NAMES
    )


def _cfg(*, slots: int = 2) -> SubjectVMConfig:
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
            max_ingress_paths=8,
            knowledge_response_schema=SUBJECT_VM_KNOWLEDGE_RESPONSE_INGRESS_SCHEMA,
            knowledge_response_slots=slots,
            knowledge_outcome_clip=4.0,
        ),
    )


def _observation(*, count: int = 2) -> KnowledgeObservationPlan:
    contexts = np.array([3, 5, 7][:count], dtype=np.uint64)
    actions = np.array([0, 5, 3][:count], dtype=np.int16)
    outcomes = np.array(
        [[0.25, -0.5, 0.75, 0.0, 1.25], [-1.0, 0.5, -0.25, 0.75, 0.0], [0.1, 0.2, 0.3, 0.4, 0.5]][:count],
        dtype=np.float32,
    )
    return KnowledgeObservationPlan(
        tick=4,
        holder_subject_ids=np.array([101], dtype=np.uint64),
        holder_starts=np.array([0], dtype=np.int32),
        holder_counts=np.array([count], dtype=np.int32),
        copy_ids=np.arange(1, count + 1, dtype=np.uint64),
        content_ids=np.arange(11, 11 + count, dtype=np.uint64),
        context_keys=contexts,
        action_ids=actions,
        outcome_vectors=outcomes,
        confidences=np.full(count, 0.5, dtype=np.float32),
        sample_counts=np.arange(count, dtype=np.uint32),
        acquisition_kinds=np.zeros(count, dtype=np.uint8),
        encoded_bytes=np.full(count, 64, dtype=np.uint32),
    )


def _runtime(slots: int = 2) -> SubjectVMRuntime:
    return SubjectVMRuntime.initialize(
        _cfg(slots=slots),
        entity_capacity=1,
        active_rows=np.array([0], dtype=np.int32),
        entity_ids=np.array([11], dtype=np.uint64),
        subject_ids=np.array([101], dtype=np.uint64),
    )


def test_all_held_response_copies_are_exposed_without_policy_selector() -> None:
    runtime = _runtime()
    storage = runtime.storage
    assert storage is not None
    base = SUBJECT_VM_FEEDBACK_EVENT_WIDTH
    # Read a context bit, an Action coordinate and one objective outcome from
    # each of the two stable copy slots.  There is no current-context match or
    # K3 residual in this path.
    ports = [
        base + 0,
        base + SUBJECT_VM_KNOWLEDGE_RESPONSE_CONTEXT_BITS + 0,
        base + SUBJECT_VM_KNOWLEDGE_RESPONSE_CARRIER_WIDTH + SUBJECT_VM_KNOWLEDGE_RESPONSE_CONTEXT_BITS + 5,
        base + SUBJECT_VM_KNOWLEDGE_RESPONSE_CARRIER_WIDTH + SUBJECT_VM_KNOWLEDGE_RESPONSE_CONTEXT_BITS + 8,
    ]
    storage.node_expressed[0, :4] = True
    storage.node_operator_id[0, :4] = OP_LINEAR
    storage.node_activation_phase[0, :4] = 0
    for node, port in enumerate(ports):
        storage.node_feedback_port[0, node] = port
        storage.node_feedback_gate[0, node] = 1.0
        storage.node_output_port[0, node] = node
        storage.node_output_gate[0, node] = 1.0
    storage.validate_internal()

    result = runtime.activate(
        rows=np.array([0], dtype=np.int32),
        input_values=np.zeros((1, 16), dtype=np.float32),
        tick=5,
        output_width=8,
        knowledge_response_observation=_observation(),
    )
    # context=3 has bit0 set; copy0 action0 is present; copy1 action5 is
    # present; copy1 first outcome coordinate is -1.0.
    assert result.action_potentials[0, :4].tolist() == pytest.approx([1.0, 1.0, 1.0, -1.0])


def test_response_ingress_fails_closed_instead_of_topk_when_slots_are_insufficient() -> None:
    runtime = _runtime(slots=2)
    with pytest.raises(ValueError, match="exceeds configured all-copy slots"):
        runtime.activate(
            rows=np.array([0], dtype=np.int32),
            input_values=np.zeros((1, 16), dtype=np.float32),
            tick=5,
            output_width=8,
            knowledge_response_observation=_observation(count=3),
        )


def test_response_ingress_width_and_disabled_identity_are_explicit() -> None:
    cfg = _cfg(slots=2)
    assert subject_vm_feedback_event_width(cfg.feedback_ingress) == (
        SUBJECT_VM_FEEDBACK_EVENT_WIDTH + 2 * SUBJECT_VM_KNOWLEDGE_RESPONSE_CARRIER_WIDTH
    )
    disabled = SubjectVMConfig()
    stripped = strip_disabled_subject_vm_section({"subject_vm": asdict(disabled)})
    assert stripped == {}


def test_simulation_config_requires_all_copy_capacity_and_forbids_legacy_k3_authority() -> None:
    root = Path(__file__).resolve().parents[1]
    base = load_config(root / "configs" / "mvp_small.json")
    knowledge = replace(
        base.knowledge,
        enabled=True,
        schema="dynamic-knowledge-k2-v1",
        learning_enabled=True,
        holder_capacity_bytes=128,
        encoded_bytes_per_copy=64,
        policy_influence_enabled=False,
        sparse_selection_enabled=False,
    )
    cfg = replace(base, knowledge=knowledge, subject_vm=_cfg(slots=2))
    validate_config(cfg)
    with pytest.raises(ValueError, match="must expose all physically possible holder copies"):
        validate_config(replace(cfg, subject_vm=_cfg(slots=1)))
    k3 = replace(knowledge, schema="dynamic-knowledge-k3-v1", policy_influence_enabled=True)
    with pytest.raises(ValueError, match="sole optional action-routing owner|forbids legacy knowledge policy influence"):
        validate_config(replace(cfg, knowledge=k3))
