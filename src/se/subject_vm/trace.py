"""Compact graph-produced tokens and objective event facts for Subject VM.

Stage 3A deliberately stores no persistent node/edge execution path.  The graph
may emit a bounded continuous token through generic readout ports; the runtime
pairs that token with objective post-commit facts.  No value, credit,
eligibility, plasticity, or random draw is introduced here.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import numpy as np

from .association import ASSOCIATION_REASON_CODES, select_delayed_association_candidate
from .association_cost import (
    SubjectVMAssociationPhysicalCostBatch,
    build_association_physical_cost_batch,
)
from .binding import (
    BINDING_REASON_CODES,
    SubjectVMTargetCandidateBatch,
    bind_modulation_targets,
)
from .config import (
    SUBJECT_VM_MODULATION_FACT_WIDTH,
    SUBJECT_VM_MODULATION_TARGET_NAMES,
    SUBJECT_VM_MODULATION_TARGET_WIDTH,
    SubjectVMConfig,
)
from .evaluation import SubjectVMEvaluationLedger
from .live_write import (
    LIVE_WRITE_REASON_CODES,
    SubjectVMLiveWriteLedger,
)
from .modulation import (
    MODULATION_REASON_CODES,
    modulation_control_ports,
    objective_fact_vector,
    propose_modulation,
)
from .storage import SubjectVMStorage
from .update_safety import (
    UPDATE_REASON_CODES,
    propose_safe_parameter_deltas,
)
from .transaction import (
    TRANSACTION_REASON_CODES,
    prepare_shadow_transaction,
)

TRACE_STORAGE_SCHEMA_V1 = "se-subject-vm-token-event-storage-v1"
TRACE_STORAGE_SCHEMA_V2 = "se-subject-vm-token-event-storage-v2"
TRACE_STORAGE_SCHEMA_V3 = "se-subject-vm-token-event-storage-v3"
TRACE_STORAGE_SCHEMA_V4 = "se-subject-vm-token-event-storage-v4"
TRACE_STORAGE_SCHEMA_V5 = "se-subject-vm-token-event-storage-v5"
TRACE_STORAGE_SCHEMA_V6 = "se-subject-vm-token-event-storage-v6"
TRACE_STORAGE_SCHEMA_V7 = "se-subject-vm-token-event-storage-v7"
TRACE_STORAGE_SCHEMA_V8 = "se-subject-vm-token-event-storage-v8"
TRACE_STORAGE_SCHEMA_V9 = "se-subject-vm-token-event-storage-v9"
TRACE_STORAGE_SCHEMA_V10 = "se-subject-vm-token-event-storage-v10"
TRACE_STORAGE_SCHEMA = "se-subject-vm-token-event-storage-v11"

ASSOCIATION_ALIGNMENT_NATIVE = "native"
ASSOCIATION_ALIGNMENT_IDENTITY = "tickwise-subject-identity-v1"
ASSOCIATION_ALIGNMENT_CYCLIC_DONOR = "tickwise-cyclic-subject-donor-v1"
ASSOCIATION_ALIGNMENT_MODES = (
    ASSOCIATION_ALIGNMENT_NATIVE,
    ASSOCIATION_ALIGNMENT_IDENTITY,
    ASSOCIATION_ALIGNMENT_CYCLIC_DONOR,
)
ACTION_PORT_WIDTH = 8
RESOURCE_DELTA_WIDTH = 4
OBJECTIVE_EVENT_DELTA_NAMES = (
    "energy",
    "integrity",
    "fertility",
    "position_x",
    "position_y",
    "velocity_x",
    "velocity_y",
    "information_store",
    "resource_store_0",
    "resource_store_1",
    "resource_store_2",
    "resource_store_3",
)
OBJECTIVE_EVENT_DELTA_WIDTH = len(OBJECTIVE_EVENT_DELTA_NAMES)


@dataclass(frozen=True)
class SubjectVMThoughtTokenBatch:
    """Transient graph-produced token batch for one activation tick."""

    tick: int
    rows: np.ndarray
    emitted: np.ndarray
    tokens: np.ndarray
    action_potentials: np.ndarray


@dataclass(frozen=True)
class SubjectVMObjectiveEventBatch:
    """Objective world facts aligned to the activation rows for one tick."""

    tick: int
    rows: np.ndarray
    event_ids: np.ndarray
    entity_ids: np.ndarray
    subject_ids: np.ndarray
    action_ids: np.ndarray
    target_subject_ids: np.ndarray
    success: np.ndarray
    failure_reason: np.ndarray
    sampled_probability: np.ndarray
    objective_delta: np.ndarray
    resolution_resource_delta: np.ndarray
    resolution_internal_resource_delta: np.ndarray
    resolution_energy_cost: np.ndarray
    # Stable world target identity captured at the intent seam.  Zero means
    # this event has no target (or its provenance is unavailable); consumers
    # must fail closed rather than reconstructing a target from the owner row.
    target_entity_ids: np.ndarray | None = None
    # Optional bounded neutral argument provenance transported with the
    # parameterized intent.  These are coordinates/values only; they are not
    # reward, Goal or correct-target labels.
    argument_coordinates: np.ndarray | None = None
    argument_values: np.ndarray | None = None
    # Optional explicit relation provenance transported with a graph
    # candidate.  Relation identity/endpoints are sidecars for exact
    # provenance only; they are not graph features, selectors or semantics.
    relation_reference_slots: np.ndarray | None = None
    relation_reference_event_ids: np.ndarray | None = None
    relation_source_entity_ids: np.ndarray | None = None
    relation_target_entity_ids: np.ndarray | None = None
    relation_source_subject_ids: np.ndarray | None = None
    relation_target_subject_ids: np.ndarray | None = None


@dataclass(frozen=True)
class SubjectVMPredictionEvidenceBatch:
    """Historical value-neutral prediction evidence keyed by trace event identity."""

    rows: np.ndarray
    requested_event_ids: np.ndarray
    available: np.ndarray
    event_ticks: np.ndarray
    commitment_serial: np.ndarray
    commitment_action_ids: np.ndarray
    prediction_values: np.ndarray
    realized_values: np.ndarray
    error_values: np.ndarray
    success: np.ndarray
    failure_reason: np.ndarray


@dataclass
class SubjectVMTraceAccounting:
    recorded_events: int = 0
    expired_events: int = 0
    overwritten_events: int = 0
    emitted_tokens: int = 0
    association_requests: int = 0
    association_assignments: int = 0
    association_selected_references: int = 0
    association_evaluated_candidates: int = 0
    association_above_threshold_candidates: int = 0
    association_extra_fact_references: int = 0
    association_extra_fact_coordinates: int = 0
    association_counted_cost_units: int = 0
    association_alignment_batches: int = 0
    association_alignment_assignments: int = 0
    association_alignment_self_donor_assignments: int = 0
    association_alignment_marginal_mismatches: int = 0
    association_unassigned_no_request: int = 0
    association_unassigned_zero_query: int = 0
    association_unassigned_no_candidate: int = 0
    association_unassigned_below_threshold: int = 0
    modulation_requests: int = 0
    modulation_proposals: int = 0
    modulation_rejected_no_association: int = 0
    modulation_rejected_missing_history: int = 0
    modulation_rejected_zero_fact_weights: int = 0
    modulation_rejected_zero_fact_contrast: int = 0
    modulation_rejected_zero_target_weights: int = 0
    modulation_rejected_zero_signal: int = 0
    modulation_not_requested: int = 0
    binding_requests: int = 0
    binding_bound_events: int = 0
    binding_bound_targets: int = 0
    binding_rejected_no_modulation: int = 0
    binding_rejected_zero_family: int = 0
    binding_rejected_no_carrier: int = 0
    update_requests: int = 0
    update_proposed_events: int = 0
    update_proposed_targets: int = 0
    update_rejected_stale_target: int = 0
    update_rejected_below_minimum: int = 0
    update_rejected_parameter_bound: int = 0
    update_family_clips: int = 0
    update_event_budget_scales: int = 0
    transaction_requests: int = 0
    transaction_prepared_events: int = 0
    transaction_prepared_targets: int = 0
    transaction_cas_rejections: int = 0
    transaction_aborts: int = 0
    transaction_rollback_failures: int = 0
    transaction_counted_cost_units: int = 0
    live_write_requests: int = 0
    live_write_authorized_events: int = 0
    live_write_committed_events: int = 0
    live_write_committed_targets: int = 0
    live_write_control_reservations: int = 0
    live_write_rejections: int = 0
    live_write_counted_cost_units: int = 0
    evaluation_windows_registered: int = 0
    last_event_tick: int = -1


class SubjectVMTraceStorage:
    """Per-subject bounded ring independent of graph node/edge capacity."""

    def __init__(self, cfg: SubjectVMConfig, entity_capacity: int) -> None:
        if not cfg.trace_enabled:
            raise ValueError("SubjectVMTraceStorage requires Stage-3 trace config")
        self.cfg = cfg
        self.entity_capacity = int(entity_capacity)
        self.capacity = int(cfg.trace.capacity_per_subject)
        self.retention_ticks = int(cfg.trace.retention_ticks)
        self.token_width = int(cfg.trace.token_width)
        self.association_tie_break = "latest"
        self.association_candidate_limit = 1
        self.association_coordinate_alignment_mode = ASSOCIATION_ALIGNMENT_NATIVE
        self.association_coordinate_alignment_port = -1
        self.association_coordinate_alignment_origin_tick = 0
        e, c, w = self.entity_capacity, self.capacity, self.token_width

        self.write_cursor = np.zeros(e, dtype=np.uint32)
        self.event_count = np.zeros(e, dtype=np.uint32)
        self.event_valid = np.zeros((e, c), dtype=bool)
        self.event_id = np.zeros((e, c), dtype=np.uint64)
        self.event_tick = np.full((e, c), -1, dtype=np.int64)
        self.entity_id = np.zeros((e, c), dtype=np.uint64)
        self.subject_id = np.zeros((e, c), dtype=np.uint64)
        self.action_id = np.full((e, c), -1, dtype=np.int16)
        self.target_subject_id = np.zeros((e, c), dtype=np.uint64)
        self.success = np.zeros((e, c), dtype=bool)
        self.failure_reason = np.zeros((e, c), dtype=np.uint8)
        self.sampled_probability = np.zeros((e, c), dtype=np.float32)
        self.thought_token = np.zeros((e, c, w), dtype=np.float32)
        self.action_potentials = np.zeros(
            (e, c, ACTION_PORT_WIDTH), dtype=np.float32
        )
        self.objective_delta = np.zeros(
            (e, c, OBJECTIVE_EVENT_DELTA_WIDTH), dtype=np.float32
        )
        self.resolution_resource_delta = np.zeros(
            (e, c, RESOURCE_DELTA_WIDTH), dtype=np.float32
        )
        self.resolution_internal_resource_delta = np.zeros(
            (e, c, RESOURCE_DELTA_WIDTH), dtype=np.float32
        )
        self.resolution_energy_cost = np.zeros((e, c), dtype=np.float32)
        # Prediction evidence is a sidecar on the existing trace event owner.
        # Realized facts and physical failure are already stored above; only
        # settlement identity, exact prediction and clipped error need history.
        self.prediction_evidence_valid = (
            np.zeros((e, c), dtype=bool) if cfg.prediction.enabled else None
        )
        self.prediction_commitment_serial = (
            np.zeros((e, c), dtype=np.uint64) if cfg.prediction.enabled else None
        )
        self.prediction_commitment_action_id = (
            np.full((e, c), -1, dtype=np.int16) if cfg.prediction.enabled else None
        )
        self.prediction_values = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_FACT_WIDTH), dtype=np.float32)
            if cfg.prediction.enabled else None
        )
        self.prediction_error_values = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_FACT_WIDTH), dtype=np.float32)
            if cfg.prediction.enabled else None
        )
        self.association_reason = (
            np.zeros((e, c), dtype=np.uint8) if cfg.association_enabled else None
        )
        self.association_requested = (
            np.zeros((e, c), dtype=bool) if cfg.association_enabled else None
        )
        self.association_assigned = (
            np.zeros((e, c), dtype=bool) if cfg.association_enabled else None
        )
        self.associated_event_id = (
            np.zeros((e, c), dtype=np.uint64) if cfg.association_enabled else None
        )
        self.associated_event_tick = (
            np.full((e, c), -1, dtype=np.int64) if cfg.association_enabled else None
        )
        self.association_delay_ticks = (
            np.zeros((e, c), dtype=np.uint32) if cfg.association_enabled else None
        )
        self.association_similarity = (
            np.zeros((e, c), dtype=np.float32) if cfg.association_enabled else None
        )
        self.association_selected_count = (
            np.zeros((e, c), dtype=np.uint8) if cfg.association_enabled else None
        )
        self.secondary_associated_event_id = (
            np.zeros((e, c), dtype=np.uint64) if cfg.association_enabled else None
        )
        self.secondary_associated_event_tick = (
            np.full((e, c), -1, dtype=np.int64) if cfg.association_enabled else None
        )
        self.secondary_association_delay_ticks = (
            np.zeros((e, c), dtype=np.uint32) if cfg.association_enabled else None
        )
        self.secondary_association_similarity = (
            np.zeros((e, c), dtype=np.float32) if cfg.association_enabled else None
        )
        self.modulation_requested = (
            np.zeros((e, c), dtype=bool) if cfg.modulation_enabled else None
        )
        self.modulation_proposed = (
            np.zeros((e, c), dtype=bool) if cfg.modulation_enabled else None
        )
        self.modulation_reason = (
            np.zeros((e, c), dtype=np.uint8) if cfg.modulation_enabled else None
        )
        self.modulation_signal = (
            np.zeros((e, c), dtype=np.float32) if cfg.modulation_enabled else None
        )
        self.modulation_vector = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=np.float32)
            if cfg.modulation_enabled
            else None
        )
        self.binding_requested = (
            np.zeros((e, c), dtype=bool) if cfg.target_binding_enabled else None
        )
        self.binding_bound_any = (
            np.zeros((e, c), dtype=bool) if cfg.target_binding_enabled else None
        )
        self.binding_family_bound = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=bool)
            if cfg.target_binding_enabled
            else None
        )
        self.binding_reason = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=np.uint8)
            if cfg.target_binding_enabled
            else None
        )
        self.binding_target_kind = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=np.uint8)
            if cfg.target_binding_enabled
            else None
        )
        self.binding_target_index = (
            np.full((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), -1, dtype=np.int32)
            if cfg.target_binding_enabled
            else None
        )
        self.binding_target_id = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=np.uint32)
            if cfg.target_binding_enabled
            else None
        )
        self.binding_eligibility_value = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=np.float32)
            if cfg.target_binding_enabled
            else None
        )
        self.binding_eligibility_age = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=np.uint16)
            if cfg.target_binding_enabled
            else None
        )
        self.binding_family_proposal = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=np.float32)
            if cfg.target_binding_enabled
            else None
        )
        self.update_requested = (
            np.zeros((e, c), dtype=bool) if cfg.update_safety_enabled else None
        )
        self.update_proposed_any = (
            np.zeros((e, c), dtype=bool) if cfg.update_safety_enabled else None
        )
        self.update_family_proposed = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=bool)
            if cfg.update_safety_enabled
            else None
        )
        self.update_reason = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=np.uint8)
            if cfg.update_safety_enabled
            else None
        )
        self.update_expected_parameter_value = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=np.float32)
            if cfg.update_safety_enabled
            else None
        )
        self.update_raw_delta = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=np.float32)
            if cfg.update_safety_enabled
            else None
        )
        self.update_bounded_delta = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=np.float32)
            if cfg.update_safety_enabled
            else None
        )
        self.update_projected_parameter_value = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=np.float32)
            if cfg.update_safety_enabled
            else None
        )
        self.update_family_clip_applied = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=bool)
            if cfg.update_safety_enabled
            else None
        )
        self.update_parameter_bound_applied = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=bool)
            if cfg.update_safety_enabled
            else None
        )
        self.update_event_budget_scale = (
            np.zeros((e, c), dtype=np.float32) if cfg.update_safety_enabled else None
        )
        self.transaction_requested = (
            np.zeros((e, c), dtype=bool) if cfg.transaction_enabled else None
        )
        self.transaction_prepared = (
            np.zeros((e, c), dtype=bool) if cfg.transaction_enabled else None
        )
        self.transaction_shadow_applied = (
            np.zeros((e, c), dtype=bool) if cfg.transaction_enabled else None
        )
        self.transaction_rollback_verified = (
            np.zeros((e, c), dtype=bool) if cfg.transaction_enabled else None
        )
        self.transaction_family_prepared = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=bool)
            if cfg.transaction_enabled
            else None
        )
        self.transaction_reason = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=np.uint8)
            if cfg.transaction_enabled
            else None
        )
        self.transaction_cas_match = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=bool)
            if cfg.transaction_enabled
            else None
        )
        self.transaction_observed_parameter_value = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=np.float32)
            if cfg.transaction_enabled
            else None
        )
        self.transaction_shadow_applied_value = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=np.float32)
            if cfg.transaction_enabled
            else None
        )
        self.transaction_shadow_rollback_value = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=np.float32)
            if cfg.transaction_enabled
            else None
        )
        self.transaction_counted_cost_units = (
            np.zeros((e, c), dtype=np.uint32) if cfg.transaction_enabled else None
        )
        self.live_write_requested = (
            np.zeros((e, c), dtype=bool) if cfg.live_write_configured else None
        )
        self.live_write_authorized = (
            np.zeros((e, c), dtype=bool) if cfg.live_write_configured else None
        )
        self.live_write_committed = (
            np.zeros((e, c), dtype=bool) if cfg.live_write_configured else None
        )
        self.live_write_reason = (
            np.zeros((e, c), dtype=np.uint8) if cfg.live_write_configured else None
        )
        self.live_write_family_committed = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=bool)
            if cfg.live_write_configured else None
        )
        self.live_write_pre_value = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=np.float32)
            if cfg.live_write_configured else None
        )
        self.live_write_post_value = (
            np.zeros((e, c, SUBJECT_VM_MODULATION_TARGET_WIDTH), dtype=np.float32)
            if cfg.live_write_configured else None
        )
        self.live_write_ledger_slot = (
            np.full((e, c), -1, dtype=np.int16) if cfg.live_write_configured else None
        )
        self.live_write_rollback_due_tick = (
            np.full((e, c), -1, dtype=np.int64) if cfg.live_write_configured else None
        )
        self.live_write_counted_cost_units = (
            np.zeros((e, c), dtype=np.uint32) if cfg.live_write_configured else None
        )

    @staticmethod
    def base_snapshot_array_names() -> tuple[str, ...]:
        return (
            "write_cursor",
            "event_count",
            "event_valid",
            "event_id",
            "event_tick",
            "entity_id",
            "subject_id",
            "action_id",
            "target_subject_id",
            "success",
            "failure_reason",
            "sampled_probability",
            "thought_token",
            "action_potentials",
            "objective_delta",
            "resolution_resource_delta",
            "resolution_internal_resource_delta",
            "resolution_energy_cost",
        )

    @staticmethod
    def prediction_evidence_snapshot_array_names() -> tuple[str, ...]:
        return (
            "prediction_evidence_valid",
            "prediction_commitment_serial",
            "prediction_commitment_action_id",
            "prediction_values",
            "prediction_error_values",
        )

    @staticmethod
    def legacy_association_snapshot_array_names() -> tuple[str, ...]:
        return (
            "association_requested",
            "association_assigned",
            "associated_event_id",
            "associated_event_tick",
            "association_delay_ticks",
            "association_similarity",
        )

    @classmethod
    def association_snapshot_array_names(cls) -> tuple[str, ...]:
        return (
            "association_reason",
            *cls.legacy_association_snapshot_array_names(),
            "association_selected_count",
            "secondary_associated_event_id",
            "secondary_associated_event_tick",
            "secondary_association_delay_ticks",
            "secondary_association_similarity",
        )

    @staticmethod
    def modulation_snapshot_array_names() -> tuple[str, ...]:
        return (
            "modulation_requested",
            "modulation_proposed",
            "modulation_reason",
            "modulation_signal",
            "modulation_vector",
        )

    @staticmethod
    def legacy_binding_snapshot_array_names() -> tuple[str, ...]:
        return (
            "binding_requested",
            "binding_bound_any",
            "binding_family_bound",
            "binding_reason",
            "binding_target_kind",
            "binding_target_index",
            "binding_target_id",
            "binding_eligibility_value",
            "binding_family_proposal",
        )

    @classmethod
    def binding_snapshot_array_names(cls) -> tuple[str, ...]:
        names = list(cls.legacy_binding_snapshot_array_names())
        names.insert(-1, "binding_eligibility_age")
        return tuple(names)

    @staticmethod
    def update_snapshot_array_names() -> tuple[str, ...]:
        return (
            "update_requested",
            "update_proposed_any",
            "update_family_proposed",
            "update_reason",
            "update_expected_parameter_value",
            "update_raw_delta",
            "update_bounded_delta",
            "update_projected_parameter_value",
            "update_family_clip_applied",
            "update_parameter_bound_applied",
            "update_event_budget_scale",
        )

    @staticmethod
    def transaction_snapshot_array_names() -> tuple[str, ...]:
        return (
            "transaction_requested",
            "transaction_prepared",
            "transaction_shadow_applied",
            "transaction_rollback_verified",
            "transaction_family_prepared",
            "transaction_reason",
            "transaction_cas_match",
            "transaction_observed_parameter_value",
            "transaction_shadow_applied_value",
            "transaction_shadow_rollback_value",
            "transaction_counted_cost_units",
        )

    @staticmethod
    def live_write_snapshot_array_names() -> tuple[str, ...]:
        return (
            "live_write_requested", "live_write_authorized",
            "live_write_committed", "live_write_reason",
            "live_write_family_committed", "live_write_pre_value",
            "live_write_post_value", "live_write_ledger_slot",
            "live_write_rollback_due_tick", "live_write_counted_cost_units",
        )

    def snapshot_array_names(self) -> tuple[str, ...]:
        names = self.base_snapshot_array_names()
        if self.cfg.prediction.enabled:
            names += self.prediction_evidence_snapshot_array_names()
        if self.cfg.association_enabled:
            names += self.association_snapshot_array_names()
        if self.cfg.modulation_enabled:
            names += self.modulation_snapshot_array_names()
        if self.cfg.target_binding_enabled:
            names += self.binding_snapshot_array_names()
        if self.cfg.update_safety_enabled:
            names += self.update_snapshot_array_names()
        if self.cfg.transaction_enabled:
            names += self.transaction_snapshot_array_names()
        if self.cfg.live_write_configured:
            names += self.live_write_snapshot_array_names()
        return names

    def allocated_nbytes(self) -> int:
        return int(
            sum(getattr(self, name).nbytes for name in self.snapshot_array_names())
        )

    def _rows(self, rows: np.ndarray) -> np.ndarray:
        normalized = np.asarray(rows, dtype=np.int32)
        if normalized.ndim != 1:
            raise ValueError("subject_vm trace rows must be one-dimensional")
        if normalized.size and (
            np.any(normalized < 0)
            or np.any(normalized >= self.entity_capacity)
            or np.unique(normalized).size != normalized.size
        ):
            raise ValueError("subject_vm trace rows must be unique in-capacity indices")
        return normalized

    def clear_rows(self, rows: np.ndarray) -> None:
        rows = self._rows(rows)
        if rows.size == 0:
            return
        for name in self.snapshot_array_names():
            array = getattr(self, name)
            if name in {"event_tick", "action_id", "prediction_commitment_action_id", "associated_event_tick", "secondary_associated_event_tick", "live_write_ledger_slot", "live_write_rollback_due_tick"}:
                array[rows] = -1
            else:
                array[rows] = 0

    initialize_rows = clear_rows

    def move_rows(self, source_rows: np.ndarray, destination_rows: np.ndarray) -> None:
        sources = self._rows(source_rows)
        destinations = self._rows(destination_rows)
        if sources.shape != destinations.shape:
            raise ValueError("subject_vm trace compaction rows must match")
        if sources.size == 0:
            return
        if np.intersect1d(sources, destinations).size:
            raise ValueError("subject_vm trace compaction rows must be disjoint")
        for name in self.snapshot_array_names():
            array = getattr(self, name)
            array[destinations] = array[sources]
        self.clear_rows(sources)

    def _clear_slot(self, row: int, slot: int) -> None:
        self.event_valid[row, slot] = False
        self.event_id[row, slot] = 0
        self.event_tick[row, slot] = -1
        self.entity_id[row, slot] = 0
        self.subject_id[row, slot] = 0
        self.action_id[row, slot] = -1
        self.target_subject_id[row, slot] = 0
        self.success[row, slot] = False
        self.failure_reason[row, slot] = 0
        self.sampled_probability[row, slot] = 0.0
        self.thought_token[row, slot] = 0.0
        self.action_potentials[row, slot] = 0.0
        self.objective_delta[row, slot] = 0.0
        self.resolution_resource_delta[row, slot] = 0.0
        self.resolution_internal_resource_delta[row, slot] = 0.0
        self.resolution_energy_cost[row, slot] = 0.0
        if self.cfg.prediction.enabled:
            assert self.prediction_evidence_valid is not None
            assert self.prediction_commitment_serial is not None
            assert self.prediction_commitment_action_id is not None
            assert self.prediction_values is not None
            assert self.prediction_error_values is not None
            self.prediction_evidence_valid[row, slot] = False
            self.prediction_commitment_serial[row, slot] = 0
            self.prediction_commitment_action_id[row, slot] = -1
            self.prediction_values[row, slot] = 0.0
            self.prediction_error_values[row, slot] = 0.0
        if self.cfg.association_enabled:
            assert self.association_reason is not None
            assert self.association_requested is not None
            assert self.association_assigned is not None
            assert self.associated_event_id is not None
            assert self.associated_event_tick is not None
            assert self.association_delay_ticks is not None
            assert self.association_similarity is not None
            assert self.association_selected_count is not None
            assert self.secondary_associated_event_id is not None
            assert self.secondary_associated_event_tick is not None
            assert self.secondary_association_delay_ticks is not None
            assert self.secondary_association_similarity is not None
            self.association_reason[row, slot] = 0
            self.association_requested[row, slot] = False
            self.association_assigned[row, slot] = False
            self.associated_event_id[row, slot] = 0
            self.associated_event_tick[row, slot] = -1
            self.association_delay_ticks[row, slot] = 0
            self.association_similarity[row, slot] = 0.0
            self.association_selected_count[row, slot] = 0
            self.secondary_associated_event_id[row, slot] = 0
            self.secondary_associated_event_tick[row, slot] = -1
            self.secondary_association_delay_ticks[row, slot] = 0
            self.secondary_association_similarity[row, slot] = 0.0
        if self.cfg.modulation_enabled:
            assert self.modulation_requested is not None
            assert self.modulation_proposed is not None
            assert self.modulation_reason is not None
            assert self.modulation_signal is not None
            assert self.modulation_vector is not None
            self.modulation_requested[row, slot] = False
            self.modulation_proposed[row, slot] = False
            self.modulation_reason[row, slot] = 0
            self.modulation_signal[row, slot] = 0.0
            self.modulation_vector[row, slot] = 0.0
        if self.cfg.target_binding_enabled:
            assert self.binding_requested is not None
            assert self.binding_bound_any is not None
            assert self.binding_family_bound is not None
            assert self.binding_reason is not None
            assert self.binding_target_kind is not None
            assert self.binding_target_index is not None
            assert self.binding_target_id is not None
            assert self.binding_eligibility_value is not None
            assert self.binding_eligibility_age is not None
            assert self.binding_family_proposal is not None
            self.binding_requested[row, slot] = False
            self.binding_bound_any[row, slot] = False
            self.binding_family_bound[row, slot] = False
            self.binding_reason[row, slot] = 0
            self.binding_target_kind[row, slot] = 0
            self.binding_target_index[row, slot] = -1
            self.binding_target_id[row, slot] = 0
            self.binding_eligibility_value[row, slot] = 0.0
            self.binding_eligibility_age[row, slot] = 0
            self.binding_family_proposal[row, slot] = 0.0
        if self.cfg.update_safety_enabled:
            assert self.update_requested is not None
            assert self.update_proposed_any is not None
            assert self.update_family_proposed is not None
            assert self.update_reason is not None
            assert self.update_expected_parameter_value is not None
            assert self.update_raw_delta is not None
            assert self.update_bounded_delta is not None
            assert self.update_projected_parameter_value is not None
            assert self.update_family_clip_applied is not None
            assert self.update_parameter_bound_applied is not None
            assert self.update_event_budget_scale is not None
            self.update_requested[row, slot] = False
            self.update_proposed_any[row, slot] = False
            self.update_family_proposed[row, slot] = False
            self.update_reason[row, slot] = 0
            self.update_expected_parameter_value[row, slot] = 0.0
            self.update_raw_delta[row, slot] = 0.0
            self.update_bounded_delta[row, slot] = 0.0
            self.update_projected_parameter_value[row, slot] = 0.0
            self.update_family_clip_applied[row, slot] = False
            self.update_parameter_bound_applied[row, slot] = False
            self.update_event_budget_scale[row, slot] = 0.0
        if self.cfg.transaction_enabled:
            assert self.transaction_requested is not None
            assert self.transaction_prepared is not None
            assert self.transaction_shadow_applied is not None
            assert self.transaction_rollback_verified is not None
            assert self.transaction_family_prepared is not None
            assert self.transaction_reason is not None
            assert self.transaction_cas_match is not None
            assert self.transaction_observed_parameter_value is not None
            assert self.transaction_shadow_applied_value is not None
            assert self.transaction_shadow_rollback_value is not None
            assert self.transaction_counted_cost_units is not None
            self.transaction_requested[row, slot] = False
            self.transaction_prepared[row, slot] = False
            self.transaction_shadow_applied[row, slot] = False
            self.transaction_rollback_verified[row, slot] = False
            self.transaction_family_prepared[row, slot] = False
            self.transaction_reason[row, slot] = 0
            self.transaction_cas_match[row, slot] = False
            self.transaction_observed_parameter_value[row, slot] = 0.0
            self.transaction_shadow_applied_value[row, slot] = 0.0
            self.transaction_shadow_rollback_value[row, slot] = 0.0
            self.transaction_counted_cost_units[row, slot] = 0
        if self.cfg.live_write_configured:
            assert self.live_write_requested is not None
            assert self.live_write_authorized is not None
            assert self.live_write_committed is not None
            assert self.live_write_reason is not None
            assert self.live_write_family_committed is not None
            assert self.live_write_pre_value is not None
            assert self.live_write_post_value is not None
            assert self.live_write_ledger_slot is not None
            assert self.live_write_rollback_due_tick is not None
            assert self.live_write_counted_cost_units is not None
            self.live_write_requested[row, slot] = False
            self.live_write_authorized[row, slot] = False
            self.live_write_committed[row, slot] = False
            self.live_write_reason[row, slot] = 0
            self.live_write_family_committed[row, slot] = False
            self.live_write_pre_value[row, slot] = 0.0
            self.live_write_post_value[row, slot] = 0.0
            self.live_write_ledger_slot[row, slot] = -1
            self.live_write_rollback_due_tick[row, slot] = -1
            self.live_write_counted_cost_units[row, slot] = 0

    def expire(self, tick: int) -> int:
        expired = self.event_valid & (
            (int(tick) - self.event_tick) > self.retention_ticks
        )
        rows, slots = np.nonzero(expired)
        for row, slot in zip(rows.tolist(), slots.tolist(), strict=True):
            self._clear_slot(row, slot)
        if rows.size:
            self.event_count = self.event_valid.sum(axis=1, dtype=np.uint32)
        return int(rows.size)

    @staticmethod
    def _validate_event_batch(batch: SubjectVMObjectiveEventBatch) -> int:
        rows = np.asarray(batch.rows)
        if rows.ndim != 1:
            raise ValueError("subject_vm objective event rows must be one-dimensional")
        count = int(rows.size)
        vectors = (
            batch.event_ids,
            batch.entity_ids,
            batch.subject_ids,
            batch.action_ids,
            batch.target_subject_ids,
            batch.success,
            batch.failure_reason,
            batch.sampled_probability,
            batch.resolution_energy_cost,
        )
        if any(np.asarray(value).shape != (count,) for value in vectors):
            raise ValueError("subject_vm objective event vectors must align with rows")
        if np.asarray(batch.objective_delta).shape != (
            count,
            OBJECTIVE_EVENT_DELTA_WIDTH,
        ):
            raise ValueError("subject_vm objective delta has an invalid shape")
        for value in (
            batch.resolution_resource_delta,
            batch.resolution_internal_resource_delta,
        ):
            if np.asarray(value).shape != (count, RESOURCE_DELTA_WIDTH):
                raise ValueError("subject_vm resource delta has an invalid shape")
        if batch.target_entity_ids is not None and np.asarray(
            batch.target_entity_ids
        ).shape != (count,):
            raise ValueError("subject_vm target entity provenance must align with rows")
        if batch.argument_coordinates is not None:
            coordinates = np.asarray(batch.argument_coordinates, dtype=np.int16)
            if coordinates.ndim != 2 or coordinates.shape[0] != count:
                raise ValueError("subject_vm argument coordinates have an invalid shape")
            if batch.argument_values is not None:
                values = np.asarray(batch.argument_values, dtype=np.float32)
                if values.shape != coordinates.shape or np.any(~np.isfinite(values)):
                    raise ValueError("subject_vm argument values have an invalid shape")
                if np.any(values[coordinates < 0] != 0.0):
                    raise ValueError("subject_vm padded argument values must be zero")
        elif batch.argument_values is not None:
            raise ValueError("subject_vm argument values require coordinates")
        relation_values = (
            batch.relation_reference_slots,
            batch.relation_reference_event_ids,
            batch.relation_source_entity_ids,
            batch.relation_target_entity_ids,
            batch.relation_source_subject_ids,
            batch.relation_target_subject_ids,
        )
        if any(value is not None for value in relation_values):
            if any(value is None for value in relation_values):
                raise ValueError("subject_vm relation provenance fields must be supplied together")
            relation_slots = np.asarray(batch.relation_reference_slots, dtype=np.int16)
            relation_ids = np.asarray(batch.relation_reference_event_ids, dtype=np.uint64)
            relation_sources = np.asarray(batch.relation_source_entity_ids, dtype=np.uint64)
            relation_targets = np.asarray(batch.relation_target_entity_ids, dtype=np.uint64)
            relation_source_subjects = np.asarray(
                batch.relation_source_subject_ids, dtype=np.uint64
            )
            relation_target_subjects = np.asarray(
                batch.relation_target_subject_ids, dtype=np.uint64
            )
            if any(
                value.shape != (count,)
                for value in (
                    relation_slots,
                    relation_ids,
                    relation_sources,
                    relation_targets,
                    relation_source_subjects,
                    relation_target_subjects,
                )
            ):
                raise ValueError("subject_vm relation provenance must align with rows")
            relation_selected = relation_slots >= 0
            if np.any(relation_slots < -1):
                raise ValueError("subject_vm relation reference slots are invalid")
            if np.any((relation_ids != 0) != relation_selected) or np.any(
                (relation_sources != 0) != relation_selected
            ) or np.any((relation_targets != 0) != relation_selected) or np.any(
                (relation_source_subjects != 0) != relation_selected
            ) or np.any((relation_target_subjects != 0) != relation_selected):
                raise ValueError("subject_vm relation provenance is incomplete")
            if np.any(relation_selected & (relation_sources == relation_targets)):
                raise ValueError("subject_vm relation endpoints must differ")
        return count

    def _association_address_tokens(
        self,
        *,
        batch: SubjectVMObjectiveEventBatch,
        tokens: SubjectVMThoughtTokenBatch,
        emitted: np.ndarray,
        accounting: SubjectVMTraceAccounting,
    ) -> np.ndarray:
        """Return the token batch consumed and stored by association addressing.

        ``native`` preserves the historical path.  The two explicit Stage-3C-32
        modes execute the same deterministic sorting/copy loop: identity keeps
        each subject's coordinate, while cyclic-donor shifts that coordinate to
        another subject at the same tick.  Both modes retain the exact float32
        marginal and allocate no branch-specific persistent array.
        """

        mode = str(self.association_coordinate_alignment_mode)
        source = np.asarray(tokens.tokens, dtype=np.float32)
        if mode == ASSOCIATION_ALIGNMENT_NATIVE:
            return source
        if mode not in {
            ASSOCIATION_ALIGNMENT_IDENTITY,
            ASSOCIATION_ALIGNMENT_CYCLIC_DONOR,
        }:
            raise ValueError("unsupported subject_vm association coordinate alignment mode")
        port = int(self.association_coordinate_alignment_port)
        if not 0 <= port < self.token_width:
            raise ValueError("subject_vm association coordinate alignment port is invalid")
        active = np.flatnonzero(np.asarray(emitted, dtype=bool)).tolist()
        if len(active) < 2:
            raise ValueError(
                "subject_vm association coordinate alignment requires at least two emitted subjects"
            )
        ordered = sorted(
            active,
            key=lambda index: (
                int(batch.subject_ids[index]),
                int(batch.entity_ids[index]),
                int(batch.rows[index]),
            ),
        )
        ordered_subjects = [int(batch.subject_ids[index]) for index in ordered]
        if len(set(ordered_subjects)) != len(ordered_subjects):
            raise ValueError(
                "subject_vm association coordinate alignment requires unique stable subjects"
            )
        if mode == ASSOCIATION_ALIGNMENT_IDENTITY:
            shift = 0
        else:
            origin = int(self.association_coordinate_alignment_origin_tick)
            tick_offset = int(batch.tick) - origin
            if tick_offset < 0:
                raise ValueError(
                    "subject_vm association coordinate alignment tick precedes its origin"
                )
            shift = 1 + (tick_offset % (len(ordered) - 1))

        transformed = source.copy()
        original_values = np.asarray(
            [source[index, port] for index in ordered], dtype=np.float32
        )
        assigned_values: list[np.float32] = []
        self_donor_count = 0
        for position, receiver_index in enumerate(ordered):
            donor_index = ordered[(position + shift) % len(ordered)]
            transformed[receiver_index, port] = source[donor_index, port]
            assigned_values.append(np.float32(source[donor_index, port]))
            self_donor_count += int(donor_index == receiver_index)

        marginal_preserved = bool(
            np.array_equal(
                np.sort(original_values),
                np.sort(np.asarray(assigned_values, dtype=np.float32)),
            )
        )
        accounting.association_alignment_batches += 1
        accounting.association_alignment_assignments += len(ordered)
        accounting.association_alignment_self_donor_assignments += self_donor_count
        if not marginal_preserved:
            accounting.association_alignment_marginal_mismatches += 1
            raise ValueError(
                "subject_vm association coordinate alignment changed the tickwise marginal"
            )
        if mode == ASSOCIATION_ALIGNMENT_CYCLIC_DONOR and self_donor_count:
            raise ValueError(
                "subject_vm cyclic association coordinate alignment assigned a self donor"
            )
        return transformed

    def append(
        self,
        batch: SubjectVMObjectiveEventBatch,
        tokens: SubjectVMThoughtTokenBatch,
        *,
        owner_entity_ids: np.ndarray,
        owner_subject_ids: np.ndarray,
        accounting: SubjectVMTraceAccounting,
        target_candidates: SubjectVMTargetCandidateBatch | None = None,
        graph_storage: SubjectVMStorage | None = None,
        live_write_ledger: SubjectVMLiveWriteLedger | None = None,
        evaluation_ledger: SubjectVMEvaluationLedger | None = None,
    ) -> SubjectVMAssociationPhysicalCostBatch:
        count = self._validate_event_batch(batch)
        rows = self._rows(batch.rows)
        token_rows = self._rows(tokens.rows)
        if int(batch.tick) != int(tokens.tick) or not np.array_equal(rows, token_rows):
            raise ValueError("subject_vm token/event batches do not align")
        if np.asarray(tokens.emitted).shape != (count,):
            raise ValueError("subject_vm token emitted mask has an invalid shape")
        if np.asarray(tokens.tokens).shape != (count, self.token_width):
            raise ValueError("subject_vm thought token has an invalid shape")
        if np.asarray(tokens.action_potentials).shape != (count, ACTION_PORT_WIDTH):
            raise ValueError("subject_vm action potentials have an invalid shape")
        if self.cfg.target_binding_enabled:
            if target_candidates is None:
                raise ValueError("subject_vm target binding requires pre-activation candidates")
            if int(target_candidates.tick) != int(batch.tick):
                raise ValueError("subject_vm target candidates tick does not align")
            candidate_rows = self._rows(target_candidates.rows)
            if not np.array_equal(candidate_rows, rows):
                raise ValueError("subject_vm target candidates rows do not align")
            expected_shape = (count, SUBJECT_VM_MODULATION_TARGET_WIDTH)
            for value in (
                target_candidates.target_kind,
                target_candidates.target_index,
                target_candidates.target_id,
                target_candidates.eligibility_value,
                target_candidates.eligibility_age,
            ):
                if np.asarray(value).shape != expected_shape:
                    raise ValueError("subject_vm target candidates have an invalid shape")
        elif target_candidates is not None:
            raise ValueError("inactive subject_vm target binding cannot accept candidates")
        if self.cfg.update_safety_enabled and graph_storage is None:
            raise ValueError("subject_vm update safety requires graph storage")
        if not self.cfg.update_safety_enabled and graph_storage is not None:
            raise ValueError("inactive subject_vm update safety cannot accept graph storage")
        if self.cfg.live_write_configured and live_write_ledger is None:
            raise ValueError("subject_vm Stage-3C-4 requires a live-write ledger")
        if not self.cfg.live_write_configured and live_write_ledger is not None:
            raise ValueError("inactive subject_vm live write cannot accept a ledger")
        if self.cfg.evaluation_enabled and evaluation_ledger is None:
            raise ValueError("subject_vm Stage-3C-5 requires an evaluation ledger")
        if not self.cfg.evaluation_enabled and evaluation_ledger is not None:
            raise ValueError("inactive subject_vm evaluation cannot accept a ledger")
        if not np.array_equal(owner_entity_ids[rows], batch.entity_ids):
            raise ValueError("subject_vm trace entity ownership is stale")
        if not np.array_equal(owner_subject_ids[rows], batch.subject_ids):
            raise ValueError("subject_vm trace subject ownership is stale")
        finite_values = (
            tokens.tokens,
            tokens.action_potentials,
            batch.objective_delta,
            batch.resolution_resource_delta,
            batch.resolution_internal_resource_delta,
            batch.resolution_energy_cost,
            batch.sampled_probability,
        )
        if any(np.any(~np.isfinite(value)) for value in finite_values):
            raise ValueError("subject_vm token/event values must be finite")

        accounting.expired_events += self.expire(batch.tick)
        emitted = np.asarray(tokens.emitted, dtype=bool)
        selected_reference_count = np.zeros(count, dtype=np.int64)
        association_tokens = self._association_address_tokens(
            batch=batch, tokens=tokens, emitted=emitted, accounting=accounting
        )
        for index in np.flatnonzero(emitted).tolist():
            row = int(rows[index])
            slot = int(self.write_cursor[row] % self.capacity)
            association = None
            if self.cfg.association_enabled:
                association = select_delayed_association_candidate(
                    cfg=self.cfg.association,
                    tie_break=self.association_tie_break,
                    candidate_limit=self.association_candidate_limit,
                    current_tick=int(batch.tick),
                    current_token=np.asarray(association_tokens[index], dtype=np.float32),
                    event_valid=self.event_valid[row],
                    event_ids=self.event_id[row],
                    event_ticks=self.event_tick[row],
                    historical_tokens=self.thought_token[row],
                    excluded_slot=slot,
                    excluded_token_ports=(
                        modulation_control_ports(self.cfg.modulation)
                        if self.cfg.modulation_enabled
                        else ()
                    ),
                )
                accounting.association_evaluated_candidates += int(
                    association.evaluated_candidate_count
                )
                accounting.association_above_threshold_candidates += int(
                    association.above_threshold_candidate_count
                )
                if association.requested:
                    accounting.association_requests += 1
                else:
                    accounting.association_unassigned_no_request += 1
                if association.assigned:
                    accounting.association_assignments += 1
                    accounting.association_selected_references += int(association.selected_count)
                    selected_reference_count[index] = int(association.selected_count)
                elif association.reason in {"zero-query", "zero-candidate"}:
                    accounting.association_unassigned_zero_query += 1
                elif association.reason == "no-candidate":
                    accounting.association_unassigned_no_candidate += 1
                elif association.reason == "below-threshold":
                    accounting.association_unassigned_below_threshold += 1
            modulation = None
            if self.cfg.modulation_enabled:
                assert association is not None
                current_facts = objective_fact_vector(
                    objective_delta=batch.objective_delta[index],
                    resource_delta=batch.resolution_resource_delta[index],
                    internal_resource_delta=batch.resolution_internal_resource_delta[index],
                    energy_cost=float(batch.resolution_energy_cost[index]),
                )
                historical_facts = None
                if association.assigned:
                    selected_facts: list[np.ndarray] = []
                    for historical_event_id, historical_event_tick in zip(
                        association.selected_event_ids,
                        association.selected_event_ticks,
                        strict=True,
                    ):
                        matches = np.flatnonzero(
                            self.event_valid[row]
                            & (self.event_id[row] == np.uint64(historical_event_id))
                            & (self.event_tick[row] == int(historical_event_tick))
                        )
                        if matches.size != 1:
                            selected_facts = []
                            break
                        historical_slot = int(matches[0])
                        selected_facts.append(
                            objective_fact_vector(
                                objective_delta=self.objective_delta[row, historical_slot],
                                resource_delta=self.resolution_resource_delta[row, historical_slot],
                                internal_resource_delta=self.resolution_internal_resource_delta[row, historical_slot],
                                energy_cost=float(self.resolution_energy_cost[row, historical_slot]),
                            )
                        )
                    if selected_facts:
                        historical_facts = np.mean(
                            np.stack(selected_facts, axis=0), axis=0, dtype=np.float64
                        )
                modulation = propose_modulation(
                    cfg=self.cfg.modulation,
                    current_token=np.asarray(tokens.tokens[index], dtype=np.float32),
                    association=association,
                    current_facts=current_facts,
                    historical_facts=historical_facts,
                )
                if modulation.requested:
                    accounting.modulation_requests += 1
                else:
                    accounting.modulation_not_requested += 1
                if modulation.proposed:
                    accounting.modulation_proposals += 1
                elif modulation.reason == "no-association":
                    accounting.modulation_rejected_no_association += 1
                elif modulation.reason == "missing-historical-event":
                    accounting.modulation_rejected_missing_history += 1
                elif modulation.reason == "zero-fact-weights":
                    accounting.modulation_rejected_zero_fact_weights += 1
                elif modulation.reason == "zero-fact-contrast":
                    accounting.modulation_rejected_zero_fact_contrast += 1
                elif modulation.reason == "zero-target-weights":
                    accounting.modulation_rejected_zero_target_weights += 1
                elif modulation.reason == "zero-signal":
                    accounting.modulation_rejected_zero_signal += 1
            binding = None
            if self.cfg.target_binding_enabled:
                assert modulation is not None and target_candidates is not None
                binding = bind_modulation_targets(
                    modulation=modulation,
                    candidates=target_candidates,
                    candidate_row=index,
                )
                if binding.requested:
                    accounting.binding_requests += 1
                else:
                    accounting.binding_rejected_no_modulation += 1
                if binding.bound_any:
                    accounting.binding_bound_events += 1
                accounting.binding_bound_targets += int(np.count_nonzero(binding.family_bound))
                accounting.binding_rejected_zero_family += int(
                    np.count_nonzero(
                        binding.reason == BINDING_REASON_CODES["zero-family-proposal"]
                    )
                )
                accounting.binding_rejected_no_carrier += int(
                    np.count_nonzero(
                        binding.reason == BINDING_REASON_CODES["no-valid-local-carrier"]
                    )
                )
            update = None
            if self.cfg.update_safety_enabled:
                assert binding is not None and graph_storage is not None
                update = propose_safe_parameter_deltas(
                    graph_storage,
                    row=row,
                    binding=binding,
                    cfg=self.cfg.update_safety,
                )
                if update.requested:
                    accounting.update_requests += 1
                if update.proposed_any:
                    accounting.update_proposed_events += 1
                accounting.update_proposed_targets += int(
                    np.count_nonzero(update.family_proposed)
                )
                accounting.update_rejected_stale_target += int(
                    np.count_nonzero(
                        update.reason == UPDATE_REASON_CODES["stale-target"]
                    )
                )
                accounting.update_rejected_below_minimum += int(
                    np.count_nonzero(
                        update.reason == UPDATE_REASON_CODES["candidate-below-minimum"]
                    )
                )
                accounting.update_rejected_parameter_bound += int(
                    np.count_nonzero(
                        update.reason == UPDATE_REASON_CODES["parameter-bound-no-room"]
                    )
                )
                accounting.update_family_clips += int(
                    np.count_nonzero(update.family_clip_applied)
                )
                accounting.update_event_budget_scales += int(
                    update.event_budget_scale < 1.0
                )
            transaction = None
            if self.cfg.transaction_enabled:
                assert binding is not None and update is not None and graph_storage is not None
                transaction = prepare_shadow_transaction(
                    graph_storage,
                    row=row,
                    binding=binding,
                    update=update,
                    cfg=self.cfg.transaction,
                )
                if transaction.requested:
                    accounting.transaction_requests += 1
                if transaction.prepared:
                    accounting.transaction_prepared_events += 1
                    accounting.transaction_prepared_targets += int(
                        np.count_nonzero(transaction.family_prepared)
                    )
                    accounting.transaction_counted_cost_units += int(
                        transaction.counted_cost_units
                    )
                accounting.transaction_cas_rejections += int(
                    np.count_nonzero(
                        transaction.reason
                        == TRANSACTION_REASON_CODES["compare-and-swap-mismatch"]
                    )
                )
                accounting.transaction_aborts += int(
                    transaction.requested and not transaction.prepared
                )
                accounting.transaction_rollback_failures += int(
                    transaction.shadow_applied and not transaction.rollback_verified
                )
            live_write = None
            if self.cfg.live_write_configured:
                assert live_write_ledger is not None
                assert binding is not None and update is not None and transaction is not None
                live_write = live_write_ledger.commit(
                    graph_storage,
                    row=row,
                    tick=int(batch.tick),
                    event_id=int(batch.event_ids[index]),
                    binding=binding,
                    update=update,
                    transaction=transaction,
                )
                if live_write.requested:
                    accounting.live_write_requests += 1
                if live_write.authorized:
                    accounting.live_write_authorized_events += 1
                if live_write.committed:
                    accounting.live_write_committed_events += 1
                    accounting.live_write_committed_targets += int(
                        np.count_nonzero(live_write.family_committed)
                    )
                    accounting.live_write_counted_cost_units += int(
                        live_write.counted_cost_units
                    )
                elif live_write.control_reserved:
                    accounting.live_write_control_reservations += 1
                elif live_write.requested:
                    accounting.live_write_rejections += 1
                if evaluation_ledger is not None:
                    evaluation_slot = evaluation_ledger.register(
                        row=row,
                        tick=int(batch.tick),
                        event_id=int(batch.event_ids[index]),
                        binding=binding,
                        update=update,
                        transaction=transaction,
                        live_write=live_write,
                    )
                    if evaluation_slot >= 0:
                        accounting.evaluation_windows_registered += 1
            if self.event_valid[row, slot]:
                accounting.overwritten_events += 1
            self._clear_slot(row, slot)
            self.event_valid[row, slot] = True
            self.event_id[row, slot] = np.uint64(batch.event_ids[index])
            self.event_tick[row, slot] = int(batch.tick)
            self.entity_id[row, slot] = np.uint64(batch.entity_ids[index])
            self.subject_id[row, slot] = np.uint64(batch.subject_ids[index])
            self.action_id[row, slot] = np.int16(batch.action_ids[index])
            self.target_subject_id[row, slot] = np.uint64(batch.target_subject_ids[index])
            self.success[row, slot] = bool(batch.success[index])
            self.failure_reason[row, slot] = np.uint8(batch.failure_reason[index])
            self.sampled_probability[row, slot] = np.float32(
                batch.sampled_probability[index]
            )
            self.thought_token[row, slot] = np.asarray(
                association_tokens[index], dtype=np.float32
            )
            self.action_potentials[row, slot] = np.asarray(
                tokens.action_potentials[index], dtype=np.float32
            )
            self.objective_delta[row, slot] = np.asarray(
                batch.objective_delta[index], dtype=np.float32
            )
            self.resolution_resource_delta[row, slot] = np.asarray(
                batch.resolution_resource_delta[index], dtype=np.float32
            )
            self.resolution_internal_resource_delta[row, slot] = np.asarray(
                batch.resolution_internal_resource_delta[index], dtype=np.float32
            )
            self.resolution_energy_cost[row, slot] = np.float32(
                batch.resolution_energy_cost[index]
            )
            if association is not None:
                assert self.association_reason is not None
                assert self.association_requested is not None
                assert self.association_assigned is not None
                assert self.associated_event_id is not None
                assert self.associated_event_tick is not None
                assert self.association_delay_ticks is not None
                assert self.association_similarity is not None
                assert self.association_selected_count is not None
                assert self.secondary_associated_event_id is not None
                assert self.secondary_associated_event_tick is not None
                assert self.secondary_association_delay_ticks is not None
                assert self.secondary_association_similarity is not None
                self.association_reason[row, slot] = np.uint8(ASSOCIATION_REASON_CODES[association.reason])
                self.association_requested[row, slot] = association.requested
                self.association_assigned[row, slot] = association.assigned
                self.associated_event_id[row, slot] = np.uint64(
                    association.associated_event_id
                )
                self.associated_event_tick[row, slot] = int(
                    association.associated_event_tick
                )
                self.association_delay_ticks[row, slot] = np.uint32(
                    association.delay_ticks
                )
                self.association_similarity[row, slot] = np.float32(
                    association.similarity
                )
                self.association_selected_count[row, slot] = np.uint8(
                    association.selected_count
                )
                if association.selected_count > 1:
                    self.secondary_associated_event_id[row, slot] = np.uint64(
                        association.selected_event_ids[1]
                    )
                    self.secondary_associated_event_tick[row, slot] = int(
                        association.selected_event_ticks[1]
                    )
                    self.secondary_association_delay_ticks[row, slot] = np.uint32(
                        association.selected_delay_ticks[1]
                    )
                    self.secondary_association_similarity[row, slot] = np.float32(
                        association.selected_similarities[1]
                    )
            if modulation is not None:
                assert self.modulation_requested is not None
                assert self.modulation_proposed is not None
                assert self.modulation_reason is not None
                assert self.modulation_signal is not None
                assert self.modulation_vector is not None
                self.modulation_requested[row, slot] = modulation.requested
                self.modulation_proposed[row, slot] = modulation.proposed
                self.modulation_reason[row, slot] = np.uint8(
                    MODULATION_REASON_CODES[modulation.reason]
                )
                self.modulation_signal[row, slot] = np.float32(modulation.signal)
                self.modulation_vector[row, slot] = np.asarray(
                    modulation.vector, dtype=np.float32
                )
            if binding is not None:
                assert self.binding_requested is not None
                assert self.binding_bound_any is not None
                assert self.binding_family_bound is not None
                assert self.binding_reason is not None
                assert self.binding_target_kind is not None
                assert self.binding_target_index is not None
                assert self.binding_target_id is not None
                assert self.binding_eligibility_value is not None
                assert self.binding_eligibility_age is not None
                assert self.binding_family_proposal is not None
                self.binding_requested[row, slot] = binding.requested
                self.binding_bound_any[row, slot] = binding.bound_any
                self.binding_family_bound[row, slot] = binding.family_bound
                self.binding_reason[row, slot] = binding.reason
                self.binding_target_kind[row, slot] = binding.target_kind
                self.binding_target_index[row, slot] = binding.target_index
                self.binding_target_id[row, slot] = binding.target_id
                self.binding_eligibility_value[row, slot] = binding.eligibility_value
                self.binding_eligibility_age[row, slot] = binding.eligibility_age
                self.binding_family_proposal[row, slot] = binding.family_proposal
            if update is not None:
                assert self.update_requested is not None
                assert self.update_proposed_any is not None
                assert self.update_family_proposed is not None
                assert self.update_reason is not None
                assert self.update_expected_parameter_value is not None
                assert self.update_raw_delta is not None
                assert self.update_bounded_delta is not None
                assert self.update_projected_parameter_value is not None
                assert self.update_family_clip_applied is not None
                assert self.update_parameter_bound_applied is not None
                assert self.update_event_budget_scale is not None
                self.update_requested[row, slot] = update.requested
                self.update_proposed_any[row, slot] = update.proposed_any
                self.update_family_proposed[row, slot] = update.family_proposed
                self.update_reason[row, slot] = update.reason
                self.update_expected_parameter_value[row, slot] = (
                    update.expected_parameter_value
                )
                self.update_raw_delta[row, slot] = update.raw_delta
                self.update_bounded_delta[row, slot] = update.bounded_delta
                self.update_projected_parameter_value[row, slot] = (
                    update.projected_parameter_value
                )
                self.update_family_clip_applied[row, slot] = (
                    update.family_clip_applied
                )
                self.update_parameter_bound_applied[row, slot] = (
                    update.parameter_bound_applied
                )
                self.update_event_budget_scale[row, slot] = np.float32(
                    update.event_budget_scale
                )
            if transaction is not None:
                assert self.transaction_requested is not None
                assert self.transaction_prepared is not None
                assert self.transaction_shadow_applied is not None
                assert self.transaction_rollback_verified is not None
                assert self.transaction_family_prepared is not None
                assert self.transaction_reason is not None
                assert self.transaction_cas_match is not None
                assert self.transaction_observed_parameter_value is not None
                assert self.transaction_shadow_applied_value is not None
                assert self.transaction_shadow_rollback_value is not None
                assert self.transaction_counted_cost_units is not None
                self.transaction_requested[row, slot] = transaction.requested
                self.transaction_prepared[row, slot] = transaction.prepared
                self.transaction_shadow_applied[row, slot] = transaction.shadow_applied
                self.transaction_rollback_verified[row, slot] = transaction.rollback_verified
                self.transaction_family_prepared[row, slot] = transaction.family_prepared
                self.transaction_reason[row, slot] = transaction.reason
                self.transaction_cas_match[row, slot] = transaction.cas_match
                self.transaction_observed_parameter_value[row, slot] = (
                    transaction.observed_parameter_value
                )
                self.transaction_shadow_applied_value[row, slot] = (
                    transaction.shadow_applied_value
                )
                self.transaction_shadow_rollback_value[row, slot] = (
                    transaction.shadow_rollback_value
                )
                self.transaction_counted_cost_units[row, slot] = np.uint32(
                    transaction.counted_cost_units
                )
            if live_write is not None:
                assert self.live_write_requested is not None
                assert self.live_write_authorized is not None
                assert self.live_write_committed is not None
                assert self.live_write_reason is not None
                assert self.live_write_family_committed is not None
                assert self.live_write_pre_value is not None
                assert self.live_write_post_value is not None
                assert self.live_write_ledger_slot is not None
                assert self.live_write_rollback_due_tick is not None
                assert self.live_write_counted_cost_units is not None
                self.live_write_requested[row, slot] = live_write.requested
                self.live_write_authorized[row, slot] = live_write.authorized
                self.live_write_committed[row, slot] = live_write.committed
                self.live_write_reason[row, slot] = np.uint8(live_write.reason)
                self.live_write_family_committed[row, slot] = live_write.family_committed
                self.live_write_pre_value[row, slot] = live_write.pre_value
                self.live_write_post_value[row, slot] = live_write.post_value
                self.live_write_ledger_slot[row, slot] = np.int16(live_write.ledger_slot)
                self.live_write_rollback_due_tick[row, slot] = np.int64(
                    live_write.rollback_due_tick
                )
                self.live_write_counted_cost_units[row, slot] = np.uint32(
                    live_write.counted_cost_units
                )
            self.write_cursor[row] = np.uint32((slot + 1) % self.capacity)
            self.event_count[row] = np.uint32(np.count_nonzero(self.event_valid[row]))
            accounting.recorded_events += 1
            accounting.emitted_tokens += 1
            accounting.last_event_tick = int(batch.tick)

        physical_cost = build_association_physical_cost_batch(
            tick=int(batch.tick),
            rows=rows,
            selected_reference_count=selected_reference_count,
            cfg=self.cfg.association.fact_read_physical_cost,
        )
        accounting.association_extra_fact_references += int(
            np.sum(physical_cost.extra_reference_count, dtype=np.int64)
        )
        accounting.association_extra_fact_coordinates += int(
            np.sum(physical_cost.extra_coordinate_reads, dtype=np.int64)
        )
        accounting.association_counted_cost_units += int(
            np.sum(physical_cost.total_cost_units, dtype=np.int64)
        )
        return physical_cost

    def _slot_for_event(self, row: int, event_id: int) -> int | None:
        if not 0 <= int(row) < self.entity_capacity:
            raise ValueError("subject_vm trace row is outside capacity")
        matches = np.flatnonzero(
            self.event_valid[int(row)]
            & (self.event_id[int(row)] == np.uint64(int(event_id)))
        )
        if matches.size == 0:
            return None
        if matches.size != 1:
            raise ValueError("subject_vm trace event identity is duplicated within a row")
        return int(matches[0])

    def record_prediction_settlement(self, settlement: Any) -> int:
        """Attach settled prediction evidence to already-recorded trace events."""
        if not self.cfg.prediction.enabled:
            return 0
        assert self.prediction_evidence_valid is not None
        assert self.prediction_commitment_serial is not None
        assert self.prediction_commitment_action_id is not None
        assert self.prediction_values is not None
        assert self.prediction_error_values is not None
        rows = self._rows(np.asarray(settlement.rows, dtype=np.int32))
        selected = np.asarray(settlement.settled, dtype=bool)
        event_ids = np.asarray(settlement.event_ids, dtype=np.uint64)
        serials = np.asarray(settlement.commitment_serial, dtype=np.uint64)
        actions = np.asarray(settlement.commitment_action_ids, dtype=np.int16)
        predictions = np.asarray(settlement.prediction_values, dtype=np.float32)
        errors = np.asarray(settlement.error_values, dtype=np.float32)
        count = int(rows.size)
        if selected.shape != (count,) or event_ids.shape != (count,) or serials.shape != (count,) or actions.shape != (count,):
            raise ValueError("prediction evidence settlement vectors must align with rows")
        expected = (count, SUBJECT_VM_MODULATION_FACT_WIDTH)
        if predictions.shape != expected or errors.shape != expected:
            raise ValueError("prediction evidence settlement facts have invalid shape")
        recorded = 0
        for index, row in enumerate(rows.tolist()):
            if not bool(selected[index]):
                continue
            slot = self._slot_for_event(row, int(event_ids[index]))
            if slot is None:
                continue
            if int(actions[index]) >= 0 and int(self.action_id[row, slot]) != int(actions[index]):
                raise ValueError("prediction evidence Action differs from trace event Action")
            self.prediction_evidence_valid[row, slot] = True
            self.prediction_commitment_serial[row, slot] = serials[index]
            self.prediction_commitment_action_id[row, slot] = actions[index]
            self.prediction_values[row, slot] = predictions[index]
            self.prediction_error_values[row, slot] = errors[index]
            recorded += 1
        return recorded

    def read_prediction_evidence(
        self, *, rows: np.ndarray, event_ids: np.ndarray
    ) -> SubjectVMPredictionEvidenceBatch:
        normalized = self._rows(np.asarray(rows, dtype=np.int32))
        requested = np.asarray(event_ids, dtype=np.uint64)
        if requested.shape != normalized.shape:
            raise ValueError("prediction evidence event ids must align with rows")
        count = int(normalized.size)
        available = np.zeros(count, dtype=bool)
        ticks = np.full(count, -1, dtype=np.int64)
        serials = np.zeros(count, dtype=np.uint64)
        actions = np.full(count, -1, dtype=np.int16)
        predictions = np.zeros((count, SUBJECT_VM_MODULATION_FACT_WIDTH), dtype=np.float32)
        realized = np.zeros_like(predictions)
        errors = np.zeros_like(predictions)
        success = np.zeros(count, dtype=bool)
        failure = np.zeros(count, dtype=np.uint8)
        for index, row in enumerate(normalized.tolist()):
            event_id = int(requested[index])
            if event_id <= 0:
                continue
            slot = self._slot_for_event(row, event_id)
            if slot is None:
                continue
            ticks[index] = self.event_tick[row, slot]
            success[index] = self.success[row, slot]
            failure[index] = self.failure_reason[row, slot]
            realized[index] = objective_fact_vector(
                objective_delta=np.asarray(self.objective_delta[row, slot], dtype=np.float32),
                resource_delta=np.asarray(self.resolution_resource_delta[row, slot], dtype=np.float32),
                internal_resource_delta=np.asarray(self.resolution_internal_resource_delta[row, slot], dtype=np.float32),
                energy_cost=float(self.resolution_energy_cost[row, slot]),
            ).astype(np.float32)
            if not self.cfg.prediction.enabled:
                continue
            assert self.prediction_evidence_valid is not None
            assert self.prediction_commitment_serial is not None
            assert self.prediction_commitment_action_id is not None
            assert self.prediction_values is not None
            assert self.prediction_error_values is not None
            if not bool(self.prediction_evidence_valid[row, slot]):
                continue
            available[index] = True
            serials[index] = self.prediction_commitment_serial[row, slot]
            actions[index] = self.prediction_commitment_action_id[row, slot]
            predictions[index] = self.prediction_values[row, slot]
            errors[index] = self.prediction_error_values[row, slot]
        return SubjectVMPredictionEvidenceBatch(
            rows=normalized.copy(),
            requested_event_ids=requested.copy(),
            available=available,
            event_ticks=ticks,
            commitment_serial=serials,
            commitment_action_ids=actions,
            prediction_values=predictions,
            realized_values=realized,
            error_values=errors,
            success=success,
            failure_reason=failure,
        )

    def latest_slot(self, row: int) -> int | None:
        if not 0 <= int(row) < self.entity_capacity:
            raise ValueError("subject_vm trace row is outside capacity")
        valid = np.flatnonzero(self.event_valid[int(row)])
        if valid.size == 0:
            return None
        ticks = self.event_tick[int(row), valid]
        return int(valid[int(np.argmax(ticks))])

    def snapshot_state(self) -> dict[str, Any]:
        return {
            "schema": TRACE_STORAGE_SCHEMA,
            "entity_capacity": self.entity_capacity,
            "capacity_per_subject": self.capacity,
            "retention_ticks": self.retention_ticks,
            "token_width": self.token_width,
            "objective_delta_names": list(OBJECTIVE_EVENT_DELTA_NAMES),
            "runtime_policies": {
                "association_tie_break": self.association_tie_break,
                "association_candidate_limit": self.association_candidate_limit,
                "association_coordinate_alignment_mode": (
                    self.association_coordinate_alignment_mode
                ),
                "association_coordinate_alignment_port": (
                    self.association_coordinate_alignment_port
                ),
                "association_coordinate_alignment_origin_tick": (
                    self.association_coordinate_alignment_origin_tick
                ),
            },
            "arrays": {
                name: getattr(self, name).copy() for name in self.snapshot_array_names()
            },
        }

    @classmethod
    def from_snapshot(
        cls, cfg: SubjectVMConfig, entity_capacity: int, payload: dict[str, Any]
    ) -> "SubjectVMTraceStorage":
        schema = payload.get("schema")
        if schema not in {
            TRACE_STORAGE_SCHEMA,
            TRACE_STORAGE_SCHEMA_V10,
            TRACE_STORAGE_SCHEMA_V9,
            TRACE_STORAGE_SCHEMA_V8,
            TRACE_STORAGE_SCHEMA_V7,
            TRACE_STORAGE_SCHEMA_V6,
            TRACE_STORAGE_SCHEMA_V5,
            TRACE_STORAGE_SCHEMA_V4,
            TRACE_STORAGE_SCHEMA_V3,
            TRACE_STORAGE_SCHEMA_V2,
            TRACE_STORAGE_SCHEMA_V1,
        }:
            raise ValueError("unsupported subject_vm trace snapshot schema")
        result = cls(cfg, entity_capacity)
        expected = (
            result.entity_capacity,
            result.capacity,
            result.retention_ticks,
            result.token_width,
        )
        actual = (
            int(payload.get("entity_capacity", -1)),
            int(payload.get("capacity_per_subject", -1)),
            int(payload.get("retention_ticks", -1)),
            int(payload.get("token_width", -1)),
        )
        if actual != expected:
            raise ValueError("subject_vm trace checkpoint capacity mismatch")
        if tuple(payload.get("objective_delta_names", ())) != OBJECTIVE_EVENT_DELTA_NAMES:
            raise ValueError("subject_vm trace objective delta schema mismatch")
        policies = payload.get("runtime_policies", {})
        if policies is None:
            policies = {}
        if not isinstance(policies, dict):
            raise ValueError("subject_vm trace runtime policies must be an object")
        result.association_tie_break = str(
            policies.get("association_tie_break", "latest")
        )
        if result.association_tie_break not in {"latest", "oldest"}:
            raise ValueError("subject_vm trace checkpoint tie-break policy is invalid")
        result.association_candidate_limit = int(
            policies.get("association_candidate_limit", 1)
        )
        if result.association_candidate_limit not in {1, 2}:
            raise ValueError("subject_vm trace checkpoint candidate limit is invalid")
        result.association_coordinate_alignment_mode = str(
            policies.get(
                "association_coordinate_alignment_mode", ASSOCIATION_ALIGNMENT_NATIVE
            )
        )
        if result.association_coordinate_alignment_mode not in ASSOCIATION_ALIGNMENT_MODES:
            raise ValueError("subject_vm trace checkpoint alignment mode is invalid")
        result.association_coordinate_alignment_port = int(
            policies.get("association_coordinate_alignment_port", -1)
        )
        result.association_coordinate_alignment_origin_tick = int(
            policies.get("association_coordinate_alignment_origin_tick", 0)
        )
        if (
            result.association_coordinate_alignment_mode != ASSOCIATION_ALIGNMENT_NATIVE
            and not 0 <= result.association_coordinate_alignment_port < result.token_width
        ):
            raise ValueError("subject_vm trace checkpoint alignment port is invalid")

        arrays = payload.get("arrays")
        if not isinstance(arrays, dict):
            raise ValueError("subject_vm trace checkpoint arrays are missing")
        if schema == TRACE_STORAGE_SCHEMA_V1:
            names = result.base_snapshot_array_names()
        elif schema == TRACE_STORAGE_SCHEMA_V2:
            names = result.base_snapshot_array_names()
            if result.cfg.association_enabled:
                names += result.legacy_association_snapshot_array_names()
        elif schema == TRACE_STORAGE_SCHEMA_V3:
            names = result.base_snapshot_array_names()
            if result.cfg.association_enabled:
                names += result.legacy_association_snapshot_array_names()
            if result.cfg.modulation_enabled:
                names += result.modulation_snapshot_array_names()
        elif schema == TRACE_STORAGE_SCHEMA_V4:
            names = result.base_snapshot_array_names()
            if result.cfg.association_enabled:
                names += result.legacy_association_snapshot_array_names()
            if result.cfg.modulation_enabled:
                names += result.modulation_snapshot_array_names()
            if result.cfg.target_binding_enabled:
                names += result.legacy_binding_snapshot_array_names()
        elif schema == TRACE_STORAGE_SCHEMA_V5:
            names = result.base_snapshot_array_names()
            if result.cfg.association_enabled:
                names += result.legacy_association_snapshot_array_names()
            if result.cfg.modulation_enabled:
                names += result.modulation_snapshot_array_names()
            if result.cfg.target_binding_enabled:
                names += result.legacy_binding_snapshot_array_names()
            if result.cfg.update_safety_enabled:
                names += result.update_snapshot_array_names()
        elif schema == TRACE_STORAGE_SCHEMA_V6:
            names = result.base_snapshot_array_names()
            if result.cfg.association_enabled:
                names += result.legacy_association_snapshot_array_names()
            if result.cfg.modulation_enabled:
                names += result.modulation_snapshot_array_names()
            if result.cfg.target_binding_enabled:
                names += result.legacy_binding_snapshot_array_names()
            if result.cfg.update_safety_enabled:
                names += result.update_snapshot_array_names()
            if result.cfg.transaction_enabled:
                names += result.transaction_snapshot_array_names()
        elif schema == TRACE_STORAGE_SCHEMA_V7:
            names = result.snapshot_array_names()
            names = tuple(
                name
                for name in names
                if name
                not in {
                    "binding_eligibility_age",
                    "association_reason",
                    "association_selected_count",
                    "secondary_associated_event_id",
                    "secondary_associated_event_tick",
                    "secondary_association_delay_ticks",
                    "secondary_association_similarity",
                }
            )
        elif schema == TRACE_STORAGE_SCHEMA_V8:
            names = result.snapshot_array_names()
            names = tuple(
                name
                for name in names
                if name
                not in {
                    "association_selected_count",
                    "secondary_associated_event_id",
                    "secondary_associated_event_tick",
                    "secondary_association_delay_ticks",
                    "secondary_association_similarity",
                }
            )
        elif schema in {TRACE_STORAGE_SCHEMA_V9, TRACE_STORAGE_SCHEMA_V10}:
            names = tuple(
                name for name in result.snapshot_array_names()
                if name not in set(result.prediction_evidence_snapshot_array_names())
            )
        else:
            names = result.snapshot_array_names()
        for name in names:
            if name not in arrays:
                raise ValueError(f"subject_vm trace checkpoint is missing array {name}")
            expected_array = getattr(result, name)
            restored = np.asarray(arrays[name], dtype=expected_array.dtype)
            if restored.shape != expected_array.shape:
                raise ValueError(f"subject_vm trace checkpoint shape mismatch for {name}")
            setattr(result, name, restored.copy())
        if (
            schema not in {TRACE_STORAGE_SCHEMA, TRACE_STORAGE_SCHEMA_V10, TRACE_STORAGE_SCHEMA_V9}
            and result.cfg.association_enabled
            and result.association_assigned is not None
            and result.association_selected_count is not None
        ):
            # Legacy schemas recorded one primary association only. Preserve that
            # historical fact while leaving all new secondary-candidate fields empty.
            result.association_selected_count[result.association_assigned] = np.uint8(1)
        return result

    def clone(self) -> "SubjectVMTraceStorage":
        cloned = type(self).from_snapshot(
            self.cfg, self.entity_capacity, self.snapshot_state()
        )
        cloned.association_tie_break = self.association_tie_break
        cloned.association_candidate_limit = self.association_candidate_limit
        cloned.association_coordinate_alignment_mode = (
            self.association_coordinate_alignment_mode
        )
        cloned.association_coordinate_alignment_port = (
            self.association_coordinate_alignment_port
        )
        cloned.association_coordinate_alignment_origin_tick = (
            self.association_coordinate_alignment_origin_tick
        )
        return cloned

    def diagnostics(self) -> dict[str, Any]:
        return {
            "schema": TRACE_STORAGE_SCHEMA,
            "capacity_per_subject": self.capacity,
            "retention_ticks": self.retention_ticks,
            "token_width": self.token_width,
            "allocated_nbytes": self.allocated_nbytes(),
            "stored_events": int(np.count_nonzero(self.event_valid)),
            "association_enabled": self.cfg.association_enabled,
            "association_tie_break": self.association_tie_break,
            "association_candidate_limit": self.association_candidate_limit,
            "association_coordinate_alignment_mode": (
                self.association_coordinate_alignment_mode
            ),
            "association_coordinate_alignment_port": (
                self.association_coordinate_alignment_port
            ),
            "association_coordinate_alignment_origin_tick": (
                self.association_coordinate_alignment_origin_tick
            ),
            "assigned_associations": (
                0
                if self.association_assigned is None
                else int(np.count_nonzero(self.association_assigned))
            ),
            "modulation_enabled": self.cfg.modulation_enabled,
            "proposed_modulations": (
                0
                if self.modulation_proposed is None
                else int(np.count_nonzero(self.modulation_proposed))
            ),
            "modulation_target_names": list(SUBJECT_VM_MODULATION_TARGET_NAMES),
            "target_binding_enabled": self.cfg.target_binding_enabled,
            "bound_target_events": (
                0
                if self.binding_bound_any is None
                else int(np.count_nonzero(self.binding_bound_any))
            ),
            "bound_targets": (
                0
                if self.binding_family_bound is None
                else int(np.count_nonzero(self.binding_family_bound))
            ),
            "update_safety_enabled": self.cfg.update_safety_enabled,
            "proposed_update_events": (
                0
                if self.update_proposed_any is None
                else int(np.count_nonzero(self.update_proposed_any))
            ),
            "proposed_update_targets": (
                0
                if self.update_family_proposed is None
                else int(np.count_nonzero(self.update_family_proposed))
            ),
            "shadow_transaction_enabled": self.cfg.transaction_enabled,
            "prepared_shadow_transactions": (
                0
                if self.transaction_prepared is None
                else int(np.count_nonzero(self.transaction_prepared))
            ),
            "rollback_verified_shadow_transactions": (
                0
                if self.transaction_rollback_verified is None
                else int(np.count_nonzero(self.transaction_rollback_verified))
            ),
            "counted_plasticity_cost_units": (
                0
                if self.transaction_counted_cost_units is None
                else int(np.sum(self.transaction_counted_cost_units, dtype=np.uint64))
            ),
            "live_write_configured": self.cfg.live_write_configured,
            "live_write_enabled": self.cfg.live_write_enabled,
            "committed_live_write_events": (
                0 if self.live_write_committed is None
                else int(np.count_nonzero(self.live_write_committed))
            ),
            "counted_live_write_cost_units": (
                0 if self.live_write_counted_cost_units is None
                else int(np.sum(self.live_write_counted_cost_units, dtype=np.uint64))
            ),
            "parameter_writes": (
                0 if self.live_write_family_committed is None
                else int(np.count_nonzero(self.live_write_family_committed))
            ),
        }


__all__ = [
    "ACTION_PORT_WIDTH",
    "OBJECTIVE_EVENT_DELTA_NAMES",
    "OBJECTIVE_EVENT_DELTA_WIDTH",
    "RESOURCE_DELTA_WIDTH",
    "TRACE_STORAGE_SCHEMA",
    "TRACE_STORAGE_SCHEMA_V10",
    "TRACE_STORAGE_SCHEMA_V9",
    "ASSOCIATION_ALIGNMENT_NATIVE",
    "ASSOCIATION_ALIGNMENT_IDENTITY",
    "ASSOCIATION_ALIGNMENT_CYCLIC_DONOR",
    "ASSOCIATION_ALIGNMENT_MODES",
    "TRACE_STORAGE_SCHEMA_V1",
    "TRACE_STORAGE_SCHEMA_V2",
    "TRACE_STORAGE_SCHEMA_V3",
    "TRACE_STORAGE_SCHEMA_V4",
    "TRACE_STORAGE_SCHEMA_V5",
    "TRACE_STORAGE_SCHEMA_V6",
    "TRACE_STORAGE_SCHEMA_V7",
    "TRACE_STORAGE_SCHEMA_V8",
    "SubjectVMObjectiveEventBatch",
    "SubjectVMPredictionEvidenceBatch",
    "SubjectVMThoughtTokenBatch",
    "SubjectVMTraceAccounting",
    "SubjectVMTraceStorage",
]
