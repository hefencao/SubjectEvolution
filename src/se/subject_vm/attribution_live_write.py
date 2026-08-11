"""SG-11C bridge from SG-11B historical credit to existing guarded live-write.

The bridge adds no new graph-update primitive.  It verifies that every event ID
selected by the panel-level SG-11B selector resolves to one exact, consensus
historical eligibility target, then reuses Stage 3C-2/3/4 update-safety,
shadow-transaction, compare-and-swap and rollback machinery.

Selection, target binding and writing remain separate authorities.  A
plasticity-disabled SG-11A/B control may prepare the same exact target but this
module must not call the live-write ledger for it.  Consequence coordinates are
not rewards and do not determine update sign here; the caller-supplied historical target snapshot carries eligibility and a family
proposal.  Their provenance is a separate requirement: this module verifies
consensus and write safety but cannot establish that a caller captured them from
real historical Subject VM execution.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np

from .attribution_credit import SubjectVMHistoricalCreditSelection
from .binding import BINDING_REASON_CODES, SubjectVMTargetBindingProposal, SubjectVMTargetCandidateBatch
from .config import SUBJECT_VM_MODULATION_TARGET_WIDTH, SubjectVMTransactionConfig, SubjectVMUpdateSafetyConfig
from .live_write import LIVE_WRITE_REASON_CODES, SubjectVMLiveWriteLedger, SubjectVMLiveWriteResult
from .storage import SubjectVMStorage
from .transaction import SubjectVMShadowTransaction, prepare_shadow_transaction
from .update_safety import SubjectVMUpdateSafetyProposal, propose_safe_parameter_deltas

ATTRIBUTION_LIVE_WRITE_SCHEMA = "se-subject-vm-attribution-live-write-binding-sg11c-v1"

PREPARATION_REASON_SELECTION_NOT_QUALIFIED = "selection-not-qualified"
PREPARATION_REASON_NO_SELECTED_EVENTS = "no-selected-events"
PREPARATION_REASON_TARGET_LOOKUP_FAILED = "target-lookup-failed"
PREPARATION_REASON_TARGET_CONSENSUS_MISMATCH = "target-consensus-mismatch"
PREPARATION_REASON_UPDATE_NOT_PROPOSED = "update-not-proposed"
PREPARATION_REASON_TRANSACTION_NOT_PREPARED = "transaction-not-prepared"
PREPARATION_REASON_PREPARED = "prepared"

COMMIT_REASON_PREPARATION_NOT_READY = "preparation-not-ready"
COMMIT_REASON_PLASTICITY_DISABLED = "plasticity-disabled"
COMMIT_REASON_LEDGER_RESULT = "ledger-result"


@dataclass(frozen=True)
class SubjectVMHistoricalWriteTarget:
    """Frozen target/eligibility snapshot owned by one historical ThoughtEvent."""

    event_id: int
    row: int
    family: int
    target_kind: int
    target_index: int
    target_id: int
    eligibility_value: float
    eligibility_age: int
    family_proposal: float

    def consensus_key(self) -> tuple[int, int, int, int]:
        return (int(self.row), int(self.family), int(self.target_kind), int(self.target_id))


@dataclass(frozen=True)
class SubjectVMHistoricalWritePreparation:
    requested: bool
    prepared: bool
    reason: str
    selected_locus: str
    selected_event_ids: tuple[int, ...]
    representative_event_id: int
    consensus_target: SubjectVMHistoricalWriteTarget | None
    binding: SubjectVMTargetBindingProposal | None
    update: SubjectVMUpdateSafetyProposal | None
    transaction: SubjectVMShadowTransaction | None


@dataclass(frozen=True)
class SubjectVMHistoricalWriteCommit:
    requested: bool
    authorized: bool
    committed: bool
    reason: str
    selected_locus: str
    selected_event_ids: tuple[int, ...]
    representative_event_id: int
    plasticity_enabled: bool
    live_write: SubjectVMLiveWriteResult | None


def capture_historical_write_target(
    *,
    event_id: int,
    row: int,
    candidates: SubjectVMTargetCandidateBatch,
    candidate_row: int,
    family: int,
    family_proposal: float,
) -> SubjectVMHistoricalWriteTarget:
    """Freeze one existing pre-activation local eligibility candidate for an event."""
    if int(event_id) <= 0:
        raise ValueError("SG-11C historical event identity must be positive")
    if not 0 <= int(candidate_row) < int(np.asarray(candidates.rows).size):
        raise ValueError("SG-11C candidate row is outside candidate batch")
    if int(candidates.rows[int(candidate_row)]) != int(row):
        raise ValueError("SG-11C candidate row does not match target subject row")
    if not 0 <= int(family) < SUBJECT_VM_MODULATION_TARGET_WIDTH:
        raise ValueError("SG-11C historical target family is outside parameter width")
    kind = int(candidates.target_kind[int(candidate_row), int(family)])
    index = int(candidates.target_index[int(candidate_row), int(family)])
    target_id = int(candidates.target_id[int(candidate_row), int(family)])
    eligibility = float(candidates.eligibility_value[int(candidate_row), int(family)])
    age = int(candidates.eligibility_age[int(candidate_row), int(family)])
    if kind <= 0 or index < 0 or target_id <= 0 or age <= 0 or eligibility == 0.0:
        raise ValueError("SG-11C historical target requires a valid pre-activation eligibility candidate")
    return SubjectVMHistoricalWriteTarget(
        event_id=int(event_id), row=int(row), family=int(family), target_kind=kind,
        target_index=index, target_id=target_id, eligibility_value=eligibility,
        eligibility_age=age, family_proposal=float(family_proposal),
    )


def _binding_from_target(target: SubjectVMHistoricalWriteTarget) -> SubjectVMTargetBindingProposal:
    width = SUBJECT_VM_MODULATION_TARGET_WIDTH
    if not 0 <= int(target.family) < width:
        raise ValueError("SG-11C historical target family is outside parameter width")
    if int(target.event_id) <= 0 or int(target.target_id) <= 0 or int(target.target_index) < 0:
        raise ValueError("SG-11C historical target identity is invalid")
    if int(target.eligibility_age) <= 0:
        raise ValueError("SG-11C historical target must be a pre-existing eligibility carrier")
    if not np.isfinite(target.eligibility_value) or not np.isfinite(target.family_proposal):
        raise ValueError("SG-11C historical target values must be finite")
    family_bound = np.zeros(width, dtype=bool)
    reason = np.full(width, BINDING_REASON_CODES["modulation-not-proposed"], dtype=np.uint8)
    target_kind = np.zeros(width, dtype=np.uint8)
    target_index = np.full(width, -1, dtype=np.int32)
    target_id = np.zeros(width, dtype=np.uint32)
    eligibility = np.zeros(width, dtype=np.float32)
    eligibility_age = np.zeros(width, dtype=np.uint16)
    family_proposal = np.zeros(width, dtype=np.float32)
    family = int(target.family)
    family_bound[family] = True
    reason[family] = np.uint8(BINDING_REASON_CODES["bound"])
    target_kind[family] = np.uint8(target.target_kind)
    target_index[family] = np.int32(target.target_index)
    target_id[family] = np.uint32(target.target_id)
    eligibility[family] = np.float32(target.eligibility_value)
    eligibility_age[family] = np.uint16(target.eligibility_age)
    family_proposal[family] = np.float32(target.family_proposal)
    return SubjectVMTargetBindingProposal(
        requested=True,
        bound_any=True,
        family_bound=family_bound,
        reason=reason,
        target_kind=target_kind,
        target_index=target_index,
        target_id=target_id,
        eligibility_value=eligibility,
        eligibility_age=eligibility_age,
        family_proposal=family_proposal,
    )


def prepare_selected_historical_write(
    storage: SubjectVMStorage,
    *,
    selection: SubjectVMHistoricalCreditSelection,
    target_lookup: Callable[[int], SubjectVMHistoricalWriteTarget],
    update_cfg: SubjectVMUpdateSafetyConfig,
    transaction_cfg: SubjectVMTransactionConfig,
) -> SubjectVMHistoricalWritePreparation:
    """Resolve a panel selection to one exact historical target consensus.

    All selected event IDs must resolve to the same row/family/target-kind/target-id,
    and to the same target index, eligibility value/age and graph-produced family
    proposal.  This prevents arbitrary collapse of panel evidence onto one event.
    """
    ids = tuple(int(value) for value in selection.selected_event_ids)
    empty = dict(
        selected_locus=selection.selected_locus,
        selected_event_ids=ids,
        representative_event_id=0,
        consensus_target=None,
        binding=None,
        update=None,
        transaction=None,
    )
    if not selection.selected:
        return SubjectVMHistoricalWritePreparation(False, False, PREPARATION_REASON_SELECTION_NOT_QUALIFIED, **empty)
    if not ids:
        return SubjectVMHistoricalWritePreparation(True, False, PREPARATION_REASON_NO_SELECTED_EVENTS, **empty)

    targets: list[SubjectVMHistoricalWriteTarget] = []
    try:
        for event_id in ids:
            target = target_lookup(event_id)
            if int(target.event_id) != event_id:
                return SubjectVMHistoricalWritePreparation(True, False, PREPARATION_REASON_TARGET_LOOKUP_FAILED, **empty)
            targets.append(target)
    except (KeyError, LookupError):
        return SubjectVMHistoricalWritePreparation(True, False, PREPARATION_REASON_TARGET_LOOKUP_FAILED, **empty)

    first = targets[0]
    first_signature = (
        first.consensus_key(), int(first.target_index),
        np.asarray(np.float32(first.eligibility_value)).view(np.uint32).item(),
        int(first.eligibility_age),
        np.asarray(np.float32(first.family_proposal)).view(np.uint32).item(),
    )
    for target in targets[1:]:
        signature = (
            target.consensus_key(), int(target.target_index),
            np.asarray(np.float32(target.eligibility_value)).view(np.uint32).item(),
            int(target.eligibility_age),
            np.asarray(np.float32(target.family_proposal)).view(np.uint32).item(),
        )
        if signature != first_signature:
            return SubjectVMHistoricalWritePreparation(True, False, PREPARATION_REASON_TARGET_CONSENSUS_MISMATCH, **empty)

    binding = _binding_from_target(first)
    update = propose_safe_parameter_deltas(
        storage, row=int(first.row), binding=binding, cfg=update_cfg
    )
    representative = max(ids)
    common = dict(
        selected_locus=selection.selected_locus,
        selected_event_ids=ids,
        representative_event_id=representative,
        consensus_target=first,
        binding=binding,
        update=update,
    )
    if not update.proposed_any:
        return SubjectVMHistoricalWritePreparation(
            True, False, PREPARATION_REASON_UPDATE_NOT_PROPOSED,
            transaction=None, **common,
        )
    transaction = prepare_shadow_transaction(
        storage, row=int(first.row), binding=binding, update=update, cfg=transaction_cfg
    )
    if not transaction.prepared or not transaction.rollback_verified:
        return SubjectVMHistoricalWritePreparation(
            True, False, PREPARATION_REASON_TRANSACTION_NOT_PREPARED,
            transaction=transaction, **common,
        )
    return SubjectVMHistoricalWritePreparation(
        True, True, PREPARATION_REASON_PREPARED,
        transaction=transaction, **common,
    )


def commit_selected_historical_write(
    storage: SubjectVMStorage,
    *,
    selection: SubjectVMHistoricalCreditSelection,
    preparation: SubjectVMHistoricalWritePreparation,
    live_write_ledger: SubjectVMLiveWriteLedger,
    tick: int,
) -> SubjectVMHistoricalWriteCommit:
    """Commit one prepared consensus target only when SG-11A/B plasticity permits.

    The plasticity-disabled control returns before touching the existing ledger,
    while preserving the same preparation metadata for matched comparison.
    """
    base = dict(
        selected_locus=selection.selected_locus,
        selected_event_ids=preparation.selected_event_ids,
        representative_event_id=preparation.representative_event_id,
        plasticity_enabled=bool(selection.plasticity_enabled),
    )
    if not preparation.prepared or preparation.consensus_target is None or preparation.binding is None or preparation.update is None or preparation.transaction is None:
        return SubjectVMHistoricalWriteCommit(
            requested=bool(preparation.requested), authorized=False, committed=False,
            reason=COMMIT_REASON_PREPARATION_NOT_READY, live_write=None, **base,
        )
    if not selection.plasticity_enabled:
        return SubjectVMHistoricalWriteCommit(
            requested=True, authorized=False, committed=False,
            reason=COMMIT_REASON_PLASTICITY_DISABLED, live_write=None, **base,
        )
    result = live_write_ledger.commit(
        storage,
        row=int(preparation.consensus_target.row),
        tick=int(tick),
        event_id=int(preparation.representative_event_id),
        binding=preparation.binding,
        update=preparation.update,
        transaction=preparation.transaction,
    )
    return SubjectVMHistoricalWriteCommit(
        requested=True,
        authorized=bool(result.authorized),
        committed=bool(result.committed),
        reason=COMMIT_REASON_LEDGER_RESULT,
        live_write=result,
        **base,
    )



@dataclass(frozen=True)
class SubjectVMExactHistoricalWriteRequest:
    """One externally selected causal historical event, without panel scoring."""

    event_id: int
    selected_locus: str = "causal-thought-event"
    plasticity_enabled: bool = True

    def __post_init__(self) -> None:
        if int(self.event_id) <= 0:
            raise ValueError("exact historical write event identity must be positive")
        if not str(self.selected_locus):
            raise ValueError("exact historical write locus label must be non-empty")


def prepare_exact_historical_write(
    storage: SubjectVMStorage,
    *,
    request: SubjectVMExactHistoricalWriteRequest,
    target: SubjectVMHistoricalWriteTarget,
    update_cfg: SubjectVMUpdateSafetyConfig,
    transaction_cfg: SubjectVMTransactionConfig,
) -> SubjectVMHistoricalWritePreparation:
    """Prepare one exact already-selected historical event target.

    Selection authority is intentionally outside this function.  In SG-11R11
    the event identity comes from A7/R10 causal binding and the target/proposal
    comes from ordinary committed Subject VM trace provenance.  No consequence
    value, scorer, or panel consensus participates in update sign/magnitude.
    """
    event_id = int(request.event_id)
    if int(target.event_id) != event_id:
        return SubjectVMHistoricalWritePreparation(
            requested=True, prepared=False, reason=PREPARATION_REASON_TARGET_LOOKUP_FAILED,
            selected_locus=str(request.selected_locus), selected_event_ids=(event_id,),
            representative_event_id=0, consensus_target=None, binding=None, update=None, transaction=None,
        )
    binding = _binding_from_target(target)
    update = propose_safe_parameter_deltas(
        storage, row=int(target.row), binding=binding, cfg=update_cfg
    )
    common = dict(
        selected_locus=str(request.selected_locus),
        selected_event_ids=(event_id,),
        representative_event_id=event_id,
        consensus_target=target,
        binding=binding,
        update=update,
    )
    if not update.proposed_any:
        return SubjectVMHistoricalWritePreparation(
            True, False, PREPARATION_REASON_UPDATE_NOT_PROPOSED, transaction=None, **common
        )
    transaction = prepare_shadow_transaction(
        storage, row=int(target.row), binding=binding, update=update, cfg=transaction_cfg
    )
    if not transaction.prepared or not transaction.rollback_verified:
        return SubjectVMHistoricalWritePreparation(
            True, False, PREPARATION_REASON_TRANSACTION_NOT_PREPARED, transaction=transaction, **common
        )
    return SubjectVMHistoricalWritePreparation(
        True, True, PREPARATION_REASON_PREPARED, transaction=transaction, **common
    )


def commit_exact_historical_write(
    storage: SubjectVMStorage,
    *,
    request: SubjectVMExactHistoricalWriteRequest,
    preparation: SubjectVMHistoricalWritePreparation,
    live_write_ledger: SubjectVMLiveWriteLedger,
    tick: int,
) -> SubjectVMHistoricalWriteCommit:
    """Commit one exact historical write through the existing guarded ledger."""
    event_id = int(request.event_id)
    base = dict(
        selected_locus=str(request.selected_locus),
        selected_event_ids=(event_id,),
        representative_event_id=event_id,
        plasticity_enabled=bool(request.plasticity_enabled),
    )
    if (
        not preparation.prepared
        or preparation.consensus_target is None
        or preparation.binding is None
        or preparation.update is None
        or preparation.transaction is None
        or preparation.selected_event_ids != (event_id,)
        or int(preparation.representative_event_id) != event_id
    ):
        return SubjectVMHistoricalWriteCommit(
            requested=bool(preparation.requested), authorized=False, committed=False,
            reason=COMMIT_REASON_PREPARATION_NOT_READY, live_write=None, **base
        )
    if not request.plasticity_enabled:
        return SubjectVMHistoricalWriteCommit(
            requested=True, authorized=False, committed=False,
            reason=COMMIT_REASON_PLASTICITY_DISABLED, live_write=None, **base
        )
    result = live_write_ledger.commit(
        storage, row=int(preparation.consensus_target.row), tick=int(tick),
        event_id=event_id, binding=preparation.binding, update=preparation.update,
        transaction=preparation.transaction,
    )
    return SubjectVMHistoricalWriteCommit(
        requested=True, authorized=bool(result.authorized), committed=bool(result.committed),
        reason=COMMIT_REASON_LEDGER_RESULT, live_write=result, **base
    )

def audit_payload() -> dict[str, object]:
    return {
        "schema": ATTRIBUTION_LIVE_WRITE_SCHEMA,
        "requires_sg11b_selected_panel": True,
        "exact_event_bridge_available_without_panel_scorer": True,
        "selected_event_target_consensus_required": True,
        "reuses_existing_update_safety": True,
        "reuses_existing_shadow_transaction": True,
        "reuses_existing_guarded_live_write": True,
        "plasticity_disabled_no_ledger_touch": True,
        "objective_consequence_is_scalar_reward": False,
        "consequence_controls_update_sign": False,
        "behavioral_rewrite_authorized": False,
    }


__all__ = [
    "ATTRIBUTION_LIVE_WRITE_SCHEMA",
    "COMMIT_REASON_LEDGER_RESULT",
    "COMMIT_REASON_PLASTICITY_DISABLED",
    "COMMIT_REASON_PREPARATION_NOT_READY",
    "PREPARATION_REASON_PREPARED",
    "PREPARATION_REASON_SELECTION_NOT_QUALIFIED",
    "PREPARATION_REASON_TARGET_CONSENSUS_MISMATCH",
    "SubjectVMHistoricalWriteCommit",
    "SubjectVMHistoricalWritePreparation",
    "SubjectVMHistoricalWriteTarget",
    "SubjectVMExactHistoricalWriteRequest",
    "audit_payload",
    "capture_historical_write_target",
    "commit_selected_historical_write",
    "prepare_selected_historical_write",
    "commit_exact_historical_write",
    "prepare_exact_historical_write",
]
