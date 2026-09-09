"""Disabled null object and host-authoritative Subject VM runtime."""
from __future__ import annotations

import copy
from dataclasses import asdict, dataclass, replace
from typing import Any

import numpy as np

from .binding import SubjectVMTargetCandidateBatch
from .canonical_decision_ancestry import SubjectVMCanonicalDecisionCausalAncestryBatch
from .candidate_interpretation import (
    SubjectVMCandidateInterpretationBatch,
    interpret_candidate_consequences,
)
from .association_cost import SubjectVMAssociationPhysicalCostBatch
from .activation import SubjectVMActivationResult, SubjectVMPolicyCausalTraceBatch, execute_activation
from .activation_contribution import snapshot_temporary_write_lineage
from .config import (
    SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_MULTI_INGRESS_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
    SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_CARRY_EVIDENCE_LIFECYCLE_SCHEMA,
    SUBJECT_VM_RECALL_EXCLUSION_HISTORY_MAX_CAPACITY,
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA,
    SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
    SUBJECT_VM_BASE_INPUT_PORT_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_POSITION_COUNT,
    SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA,
    SubjectVMConfig,
    subject_vm_candidate_residual_feedback_start,
    subject_vm_candidate_residual_ingress_enabled,
    subject_vm_recalled_prediction_error_feedback_start,
    subject_vm_recalled_prediction_error_ingress_enabled,
)
from .action_candidate import (
    SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
    SubjectVMActionCandidateBatch,
    SubjectVMCandidateResidualBatch,
    derive_action_candidates,
    evaluate_action_candidates,
)
from .settlement_credit_binding import (
    SubjectVMSettlementFact,
    apply_matched_settlement_credit,
    bind_settlement_to_emission,
)
from .config import (
    subject_vm_candidate_route_enabled,
    subject_vm_candidate_result_input_enabled,
    subject_vm_objective_item_input_enabled,
    subject_vm_objective_item_feedback_input_enabled,
    subject_vm_objective_item_source_recall_match_input_enabled,
)
from .emission_credit import (
    SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_POSITIONAL,
    SubjectVMEmissionCreditCarrierBatch,
    SubjectVMEmissionCreditSnapshotBatch,
    build_emission_credit_snapshot,
)
from .trajectory import (
    SubjectVMTrajectoryRecorder,
    SubjectVMTrajectoryStep,
    net_support_fingerprint,
)
from .ports import overlay_objective_item_source_recall_match_input
from .entity_relation_working_set import (
    SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL,
    SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_INTERNAL,
    SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_NONE,
    SubjectVMEntityRelationWorkingSetOwner,
    SubjectVMEntityRelationWorkingSetView,
    bind_operation_references,
)
from .eligibility import SubjectVMLocalEligibilityUsage
from .genome_organization import SubjectVMGenomeOrganization
from .founder_initialization import (
    SubjectVMFounderInitializationAccounting,
    initialize_founder_structures,
)
from .interaction_event_reception import (
    SubjectVMInteractionEventReceptionOwner,
    SubjectVMInteractionReceptionBatch,
)
from .feedback_plasticity import (
    SubjectVMFeedbackPlasticityAccounting,
    SubjectVMFeedbackPlasticityBatch,
)
from .policy_decision_eligibility import (
    SubjectVMPolicyDecisionEligibilityBatch,
    SubjectVMPolicyNodeStateAdjointEligibilityBatch,
    commit_policy_node_state_adjoint_eligibility,
    commit_sampled_policy_eligibility,
)
from .structured_operation_field_readout import (
    SubjectVMStructuredOperationFieldReadoutAccounting,
    SubjectVMStructuredOperationFieldReadoutBatch,
)
from .prediction import (
    SubjectVMPredictionAccounting,
    SubjectVMPredictionCandidateProjectionBatch,
    SubjectVMPredictionOwner,
    SubjectVMPredictionProjectionBatch,
    SubjectVMPredictionSettlementBatch,
    commit_predictions,
    project_candidate_predictions,
    settle_predictions,
)
from .feedback_ingress import (
    SubjectVMFeedbackIngressAccounting,
    SubjectVMFeedbackPhysicalCostBatch,
    build_feedback_physical_cost_batch,
    commit_latest_objective_feedback,
    read_latest_objective_feedback,
)
from .topology_evolution import (
    SubjectVMTopologyEvolutionAccounting,
    SubjectVMTopologyPhysicalCostBatch,
    build_topology_physical_cost_batch,
)
from .evaluation import SubjectVMEvaluationLedger
from .lifecycle import (
    SubjectVMNodeLocalMutationLinkageAccounting,
    inherit_birth_rows,
    mutate_birth_rows,
    release_dead_rows,
)
from .recombination import (
    SubjectVMRecombinationAccounting,
    recombine_subject_vm_fixed_loci,
    subject_vm_fixed_locus_origin_masks,
)
from se.evolution.recombination import (
    FIXED_LOCUS_RECOMBINATION_SCHEMA,
    FixedLocusRecombinationConfig,
    canonical_parent_pair_mutation_seed,
    canonicalize_two_parentage,
)
from .live_write import SubjectVMLiveWriteLedger
from .recall_request import (
    SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
    SubjectVMCognitionOperationBatch,
    SubjectVMCarriedRecallRequest,
    SubjectVMThoughtEventRecallRequest,
)
from .recall_cost import (
    SubjectVMRecallPhysicalCostBatch,
    build_recall_physical_cost_batch,
    recall_structure_cost_rows,
)
from .storage import SubjectVMRegionUsage, SubjectVMStorage
from .signal_projection import (
    SubjectVMSignalProjectionAccounting,
    SubjectVMSignalProjectionBatch,
    project_signal_carriers,
)
from .epistemic_readback import (
    SubjectVMEpistemicQueryProjectionBatch,
    SubjectVMEpistemicReadbackAccounting,
    SubjectVMEpistemicReadbackPhysicalCostBatch,
    project_epistemic_query,
)
from .target_projection import (
    SubjectVMSignalTargetProjectionAccounting,
    SubjectVMSignalTargetProjectionBatch,
    project_signal_target_slots,
)
from .trace import (
    SubjectVMObjectiveEventBatch,
    SubjectVMThoughtTokenBatch,
    SubjectVMTraceAccounting,
    SubjectVMTraceStorage,
)
from .thought_event import (
    SubjectVMThoughtEventAccounting,
    SubjectVMThoughtEventAppendBatch,
    SubjectVMThoughtEventArena,
    SubjectVMThoughtEventRecallAccounting,
    SubjectVMRecallEvidenceLifecycleAccounting,
    SubjectVMThoughtEventRecallSelectionBatch,
    THOUGHT_EVENT_FINAL_COGNITION_ORDINAL,
    THOUGHT_EVENT_INTERNAL_DOMAIN_BIT,
    make_internal_thought_event_ids,
)

RUNTIME_SCHEMA_V1 = "se-subject-vm-runtime-stage1-v1"
RUNTIME_SCHEMA_V2 = "se-subject-vm-runtime-v2"
RUNTIME_SCHEMA_V3 = "se-subject-vm-runtime-v3"
RUNTIME_SCHEMA_V4 = "se-subject-vm-runtime-v4"
RUNTIME_SCHEMA_V5 = "se-subject-vm-runtime-v5"
RUNTIME_SCHEMA_V6 = "se-subject-vm-runtime-v6"
RUNTIME_SCHEMA_V7 = "se-subject-vm-runtime-v7"
RUNTIME_SCHEMA_V8 = "se-subject-vm-runtime-v8"
RUNTIME_SCHEMA_V9 = "se-subject-vm-runtime-v9"
RUNTIME_SCHEMA_V10 = "se-subject-vm-runtime-v10"
RUNTIME_SCHEMA_V11 = "se-subject-vm-runtime-v11"
RUNTIME_SCHEMA_V12 = "se-subject-vm-runtime-v12"
RUNTIME_SCHEMA_V13 = "se-subject-vm-runtime-v13"
RUNTIME_SCHEMA_V14 = "se-subject-vm-runtime-v14"
RUNTIME_SCHEMA_V15 = "se-subject-vm-runtime-v15"
RUNTIME_SCHEMA_V16 = "se-subject-vm-runtime-v16"
RUNTIME_SCHEMA_V17 = "se-subject-vm-runtime-v17"
RUNTIME_SCHEMA_V18 = "se-subject-vm-runtime-v18"
RUNTIME_SCHEMA_V19 = "se-subject-vm-runtime-v19"
RUNTIME_SCHEMA_V20 = "se-subject-vm-runtime-v20"
RUNTIME_SCHEMA_V21 = "se-subject-vm-runtime-v21"
RUNTIME_SCHEMA_V22 = "se-subject-vm-runtime-v22"
RUNTIME_SCHEMA_V23 = "se-subject-vm-runtime-v23"
RUNTIME_SCHEMA_V24 = "se-subject-vm-runtime-v24"
RUNTIME_SCHEMA_V25 = "se-subject-vm-runtime-v25"
RUNTIME_SCHEMA_V26 = "se-subject-vm-runtime-v26"
RUNTIME_SCHEMA_V27 = "se-subject-vm-runtime-v27"
RUNTIME_SCHEMA_V28 = "se-subject-vm-runtime-v28"
RUNTIME_SCHEMA_V29 = "se-subject-vm-runtime-v29"
RUNTIME_SCHEMA_V30 = "se-subject-vm-runtime-v30"
RUNTIME_SCHEMA_V31 = "se-subject-vm-runtime-v31"
RUNTIME_SCHEMA = "se-subject-vm-runtime-v32"

_EMISSION_CREDIT_SCHEDULING_ACCOUNTING_DEFAULTS = {
    "matched": 0,
    "no_matching_emission": 0,
    "ambiguous_binding_matches": 0,
    "not_comparable": 0,
    "missing_context": 0,
    "missing_target_provenance": 0,
}

_EMISSION_CARRIER_ACCOUNTING_DEFAULTS = {
    "staged_batches": 0,
    "staged_rows": 0,
    "consumed_batches": 0,
    "consumed_rows": 0,
}

_EMISSION_CARRIER_LIFECYCLE_ACCOUNTING_DEFAULTS = {
    "staged_batches": 0,
    "staged_rows": 0,
    "consumed_batches": 0,
    "consumed_rows": 0,
    "overflow_drops": 0,
    "same_tick_drops": 0,
    "expired_drops": 0,
    "out_of_order_drops": 0,
    "row_drift_drops": 0,
    "ordinal_drift_drops": 0,
    "owner_drift_drops": 0,
    "duplicate_source_event_drops": 0,
    "duplicate_candidate_drops": 0,
    "invalid_source_event_drops": 0,
    "invalid_serial_drops": 0,
    "remap_drops": 0,
    "absent_owner_row_drops": 0,
    "dead_owner_row_drops": 0,
    "all_rows_absent_drops": 0,
}


def _candidate_residual_snapshot(
    batch: SubjectVMCandidateResidualBatch | None,
) -> dict[str, Any] | None:
    """Return an owned checkpoint representation for one residual batch."""

    return None if batch is None else asdict(batch.normalized())


def _candidate_residual_from_snapshot(
    payload: Any, *, field_name: str
) -> SubjectVMCandidateResidualBatch | None:
    """Restore one candidate-residual batch without retaining payload aliases."""

    if payload is None:
        return None
    if not isinstance(payload, dict):
        raise ValueError(f"subject_vm {field_name} checkpoint must be an object or null")
    try:
        return SubjectVMCandidateResidualBatch(**payload).normalized()
    except (TypeError, ValueError) as exc:
        raise ValueError(f"subject_vm {field_name} checkpoint is invalid") from exc


@dataclass(frozen=True)
class SubjectVMPendingActivationMetadata:
    """Transient final-candidate metadata for disjoint SubjectVM rows.

    Scheduler plumbing only: never serialized, inherited, used as memory, or
    interpreted as value.  A bounded cognitive scheduler may freeze rows that
    have stopped requesting further cognition while only still-requesting rows
    execute another activation, then merge the disjoint final pieces before the
    ordinary ObjectiveEvent/ThoughtEvent commit.
    """

    rows: np.ndarray
    objective_item_ids: np.ndarray | None
    thought_tokens: SubjectVMThoughtTokenBatch | None
    address_keys: np.ndarray | None
    target_candidates: SubjectVMTargetCandidateBatch | None
    recall_selection: SubjectVMThoughtEventRecallSelectionBatch | None
    recall_parent_weights: np.ndarray | None
    previous_internal_event_ids: np.ndarray | None = None
    causal_evidence_event_ids: np.ndarray | None = None
    policy_causal_trace: SubjectVMPolicyCausalTraceBatch | None = None


def _positions_for_rows(source_rows: np.ndarray, rows: np.ndarray) -> np.ndarray:
    source = np.asarray(source_rows, dtype=np.int32)
    wanted = np.asarray(rows, dtype=np.int32)
    if wanted.ndim != 1 or np.unique(wanted).size != wanted.size:
        raise ValueError("subject_vm pending metadata rows must be unique one-dimensional indices")
    positions = np.empty(wanted.size, dtype=np.int32)
    for index, row in enumerate(wanted.tolist()):
        matches = np.flatnonzero(source == int(row))
        if matches.size != 1:
            raise ValueError("subject_vm pending metadata row is absent or duplicated")
        positions[index] = np.int32(matches[0])
    return positions


def _slice_pending_metadata(
    metadata: SubjectVMPendingActivationMetadata, rows: np.ndarray
) -> SubjectVMPendingActivationMetadata:
    wanted = np.asarray(rows, dtype=np.int32)
    pos = _positions_for_rows(metadata.rows, wanted)
    tokens = metadata.thought_tokens
    sliced_tokens = None if tokens is None else SubjectVMThoughtTokenBatch(
        tick=int(tokens.tick), rows=wanted.copy(),
        emitted=np.asarray(tokens.emitted, dtype=bool)[pos].copy(),
        tokens=np.asarray(tokens.tokens, dtype=np.float32)[pos].copy(),
        action_potentials=np.asarray(tokens.action_potentials, dtype=np.float32)[pos].copy(),
    )
    candidates = metadata.target_candidates
    sliced_candidates = None if candidates is None else SubjectVMTargetCandidateBatch(
        tick=int(candidates.tick), rows=wanted.copy(),
        target_kind=np.asarray(candidates.target_kind)[pos].copy(),
        target_index=np.asarray(candidates.target_index)[pos].copy(),
        target_id=np.asarray(candidates.target_id)[pos].copy(),
        eligibility_value=np.asarray(candidates.eligibility_value)[pos].copy(),
        eligibility_age=np.asarray(candidates.eligibility_age)[pos].copy(),
    )
    selection = metadata.recall_selection
    sliced_selection = None if selection is None else SubjectVMThoughtEventRecallSelectionBatch(
        tick=int(selection.tick), rows=wanted.copy(),
        selected=np.asarray(selection.selected, dtype=bool)[pos].copy(),
        event_ids=np.asarray(selection.event_ids, dtype=np.uint64)[pos].copy(),
        event_ticks=np.asarray(selection.event_ticks, dtype=np.int64)[pos].copy(),
        raw_tokens=np.asarray(selection.raw_tokens, dtype=np.float32)[pos].copy(),
        recalled_tokens=np.asarray(selection.recalled_tokens, dtype=np.float32)[pos].copy(),
        content_mode=str(selection.content_mode),
        similarities=(None if selection.similarities is None else np.asarray(selection.similarities, dtype=np.float32)[pos].copy()),
        request_source=str(selection.request_source), query_schema=str(selection.query_schema),
        multi_event_ids=(None if selection.multi_event_ids is None else np.asarray(selection.multi_event_ids, dtype=np.uint64)[pos].copy()),
        multi_event_ticks=(None if selection.multi_event_ticks is None else np.asarray(selection.multi_event_ticks, dtype=np.int64)[pos].copy()),
        recalled_token_block=(None if selection.recalled_token_block is None else np.asarray(selection.recalled_token_block, dtype=np.float32)[pos].copy()),
    )
    causal = metadata.policy_causal_trace
    sliced_causal = None if causal is None else SubjectVMPolicyCausalTraceBatch(
        tick=int(causal.tick), rows=wanted.copy(),
        node_execution_rank=np.asarray(causal.node_execution_rank)[pos].copy(),
        node_local_derivative=np.asarray(causal.node_local_derivative)[pos].copy(),
        edge_transmitted=np.asarray(causal.edge_transmitted)[pos].copy(),
        edge_gate_derivative=np.asarray(causal.edge_gate_derivative)[pos].copy(),
        edge_source_derivative=np.asarray(causal.edge_source_derivative)[pos].copy(),
        output_clip_derivative=np.asarray(causal.output_clip_derivative)[pos].copy(),
    )
    return SubjectVMPendingActivationMetadata(
        rows=wanted.copy(),
        objective_item_ids=(
            None
            if metadata.objective_item_ids is None
            else np.asarray(metadata.objective_item_ids, dtype=np.uint64)[pos].copy()
        ),
        thought_tokens=sliced_tokens,
        address_keys=(None if metadata.address_keys is None else np.asarray(metadata.address_keys, dtype=np.float32)[pos].copy()),
        target_candidates=sliced_candidates, recall_selection=sliced_selection,
        recall_parent_weights=(None if metadata.recall_parent_weights is None else np.asarray(metadata.recall_parent_weights, dtype=np.float32)[pos].copy()),
        previous_internal_event_ids=(None if metadata.previous_internal_event_ids is None else np.asarray(metadata.previous_internal_event_ids, dtype=np.uint64)[pos].copy()),
        causal_evidence_event_ids=(None if metadata.causal_evidence_event_ids is None else np.asarray(metadata.causal_evidence_event_ids, dtype=np.uint64)[pos].copy()),
        policy_causal_trace=sliced_causal,
    )


def _merge_optional_array(parts: list[np.ndarray | None], order: np.ndarray) -> np.ndarray | None:
    if all(part is None for part in parts):
        return None
    if any(part is None for part in parts):
        raise ValueError("subject_vm pending metadata optional array presence differs across row groups")
    return np.concatenate([np.asarray(part) for part in parts], axis=0)[order].copy()


def _merge_optional_event_ids(
    arrays: list[np.ndarray | None], parts: list[SubjectVMPendingActivationMetadata], order: np.ndarray
) -> np.ndarray | None:
    """Merge row-local optional event identities, treating absence as zero sentinel."""
    if all(value is None for value in arrays):
        return None
    normalized: list[np.ndarray] = []
    for value, part in zip(arrays, parts, strict=True):
        row_count = int(np.asarray(part.rows).size)
        if value is None:
            normalized.append(np.zeros(row_count, dtype=np.uint64))
        else:
            ids = np.asarray(value, dtype=np.uint64)
            if ids.shape != (row_count,):
                raise ValueError("subject_vm pending event identities must align with row group")
            normalized.append(ids)
    return np.concatenate(normalized, axis=0)[order].copy()


def _merge_pending_metadata(
    parts: list[SubjectVMPendingActivationMetadata], *, row_order: np.ndarray
) -> SubjectVMPendingActivationMetadata:
    if not parts:
        raise ValueError("subject_vm pending metadata merge requires at least one part")
    target_rows = np.asarray(row_order, dtype=np.int32)
    concatenated_rows = np.concatenate([np.asarray(part.rows, dtype=np.int32) for part in parts])
    if np.unique(concatenated_rows).size != concatenated_rows.size:
        raise ValueError("subject_vm pending metadata merge rows overlap")
    if set(concatenated_rows.tolist()) != set(target_rows.tolist()):
        raise ValueError("subject_vm pending metadata merge does not cover final row order")
    row_position = {int(row): index for index, row in enumerate(concatenated_rows.tolist())}
    order = np.asarray([row_position[int(row)] for row in target_rows.tolist()], dtype=np.int32)

    token_parts = [part.thought_tokens for part in parts]
    if all(value is None for value in token_parts):
        merged_tokens = None
    else:
        if any(value is None for value in token_parts):
            raise ValueError("subject_vm pending thought-token presence differs across row groups")
        ticks = {int(value.tick) for value in token_parts if value is not None}
        if len(ticks) != 1:
            raise ValueError("subject_vm pending thought-token ticks differ")
        merged_tokens = SubjectVMThoughtTokenBatch(
            tick=ticks.pop(), rows=target_rows.copy(),
            emitted=np.concatenate([np.asarray(value.emitted, dtype=bool) for value in token_parts if value is not None])[order].copy(),
            tokens=np.concatenate([np.asarray(value.tokens, dtype=np.float32) for value in token_parts if value is not None], axis=0)[order].copy(),
            action_potentials=np.concatenate([np.asarray(value.action_potentials, dtype=np.float32) for value in token_parts if value is not None], axis=0)[order].copy(),
        )

    candidate_parts = [part.target_candidates for part in parts]
    if all(value is None for value in candidate_parts):
        merged_candidates = None
    else:
        if any(value is None for value in candidate_parts):
            raise ValueError("subject_vm pending target-candidate presence differs across row groups")
        ticks = {int(value.tick) for value in candidate_parts if value is not None}
        if len(ticks) != 1:
            raise ValueError("subject_vm pending target-candidate ticks differ")
        def ccat(name: str) -> np.ndarray:
            return np.concatenate([np.asarray(getattr(value, name)) for value in candidate_parts if value is not None], axis=0)[order].copy()
        merged_candidates = SubjectVMTargetCandidateBatch(
            tick=ticks.pop(), rows=target_rows.copy(), target_kind=ccat('target_kind'),
            target_index=ccat('target_index'), target_id=ccat('target_id'),
            eligibility_value=ccat('eligibility_value'), eligibility_age=ccat('eligibility_age'),
        )

    selection_parts = [part.recall_selection for part in parts]
    if all(value is None for value in selection_parts):
        merged_selection = None
        merged_weights = None
    else:
        template = next(value for value in selection_parts if value is not None)
        token_width = int(np.asarray(template.raw_tokens).shape[1])
        multi_template = template.multi_event_ids
        multi_shape = None if multi_template is None else np.asarray(multi_template).shape[1:]
        normalized: list[SubjectVMThoughtEventRecallSelectionBatch] = []
        weights: list[np.ndarray] = []
        for part, value in zip(parts, selection_parts, strict=True):
            count = int(np.asarray(part.rows).size)
            if value is None:
                normalized.append(SubjectVMThoughtEventRecallSelectionBatch(
                    tick=int(template.tick), rows=np.asarray(part.rows, dtype=np.int32).copy(),
                    selected=np.zeros(count, dtype=bool), event_ids=np.zeros(count, dtype=np.uint64),
                    event_ticks=np.full(count, -1, dtype=np.int64), raw_tokens=np.zeros((count, token_width), dtype=np.float32),
                    recalled_tokens=np.zeros((count, token_width), dtype=np.float32), content_mode=str(template.content_mode),
                    similarities=(None if template.similarities is None else np.zeros(count, dtype=np.float32)),
                    request_source='none', query_schema=str(template.query_schema),
                    multi_event_ids=(None if multi_shape is None else np.zeros((count, *multi_shape), dtype=np.uint64)),
                    multi_event_ticks=(None if multi_shape is None else np.full((count, *multi_shape), -1, dtype=np.int64)),
                    recalled_token_block=(None if multi_shape is None else np.zeros((count, int(np.prod(multi_shape)) * token_width), dtype=np.float32)),
                ))
                weights.append(np.zeros(count, dtype=np.float32))
            else:
                if value.content_mode != template.content_mode or value.query_schema != template.query_schema:
                    raise ValueError("subject_vm pending recall selection schemas differ across row groups")
                normalized.append(value)
                weights.append(np.zeros(count, dtype=np.float32) if part.recall_parent_weights is None else np.asarray(part.recall_parent_weights, dtype=np.float32))
        def scat(name: str, dtype=None) -> np.ndarray:
            return np.concatenate([np.asarray(getattr(value, name), dtype=dtype) for value in normalized], axis=0)[order].copy()
        merged_selection = SubjectVMThoughtEventRecallSelectionBatch(
            tick=int(template.tick), rows=target_rows.copy(), selected=scat('selected', bool),
            event_ids=scat('event_ids', np.uint64), event_ticks=scat('event_ticks', np.int64),
            raw_tokens=scat('raw_tokens', np.float32), recalled_tokens=scat('recalled_tokens', np.float32),
            content_mode=str(template.content_mode),
            similarities=(None if template.similarities is None else scat('similarities', np.float32)),
            request_source='mixed-final-microstep-selection', query_schema=str(template.query_schema),
            multi_event_ids=(None if multi_shape is None else scat('multi_event_ids', np.uint64)),
            multi_event_ticks=(None if multi_shape is None else scat('multi_event_ticks', np.int64)),
            recalled_token_block=(None if multi_shape is None else scat('recalled_token_block', np.float32)),
        )
        merged_weights = np.concatenate(weights)[order].copy()

    causal_parts = [part.policy_causal_trace for part in parts]
    if all(value is None for value in causal_parts):
        merged_causal = None
    else:
        if any(value is None for value in causal_parts):
            raise ValueError("subject_vm pending causal-trace presence differs across row groups")
        ticks = {int(value.tick) for value in causal_parts if value is not None}
        if len(ticks) != 1:
            raise ValueError("subject_vm pending causal-trace ticks differ")
        def pcat(name: str) -> np.ndarray:
            return np.concatenate([np.asarray(getattr(value, name)) for value in causal_parts if value is not None], axis=0)[order].copy()
        merged_causal = SubjectVMPolicyCausalTraceBatch(
            tick=ticks.pop(), rows=target_rows.copy(), node_execution_rank=pcat('node_execution_rank'),
            node_local_derivative=pcat('node_local_derivative'), edge_transmitted=pcat('edge_transmitted'),
            edge_gate_derivative=pcat('edge_gate_derivative'), edge_source_derivative=pcat('edge_source_derivative'),
            output_clip_derivative=pcat('output_clip_derivative'),
        )

    return SubjectVMPendingActivationMetadata(
        rows=target_rows.copy(),
        objective_item_ids=_merge_optional_event_ids(
            [part.objective_item_ids for part in parts], parts, order
        ),
        thought_tokens=merged_tokens,
        address_keys=_merge_optional_array([part.address_keys for part in parts], order),
        target_candidates=merged_candidates, recall_selection=merged_selection,
        recall_parent_weights=merged_weights,
        previous_internal_event_ids=_merge_optional_event_ids(
            [part.previous_internal_event_ids for part in parts], parts, order
        ),
        causal_evidence_event_ids=_merge_optional_event_ids(
            [part.causal_evidence_event_ids for part in parts], parts, order
        ),
        policy_causal_trace=merged_causal,
    )



@dataclass(frozen=True)
class SubjectVMDeviceContract:
    schema: str
    host_authoritative: bool
    device_allocation: bool
    device_sync: bool
    consumes_random_numbers: bool
    affects_action_or_cost: bool
    supported_execution_backends: tuple[str, ...]


HOST_AUTHORITATIVE_SUBJECT_VM_BACKENDS = (
    "cpu",
    "cpu-fallback-no-gpu",
    "gpu-strict-reference",
    "gpu-hybrid-accelerated",
)


STAGE1_DEVICE_CONTRACT = SubjectVMDeviceContract(
    schema="subject-vm-stage1-host-inert-device-contract-v1",
    host_authoritative=True,
    device_allocation=False,
    device_sync=False,
    consumes_random_numbers=False,
    affects_action_or_cost=False,
    supported_execution_backends=(
        "cpu",
        "cpu-fallback-no-gpu",
        "gpu-strict-reference",
        "gpu-hybrid-accelerated",
    ),
)

STAGE2_DEVICE_CONTRACT = SubjectVMDeviceContract(
    schema="subject-vm-stage2-cpu-reference-device-contract-v1",
    host_authoritative=True,
    device_allocation=False,
    device_sync=False,
    consumes_random_numbers=False,
    affects_action_or_cost=True,
    supported_execution_backends=HOST_AUTHORITATIVE_SUBJECT_VM_BACKENDS,
)

STAGE3_DEVICE_CONTRACT = SubjectVMDeviceContract(
    schema="subject-vm-stage3-token-trace-cpu-reference-contract-v1",
    host_authoritative=True,
    device_allocation=False,
    device_sync=False,
    consumes_random_numbers=False,
    affects_action_or_cost=True,
    supported_execution_backends=HOST_AUTHORITATIVE_SUBJECT_VM_BACKENDS,
)

STAGE3B_DEVICE_CONTRACT = SubjectVMDeviceContract(
    schema="subject-vm-stage3b-local-eligibility-cpu-reference-contract-v1",
    host_authoritative=True,
    device_allocation=False,
    device_sync=False,
    consumes_random_numbers=False,
    affects_action_or_cost=True,
    supported_execution_backends=HOST_AUTHORITATIVE_SUBJECT_VM_BACKENDS,
)

STAGE3B2_DEVICE_CONTRACT = SubjectVMDeviceContract(
    schema="subject-vm-stage3b2-delayed-association-cpu-reference-contract-v1",
    host_authoritative=True,
    device_allocation=False,
    device_sync=False,
    consumes_random_numbers=False,
    affects_action_or_cost=True,
    supported_execution_backends=HOST_AUTHORITATIVE_SUBJECT_VM_BACKENDS,
)

STAGE3B3_DEVICE_CONTRACT = SubjectVMDeviceContract(
    schema="subject-vm-stage3b3-modulation-proposal-cpu-reference-contract-v1",
    host_authoritative=True,
    device_allocation=False,
    device_sync=False,
    consumes_random_numbers=False,
    affects_action_or_cost=True,
    supported_execution_backends=HOST_AUTHORITATIVE_SUBJECT_VM_BACKENDS,
)

STAGE3C1_DEVICE_CONTRACT = SubjectVMDeviceContract(
    schema="subject-vm-stage3c1-target-binding-cpu-reference-contract-v1",
    host_authoritative=True,
    device_allocation=False,
    device_sync=False,
    consumes_random_numbers=False,
    affects_action_or_cost=True,
    supported_execution_backends=HOST_AUTHORITATIVE_SUBJECT_VM_BACKENDS,
)

STAGE3C2_DEVICE_CONTRACT = SubjectVMDeviceContract(
    schema="subject-vm-stage3c2-update-safety-proposal-cpu-reference-contract-v1",
    host_authoritative=True,
    device_allocation=False,
    device_sync=False,
    consumes_random_numbers=False,
    affects_action_or_cost=True,
    supported_execution_backends=HOST_AUTHORITATIVE_SUBJECT_VM_BACKENDS,
)

STAGE3C3_DEVICE_CONTRACT = SubjectVMDeviceContract(
    schema="subject-vm-stage3c3-shadow-transaction-cpu-reference-contract-v1",
    host_authoritative=True,
    device_allocation=False,
    device_sync=False,
    consumes_random_numbers=False,
    affects_action_or_cost=True,
    supported_execution_backends=HOST_AUTHORITATIVE_SUBJECT_VM_BACKENDS,
)


STAGE3C4_DEVICE_CONTRACT = SubjectVMDeviceContract(
    schema="subject-vm-stage3c4-guarded-live-write-cpu-reference-contract-v1",
    host_authoritative=True,
    device_allocation=False,
    device_sync=False,
    consumes_random_numbers=False,
    affects_action_or_cost=True,
    supported_execution_backends=HOST_AUTHORITATIVE_SUBJECT_VM_BACKENDS,
)


STAGE3C5_DEVICE_CONTRACT = SubjectVMDeviceContract(
    schema="subject-vm-stage3c5-objective-evaluation-cpu-reference-contract-v1",
    host_authoritative=True,
    device_allocation=False,
    device_sync=False,
    consumes_random_numbers=False,
    affects_action_or_cost=True,
    supported_execution_backends=HOST_AUTHORITATIVE_SUBJECT_VM_BACKENDS,
)


@dataclass
class SubjectVMActivationAccounting:
    activation_calls: int = 0
    structural_node_units: int = 0
    structural_edge_units: int = 0
    node_execution_units: int = 0
    edge_transmission_units: int = 0
    cross_region_transmission_units: int = 0
    output_contribution_units: int = 0
    token_contribution_units: int = 0
    recall_ingress_contribution_units: int = 0
    feedback_ingress_contribution_units: int = 0
    last_activation_tick: int = -1

    def record(self, result: SubjectVMActivationResult) -> None:
        usage = result.usage
        self.activation_calls += 1
        self.structural_node_units += usage.structural_nodes
        self.structural_edge_units += usage.structural_edges
        self.node_execution_units += usage.executed_nodes
        self.edge_transmission_units += usage.transmitted_edges
        self.cross_region_transmission_units += usage.cross_region_transmissions
        self.output_contribution_units += usage.output_contributions
        self.token_contribution_units += usage.token_contributions
        self.recall_ingress_contribution_units += usage.recall_ingress_contributions
        self.feedback_ingress_contribution_units += usage.feedback_ingress_contributions
        self.last_activation_tick = usage.tick


@dataclass
class SubjectVMEligibilityAccounting:
    activation_calls: int = 0
    decay_calls: int = 0
    decayed_node_units: int = 0
    decayed_edge_units: int = 0
    decayed_policy_node_units: int = 0
    decayed_policy_edge_units: int = 0
    expired_node_units: int = 0
    expired_edge_units: int = 0
    expired_policy_node_units: int = 0
    expired_policy_edge_units: int = 0
    node_mark_units: int = 0
    edge_mark_units: int = 0
    last_eligibility_tick: int = -1

    def record(self, usage: SubjectVMLocalEligibilityUsage) -> None:
        self.activation_calls += 1
        self.decay_calls += int(usage.decay_calls)
        self.decayed_node_units += int(usage.decayed_nodes)
        self.decayed_edge_units += int(usage.decayed_edges)
        self.decayed_policy_node_units += int(usage.decayed_policy_nodes)
        self.decayed_policy_edge_units += int(usage.decayed_policy_edges)
        self.expired_node_units += int(usage.expired_nodes)
        self.expired_edge_units += int(usage.expired_edges)
        self.expired_policy_node_units += int(usage.expired_policy_nodes)
        self.expired_policy_edge_units += int(usage.expired_policy_edges)
        self.node_mark_units += int(usage.node_marks)
        self.edge_mark_units += int(usage.edge_marks)
        self.last_eligibility_tick = int(usage.tick)


class SubjectVMRuntime:
    """No-op when disabled; graph, token-ring and lifecycle owner when enabled."""

    def __init__(
        self,
        cfg: SubjectVMConfig,
        entity_capacity: int,
        storage: SubjectVMStorage | None = None,
        *,
        genome_organization: SubjectVMGenomeOrganization | None = None,
        trace_storage: SubjectVMTraceStorage | None = None,
        thought_event_arena: SubjectVMThoughtEventArena | None = None,
        live_write_ledger: SubjectVMLiveWriteLedger | None = None,
        evaluation_ledger: SubjectVMEvaluationLedger | None = None,
        interaction_event_reception_owner: SubjectVMInteractionEventReceptionOwner | None = None,
        prediction_owner: SubjectVMPredictionOwner | None = None,
        carried_recall_request: SubjectVMCarriedRecallRequest | None = None,
        entity_relation_working_set_owner: SubjectVMEntityRelationWorkingSetOwner
        | None = None,
        restore_mode: str = "initialized",
        activation_accounting: SubjectVMActivationAccounting | None = None,
        trace_accounting: SubjectVMTraceAccounting | None = None,
        thought_event_accounting: SubjectVMThoughtEventAccounting | None = None,
        thought_event_recall_accounting: SubjectVMThoughtEventRecallAccounting | None = None,
        evidence_lifecycle_accounting: SubjectVMRecallEvidenceLifecycleAccounting | None = None,
        recall_carry_serial: int = 0,
        eligibility_accounting: SubjectVMEligibilityAccounting | None = None,
        founder_initialization_accounting: SubjectVMFounderInitializationAccounting | None = None,
        topology_evolution_accounting: SubjectVMTopologyEvolutionAccounting | None = None,
        recombination_accounting: SubjectVMRecombinationAccounting | None = None,
        node_local_mutation_linkage_accounting: SubjectVMNodeLocalMutationLinkageAccounting | None = None,
        feedback_ingress_accounting: SubjectVMFeedbackIngressAccounting | None = None,
        feedback_plasticity_accounting: SubjectVMFeedbackPlasticityAccounting | None = None,
        signal_projection_accounting: SubjectVMSignalProjectionAccounting | None = None,
        epistemic_readback_accounting: SubjectVMEpistemicReadbackAccounting | None = None,
        signal_target_projection_accounting: SubjectVMSignalTargetProjectionAccounting | None = None,
        structured_operation_field_readout_accounting: SubjectVMStructuredOperationFieldReadoutAccounting | None = None,
        prediction_accounting: SubjectVMPredictionAccounting | None = None,
        staged_candidate_residuals: SubjectVMCandidateResidualBatch | None = None,
        last_staged_candidate_residuals: SubjectVMCandidateResidualBatch | None = None,
        staged_emission_carriers: SubjectVMEmissionCreditSnapshotBatch | None = None,
        emission_credit_scheduling_accounting: dict[str, int] | None = None,
        emission_carrier_accounting: dict[str, int] | None = None,
        emission_carrier_lifecycle_accounting: dict[str, int] | None = None,
        emission_carrier_lifecycle_serial: int = 0,
        staged_emission_carrier_lifecycle: SubjectVMEmissionCreditCarrierBatch | None = None,
    ) -> None:
        self.cfg = cfg
        self.entity_capacity = int(entity_capacity)
        self.storage = storage
        self.genome_organization = genome_organization
        self.trace_storage = trace_storage
        self.thought_event_arena = thought_event_arena
        self.live_write_ledger = live_write_ledger
        self.evaluation_ledger = evaluation_ledger
        self.interaction_event_reception_owner = interaction_event_reception_owner
        self.prediction_owner = prediction_owner
        self.carried_recall_request = carried_recall_request
        self.recall_carry_serial = int(recall_carry_serial)
        if self.recall_carry_serial < 0:
            raise ValueError("subject_vm recall carry serial must be non-negative")
        self.entity_relation_working_set_owner = entity_relation_working_set_owner
        self.restore_mode = str(restore_mode)
        self._staged_candidate_residuals = (
            None if staged_candidate_residuals is None else staged_candidate_residuals.normalized()
        )
        self.last_staged_candidate_residuals = (
            None
            if last_staged_candidate_residuals is None
            else last_staged_candidate_residuals.normalized()
        )
        self._staged_emission_carriers = (
            None
            if staged_emission_carriers is None
            else staged_emission_carriers.normalized()
        )
        self.emission_credit_scheduling_accounting: dict[str, int] = {
            key: int((emission_credit_scheduling_accounting or {}).get(key, default))
            for key, default in _EMISSION_CREDIT_SCHEDULING_ACCOUNTING_DEFAULTS.items()
        }
        # Observer-only accounting for the E3/E5 carrier lifecycle.  These
        # counters are deliberately separate from ordinary feedback
        # plasticity updates; an updated node/edge is not evidence that an
        # emission carrier was staged or consumed.
        self.emission_carrier_accounting: dict[str, int] = {
            key: int((emission_carrier_accounting or {}).get(key, default))
            for key, default in _EMISSION_CARRIER_ACCOUNTING_DEFAULTS.items()
        }
        self.emission_carrier_lifecycle_accounting: dict[str, int] = {
            key: int(
                (emission_carrier_lifecycle_accounting or {}).get(key, default)
            )
            for key, default in _EMISSION_CARRIER_LIFECYCLE_ACCOUNTING_DEFAULTS.items()
        }
        self.emission_carrier_lifecycle_serial = int(emission_carrier_lifecycle_serial)
        if self.emission_carrier_lifecycle_serial < 0:
            raise ValueError("subject_vm emission carrier lifecycle serial must be non-negative")
        self.last_emitted_action_candidates: SubjectVMActionCandidateBatch | None = None
        self.last_candidate_route_accounting = None
        self.last_emission_credit_snapshots = None
        self.last_multi_evidence_results = None
        self.last_multi_evidence_token_block = None
        self.trajectory_recorder: SubjectVMTrajectoryRecorder | None = None
        self.last_trajectory_steps: list[SubjectVMTrajectoryStep] = []
        self._staged_emission_carrier_lifecycle = (
            None
            if staged_emission_carrier_lifecycle is None
            else staged_emission_carrier_lifecycle.normalized()
        )
        self.activation_accounting = (
            activation_accounting or SubjectVMActivationAccounting()
        )
        self.trace_accounting = trace_accounting or SubjectVMTraceAccounting()
        self.thought_event_accounting = (
            thought_event_accounting or SubjectVMThoughtEventAccounting()
        )
        self.thought_event_recall_accounting = (
            thought_event_recall_accounting
            or SubjectVMThoughtEventRecallAccounting()
        )
        self.evidence_lifecycle_accounting = (
            evidence_lifecycle_accounting
            or SubjectVMRecallEvidenceLifecycleAccounting()
        )
        self.eligibility_accounting = (
            eligibility_accounting or SubjectVMEligibilityAccounting()
        )
        self.founder_initialization_accounting = (
            founder_initialization_accounting
            or SubjectVMFounderInitializationAccounting()
        )
        self.topology_evolution_accounting = (
            topology_evolution_accounting or SubjectVMTopologyEvolutionAccounting()
        )
        self.recombination_accounting = (
            recombination_accounting or SubjectVMRecombinationAccounting()
        )
        self.node_local_mutation_linkage_accounting = (
            node_local_mutation_linkage_accounting
            or SubjectVMNodeLocalMutationLinkageAccounting()
        )
        self.feedback_ingress_accounting = (
            feedback_ingress_accounting or SubjectVMFeedbackIngressAccounting()
        )
        self.feedback_plasticity_accounting = (
            feedback_plasticity_accounting or SubjectVMFeedbackPlasticityAccounting()
        )
        self.signal_projection_accounting = (
            signal_projection_accounting or SubjectVMSignalProjectionAccounting()
        )
        self.epistemic_readback_accounting = (
            epistemic_readback_accounting or SubjectVMEpistemicReadbackAccounting()
        )
        self.signal_target_projection_accounting = (
            signal_target_projection_accounting or SubjectVMSignalTargetProjectionAccounting()
        )
        self.structured_operation_field_readout_accounting = (
            structured_operation_field_readout_accounting
            or SubjectVMStructuredOperationFieldReadoutAccounting()
        )
        self.prediction_accounting = prediction_accounting or SubjectVMPredictionAccounting()
        self.last_signal_target_projection_batch: SubjectVMSignalTargetProjectionBatch | None = None
        self.last_prediction_settlement_batch: SubjectVMPredictionSettlementBatch | None = None
        self._pending_thought_tokens: SubjectVMThoughtTokenBatch | None = None
        self._pending_thought_event_address_keys: np.ndarray | None = None
        self._pending_target_candidates: SubjectVMTargetCandidateBatch | None = None
        self._pending_thought_event_recall: tuple[
            SubjectVMThoughtEventRecallSelectionBatch, np.ndarray
        ] | None = None
        self._pending_objective_item_ids: np.ndarray | None = None
        self._pending_previous_internal_event_ids: np.ndarray | None = None
        self._pending_causal_evidence_event_ids: np.ndarray | None = None
        self.last_recall_physical_cost_batch: SubjectVMRecallPhysicalCostBatch | None = None
        self.last_epistemic_readback_physical_cost_batch: (
            SubjectVMEpistemicReadbackPhysicalCostBatch | None
        ) = None
        self.last_thought_event_recall_selection: SubjectVMThoughtEventRecallSelectionBatch | None = None
        self.last_emitted_cognition_operation: SubjectVMCognitionOperationBatch | None = None
        self.last_emitted_thought_event_recall_request: SubjectVMThoughtEventRecallRequest | None = None
        self.last_emitted_thought_event_recall_rows: np.ndarray | None = None
        self.last_consumed_carried_recall_request: SubjectVMThoughtEventRecallRequest | None = None
        self.last_normalized_thought_event_recall_request: SubjectVMThoughtEventRecallRequest | None = None
        self.last_normalized_thought_event_recall_rows: np.ndarray | None = None
        self.last_cognitive_microstep_trace: dict[str, object] | None = None
        self.last_topology_physical_cost_batch: SubjectVMTopologyPhysicalCostBatch | None = None
        self.last_feedback_physical_cost_batch: SubjectVMFeedbackPhysicalCostBatch | None = None
        self.last_feedback_plasticity_batch: SubjectVMFeedbackPlasticityBatch | None = None
        self.last_policy_decision_eligibility_batch: (
            SubjectVMPolicyDecisionEligibilityBatch | None
        ) = None
        self.last_structured_operation_field_readout_batch: (
            SubjectVMStructuredOperationFieldReadoutBatch | None
        ) = None
        self.last_structured_operation_field_target_eligibility_batch: (
            SubjectVMPolicyNodeStateAdjointEligibilityBatch | None
        ) = None
        self.last_structured_operation_field_argument_eligibility_batch: (
            SubjectVMPolicyNodeStateAdjointEligibilityBatch | None
        ) = None
        self.last_structured_operation_field_working_set: (
            SubjectVMEntityRelationWorkingSetView | None
        ) = None
        self.last_canonical_decision_causal_ancestry_batch: (
            SubjectVMCanonicalDecisionCausalAncestryBatch | None
        ) = None
        self._pending_policy_causal_trace: SubjectVMPolicyCausalTraceBatch | None = None
        self.last_association_physical_cost_batch: (
            SubjectVMAssociationPhysicalCostBatch | None
        ) = None
        if cfg.enabled != (storage is not None):
            raise ValueError("subject_vm runtime enabled/storage state disagrees")
        if cfg.genome_organization.enabled != (genome_organization is not None):
            raise ValueError("subject_vm genome organization configuration/sidecar disagrees")
        if genome_organization is not None:
            if storage is None:
                raise ValueError("subject_vm genome organization requires graph storage")
            genome_organization.validate_against_storage(storage)
        if cfg.trace_enabled != (trace_storage is not None):
            raise ValueError("subject_vm runtime trace configuration/storage disagrees")
        if cfg.thought_event_enabled != (thought_event_arena is not None):
            raise ValueError(
                "subject_vm runtime ThoughtEvent configuration/arena disagrees"
            )
        if cfg.live_write_configured != (live_write_ledger is not None):
            raise ValueError("subject_vm runtime live-write configuration/ledger disagrees")
        if cfg.evaluation_enabled != (evaluation_ledger is not None):
            raise ValueError("subject_vm runtime evaluation configuration/ledger disagrees")
        if cfg.interaction_event_reception.enabled != (interaction_event_reception_owner is not None):
            raise ValueError("subject_vm interaction-event reception configuration/owner disagrees")
        if cfg.prediction.enabled != (prediction_owner is not None):
            raise ValueError("subject_vm prediction configuration/owner disagrees")
        if cfg.entity_relation_working_set_enabled != (
            entity_relation_working_set_owner is not None
        ):
            raise ValueError(
                "subject_vm entity/relation working-set configuration/owner disagrees"
            )

    @classmethod
    def initialize(
        cls,
        cfg: SubjectVMConfig,
        *,
        entity_capacity: int,
        active_rows: np.ndarray,
        entity_ids: np.ndarray,
        subject_ids: np.ndarray,
        run_seed: int | None = None,
    ) -> "SubjectVMRuntime":
        if not cfg.enabled:
            return cls(cfg, entity_capacity, None, restore_mode="disabled")
        storage = SubjectVMStorage(cfg, entity_capacity)
        rows = np.asarray(active_rows, dtype=np.int32)
        storage.initialize_rows(rows, entity_ids[rows], subject_ids[rows])
        founder_initialization_accounting = SubjectVMFounderInitializationAccounting()
        if cfg.founder_initialization.enabled:
            if run_seed is None:
                raise ValueError("enabled SubjectVM founder initialization requires explicit run_seed")
            founder_initialization_accounting = initialize_founder_structures(
                storage,
                rows=rows,
                entity_ids=entity_ids[rows],
                subject_ids=subject_ids[rows],
                run_seed=int(run_seed),
            )
        genome_organization = (
            SubjectVMGenomeOrganization(
                cfg.genome_organization, entity_capacity=entity_capacity,
                node_capacity=storage.node_capacity, edge_capacity=storage.edge_capacity,
            )
            if cfg.genome_organization.enabled
            else None
        )
        if genome_organization is not None:
            genome_organization.initialize_rows(rows, storage)
        trace_storage = (
            SubjectVMTraceStorage(cfg, entity_capacity) if cfg.trace_enabled else None
        )
        if trace_storage is not None:
            trace_storage.initialize_rows(rows)
        thought_event_arena = (
            SubjectVMThoughtEventArena(cfg, entity_capacity)
            if cfg.thought_event_enabled
            else None
        )
        if thought_event_arena is not None:
            thought_event_arena.initialize_rows(rows)
        live_write_ledger = (
            SubjectVMLiveWriteLedger(cfg.live_write, entity_capacity)
            if cfg.live_write_configured else None
        )
        if live_write_ledger is not None:
            live_write_ledger.initialize_rows(rows)
        evaluation_ledger = (
            SubjectVMEvaluationLedger(cfg.evaluation, entity_capacity)
            if cfg.evaluation_enabled else None
        )
        if evaluation_ledger is not None:
            evaluation_ledger.initialize_rows(rows)
        interaction_event_reception_owner = (
            SubjectVMInteractionEventReceptionOwner(
                capacity_per_subject=cfg.interaction_event_reception.capacity_per_subject,
                retention_ticks=cfg.interaction_event_reception.retention_ticks,
            )
            if cfg.interaction_event_reception.enabled
            else None
        )
        prediction_owner = SubjectVMPredictionOwner(entity_capacity, storage.edge_capacity) if cfg.prediction.enabled else None
        if prediction_owner is not None:
            prediction_owner.initialize_rows(rows, entity_ids[rows], subject_ids[rows])
        entity_relation_working_set_owner = (
            SubjectVMEntityRelationWorkingSetOwner(
                entity_capacity=int(cfg.activation.entity_reference_capacity),
                relation_capacity=int(cfg.activation.relation_reference_capacity),
                retention_ticks=int(cfg.activation.reference_retention_ticks),
                row_capacity=entity_capacity,
                objective_item_capacity=(
                    int(cfg.activation.objective_item_capacity)
                    if subject_vm_objective_item_input_enabled(cfg.activation)
                    else 0
                ),
            )
            if cfg.entity_relation_working_set_enabled
            else None
        )
        if entity_relation_working_set_owner is not None:
            entity_relation_working_set_owner.initialize_rows(
                rows, entity_ids[rows], subject_ids[rows]
            )
        mode = (
            "initialized-stage3c5-empty"
            if cfg.evaluation_enabled
            else "initialized-stage3c4-empty"
            if cfg.live_write_configured
            else "initialized-stage3c3-empty"
            if cfg.transaction_enabled
            else "initialized-stage3c2-empty"
            if cfg.update_safety_enabled
            else "initialized-stage3c1-empty"
            if cfg.target_binding_enabled
            else "initialized-stage3b3-empty"
            if cfg.modulation_enabled
            else "initialized-stage3b2-empty"
            if cfg.association_enabled
            else "initialized-stage3b-empty"
            if cfg.eligibility_enabled
            else "initialized-stage3-empty"
            if cfg.trace_enabled
            else ("initialized-stage2-empty" if cfg.activation_enabled else "initialized-empty")
        )
        result = cls(
            cfg,
            entity_capacity,
            storage,
            genome_organization=genome_organization,
            trace_storage=trace_storage,
            thought_event_arena=thought_event_arena,
            live_write_ledger=live_write_ledger,
            evaluation_ledger=evaluation_ledger,
            interaction_event_reception_owner=interaction_event_reception_owner,
            prediction_owner=prediction_owner,
            entity_relation_working_set_owner=entity_relation_working_set_owner,
            restore_mode=mode,
            founder_initialization_accounting=founder_initialization_accounting,
        )
        return result

    @property
    def enabled(self) -> bool:
        return self.storage is not None

    @property
    def activation_enabled(self) -> bool:
        return self.cfg.activation_enabled

    @property
    def entity_relation_working_set_enabled(self) -> bool:
        return self.entity_relation_working_set_owner is not None

    def stage_candidate_residuals(self, batch: SubjectVMCandidateResidualBatch) -> None:
        """Stage one one-shot pre-mask residual batch for the next activation."""

        if not subject_vm_candidate_residual_ingress_enabled(self.cfg.feedback_ingress):
            raise ValueError(
                "staging candidate residuals requires the R3 candidate_residual_schema"
            )
        normalized = batch.normalized()
        capacity = int(self.entity_capacity)
        if normalized.rows.size and int(np.max(normalized.rows)) >= capacity:
            raise ValueError("staged candidate residual rows exceed entity capacity")
        self._staged_candidate_residuals = normalized
        self.last_staged_candidate_residuals = normalized

    def stage_candidate_residuals_for_rows(
        self,
        rows: np.ndarray,
        batch: SubjectVMCandidateResidualBatch,
    ) -> None:
        """Stage candidate residuals on the exact next activation row set.

        Candidate emissions are sparse: only rows that emitted a candidate have
        a residual record.  Feedback ingress, however, is row-aligned with the
        complete activation cohort.  This helper expands the sparse result to
        that cohort without dense-row reindexing and leaves absent rows as
        neutral zero facts.  A candidate from a stale/foreign row is ignored,
        which preserves the existing fail-closed lifecycle contract.
        """

        activation_rows = np.asarray(rows, dtype=np.int32)
        if activation_rows.ndim != 1 or np.unique(activation_rows).size != activation_rows.size:
            raise ValueError("candidate residual activation rows must be unique")
        normalized = batch.normalized()
        candidate_rows = np.asarray(normalized.rows, dtype=np.int32)
        row_positions = {
            int(row): index for index, row in enumerate(activation_rows.tolist())
        }
        width = int(np.asarray(normalized.argument_coordinates).shape[1])
        count = int(activation_rows.size)
        present = np.zeros(count, dtype=bool)
        feasible = np.zeros(count, dtype=bool)
        residuals = np.zeros(count, dtype=np.float32)
        identity_bound = np.zeros(count, dtype=bool)
        action_ids = np.zeros(count, dtype=np.int16)
        entity_slots = np.full(count, -1, dtype=np.int16)
        entity_ids = np.zeros(count, dtype=np.uint64)
        ordinals = np.zeros(count, dtype=np.int32)
        objective_item_parent_ids = np.zeros(count, dtype=np.uint64)
        argument_coordinates = np.full((count, width), -1, dtype=np.int16)
        argument_values = np.zeros((count, width), dtype=np.float32)
        relation_slots = np.full(count, -1, dtype=np.int16)
        relation_event_ids = np.zeros(count, dtype=np.uint64)
        relation_source_ids = np.zeros(count, dtype=np.uint64)
        relation_target_ids = np.zeros(count, dtype=np.uint64)
        relation_source_subject_ids = np.zeros(count, dtype=np.uint64)
        relation_target_subject_ids = np.zeros(count, dtype=np.uint64)
        for source_index, row in enumerate(candidate_rows.tolist()):
            destination = row_positions.get(int(row))
            if destination is None:
                continue
            present[destination] = bool(normalized.present[source_index])
            feasible[destination] = bool(normalized.feasible[source_index])
            residuals[destination] = np.float32(normalized.residuals[source_index])
            identity_bound[destination] = bool(normalized.identity_bound[source_index])
            action_ids[destination] = np.int16(normalized.action_ids[source_index])
            entity_slots[destination] = np.int16(
                normalized.entity_reference_slots[source_index]
            )
            entity_ids[destination] = np.uint64(
                normalized.entity_reference_entity_ids[source_index]
            )
            ordinals[destination] = np.int32(normalized.cognition_ordinals[source_index])
            objective_item_parent_ids[destination] = np.uint64(
                normalized.objective_item_parent_ids[source_index]
            )
            argument_coordinates[destination] = np.asarray(
                normalized.argument_coordinates[source_index], dtype=np.int16
            )
            argument_values[destination] = np.asarray(
                normalized.argument_values[source_index], dtype=np.float32
            )
            relation_slots[destination] = np.int16(
                normalized.relation_reference_slots[source_index]
            )
            relation_event_ids[destination] = np.uint64(
                normalized.relation_reference_event_ids[source_index]
            )
            relation_source_ids[destination] = np.uint64(
                normalized.relation_source_entity_ids[source_index]
            )
            relation_target_ids[destination] = np.uint64(
                normalized.relation_target_entity_ids[source_index]
            )
            relation_source_subject_ids[destination] = np.uint64(
                normalized.relation_source_subject_ids[source_index]
            )
            relation_target_subject_ids[destination] = np.uint64(
                normalized.relation_target_subject_ids[source_index]
            )
        self.stage_candidate_residuals(
            SubjectVMCandidateResidualBatch(
                schema=SUBJECT_VM_ACTION_CANDIDATE_SCHEMA,
                rows=activation_rows.copy(),
                present=present,
                feasible=feasible,
                residuals=residuals,
                identity_bound=identity_bound,
                action_ids=action_ids,
                entity_reference_slots=entity_slots,
                cognition_ordinals=ordinals,
                entity_reference_entity_ids=entity_ids,
                argument_coordinates=argument_coordinates,
                argument_values=argument_values,
                objective_item_parent_ids=objective_item_parent_ids,
                relation_reference_slots=relation_slots,
                relation_reference_event_ids=relation_event_ids,
                relation_source_entity_ids=relation_source_ids,
                relation_target_entity_ids=relation_target_ids,
                relation_source_subject_ids=relation_source_subject_ids,
                relation_target_subject_ids=relation_target_subject_ids,
            )
        )

    def select_multi_evidence_results(self, rows, *, tick):
        """R4 subslice 3: build the widened recall token block for K results.

        Returns (results_by_row, token_block) where token_block has width
        K * token_width and row r's slot j holds the raw token of the j-th
        newest strict-prior result (zero-padded when fewer than K exist).
        Disabled (K=0) yields (None, None).
        """

        k = int(getattr(self.cfg.thought_event.recall, "multi_evidence_max_results", 0))
        if k <= 0:
            return None, None
        arena = self.thought_event_arena
        token_width = int(arena.token_width)
        rows_arr = np.asarray(rows, dtype=np.int32)
        block = np.zeros((rows_arr.size, k * token_width), dtype=np.float32)
        results_by_row = {}
        for index, row in enumerate(rows_arr.tolist()):
            results = arena.select_multi_evidence_events(row, tick=int(tick), k=k)
            results_by_row[row] = [
                (eid, etick) for eid, etick, _slot in results
            ]
            for j, (_eid, _etick, slot) in enumerate(results):
                start = j * token_width
                block[index, start : start + token_width] = arena.token[row, slot]
        self.last_multi_evidence_results = results_by_row
        self.last_multi_evidence_token_block = block
        return results_by_row, block

    def stage_emission_carriers(self, batch) -> None:
        """Stage one E3 snapshot batch for gated consumption on the next activation."""

        if self.emission_carrier_lifecycle_enabled:
            raise ValueError(
                "legacy emission carrier staging is incompatible with lifecycle schema"
            )
        if not self.cfg.feedback_plasticity.emission_carrier_consumption_enabled:
            raise ValueError("staging emission carriers requires emission_carrier_consumption_enabled")
        normalized = batch.normalized()
        self._staged_emission_carriers = normalized
        self.emission_carrier_accounting["staged_batches"] += 1
        self.emission_carrier_accounting["staged_rows"] += int(normalized.size)

    @property
    def emission_carrier_lifecycle_enabled(self) -> bool:
        return (
            self.cfg.feedback_plasticity.emission_carrier_lifecycle_schema
            == SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA
        )

    def _drop_emission_carrier_lifecycle(self, reason: str) -> None:
        """Drop one pending lifecycle envelope without exposing its carriers."""

        if self._staged_emission_carrier_lifecycle is None:
            return
        key = {
            "same_tick": "same_tick_drops",
            "expired": "expired_drops",
            "out_of_order": "out_of_order_drops",
            "row_drift": "row_drift_drops",
            "ordinal_drift": "ordinal_drift_drops",
            "owner_drift": "owner_drift_drops",
            "remap": "remap_drops",
        }.get(reason)
        if key is not None:
            self.emission_carrier_lifecycle_accounting[key] += 1
        self._staged_emission_carrier_lifecycle = None

    def stage_emission_carrier_lifecycle(
        self,
        carrier: SubjectVMEmissionCreditCarrierBatch,
    ) -> bool:
        """Stage one bounded, explicitly matched E6 carrier envelope.

        Lifecycle staging is a default-off contract separate from the legacy
        single-slot snapshot route.  A pending envelope is never overwritten;
        callers must treat ``False`` as a fail-closed overflow and must not
        apply a settlement credit for that envelope.
        """

        if not self.emission_carrier_lifecycle_enabled:
            raise ValueError(
                "staging emission carrier lifecycle requires its approved schema"
            )
        normalized = carrier.normalized()
        if self._staged_emission_carrier_lifecycle is not None:
            self.emission_carrier_lifecycle_accounting["overflow_drops"] += 1
            return False
        if int(normalized.serial) <= int(self.emission_carrier_lifecycle_serial):
            self.emission_carrier_lifecycle_accounting["invalid_serial_drops"] += 1
            return False
        self._staged_emission_carrier_lifecycle = normalized
        self.emission_carrier_lifecycle_serial = max(
            self.emission_carrier_lifecycle_serial, int(normalized.serial)
        )
        self.emission_carrier_lifecycle_accounting["staged_batches"] += 1
        self.emission_carrier_lifecycle_accounting["staged_rows"] += int(
            normalized.matched_size
        )
        return True

    def _pending_emission_carrier_lifecycle_support(
        self,
        *,
        rows: np.ndarray,
        tick: int,
        cognition_ordinal: int,
    ) -> tuple[np.ndarray | None, np.ndarray | None]:
        """Validate and consume the new lifecycle envelope for one activation."""

        pending = self._staged_emission_carrier_lifecycle
        if pending is None:
            return None, None
        pending = pending.normalized()
        current_rows = np.asarray(rows, dtype=np.int32)
        if int(tick) == int(pending.staged_tick):
            self._drop_emission_carrier_lifecycle("same_tick")
            return None, None
        if int(tick) > int(pending.staged_tick) + 1:
            self._drop_emission_carrier_lifecycle("expired")
            return None, None
        if int(tick) < int(pending.staged_tick) + 1:
            self._drop_emission_carrier_lifecycle("out_of_order")
            return None, None
        snapshot = pending.snapshots
        if self.storage is None:
            self._drop_emission_carrier_lifecycle("owner_drift")
            return None, None
        # v0.283 per-row owner-subset consumption: natural multi-entity worlds
        # change the active row set almost every tick, so batch-set identity
        # dropped every envelope.  Identity is now evaluated per snapshot row.
        snap_rows = np.asarray(snapshot.rows, dtype=np.int32)
        position_by_row = {
            int(row): pos for pos, row in enumerate(current_rows.tolist())
        }
        node_capacity = int(np.asarray(snapshot.net_node_eligibility).shape[1])
        edge_gate = np.asarray(snapshot.net_edge_eligibility_gate)
        node_support = np.zeros(
            (current_rows.size, node_capacity), dtype=np.float32
        )
        edge_support = (
            np.zeros((current_rows.size, edge_gate.shape[1]), dtype=np.float32)
            if edge_gate.ndim == 2
            else None
        )
        matched_mask = pending.support_mask()
        consumed_rows = 0
        for index, storage_row in enumerate(snap_rows.tolist()):
            position = position_by_row.get(int(storage_row))
            if position is None:
                self.emission_carrier_lifecycle_accounting[
                    "absent_owner_row_drops"
                ] += 1
                continue
            owner_now = (
                int(self.storage.owner_entity_id[storage_row]),
                int(self.storage.owner_subject_id[storage_row]),
            )
            owner_pending = (
                int(pending.owner_entity_ids[index]),
                int(pending.owner_subject_ids[index]),
            )
            if owner_now != owner_pending:
                self.emission_carrier_lifecycle_accounting["remap_drops"] += 1
                continue
            mask = np.asarray(matched_mask[index], dtype=bool)
            if not bool(np.any(mask)):
                # Unmatched snapshot rows never carried settlement credit.
                continue
            consumed_rows += 1
            node_support[position] += (
                np.asarray(snapshot.net_node_eligibility, dtype=np.float32)[index]
                != 0.0
            ) * mask
            if edge_support is not None:
                edge_support[position] += (
                    np.asarray(snapshot.net_edge_eligibility_gate, dtype=np.float32)[
                        index
                    ]
                    != 0.0
                ) * mask
        if consumed_rows == 0:
            self.emission_carrier_lifecycle_accounting["all_rows_absent_drops"] += 1
            self._staged_emission_carrier_lifecycle = None
            return None, None
        self._staged_emission_carrier_lifecycle = None
        self.emission_carrier_lifecycle_accounting["consumed_batches"] += 1
        self.emission_carrier_lifecycle_accounting["consumed_rows"] += int(
            consumed_rows
        )
        return node_support, edge_support

    def clear_staged_candidate_residuals(self) -> None:
        self._staged_candidate_residuals = None
        self.last_staged_candidate_residuals = None

    def evaluate_action_candidates(
        self,
        candidates: SubjectVMActionCandidateBatch,
        *,
        supply: np.ndarray,
        demand: np.ndarray,
    ) -> SubjectVMCandidateResidualBatch:
        """Evaluate parameterized intents from objective facts without live writes."""

        if not subject_vm_candidate_residual_ingress_enabled(self.cfg.feedback_ingress):
            raise ValueError(
                "candidate evaluation requires the R3 candidate_residual_schema"
            )
        return evaluate_action_candidates(candidates, supply=supply, demand=demand)

    def refresh_entity_relation_working_set(
        self,
        *,
        rows: np.ndarray,
        owner_entity_ids: np.ndarray,
        owner_subject_ids: np.ndarray,
        owner_energy_ratio: np.ndarray,
        observed_entity_ids: np.ndarray,
        observed_energy_ratio: np.ndarray,
        observed_mask: np.ndarray,
        alive: np.ndarray,
        world_entity_ids: np.ndarray,
        world_subject_ids: np.ndarray,
        tick: int,
    ) -> SubjectVMEntityRelationWorkingSetView:
        """Refresh the opt-in value-neutral structural view for one world tick."""

        owner = self.entity_relation_working_set_owner
        if owner is None:
            raise RuntimeError("subject_vm entity/relation working set is not enabled")
        return owner.refresh_observations(
            rows=rows,
            owner_entity_ids=owner_entity_ids,
            owner_subject_ids=owner_subject_ids,
            owner_energy_ratio=owner_energy_ratio,
            observed_entity_ids=observed_entity_ids,
            observed_energy_ratio=observed_energy_ratio,
            observed_mask=observed_mask,
            alive=alive,
            world_entity_ids=world_entity_ids,
            world_subject_ids=world_subject_ids,
            tick=tick,
        )

    def record_relation_references(
        self,
        *,
        rows: np.ndarray,
        event_ids: np.ndarray,
        event_ticks: np.ndarray,
        source_entity_ids: np.ndarray,
        target_entity_ids: np.ndarray,
        present: np.ndarray,
        tick: int,
    ) -> None:
        """Record ordinary provenance-bound relation endpoints without inference."""

        owner = self.entity_relation_working_set_owner
        if owner is None:
            raise RuntimeError("subject_vm entity/relation working set is not enabled")
        owner.record_relation_references(
            rows=rows,
            event_ids=event_ids,
            event_ticks=event_ticks,
            source_entity_ids=source_entity_ids,
            target_entity_ids=target_entity_ids,
            present=present,
            tick=tick,
        )

    def record_entity_references(
        self,
        *,
        rows: np.ndarray,
        entity_ids: np.ndarray,
        subject_ids: np.ndarray,
        present: np.ndarray,
        alive: np.ndarray,
        world_entity_ids: np.ndarray,
        world_subject_ids: np.ndarray,
        tick: int,
    ) -> None:
        """Retain provenance-resolved identities without inventing facts."""

        owner = self.entity_relation_working_set_owner
        if owner is None:
            raise RuntimeError("subject_vm entity/relation working set is not enabled")
        owner.record_entity_references(
            rows=rows,
            entity_ids=entity_ids,
            subject_ids=subject_ids,
            present=present,
            alive=alive,
            world_entity_ids=world_entity_ids,
            world_subject_ids=world_subject_ids,
            tick=tick,
        )

    def record_candidate_references(
        self,
        *,
        rows: np.ndarray,
        target_entity_ids: np.ndarray,
        target_subject_ids: np.ndarray,
        present: np.ndarray,
        alive: np.ndarray,
        world_entity_ids: np.ndarray,
        world_subject_ids: np.ndarray,
        tick: int,
    ) -> None:
        """Retain graph candidate targets without selecting or ranking them."""

        owner = self.entity_relation_working_set_owner
        if owner is None:
            raise RuntimeError("subject_vm entity/relation working set is not enabled")
        owner.record_candidate_references(
            rows=rows,
            target_entity_ids=target_entity_ids,
            target_subject_ids=target_subject_ids,
            present=present,
            alive=alive,
            world_entity_ids=world_entity_ids,
            world_subject_ids=world_subject_ids,
            tick=tick,
        )

    def record_candidate_results(
        self,
        *,
        rows: np.ndarray,
        present: np.ndarray,
        feasible: np.ndarray,
        residuals: np.ndarray,
        action_ids: np.ndarray,
        entity_reference_slots: np.ndarray,
        entity_reference_entity_ids: np.ndarray,
        argument_coordinates: np.ndarray,
        argument_values: np.ndarray,
        cognition_ordinals: np.ndarray,
        tick: int,
    ) -> None:
        """Persist neutral candidate facts in the existing bounded owner."""

        owner = self.entity_relation_working_set_owner
        if owner is None:
            raise RuntimeError("subject_vm entity/relation working set is not enabled")
        if not subject_vm_candidate_result_input_enabled(self.cfg.activation):
            raise RuntimeError(
                "candidate-result persistence requires the opt-in result input schema"
            )
        owner.record_candidate_results(
            rows=rows,
            present=present,
            feasible=feasible,
            residuals=residuals,
            action_ids=action_ids,
            entity_reference_slots=entity_reference_slots,
            entity_reference_entity_ids=entity_reference_entity_ids,
            argument_coordinates=argument_coordinates,
            argument_values=argument_values,
            cognition_ordinals=cognition_ordinals,
            tick=tick,
        )

    def record_objective_items(
        self,
        *,
        rows: np.ndarray,
        item_ids: np.ndarray,
        parent_item_ids: np.ndarray,
        item_kinds: np.ndarray,
        target_entity_ids: np.ndarray,
        target_subject_ids: np.ndarray,
        present: np.ndarray,
        feasible: np.ndarray,
        residuals: np.ndarray,
        action_ids: np.ndarray,
        argument_coordinates: np.ndarray,
        argument_values: np.ndarray,
        cognition_ordinals: np.ndarray,
        alive: np.ndarray,
        world_entity_ids: np.ndarray,
        world_subject_ids: np.ndarray,
        tick: int,
        relation_reference_slots: np.ndarray | None = None,
        relation_reference_event_ids: np.ndarray | None = None,
    ) -> np.ndarray:
        """Persist generic neutral ObjectiveItems in the opt-in owner."""

        owner = self.entity_relation_working_set_owner
        if owner is None:
            raise RuntimeError("subject_vm entity/relation working set is not enabled")
        if not subject_vm_objective_item_input_enabled(self.cfg.activation):
            raise RuntimeError(
                "objective-item persistence requires the opt-in objective-item input schema"
            )
        return owner.record_objective_items(
            rows=rows,
            item_ids=item_ids,
            parent_item_ids=parent_item_ids,
            item_kinds=item_kinds,
            target_entity_ids=target_entity_ids,
            target_subject_ids=target_subject_ids,
            present=present,
            feasible=feasible,
            residuals=residuals,
            action_ids=action_ids,
            argument_coordinates=argument_coordinates,
            argument_values=argument_values,
            cognition_ordinals=cognition_ordinals,
            alive=alive,
            world_entity_ids=world_entity_ids,
            world_subject_ids=world_subject_ids,
            tick=tick,
            relation_reference_slots=relation_reference_slots,
            relation_reference_event_ids=relation_reference_event_ids,
        )

    def attach_pending_objective_item_ids(
        self, *, rows: np.ndarray, item_ids: np.ndarray
    ) -> None:
        """Attach owner-issued ObjectiveItem handles to the current pending activation."""

        if self._pending_thought_tokens is None:
            # Direct owner/adapter tests may exercise item persistence without
            # enabling ThoughtEvent commit.  The item remains unbound rather
            # than inventing a source event or retaining a partial handle.
            return
        normalized_rows = np.asarray(rows, dtype=np.int32)
        pending_rows = np.asarray(self._pending_thought_tokens.rows, dtype=np.int32)
        ids = np.asarray(item_ids, dtype=np.uint64)
        if normalized_rows.ndim != 1 or ids.shape != normalized_rows.shape:
            raise RuntimeError("subject_vm pending ObjectiveItem identities must align")
        positions = _positions_for_rows(pending_rows, normalized_rows)
        if self._pending_objective_item_ids is None:
            merged = np.zeros(pending_rows.size, dtype=np.uint64)
        else:
            merged = np.asarray(self._pending_objective_item_ids, dtype=np.uint64).copy()
            if merged.shape != pending_rows.shape:
                raise RuntimeError("subject_vm pending ObjectiveItem identities drifted")
        for position, item_id in zip(positions.tolist(), ids.tolist(), strict=True):
            existing = int(merged[int(position)])
            if existing != 0 and int(item_id) != 0 and existing != int(item_id):
                raise RuntimeError("subject_vm pending ObjectiveItem identity was rebound")
            if int(item_id) != 0:
                merged[int(position)] = np.uint64(item_id)
        self._pending_objective_item_ids = merged

    def _bind_committed_objective_item_sources(
        self,
        *,
        rows: np.ndarray,
        item_ids: np.ndarray | None,
        event_ids: np.ndarray,
        tick: int,
        source_kind: int,
    ) -> np.ndarray:
        """Bind pending item handles only after an exact arena commit."""

        owner = self.entity_relation_working_set_owner
        normalized = np.asarray(rows, dtype=np.int32)
        events = np.asarray(event_ids, dtype=np.uint64)
        if item_ids is None:
            return np.zeros(normalized.size, dtype=bool)
        items = np.asarray(item_ids, dtype=np.uint64)
        if items.shape != normalized.shape or events.shape != normalized.shape:
            raise RuntimeError(
                "subject_vm ObjectiveItem source arrays must align with committed rows"
            )
        if owner is None:
            return np.zeros(normalized.size, dtype=bool)

        self._reconcile_objective_item_sources(normalized)
        checked_events = events.copy()
        checked_kinds = np.full(
            normalized.size, np.int8(source_kind), dtype=np.int8
        )
        source_ticks = np.full(normalized.size, int(tick), dtype=np.int64)
        # A zero item is a silent/no-item row, even when the objective batch
        # carries a general event identity.  Do not turn that expected absence
        # into a source-drop accounting event.
        no_item = items == 0
        checked_events[no_item] = 0
        checked_kinds[no_item] = SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_NONE
        arena = self.thought_event_arena
        for index, row_value in enumerate(normalized.tolist()):
            if no_item[index] or int(checked_events[index]) == 0:
                continue
            row = int(row_value)
            event_id = int(checked_events[index])
            slot = None if arena is None else arena.event_slot(row, event_id)
            valid = slot is not None
            if valid:
                assert arena is not None
                valid = (
                    int(arena.event_tick[row, int(slot)]) == int(tick)
                    and int(arena.entity_id[row, int(slot)])
                    == int(self.storage.owner_entity_id[row])
                    and int(arena.subject_id[row, int(slot)])
                    == int(self.storage.owner_subject_id[row])
                )
            if not valid:
                checked_events[index] = 0
                checked_kinds[index] = SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_NONE
        return owner.bind_objective_item_sources(
            rows=normalized,
            item_ids=items,
            event_ids=checked_events,
            event_ticks=source_ticks,
            source_kinds=checked_kinds,
        )

    def record_objective_item_feedback(
        self,
        *,
        rows: np.ndarray,
        parent_item_ids: np.ndarray,
        event_ids: np.ndarray,
        success: np.ndarray,
        tick: int,
    ) -> None:
        """Attach exact ordinary settlement facts to retained ObjectiveItems."""

        owner = self.entity_relation_working_set_owner
        if owner is None:
            raise RuntimeError("subject_vm entity/relation working set is not enabled")
        if not subject_vm_objective_item_feedback_input_enabled(self.cfg.activation):
            raise RuntimeError(
                "objective-item feedback requires the opt-in objective-item feedback input schema"
            )
        owner.record_objective_item_feedback(
            rows=rows,
            parent_item_ids=parent_item_ids,
            event_ids=event_ids,
            success=success,
            tick=tick,
        )

    @property
    def trace_enabled(self) -> bool:
        return self.cfg.trace_enabled

    @property
    def feedback_ingress_enabled(self) -> bool:
        return self.cfg.feedback_ingress.enabled

    @property
    def interaction_event_reception_enabled(self) -> bool:
        return self.cfg.interaction_event_reception.enabled

    @property
    def feedback_plasticity_enabled(self) -> bool:
        return self.cfg.feedback_plasticity.enabled

    @property
    def policy_decision_eligibility_enabled(self) -> bool:
        return (
            self.cfg.eligibility_enabled
            and self.cfg.eligibility.policy_decision_schema
            in {
                SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_SCHEMA,
                SUBJECT_VM_POLICY_DECISION_ELIGIBILITY_ANCESTRY_SCHEMA,
            }
        )

    @property
    def structured_operation_field_readout_enabled(self) -> bool:
        return bool(self.cfg.structured_operation_field_readout.enabled)

    @property
    def interaction_event_reception_carrier_schema(self) -> str:
        return self.cfg.interaction_event_reception.carrier_schema

    @property
    def thought_event_enabled(self) -> bool:
        return self.cfg.thought_event_enabled

    @property
    def thought_event_recall_enabled(self) -> bool:
        return self.cfg.thought_event_recall_enabled

    @property
    def recall_evidence_lifecycle_enabled(self) -> bool:
        carry = self.cfg.thought_event.recall.request_carry
        return bool(
            carry.enabled
            and carry.schema == SUBJECT_VM_RECALL_REQUEST_CARRY_EVIDENCE_LIFECYCLE_SCHEMA
        )

    def enqueue_interaction_events(self, batch, *, settle_tick: int) -> None:
        if self.interaction_event_reception_owner is None:
            return
        self.interaction_event_reception_owner.enqueue(batch, settle_tick=int(settle_tick))

    def advance_interaction_event_reception(
        self, *, tick: int, alive: np.ndarray, entity_ids: np.ndarray, subject_ids: np.ndarray
    ) -> SubjectVMInteractionReceptionBatch | None:
        if self.interaction_event_reception_owner is None:
            return None
        return self.interaction_event_reception_owner.advance(
            tick=int(tick), alive=alive, entity_ids=entity_ids, subject_ids=subject_ids
        )

    @property
    def last_interaction_event_reception(self) -> SubjectVMInteractionReceptionBatch | None:
        if self.interaction_event_reception_owner is None:
            return None
        return self.interaction_event_reception_owner.last_reception

    @property
    def signal_projection_enabled(self) -> bool:
        return self.cfg.signal_projection_enabled

    def project_signal_carriers(self, rows: np.ndarray) -> SubjectVMSignalProjectionBatch:
        if not self.signal_projection_enabled or self.storage is None:
            raise RuntimeError("subject_vm signal projection is not enabled")
        batch = project_signal_carriers(self.storage, rows)
        self.signal_projection_accounting.record(batch)
        return batch

    @property
    def epistemic_readback_enabled(self) -> bool:
        return bool(self.cfg.epistemic_readback.enabled)

    def project_epistemic_query(
        self, rows: np.ndarray
    ) -> SubjectVMEpistemicQueryProjectionBatch:
        if not self.epistemic_readback_enabled or self.storage is None:
            raise RuntimeError("subject_vm epistemic readback is not enabled")
        batch = project_epistemic_query(self.storage, rows)
        self.epistemic_readback_accounting.record_projection(batch)
        return batch

    def clear_epistemic_readback_physical_cost_batch(self) -> None:
        self.last_epistemic_readback_physical_cost_batch = None

    def accumulate_epistemic_readback_physical_cost(
        self, batch: SubjectVMEpistemicReadbackPhysicalCostBatch
    ) -> None:
        value = batch.normalized()
        current = self.last_epistemic_readback_physical_cost_batch
        if current is None:
            self.last_epistemic_readback_physical_cost_batch = value
            return
        current = current.normalized()
        if int(current.tick) != int(value.tick):
            raise ValueError("epistemic readback physical-cost ticks differ")
        rows = np.union1d(current.rows, value.rows).astype(np.int32, copy=False)
        position = {int(row): index for index, row in enumerate(rows.tolist())}
        fields = (
            "projection_cost_units", "search_cost_units", "read_cost_units",
            "ingress_cost_units", "total_cost_units",
        )
        sums = {name: np.zeros(rows.size, dtype=np.int64) for name in fields}
        energy = np.zeros(rows.size, dtype=np.float64)
        for source in (current, value):
            for src_index, row in enumerate(source.rows.tolist()):
                dst = position[int(row)]
                for name in fields:
                    sums[name][dst] += int(getattr(source, name)[src_index])
                energy[dst] += float(source.energy_cost[src_index])
        self.last_epistemic_readback_physical_cost_batch = (
            SubjectVMEpistemicReadbackPhysicalCostBatch(
                tick=int(value.tick), rows=rows,
                projection_cost_units=sums["projection_cost_units"],
                search_cost_units=sums["search_cost_units"],
                read_cost_units=sums["read_cost_units"],
                ingress_cost_units=sums["ingress_cost_units"],
                total_cost_units=sums["total_cost_units"], energy_cost=energy,
            ).normalized()
        )

    def epistemic_readback_physical_cost_for_rows(
        self, rows: np.ndarray, *, tick: int
    ) -> SubjectVMEpistemicReadbackPhysicalCostBatch:
        normalized = np.asarray(rows, dtype=np.int32)
        batch = self.last_epistemic_readback_physical_cost_batch
        if batch is None or int(batch.tick) != int(tick):
            return SubjectVMEpistemicReadbackPhysicalCostBatch.empty(int(tick), normalized)
        batch = batch.normalized()
        index = {int(row): i for i, row in enumerate(batch.rows.tolist())}
        fields = (
            "projection_cost_units", "search_cost_units", "read_cost_units",
            "ingress_cost_units", "total_cost_units",
        )
        arrays = {name: np.zeros(normalized.size, dtype=np.int64) for name in fields}
        energy = np.zeros(normalized.size, dtype=np.float64)
        for out, row in enumerate(normalized.tolist()):
            src = index.get(int(row))
            if src is None:
                continue
            for name in fields:
                arrays[name][out] = getattr(batch, name)[src]
            energy[out] = batch.energy_cost[src]
        return SubjectVMEpistemicReadbackPhysicalCostBatch(
            tick=int(tick), rows=normalized.copy(),
            projection_cost_units=arrays["projection_cost_units"],
            search_cost_units=arrays["search_cost_units"],
            read_cost_units=arrays["read_cost_units"],
            ingress_cost_units=arrays["ingress_cost_units"],
            total_cost_units=arrays["total_cost_units"], energy_cost=energy,
        ).normalized()

    @property
    def signal_target_projection_enabled(self) -> bool:
        return self.cfg.signal_target_projection_enabled

    def project_signal_target_slots(self, rows: np.ndarray, candidate_targets: np.ndarray) -> SubjectVMSignalTargetProjectionBatch:
        if not self.signal_target_projection_enabled or self.storage is None:
            raise RuntimeError("subject_vm signal target projection is not enabled")
        batch = project_signal_target_slots(self.storage, rows, candidate_targets)
        self.signal_target_projection_accounting.record(batch)
        self.last_signal_target_projection_batch = batch
        return batch

    @property
    def prediction_enabled(self) -> bool:
        return self.cfg.prediction_enabled

    def project_prediction_candidates(
        self,
        rows: np.ndarray,
        *,
        tick: int,
        action_mask: np.ndarray,
    ) -> SubjectVMPredictionCandidateProjectionBatch:
        """Return a read-only feasible-Action neutral consequence surface."""
        if not self.prediction_enabled or self.storage is None:
            raise RuntimeError("subject_vm prediction is not enabled")
        return project_candidate_predictions(
            self.storage,
            rows=np.asarray(rows, dtype=np.int32),
            tick=int(tick),
            action_mask=np.asarray(action_mask, dtype=bool),
        )

    def interpret_prediction_candidates(
        self,
        rows: np.ndarray,
        *,
        input_values: np.ndarray,
        tick: int,
        candidates: SubjectVMPredictionCandidateProjectionBatch,
    ) -> SubjectVMCandidateInterpretationBatch:
        """Read candidate facts through existing graph-owned interpretation.

        This is a read-only counterfactual bridge.  It does not compare/rank
        candidates, sample an Action, or mutate live runtime state.
        """
        if self.storage is None:
            raise RuntimeError("subject_vm candidate interpretation requires storage")
        return interpret_candidate_consequences(
            self.storage,
            rows=np.asarray(rows, dtype=np.int32),
            input_values=np.asarray(input_values, dtype=np.float32),
            tick=int(tick),
            candidates=candidates,
        )

    def commit_prediction(
        self,
        rows: np.ndarray,
        *,
        tick: int,
        sampled_actions: np.ndarray | None = None,
    ) -> SubjectVMPredictionProjectionBatch:
        if not self.prediction_enabled or self.storage is None or self.prediction_owner is None:
            raise RuntimeError("subject_vm prediction is not enabled")
        batch = commit_predictions(
            self.storage,
            self.prediction_owner,
            rows=np.asarray(rows, dtype=np.int32),
            tick=int(tick),
            sampled_actions=None if sampled_actions is None else np.asarray(sampled_actions, dtype=np.int16),
        )
        self.prediction_accounting.record_commitment(batch)
        return batch

    def read_recalled_prediction_evidence(self):
        """Read historical prediction evidence for the last Shared Recall selection.

        Recall continues to own memory selection.  This method only joins the
        selected event identity to the existing trace event sidecar; it does
        not rescore memory or create prediction-specific storage.
        """
        if self.trace_storage is None:
            raise RuntimeError("subject_vm recalled prediction evidence requires trace storage")
        selection = self.last_thought_event_recall_selection
        if selection is None:
            raise RuntimeError("subject_vm has no ThoughtEvent recall selection to join")
        return self.trace_storage.read_prediction_evidence(
            rows=np.asarray(selection.rows, dtype=np.int32),
            event_ids=np.asarray(selection.event_ids, dtype=np.uint64),
        )

    @property
    def eligibility_enabled(self) -> bool:
        return self.cfg.eligibility_enabled

    @property
    def association_enabled(self) -> bool:
        return self.cfg.association_enabled

    @property
    def modulation_enabled(self) -> bool:
        return self.cfg.modulation_enabled

    @property
    def has_pending_thought_tokens(self) -> bool:
        return self._pending_thought_tokens is not None

    def pending_thought_token_values(
        self, rows: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray]:
        """Return current pending ThoughtToken emission/value aligned to world rows.

        This is a read-only same-activation snapshot for physical side effects
        such as an already-resolved SIGNAL.  Missing rows fail closed and no
        historical token is substituted.
        """
        requested = np.asarray(rows, dtype=np.int32)
        width = int(self.cfg.trace.token_width)
        emitted = np.zeros(requested.size, dtype=bool)
        values = np.zeros((requested.size, width), dtype=np.float32)
        pending = self._pending_thought_tokens
        if pending is None or requested.size == 0:
            return emitted, values
        pending_rows = np.asarray(pending.rows, dtype=np.int32)
        if np.unique(pending_rows).size != pending_rows.size:
            raise RuntimeError("subject_vm pending ThoughtToken rows are duplicated")
        position = {int(row): i for i, row in enumerate(pending_rows.tolist())}
        pending_emitted = np.asarray(pending.emitted, dtype=bool)
        pending_values = np.asarray(pending.tokens, dtype=np.float32)
        if pending_values.shape != (pending_rows.size, width):
            raise RuntimeError("subject_vm pending ThoughtToken width drifted")
        for out, row in enumerate(requested.tolist()):
            source = position.get(int(row))
            if source is None or not bool(pending_emitted[source]):
                continue
            emitted[out] = True
            values[out] = pending_values[source]
        return emitted, values

    @property
    def target_binding_enabled(self) -> bool:
        return self.cfg.target_binding_enabled

    @property
    def update_safety_enabled(self) -> bool:
        return self.cfg.update_safety_enabled

    @property
    def transaction_enabled(self) -> bool:
        return self.cfg.transaction_enabled

    @property
    def live_write_configured(self) -> bool:
        return self.cfg.live_write_configured

    @property
    def live_write_enabled(self) -> bool:
        return self.cfg.live_write_enabled

    @property
    def evaluation_enabled(self) -> bool:
        return self.cfg.evaluation_enabled

    @property
    def has_active_evaluation_windows(self) -> bool:
        return bool(
            self.evaluation_ledger is not None
            and self.evaluation_ledger.has_active_windows()
        )

    @property
    def device_contract(self) -> SubjectVMDeviceContract:
        if self.evaluation_enabled:
            return STAGE3C5_DEVICE_CONTRACT
        if self.live_write_configured:
            return STAGE3C4_DEVICE_CONTRACT
        if self.transaction_enabled:
            return STAGE3C3_DEVICE_CONTRACT
        if self.update_safety_enabled:
            return STAGE3C2_DEVICE_CONTRACT
        if self.target_binding_enabled:
            return STAGE3C1_DEVICE_CONTRACT
        if self.modulation_enabled:
            return STAGE3B3_DEVICE_CONTRACT
        if self.association_enabled:
            return STAGE3B2_DEVICE_CONTRACT
        if self.eligibility_enabled:
            return STAGE3B_DEVICE_CONTRACT
        if self.trace_enabled:
            return STAGE3_DEVICE_CONTRACT
        return STAGE2_DEVICE_CONTRACT if self.activation_enabled else STAGE1_DEVICE_CONTRACT

    def require_execution_backend(
        self, backend: str, *, requested_backend: str | None = None
    ) -> None:
        resolved = str(backend)
        allowed = resolved in self.device_contract.supported_execution_backends
        if not allowed:
            raise RuntimeError(
                f"{self.device_contract.schema} does not support backend {backend!r}"
            )

    def has_expressed_graph(self, rows: np.ndarray) -> bool:
        return bool(
            self.activation_enabled
            and self.storage is not None
            and self.storage.has_expressed_graph(rows)
        )

    def advance_thought_events(self, rows: np.ndarray, *, tick: int) -> None:
        if self.thought_event_arena is None:
            self._reconcile_objective_item_sources(np.asarray(rows, dtype=np.int32))
            return
        normalized = np.asarray(rows, dtype=np.int32)
        self.thought_event_arena.advance_rows(
            normalized,
            tick=int(tick),
            accounting=self.thought_event_accounting,
        )
        self._reconcile_objective_item_sources(normalized)

    def _reconcile_objective_item_sources(self, rows: np.ndarray) -> int:
        """Drop item source sidecars whose exact event is no longer retained."""

        owner = self.entity_relation_working_set_owner
        if owner is None:
            return 0
        normalized = np.asarray(rows, dtype=np.int32)
        arena = self.thought_event_arena
        valid_by_row: dict[int, np.ndarray] = {}
        for row in normalized.tolist():
            if arena is None:
                valid_by_row[int(row)] = np.empty(0, dtype=np.uint64)
                continue
            valid_by_row[int(row)] = np.asarray(
                arena.event_id[int(row), arena.event_valid[int(row)]],
                dtype=np.uint64,
            ).copy()
        return owner.reconcile_objective_item_sources(
            normalized, valid_event_ids_by_row=valid_by_row
        )

    def clear_recall_physical_cost_batch(self) -> None:
        self.last_recall_physical_cost_batch = None

    def recall_physical_cost_for_rows(
        self, rows: np.ndarray, *, tick: int
    ) -> SubjectVMRecallPhysicalCostBatch:
        normalized = np.asarray(rows, dtype=np.int32)
        zeros_i = np.zeros(normalized.size, dtype=np.int64)
        zeros_f = np.zeros(normalized.size, dtype=np.float64)
        batch = self.last_recall_physical_cost_batch
        if batch is None or int(batch.tick) != int(tick):
            return SubjectVMRecallPhysicalCostBatch(
                tick=int(tick), rows=normalized.copy(),
                structure_cost_units=zeros_i.copy(), search_cost_units=zeros_i.copy(),
                read_cost_units=zeros_i.copy(), ingress_cost_units=zeros_i.copy(),
                total_cost_units=zeros_i.copy(), energy_cost=zeros_f,
            )
        index_by_row = {int(row): index for index, row in enumerate(batch.rows.tolist())}
        structure = zeros_i.copy(); search = zeros_i.copy(); read = zeros_i.copy(); ingress = zeros_i.copy(); total = zeros_i.copy(); energy = zeros_f.copy()
        for target_index, row in enumerate(normalized.tolist()):
            source_index = index_by_row.get(int(row))
            if source_index is None:
                continue
            structure[target_index] = batch.structure_cost_units[source_index]
            search[target_index] = batch.search_cost_units[source_index]
            read[target_index] = batch.read_cost_units[source_index]
            ingress[target_index] = batch.ingress_cost_units[source_index]
            total[target_index] = batch.total_cost_units[source_index]
            energy[target_index] = batch.energy_cost[source_index]
        return SubjectVMRecallPhysicalCostBatch(
            tick=int(tick), rows=normalized.copy(),
            structure_cost_units=structure, search_cost_units=search,
            read_cost_units=read, ingress_cost_units=ingress,
            total_cost_units=total, energy_cost=energy,
        )

    def topology_physical_cost_for_rows(
        self, rows: np.ndarray, *, tick: int
    ) -> SubjectVMTopologyPhysicalCostBatch:
        normalized = np.asarray(rows, dtype=np.int32)
        zeros_u = np.zeros(normalized.size, dtype=np.uint16)
        zeros_i = np.zeros(normalized.size, dtype=np.int64)
        zeros_f = np.zeros(normalized.size, dtype=np.float64)
        batch = self.last_topology_physical_cost_batch
        if batch is None or int(batch.tick) != int(tick):
            return SubjectVMTopologyPhysicalCostBatch(
                tick=int(tick), rows=normalized.copy(),
                expressed_node_count=zeros_u.copy(), expressed_edge_count=zeros_u.copy(),
                counted_cost_units=zeros_i, energy_cost=zeros_f,
            )
        index_by_row = {int(row): index for index, row in enumerate(batch.rows.tolist())}
        nodes = zeros_u.copy(); edges = zeros_u.copy(); units = zeros_i.copy(); energy = zeros_f.copy()
        for target_index, row in enumerate(normalized.tolist()):
            source_index = index_by_row.get(int(row))
            if source_index is None:
                continue
            nodes[target_index] = batch.expressed_node_count[source_index]
            edges[target_index] = batch.expressed_edge_count[source_index]
            units[target_index] = batch.counted_cost_units[source_index]
            energy[target_index] = batch.energy_cost[source_index]
        return SubjectVMTopologyPhysicalCostBatch(
            tick=int(tick), rows=normalized.copy(), expressed_node_count=nodes,
            expressed_edge_count=edges, counted_cost_units=units, energy_cost=energy,
        )

    def feedback_physical_cost_for_rows(
        self, rows: np.ndarray, *, tick: int
    ) -> SubjectVMFeedbackPhysicalCostBatch:
        normalized = np.asarray(rows, dtype=np.int32)
        zeros_u = np.zeros(normalized.size, dtype=np.uint16)
        zeros_i = np.zeros(normalized.size, dtype=np.int64)
        zeros_f = np.zeros(normalized.size, dtype=np.float64)
        batch = self.last_feedback_physical_cost_batch
        if batch is None or int(batch.tick) != int(tick):
            return SubjectVMFeedbackPhysicalCostBatch(
                tick=int(tick), rows=normalized.copy(),
                active_path_count=zeros_u, counted_cost_units=zeros_i, energy_cost=zeros_f,
            )
        index_by_row = {int(row): index for index, row in enumerate(batch.rows.tolist())}
        active = zeros_u.copy(); units = zeros_i.copy(); energy = zeros_f.copy()
        for target_index, row in enumerate(normalized.tolist()):
            source_index = index_by_row.get(int(row))
            if source_index is None:
                continue
            active[target_index] = batch.active_path_count[source_index]
            units[target_index] = batch.counted_cost_units[source_index]
            energy[target_index] = batch.energy_cost[source_index]
        return SubjectVMFeedbackPhysicalCostBatch(
            tick=int(tick), rows=normalized.copy(), active_path_count=active,
            counted_cost_units=units, energy_cost=energy,
        )

    def feedback_plasticity_physical_cost_for_rows(
        self, rows: np.ndarray, *, tick: int
    ) -> SubjectVMFeedbackPlasticityBatch:
        normalized = np.asarray(rows, dtype=np.int32)
        zeros_b = np.zeros(normalized.size, dtype=bool)
        zeros_f32 = np.zeros(normalized.size, dtype=np.float32)
        zeros_u = np.zeros(normalized.size, dtype=np.uint32)
        zeros_i = np.zeros(normalized.size, dtype=np.int64)
        zeros_f64 = np.zeros(normalized.size, dtype=np.float64)
        batch = self.last_feedback_plasticity_batch
        if batch is None or int(batch.tick) != int(tick):
            return SubjectVMFeedbackPlasticityBatch(
                tick=int(tick), rows=normalized.copy(), feedback_routed=zeros_b,
                modulation=zeros_f32.copy(), updated_nodes=zeros_u.copy(),
                updated_edges=zeros_u.copy(), applied_l1_delta=zeros_f32.copy(),
                cost_units=zeros_i, energy_cost=zeros_f64,
            )
        index_by_row = {int(row): index for index, row in enumerate(batch.rows.tolist())}
        routed = zeros_b.copy()
        modulation = zeros_f32.copy()
        nodes = zeros_u.copy()
        edges = zeros_u.copy()
        l1 = zeros_f32.copy()
        units = zeros_i.copy()
        energy = zeros_f64.copy()
        for target_index, row in enumerate(normalized.tolist()):
            source_index = index_by_row.get(int(row))
            if source_index is None:
                continue
            routed[target_index] = batch.feedback_routed[source_index]
            modulation[target_index] = batch.modulation[source_index]
            nodes[target_index] = batch.updated_nodes[source_index]
            edges[target_index] = batch.updated_edges[source_index]
            l1[target_index] = batch.applied_l1_delta[source_index]
            units[target_index] = batch.cost_units[source_index]
            energy[target_index] = batch.energy_cost[source_index]
        return SubjectVMFeedbackPlasticityBatch(
            tick=int(tick), rows=normalized.copy(), feedback_routed=routed,
            modulation=modulation, updated_nodes=nodes, updated_edges=edges,
            applied_l1_delta=l1, cost_units=units, energy_cost=energy,
        )

    def _lifecycle_history_capacity(self) -> int:
        if not self.recall_evidence_lifecycle_enabled:
            return 0
        capacity = int(self.cfg.thought_event.recall.request_carry.exclusion_history_capacity)
        if not 1 <= capacity <= SUBJECT_VM_RECALL_EXCLUSION_HISTORY_MAX_CAPACITY:
            raise RuntimeError("subject_vm evidence lifecycle history capacity is invalid")
        return capacity

    def _append_lifecycle_history(
        self, history: np.ndarray, selected_ids: np.ndarray
    ) -> np.ndarray:
        """Append exact event IDs oldest-to-newest with explicit bounded eviction."""

        capacity = self._lifecycle_history_capacity()
        if history.ndim != 2 or history.shape[1] != capacity:
            raise ValueError("subject_vm evidence lifecycle history capacity drifted")
        values = np.asarray(selected_ids, dtype=np.uint64).reshape(-1)
        for raw_id in values.tolist():
            event_id = int(raw_id)
            if event_id == 0:
                continue
            row_history = history
            # This helper is called row-by-row by the staging method; the
            # temporary one-row view keeps the mutation explicit.
            if row_history.shape[0] != 1:
                raise ValueError("subject_vm evidence lifecycle append requires one row")
            existing = [int(value) for value in row_history[0].tolist() if int(value) != 0]
            if event_id in existing:
                continue
            if len(existing) >= capacity:
                existing = existing[1:]
                self.evidence_lifecycle_accounting.history_evictions += 1
            existing.append(event_id)
            row_history[0, :] = 0
            row_history[0, : len(existing)] = np.asarray(existing, dtype=np.uint64)
            self.evidence_lifecycle_accounting.counted_cost_units += int(
                self.cfg.thought_event.recall.request_carry.exclusion_history_cost_units
            )
        return history

    def _sanitize_lifecycle_history(
        self,
        *,
        row: int,
        history: np.ndarray,
        tick: int,
    ) -> np.ndarray | None:
        """Drop expired/evicted IDs and reject future or ambiguous evidence."""

        arena = self.thought_event_arena
        capacity = self._lifecycle_history_capacity()
        if arena is None or history.shape != (capacity,):
            self.evidence_lifecycle_accounting.history_drops += 1
            return None
        kept: list[int] = []
        for raw_id in history.tolist():
            event_id = int(raw_id)
            if event_id == 0:
                continue
            slots = np.flatnonzero(arena.event_id[int(row)] == np.uint64(event_id))
            valid_slots = slots[arena.event_valid[int(row), slots]] if slots.size else slots
            if valid_slots.size != 1:
                self.evidence_lifecycle_accounting.history_drops += 1
                if slots.size:
                    self.evidence_lifecycle_accounting.expiry_drops += 1
                continue
            slot = int(valid_slots[0])
            event_tick = int(arena.event_tick[int(row), slot])
            if event_tick >= int(tick):
                self.evidence_lifecycle_accounting.tick_gap_drops += 1
                return None
            kept.append(event_id)
        result = np.zeros(capacity, dtype=np.uint64)
        if kept:
            result[: len(kept)] = np.asarray(kept, dtype=np.uint64)
        return result

    def _validate_structural_recall_addresses(
        self,
        request: SubjectVMThoughtEventRecallRequest,
        *,
        rows: np.ndarray,
        working_set_view: SubjectVMEntityRelationWorkingSetView | None,
    ) -> SubjectVMThoughtEventRecallRequest:
        """Fail closed when a carried address no longer exists in the live view.

        Operation addresses are structural sidecars, not semantic selectors.  A
        request can outlive the activation that emitted it, so validating only
        the owner identity is insufficient: an addressed entity may have died
        or been remapped, and a relation may have been evicted when one of its
        endpoints disappeared.  Reuse the immutable current working-set view
        rather than adding another lifecycle owner.  Legacy requests with no
        addresses remain byte/shape-equivalent.
        """
        normalized = request.normalized(
            row_count=int(np.asarray(rows).size),
            token_width=int(np.asarray(request.query_tokens).shape[1]),
        )
        event_addresses = np.asarray(normalized.address_event_ids, dtype=np.uint64)
        event_ticks = np.asarray(normalized.address_event_ticks, dtype=np.int64)
        entity_addresses = np.asarray(normalized.address_entity_ids, dtype=np.uint64)
        relation_addresses = np.asarray(
            normalized.address_relation_event_ids, dtype=np.uint64
        )
        addressed = (
            (event_addresses != 0)
            | (entity_addresses != 0)
            | (relation_addresses != 0)
        )
        if not bool(np.any(addressed)):
            return normalized

        invalid = np.asarray(normalized.address_invalid, dtype=bool).copy()
        view = None if working_set_view is None else working_set_view.normalized()
        row_values = np.asarray(rows, dtype=np.int32)
        view_positions = (
            {}
            if view is None
            else {
                int(row): index
                for index, row in enumerate(np.asarray(view.rows, dtype=np.int32).tolist())
            }
        )
        for index, row_value in enumerate(row_values.tolist()):
            if not bool(addressed[index]) or bool(invalid[index]):
                continue
            row = int(row_value)
            if int(event_addresses[index]) != 0:
                if (
                    self.thought_event_arena is None
                    or self.storage is None
                    or row < 0
                    or row >= int(self.storage.owner_entity_id.size)
                ):
                    invalid[index] = True
                    continue
                slot = self.thought_event_arena.event_slot(row, int(event_addresses[index]))
                if (
                    slot is None
                    or int(self.thought_event_arena.event_tick[row, slot]) != int(event_ticks[index])
                    or int(self.thought_event_arena.entity_id[row, slot])
                    != int(self.storage.owner_entity_id[row])
                    or int(self.thought_event_arena.subject_id[row, slot])
                    != int(self.storage.owner_subject_id[row])
                ):
                    invalid[index] = True
                    continue
            if int(entity_addresses[index]) == 0 and int(relation_addresses[index]) == 0:
                continue
            view_index = view_positions.get(row)
            if view is None or view_index is None:
                invalid[index] = True
                continue
            if int(entity_addresses[index]) != 0:
                entity_match = (
                    (view.entity_ids[view_index] == entity_addresses[index])
                    & (
                        view.subject_ids[view_index]
                        == np.uint64(normalized.address_entity_subject_ids[index])
                    )
                    & (view.entity_ids[view_index] != 0)
                )
                if int(np.count_nonzero(entity_match)) != 1:
                    invalid[index] = True
                    continue
            if int(relation_addresses[index]) != 0:
                relation_match = (
                    view.relation_event_ids[view_index]
                    == relation_addresses[index]
                ) & (view.relation_event_ids[view_index] != 0)
                if int(np.count_nonzero(relation_match)) != 1:
                    invalid[index] = True

        if np.array_equal(invalid, normalized.address_invalid):
            return normalized
        return replace(normalized, address_invalid=invalid)

    def consume_carried_recall_request(
        self,
        *,
        rows: np.ndarray,
        entity_ids: np.ndarray,
        subject_ids: np.ndarray,
        tick: int,
        alive: np.ndarray | None = None,
    ) -> SubjectVMThoughtEventRecallRequest | None:
        """Consume one owner-matched request emitted by the immediately prior activation.

        This is a one-shot carry seam. Rows may have moved, so identity matching uses
        entity/subject ids rather than assuming row stability. The just-committed source
        ThoughtEvent is excluded from the carried query to prevent trivial self-recall.
        """
        self.last_consumed_carried_recall_request = None
        carry_cfg = self.cfg.thought_event.recall.request_carry
        carried = self.carried_recall_request
        if not bool(carry_cfg.enabled) or carried is None:
            return None
        if self.thought_event_arena is None:
            raise RuntimeError("subject_vm carried recall request requires ThoughtEvent arena")
        normalized = carried.normalized(token_width=int(self.thought_event_arena.token_width))
        age = int(tick) - int(normalized.source_tick)
        # One-shot semantics: an early caller leaves it intact; a late caller expires it.
        if age <= 0:
            return None
        self.carried_recall_request = None
        if age > int(carry_cfg.max_age_ticks):
            if self.recall_evidence_lifecycle_enabled:
                self.evidence_lifecycle_accounting.tick_gap_drops += 1
            return None
        current_rows = np.asarray(rows, dtype=np.int32)
        owners = np.asarray(entity_ids, dtype=np.uint64)
        subjects = np.asarray(subject_ids, dtype=np.uint64)
        count = int(current_rows.size)
        if owners.ndim != 1 or subjects.shape != owners.shape:
            raise ValueError("subject_vm carried recall owner arrays must be one-dimensional and aligned")
        if alive is not None:
            alive_values = np.asarray(alive, dtype=bool)
            if alive_values.ndim != 1 or alive_values.size != owners.size:
                raise ValueError("subject_vm carried recall alive array shape mismatch")
        else:
            alive_values = None
        requested = np.zeros(count, dtype=bool)
        query_tokens = np.zeros((count, self.thought_event_arena.token_width), dtype=np.float32)
        query_mask = np.zeros_like(query_tokens, dtype=bool)
        excluded = np.zeros(count, dtype=np.uint64)
        address_event_ids = np.zeros(count, dtype=np.uint64)
        address_event_ticks = np.full(count, -1, dtype=np.int64)
        address_entity_ids = np.zeros(count, dtype=np.uint64)
        address_entity_subject_ids = np.zeros(count, dtype=np.uint64)
        address_relation_event_ids = np.zeros(count, dtype=np.uint64)
        address_invalid = np.zeros(count, dtype=bool)
        lifecycle = self.recall_evidence_lifecycle_enabled
        history_capacity = self._lifecycle_history_capacity()
        history = (
            np.zeros((count, history_capacity), dtype=np.uint64)
            if lifecycle
            else None
        )
        index_by_owner: dict[tuple[int, int], int] = {}
        ambiguous_owner_keys: set[tuple[int, int]] = set()
        for index, (entity, subject) in enumerate(
            zip(normalized.entity_ids.tolist(), normalized.subject_ids.tolist(), strict=True)
        ):
            key = (int(entity), int(subject))
            if key in index_by_owner:
                ambiguous_owner_keys.add(key)
            else:
                index_by_owner[key] = index
        for target_index, row in enumerate(current_rows.tolist()):
            if row < 0 or row >= owners.size:
                if lifecycle:
                    self.evidence_lifecycle_accounting.identity_drops += 1
                continue
            if alive_values is not None and not bool(alive_values[row]):
                if lifecycle:
                    self.evidence_lifecycle_accounting.identity_drops += 1
                continue
            key = (int(owners[row]), int(subjects[row]))
            source_index = index_by_owner.get(key)
            if source_index is None or key in ambiguous_owner_keys:
                if lifecycle:
                    self.evidence_lifecycle_accounting.identity_drops += 1
                continue
            requested[target_index] = bool(normalized.request.requested[source_index])
            query_tokens[target_index] = normalized.request.query_tokens[source_index]
            query_mask[target_index] = normalized.request.query_coordinate_mask[source_index]
            address_event_ids[target_index] = normalized.request.address_event_ids[source_index]
            address_event_ticks[target_index] = normalized.request.address_event_ticks[source_index]
            address_entity_ids[target_index] = normalized.request.address_entity_ids[source_index]
            address_entity_subject_ids[target_index] = normalized.request.address_entity_subject_ids[source_index]
            address_relation_event_ids[target_index] = normalized.request.address_relation_event_ids[source_index]
            address_invalid[target_index] = normalized.request.address_invalid[source_index]
            if lifecycle:
                source_history = normalized.request.excluded_event_id_history
                if source_history is None or source_history.shape[1] not in {0, history_capacity}:
                    requested[target_index] = False
                    self.evidence_lifecycle_accounting.history_drops += 1
                    continue
                if source_history.shape[1] == history_capacity:
                    sanitized = self._sanitize_lifecycle_history(
                        row=int(row),
                        history=source_history[source_index],
                        tick=int(tick),
                    )
                    if sanitized is None:
                        requested[target_index] = False
                        continue
                    assert history is not None
                    history[target_index] = sanitized
                    self.evidence_lifecycle_accounting.counted_cost_units += int(
                        np.count_nonzero(sanitized)
                    ) * int(carry_cfg.exclusion_history_cost_units)
                self.evidence_lifecycle_accounting.carried_rows += 1
            if bool(carry_cfg.exclude_source_event):
                excluded[target_index] = normalized.source_event_ids[source_index]
        request = SubjectVMThoughtEventRecallRequest(
            query_schema=normalized.request.query_schema,
            request_source=f"{normalized.request.request_source}:next-activation-carry",
            requested=requested,
            query_tokens=query_tokens,
            query_coordinate_mask=query_mask,
            excluded_event_ids=excluded,
            excluded_event_id_history=history,
            address_event_ids=address_event_ids,
            address_event_ticks=address_event_ticks,
            address_entity_ids=address_entity_ids,
            address_entity_subject_ids=address_entity_subject_ids,
            address_relation_event_ids=address_relation_event_ids,
            address_invalid=address_invalid,
        ).normalized(row_count=count, token_width=int(self.thought_event_arena.token_width))
        self.last_consumed_carried_recall_request = request
        return request

    def _stage_carried_recall_request(
        self, batch: SubjectVMObjectiveEventBatch
    ) -> None:
        carry_cfg = self.cfg.thought_event.recall.request_carry
        if not bool(carry_cfg.enabled):
            self.carried_recall_request = None
            return
        request = self.last_emitted_thought_event_recall_request
        request_rows = self.last_emitted_thought_event_recall_rows
        if request is None or request_rows is None or self.thought_event_arena is None or self.storage is None:
            self.carried_recall_request = None
            return
        rows = np.asarray(batch.rows, dtype=np.int32)
        emitted_rows = np.asarray(request_rows, dtype=np.int32)
        positions = _positions_for_rows(rows, emitted_rows)
        normalized = request.normalized(
            row_count=int(emitted_rows.size), token_width=int(self.thought_event_arena.token_width)
        )
        carry_serial = 0
        carry_request = normalized
        if self.recall_evidence_lifecycle_enabled:
            capacity = self._lifecycle_history_capacity()
            consumed = self.last_normalized_thought_event_recall_request
            consumed_rows = self.last_normalized_thought_event_recall_rows
            history = np.zeros((emitted_rows.size, capacity), dtype=np.uint64)
            if consumed is not None and consumed_rows is not None:
                consumed_rows = np.asarray(consumed_rows, dtype=np.int32)
                try:
                    consumed_positions = _positions_for_rows(consumed_rows, emitted_rows)
                except ValueError:
                    self.evidence_lifecycle_accounting.overflow_drops += 1
                    self.carried_recall_request = None
                    return
                consumed_normalized = consumed.normalized(
                    row_count=int(consumed_rows.size),
                    token_width=int(self.thought_event_arena.token_width),
                )
                consumed_history = consumed_normalized.excluded_event_id_history
                if consumed_history is not None:
                    if consumed_history.shape[1] not in {0, capacity}:
                        self.evidence_lifecycle_accounting.overflow_drops += 1
                        self.carried_recall_request = None
                        return
                    if consumed_history.shape[1] == capacity:
                        history[:] = consumed_history[consumed_positions]
            selection = self.last_thought_event_recall_selection
            if selection is not None:
                selection_rows = np.asarray(selection.rows, dtype=np.int32)
                try:
                    selection_positions = _positions_for_rows(selection_rows, emitted_rows)
                except ValueError:
                    self.evidence_lifecycle_accounting.history_drops += 1
                    self.carried_recall_request = None
                    return
                selected_ids_full = (
                    np.asarray(selection.multi_event_ids, dtype=np.uint64)
                    if selection.multi_event_ids is not None
                    else np.asarray(selection.event_ids, dtype=np.uint64)[:, None]
                )
                selected_ids = selected_ids_full[selection_positions]
                for index in range(int(emitted_rows.size)):
                    row_history = history[index : index + 1]
                    self._append_lifecycle_history(row_history, selected_ids[index])
                self.evidence_lifecycle_accounting.consumed_events += int(
                    np.count_nonzero(selected_ids)
                )
            else:
                self.evidence_lifecycle_accounting.history_drops += 1
                self.carried_recall_request = None
                return
            carry_serial = int(self.recall_carry_serial) + 1
            self.recall_carry_serial = carry_serial
            carry_request = SubjectVMThoughtEventRecallRequest(
                query_schema=normalized.query_schema,
                request_source=f"{normalized.request_source}:evidence-lifecycle",
                requested=normalized.requested.copy(),
                query_tokens=normalized.query_tokens.copy(),
                query_coordinate_mask=normalized.query_coordinate_mask.copy(),
                excluded_event_ids=np.zeros(emitted_rows.size, dtype=np.uint64),
                excluded_event_id_history=history,
                address_event_ids=normalized.address_event_ids.copy(),
                address_event_ticks=normalized.address_event_ticks.copy(),
                address_entity_ids=normalized.address_entity_ids.copy(),
                address_entity_subject_ids=normalized.address_entity_subject_ids.copy(),
                address_relation_event_ids=normalized.address_relation_event_ids.copy(),
                address_invalid=normalized.address_invalid.copy(),
            ).normalized(
                row_count=int(emitted_rows.size),
                token_width=int(self.thought_event_arena.token_width),
            )
        self.carried_recall_request = SubjectVMCarriedRecallRequest(
            source_tick=int(batch.tick),
            rows=emitted_rows.copy(),
            entity_ids=np.asarray(batch.entity_ids, dtype=np.uint64)[positions].copy(),
            subject_ids=np.asarray(batch.subject_ids, dtype=np.uint64)[positions].copy(),
            source_event_ids=np.asarray(batch.event_ids, dtype=np.uint64)[positions].copy(),
            request=carry_request,
            carry_serial=carry_serial,
        ).normalized(token_width=int(self.thought_event_arena.token_width))

    def activate(
        self,
        *,
        rows: np.ndarray,
        input_values: np.ndarray,
        tick: int,
        output_width: int,
        contribution_trace_rows: np.ndarray | None = None,
        knowledge_response_observation: object | None = None,
        thought_event_recall_request: SubjectVMThoughtEventRecallRequest | None = None,
        entity_relation_working_set: SubjectVMEntityRelationWorkingSetView
        | None = None,
        internal_microstep: bool = False,
        cognition_ordinal: int = 1,
    ) -> SubjectVMActivationResult:
        if not self.activation_enabled or self.storage is None:
            raise RuntimeError("subject_vm activation is not enabled")
        working_set_view = None
        if self.entity_relation_working_set_enabled:
            if entity_relation_working_set is None:
                raise ValueError(
                    "subject_vm activation requires an entity/relation working-set view"
                )
            working_set_view = entity_relation_working_set.normalized()
            if not np.array_equal(
                working_set_view.rows, np.asarray(rows, dtype=np.int32)
            ):
                raise ValueError(
                    "subject_vm activation and entity/relation working-set rows drifted"
                )
        elif entity_relation_working_set is not None:
            raise ValueError(
                "legacy subject_vm activation cannot consume an entity/relation working set"
            )
        self.last_recall_physical_cost_batch = None
        self.last_thought_event_recall_selection = None
        self.last_emitted_cognition_operation = None
        self.last_emitted_thought_event_recall_request = None
        self.last_emitted_thought_event_recall_rows = None
        self.last_normalized_thought_event_recall_request = None
        self.last_normalized_thought_event_recall_rows = None
        self.last_topology_physical_cost_batch = None
        self.last_feedback_physical_cost_batch = None
        if (
            self._pending_thought_tokens is not None
            or self._pending_objective_item_ids is not None
            or self._pending_thought_event_address_keys is not None
            or self._pending_target_candidates is not None
            or self._pending_thought_event_recall is not None
            or self._pending_previous_internal_event_ids is not None
            or self._pending_causal_evidence_event_ids is not None
            or self._pending_policy_causal_trace is not None
        ):
            raise RuntimeError("subject_vm prior activation metadata was not committed")
        if not internal_microstep and self.live_write_ledger is not None:
            normalized_rows = np.asarray(rows, dtype=np.int32)
            self.live_write_ledger.rollback_due(
                self.storage, rows=normalized_rows, tick=int(tick)
            )
            if self.evaluation_ledger is not None:
                self.evaluation_ledger.finalize(
                    rows=normalized_rows,
                    tick=int(tick),
                    live_write_ledger=self.live_write_ledger,
                )
        trace_lineage = None
        if contribution_trace_rows is not None:
            trace_lineage = snapshot_temporary_write_lineage(
                self.storage,
                self.live_write_ledger,
                rows=np.asarray(contribution_trace_rows, dtype=np.int32),
            )
        recall_selection = None
        recall_parent_weights = None
        recall_structure_units = np.zeros(np.asarray(rows).size, dtype=np.int64)
        recall_search_units = np.zeros(np.asarray(rows).size, dtype=np.int64)
        recall_read_units = np.zeros(np.asarray(rows).size, dtype=np.int64)
        recall_ingress_units = np.zeros(np.asarray(rows).size, dtype=np.int64)
        if self.thought_event_recall_enabled:
            if self.thought_event_arena is None:
                raise RuntimeError("subject_vm recall requires ThoughtEvent arena")
            normalized_recall_rows = np.asarray(rows, dtype=np.int32)
            recall_parent_weights = np.zeros(normalized_recall_rows.size, dtype=np.float32)
            configured_path_mask = np.zeros(normalized_recall_rows.size, dtype=bool)
            active_path_counts = np.zeros(normalized_recall_rows.size, dtype=np.int32)
            multi_ingress = self.cfg.thought_event.recall.schema in {
                SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_MULTI_INGRESS_SCHEMA,
                SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
                SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
            }
            multi_evidence_route = (
                self.cfg.thought_event.recall.schema
                == SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA
            )
            for index, row in enumerate(normalized_recall_rows.tolist()):
                paths = np.flatnonzero(
                    self.storage.node_expressed[row]
                    & (self.storage.node_recall_port[row] >= 0)
                )
                if paths.size > int(self.cfg.thought_event.recall.max_ingress_paths):
                    raise ValueError("subject_vm recall ingress path count exceeds config")
                if not multi_ingress and paths.size > 1:
                    raise ValueError("legacy T3/PRED-CTX0 supports at most one recall ingress path")
                if paths.size:
                    configured_path_mask[index] = True
                    gates = np.asarray(
                        self.storage.node_recall_gate[row, paths], dtype=np.float32
                    )
                    active_path_counts[index] = int(np.count_nonzero(gates != 0.0))
                    if multi_ingress:
                        # One historical ThoughtEvent remains one DAG parent.  The
                        # scalar parent weight is only a non-zero lineage sentinel
                        # for this schema; per-path signed gates remain in graph
                        # storage/contribution trace and are not collapsed into a
                        # fabricated semantic aggregate.
                        if active_path_counts[index] > 0:
                            recall_parent_weights[index] = np.float32(1.0)
                    elif paths.size == 1:
                        recall_parent_weights[index] = gates[0]
            phenotype_cost_cfg = (
                self.cfg.thought_event.recall.structure_evolution.phenotype_cost
            )
            eligible = (
                configured_path_mask & (recall_parent_weights != 0.0)
                if phenotype_cost_cfg.enabled
                else None
            )
            query_requested_mask = None
            if self.cfg.thought_event.recall.schema in {
                SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_SCHEMA,
                SUBJECT_VM_THOUGHT_EVENT_RECALL_FACT_ADDRESSED_MULTI_INGRESS_SCHEMA,
            }:
                if thought_event_recall_request is not None:
                    raise ValueError("fact-addressed recall does not accept a branch latent-token request")
                recall_selection = self.thought_event_arena.select_fact_addressed_prior(
                    normalized_recall_rows,
                    tick=int(tick),
                    current_address_keys=np.asarray(input_values, dtype=np.float32),
                    accounting=self.thought_event_recall_accounting,
                    eligible=eligible,
                )
            elif (
                self.cfg.thought_event.recall.schema
                in {
                    SUBJECT_VM_THOUGHT_EVENT_RECALL_LATENT_TOKEN_QUERY_MULTI_INGRESS_SCHEMA,
                    SUBJECT_VM_THOUGHT_EVENT_RECALL_MULTI_EVIDENCE_SCHEMA,
                }
            ):
                if thought_event_recall_request is None:
                    query_requested_mask = np.zeros(normalized_recall_rows.size, dtype=bool)
                    normalized_request = SubjectVMThoughtEventRecallRequest(
                        query_schema=SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
                        request_source="no-request",
                        requested=query_requested_mask,
                        query_tokens=np.zeros(
                            (normalized_recall_rows.size, self.thought_event_arena.token_width),
                            dtype=np.float32,
                        ),
                        query_coordinate_mask=np.zeros(
                            (normalized_recall_rows.size, self.thought_event_arena.token_width),
                            dtype=bool,
                        ),
                    )
                else:
                    normalized_request = thought_event_recall_request.normalized(
                        row_count=int(normalized_recall_rows.size),
                        token_width=int(self.thought_event_arena.token_width),
                    )
                    normalized_request = self._validate_structural_recall_addresses(
                        normalized_request,
                        rows=normalized_recall_rows,
                        working_set_view=working_set_view,
                    )
                    query_requested_mask = np.asarray(normalized_request.requested, dtype=bool)
                self.last_normalized_thought_event_recall_request = normalized_request
                self.last_normalized_thought_event_recall_rows = normalized_recall_rows.copy()
                if multi_evidence_route:
                    recall_selection = self.thought_event_arena.select_multi_evidence_latent_token_query_prior(
                        normalized_recall_rows,
                        tick=int(tick),
                        request=normalized_request,
                        accounting=self.thought_event_recall_accounting,
                        eligible=eligible,
                    )
                else:
                    recall_selection = self.thought_event_arena.select_latent_token_query_prior(
                        normalized_recall_rows,
                        tick=int(tick),
                        request=normalized_request,
                        accounting=self.thought_event_recall_accounting,
                        eligible=eligible,
                    )
            else:
                if thought_event_recall_request is not None:
                    raise ValueError("legacy latest-prior recall does not accept a branch latent-token request")
                recall_selection = self.thought_event_arena.select_latest_prior(
                    normalized_recall_rows,
                    tick=int(tick),
                    accounting=self.thought_event_recall_accounting,
                    eligible=eligible,
                )
            self.last_thought_event_recall_selection = recall_selection
            eligible_rows = (
                np.ones(normalized_recall_rows.size, dtype=bool)
                if eligible is None else np.asarray(eligible, dtype=bool)
            )
            if query_requested_mask is not None:
                eligible_rows &= query_requested_mask
            recall_search_units = eligible_rows.astype(np.int64) * int(self.thought_event_arena.capacity) * int(self.cfg.thought_event.recall.search_per_slot_cost_units)
            selected_event_counts = (
                np.count_nonzero(np.asarray(recall_selection.multi_event_ids, dtype=np.uint64), axis=1).astype(np.int64)
                if recall_selection.multi_event_ids is not None
                else recall_selection.selected.astype(np.int64)
            )
            recall_read_units = selected_event_counts * (
                int(self.cfg.thought_event.recall.read_base_cost_units)
                + int(self.thought_event_arena.token_width) * int(self.cfg.thought_event.recall.read_per_coordinate_cost_units)
            )
            active_ingress_paths = (
                selected_event_counts
                * active_path_counts.astype(np.int64)
            )
            recall_ingress_units = active_ingress_paths * int(
                self.cfg.thought_event.recall.ingress_per_path_cost_units
            )
            ingress_count = int(np.sum(active_ingress_paths))
            self.thought_event_recall_accounting.ingress_paths += ingress_count
            self.thought_event_recall_accounting.counted_ingress_cost_units += (
                ingress_count
                * int(self.cfg.thought_event.recall.ingress_per_path_cost_units)
            )
            evolution_cfg = self.cfg.thought_event.recall.structure_evolution
            if evolution_cfg.enabled:
                requested_rows = np.asarray(rows, dtype=np.int32)
                phenotype_cfg = evolution_cfg.phenotype_cost
                if phenotype_cfg.enabled:
                    breakdown = recall_structure_cost_rows(
                        self.storage, requested_rows, phenotype_cfg
                    )
                    a = self.thought_event_recall_accounting
                    a.structure_configured_path_ticks += int(np.sum(breakdown.configured_paths))
                    a.structure_maintenance_path_ticks += int(np.sum(breakdown.active_paths))
                    a.structure_disabled_row_ticks += int(np.sum(breakdown.disabled_rows))
                    a.structure_ingress_coordinate_ticks += int(np.sum(breakdown.ingress_coordinates))
                    a.structure_gate_quanta_ticks += int(np.sum(breakdown.gate_quanta))
                    a.structure_maintenance_routed_edge_ticks += int(np.sum(breakdown.routed_edges))
                    a.structure_edge_gate_quanta_ticks += int(np.sum(breakdown.edge_gate_quanta))
                    a.structure_bandwidth_quanta_ticks += int(np.sum(breakdown.bandwidth_quanta))
                    a.structure_cross_region_edge_ticks += int(np.sum(breakdown.cross_region_edges))
                    active_cost = int(np.sum(breakdown.active_paths)) * int(phenotype_cfg.active_path_base_cost_units)
                    coordinate_cost = int(np.sum(breakdown.ingress_coordinates)) * int(phenotype_cfg.ingress_coordinate_cost_units)
                    gate_cost = int(np.sum(breakdown.gate_quanta)) * int(phenotype_cfg.gate_quantum_cost_units)
                    routing_cost = (
                        int(np.sum(breakdown.routed_edges)) * int(phenotype_cfg.routed_edge_base_cost_units)
                        + int(np.sum(breakdown.edge_gate_quanta)) * int(phenotype_cfg.edge_gate_quantum_cost_units)
                    )
                    bandwidth_cost = int(np.sum(breakdown.bandwidth_quanta)) * int(phenotype_cfg.bandwidth_quantum_cost_units)
                    cross_region_cost = int(np.sum(breakdown.cross_region_edges)) * int(phenotype_cfg.cross_region_edge_cost_units)
                    a.counted_structure_active_path_cost_units += active_cost
                    a.counted_structure_ingress_coordinate_cost_units += coordinate_cost
                    a.counted_structure_gate_cost_units += gate_cost
                    a.counted_structure_routing_cost_units += routing_cost
                    a.counted_structure_bandwidth_cost_units += bandwidth_cost
                    a.counted_structure_cross_region_cost_units += cross_region_cost
                    a.counted_structure_maintenance_cost_units += int(np.sum(breakdown.total_cost_units))
                    recall_structure_units = np.asarray(breakdown.total_cost_units, dtype=np.int64).copy()
                else:
                    path_ticks = 0
                    routed_edge_ticks = 0
                    for row in requested_rows.tolist():
                        active_nodes = np.flatnonzero(
                            self.storage.node_expressed[row]
                            & (self.storage.node_recall_port[row] >= 0)
                        )
                        path_ticks += int(active_nodes.size)
                        if active_nodes.size:
                            routed_edge_ticks += int(
                                np.count_nonzero(
                                    self.storage.edge_expressed[row]
                                    & np.isin(self.storage.edge_source[row], active_nodes)
                                )
                            )
                    self.thought_event_recall_accounting.structure_maintenance_path_ticks += path_ticks
                    self.thought_event_recall_accounting.structure_maintenance_routed_edge_ticks += routed_edge_ticks
                    self.thought_event_recall_accounting.counted_structure_maintenance_cost_units += (
                        path_ticks * int(evolution_cfg.maintenance_per_active_path_tick_cost_units)
                        + routed_edge_ticks * int(evolution_cfg.maintenance_per_routed_edge_tick_cost_units)
                    )

            physical_cfg = phenotype_cost_cfg.physical_coupling
            if physical_cfg.enabled and not internal_microstep:
                self.last_recall_physical_cost_batch = build_recall_physical_cost_batch(
                    tick=int(tick),
                    rows=normalized_recall_rows,
                    physical_cfg=physical_cfg,
                    structure_cost_units=recall_structure_units,
                    search_cost_units=recall_search_units,
                    read_cost_units=recall_read_units,
                    ingress_cost_units=recall_ingress_units,
                )

        if self.cfg.topology_evolution.enabled and not internal_microstep:
            self.last_topology_physical_cost_batch = build_topology_physical_cost_batch(
                self.storage, rows=np.asarray(rows, dtype=np.int32), tick=int(tick)
            )
            self.topology_evolution_accounting.record_maintenance(
                self.last_topology_physical_cost_batch
            )

        feedback_selection = None
        staged_candidate_residuals: SubjectVMCandidateResidualBatch | None = None
        if self.cfg.feedback_ingress.enabled:
            normalized_feedback_rows = np.asarray(rows, dtype=np.int32)
            if subject_vm_candidate_residual_ingress_enabled(self.cfg.feedback_ingress):
                staged_candidate_residuals = self._staged_candidate_residuals
                self._staged_candidate_residuals = None
                if staged_candidate_residuals is not None and not np.array_equal(
                    np.asarray(staged_candidate_residuals.rows, dtype=np.int32),
                    normalized_feedback_rows,
                ):
                    # Birth/death or an external lifecycle owner may change the
                    # active row set between the world settlement that staged
                    # this one-shot batch and the next activation.  Treat that
                    # batch as stale evidence: discard both carriers and let
                    # the ordinary ingress continue with absent residuals.
                    # A stale residual must never be reindexed by dense row or
                    # allowed to reach a different entity.
                    staged_candidate_residuals = None
                    self.last_staged_candidate_residuals = None
            recalled_prediction_evidence = None
            if subject_vm_recalled_prediction_error_ingress_enabled(
                self.cfg.feedback_ingress
            ):
                if self.trace_storage is None:
                    raise RuntimeError(
                        "recalled prediction error ingress requires trace storage"
                    )
                recalled_event_ids_for_evidence = (
                    np.zeros(normalized_feedback_rows.size, dtype=np.uint64)
                    if recall_selection is None
                    else np.asarray(recall_selection.event_ids, dtype=np.uint64)
                )
                recalled_prediction_evidence = self.trace_storage.read_prediction_evidence(
                    rows=normalized_feedback_rows,
                    event_ids=recalled_event_ids_for_evidence,
                )
            feedback_selection = read_latest_objective_feedback(
                self.storage,
                rows=normalized_feedback_rows,
                tick=int(tick),
                fact_clip=float(self.cfg.feedback_ingress.fact_clip),
                interaction_reception=(
                    self.last_interaction_event_reception
                    if int(self.cfg.feedback_ingress.interaction_event_slots) > 0
                    else None
                ),
                knowledge_response=(
                    knowledge_response_observation
                    if int(self.cfg.feedback_ingress.knowledge_response_slots) > 0
                    else None
                ),
                prediction_error=self.prediction_owner,
                recalled_prediction_evidence=recalled_prediction_evidence,
                candidate_residual_batch=staged_candidate_residuals,
            )
            feedback_cost_batch = build_feedback_physical_cost_batch(
                self.storage, rows=normalized_feedback_rows, tick=int(tick)
            )
            if internal_microstep:
                feedback_cost_batch = SubjectVMFeedbackPhysicalCostBatch(
                    tick=int(tick),
                    rows=feedback_cost_batch.rows.copy(),
                    active_path_count=feedback_cost_batch.active_path_count.copy(),
                    counted_cost_units=np.zeros_like(feedback_cost_batch.counted_cost_units),
                    energy_cost=np.zeros_like(feedback_cost_batch.energy_cost),
                )
                self.last_feedback_physical_cost_batch = None
            else:
                self.last_feedback_physical_cost_batch = feedback_cost_batch
            self.feedback_ingress_accounting.record_activation(
                feedback_selection, feedback_cost_batch
            )

        causal_evidence_event_ids = np.zeros(np.asarray(rows).size, dtype=np.uint64)
        if (
            feedback_selection is not None
            and subject_vm_recalled_prediction_error_ingress_enabled(self.cfg.feedback_ingress)
        ):
            error_start = subject_vm_recalled_prediction_error_feedback_start(self.cfg.feedback_ingress)
            error_stop = error_start + 21
            normalized_rows_for_evidence = np.asarray(rows, dtype=np.int32)
            selected_error = np.asarray(
                feedback_selection.recalled_prediction_error_selected, dtype=bool
            )
            selected_ids = np.asarray(
                feedback_selection.recalled_prediction_error_event_ids, dtype=np.uint64
            )
            for index, row in enumerate(normalized_rows_for_evidence.tolist()):
                if not selected_error[index]:
                    continue
                active_feedback_nodes = (
                    self.storage.node_expressed[row]
                    & (self.storage.node_feedback_port[row] >= error_start)
                    & (self.storage.node_feedback_port[row] < error_stop)
                    & (self.storage.node_feedback_gate[row] != 0.0)
                )
                if np.any(active_feedback_nodes):
                    causal_evidence_event_ids[index] = selected_ids[index]

        emission_credit_before = None
        if (
            self.cfg.activation.emission_credit_capture_enabled
            and subject_vm_candidate_route_enabled(self.cfg.activation)
        ):
            _ec_rows = np.asarray(rows, dtype=np.int32)
            emission_credit_before = {
                "rows": _ec_rows.copy(),
                "node": self.storage.node_eligibility_value[_ec_rows].copy(),
                "node_fast": self.storage.node_eligibility_fast_value[_ec_rows].copy(),
                "edge": self.storage.edge_eligibility_gate[_ec_rows].copy(),
            }
        emission_support_node = None
        emission_support_edge = None
        if self.emission_carrier_lifecycle_enabled:
            emission_support_node, emission_support_edge = (
                self._pending_emission_carrier_lifecycle_support(
                    rows=np.asarray(rows, dtype=np.int32),
                    tick=int(tick),
                    cognition_ordinal=int(cognition_ordinal),
                )
            )
        elif (
            self.cfg.feedback_plasticity.emission_carrier_consumption_enabled
            and self._staged_emission_carriers is not None
        ):
            staged = self._staged_emission_carriers
            exec_rows = np.asarray(rows, dtype=np.int32)
            if not np.array_equal(np.asarray(staged.rows, dtype=np.int32), exec_rows):
                raise ValueError("staged emission carriers rows must match activation rows")
            node_mask = (staged.net_node_eligibility != 0.0).astype(np.float32)
            edge_mask = (
                (staged.net_edge_eligibility_gate != 0.0).astype(np.float32)
                if staged.net_edge_eligibility_gate.ndim == 2
                else None
            )
            emission_support_node = node_mask
            emission_support_edge = edge_mask
            self._staged_emission_carriers = None
            self.emission_carrier_accounting["consumed_batches"] += 1
            self.emission_carrier_accounting["consumed_rows"] += int(staged.size)
        activation_input_values = np.asarray(input_values, dtype=np.float32)
        if subject_vm_objective_item_source_recall_match_input_enabled(self.cfg.activation):
            if working_set_view is None:
                raise RuntimeError(
                    "subject_vm source-recall match input requires a working-set view"
                )
            selected_event_ids = np.zeros(
                (np.asarray(rows).size, SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_RECALL_MATCH_POSITION_COUNT), dtype=np.uint64
            )
            if recall_selection is not None:
                if recall_selection.multi_event_ids is not None:
                    multi_ids = np.asarray(recall_selection.multi_event_ids, dtype=np.uint64)
                    if multi_ids.ndim != 2 or multi_ids.shape[0] != selected_event_ids.shape[0] or multi_ids.shape[1] > selected_event_ids.shape[1]:
                        raise ValueError("subject_vm source-recall multi-event shape drifted")
                    selected_event_ids[:, : multi_ids.shape[1]] = multi_ids
                else:
                    selected_event_ids[:, 0] = np.where(
                        np.asarray(recall_selection.selected, dtype=bool),
                        np.asarray(recall_selection.event_ids, dtype=np.uint64),
                        np.uint64(0),
                    )
            activation_input_values = overlay_objective_item_source_recall_match_input(
                activation_input_values,
                activation_config=self.cfg.activation,
                entity_relation_working_set=working_set_view,
                selected_event_ids=selected_event_ids,
            )
        ownership_plan_by_row = (
            None
            if self.genome_organization is None or not self.cfg.genome_organization.ownership.enabled
            else {int(row): self.genome_organization.plan_for_row(int(row)) for row in np.asarray(rows, dtype=np.int32).tolist()}
        )
        result = execute_activation(
            self.storage,
            rows=rows,
            input_values=activation_input_values,
            tick=tick,
            output_width=output_width,
            contribution_trace_rows=contribution_trace_rows,
            temporary_write_lineage_by_row=trace_lineage,
            recalled_tokens=(
                None
                if recall_selection is None
                else (
                    recall_selection.recalled_token_block
                    if recall_selection.recalled_token_block is not None
                    else recall_selection.recalled_tokens
                )
            ),
            recalled_event_ids=(
                None if recall_selection is None else recall_selection.event_ids
            ),
            recalled_event_ticks=(
                None if recall_selection is None else recall_selection.event_ticks
            ),
            recall_content_mode=(
                None if recall_selection is None else recall_selection.content_mode
            ),
            feedback_values=(
                None if feedback_selection is None else feedback_selection.values
            ),
            feedback_event_ids=(
                None if feedback_selection is None else feedback_selection.event_ids
            ),
            feedback_event_ticks=(
                None if feedback_selection is None else feedback_selection.event_ticks
            ),
            recalled_prediction_error_event_ids=(
                None
                if feedback_selection is None
                else feedback_selection.recalled_prediction_error_event_ids
            ),
            recalled_prediction_error_event_ticks=(
                None
                if feedback_selection is None
                else feedback_selection.recalled_prediction_error_event_ticks
            ),
            enable_learning_writes=True,
            enable_eligibility_writes=True,
            enable_feedback_plasticity_writes=not internal_microstep,
            cognition_ordinal=int(cognition_ordinal),
            emission_support_node=emission_support_node,
            emission_support_edge=emission_support_edge,
            ownership_plan_by_row=ownership_plan_by_row,
        )
        if working_set_view is not None:
            operation = result.emitted_cognition_operation
            if operation is not None:
                operation = bind_operation_references(
                    operation,
                    working_set_view,
                    activation_cfg=self.cfg.activation,
                    accounting=(
                        None
                        if self.entity_relation_working_set_owner is None
                        else self.entity_relation_working_set_owner.accounting
                    ),
                )
                result = replace(result, emitted_cognition_operation=operation)
        if subject_vm_candidate_route_enabled(self.cfg.activation):
            operation = result.emitted_cognition_operation
            if operation is not None:
                bound_slots = (
                    None
                    if working_set_view is None or result.emitted_cognition_operation is None
                    else np.asarray(operation.entity_reference_slots, dtype=np.int16)
                )
                bound_ids = (
                    None
                    if working_set_view is None or result.emitted_cognition_operation is None
                    else np.asarray(operation.entity_reference_entity_ids, dtype=np.uint64)
                )
                batch, accounting = derive_action_candidates(
                    operation_tokens=np.asarray(operation.operation_tokens, dtype=np.float32),
                    emitted=np.asarray(operation.emitted, dtype=bool),
                    action_ports=tuple(self.cfg.activation.candidate_action_token_ports),
                    argument_ports=tuple(self.cfg.activation.candidate_argument_token_ports),
                    rows=np.asarray(operation.rows, dtype=np.int32),
                    cognition_ordinals=np.asarray(operation.cognition_ordinals, dtype=np.int32),
                    entity_reference_slots=bound_slots,
                    entity_reference_entity_ids=bound_ids,
                    objective_item_parent_ids=np.asarray(
                        operation.objective_item_reference_ids, dtype=np.uint64
                    ),
                    objective_item_target_entity_ids=np.asarray(
                        operation.objective_item_target_entity_ids, dtype=np.uint64
                    ),
                    objective_item_reference_invalid=np.asarray(
                        operation.objective_item_reference_invalid, dtype=bool
                    ),
                    relation_reference_slots=np.asarray(
                        operation.relation_reference_slots, dtype=np.int16
                    ),
                    relation_reference_event_ids=np.asarray(
                        operation.relation_reference_event_ids, dtype=np.uint64
                    ),
                    relation_source_entity_ids=np.asarray(
                        operation.relation_source_entity_ids, dtype=np.uint64
                    ),
                    relation_target_entity_ids=np.asarray(
                        operation.relation_target_entity_ids, dtype=np.uint64
                    ),
                    relation_source_subject_ids=np.asarray(
                        operation.relation_source_subject_ids, dtype=np.uint64
                    ),
                    relation_target_subject_ids=np.asarray(
                        operation.relation_target_subject_ids, dtype=np.uint64
                    ),
                )
                self.last_candidate_route_accounting = accounting
                self.last_emitted_action_candidates = batch
                if batch is None:
                    # Silent/ambiguous emission rows: no candidate identity and
                    # therefore no capturable carrier for this activation.
                    self.last_emission_credit_snapshots = None
                elif emission_credit_before is not None:
                    row_positions = {
                        int(r): i for i, r in enumerate(emission_credit_before["rows"].tolist())
                    }
                    sel = [row_positions.get(int(r)) for r in batch.rows.tolist()]
                    if any(position is None for position in sel):
                        # A candidate whose operation row is not part of the
                        # captured activation cohort is stale provenance.  Do
                        # not guess a dense position or let the observer crash.
                        self.last_emission_credit_snapshots = None
                        emission_snapshots = None
                        sel = []
                    else:
                        sel = [int(position) for position in sel]
                    action_ports_cfg = tuple(self.cfg.activation.candidate_action_token_ports)
                    arg_ports_cfg = tuple(self.cfg.activation.candidate_argument_token_ports)
                    entity_ports_cfg = tuple(self.cfg.activation.entity_reference_token_ports)
                    structural_ports: list[list[int]] = []
                    op_tokens = np.asarray(operation.operation_tokens, dtype=np.float32)
                    operation_positions = {
                        int(row): position
                        for position, row in enumerate(
                            np.asarray(operation.rows, dtype=np.int32).tolist()
                        )
                    }
                    for i, row_i in (enumerate(batch.rows.tolist()) if sel else ()):
                        operation_position = operation_positions.get(int(row_i))
                        if operation_position is None:
                            # Candidate/world-row provenance drift is a
                            # fail-closed observation error, never a reason
                            # to index the token matrix by a dense world row.
                            self.last_emission_credit_snapshots = None
                            structural_ports = []
                            break
                        ports_row = [int(action_ports_cfg[batch.action_ids[i]])]
                        for value in batch.argument_coordinates[i].tolist():
                            if value >= 0:
                                ports_row.append(int(value))
                        slot = int(batch.entity_reference_slots[i])
                        if 0 <= slot < len(entity_ports_cfg):
                            ports_row.append(int(entity_ports_cfg[slot]))
                        ports_row.extend(
                            int(pp)
                            for pp in np.flatnonzero(op_tokens[operation_position] > 0.0)
                            if int(pp) not in ports_row
                        )
                        structural_ports.append(ports_row[:8])
                    if len(structural_ports) != int(np.asarray(batch.rows).size):
                        emission_snapshots = None
                    else:
                        emission_snapshots = build_emission_credit_snapshot(
                            tick=int(tick),
                            rows=batch.rows,
                            cognition_ordinals=batch.cognition_ordinals,
                            before_node_eligibility=emission_credit_before["node"][sel],
                            after_node_eligibility=self.storage.node_eligibility_value[
                                np.asarray(batch.rows, dtype=np.int32)
                            ],
                            before_node_eligibility_fast=emission_credit_before["node_fast"][sel],
                            after_node_eligibility_fast=self.storage.node_eligibility_fast_value[
                                np.asarray(batch.rows, dtype=np.int32)
                            ],
                            before_edge_eligibility_gate=emission_credit_before["edge"][sel],
                            after_edge_eligibility_gate=self.storage.edge_eligibility_gate[
                                np.asarray(batch.rows, dtype=np.int32)
                            ],
                            structural_token_ports_rows=structural_ports,
                            row_convention=SUBJECT_VM_EMISSION_CREDIT_ROW_CONVENTION_POSITIONAL,
                        )
                    self.last_emission_credit_snapshots = emission_snapshots

                    if emission_snapshots is not None and self.cfg.activation.trajectory_recording_enabled:
                        if self.trajectory_recorder is None:
                            self.trajectory_recorder = SubjectVMTrajectoryRecorder()
                        for bi in range(int(np.asarray(batch.rows).size)):
                            net_node = emission_snapshots.net_node_eligibility[bi]
                            net_edge = np.zeros(0, dtype=np.float32)
                            step = SubjectVMTrajectoryStep(
                                tick=int(tick),
                                row=int(batch.rows[bi]),
                                cognition_ordinal=int(batch.cognition_ordinals[bi]),
                                action_id=int(batch.action_ids[bi]),
                                entity_reference_slot=int(batch.entity_reference_slots[bi]),
                                entity_reference_entity_id=int(
                                    batch.entity_reference_entity_ids[bi]
                                ),
                                argument_coordinates=tuple(int(v) for v in batch.argument_coordinates[bi] if v >= 0),
                                structural_token_ports=tuple(int(v) for v in structural_ports[bi] if v >= 0),
                                carrier_key=(int(tick), int(batch.cognition_ordinals[bi]), int(batch.rows[bi])),
                                net_support_fingerprint=net_support_fingerprint(net_node, net_edge),
                            )
                            self.trajectory_recorder.record(step)
                            self.last_trajectory_steps.append(step)
            else:
                self.last_candidate_route_accounting = None
                self.last_emitted_action_candidates = None
        self.activation_accounting.record(result)
        self.last_emitted_cognition_operation = result.emitted_cognition_operation
        self.last_emitted_thought_event_recall_request = result.emitted_recall_request
        self.last_emitted_thought_event_recall_rows = (
            None
            if result.emitted_recall_request is None
            else np.asarray(rows, dtype=np.int32).copy()
        )
        self._pending_policy_causal_trace = result.policy_causal_trace
        if result.eligibility_usage is not None:
            self.eligibility_accounting.record(result.eligibility_usage)
        self.last_feedback_plasticity_batch = result.feedback_plasticity
        if result.feedback_plasticity is not None:
            self.feedback_plasticity_accounting.record(result.feedback_plasticity)
        self._pending_thought_tokens = (
            result.thought_tokens
            if result.thought_tokens is not None
            and bool(np.any(result.thought_tokens.emitted))
            else None
        )
        self._pending_objective_item_ids = None
        self._pending_thought_event_address_keys = (
            np.asarray(input_values, dtype=np.float32)[
                :, :SUBJECT_VM_BASE_INPUT_PORT_WIDTH
            ].copy()
            if self._pending_thought_tokens is not None
            else None
        )
        self._pending_target_candidates = (
            result.target_candidates if self._pending_thought_tokens is not None else None
        )
        self._pending_thought_event_recall = (
            None
            if (
                self._pending_thought_tokens is None
                or recall_selection is None
                or recall_parent_weights is None
            )
            else (recall_selection, recall_parent_weights)
        )
        self._pending_causal_evidence_event_ids = (
            None
            if self._pending_thought_tokens is None
            else causal_evidence_event_ids.copy()
        )
        return result

    def commit_policy_decision_eligibility(
        self,
        *,
        rows: np.ndarray,
        sampled_actions: np.ndarray,
        logits: np.ndarray,
        action_mask: np.ndarray,
        temperature: float,
        tick: int,
        retain_causal_trace: bool = False,
    ) -> SubjectVMPolicyDecisionEligibilityBatch | None:
        """Commit post-sample causal eligibility for the ordinary policy event.

        This method is intentionally separate from ``activate``: the current
        Action must already have been sampled, and the resulting eligibility
        cannot feed back into that same decision.
        """
        self.last_policy_decision_eligibility_batch = None
        if not self.policy_decision_eligibility_enabled:
            return None
        if self.storage is None:
            raise RuntimeError("subject_vm policy-decision eligibility requires storage")
        batch = commit_sampled_policy_eligibility(
            self.storage,
            rows=np.asarray(rows, dtype=np.int32),
            sampled_actions=np.asarray(sampled_actions, dtype=np.int16),
            logits=np.asarray(logits, dtype=np.float32),
            action_mask=np.asarray(action_mask, dtype=bool),
            temperature=float(temperature),
            tick=int(tick),
            causal_trace=self._pending_policy_causal_trace,
        )
        if not retain_causal_trace:
            self._pending_policy_causal_trace = None
        self.last_policy_decision_eligibility_batch = batch
        return batch

    def commit_policy_node_state_adjoint_eligibility(
        self,
        *,
        rows: np.ndarray,
        node_state_adjoint: np.ndarray,
        tick: int,
        consume_causal_trace: bool,
    ) -> SubjectVMPolicyNodeStateAdjointEligibilityBatch:
        """Add one typed categorical field component to existing decision eligibility."""
        if not self.structured_operation_field_readout_enabled or self.storage is None:
            raise RuntimeError("structured operation field eligibility is not enabled")
        batch = commit_policy_node_state_adjoint_eligibility(
            self.storage,
            rows=np.asarray(rows, dtype=np.int32),
            node_state_adjoint=np.asarray(node_state_adjoint, dtype=np.float32),
            tick=int(tick),
            causal_trace=self._pending_policy_causal_trace,
        )
        if consume_causal_trace:
            self._pending_policy_causal_trace = None
        return batch

    def _auto_bind_emission_credit(self, batch: SubjectVMObjectiveEventBatch) -> None:
        """E6 Part B: settlement-matched emission-credit scheduling.

        Fixed objective schedule: each settled ObjectiveEvent row joins at most
        one emitted candidate through the existing E4 exact binding; matched
        rows are written once and their carriers staged for E5 consumption.
        Zero-match, ambiguous and non-comparable settlements are counted, not
        written. No thresholds, rates, discounts or reward participate.
        """
        if self.emission_carrier_lifecycle_enabled:
            self._auto_bind_emission_credit_lifecycle(batch)
            return
        accounting = self.emission_credit_scheduling_accounting
        candidates = self.last_emitted_action_candidates
        snapshots = self.last_emission_credit_snapshots
        residuals = self.last_staged_candidate_residuals
        if candidates is None or snapshots is None or residuals is None:
            accounting["missing_context"] += 1
            return
        candidate_rows = np.asarray(candidates.rows, dtype=np.int32)
        settlement_rows = np.asarray(batch.rows, dtype=np.int32)
        target_entity_ids = getattr(batch, "target_entity_ids", None)
        target_entity_ids = (
            np.zeros(settlement_rows.size, dtype=np.uint64)
            if target_entity_ids is None
            else np.asarray(target_entity_ids, dtype=np.uint64)
        )
        if target_entity_ids.shape != settlement_rows.shape:
            accounting["missing_target_provenance"] += 1
            return
        candidate_target_ids = getattr(candidates, "entity_reference_entity_ids", None)
        if candidate_target_ids is None:
            candidate_target_ids = np.zeros(candidate_rows.size, dtype=np.uint64)
        else:
            candidate_target_ids = np.asarray(candidate_target_ids, dtype=np.uint64)
        if candidate_target_ids.shape != candidate_rows.shape:
            accounting["missing_target_provenance"] += 1
            return

        deltas = np.asarray(batch.objective_delta, dtype=np.float32)
        if deltas.shape[0] != settlement_rows.size:
            accounting["missing_context"] += 1
            return
        residual_rows = np.asarray(residuals.rows, dtype=np.int32)
        residual_values_all = np.asarray(residuals.residuals, dtype=np.float32)
        if residual_values_all.shape != residual_rows.shape:
            accounting["missing_context"] += 1
            return
        residual_by_row = {
            int(row): index for index, row in enumerate(residual_rows.tolist())
        }
        residual_values = np.zeros(candidate_rows.size, dtype=np.float32)
        for candidate_index, candidate_row in enumerate(candidate_rows.tolist()):
            residual_index = residual_by_row.get(int(candidate_row))
            if residual_index is not None:
                residual_values[candidate_index] = residual_values_all[residual_index]
        matched_any = False
        for index in range(int(settlement_rows.size)):
            delta = float(deltas[index, 0])
            if delta == 0.0 or not bool(np.isfinite(delta)):
                accounting["not_comparable"] += 1
                continue
            row = int(settlement_rows[index])
            row_candidates = np.flatnonzero(candidate_rows == row).astype(np.int32)
            if row_candidates.size != 1:
                accounting[
                    "ambiguous_binding_matches"
                    if row_candidates.size > 1
                    else "missing_context"
                ] += 1
                continue
            candidate_index = int(row_candidates[0])
            args = np.asarray(candidates.argument_coordinates, dtype=np.int32)
            if args.ndim != 2 or args.shape[0] != candidate_rows.size or args.shape[1] == 0:
                accounting["missing_context"] += 1
                continue
            target_entity_id = int(target_entity_ids[index])
            if target_entity_id == 0:
                accounting["missing_target_provenance"] += 1
                continue
            try:
                fact = SubjectVMSettlementFact(
                    row=row,
                    target_entity_id=target_entity_id,
                    argument_coordinate=int(args[candidate_index, 0]),
                    signed_delta=delta,
                )
            except ValueError:
                accounting["not_comparable"] += 1
                continue
            binding = bind_settlement_to_emission(
                candidates=candidates,
                settlement=fact,
                row_world_entity_ids=candidate_target_ids.copy(),
                emitted_residuals=residual_values,
            )
            if binding.matched_index < 0:
                key = (
                    "ambiguous_binding_matches"
                    if binding.reason == "ambiguous_binding_matches"
                    else "no_matching_emission"
                )
                accounting[key] += 1
                continue
            apply_matched_settlement_credit(
                self.storage,
                snapshots=snapshots,
                candidates=candidates,
                result=binding,
                emitted_residuals=residual_values,
                settled_signed_delta=delta,
            )
            accounting["matched"] += 1
            matched_any = True
        if matched_any and self.cfg.feedback_plasticity.emission_carrier_consumption_enabled:
            self.stage_emission_carriers(snapshots)

    def _auto_bind_emission_credit_lifecycle(
        self, batch: SubjectVMObjectiveEventBatch
    ) -> None:
        """Bind and stage only one exact per-match E6 lifecycle envelope.

        All joins are validated before either the envelope or the graph
        eligibility is mutated.  This keeps a malformed multi-row settlement
        from partially writing one candidate and leaving the rest unowned.
        """

        accounting = self.emission_credit_scheduling_accounting
        lifecycle = self.emission_carrier_lifecycle_accounting
        candidates = self.last_emitted_action_candidates
        snapshots = self.last_emission_credit_snapshots
        residuals = self.last_staged_candidate_residuals
        if candidates is None or snapshots is None or residuals is None:
            accounting["missing_context"] += 1
            return
        try:
            candidates = candidates.normalized()
            snapshots = snapshots.normalized()
            residuals = residuals.normalized()
        except (TypeError, ValueError):
            accounting["missing_context"] += 1
            lifecycle["invalid_source_event_drops"] += 1
            return

        candidate_rows = np.asarray(candidates.rows, dtype=np.int32)
        snapshot_rows = np.asarray(snapshots.rows, dtype=np.int32)
        if (
            candidate_rows.size == 0
            or not np.array_equal(candidate_rows, snapshot_rows)
            or not np.array_equal(
                np.asarray(candidates.cognition_ordinals, dtype=np.int32),
                np.asarray(snapshots.cognition_ordinals, dtype=np.int32),
            )
        ):
            lifecycle["row_drift_drops"] += 1
            accounting["missing_context"] += 1
            return
        if self.storage is None or np.any(candidate_rows >= self.entity_capacity):
            lifecycle["owner_drift_drops"] += 1
            accounting["missing_target_provenance"] += 1
            return

        event_ids = np.asarray(batch.event_ids, dtype=np.uint64)
        settlement_rows = np.asarray(batch.rows, dtype=np.int32)
        deltas = np.asarray(batch.objective_delta, dtype=np.float32)
        if (
            event_ids.ndim != 1
            or settlement_rows.shape != event_ids.shape
            or deltas.ndim != 2
            or deltas.shape[0] != event_ids.size
            or deltas.shape[1] == 0
            or np.any(event_ids == 0)
        ):
            lifecycle["invalid_source_event_drops"] += 1
            accounting["missing_context"] += 1
            return
        if np.unique(event_ids).size != event_ids.size:
            lifecycle["duplicate_source_event_drops"] += 1
            return

        target_entity_ids = getattr(batch, "target_entity_ids", None)
        if target_entity_ids is None:
            target_entity_ids = np.zeros(event_ids.size, dtype=np.uint64)
        else:
            target_entity_ids = np.asarray(target_entity_ids, dtype=np.uint64)
        candidate_target_ids = getattr(candidates, "entity_reference_entity_ids", None)
        if candidate_target_ids is None:
            candidate_target_ids = np.zeros(candidate_rows.size, dtype=np.uint64)
        else:
            candidate_target_ids = np.asarray(candidate_target_ids, dtype=np.uint64)
        if (
            target_entity_ids.shape != event_ids.shape
            or candidate_target_ids.shape != candidate_rows.shape
        ):
            accounting["missing_target_provenance"] += 1
            lifecycle["owner_drift_drops"] += 1
            return

        residual_rows = np.asarray(residuals.rows, dtype=np.int32)
        residual_values_all = np.asarray(residuals.residuals, dtype=np.float32)
        if (
            residual_values_all.shape != residual_rows.shape
            or np.unique(residual_rows).size != residual_rows.size
        ):
            accounting["missing_context"] += 1
            lifecycle["row_drift_drops"] += 1
            return
        residual_by_row = {
            int(row): index for index, row in enumerate(residual_rows.tolist())
        }
        residual_values = np.zeros(candidate_rows.size, dtype=np.float32)
        for candidate_index, candidate_row in enumerate(candidate_rows.tolist()):
            residual_index = residual_by_row.get(int(candidate_row))
            if residual_index is not None:
                residual_values[candidate_index] = residual_values_all[residual_index]
        args = np.asarray(candidates.argument_coordinates, dtype=np.int32)
        if args.ndim != 2 or args.shape[0] != candidate_rows.size or args.shape[1] == 0:
            accounting["missing_context"] += 1
            lifecycle["row_drift_drops"] += 1
            return

        matched_indices: list[int] = []
        matched_event_ids: list[int] = []
        matched_bindings = []
        seen_candidates: set[int] = set()
        for index in range(int(event_ids.size)):
            delta = float(deltas[index, 0])
            if delta == 0.0 or not bool(np.isfinite(delta)):
                accounting["not_comparable"] += 1
                continue
            row = int(settlement_rows[index])
            row_candidates = np.flatnonzero(candidate_rows == row).astype(np.int32)
            if row_candidates.size != 1:
                accounting[
                    "ambiguous_binding_matches"
                    if row_candidates.size > 1
                    else "missing_context"
                ] += 1
                continue
            candidate_index = int(row_candidates[0])
            if candidate_index in seen_candidates:
                lifecycle["duplicate_candidate_drops"] += 1
                return
            target_entity_id = int(target_entity_ids[index])
            if target_entity_id == 0:
                accounting["missing_target_provenance"] += 1
                continue
            try:
                fact = SubjectVMSettlementFact(
                    row=row,
                    target_entity_id=target_entity_id,
                    argument_coordinate=int(args[candidate_index, 0]),
                    signed_delta=delta,
                )
            except ValueError:
                accounting["not_comparable"] += 1
                continue
            binding = bind_settlement_to_emission(
                candidates=candidates,
                settlement=fact,
                row_world_entity_ids=candidate_target_ids.copy(),
                emitted_residuals=residual_values,
            )
            if binding.matched_index < 0:
                key = (
                    "ambiguous_binding_matches"
                    if binding.reason == "ambiguous_binding_matches"
                    else "no_matching_emission"
                )
                accounting[key] += 1
                continue
            if int(binding.matched_index) in seen_candidates:
                lifecycle["duplicate_candidate_drops"] += 1
                return
            seen_candidates.add(int(binding.matched_index))
            matched_indices.append(int(binding.matched_index))
            matched_event_ids.append(int(event_ids[index]))
            matched_bindings.append((binding, delta))

        if not matched_indices:
            return
        owner_entity_ids = np.asarray(
            self.storage.owner_entity_id[snapshot_rows], dtype=np.uint64
        )
        owner_subject_ids = np.asarray(
            self.storage.owner_subject_id[snapshot_rows], dtype=np.uint64
        )
        if np.any(owner_entity_ids == 0) or np.any(owner_subject_ids == 0):
            lifecycle["owner_drift_drops"] += 1
            return
        serial = int(self.emission_carrier_lifecycle_serial) + 1
        carrier = SubjectVMEmissionCreditCarrierBatch(
            schema=SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA,
            serial=serial,
            staged_tick=int(batch.tick),
            snapshots=snapshots,
            matched_indices=np.asarray(matched_indices, dtype=np.int32),
            source_event_ids=np.asarray(matched_event_ids, dtype=np.uint64),
            owner_entity_ids=owner_entity_ids,
            owner_subject_ids=owner_subject_ids,
        ).normalized()
        if not self.stage_emission_carrier_lifecycle(carrier):
            return
        for binding, delta in matched_bindings:
            apply_matched_settlement_credit(
                self.storage,
                snapshots=snapshots,
                candidates=candidates,
                result=binding,
                emitted_residuals=residual_values,
                settled_signed_delta=delta,
            )
        accounting["matched"] += len(matched_indices)

    def commit_objective_events(
        self,
        batch: SubjectVMObjectiveEventBatch,
        *,
        feedback_batch: SubjectVMObjectiveEventBatch | None = None,
    ) -> SubjectVMAssociationPhysicalCostBatch | None:
        if self.storage is None:
            raise RuntimeError("subject_vm objective event requires enabled storage")
        self.last_association_physical_cost_batch = None
        self.last_prediction_settlement_batch = None
        if self.prediction_enabled:
            if self.prediction_owner is None:
                raise RuntimeError("subject_vm prediction owner is missing")
            self.last_prediction_settlement_batch = settle_predictions(
                self.storage, self.prediction_owner, batch
            )
            self.prediction_accounting.record_settlement(self.last_prediction_settlement_batch)
        if self.cfg.feedback_ingress.enabled:
            selected_feedback_batch = batch if feedback_batch is None else feedback_batch
            if int(selected_feedback_batch.tick) != int(batch.tick):
                raise ValueError("subject_vm feedback batch tick differs from objective event")
            if not np.array_equal(selected_feedback_batch.rows, batch.rows):
                raise ValueError("subject_vm feedback batch rows differ from objective event")
            commit_latest_objective_feedback(self.storage, selected_feedback_batch)
        if self.cfg.feedback_plasticity.emission_credit_binding_enabled:
            self._auto_bind_emission_credit(batch)
        if self.evaluation_ledger is not None:
            self.evaluation_ledger.observe(batch)
        if self._pending_thought_tokens is None:
            self._pending_objective_item_ids = None
            self._pending_thought_event_address_keys = None
            self._pending_thought_event_recall = None
            if (
                self.evaluation_ledger is None
                and not self.cfg.feedback_ingress.enabled
                and not self.prediction_enabled
            ):
                raise RuntimeError("subject_vm objective event has no pending thought token")
            if self.cfg.thought_event.recall.request_carry.enabled:
                self.carried_recall_request = None
            return None
        if not self.trace_enabled or self.trace_storage is None:
            raise RuntimeError("subject_vm pending thought token requires token/event trace")
        self.last_association_physical_cost_batch = self.trace_storage.append(
            batch,
            self._pending_thought_tokens,
            owner_entity_ids=self.storage.owner_entity_id,
            owner_subject_ids=self.storage.owner_subject_id,
            accounting=self.trace_accounting,
            target_candidates=self._pending_target_candidates,
            graph_storage=self.storage if self.update_safety_enabled else None,
            live_write_ledger=self.live_write_ledger,
            evaluation_ledger=self.evaluation_ledger,
        )
        if self.last_prediction_settlement_batch is not None:
            self.trace_storage.record_prediction_settlement(
                self.last_prediction_settlement_batch
            )
        if self.thought_event_arena is not None:
            parent_shape = (
                int(batch.rows.size),
                int(self.cfg.thought_event.max_parent_count),
            )
            parent_count = np.zeros(batch.rows.size, dtype=np.uint8)
            parent_event_ids = np.zeros(parent_shape, dtype=np.uint64)
            parent_weights = np.zeros(parent_shape, dtype=np.float32)
            emitted = np.asarray(self._pending_thought_tokens.emitted, dtype=bool)
            previous_internal = self._pending_previous_internal_event_ids
            if previous_internal is not None:
                previous_internal = np.asarray(previous_internal, dtype=np.uint64)
                if previous_internal.shape != (batch.rows.size,):
                    raise RuntimeError("subject_vm internal ThoughtEvent parent rows drifted before final commit")
                internal_linked = emitted & (previous_internal != 0)
                parent_count[internal_linked] = np.uint8(1)
                parent_event_ids[internal_linked, 0] = previous_internal[internal_linked]
                parent_weights[internal_linked, 0] = np.float32(1.0)
            if self._pending_thought_event_recall is not None:
                recall_selection, recall_parent_weights = self._pending_thought_event_recall
                batch_rows = np.asarray(batch.rows, dtype=np.int32)
                if not np.array_equal(batch_rows, recall_selection.rows):
                    raise RuntimeError("subject_vm recall rows drifted before event commit")
                linked = (
                    recall_selection.selected
                    & emitted
                    & (recall_parent_weights != 0.0)
                )
                for index in np.flatnonzero(linked).tolist():
                    recalled_ids = (
                        np.asarray(recall_selection.multi_event_ids, dtype=np.uint64)[index]
                        if recall_selection.multi_event_ids is not None
                        else np.asarray([recall_selection.event_ids[index]], dtype=np.uint64)
                    )
                    for recalled_id in recalled_ids.tolist():
                        if int(recalled_id) == 0:
                            continue
                        existing = parent_event_ids[index, : int(parent_count[index])]
                        if np.any(existing == np.uint64(recalled_id)):
                            continue
                        parent_slot = int(parent_count[index])
                        if parent_slot >= int(self.cfg.thought_event.max_parent_count):
                            raise RuntimeError("subject_vm final ThoughtEvent parent capacity exhausted")
                        parent_event_ids[index, parent_slot] = np.uint64(recalled_id)
                        parent_weights[index, parent_slot] = recall_parent_weights[index]
                        parent_count[index] = np.uint8(parent_slot + 1)
            evidence_ids = self._pending_causal_evidence_event_ids
            if evidence_ids is not None:
                evidence_ids = np.asarray(evidence_ids, dtype=np.uint64)
                if evidence_ids.shape != (batch.rows.size,):
                    raise RuntimeError("subject_vm causal evidence parent rows drifted before final commit")
                for index in np.flatnonzero(emitted & (evidence_ids != 0)).tolist():
                    existing = parent_event_ids[index, : int(parent_count[index])]
                    if np.any(existing == evidence_ids[index]):
                        continue
                    parent_slot = int(parent_count[index])
                    if parent_slot >= int(self.cfg.thought_event.max_parent_count):
                        raise RuntimeError("subject_vm final ThoughtEvent parent capacity exhausted")
                    parent_event_ids[index, parent_slot] = evidence_ids[index]
                    parent_weights[index, parent_slot] = np.float32(1.0)
                    parent_count[index] = np.uint8(parent_slot + 1)
            micro_cfg = self.cfg.thought_event.recall.cognitive_microstep
            if bool(micro_cfg.persist_intermediate_thought_events):
                ordinary_ids = np.asarray(batch.event_ids, dtype=np.uint64)[emitted]
                if ordinary_ids.size and np.any((ordinary_ids & THOUGHT_EVENT_INTERNAL_DOMAIN_BIT) != 0):
                    raise OverflowError("ordinary ThoughtEvent identity overlaps reserved internal-event domain")
            self.thought_event_arena.append(
                SubjectVMThoughtEventAppendBatch(
                    tick=int(batch.tick),
                    rows=np.asarray(batch.rows, dtype=np.int32),
                    event_ids=np.asarray(batch.event_ids, dtype=np.uint64),
                    entity_ids=np.asarray(batch.entity_ids, dtype=np.uint64),
                    subject_ids=np.asarray(batch.subject_ids, dtype=np.uint64),
                    emitted=np.asarray(
                        self._pending_thought_tokens.emitted, dtype=bool
                    ),
                    tokens=np.asarray(
                        self._pending_thought_tokens.tokens, dtype=np.float32
                    ),
                    parent_count=parent_count,
                    parent_event_ids=parent_event_ids,
                    parent_weights=parent_weights,
                    address_keys=(
                        None
                        if self._pending_thought_event_address_keys is None
                        else np.asarray(
                            self._pending_thought_event_address_keys, dtype=np.float32
                        )
                    ),
                    cognition_ordinals=np.full(
                        batch.rows.size, THOUGHT_EVENT_FINAL_COGNITION_ORDINAL, dtype=np.uint8
                    ),
                ),
                owner_entity_ids=self.storage.owner_entity_id,
                owner_subject_ids=self.storage.owner_subject_id,
                accounting=self.thought_event_accounting,
            )
            self._bind_committed_objective_item_sources(
                rows=np.asarray(batch.rows, dtype=np.int32),
                item_ids=self._pending_objective_item_ids,
                event_ids=np.asarray(batch.event_ids, dtype=np.uint64),
                tick=int(batch.tick),
                source_kind=int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL),
            )
            # Preserve explicit world target and relation provenance as bounded
            # recall addresses.  These are observer-neutral identity sidecars:
            # they do not expose target facts, select a future target, or infer
            # a relation.  The selected event consumer may later ingest them
            # through the working-set owner after exact event-id lookup.
            target_entity_ids = getattr(batch, "target_entity_ids", None)
            target_subject_ids = getattr(batch, "target_subject_ids", None)
            target_entities = (
                None
                if target_entity_ids is None
                else np.asarray(target_entity_ids, dtype=np.uint64)
            )
            target_subjects = (
                None
                if target_subject_ids is None
                else np.asarray(target_subject_ids, dtype=np.uint64)
            )
            # Legacy ObjectiveEvent fixtures may expose only one target
            # provenance field (usually ``target_subject_ids``).  Before the
            # explicit sidecar contract those incomplete fields were simply
            # unavailable, so retain that compatibility: do not infer a
            # target/relation from a partial pair and do not reject the event.
            # New producers that provide both fields still get strict shape
            # validation below.
            if target_entities is None or target_subjects is None:
                target_entities = None
                target_subjects = None
            elif (
                target_entities.shape != (batch.rows.size,)
                or target_subjects.shape != (batch.rows.size,)
            ):
                raise ValueError("subject_vm ThoughtEvent target provenance must align")
            relation_fields = (
                getattr(batch, "relation_reference_slots", None),
                getattr(batch, "relation_reference_event_ids", None),
                getattr(batch, "relation_source_entity_ids", None),
                getattr(batch, "relation_target_entity_ids", None),
                getattr(batch, "relation_source_subject_ids", None),
                getattr(batch, "relation_target_subject_ids", None),
            )
            explicit_relations = any(value is not None for value in relation_fields)
            if explicit_relations and any(value is None for value in relation_fields):
                raise ValueError("subject_vm ThoughtEvent relation provenance fields must be paired")
            relation_arrays = (
                tuple(
                    np.asarray(value)
                    for value in relation_fields
                )
                if explicit_relations
                else None
            )
            for index in np.flatnonzero(emitted).tolist():
                has_target = (
                    target_entities is not None
                    and int(target_entities[index]) != 0
                    and int(target_subjects[index]) != 0
                )
                if has_target:
                    self.thought_event_arena.tag_event_entities(
                        int(batch.rows[index]),
                        int(batch.event_ids[index]),
                        [int(target_entities[index])],
                    )
                explicit_relation = False
                if relation_arrays is not None:
                    relation_slot, relation_id, source_id, target_id, source_subject, target_subject = (
                        array[index] for array in relation_arrays
                    )
                    explicit_relation = int(relation_slot) >= 0
                    if explicit_relation:
                        self.thought_event_arena.tag_event_relations(
                            int(batch.rows[index]),
                            int(batch.event_ids[index]),
                            relation_event_ids=np.asarray([int(relation_id)], dtype=np.uint64),
                            relation_event_ticks=np.asarray([int(batch.tick)], dtype=np.int64),
                            source_entity_ids=np.asarray([int(source_id)], dtype=np.uint64),
                            target_entity_ids=np.asarray([int(target_id)], dtype=np.uint64),
                            source_subject_ids=np.asarray([int(source_subject)], dtype=np.uint64),
                            target_subject_ids=np.asarray([int(target_subject)], dtype=np.uint64),
                        )
                # For legacy target-only events, preserve the existing
                # source/target relation fallback.  An explicit relation
                # sidecar takes precedence and is never overwritten.
                if has_target and not explicit_relation:
                    source_entity = int(batch.entity_ids[index])
                    target_entity = int(target_entities[index])
                    if source_entity != target_entity:
                        self.thought_event_arena.tag_event_relations(
                            int(batch.rows[index]),
                            int(batch.event_ids[index]),
                            relation_event_ids=np.asarray([int(batch.event_ids[index])], dtype=np.uint64),
                            relation_event_ticks=np.asarray([int(batch.tick)], dtype=np.int64),
                            source_entity_ids=np.asarray([source_entity], dtype=np.uint64),
                            target_entity_ids=np.asarray([target_entity], dtype=np.uint64),
                            source_subject_ids=np.asarray([int(batch.subject_ids[index])], dtype=np.uint64),
                            target_subject_ids=np.asarray([int(target_subjects[index])], dtype=np.uint64),
                        )
        self._stage_carried_recall_request(batch)
        self._pending_thought_tokens = None
        self._pending_objective_item_ids = None
        self._pending_thought_event_address_keys = None
        self._pending_target_candidates = None
        self._pending_thought_event_recall = None
        self._pending_previous_internal_event_ids = None
        self._pending_causal_evidence_event_ids = None
        return self.last_association_physical_cost_batch

    def commit_internal_thought_events(
        self,
        metadata: SubjectVMPendingActivationMetadata,
        *,
        tick: int,
        cognition_ordinal: int,
    ) -> np.ndarray:
        """Materialize one continuing microstep activation as ordinary ThoughtEvents.

        This writes only to the existing ThoughtEvent arena. It creates no
        ObjectiveEvent/trace event and performs no world or learning update.
        Returned IDs align with ``metadata.rows``; zero marks a non-emitted row.
        """
        if self.storage is None or self.thought_event_arena is None:
            raise RuntimeError("intermediate ThoughtEvent persistence requires enabled storage and arena")
        micro_cfg = self.cfg.thought_event.recall.cognitive_microstep
        if not bool(micro_cfg.persist_intermediate_thought_events):
            raise RuntimeError("intermediate ThoughtEvent persistence is not enabled")
        tokens = metadata.thought_tokens
        if tokens is None:
            raise RuntimeError("intermediate ThoughtEvent persistence requires pending thought tokens")
        rows = np.asarray(metadata.rows, dtype=np.int32)
        if not np.array_equal(rows, np.asarray(tokens.rows, dtype=np.int32)):
            raise RuntimeError("intermediate ThoughtEvent token rows drifted")
        emitted = np.asarray(tokens.emitted, dtype=bool)
        entity_ids = np.asarray(self.storage.owner_entity_id[rows], dtype=np.uint64)
        subject_ids = np.asarray(self.storage.owner_subject_id[rows], dtype=np.uint64)
        event_ids = np.zeros(rows.size, dtype=np.uint64)
        if np.any(emitted):
            event_ids[emitted] = make_internal_thought_event_ids(
                entity_ids[emitted], tick=int(tick), cognition_ordinal=int(cognition_ordinal)
            )
        parent_shape = (rows.size, int(self.cfg.thought_event.max_parent_count))
        parent_count = np.zeros(rows.size, dtype=np.uint8)
        parent_event_ids = np.zeros(parent_shape, dtype=np.uint64)
        parent_weights = np.zeros(parent_shape, dtype=np.float32)
        previous_internal = metadata.previous_internal_event_ids
        if previous_internal is not None:
            previous_internal = np.asarray(previous_internal, dtype=np.uint64)
            if previous_internal.shape != (rows.size,):
                raise RuntimeError("intermediate ThoughtEvent previous-parent shape drifted")
            linked = emitted & (previous_internal != 0)
            parent_event_ids[linked, 0] = previous_internal[linked]
            parent_weights[linked, 0] = np.float32(1.0)
            parent_count[linked] = np.uint8(1)
        if metadata.recall_selection is not None and metadata.recall_parent_weights is not None:
            selection = metadata.recall_selection
            recall_weights = np.asarray(metadata.recall_parent_weights, dtype=np.float32)
            if not np.array_equal(np.asarray(selection.rows, dtype=np.int32), rows):
                raise RuntimeError("intermediate ThoughtEvent recall rows drifted")
            linked = np.asarray(selection.selected, dtype=bool) & emitted & (recall_weights != 0.0)
            for index in np.flatnonzero(linked).tolist():
                recalled_ids = (
                    np.asarray(selection.multi_event_ids, dtype=np.uint64)[index]
                    if selection.multi_event_ids is not None
                    else np.asarray([np.asarray(selection.event_ids, dtype=np.uint64)[index]], dtype=np.uint64)
                )
                for recalled_id in recalled_ids.tolist():
                    if int(recalled_id) == 0:
                        continue
                    existing = parent_event_ids[index, : int(parent_count[index])]
                    if np.any(existing == np.uint64(recalled_id)):
                        continue
                    slot = int(parent_count[index])
                    if slot >= int(self.cfg.thought_event.max_parent_count):
                        raise RuntimeError("subject_vm intermediate ThoughtEvent parent capacity exhausted")
                    parent_event_ids[index, slot] = np.uint64(recalled_id)
                    parent_weights[index, slot] = recall_weights[index]
                    parent_count[index] = np.uint8(slot + 1)
        evidence_ids = metadata.causal_evidence_event_ids
        if evidence_ids is not None:
            evidence_ids = np.asarray(evidence_ids, dtype=np.uint64)
            if evidence_ids.shape != (rows.size,):
                raise RuntimeError("intermediate ThoughtEvent causal-evidence shape drifted")
            for index in np.flatnonzero(emitted & (evidence_ids != 0)).tolist():
                existing = parent_event_ids[index, : int(parent_count[index])]
                if np.any(existing == evidence_ids[index]):
                    continue
                slot = int(parent_count[index])
                if slot >= int(self.cfg.thought_event.max_parent_count):
                    raise RuntimeError("intermediate ThoughtEvent parent capacity exhausted")
                parent_event_ids[index, slot] = evidence_ids[index]
                parent_weights[index, slot] = np.float32(1.0)
                parent_count[index] = np.uint8(slot + 1)
        self.thought_event_arena.append(
            SubjectVMThoughtEventAppendBatch(
                tick=int(tick), rows=rows.copy(), event_ids=event_ids,
                entity_ids=entity_ids, subject_ids=subject_ids, emitted=emitted.copy(),
                tokens=np.asarray(tokens.tokens, dtype=np.float32).copy(),
                parent_count=parent_count, parent_event_ids=parent_event_ids,
                parent_weights=parent_weights,
                address_keys=(None if metadata.address_keys is None else np.asarray(metadata.address_keys, dtype=np.float32).copy()),
                cognition_ordinals=np.full(rows.size, np.uint8(cognition_ordinal), dtype=np.uint8),
            ),
            owner_entity_ids=self.storage.owner_entity_id,
            owner_subject_ids=self.storage.owner_subject_id,
            accounting=self.thought_event_accounting,
        )
        self._bind_committed_objective_item_sources(
            rows=rows,
            item_ids=metadata.objective_item_ids,
            event_ids=event_ids,
            tick=int(tick),
            source_kind=int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_INTERNAL),
        )
        return event_ids

    @staticmethod
    def attach_previous_internal_event_ids(
        metadata: SubjectVMPendingActivationMetadata, event_ids: np.ndarray
    ) -> SubjectVMPendingActivationMetadata:
        ids = np.asarray(event_ids, dtype=np.uint64)
        if ids.shape != np.asarray(metadata.rows).shape:
            raise ValueError("subject_vm internal ThoughtEvent IDs must align with pending rows")
        return SubjectVMPendingActivationMetadata(
            rows=np.asarray(metadata.rows, dtype=np.int32).copy(),
            objective_item_ids=(
                None
                if metadata.objective_item_ids is None
                else np.asarray(metadata.objective_item_ids, dtype=np.uint64).copy()
            ),
            thought_tokens=metadata.thought_tokens, address_keys=metadata.address_keys,
            target_candidates=metadata.target_candidates, recall_selection=metadata.recall_selection,
            recall_parent_weights=metadata.recall_parent_weights,
            previous_internal_event_ids=ids.copy(), causal_evidence_event_ids=metadata.causal_evidence_event_ids,
            policy_causal_trace=metadata.policy_causal_trace,
        )

    def take_pending_activation_metadata(self) -> SubjectVMPendingActivationMetadata:
        """Detach one activation's pending final-candidate metadata.

        Used only by the bounded scheduler to freeze rows that have already
        stopped while a disjoint subset continues thinking.  The returned
        object is transient and must be restored before ordinary commit.
        """
        if self._pending_thought_tokens is None:
            raise RuntimeError("subject_vm pending activation metadata requires thought tokens")
        rows = np.asarray(self._pending_thought_tokens.rows, dtype=np.int32).copy()
        selection = None
        weights = None
        if self._pending_thought_event_recall is not None:
            selection, weights = self._pending_thought_event_recall
        metadata = SubjectVMPendingActivationMetadata(
            rows=rows,
            objective_item_ids=(
                None
                if self._pending_objective_item_ids is None
                else np.asarray(self._pending_objective_item_ids, dtype=np.uint64).copy()
            ),
            thought_tokens=self._pending_thought_tokens,
            address_keys=self._pending_thought_event_address_keys,
            target_candidates=self._pending_target_candidates,
            recall_selection=selection, recall_parent_weights=weights,
            previous_internal_event_ids=self._pending_previous_internal_event_ids,
            causal_evidence_event_ids=self._pending_causal_evidence_event_ids,
            policy_causal_trace=self._pending_policy_causal_trace,
        )
        self.discard_pending_activation_metadata()
        return metadata

    def restore_pending_activation_metadata(
        self, metadata: SubjectVMPendingActivationMetadata
    ) -> None:
        if (
            self._pending_thought_tokens is not None
            or self._pending_objective_item_ids is not None
            or self._pending_thought_event_address_keys is not None
            or self._pending_target_candidates is not None
            or self._pending_thought_event_recall is not None
            or self._pending_previous_internal_event_ids is not None
            or self._pending_causal_evidence_event_ids is not None
            or self._pending_policy_causal_trace is not None
        ):
            raise RuntimeError("subject_vm cannot restore pending metadata over an existing activation")
        self._pending_thought_tokens = metadata.thought_tokens
        self._pending_objective_item_ids = (
            None
            if metadata.objective_item_ids is None
            else np.asarray(metadata.objective_item_ids, dtype=np.uint64).copy()
        )
        self._pending_thought_event_address_keys = metadata.address_keys
        self._pending_target_candidates = metadata.target_candidates
        self._pending_thought_event_recall = (
            None
            if metadata.recall_selection is None or metadata.recall_parent_weights is None
            else (metadata.recall_selection, metadata.recall_parent_weights)
        )
        self._pending_previous_internal_event_ids = (
            None if metadata.previous_internal_event_ids is None
            else np.asarray(metadata.previous_internal_event_ids, dtype=np.uint64).copy()
        )
        self._pending_causal_evidence_event_ids = (
            None if metadata.causal_evidence_event_ids is None
            else np.asarray(metadata.causal_evidence_event_ids, dtype=np.uint64).copy()
        )
        self._pending_policy_causal_trace = metadata.policy_causal_trace

    @staticmethod
    def subset_pending_activation_metadata(
        metadata: SubjectVMPendingActivationMetadata, rows: np.ndarray
    ) -> SubjectVMPendingActivationMetadata:
        return _slice_pending_metadata(metadata, rows)

    @staticmethod
    def merge_pending_activation_metadata(
        parts: list[SubjectVMPendingActivationMetadata], *, row_order: np.ndarray
    ) -> SubjectVMPendingActivationMetadata:
        return _merge_pending_metadata(parts, row_order=row_order)

    def discard_pending_thought_tokens(self) -> None:
        self._pending_thought_tokens = None
        self._pending_objective_item_ids = None
        self._pending_thought_event_address_keys = None
        self._pending_target_candidates = None
        self._pending_thought_event_recall = None
        self._pending_previous_internal_event_ids = None
        self._pending_causal_evidence_event_ids = None

    def discard_pending_activation_metadata(self) -> None:
        """Discard one transient activation before a bounded internal microstep.

        This is not an ObjectiveEvent/ThoughtEvent commit.  It clears only
        metadata that would otherwise make a second same-tick activation
        illegal; graph node state produced by the activation is intentionally
        retained as the cognitive state carried into the next internal step.
        """
        self.discard_pending_thought_tokens()
        self._pending_policy_causal_trace = None

    def neutralize_recall_structure(self, rows: np.ndarray | None = None) -> dict[str, int]:
        if self.storage is None:
            return {"neutralized_recall_paths": 0, "neutralized_edges": 0, "excess_recall_paths": 0}
        report = self.storage.neutralize_invalid_recall_structure(rows)
        self.thought_event_recall_accounting.neutralized_recall_paths += int(report["neutralized_recall_paths"])
        self.thought_event_recall_accounting.neutralized_edges += int(report["neutralized_edges"])
        cfg = self.cfg.thought_event.recall.structure_evolution.phenotype_cost
        if cfg.enabled:
            self.thought_event_recall_accounting.counted_structure_neutralization_cost_units += (
                int(report["neutralized_recall_paths"]) * int(cfg.neutralized_path_cost_units)
                + int(report["neutralized_edges"]) * int(cfg.neutralized_edge_cost_units)
            )
        return report

    def _initialize_birth_runtime_owners(
        self,
        child_rows: np.ndarray,
        entity_ids: np.ndarray,
        subject_ids: np.ndarray,
    ) -> None:
        children = np.asarray(child_rows, dtype=np.int32)
        if self.trace_storage is not None:
            self.trace_storage.initialize_rows(children)
        if self.thought_event_arena is not None:
            self.thought_event_arena.initialize_rows(children)
        if self.live_write_ledger is not None:
            self.live_write_ledger.initialize_rows(children)
        if self.evaluation_ledger is not None:
            self.evaluation_ledger.initialize_rows(children)
        if self.prediction_owner is not None:
            self.prediction_owner.initialize_rows(
                children, entity_ids[children], subject_ids[children]
            )
        if self.entity_relation_working_set_owner is not None:
            self.entity_relation_working_set_owner.initialize_rows(
                children, entity_ids[children], subject_ids[children]
            )

    def inherit_births(
        self,
        parent_rows: np.ndarray,
        child_rows: np.ndarray,
        entity_ids: np.ndarray,
        subject_ids: np.ndarray,
        *,
        run_seed: int | None = None,
        tick: int | None = None,
    ) -> None:
        if self.storage is None or np.asarray(child_rows).size == 0:
            return
        if self.genome_organization is not None:
            self.genome_organization.validate_against_storage(self.storage)
            relation_mutation_enabled = (
                self.cfg.genome_organization.linkage.mutation.enabled
                or self.cfg.genome_organization.ownership.mutation.enabled
            )
            if relation_mutation_enabled and (run_seed is None or tick is None):
                raise ValueError("GenomeOrganization relation mutation requires birth run_seed and tick")
        if not self.cfg.inherit_structure_on_birth:
            self.storage.initialize_rows(
                child_rows, entity_ids[child_rows], subject_ids[child_rows]
            )
        else:
            inherit_birth_rows(
                self.storage,
                parent_rows=parent_rows,
                child_rows=child_rows,
                child_entity_ids=entity_ids[child_rows],
                child_subject_ids=subject_ids[child_rows],
                accounting=self.thought_event_recall_accounting,
                topology_evolution_accounting=self.topology_evolution_accounting,
                node_local_mutation_linkage_accounting=self.node_local_mutation_linkage_accounting,
                feedback_ingress_accounting=self.feedback_ingress_accounting,
                feedback_plasticity_accounting=self.feedback_plasticity_accounting,
                signal_projection_accounting=self.signal_projection_accounting,
                epistemic_readback_accounting=self.epistemic_readback_accounting,
                signal_target_projection_accounting=self.signal_target_projection_accounting,
            )
        if self.genome_organization is not None:
            children = np.asarray(child_rows, dtype=np.int32)
            parents = np.asarray(parent_rows, dtype=np.int32)
            self.genome_organization.inherit_single_parent(parents, children)
            relation_mutation_enabled = (
                self.cfg.genome_organization.linkage.mutation.enabled
                or self.cfg.genome_organization.ownership.mutation.enabled
            )
            if relation_mutation_enabled:
                assert run_seed is not None and tick is not None
                self.genome_organization.mutate_birth_rows(
                    children, run_seed=int(run_seed), tick=int(tick),
                    entity_ids=entity_ids, subject_ids=subject_ids,
                )
            self.genome_organization.rebuild_plans(children, self.storage)
            self.genome_organization.validate_against_storage(self.storage)
        self._initialize_birth_runtime_owners(child_rows, entity_ids, subject_ids)

    def inherit_recombined_births(
        self,
        parent_a_rows: np.ndarray,
        parent_b_rows: np.ndarray,
        child_rows: np.ndarray,
        entity_ids: np.ndarray,
        subject_ids: np.ndarray,
        *,
        run_seed: int,
        tick: int | None = None,
    ) -> None:
        """Install optional two-parent structural heredity after BODY IDs exist.

        This method does not choose mates or charge reproduction cost.  Its
        callers must already hold a validated canonical genetic-parentage plan.
        Recombination/compiler/mutation execute first on a scratch clone; live
        child rows and accounting are published only after the complete batch
        succeeds, so a later invalid child cannot leave an earlier half-birth.
        """
        if self.storage is None or np.asarray(child_rows).size == 0:
            return
        first = np.asarray(parent_a_rows, dtype=np.int32)
        second = np.asarray(parent_b_rows, dtype=np.int32)
        children = np.asarray(child_rows, dtype=np.int32)
        if any(value.ndim != 1 for value in (first, second, children)):
            raise ValueError("SubjectVM recombinant birth rows must be one-dimensional")
        if len({first.size, second.size, children.size}) != 1:
            raise ValueError("SubjectVM recombinant birth rows must have the same length")
        child_entities = np.asarray(entity_ids[children], dtype=np.uint64)
        child_subjects = np.asarray(subject_ids[children], dtype=np.uint64)
        if np.any(child_entities == 0) or np.any(child_subjects == 0):
            raise ValueError("SubjectVM recombinant births require stable child identities")
        if self.genome_organization is not None:
            self.genome_organization.validate_against_storage(self.storage)
            if (
                self.cfg.genome_organization.linkage.mutation.enabled
                or self.cfg.genome_organization.ownership.mutation.enabled
            ) and tick is None:
                raise ValueError("GenomeOrganization relation mutation requires birth tick")

        if not self.cfg.inherit_structure_on_birth:
            self.storage.initialize_rows(children, child_entities, child_subjects)
            self._initialize_birth_runtime_owners(children, entity_ids, subject_ids)
            return

        scratch = self.storage.clone()
        scratch_genome_organization = (
            None
            if self.genome_organization is None
            else self.genome_organization.clone(storage=scratch)
        )
        recombination_cfg = FixedLocusRecombinationConfig(
            schema=FIXED_LOCUS_RECOMBINATION_SCHEMA,
            enabled=True,
        )
        mutation_seeds = np.empty(children.size, dtype=np.uint64)
        scratch_recombination_accounting = copy.deepcopy(self.recombination_accounting)
        scratch_recall_accounting = copy.deepcopy(self.thought_event_recall_accounting)
        scratch_topology_accounting = copy.deepcopy(self.topology_evolution_accounting)
        scratch_linkage_accounting = copy.deepcopy(self.node_local_mutation_linkage_accounting)
        scratch_feedback_ingress_accounting = copy.deepcopy(self.feedback_ingress_accounting)
        scratch_feedback_plasticity_accounting = copy.deepcopy(self.feedback_plasticity_accounting)
        scratch_signal_projection_accounting = copy.deepcopy(self.signal_projection_accounting)
        scratch_epistemic_readback_accounting = copy.deepcopy(
            self.epistemic_readback_accounting
        )
        scratch_signal_target_projection_accounting = copy.deepcopy(
            self.signal_target_projection_accounting
        )

        for index, (parent_a, parent_b, child, child_entity, child_subject) in enumerate(
            zip(
                first.tolist(),
                second.tolist(),
                children.tolist(),
                child_entities.tolist(),
                child_subjects.tolist(),
                strict=True,
            )
        ):
            if scratch_genome_organization is None:
                result = recombine_subject_vm_fixed_loci(
                    cfg=recombination_cfg,
                    parent_a_storage=scratch, parent_a_row=int(parent_a),
                    parent_b_storage=scratch, parent_b_row=int(parent_b),
                    child_storage=scratch, child_row=int(child),
                    child_entity_id=int(child_entity), child_subject_id=int(child_subject),
                    run_seed=int(run_seed),
                )
            else:
                parentage = canonicalize_two_parentage(
                    parent_a_entity_id=int(scratch.owner_entity_id[int(parent_a)]),
                    parent_a_subject_id=int(scratch.owner_subject_id[int(parent_a)]),
                    parent_b_entity_id=int(scratch.owner_entity_id[int(parent_b)]),
                    parent_b_subject_id=int(scratch.owner_subject_id[int(parent_b)]),
                )
                base_node_origins, base_edge_origins = subject_vm_fixed_locus_origin_masks(
                    cfg=recombination_cfg, parentage=parentage, run_seed=int(run_seed),
                    child_entity_id=int(child_entity), child_subject_id=int(child_subject),
                    node_count=scratch.node_capacity, edge_count=scratch.edge_capacity,
                )
                origin_plan = scratch_genome_organization.linked_origin_plan(
                    parent_a_row=int(parent_a), parent_b_row=int(parent_b), parentage=parentage,
                    node_origin_parent_index=base_node_origins,
                    edge_origin_parent_index=base_edge_origins,
                )
                result = recombine_subject_vm_fixed_loci(
                    cfg=recombination_cfg,
                    parent_a_storage=scratch, parent_a_row=int(parent_a),
                    parent_b_storage=scratch, parent_b_row=int(parent_b),
                    child_storage=scratch, child_row=int(child),
                    child_entity_id=int(child_entity), child_subject_id=int(child_subject),
                    run_seed=int(run_seed),
                    node_origin_parent_index=origin_plan.node_origin_parent_index,
                    edge_origin_parent_index=origin_plan.edge_origin_parent_index,
                )
                scratch_genome_organization.inherit_recombined(
                    parent_a_row=int(parent_a), parent_b_row=int(parent_b), child_row=int(child),
                    parentage=result.parentage,
                    node_origin_parent_index=result.node_origin_parent_index,
                    edge_origin_parent_index=result.edge_origin_parent_index,
                )
            scratch_recombination_accounting.record(result.load)
            mutation_seeds[index] = np.uint64(
                canonical_parent_pair_mutation_seed(
                    parentage=result.parentage,
                    child_entity_id=int(child_entity),
                    child_subject_id=int(child_subject),
                )
            )

        # Ordinary birth mutators remain the sole post-inheritance mutation
        # owners.  The only E2 change is a canonical pair-derived identity seed;
        # single-parent inherit_births keeps its historical seed path unchanged.
        mutate_birth_rows(
            scratch,
            parent_rows=first,
            child_rows=children,
            child_entity_ids=child_entities,
            child_subject_ids=child_subjects,
            mutation_identity_seeds=mutation_seeds,
            accounting=scratch_recall_accounting,
            topology_evolution_accounting=scratch_topology_accounting,
            node_local_mutation_linkage_accounting=scratch_linkage_accounting,
            feedback_ingress_accounting=scratch_feedback_ingress_accounting,
            feedback_plasticity_accounting=scratch_feedback_plasticity_accounting,
            signal_projection_accounting=scratch_signal_projection_accounting,
            epistemic_readback_accounting=scratch_epistemic_readback_accounting,
            signal_target_projection_accounting=scratch_signal_target_projection_accounting,
        )
        if scratch_genome_organization is not None:
            relation_mutation_enabled = (
                self.cfg.genome_organization.linkage.mutation.enabled
                or self.cfg.genome_organization.ownership.mutation.enabled
            )
            if relation_mutation_enabled:
                if tick is None:
                    raise ValueError("GenomeOrganization relation mutation requires birth tick")
                scratch_genome_organization.mutate_birth_rows(
                    children, run_seed=int(run_seed), tick=int(tick),
                    entity_ids=entity_ids, subject_ids=subject_ids,
                )
            scratch_genome_organization.rebuild_plans(children, scratch)
            scratch_genome_organization.validate_against_storage(scratch)

        # Publish only after the whole scratch batch validates.  initialize_rows
        # resets all acquired/dynamic child state; only heritable structural
        # arrays are then copied from the accepted scratch phenotype.
        self.storage.initialize_rows(children, child_entities, child_subjects)
        for name in self.storage.structural_array_names():
            getattr(self.storage, name)[children] = getattr(scratch, name)[children]
        self.storage.validate_internal()
        if scratch_genome_organization is not None:
            self.genome_organization = scratch_genome_organization
            self.genome_organization.validate_against_storage(self.storage)

        for live, staged in (
            (self.recombination_accounting, scratch_recombination_accounting),
            (self.thought_event_recall_accounting, scratch_recall_accounting),
            (self.topology_evolution_accounting, scratch_topology_accounting),
            (self.node_local_mutation_linkage_accounting, scratch_linkage_accounting),
            (self.feedback_ingress_accounting, scratch_feedback_ingress_accounting),
            (self.feedback_plasticity_accounting, scratch_feedback_plasticity_accounting),
            (self.signal_projection_accounting, scratch_signal_projection_accounting),
            (self.epistemic_readback_accounting, scratch_epistemic_readback_accounting),
            (self.signal_target_projection_accounting, scratch_signal_target_projection_accounting),
        ):
            live.__dict__.clear()
            live.__dict__.update(copy.deepcopy(staged.__dict__))

        self._initialize_birth_runtime_owners(children, entity_ids, subject_ids)

    def release_deaths(
        self,
        rows: np.ndarray,
        entity_ids: np.ndarray,
        subject_ids: np.ndarray,
    ) -> None:
        normalized = np.asarray(rows, dtype=np.int32)
        if self.storage is None or normalized.size == 0:
            return
        pending = self._staged_emission_carrier_lifecycle
        if pending is not None and np.intersect1d(
            np.asarray(pending.snapshots.rows, dtype=np.int32), normalized
        ).size:
            self._drop_emission_carrier_lifecycle("remap")
        if self.trace_storage is not None:
            self.trace_storage.clear_rows(normalized)
        if self.thought_event_arena is not None:
            self.thought_event_arena.clear_rows(normalized)
        if self.live_write_ledger is not None:
            self.live_write_ledger.clear_rows(normalized)
        if self.evaluation_ledger is not None:
            self.evaluation_ledger.clear_rows(normalized)
        if self.prediction_owner is not None:
            self.prediction_owner.clear_rows(normalized)
        if self.entity_relation_working_set_owner is not None:
            self.entity_relation_working_set_owner.clear_rows(normalized)
            self.entity_relation_working_set_owner.invalidate_dead_objective_item_targets(
                entity_ids[normalized], subject_ids[normalized]
            )
        if self.interaction_event_reception_owner is not None:
            self.interaction_event_reception_owner.release_subjects(subject_ids[normalized])
        if self.genome_organization is not None:
            self.genome_organization.clear_rows(normalized)
        release_dead_rows(
            self.storage,
            rows=normalized,
            expected_entity_ids=entity_ids[normalized],
            expected_subject_ids=subject_ids[normalized],
        )

    def compact_rows(
        self, source_rows: np.ndarray, destination_rows: np.ndarray
    ) -> None:
        if self.storage is None:
            return
        pending = self._staged_emission_carrier_lifecycle
        if pending is not None:
            pending_rows = np.asarray(pending.snapshots.rows, dtype=np.int32)
            if np.intersect1d(pending_rows, np.asarray(source_rows, dtype=np.int32)).size or np.intersect1d(
                pending_rows, np.asarray(destination_rows, dtype=np.int32)
            ).size:
                self._drop_emission_carrier_lifecycle("remap")
        self.storage.move_rows(source_rows, destination_rows)
        if self.genome_organization is not None:
            self.genome_organization.move_rows(source_rows, destination_rows, self.storage)
        if self.trace_storage is not None:
            self.trace_storage.move_rows(source_rows, destination_rows)
        if self.thought_event_arena is not None:
            self.thought_event_arena.move_rows(source_rows, destination_rows)
        if self.live_write_ledger is not None:
            self.live_write_ledger.move_rows(source_rows, destination_rows)
        if self.evaluation_ledger is not None:
            self.evaluation_ledger.move_rows(source_rows, destination_rows)
        if self.prediction_owner is not None:
            self.prediction_owner.move_rows(source_rows, destination_rows)
        if self.entity_relation_working_set_owner is not None:
            self.entity_relation_working_set_owner.move_rows(
                source_rows, destination_rows
            )

    def validate_owners(
        self,
        alive: np.ndarray,
        entity_ids: np.ndarray,
        subject_ids: np.ndarray,
    ) -> None:
        if self.storage is not None:
            self.storage.validate_owners(alive, entity_ids, subject_ids)
        if self.genome_organization is not None:
            assert self.storage is not None
            self.genome_organization.validate_against_storage(self.storage)
        pending = self._staged_emission_carrier_lifecycle
        if pending is not None:
            pending_rows = np.asarray(pending.snapshots.rows, dtype=np.int32)
            alive_arr = np.asarray(alive, dtype=bool)
            entity_arr = np.asarray(entity_ids, dtype=np.uint64)
            subject_arr = np.asarray(subject_ids, dtype=np.uint64)
            if (
                np.any(pending_rows < 0)
                or np.any(pending_rows >= alive_arr.size)
                or not np.all(alive_arr[pending_rows])
                or not np.array_equal(entity_arr[pending_rows], pending.owner_entity_ids)
                or not np.array_equal(subject_arr[pending_rows], pending.owner_subject_ids)
            ):
                self._drop_emission_carrier_lifecycle("owner_drift")
        if self.thought_event_arena is not None:
            self.thought_event_arena.validate_owners(alive, entity_ids, subject_ids)
        if self.prediction_owner is not None:
            self.prediction_owner.validate_owners(alive, entity_ids, subject_ids)
        if self.entity_relation_working_set_owner is not None:
            self.entity_relation_working_set_owner.validate_owners(
                alive, entity_ids, subject_ids
            )

    def snapshot_state(self) -> dict[str, Any] | None:
        if self.storage is None:
            return None
        if self.last_epistemic_readback_physical_cost_batch is not None:
            raise RuntimeError(
                "subject_vm cannot checkpoint unsettled epistemic readback physical cost"
            )
        if (
            self._pending_thought_tokens is not None
            or self._pending_objective_item_ids is not None
            or self._pending_thought_event_address_keys is not None
            or self._pending_target_candidates is not None
            or self._pending_thought_event_recall is not None
            or self._pending_previous_internal_event_ids is not None
            or self._pending_policy_causal_trace is not None
        ):
            raise RuntimeError("subject_vm cannot checkpoint a partial activation phase")
        payload: dict[str, Any] = {
            "schema": RUNTIME_SCHEMA,
            "restore_mode": self.restore_mode,
            "device_contract": self.device_contract.schema,
            "activation_accounting": asdict(self.activation_accounting),
            "founder_initialization_accounting": asdict(self.founder_initialization_accounting),
            "topology_evolution_accounting": asdict(self.topology_evolution_accounting),
            "feedback_ingress_accounting": asdict(self.feedback_ingress_accounting),
            "feedback_plasticity_accounting": asdict(self.feedback_plasticity_accounting),
            "legacy_emission_carrier_pending": (
                None
                if self._staged_emission_carriers is None
                else self._staged_emission_carriers.snapshot_state()
            ),
            "emission_credit_scheduling_accounting": dict(
                self.emission_credit_scheduling_accounting
            ),
            "emission_carrier_accounting": dict(self.emission_carrier_accounting),
            "emission_carrier_lifecycle_accounting": dict(
                self.emission_carrier_lifecycle_accounting
            ),
            "emission_carrier_lifecycle_serial": int(
                self.emission_carrier_lifecycle_serial
            ),
            "signal_projection_accounting": asdict(self.signal_projection_accounting),
            "epistemic_readback_accounting": asdict(self.epistemic_readback_accounting),
            "signal_target_projection_accounting": asdict(self.signal_target_projection_accounting),
            "structured_operation_field_readout_accounting": asdict(
                self.structured_operation_field_readout_accounting
            ),
            "prediction_accounting": asdict(self.prediction_accounting),
            "carried_recall_request_pending": self.carried_recall_request is not None,
            "candidate_residual_pending": _candidate_residual_snapshot(
                self._staged_candidate_residuals
            ),
            "candidate_residual_last_staged": _candidate_residual_snapshot(
                self.last_staged_candidate_residuals
            ),
            "storage": self.storage.snapshot_state(),
        }
        if self.genome_organization is not None:
            payload["genome_organization"] = self.genome_organization.snapshot_state()
        recombination_accounting = asdict(self.recombination_accounting)
        if any(recombination_accounting.values()):
            payload["recombination_accounting"] = recombination_accounting
        linkage_accounting = asdict(self.node_local_mutation_linkage_accounting)
        if self.cfg.node_local_mutation_linkage.enabled or any(linkage_accounting.values()):
            payload["node_local_mutation_linkage_accounting"] = linkage_accounting
        if self.prediction_owner is not None:
            payload["prediction_owner"] = self.prediction_owner.snapshot_state()
        if self.entity_relation_working_set_owner is not None:
            payload["entity_relation_working_set"] = (
                self.entity_relation_working_set_owner.snapshot_state()
            )
        if self.carried_recall_request is not None:
            payload["carried_recall_request"] = self.carried_recall_request.snapshot_state()
        if self.interaction_event_reception_owner is not None:
            payload["interaction_event_reception"] = self.interaction_event_reception_owner.snapshot_state()
        if self.trace_enabled:
            assert self.trace_storage is not None
            payload["trace_accounting"] = asdict(self.trace_accounting)
            payload["trace_storage"] = self.trace_storage.snapshot_state()
        if self.thought_event_arena is not None:
            payload["thought_event_accounting"] = asdict(
                self.thought_event_accounting
            )
            payload["thought_event_arena"] = (
                self.thought_event_arena.snapshot_state()
            )
            if self.thought_event_recall_enabled:
                payload["thought_event_recall_accounting"] = asdict(
                    self.thought_event_recall_accounting
                )
        if self.recall_evidence_lifecycle_enabled:
            payload["evidence_lifecycle_accounting"] = asdict(
                self.evidence_lifecycle_accounting
            )
            payload["recall_carry_serial"] = int(self.recall_carry_serial)
        if self.eligibility_enabled:
            payload["eligibility_accounting"] = asdict(
                self.eligibility_accounting
            )
        if self.live_write_ledger is not None:
            payload["live_write_ledger"] = self.live_write_ledger.snapshot_state()
        if self.evaluation_ledger is not None:
            payload["evaluation_ledger"] = self.evaluation_ledger.snapshot_state()
        if self.emission_carrier_lifecycle_enabled and self._staged_emission_carrier_lifecycle is not None:
            payload["emission_carrier_lifecycle_pending"] = (
                self._staged_emission_carrier_lifecycle.snapshot_state()
            )
        return payload

    @classmethod
    def restore(
        cls,
        cfg: SubjectVMConfig,
        *,
        entity_capacity: int,
        payload: dict[str, Any] | None,
        alive: np.ndarray,
        entity_ids: np.ndarray,
        subject_ids: np.ndarray,
        run_seed: int | None = None,
    ) -> "SubjectVMRuntime":
        rows = np.flatnonzero(np.asarray(alive, dtype=bool)).astype(np.int32)
        if not cfg.enabled:
            if payload not in (None, {}):
                raise ValueError("disabled subject_vm cannot restore enabled storage")
            return cls(cfg, entity_capacity, None, restore_mode="disabled")
        if payload is None:
            result = cls.initialize(
                cfg,
                entity_capacity=entity_capacity,
                active_rows=rows,
                entity_ids=entity_ids,
                subject_ids=subject_ids,
                run_seed=run_seed,
            )
            result.restore_mode = "compatibility-empty-rebuild"
            return result
        schema = payload.get("schema")
        if schema not in {
            RUNTIME_SCHEMA,
            RUNTIME_SCHEMA_V31,
            RUNTIME_SCHEMA_V30,
            RUNTIME_SCHEMA_V29,
            RUNTIME_SCHEMA_V28,
            RUNTIME_SCHEMA_V27,
            RUNTIME_SCHEMA_V26,
            RUNTIME_SCHEMA_V25,
            RUNTIME_SCHEMA_V24,
            RUNTIME_SCHEMA_V23,
            RUNTIME_SCHEMA_V22,
            RUNTIME_SCHEMA_V21,
            RUNTIME_SCHEMA_V20,
            RUNTIME_SCHEMA_V19,
            RUNTIME_SCHEMA_V18,
            RUNTIME_SCHEMA_V17,
            RUNTIME_SCHEMA_V16,
            RUNTIME_SCHEMA_V15,
            RUNTIME_SCHEMA_V14,
            RUNTIME_SCHEMA_V13,
            RUNTIME_SCHEMA_V12,
            RUNTIME_SCHEMA_V11,
            RUNTIME_SCHEMA_V10,
            RUNTIME_SCHEMA_V9,
            RUNTIME_SCHEMA_V8,
            RUNTIME_SCHEMA_V7,
            RUNTIME_SCHEMA_V6,
            RUNTIME_SCHEMA_V5,
            RUNTIME_SCHEMA_V4,
            RUNTIME_SCHEMA_V3,
            RUNTIME_SCHEMA_V2,
            RUNTIME_SCHEMA_V1,
        }:
            raise ValueError("unsupported subject_vm runtime checkpoint schema")
        if cfg.genome_organization.enabled and schema not in {RUNTIME_SCHEMA, RUNTIME_SCHEMA_V31, RUNTIME_SCHEMA_V30, RUNTIME_SCHEMA_V29, RUNTIME_SCHEMA_V28}:
            raise ValueError(
                "enabled subject_vm genome organization requires a checkpoint carrying hereditary relation state"
            )
        if cfg.structured_operation_field_readout.enabled and schema != RUNTIME_SCHEMA:
            raise ValueError(
                "enabled structured operation field readout requires a v32 runtime checkpoint carrying hereditary field coefficients"
            )
        if schema == RUNTIME_SCHEMA_V1 and cfg.activation_enabled:
            raise ValueError("active subject_vm cannot restore Stage-1 runtime state")
        compatibility_empty_trace = cfg.trace_enabled and schema == RUNTIME_SCHEMA_V2
        compatibility_empty_eligibility = cfg.eligibility_enabled and schema in {
            RUNTIME_SCHEMA_V2,
            RUNTIME_SCHEMA_V3,
        }
        compatibility_empty_association = (
            cfg.association_enabled and schema == RUNTIME_SCHEMA_V4
        )
        compatibility_empty_modulation = (
            cfg.modulation_enabled and schema == RUNTIME_SCHEMA_V5
        )
        compatibility_empty_binding = (
            cfg.target_binding_enabled and schema == RUNTIME_SCHEMA_V6
        )
        compatibility_empty_update_safety = (
            cfg.update_safety_enabled and schema == RUNTIME_SCHEMA_V7
        )
        compatibility_empty_transaction = (
            cfg.transaction_enabled and schema == RUNTIME_SCHEMA_V8
        )
        compatibility_empty_live_write = (
            cfg.live_write_configured and schema == RUNTIME_SCHEMA_V9
        )
        compatibility_empty_evaluation = (
            cfg.evaluation_enabled and schema == RUNTIME_SCHEMA_V10
        )
        compatibility_empty_thought_event = (
            cfg.thought_event_enabled
            and schema not in {
                RUNTIME_SCHEMA,
                RUNTIME_SCHEMA_V31,
                RUNTIME_SCHEMA_V30,
                RUNTIME_SCHEMA_V28,
                RUNTIME_SCHEMA_V26,
                RUNTIME_SCHEMA_V25,
                RUNTIME_SCHEMA_V24,
                RUNTIME_SCHEMA_V23,
                RUNTIME_SCHEMA_V22,
                RUNTIME_SCHEMA_V21,
                RUNTIME_SCHEMA_V20,
                RUNTIME_SCHEMA_V17,
                RUNTIME_SCHEMA_V16,
                RUNTIME_SCHEMA_V12,
            }
        )
        compatibility_empty_prediction = cfg.prediction.enabled and schema not in {
            RUNTIME_SCHEMA,
            RUNTIME_SCHEMA_V31,
            RUNTIME_SCHEMA_V30,
            RUNTIME_SCHEMA_V29,
            RUNTIME_SCHEMA_V28,
            RUNTIME_SCHEMA_V27,
            RUNTIME_SCHEMA_V26,
            RUNTIME_SCHEMA_V25,
            RUNTIME_SCHEMA_V24,
            RUNTIME_SCHEMA_V23,
            RUNTIME_SCHEMA_V22,
            RUNTIME_SCHEMA_V21,
        }
        compatibility_empty_entity_relation_working_set = (
            cfg.entity_relation_working_set_enabled
            and schema not in {RUNTIME_SCHEMA, RUNTIME_SCHEMA_V31, RUNTIME_SCHEMA_V30, RUNTIME_SCHEMA_V29, RUNTIME_SCHEMA_V28, RUNTIME_SCHEMA_V26, RUNTIME_SCHEMA_V25, RUNTIME_SCHEMA_V24, RUNTIME_SCHEMA_V23}
        )
        if schema == RUNTIME_SCHEMA_V1:
            expected_contract = STAGE1_DEVICE_CONTRACT.schema
        elif schema == RUNTIME_SCHEMA_V2:
            expected_contract = STAGE2_DEVICE_CONTRACT.schema
        elif schema == RUNTIME_SCHEMA_V3:
            expected_contract = STAGE3_DEVICE_CONTRACT.schema
        elif schema == RUNTIME_SCHEMA_V4:
            expected_contract = STAGE3B_DEVICE_CONTRACT.schema
        elif schema == RUNTIME_SCHEMA_V5:
            expected_contract = STAGE3B2_DEVICE_CONTRACT.schema
        elif schema == RUNTIME_SCHEMA_V6:
            expected_contract = STAGE3B3_DEVICE_CONTRACT.schema
        elif schema == RUNTIME_SCHEMA_V7:
            expected_contract = STAGE3C1_DEVICE_CONTRACT.schema
        elif schema == RUNTIME_SCHEMA_V8:
            expected_contract = STAGE3C2_DEVICE_CONTRACT.schema
        elif schema == RUNTIME_SCHEMA_V9:
            expected_contract = STAGE3C3_DEVICE_CONTRACT.schema
        elif schema == RUNTIME_SCHEMA_V10:
            expected_contract = STAGE3C4_DEVICE_CONTRACT.schema
        else:
            expected_contract = (
                STAGE3C5_DEVICE_CONTRACT.schema
                if cfg.evaluation_enabled
                else STAGE3C4_DEVICE_CONTRACT.schema
                if cfg.live_write_configured
                else STAGE3C3_DEVICE_CONTRACT.schema
                if cfg.transaction_enabled
                else STAGE3C2_DEVICE_CONTRACT.schema
                if cfg.update_safety_enabled
                else STAGE3C1_DEVICE_CONTRACT.schema
                if cfg.target_binding_enabled
                else STAGE3B3_DEVICE_CONTRACT.schema
                if cfg.modulation_enabled
                else STAGE3B2_DEVICE_CONTRACT.schema
                if cfg.association_enabled
                else STAGE3B_DEVICE_CONTRACT.schema
                if cfg.eligibility_enabled
                else (
                    STAGE3_DEVICE_CONTRACT.schema
                    if cfg.trace_enabled
                    else (
                        STAGE2_DEVICE_CONTRACT.schema
                        if cfg.activation_enabled
                        else STAGE1_DEVICE_CONTRACT.schema
                    )
                )
            )
        if payload.get("device_contract") != expected_contract:
            raise ValueError("subject_vm device contract mismatch")
        storage = SubjectVMStorage.from_snapshot(
            cfg, entity_capacity, payload["storage"]
        )
        storage.validate_owners(alive, entity_ids, subject_ids)
        genome_organization_payload = payload.get("genome_organization")
        if cfg.genome_organization.enabled:
            if not isinstance(genome_organization_payload, dict):
                raise ValueError("enabled subject_vm checkpoint is missing genome organization state")
            genome_organization = SubjectVMGenomeOrganization.from_snapshot(
                cfg.genome_organization,
                entity_capacity=entity_capacity, node_capacity=storage.node_capacity,
                edge_capacity=storage.edge_capacity, payload=genome_organization_payload, storage=storage,
            )
        else:
            if genome_organization_payload is not None:
                raise ValueError("disabled subject_vm genome organization cannot restore relation state")
            genome_organization = None
        accounting_raw = payload.get("activation_accounting", {})
        activation_accounting = SubjectVMActivationAccounting(
            **{
                key: int(accounting_raw.get(key, default))
                for key, default in asdict(SubjectVMActivationAccounting()).items()
            }
        )
        if schema in {RUNTIME_SCHEMA, RUNTIME_SCHEMA_V31} and "founder_initialization_accounting" not in payload:
            raise ValueError(
                "current subject_vm runtime checkpoint is missing founder_initialization_accounting"
            )
        if (
            schema == RUNTIME_SCHEMA
            and "structured_operation_field_readout_accounting" not in payload
        ):
            raise ValueError(
                "current subject_vm runtime checkpoint is missing structured_operation_field_readout_accounting"
            )
        founder_initialization_raw = payload.get("founder_initialization_accounting", {})
        founder_initialization_accounting = SubjectVMFounderInitializationAccounting(
            **{
                key: int(founder_initialization_raw.get(key, default))
                for key, default in asdict(SubjectVMFounderInitializationAccounting()).items()
            }
        )
        topology_evolution_raw = payload.get("topology_evolution_accounting", {})
        topology_evolution_accounting = SubjectVMTopologyEvolutionAccounting(
            **{
                key: (
                    float(topology_evolution_raw.get(key, default))
                    if isinstance(default, float)
                    else int(topology_evolution_raw.get(key, default))
                )
                for key, default in asdict(SubjectVMTopologyEvolutionAccounting()).items()
            }
        )
        recombination_raw = payload.get("recombination_accounting", {})
        recombination_accounting = SubjectVMRecombinationAccounting(
            **{
                key: int(recombination_raw.get(key, default))
                for key, default in asdict(SubjectVMRecombinationAccounting()).items()
            }
        )
        node_local_linkage_raw = payload.get(
            "node_local_mutation_linkage_accounting", {}
        )
        node_local_mutation_linkage_accounting = SubjectVMNodeLocalMutationLinkageAccounting(
            **{
                key: int(node_local_linkage_raw.get(key, default))
                for key, default in asdict(
                    SubjectVMNodeLocalMutationLinkageAccounting()
                ).items()
            }
        )
        feedback_ingress_raw = payload.get("feedback_ingress_accounting", {})
        feedback_ingress_accounting = SubjectVMFeedbackIngressAccounting(
            **{
                key: (
                    float(feedback_ingress_raw.get(key, default))
                    if isinstance(default, float)
                    else int(feedback_ingress_raw.get(key, default))
                )
                for key, default in asdict(SubjectVMFeedbackIngressAccounting()).items()
            }
        )
        feedback_plasticity_raw = payload.get("feedback_plasticity_accounting", {})
        feedback_plasticity_accounting = SubjectVMFeedbackPlasticityAccounting(
            **{
                key: (
                    float(feedback_plasticity_raw.get(key, default))
                    if isinstance(default, float)
                    else int(feedback_plasticity_raw.get(key, default))
                )
                for key, default in asdict(SubjectVMFeedbackPlasticityAccounting()).items()
            }
        )
        lifecycle_raw = payload.get("emission_carrier_lifecycle_accounting", {})
        lifecycle_accounting = {
            key: int(
                lifecycle_raw.get(key, default)
                if isinstance(lifecycle_raw, dict)
                else default
            )
            for key, default in _EMISSION_CARRIER_LIFECYCLE_ACCOUNTING_DEFAULTS.items()
        }
        lifecycle_serial = int(
            payload.get("emission_carrier_lifecycle_serial", 0)
        )
        staged_lifecycle = None
        if (
            cfg.feedback_plasticity.emission_carrier_lifecycle_schema
            == SUBJECT_VM_EMISSION_CREDIT_LIFECYCLE_SCHEMA
            and schema in {RUNTIME_SCHEMA, RUNTIME_SCHEMA_V31, RUNTIME_SCHEMA_V30, RUNTIME_SCHEMA_V29, RUNTIME_SCHEMA_V28, RUNTIME_SCHEMA_V26, RUNTIME_SCHEMA_V25, RUNTIME_SCHEMA_V24}
        ):
            pending_payload = payload.get("emission_carrier_lifecycle_pending")
            if pending_payload is not None:
                if not isinstance(pending_payload, dict):
                    raise ValueError(
                        "subject_vm emission carrier lifecycle checkpoint must be an object"
                    )
                staged_lifecycle = SubjectVMEmissionCreditCarrierBatch.from_snapshot(
                    pending_payload
                )
        staged_candidate_residuals = None
        last_staged_candidate_residuals = None
        if schema in {RUNTIME_SCHEMA, RUNTIME_SCHEMA_V31, RUNTIME_SCHEMA_V30, RUNTIME_SCHEMA_V29, RUNTIME_SCHEMA_V28, RUNTIME_SCHEMA_V26, RUNTIME_SCHEMA_V25}:
            for field_name in (
                "candidate_residual_pending",
                "candidate_residual_last_staged",
            ):
                if field_name not in payload:
                    raise ValueError(
                        f"v25+ subject_vm runtime checkpoint is missing {field_name}"
                    )
            staged_candidate_residuals = _candidate_residual_from_snapshot(
                payload["candidate_residual_pending"],
                field_name="candidate residual pending",
            )
            last_staged_candidate_residuals = _candidate_residual_from_snapshot(
                payload["candidate_residual_last_staged"],
                field_name="candidate residual last-staged",
            )

        staged_emission_carriers = None
        emission_credit_scheduling_accounting = None
        emission_carrier_accounting = None
        if schema in {RUNTIME_SCHEMA, RUNTIME_SCHEMA_V31, RUNTIME_SCHEMA_V30, RUNTIME_SCHEMA_V29, RUNTIME_SCHEMA_V28, RUNTIME_SCHEMA_V26}:
            for field_name in (
                "legacy_emission_carrier_pending",
                "emission_credit_scheduling_accounting",
                "emission_carrier_accounting",
            ):
                if field_name not in payload:
                    raise ValueError(
                        f"current subject_vm runtime checkpoint is missing {field_name}"
                    )
            legacy_pending = payload["legacy_emission_carrier_pending"]
            if legacy_pending is not None:
                if not isinstance(legacy_pending, dict):
                    raise ValueError(
                        "subject_vm legacy emission carrier checkpoint must be an object or null"
                    )
                staged_emission_carriers = (
                    SubjectVMEmissionCreditSnapshotBatch.from_snapshot(legacy_pending)
                )
            scheduling_raw = payload["emission_credit_scheduling_accounting"]
            carrier_raw = payload["emission_carrier_accounting"]
            if not isinstance(scheduling_raw, dict) or not isinstance(carrier_raw, dict):
                raise ValueError(
                    "subject_vm legacy emission accounting checkpoint must be an object"
                )
            emission_credit_scheduling_accounting = {
                key: int(scheduling_raw.get(key, default))
                for key, default in _EMISSION_CREDIT_SCHEDULING_ACCOUNTING_DEFAULTS.items()
            }
            emission_carrier_accounting = {
                key: int(carrier_raw.get(key, default))
                for key, default in _EMISSION_CARRIER_ACCOUNTING_DEFAULTS.items()
            }

        if schema in {RUNTIME_SCHEMA, RUNTIME_SCHEMA_V31, RUNTIME_SCHEMA_V30} and "epistemic_readback_accounting" not in payload:
            raise ValueError(
                "current subject_vm runtime checkpoint is missing epistemic_readback_accounting"
            )
        signal_projection_raw = payload.get("signal_projection_accounting", {})
        signal_projection_accounting = SubjectVMSignalProjectionAccounting(
            **{
                key: (
                    float(signal_projection_raw.get(key, default))
                    if isinstance(default, float)
                    else int(signal_projection_raw.get(key, default))
                )
                for key, default in asdict(SubjectVMSignalProjectionAccounting()).items()
            }
        )
        epistemic_readback_raw = payload.get("epistemic_readback_accounting", {})
        epistemic_readback_accounting = SubjectVMEpistemicReadbackAccounting(
            **{
                key: (
                    float(epistemic_readback_raw.get(key, default))
                    if isinstance(default, float)
                    else int(epistemic_readback_raw.get(key, default))
                )
                for key, default in asdict(SubjectVMEpistemicReadbackAccounting()).items()
            }
        )
        signal_target_projection_raw = payload.get("signal_target_projection_accounting", {})
        signal_target_projection_accounting = SubjectVMSignalTargetProjectionAccounting(
            **{
                key: (
                    float(signal_target_projection_raw.get(key, default))
                    if isinstance(default, float)
                    else int(signal_target_projection_raw.get(key, default))
                )
                for key, default in asdict(SubjectVMSignalTargetProjectionAccounting()).items()
            }
        )
        structured_operation_field_raw = payload.get(
            "structured_operation_field_readout_accounting", {}
        )
        structured_operation_field_readout_accounting = (
            SubjectVMStructuredOperationFieldReadoutAccounting(
                **{
                    key: int(structured_operation_field_raw.get(key, default))
                    for key, default in asdict(
                        SubjectVMStructuredOperationFieldReadoutAccounting()
                    ).items()
                }
            )
        )
        prediction_raw = payload.get("prediction_accounting", {})
        prediction_accounting = SubjectVMPredictionAccounting(
            **{
                key: (
                    float(prediction_raw.get(key, default))
                    if isinstance(default, float)
                    else int(prediction_raw.get(key, default))
                )
                for key, default in asdict(SubjectVMPredictionAccounting()).items()
            }
        )
        trace_storage = None
        trace_accounting = SubjectVMTraceAccounting()
        eligibility_accounting = SubjectVMEligibilityAccounting()
        restore_mode = str(payload.get("restore_mode", "checkpoint-restored"))
        if cfg.trace_enabled:
            if compatibility_empty_trace:
                trace_storage = SubjectVMTraceStorage(cfg, entity_capacity)
                trace_storage.initialize_rows(rows)
                restore_mode = "compatibility-empty-token-trace-rebuild"
            else:
                trace_storage = SubjectVMTraceStorage.from_snapshot(
                    cfg, entity_capacity, payload["trace_storage"]
                )
                trace_raw = payload.get("trace_accounting", {})
                trace_accounting = SubjectVMTraceAccounting(
                    **{
                        key: int(trace_raw.get(key, default))
                        for key, default in asdict(SubjectVMTraceAccounting()).items()
                    }
                )
        thought_event_arena = None
        thought_event_accounting = SubjectVMThoughtEventAccounting()
        if cfg.thought_event_enabled:
            if compatibility_empty_thought_event:
                thought_event_arena = SubjectVMThoughtEventArena(cfg, entity_capacity)
                thought_event_arena.initialize_rows(rows)
                restore_mode = "compatibility-empty-thought-event-arena-rebuild"
            else:
                thought_event_arena = SubjectVMThoughtEventArena.from_snapshot(
                    cfg, entity_capacity, payload["thought_event_arena"]
                )
                thought_event_raw = payload.get("thought_event_accounting", {})
                thought_event_accounting = SubjectVMThoughtEventAccounting(
                    **{
                        key: int(thought_event_raw.get(key, default))
                        for key, default in asdict(
                            SubjectVMThoughtEventAccounting()
                        ).items()
                    }
                )
            thought_event_arena.validate_owners(alive, entity_ids, subject_ids)
        thought_event_recall_accounting = SubjectVMThoughtEventRecallAccounting()
        if cfg.thought_event_recall_enabled and schema in {
            RUNTIME_SCHEMA,
            RUNTIME_SCHEMA_V31,
            RUNTIME_SCHEMA_V30,
            RUNTIME_SCHEMA_V29,
            RUNTIME_SCHEMA_V28,
            RUNTIME_SCHEMA_V27,
            RUNTIME_SCHEMA_V26,
            RUNTIME_SCHEMA_V25,
            RUNTIME_SCHEMA_V24,
            RUNTIME_SCHEMA_V23,
            RUNTIME_SCHEMA_V22,
            RUNTIME_SCHEMA_V17,
            RUNTIME_SCHEMA_V16,
            RUNTIME_SCHEMA_V15,
            RUNTIME_SCHEMA_V14,
            RUNTIME_SCHEMA_V13,
        }:
            recall_raw = payload.get("thought_event_recall_accounting", {})
            thought_event_recall_accounting = SubjectVMThoughtEventRecallAccounting(
                **{
                    key: int(recall_raw.get(key, default))
                    for key, default in asdict(
                        SubjectVMThoughtEventRecallAccounting()
                    ).items()
                }
            )
        evidence_lifecycle_accounting = SubjectVMRecallEvidenceLifecycleAccounting()
        recall_carry_serial = 0
        if (
            cfg.thought_event.recall.request_carry.schema
            == SUBJECT_VM_RECALL_REQUEST_CARRY_EVIDENCE_LIFECYCLE_SCHEMA
        ):
            lifecycle_raw = payload.get("evidence_lifecycle_accounting", {})
            evidence_lifecycle_accounting = SubjectVMRecallEvidenceLifecycleAccounting(
                **{
                    key: int(lifecycle_raw.get(key, default))
                    for key, default in asdict(
                        SubjectVMRecallEvidenceLifecycleAccounting()
                    ).items()
                }
            )
            recall_carry_serial = int(payload.get("recall_carry_serial", 0))
        if cfg.eligibility_enabled:
            if compatibility_empty_eligibility:
                restore_mode = (
                    "compatibility-empty-token-trace-and-local-eligibility-rebuild"
                    if compatibility_empty_trace
                    else "compatibility-empty-local-eligibility-rebuild"
                )
            else:
                eligibility_raw = payload.get("eligibility_accounting", {})
                eligibility_accounting = SubjectVMEligibilityAccounting(
                    **{
                        key: int(eligibility_raw.get(key, default))
                        for key, default in asdict(
                            SubjectVMEligibilityAccounting()
                        ).items()
                    }
                )
        if compatibility_empty_association:
            restore_mode = "compatibility-empty-delayed-association-rebuild"
        if compatibility_empty_modulation:
            restore_mode = "compatibility-empty-modulation-proposal-rebuild"
        if compatibility_empty_binding:
            restore_mode = "compatibility-empty-target-binding-rebuild"
        if compatibility_empty_update_safety:
            restore_mode = "compatibility-empty-update-safety-rebuild"
        if compatibility_empty_transaction:
            restore_mode = "compatibility-empty-shadow-transaction-rebuild"
        live_write_ledger = None
        if cfg.live_write_configured:
            if compatibility_empty_live_write:
                live_write_ledger = SubjectVMLiveWriteLedger(cfg.live_write, entity_capacity)
                live_write_ledger.initialize_rows(rows)
                restore_mode = "compatibility-empty-live-write-ledger-rebuild"
            else:
                live_write_ledger = SubjectVMLiveWriteLedger.from_snapshot(
                    cfg.live_write, entity_capacity, payload["live_write_ledger"]
                )
        evaluation_ledger = None
        if cfg.evaluation_enabled:
            if compatibility_empty_evaluation:
                evaluation_ledger = SubjectVMEvaluationLedger(
                    cfg.evaluation, entity_capacity
                )
                evaluation_ledger.initialize_rows(rows)
                restore_mode = "compatibility-empty-evaluation-ledger-rebuild"
            else:
                evaluation_ledger = SubjectVMEvaluationLedger.from_snapshot(
                    cfg.evaluation, entity_capacity, payload["evaluation_ledger"]
                )
        prediction_owner = None
        if cfg.prediction.enabled:
            if compatibility_empty_prediction or payload.get("prediction_owner") is None:
                prediction_owner = SubjectVMPredictionOwner(entity_capacity, storage.edge_capacity)
                prediction_owner.initialize_rows(rows, entity_ids[rows], subject_ids[rows])
                restore_mode = "compatibility-empty-prediction-owner-rebuild"
            else:
                prediction_owner = SubjectVMPredictionOwner.from_snapshot(
                    entity_capacity, payload["prediction_owner"], edge_capacity=storage.edge_capacity
                )
                prediction_owner.validate_owners(alive, entity_ids, subject_ids)
        entity_relation_working_set_owner = None
        if cfg.entity_relation_working_set_enabled:
            if compatibility_empty_entity_relation_working_set:
                entity_relation_working_set_owner = (
                    SubjectVMEntityRelationWorkingSetOwner(
                        entity_capacity=int(
                            cfg.activation.entity_reference_capacity
                        ),
                        relation_capacity=int(
                            cfg.activation.relation_reference_capacity
                        ),
                        retention_ticks=int(
                            cfg.activation.reference_retention_ticks
                        ),
                        objective_item_capacity=(
                            int(cfg.activation.objective_item_capacity)
                            if subject_vm_objective_item_input_enabled(cfg.activation)
                            else 0
                        ),
                        row_capacity=entity_capacity,
                    )
                )
                entity_relation_working_set_owner.initialize_rows(
                    rows, entity_ids[rows], subject_ids[rows]
                )
                restore_mode = (
                    "compatibility-empty-entity-relation-working-set-rebuild"
                )
            else:
                working_set_payload = payload.get("entity_relation_working_set")
                if not isinstance(working_set_payload, dict):
                    raise ValueError(
                        "subject_vm entity/relation working-set checkpoint must be an object"
                    )
                entity_relation_working_set_owner = (
                    SubjectVMEntityRelationWorkingSetOwner.from_snapshot(
                        working_set_payload
                    )
                )
                if (
                    entity_relation_working_set_owner.row_capacity
                    != int(entity_capacity)
                    or entity_relation_working_set_owner.entity_capacity
                    != int(cfg.activation.entity_reference_capacity)
                    or entity_relation_working_set_owner.relation_capacity
                    != int(cfg.activation.relation_reference_capacity)
                    or entity_relation_working_set_owner.retention_ticks
                    != int(cfg.activation.reference_retention_ticks)
                    or entity_relation_working_set_owner.objective_item_capacity
                    != (
                        int(cfg.activation.objective_item_capacity)
                        if subject_vm_objective_item_input_enabled(cfg.activation)
                        else 0
                    )
                ):
                    raise ValueError(
                        "subject_vm entity/relation working-set checkpoint configuration mismatch"
                    )
                entity_relation_working_set_owner.validate_owners(
                    alive, entity_ids, subject_ids
                )
        interaction_event_reception_owner = None
        if cfg.interaction_event_reception.enabled:
            reception_payload = payload.get("interaction_event_reception")
            if reception_payload is None:
                interaction_event_reception_owner = SubjectVMInteractionEventReceptionOwner(
                    capacity_per_subject=cfg.interaction_event_reception.capacity_per_subject,
                    retention_ticks=cfg.interaction_event_reception.retention_ticks,
                )
                restore_mode = "compatibility-empty-interaction-event-reception-rebuild"
            else:
                interaction_event_reception_owner = SubjectVMInteractionEventReceptionOwner.from_snapshot(reception_payload)
        carried_recall_request = None
        if cfg.thought_event.recall.request_carry.enabled:
            carry_payload = payload.get("carried_recall_request")
            if carry_payload is not None:
                if not isinstance(carry_payload, dict):
                    raise ValueError("subject_vm carried recall request checkpoint must be an object")
                carried_recall_request = SubjectVMCarriedRecallRequest.from_snapshot(
                    carry_payload
                ).normalized(token_width=int(cfg.trace.token_width))
        if (
            cfg.thought_event.recall.request_carry.schema
            == SUBJECT_VM_RECALL_REQUEST_CARRY_EVIDENCE_LIFECYCLE_SCHEMA
            and carried_recall_request is not None
            and int(carried_recall_request.carry_serial) != int(recall_carry_serial)
        ):
            raise ValueError("subject_vm evidence lifecycle carry serial mismatch")
        result = cls(
            cfg,
            entity_capacity,
            storage,
            genome_organization=genome_organization,
            trace_storage=trace_storage,
            thought_event_arena=thought_event_arena,
            live_write_ledger=live_write_ledger,
            evaluation_ledger=evaluation_ledger,
            interaction_event_reception_owner=interaction_event_reception_owner,
            prediction_owner=prediction_owner,
            carried_recall_request=carried_recall_request,
            entity_relation_working_set_owner=entity_relation_working_set_owner,
            restore_mode=restore_mode,
            activation_accounting=activation_accounting,
            trace_accounting=trace_accounting,
            thought_event_accounting=thought_event_accounting,
            thought_event_recall_accounting=thought_event_recall_accounting,
            evidence_lifecycle_accounting=evidence_lifecycle_accounting,
            recall_carry_serial=recall_carry_serial,
            eligibility_accounting=eligibility_accounting,
            founder_initialization_accounting=founder_initialization_accounting,
            topology_evolution_accounting=topology_evolution_accounting,
            recombination_accounting=recombination_accounting,
            node_local_mutation_linkage_accounting=node_local_mutation_linkage_accounting,
            feedback_ingress_accounting=feedback_ingress_accounting,
            feedback_plasticity_accounting=feedback_plasticity_accounting,
            signal_projection_accounting=signal_projection_accounting,
            epistemic_readback_accounting=epistemic_readback_accounting,
            signal_target_projection_accounting=signal_target_projection_accounting,
            structured_operation_field_readout_accounting=(
                structured_operation_field_readout_accounting
            ),
            prediction_accounting=prediction_accounting,
            staged_candidate_residuals=staged_candidate_residuals,
            last_staged_candidate_residuals=last_staged_candidate_residuals,
            staged_emission_carriers=staged_emission_carriers,
            emission_credit_scheduling_accounting=emission_credit_scheduling_accounting,
            emission_carrier_accounting=emission_carrier_accounting,
            emission_carrier_lifecycle_accounting=lifecycle_accounting,
            emission_carrier_lifecycle_serial=lifecycle_serial,
            staged_emission_carrier_lifecycle=staged_lifecycle,
        )
        if result._staged_emission_carrier_lifecycle is not None:
            result.validate_owners(alive, entity_ids, subject_ids)
        result._reconcile_objective_item_sources(rows)
        return result

    def region_usage(self) -> tuple[SubjectVMRegionUsage, ...]:
        return () if self.storage is None else self.storage.region_usage()

    def diagnostics(self) -> dict[str, Any]:
        return {
            "enabled": self.enabled,
            "activation_enabled": self.activation_enabled,
            "entity_relation_working_set_enabled": self.entity_relation_working_set_enabled,
            "trace_enabled": self.trace_enabled,
            "thought_event_enabled": self.thought_event_enabled,
            "thought_event_recall_enabled": self.thought_event_recall_enabled,
            "prediction_enabled": self.prediction_enabled,
            "structured_operation_field_readout_enabled": (
                self.structured_operation_field_readout_enabled
            ),
            "structured_operation_field_readout_accounting": asdict(
                self.structured_operation_field_readout_accounting
            ),
            "prediction_accounting": asdict(self.prediction_accounting),
            "signal_projection_enabled": self.signal_projection_enabled,
            "epistemic_readback_enabled": self.epistemic_readback_enabled,
            "signal_target_projection_enabled": self.signal_target_projection_enabled,
            "eligibility_enabled": self.eligibility_enabled,
            "association_enabled": self.association_enabled,
            "modulation_enabled": self.modulation_enabled,
            "target_binding_enabled": self.target_binding_enabled,
            "update_safety_enabled": self.update_safety_enabled,
            "transaction_enabled": self.transaction_enabled,
            "live_write_configured": self.live_write_configured,
            "live_write_enabled": self.live_write_enabled,
            "evaluation_enabled": self.evaluation_enabled,
            "restore_mode": self.restore_mode,
            "device_contract": self.device_contract.schema,
            "activation_accounting": asdict(self.activation_accounting),
            "trace_accounting": asdict(self.trace_accounting),
            "thought_event_accounting": asdict(self.thought_event_accounting),
            "thought_event_recall_accounting": asdict(
                self.thought_event_recall_accounting
            ),
            "evidence_lifecycle_enabled": self.recall_evidence_lifecycle_enabled,
            "evidence_lifecycle_accounting": asdict(
                self.evidence_lifecycle_accounting
            ),
            "recall_carry_serial": int(self.recall_carry_serial),
            "eligibility_accounting": asdict(self.eligibility_accounting),
            "founder_initialization_enabled": self.cfg.founder_initialization.enabled,
            "founder_initialization_accounting": asdict(self.founder_initialization_accounting),
            "topology_evolution_accounting": asdict(self.topology_evolution_accounting),
            "node_local_mutation_linkage_enabled": self.cfg.node_local_mutation_linkage.enabled,
            "node_local_mutation_linkage_accounting": asdict(
                self.node_local_mutation_linkage_accounting
            ),
            "feedback_ingress_accounting": asdict(self.feedback_ingress_accounting),
            "feedback_plasticity_accounting": asdict(self.feedback_plasticity_accounting),
            "emission_carrier_lifecycle_enabled": self.emission_carrier_lifecycle_enabled,
            "emission_carrier_lifecycle_serial": int(
                self.emission_carrier_lifecycle_serial
            ),
            "emission_carrier_lifecycle_pending": self._staged_emission_carrier_lifecycle
            is not None,
            "emission_carrier_lifecycle_accounting": dict(
                self.emission_carrier_lifecycle_accounting
            ),
            "interaction_event_reception_enabled": self.interaction_event_reception_enabled,
            "interaction_event_reception": (None if self.interaction_event_reception_owner is None else self.interaction_event_reception_owner.diagnostics()),
            "entity_relation_working_set": (
                None
                if self.entity_relation_working_set_owner is None
                else self.entity_relation_working_set_owner.diagnostics()
            ),
            "signal_projection_accounting": asdict(self.signal_projection_accounting),
            "epistemic_readback_accounting": asdict(self.epistemic_readback_accounting),
            "signal_target_projection_accounting": asdict(self.signal_target_projection_accounting),
            "genome_organization": (
                None
                if self.genome_organization is None
                else self.genome_organization.diagnostics()
            ),
            "trace_storage": (
                None if self.trace_storage is None else self.trace_storage.diagnostics()
            ),
            "thought_event_arena": (
                None
                if self.thought_event_arena is None
                else self.thought_event_arena.diagnostics()
            ),
            "live_write_ledger": (
                None if self.live_write_ledger is None else self.live_write_ledger.diagnostics()
            ),
            "evaluation_ledger": (
                None if self.evaluation_ledger is None else self.evaluation_ledger.diagnostics()
            ),
            "regions": [asdict(value) for value in self.region_usage()],
        }

    def clone(self) -> "SubjectVMRuntime":
        if (
            self._pending_thought_tokens is not None
            or self._pending_objective_item_ids is not None
            or self._pending_thought_event_address_keys is not None
            or self._pending_target_candidates is not None
            or self._pending_thought_event_recall is not None
            or self._pending_previous_internal_event_ids is not None
            or self._pending_policy_causal_trace is not None
        ):
            raise RuntimeError("subject_vm cannot clone a partial activation phase")
        cloned_storage = None if self.storage is None else self.storage.clone()
        cloned_genome_organization = (
            None
            if self.genome_organization is None
            else self.genome_organization.clone(storage=cloned_storage)
        )
        return type(self)(
            self.cfg,
            self.entity_capacity,
            cloned_storage,
            genome_organization=cloned_genome_organization,
            trace_storage=(
                None if self.trace_storage is None else self.trace_storage.clone()
            ),
            thought_event_arena=(
                None
                if self.thought_event_arena is None
                else self.thought_event_arena.clone()
            ),
            live_write_ledger=(
                None if self.live_write_ledger is None else self.live_write_ledger.clone()
            ),
            evaluation_ledger=(
                None if self.evaluation_ledger is None else self.evaluation_ledger.clone()
            ),
            interaction_event_reception_owner=(
                None if self.interaction_event_reception_owner is None else self.interaction_event_reception_owner.clone()
            ),
            prediction_owner=(None if self.prediction_owner is None else self.prediction_owner.clone()),
            carried_recall_request=(
                None
                if self.carried_recall_request is None
                else SubjectVMCarriedRecallRequest.from_snapshot(
                    self.carried_recall_request.snapshot_state()
                ).normalized(token_width=int(self.cfg.trace.token_width))
            ),
            entity_relation_working_set_owner=(
                None
                if self.entity_relation_working_set_owner is None
                else self.entity_relation_working_set_owner.clone()
            ),
            restore_mode=self.restore_mode,
            activation_accounting=SubjectVMActivationAccounting(
                **asdict(self.activation_accounting)
            ),
            trace_accounting=SubjectVMTraceAccounting(**asdict(self.trace_accounting)),
            thought_event_accounting=SubjectVMThoughtEventAccounting(
                **asdict(self.thought_event_accounting)
            ),
            thought_event_recall_accounting=SubjectVMThoughtEventRecallAccounting(
                **asdict(self.thought_event_recall_accounting)
            ),
            evidence_lifecycle_accounting=SubjectVMRecallEvidenceLifecycleAccounting(
                **asdict(self.evidence_lifecycle_accounting)
            ),
            recall_carry_serial=int(self.recall_carry_serial),
            eligibility_accounting=SubjectVMEligibilityAccounting(
                **asdict(self.eligibility_accounting)
            ),
            founder_initialization_accounting=SubjectVMFounderInitializationAccounting(
                **asdict(self.founder_initialization_accounting)
            ),
            topology_evolution_accounting=SubjectVMTopologyEvolutionAccounting(
                **asdict(self.topology_evolution_accounting)
            ),
            recombination_accounting=SubjectVMRecombinationAccounting(
                **asdict(self.recombination_accounting)
            ),
            node_local_mutation_linkage_accounting=SubjectVMNodeLocalMutationLinkageAccounting(
                **asdict(self.node_local_mutation_linkage_accounting)
            ),
            feedback_ingress_accounting=SubjectVMFeedbackIngressAccounting(
                **asdict(self.feedback_ingress_accounting)
            ),
            feedback_plasticity_accounting=SubjectVMFeedbackPlasticityAccounting(
                **asdict(self.feedback_plasticity_accounting)
            ),
            signal_projection_accounting=SubjectVMSignalProjectionAccounting(
                **asdict(self.signal_projection_accounting)
            ),
            epistemic_readback_accounting=SubjectVMEpistemicReadbackAccounting(
                **asdict(self.epistemic_readback_accounting)
            ),
            signal_target_projection_accounting=SubjectVMSignalTargetProjectionAccounting(
                **asdict(self.signal_target_projection_accounting)
            ),
            prediction_accounting=SubjectVMPredictionAccounting(
                **asdict(self.prediction_accounting)
            ),
            staged_candidate_residuals=(
                None
                if self._staged_candidate_residuals is None
                else self._staged_candidate_residuals.normalized()
            ),
            last_staged_candidate_residuals=(
                None
                if self.last_staged_candidate_residuals is None
                else self.last_staged_candidate_residuals.normalized()
            ),
            staged_emission_carriers=(
                None
                if self._staged_emission_carriers is None
                else SubjectVMEmissionCreditSnapshotBatch.from_snapshot(
                    self._staged_emission_carriers.snapshot_state()
                )
            ),
            emission_credit_scheduling_accounting=dict(
                self.emission_credit_scheduling_accounting
            ),
            emission_carrier_accounting=dict(self.emission_carrier_accounting),
            emission_carrier_lifecycle_accounting=dict(
                self.emission_carrier_lifecycle_accounting
            ),
            emission_carrier_lifecycle_serial=int(
                self.emission_carrier_lifecycle_serial
            ),
            staged_emission_carrier_lifecycle=(
                None
                if self._staged_emission_carrier_lifecycle is None
                else SubjectVMEmissionCreditCarrierBatch.from_snapshot(
                    self._staged_emission_carrier_lifecycle.snapshot_state()
                )
            ),
        )


__all__ = [
    "RUNTIME_SCHEMA",
    "RUNTIME_SCHEMA_V1",
    "RUNTIME_SCHEMA_V2",
    "RUNTIME_SCHEMA_V3",
    "RUNTIME_SCHEMA_V4",
    "RUNTIME_SCHEMA_V5",
    "RUNTIME_SCHEMA_V6",
    "RUNTIME_SCHEMA_V7",
    "RUNTIME_SCHEMA_V8",
    "RUNTIME_SCHEMA_V9",
    "RUNTIME_SCHEMA_V10",
    "RUNTIME_SCHEMA_V11",
    "RUNTIME_SCHEMA_V12",
    "RUNTIME_SCHEMA_V13",
    "RUNTIME_SCHEMA_V14",
    "RUNTIME_SCHEMA_V15",
    "RUNTIME_SCHEMA_V16",
    "RUNTIME_SCHEMA_V17",
    "RUNTIME_SCHEMA_V18",
    "RUNTIME_SCHEMA_V19",
    "RUNTIME_SCHEMA_V20",
    "RUNTIME_SCHEMA_V21",
    "RUNTIME_SCHEMA_V22",
    "RUNTIME_SCHEMA_V23",
    "RUNTIME_SCHEMA_V24",
    "RUNTIME_SCHEMA_V25",
    "RUNTIME_SCHEMA_V26",
    "RUNTIME_SCHEMA_V27",
    "RUNTIME_SCHEMA_V28",
    "RUNTIME_SCHEMA_V29",
    "RUNTIME_SCHEMA_V30",
    "RUNTIME_SCHEMA_V31",
    "STAGE1_DEVICE_CONTRACT",
    "STAGE2_DEVICE_CONTRACT",
    "STAGE3_DEVICE_CONTRACT",
    "STAGE3B_DEVICE_CONTRACT",
    "STAGE3B2_DEVICE_CONTRACT",
    "STAGE3B3_DEVICE_CONTRACT",
    "STAGE3C1_DEVICE_CONTRACT",
    "STAGE3C2_DEVICE_CONTRACT",
    "STAGE3C3_DEVICE_CONTRACT",
    "STAGE3C4_DEVICE_CONTRACT",
    "STAGE3C5_DEVICE_CONTRACT",
    "SubjectVMActivationAccounting",
    "SubjectVMDeviceContract",
    "SubjectVMEligibilityAccounting",
    "SubjectVMRuntime",
]
