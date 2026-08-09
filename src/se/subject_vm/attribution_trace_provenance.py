"""Committed Subject VM event -> write-target provenance for SG-11R2.

SG-11R2 does not invent an eligibility carrier or a family proposal.  It reads
only an already-committed bounded SubjectVMTraceStorage event whose ordinary
Stage-3B/3C pipeline recorded both the graph-produced modulation proposal and
its exact pre-activation target binding.  The helper is read-only and adds no
checkpoint state or long-term eligibility copy.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .attribution_live_write import SubjectVMHistoricalWriteTarget
from .config import SUBJECT_VM_MODULATION_TARGET_WIDTH
from .trace import SubjectVMTraceStorage

ATTRIBUTION_TRACE_PROVENANCE_SCHEMA = (
    "se-subject-vm-committed-write-provenance-sg11r2-v1"
)


@dataclass(frozen=True)
class SubjectVMCommittedWriteProvenance:
    """One immutable committed trace binding resolved by event identity."""

    event_id: int
    event_tick: int
    row: int
    slot: int
    entity_id: int
    subject_id: int
    target: SubjectVMHistoricalWriteTarget

    def stable_signature(self) -> tuple[int, int, int, int, int, int, int]:
        """Signature excluding event ID, ring slot and graph storage slot.

        ``target_index`` is representation-local and may change under node-slot
        permutation while the stable target identity and graph-produced values
        remain invariant.
        """
        eligibility_bits = int(
            np.asarray(np.float32(self.target.eligibility_value)).view(np.uint32)
        )
        proposal_bits = int(
            np.asarray(np.float32(self.target.family_proposal)).view(np.uint32)
        )
        return (
            int(self.subject_id),
            int(self.target.family),
            int(self.target.target_kind),
            int(self.target.target_id),
            eligibility_bits,
            int(self.target.eligibility_age),
            proposal_bits,
        )


def _event_location(
    trace: SubjectVMTraceStorage, *, event_id: int
) -> tuple[int, int]:
    event_id = int(event_id)
    if event_id <= 0:
        raise ValueError("SG-11R2 committed event identity must be positive")
    matches = np.argwhere(
        np.asarray(trace.event_valid, dtype=bool)
        & (np.asarray(trace.event_id, dtype=np.uint64) == np.uint64(event_id))
    )
    if matches.shape[0] == 0:
        raise KeyError(event_id)
    if matches.shape[0] != 1:
        raise ValueError("SG-11R2 committed event identity is not unique")
    return int(matches[0, 0]), int(matches[0, 1])


def resolve_committed_historical_write_target(
    trace: SubjectVMTraceStorage,
    *,
    event_id: int,
    family: int,
) -> SubjectVMCommittedWriteProvenance | None:
    """Resolve one committed event's ordinary-runtime proposal+target binding.

    ``None`` is a conservative no-target result for a retained event that did
    not produce/bind the requested family.  Missing event identity is a lookup
    failure (``KeyError``), not permission to substitute the latest event.
    """
    family = int(family)
    if not 0 <= family < SUBJECT_VM_MODULATION_TARGET_WIDTH:
        raise ValueError("SG-11R2 family is outside Subject VM modulation width")
    row, slot = _event_location(trace, event_id=int(event_id))

    required = (
        trace.modulation_proposed,
        trace.modulation_vector,
        trace.binding_requested,
        trace.binding_bound_any,
        trace.binding_family_bound,
        trace.binding_target_kind,
        trace.binding_target_index,
        trace.binding_target_id,
        trace.binding_eligibility_value,
        trace.binding_eligibility_age,
        trace.binding_family_proposal,
    )
    if any(value is None for value in required):
        raise ValueError("SG-11R2 requires committed modulation+binding trace metadata")

    assert trace.modulation_proposed is not None
    assert trace.modulation_vector is not None
    assert trace.binding_requested is not None
    assert trace.binding_bound_any is not None
    assert trace.binding_family_bound is not None
    assert trace.binding_target_kind is not None
    assert trace.binding_target_index is not None
    assert trace.binding_target_id is not None
    assert trace.binding_eligibility_value is not None
    assert trace.binding_eligibility_age is not None
    assert trace.binding_family_proposal is not None

    if (
        not bool(trace.modulation_proposed[row, slot])
        or not bool(trace.binding_requested[row, slot])
        or not bool(trace.binding_bound_any[row, slot])
        or not bool(trace.binding_family_bound[row, slot, family])
    ):
        return None

    proposal = float(trace.binding_family_proposal[row, slot, family])
    modulation = float(trace.modulation_vector[row, slot, family])
    eligibility = float(trace.binding_eligibility_value[row, slot, family])
    eligibility_age = int(trace.binding_eligibility_age[row, slot, family])
    target_kind = int(trace.binding_target_kind[row, slot, family])
    target_index = int(trace.binding_target_index[row, slot, family])
    target_id = int(trace.binding_target_id[row, slot, family])

    if not np.isfinite(proposal) or not np.isfinite(modulation) or not np.isfinite(eligibility):
        raise ValueError("SG-11R2 committed binding values must be finite")
    if np.float32(proposal).view(np.uint32) != np.float32(modulation).view(np.uint32):
        raise ValueError("SG-11R2 binding proposal drifted from committed modulation vector")
    if proposal == 0.0:
        raise ValueError("SG-11R2 bound family cannot carry a zero proposal")
    if target_kind <= 0 or target_index < 0 or target_id <= 0:
        raise ValueError("SG-11R2 committed target identity is invalid")
    if eligibility == 0.0 or eligibility_age <= 0:
        raise ValueError("SG-11R2 committed target requires historical eligibility")

    target = SubjectVMHistoricalWriteTarget(
        event_id=int(event_id),
        row=row,
        family=family,
        target_kind=target_kind,
        target_index=target_index,
        target_id=target_id,
        eligibility_value=eligibility,
        eligibility_age=eligibility_age,
        family_proposal=proposal,
    )
    return SubjectVMCommittedWriteProvenance(
        event_id=int(event_id),
        event_tick=int(trace.event_tick[row, slot]),
        row=row,
        slot=slot,
        entity_id=int(trace.entity_id[row, slot]),
        subject_id=int(trace.subject_id[row, slot]),
        target=target,
    )


__all__ = [
    "ATTRIBUTION_TRACE_PROVENANCE_SCHEMA",
    "SubjectVMCommittedWriteProvenance",
    "resolve_committed_historical_write_target",
]
