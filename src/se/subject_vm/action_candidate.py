"""Pre-mask action candidates and objective residual evaluation (R3).

The candidate ABI stores only addresses, coordinates and provenance: Action
identity, R2 entity reference slots, bounded Objective-Fact argument
coordinates and cognition-ordinal provenance.  Evaluation is pure arithmetic
over caller-supplied objective supply/demand facts; it never ranks
candidates, never interprets signs as value, and never writes runtime state.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

SUBJECT_VM_ACTION_CANDIDATE_SCHEMA = "se-subject-vm-action-candidate-v1"


@dataclass(frozen=True)
class SubjectVMActionCandidateBatch:
    """Row-aligned parameterized intents awaiting pre-mask evaluation."""

    schema: str
    rows: np.ndarray
    action_ids: np.ndarray
    entity_reference_slots: np.ndarray
    argument_coordinates: np.ndarray
    cognition_ordinals: np.ndarray

    def normalized(self) -> "SubjectVMActionCandidateBatch":
        rows = np.asarray(self.rows, dtype=np.int32)
        action_ids = np.asarray(self.action_ids, dtype=np.int16)
        slots = np.asarray(self.entity_reference_slots, dtype=np.int16)
        args = np.asarray(self.argument_coordinates, dtype=np.int16)
        ordinals = np.asarray(self.cognition_ordinals, dtype=np.int32)
        count = int(rows.size)
        if self.schema != SUBJECT_VM_ACTION_CANDIDATE_SCHEMA:
            raise ValueError("unsupported subject_vm action candidate schema")
        if rows.ndim != 1 or np.unique(rows).size != count:
            raise ValueError("action candidate rows must be unique and one-dimensional")
        if np.any(rows < 0):
            raise ValueError("action candidate rows must be non-negative")
        if action_ids.shape != (count,) or np.any(action_ids < 0):
            raise ValueError("action candidate action ids must align and be non-negative")
        if slots.shape != (count,) or np.any(slots < -1):
            raise ValueError("action candidate entity slots must align and be >= -1")
        if args.ndim != 2 or args.shape[0] != count:
            raise ValueError("action candidate argument coordinates must be (rows, max_args)")
        if np.any(args < -1):
            raise ValueError("empty action candidate arguments require -1 padding")
        if ordinals.shape != (count,):
            raise ValueError("action candidate cognition ordinals must align")
        return SubjectVMActionCandidateBatch(
            schema=self.schema,
            rows=rows.copy(),
            action_ids=action_ids.copy(),
            entity_reference_slots=slots.copy(),
            argument_coordinates=args.copy(),
            cognition_ordinals=ordinals.copy(),
        )


@dataclass(frozen=True)
class SubjectVMCandidateResidualBatch:
    """Objective pre-mask evaluation result; signs are facts, not utility."""

    schema: str
    rows: np.ndarray
    present: np.ndarray
    feasible: np.ndarray
    residuals: np.ndarray
    identity_bound: np.ndarray
    action_ids: np.ndarray
    entity_reference_slots: np.ndarray
    cognition_ordinals: np.ndarray

    def normalized(self) -> "SubjectVMCandidateResidualBatch":
        present = np.asarray(self.present, dtype=bool)
        count = int(present.size)
        feasible = np.asarray(self.feasible, dtype=bool)
        residuals = np.asarray(self.residuals, dtype=np.float32)
        if self.schema != SUBJECT_VM_ACTION_CANDIDATE_SCHEMA:
            raise ValueError("unsupported subject_vm candidate residual schema")
        if feasible.shape != (count,) or residuals.shape != (count,):
            raise ValueError("candidate residual arrays must align with rows")
        if not np.all(np.isfinite(residuals)):
            raise ValueError("candidate residuals must be finite")
        identity_bound = np.asarray(self.identity_bound, dtype=bool)
        return SubjectVMCandidateResidualBatch(
            schema=self.schema,
            rows=np.asarray(self.rows, dtype=np.int32).copy(),
            present=present.copy(),
            feasible=feasible.copy(),
            residuals=residuals.copy(),
            identity_bound=identity_bound.copy(),
            action_ids=np.asarray(self.action_ids, dtype=np.int16).copy(),
            entity_reference_slots=np.asarray(
                self.entity_reference_slots, dtype=np.int16
            ).copy(),
            cognition_ordinals=np.asarray(self.cognition_ordinals, dtype=np.int32).copy(),
        )

    def feedback_values(self) -> np.ndarray:
        """Return [present, feasible, residual, identity_bound] per row."""

        values = np.stack(
            (
                self.present.astype(np.float32),
                self.feasible.astype(np.float32),
                self.residuals.astype(np.float32),
                self.identity_bound.astype(np.float32),
            ),
            axis=1,
        )
        if not np.all(np.isfinite(values)):
            raise ValueError("candidate residual feedback values must be finite")
        return values.astype(np.float32, copy=False)


def evaluate_action_candidates(
    candidates: SubjectVMActionCandidateBatch,
    *,
    supply: np.ndarray,
    demand: np.ndarray,
) -> SubjectVMCandidateResidualBatch:
    """Evaluate one candidate per row from objective supply/demand facts.

    ``supply`` and ``demand`` are caller-assembled objective quantities in a
    shared normalized unit (for example energy ratio versus reproduction
    requirement ratio, or an observed partner fact versus a requested amount).
    The residual is ``supply - demand``; feasibility is ``residual >= 0``.
    """

    normalized = candidates.normalized()
    count = int(normalized.rows.size)
    supply_values = np.asarray(supply, dtype=np.float64)
    demand_values = np.asarray(demand, dtype=np.float64)
    if supply_values.shape != (count,) or demand_values.shape != (count,):
        raise ValueError("candidate evaluation supply/demand must align with rows")
    if np.any(~np.isfinite(supply_values)) or np.any(~np.isfinite(demand_values)):
        raise ValueError("candidate evaluation inputs must be finite")
    residuals = (supply_values - demand_values).astype(np.float32)
    feasible = residuals >= 0.0
    identity_bound = normalized.entity_reference_slots >= 0
    present = np.ones(count, dtype=bool)
    return SubjectVMCandidateResidualBatch(
        schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
        rows=normalized.rows.copy(),
        present=present,
        feasible=feasible,
        residuals=residuals,
        identity_bound=identity_bound,
        action_ids=normalized.action_ids.copy(),
        entity_reference_slots=normalized.entity_reference_slots.copy(),
        cognition_ordinals=normalized.cognition_ordinals.copy(),
    )


__all__ = [
    "SUBJECT_VM_ACTION_CANDIDATE_SCHEMA",
    "SubjectVMActionCandidateBatch",
    "SubjectVMCandidateResidualBatch",
    "evaluate_action_candidates",
]
