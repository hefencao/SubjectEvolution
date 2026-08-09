"""Runtime-derived historical eligibility capture for SG-11R1.

This module deliberately does *not* create eligibility, choose a target, attach a
family proposal, or write the graph.  It can only freeze the pre-activation
``target_candidates`` that were already returned by ``SubjectVMRuntime.activate``.
The resulting ledger is an experiment/provenance seam, not ordinary Subject VM
long-term memory and not part of checkpoint state.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .activation import SubjectVMActivationResult
from .config import SUBJECT_VM_MODULATION_TARGET_WIDTH

ATTRIBUTION_ELIGIBILITY_PROVENANCE_SCHEMA = (
    "se-subject-vm-historical-eligibility-provenance-sg11r1-v1"
)


@dataclass(frozen=True)
class SubjectVMHistoricalEligibilityTarget:
    """One resolved family target from a frozen runtime activation snapshot."""

    event_id: int
    tick: int
    row: int
    family: int
    target_kind: int
    target_index: int
    target_id: int
    eligibility_value: float
    eligibility_age: int

    def stable_signature(self) -> tuple[int, int, int, int, int, int]:
        """Identity/value signature excluding event ID and slot representation."""
        value_bits = int(np.asarray(np.float32(self.eligibility_value)).view(np.uint32))
        return (
            int(self.row),
            int(self.family),
            int(self.target_kind),
            int(self.target_id),
            value_bits,
            int(self.eligibility_age),
        )


@dataclass(frozen=True)
class SubjectVMHistoricalEligibilitySnapshot:
    """Immutable copy of all pre-activation target families for one event ID."""

    event_id: int
    tick: int
    row: int
    target_kind: tuple[int, ...]
    target_index: tuple[int, ...]
    target_id: tuple[int, ...]
    eligibility_value: tuple[float, ...]
    eligibility_age: tuple[int, ...]

    def resolve_family(self, family: int) -> SubjectVMHistoricalEligibilityTarget | None:
        family = int(family)
        if not 0 <= family < SUBJECT_VM_MODULATION_TARGET_WIDTH:
            raise ValueError("SG-11R1 family is outside Subject VM modulation width")
        kind = int(self.target_kind[family])
        index = int(self.target_index[family])
        target_id = int(self.target_id[family])
        value = float(self.eligibility_value[family])
        age = int(self.eligibility_age[family])
        # No fallback: a missing/expired carrier stays missing.
        if kind <= 0 or index < 0 or target_id <= 0 or value == 0.0 or age <= 0:
            return None
        return SubjectVMHistoricalEligibilityTarget(
            event_id=int(self.event_id),
            tick=int(self.tick),
            row=int(self.row),
            family=family,
            target_kind=kind,
            target_index=index,
            target_id=target_id,
            eligibility_value=value,
            eligibility_age=age,
        )


class SubjectVMHistoricalEligibilityLedger:
    """Experiment-only immutable event-ID -> runtime activation snapshot ledger."""

    def __init__(self) -> None:
        self._snapshots: dict[int, SubjectVMHistoricalEligibilitySnapshot] = {}

    def capture(
        self,
        *,
        event_id: int,
        activation: SubjectVMActivationResult,
        candidate_row: int = 0,
    ) -> SubjectVMHistoricalEligibilitySnapshot:
        snapshot = capture_runtime_historical_eligibility(
            event_id=event_id,
            activation=activation,
            candidate_row=candidate_row,
        )
        if snapshot.event_id in self._snapshots:
            raise ValueError("SG-11R1 historical event ID is already bound")
        self._snapshots[snapshot.event_id] = snapshot
        return snapshot

    def lookup(self, event_id: int) -> SubjectVMHistoricalEligibilitySnapshot:
        return self._snapshots[int(event_id)]

    def resolve_family(
        self, event_id: int, family: int
    ) -> SubjectVMHistoricalEligibilityTarget | None:
        return self.lookup(event_id).resolve_family(family)

    def __len__(self) -> int:
        return len(self._snapshots)


def capture_runtime_historical_eligibility(
    *,
    event_id: int,
    activation: SubjectVMActivationResult,
    candidate_row: int = 0,
) -> SubjectVMHistoricalEligibilitySnapshot:
    """Freeze pre-activation candidates returned by one real activation result.

    The function has no access to ``SubjectVMStorage`` and therefore cannot
    synthesize, reset, or retarget local eligibility.  Event identity is metadata
    attached *after* the runtime has produced the candidate batch.
    """
    if int(event_id) <= 0:
        raise ValueError("SG-11R1 historical event identity must be positive")
    candidates = activation.target_candidates
    if candidates is None:
        raise ValueError("SG-11R1 requires target candidates from runtime activation")
    if int(candidates.tick) != int(activation.usage.tick):
        raise ValueError("SG-11R1 activation/candidate tick mismatch")
    count = int(np.asarray(candidates.rows).size)
    candidate_row = int(candidate_row)
    if not 0 <= candidate_row < count:
        raise ValueError("SG-11R1 candidate row is outside activation batch")

    width = SUBJECT_VM_MODULATION_TARGET_WIDTH
    arrays = (
        candidates.target_kind,
        candidates.target_index,
        candidates.target_id,
        candidates.eligibility_value,
        candidates.eligibility_age,
    )
    if any(np.asarray(value).shape != (count, width) for value in arrays):
        raise ValueError("SG-11R1 target candidate shape is invalid")
    values = np.asarray(candidates.eligibility_value[candidate_row], dtype=np.float32)
    if np.any(~np.isfinite(values)):
        raise ValueError("SG-11R1 historical eligibility must be finite")

    return SubjectVMHistoricalEligibilitySnapshot(
        event_id=int(event_id),
        tick=int(candidates.tick),
        row=int(candidates.rows[candidate_row]),
        target_kind=tuple(int(v) for v in candidates.target_kind[candidate_row]),
        target_index=tuple(int(v) for v in candidates.target_index[candidate_row]),
        target_id=tuple(int(v) for v in candidates.target_id[candidate_row]),
        eligibility_value=tuple(float(np.float32(v)) for v in values),
        eligibility_age=tuple(int(v) for v in candidates.eligibility_age[candidate_row]),
    )


__all__ = [
    "ATTRIBUTION_ELIGIBILITY_PROVENANCE_SCHEMA",
    "SubjectVMHistoricalEligibilityLedger",
    "SubjectVMHistoricalEligibilitySnapshot",
    "SubjectVMHistoricalEligibilityTarget",
    "capture_runtime_historical_eligibility",
]
