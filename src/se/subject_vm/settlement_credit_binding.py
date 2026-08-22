"""Settlement-to-emission credit binding (SUBJECT-NN-E4).

Joins one settled ObjectiveEvent of an executed candidate back to exactly one
earlier emission carrier captured by SUBJECT-NN-E3, producing only the binary
sign-consistency fact (+1/-1).  Zero-match settlements write nothing and are
counted.  This module is a pure transport: no reward scalars, no labels, no
modification of emission structure.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .action_candidate import SubjectVMActionCandidateBatch
from .emission_credit import SubjectVMEmissionCreditSnapshotBatch, apply_emission_credit

SUBJECT_VM_EMISSION_CREDIT_BINDING_SCHEMA = "se-subject-vm-emission-credit-binding-v1"


@dataclass(frozen=True)
class SubjectVMSettlementFact:
    """One settled ObjectiveEvent reduced to its objective comparison fields."""

    row: int
    target_entity_id: int
    argument_coordinate: int
    signed_delta: float

    def __post_init__(self) -> None:
        if (
            int(self.row) < 0
            or int(self.target_entity_id) == 0
            or int(self.argument_coordinate) < 0
            or not np.isfinite(float(self.signed_delta))
            or float(self.signed_delta) == 0.0
        ):
            raise ValueError("settlement fact must carry positive identities and a non-zero finite delta")


@dataclass(frozen=True)
class SubjectVMEmissionCreditBindingResult:
    matched_index: int
    score: float
    reason: str


def bind_settlement_to_emission(
    *,
    candidates: SubjectVMActionCandidateBatch,
    settlement: SubjectVMSettlementFact,
    row_world_entity_ids: np.ndarray,
    emitted_residuals: np.ndarray,
) -> SubjectVMEmissionCreditBindingResult:
    """Join one settlement to at most one emission candidate.

    Frozen join key: ``(row, target entity id, argument coordinate)`` where
    the argument coordinate is the Objective-Fact coordinate stored by E2.
    The emitted residual must be comparable (non-zero) for evidence to exist.
    Multiple matches fail closed with no write.
    """

    if not np.isfinite(settlement.signed_delta) or settlement.signed_delta == 0.0:
        return SubjectVMEmissionCreditBindingResult(-1, 0.0, "settlement_delta_not_comparable")
    if settlement.target_entity_id == 0 or settlement.argument_coordinate < 0:
        return SubjectVMEmissionCreditBindingResult(-1, 0.0, "settlement_identity_incomplete")

    rows = np.asarray(candidates.rows, dtype=np.int32)
    size = int(rows.size)
    entity_ids = np.asarray(row_world_entity_ids, dtype=np.uint64)
    if entity_ids.shape != (size,):
        raise ValueError("binding world entity ids must align with candidates")
    residuals = np.asarray(emitted_residuals, dtype=np.float32)
    if residuals.shape != (size,) or np.any(~np.isfinite(residuals)):
        raise ValueError("binding emitted residuals must align and be finite")
    args = np.asarray(candidates.argument_coordinates, dtype=np.int32)
    if args.shape[0] != size:
        raise ValueError("binding argument coordinates must align with candidates")
    arg_coord = args[:, 0] if args.shape[1] else np.full(size, -1, dtype=np.int32)

    matches: list[int] = []
    for i in range(size):
        if (
            int(rows[i]) == int(settlement.row)
            and int(entity_ids[i]) == int(settlement.target_entity_id)
            and int(arg_coord[i]) == int(settlement.argument_coordinate)
            and int(arg_coord[i]) >= 0
            and residuals[i] != 0.0
        ):
            matches.append(i)

    if len(matches) > 1:
        return SubjectVMEmissionCreditBindingResult(-1, 0.0, "ambiguous_binding_matches")
    if not matches:
        return SubjectVMEmissionCreditBindingResult(-1, 0.0, "no_matching_emission")

    index = matches[0]
    settled_sign = 1.0 if settlement.signed_delta > 0 else -1.0
    residual_sign = 1.0 if residuals[index] > 0 else -1.0
    score = settled_sign * residual_sign
    return SubjectVMEmissionCreditBindingResult(index, score, "matched")


def apply_matched_settlement_credit(
    storage,
    *,
    snapshots: SubjectVMEmissionCreditSnapshotBatch,
    candidates: SubjectVMActionCandidateBatch,
    result: SubjectVMEmissionCreditBindingResult,
    emitted_residuals: np.ndarray,
    settled_signed_delta: float,
) -> None:
    """Write the binary fact through apply_emission_credit for a matched entry."""

    if result.matched_index < 0 or result.score == 0.0:
        return
    residuals = np.asarray(emitted_residuals, dtype=np.float32)
    if residuals.shape[0] != int(np.asarray(candidates.rows).size):
        raise ValueError("binding emitted residuals must align with candidates")
    if float(residuals[result.matched_index]) == 0.0:
        raise ValueError("matched entry has non-comparable residual")
    apply_emission_credit(
        storage,
        snapshot_batch=snapshots,
        batch_index=result.matched_index,
        score=result.score,
    )


def settlement_sign_vs_residual(
    *,
    settled_signed_delta: float,
    emitted_residual: float,
) -> float:
    """Binary sign-consistency fact; zero on either side means no evidence."""

    if settled_signed_delta == 0.0 or emitted_residual == 0.0:
        return 0.0
    return (1.0 if settled_signed_delta > 0 else -1.0) * (1.0 if emitted_residual > 0 else -1.0)


__all__ = [
    "SUBJECT_VM_EMISSION_CREDIT_BINDING_SCHEMA",
    "settlement_sign_vs_residual",
    "SubjectVMSettlementFact",
    "SubjectVMEmissionCreditBindingResult",
    "apply_matched_settlement_credit",
    "bind_settlement_to_emission",
    "settlement_sign_vs_residual",
]
