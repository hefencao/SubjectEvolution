"""Read-only graph-owned interpretation of neutral candidate consequences.

PRED-CI0 deliberately reuses the existing Objective-Fact feedback routing and
``graph-owned`` modulation readout on isolated storage clones.  Candidate facts
are never committed as live feedback, no live Subject VM state is mutated, and
this module does not rank candidates or route an Action.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .activation import execute_activation
from .config import (
    SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
    SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA,
    SUBJECT_VM_MODULATION_FACT_WIDTH,
    subject_vm_feedback_event_width,
)
from .prediction import SubjectVMPredictionCandidateProjectionBatch
from .storage import SubjectVMStorage


@dataclass(frozen=True)
class SubjectVMCandidateInterpretationBatch:
    """Per-candidate graph-owned interpretation without comparison or control."""

    tick: int
    rows: np.ndarray
    action_ids: np.ndarray
    feasible: np.ndarray
    feedback_routed: np.ndarray
    values: np.ndarray


def interpret_candidate_consequences(
    storage: SubjectVMStorage,
    *,
    rows: np.ndarray,
    input_values: np.ndarray,
    tick: int,
    candidates: SubjectVMPredictionCandidateProjectionBatch,
) -> SubjectVMCandidateInterpretationBatch:
    """Interpret candidate Objective-Facts on independent graph snapshots.

    The only candidate-specific ingress is the neutral Objective-Fact vector.
    Action one-hot feedback coordinates remain exact-zero.  Every Action slice
    is evaluated from a fresh clone of the same live storage snapshot, so
    evaluation order cannot create cross-candidate state or plasticity effects.
    Sandbox writes produced by the ordinary activation/plasticity executor are
    intentionally discarded with the clone.
    """

    cfg = storage.cfg
    if not cfg.prediction.enabled or not cfg.prediction.candidate_projection_enabled:
        raise RuntimeError("subject_vm candidate interpretation requires prediction candidate projection")
    if not cfg.feedback_ingress.enabled:
        raise RuntimeError("subject_vm candidate interpretation requires feedback ingress")
    if not cfg.feedback_plasticity.enabled:
        raise RuntimeError("subject_vm candidate interpretation requires feedback plasticity")
    if (
        cfg.feedback_plasticity.modulation_readout_schema
        != SUBJECT_VM_FEEDBACK_PLASTICITY_MODULATION_GRAPH_OWNED_SCHEMA
    ):
        raise RuntimeError("subject_vm candidate interpretation requires graph-owned modulation readout")

    normalized = storage._rows(rows)
    inputs = np.asarray(input_values, dtype=np.float32)
    if inputs.ndim != 2 or inputs.shape[0] != normalized.size:
        raise ValueError("subject_vm candidate interpretation inputs must align with rows")
    if np.any(~np.isfinite(inputs)):
        raise ValueError("subject_vm candidate interpretation inputs must be finite")
    if int(candidates.tick) != int(tick):
        raise ValueError("subject_vm candidate interpretation tick must match candidate projection")
    if not np.array_equal(np.asarray(candidates.rows, dtype=np.int32), normalized):
        raise ValueError("subject_vm candidate interpretation rows must match candidate projection")

    action_ids = np.asarray(candidates.action_ids, dtype=np.int16)
    if action_ids.shape != (SUBJECT_VM_FEEDBACK_ACTION_WIDTH,) or not np.array_equal(
        action_ids, np.arange(SUBJECT_VM_FEEDBACK_ACTION_WIDTH, dtype=np.int16)
    ):
        raise ValueError("subject_vm candidate interpretation requires canonical Action axis")
    feasible = np.asarray(candidates.feasible, dtype=bool)
    candidate_values = np.asarray(candidates.values, dtype=np.float32)
    expected_values_shape = (
        normalized.size,
        SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
        SUBJECT_VM_MODULATION_FACT_WIDTH,
    )
    if feasible.shape != (normalized.size, SUBJECT_VM_FEEDBACK_ACTION_WIDTH):
        raise ValueError("subject_vm candidate interpretation feasibility shape mismatch")
    if candidate_values.shape != expected_values_shape:
        raise ValueError("subject_vm candidate interpretation value shape mismatch")
    if np.any(~np.isfinite(candidate_values)):
        raise ValueError("subject_vm candidate interpretation candidate values must be finite")
    if np.any(candidate_values[~feasible] != 0.0):
        raise ValueError("subject_vm infeasible candidate consequences must be exact-zero")

    interpreted = np.zeros((normalized.size, SUBJECT_VM_FEEDBACK_ACTION_WIDTH), dtype=np.float32)
    routed = np.zeros((normalized.size, SUBJECT_VM_FEEDBACK_ACTION_WIDTH), dtype=bool)
    feedback_width = subject_vm_feedback_event_width(cfg.feedback_ingress)
    fact_start = SUBJECT_VM_FEEDBACK_ACTION_WIDTH
    fact_stop = fact_start + SUBJECT_VM_MODULATION_FACT_WIDTH

    for action in range(SUBJECT_VM_FEEDBACK_ACTION_WIDTH):
        selected = np.flatnonzero(feasible[:, action])
        if selected.size == 0:
            continue
        sandbox = storage.clone()
        selected_rows = normalized[selected]
        feedback = np.zeros((selected.size, feedback_width), dtype=np.float32)
        # Deliberately leave Action one-hot coordinates at zero: interpretation
        # follows candidate facts and ordinary graph/context, not the Action label.
        feedback[:, fact_start:fact_stop] = candidate_values[selected, action, :]
        result = execute_activation(
            sandbox,
            rows=selected_rows,
            input_values=inputs[selected],
            tick=int(tick),
            output_width=SUBJECT_VM_FEEDBACK_ACTION_WIDTH,
            feedback_values=feedback,
            # Synthetic identity exists only to satisfy the ordinary activation
            # feedback contract inside the discarded sandbox; it is constant
            # across Actions and is never routed into the graph.
            feedback_event_ids=np.ones(selected.size, dtype=np.uint64),
            feedback_event_ticks=np.full(selected.size, int(tick) - 1, dtype=np.int64),
        )
        if result.feedback_plasticity is None:
            raise RuntimeError("subject_vm candidate interpretation produced no graph-owned modulation")
        interpreted[selected, action] = np.asarray(
            result.feedback_plasticity.modulation, dtype=np.float32
        )
        routed[selected, action] = np.asarray(
            result.feedback_plasticity.feedback_routed, dtype=bool
        )

    return SubjectVMCandidateInterpretationBatch(
        tick=int(tick),
        rows=normalized.copy(),
        action_ids=action_ids.copy(),
        feasible=feasible.copy(),
        feedback_routed=routed,
        values=interpreted,
    )
