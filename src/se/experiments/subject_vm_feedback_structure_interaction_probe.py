"""Structure-only Action-conditioned Objective-Fact interaction probe.

This probe is intentionally outside ecology and lifetime learning.  It copies
only Subject-VM structural arrays into a fresh runtime, clears node state and
the one-step feedback carrier, then evaluates every existing Action coordinate
against every Objective-Fact coordinate with symmetric +/- fact probes.

The registered statistic asks whether a Fact response changes with the prior
Action condition.  A purely Fact-only additive path can have a large Fact
response while still having zero Action-conditioned interaction.  The probe is
role-symmetric across all 8 Action coordinates and all 21 Objective-Fact
coordinates and does not use reward, value, world semantics, lineage fitness,
or an experiment-side causal label.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from ..subject_vm import SubjectVMRuntime
from ..subject_vm.config import (
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_EVENT_WIDTH,
    SUBJECT_VM_MODULATION_FACT_WIDTH,
)

PROBE_SCHEMA = "se-subject-vm-feedback-structure-interaction-probe-v1"


@dataclass(frozen=True)
class FeedbackStructureInteractionProbeResult:
    schema: str
    activation_steps: int
    fact_amplitude: float
    action_width: int
    fact_width: int
    output_width: int
    total_fact_response_rms: float
    action_conditioned_interaction_rms: float
    interaction_fraction: float
    maximum_abs_action_conditioned_interaction: float
    response_tensor: np.ndarray
    interaction_tensor: np.ndarray

    def summary(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "activation_steps": self.activation_steps,
            "fact_amplitude": self.fact_amplitude,
            "action_width": self.action_width,
            "fact_width": self.fact_width,
            "output_width": self.output_width,
            "total_fact_response_rms": self.total_fact_response_rms,
            "action_conditioned_interaction_rms": self.action_conditioned_interaction_rms,
            "interaction_fraction": self.interaction_fraction,
            "maximum_abs_action_conditioned_interaction": self.maximum_abs_action_conditioned_interaction,
        }


def _fresh_structure_batch(
    source_runtime: SubjectVMRuntime,
    *,
    source_row: int,
    copies: int,
    cut_action_feedback: bool,
    cut_fact_feedback: bool,
) -> SubjectVMRuntime:
    """Copy only hereditary structure into fresh rows; clear all lifetime state."""
    if source_runtime.storage is None or not source_runtime.cfg.enabled:
        raise ValueError("feedback structure probe requires an enabled Subject VM")
    if not source_runtime.cfg.activation_enabled or not source_runtime.cfg.feedback_ingress.enabled:
        raise ValueError("feedback structure probe requires activation and feedback ingress")
    if source_runtime.cfg.trace_enabled or source_runtime.cfg.thought_event_enabled:
        raise ValueError("feedback structure probe requires a trace-free isolated runtime")
    source_storage = source_runtime.storage
    source = int(source_row)
    if source < 0 or source >= source_runtime.entity_capacity or not bool(source_storage.occupied[source]):
        raise ValueError("feedback structure probe source row is not occupied")
    if copies <= 0:
        raise ValueError("feedback structure probe copy count must be positive")

    rows = np.arange(copies, dtype=np.int32)
    entity_ids = np.arange(1, copies + 1, dtype=np.uint64)
    subject_ids = np.arange(1_000_001, 1_000_001 + copies, dtype=np.uint64)
    runtime = SubjectVMRuntime.initialize(
        source_runtime.cfg,
        entity_capacity=copies,
        active_rows=rows,
        entity_ids=entity_ids,
        subject_ids=subject_ids,
    )
    storage = runtime.storage
    assert storage is not None

    for name in source_storage.structural_array_names():
        value = np.asarray(getattr(source_storage, name)[source])
        getattr(storage, name)[rows] = value

    # Lifetime state and settled feedback never cross the transplant boundary.
    storage.node_state[rows] = np.float32(0.0)
    storage.feedback_valid[rows] = False
    storage.feedback_event_id[rows] = np.uint64(0)
    storage.feedback_event_tick[rows] = np.int64(-1)
    storage.feedback_action_id[rows] = np.int16(-1)
    storage.feedback_fact[rows] = np.float32(0.0)

    if cut_action_feedback or cut_fact_feedback:
        ports = storage.node_feedback_port[rows].copy()
        gates = storage.node_feedback_gate[rows].copy()
        if cut_action_feedback:
            action_mask = (ports >= 0) & (ports < SUBJECT_VM_FEEDBACK_ACTION_WIDTH)
            ports[action_mask] = np.int16(-1)
            gates[action_mask] = np.float32(0.0)
        if cut_fact_feedback:
            fact_mask = ports >= SUBJECT_VM_FEEDBACK_ACTION_WIDTH
            ports[fact_mask] = np.int16(-1)
            gates[fact_mask] = np.float32(0.0)
        storage.node_feedback_port[rows] = ports
        storage.node_feedback_gate[rows] = gates

    storage.validate_internal()
    return runtime


def probe_feedback_structure_interaction(
    source_runtime: SubjectVMRuntime,
    *,
    source_row: int,
    activation_steps: int = 8,
    fact_amplitude: float = 1.0,
    cut_action_feedback: bool = False,
    cut_fact_feedback: bool = False,
) -> FeedbackStructureInteractionProbeResult:
    """Measure Action-conditioned Fact response using structure only.

    Every (Action, Fact, sign) condition gets a fresh row with the same copied
    hereditary structure and zero node state.  The same one-step feedback event
    remains available through ``activation_steps`` recurrent activations.  The
    response tensor is half the difference between +Fact and -Fact Action
    potentials, with shape ``[action, fact, output]``.
    """
    if int(activation_steps) <= 0:
        raise ValueError("feedback structure probe activation_steps must be positive")
    if not np.isfinite(fact_amplitude) or float(fact_amplitude) <= 0.0:
        raise ValueError("feedback structure probe fact_amplitude must be positive and finite")

    action_width = SUBJECT_VM_FEEDBACK_ACTION_WIDTH
    fact_width = SUBJECT_VM_MODULATION_FACT_WIDTH
    output_width = action_width
    copies = action_width * fact_width * 2
    runtime = _fresh_structure_batch(
        source_runtime,
        source_row=int(source_row),
        copies=copies,
        cut_action_feedback=bool(cut_action_feedback),
        cut_fact_feedback=bool(cut_fact_feedback),
    )
    storage = runtime.storage
    assert storage is not None
    rows = np.arange(copies, dtype=np.int32)

    actions = np.zeros(copies, dtype=np.int16)
    facts = np.zeros((copies, fact_width), dtype=np.float32)
    cursor = 0
    for action in range(action_width):
        for fact in range(fact_width):
            for sign in (1.0, -1.0):
                actions[cursor] = np.int16(action)
                facts[cursor, fact] = np.float32(sign * float(fact_amplitude))
                cursor += 1
    if cursor != copies:
        raise AssertionError("feedback structure probe condition construction drifted")

    storage.feedback_valid[rows] = True
    storage.feedback_event_id[rows] = np.arange(1, copies + 1, dtype=np.uint64)
    storage.feedback_event_tick[rows] = np.int64(0)
    storage.feedback_action_id[rows] = actions
    storage.feedback_fact[rows] = facts
    storage.validate_internal()

    potentials = np.zeros((copies, output_width), dtype=np.float32)
    zero_input = np.zeros((copies, 16), dtype=np.float32)
    for tick in range(1, int(activation_steps) + 1):
        result = runtime.activate(
            rows=rows,
            input_values=zero_input,
            tick=tick,
            output_width=output_width,
        )
        potentials = np.asarray(result.action_potentials, dtype=np.float32)

    response = np.zeros((action_width, fact_width, output_width), dtype=np.float64)
    cursor = 0
    for action in range(action_width):
        for fact in range(fact_width):
            plus = potentials[cursor].astype(np.float64)
            minus = potentials[cursor + 1].astype(np.float64)
            response[action, fact] = 0.5 * (plus - minus)
            cursor += 2

    mean_over_actions = np.mean(response, axis=0, keepdims=True)
    interaction = response - mean_over_actions
    total_rms = float(np.sqrt(np.mean(np.square(response), dtype=np.float64)))
    interaction_rms = float(np.sqrt(np.mean(np.square(interaction), dtype=np.float64)))
    fraction = float(interaction_rms / max(total_rms, 1e-12))
    max_abs = float(np.max(np.abs(interaction), initial=0.0))
    return FeedbackStructureInteractionProbeResult(
        schema=PROBE_SCHEMA,
        activation_steps=int(activation_steps),
        fact_amplitude=float(fact_amplitude),
        action_width=action_width,
        fact_width=fact_width,
        output_width=output_width,
        total_fact_response_rms=total_rms,
        action_conditioned_interaction_rms=interaction_rms,
        interaction_fraction=fraction,
        maximum_abs_action_conditioned_interaction=max_abs,
        response_tensor=response,
        interaction_tensor=interaction,
    )


__all__ = [
    "FeedbackStructureInteractionProbeResult",
    "PROBE_SCHEMA",
    "probe_feedback_structure_interaction",
]
