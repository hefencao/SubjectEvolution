"""Branch-neutral live ThoughtEvent recall request contract."""
from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np

from .config import (
    SUBJECT_VM_RECALL_EXCLUSION_HISTORY_MAX_CAPACITY,
    SUBJECT_VM_RECALL_REQUEST_EMISSION_GRAPH_TOKEN_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_ADDRESSED_OPERATION_SCHEMA,
    SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
)

if TYPE_CHECKING:
    from .config import SubjectVMRecallRequestEmissionConfig
    from .trace import SubjectVMThoughtTokenBatch

SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA = (
    "partial-latent-token-cosine-query-v1"
)
SUBJECT_VM_COGNITION_OPERATION_SCHEMA = "ordered-shared-recall-cognition-operation-v1"
SUBJECT_VM_COGNITION_OPERATION_MAX_ORDINAL = 15


@dataclass(frozen=True)
class SubjectVMThoughtEventRecallRequest:
    """One value-neutral request to the shared ThoughtEvent memory owner.

    ``request_source`` is provenance only. It must never alter selection
    semantics. ``query_coordinate_mask`` identifies which latent coordinates
    participate in address similarity; it does not name those coordinates or
    assign them goal/value semantics.
    """

    query_schema: str
    request_source: str
    requested: np.ndarray
    query_tokens: np.ndarray
    query_coordinate_mask: np.ndarray
    excluded_event_ids: np.ndarray | None = None
    # Optional bounded history used only by the opt-in evidence-lifecycle
    # carry.  A zero is padding; non-zero IDs are ordered oldest-to-newest.
    # Keeping the legacy one-dimensional field preserves the old request ABI.
    excluded_event_id_history: np.ndarray | None = None
    # Optional structural addresses.  None/zero preserves the legacy request
    # ABI; when present they are consumed only as strict provenance filters.
    # Exact event identity is paired with its committed tick so slot reuse or
    # ID/tick drift cannot silently broaden back into a similarity query.
    address_event_ids: np.ndarray | None = None
    address_event_ticks: np.ndarray | None = None
    address_entity_ids: np.ndarray | None = None
    address_entity_subject_ids: np.ndarray | None = None
    address_relation_event_ids: np.ndarray | None = None
    address_invalid: np.ndarray | None = None

    def normalized(
        self,
        *,
        row_count: int,
        token_width: int,
    ) -> "SubjectVMThoughtEventRecallRequest":
        if self.query_schema != SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA:
            raise ValueError("unsupported subject_vm ThoughtEvent recall request query schema")
        source = str(self.request_source).strip()
        if not source:
            raise ValueError("subject_vm ThoughtEvent recall request_source must be non-empty")
        requested = np.asarray(self.requested, dtype=bool)
        tokens = np.asarray(self.query_tokens, dtype=np.float32)
        mask = np.asarray(self.query_coordinate_mask, dtype=bool)
        if requested.shape != (int(row_count),):
            raise ValueError("subject_vm ThoughtEvent recall requested mask shape mismatch")
        expected = (int(row_count), int(token_width))
        if tokens.shape != expected:
            raise ValueError("subject_vm ThoughtEvent recall query token shape mismatch")
        if mask.shape != expected:
            raise ValueError("subject_vm ThoughtEvent recall query coordinate mask shape mismatch")
        if np.any(~np.isfinite(tokens)):
            raise ValueError("subject_vm ThoughtEvent recall query tokens must be finite")
        excluded = (
            np.zeros(int(row_count), dtype=np.uint64)
            if self.excluded_event_ids is None
            else np.asarray(self.excluded_event_ids, dtype=np.uint64)
        )
        if excluded.shape != (int(row_count),):
            raise ValueError("subject_vm ThoughtEvent recall excluded event ids shape mismatch")
        if self.excluded_event_id_history is None:
            history = np.zeros((int(row_count), 0), dtype=np.uint64)
        else:
            history = np.asarray(self.excluded_event_id_history, dtype=np.uint64)
            if history.ndim != 2 or history.shape[0] != int(row_count):
                raise ValueError(
                    "subject_vm ThoughtEvent recall excluded event history shape mismatch"
                )
            if history.shape[1] > SUBJECT_VM_RECALL_EXCLUSION_HISTORY_MAX_CAPACITY:
                raise ValueError(
                    "subject_vm ThoughtEvent recall excluded event history exceeds bounded capacity"
                )
            for row_history in history.tolist():
                seen_zero = False
                seen: set[int] = set()
                for raw_id in row_history:
                    event_id = int(raw_id)
                    if event_id == 0:
                        seen_zero = True
                        continue
                    if seen_zero:
                        raise ValueError(
                            "subject_vm ThoughtEvent recall excluded event history has nonzero padding"
                        )
                    if event_id in seen:
                        raise ValueError(
                            "subject_vm ThoughtEvent recall excluded event history contains duplicates"
                        )
                    seen.add(event_id)
        for index, event_id in enumerate(excluded.tolist()):
            if int(event_id) and int(event_id) in {
                int(value)
                for value in history[index].tolist()
                if int(value) != 0
            }:
                raise ValueError(
                    "subject_vm ThoughtEvent recall legacy and history exclusions overlap"
                )
        address_event_ids = (
            np.zeros(int(row_count), dtype=np.uint64)
            if self.address_event_ids is None
            else np.asarray(self.address_event_ids, dtype=np.uint64)
        )
        address_event_ticks = (
            np.full(int(row_count), -1, dtype=np.int64)
            if self.address_event_ticks is None
            else np.asarray(self.address_event_ticks, dtype=np.int64)
        )
        address_entity_ids = (
            np.zeros(int(row_count), dtype=np.uint64)
            if self.address_entity_ids is None
            else np.asarray(self.address_entity_ids, dtype=np.uint64)
        )
        address_entity_subject_ids = (
            np.zeros(int(row_count), dtype=np.uint64)
            if self.address_entity_subject_ids is None
            else np.asarray(self.address_entity_subject_ids, dtype=np.uint64)
        )
        address_relation_event_ids = (
            np.zeros(int(row_count), dtype=np.uint64)
            if self.address_relation_event_ids is None
            else np.asarray(self.address_relation_event_ids, dtype=np.uint64)
        )
        address_invalid = (
            np.zeros(int(row_count), dtype=bool)
            if self.address_invalid is None
            else np.asarray(self.address_invalid, dtype=bool)
        )
        address_vectors = (
            address_event_ids,
            address_event_ticks,
            address_entity_ids,
            address_entity_subject_ids,
            address_relation_event_ids,
            address_invalid,
        )
        if any(value.shape != (int(row_count),) for value in address_vectors):
            raise ValueError("subject_vm ThoughtEvent recall address shape mismatch")
        event_address_present = address_event_ids != 0
        if np.any(event_address_present != (address_event_ticks >= 0)) or np.any(
            (~event_address_present) & (address_event_ticks != -1)
        ):
            raise ValueError("subject_vm ThoughtEvent recall event address is incomplete")
        if np.any((address_entity_ids != 0) != (address_entity_subject_ids != 0)):
            raise ValueError("subject_vm ThoughtEvent recall entity address is incomplete")
        return SubjectVMThoughtEventRecallRequest(
            query_schema=self.query_schema,
            request_source=source,
            requested=requested.copy(),
            query_tokens=tokens.copy(),
            query_coordinate_mask=mask.copy(),
            excluded_event_ids=excluded.copy(),
            excluded_event_id_history=history.copy(),
            address_event_ids=address_event_ids.copy(),
            address_event_ticks=address_event_ticks.copy(),
            address_entity_ids=address_entity_ids.copy(),
            address_entity_subject_ids=address_entity_subject_ids.copy(),
            address_relation_event_ids=address_relation_event_ids.copy(),
            address_invalid=address_invalid.copy(),
        )

    def subset(self, positions: np.ndarray) -> "SubjectVMThoughtEventRecallRequest":
        """Return a row-aligned subset without changing query semantics."""
        pos = np.asarray(positions, dtype=np.int32)
        if pos.ndim != 1:
            raise ValueError("subject_vm ThoughtEvent recall subset positions must be one-dimensional")
        count = int(np.asarray(self.requested).size)
        if np.any(pos < 0) or np.any(pos >= count) or np.unique(pos).size != pos.size:
            raise ValueError("subject_vm ThoughtEvent recall subset positions are invalid")
        normalized = self.normalized(
            row_count=count, token_width=int(np.asarray(self.query_tokens).shape[1])
        )
        return SubjectVMThoughtEventRecallRequest(
            query_schema=normalized.query_schema,
            request_source=normalized.request_source,
            requested=normalized.requested[pos].copy(),
            query_tokens=normalized.query_tokens[pos].copy(),
            query_coordinate_mask=normalized.query_coordinate_mask[pos].copy(),
            excluded_event_ids=normalized.excluded_event_ids[pos].copy(),
            excluded_event_id_history=normalized.excluded_event_id_history[pos].copy(),
            address_event_ids=normalized.address_event_ids[pos].copy(),
            address_event_ticks=normalized.address_event_ticks[pos].copy(),
            address_entity_ids=normalized.address_entity_ids[pos].copy(),
            address_entity_subject_ids=normalized.address_entity_subject_ids[pos].copy(),
            address_relation_event_ids=normalized.address_relation_event_ids[pos].copy(),
            address_invalid=normalized.address_invalid[pos].copy(),
        )


@dataclass(frozen=True)
class SubjectVMCognitionOperationBatch:
    """One graph-emitted, row-aligned cognition operation per activation.

    ``cognition_ordinals`` preserve causal emission order. They are not scores,
    priorities, completion flags, or semantic Goal labels. The first bounded
    consumer is Shared Recall; ``as_recall_request`` performs that owner-local
    adaptation without changing scheduler continuation.
    """

    schema: str
    operation_source: str
    tick: int
    rows: np.ndarray
    cognition_ordinals: np.ndarray
    emitted: np.ndarray
    operation_tokens: np.ndarray
    query_coordinate_mask: np.ndarray
    # Stable identities remain structural sidecars.  They are resolved only
    # after graph execution from bounded working-set slots and never enter the
    # floating operation token or Shared Recall query.
    entity_reference_slots: np.ndarray | None = None
    entity_reference_entity_ids: np.ndarray | None = None
    entity_reference_subject_ids: np.ndarray | None = None
    relation_reference_slots: np.ndarray | None = None
    relation_reference_event_ids: np.ndarray | None = None
    relation_source_entity_ids: np.ndarray | None = None
    relation_target_entity_ids: np.ndarray | None = None
    relation_source_subject_ids: np.ndarray | None = None
    relation_target_subject_ids: np.ndarray | None = None
    # An optional ObjectiveItem structural address.  The graph can emit one
    # configured item-reference port; the bounded owner resolves it to an
    # owner-issued identity and target sidecar after graph execution.
    objective_item_reference_slots: np.ndarray | None = None
    objective_item_reference_ids: np.ndarray | None = None
    objective_item_target_entity_ids: np.ndarray | None = None
    objective_item_target_subject_ids: np.ndarray | None = None
    objective_item_source_event_ids: np.ndarray | None = None
    objective_item_source_event_ticks: np.ndarray | None = None
    # Emitted item-reference ports that were ambiguous or did not resolve to
    # a live retained item.  This is an audit/fail-closed bit only; it never
    # becomes a neural value or a candidate preference.
    objective_item_reference_invalid: np.ndarray | None = None
    # Emitted entity/relation references that are ambiguous, stale, or
    # unresolved.  These bits are audit-only and force an addressed consumer
    # to fail closed rather than silently broadening the query.
    entity_reference_invalid: np.ndarray | None = None
    relation_reference_invalid: np.ndarray | None = None

    def normalized(
        self,
        *,
        row_count: int,
        token_width: int,
    ) -> "SubjectVMCognitionOperationBatch":
        if self.schema != SUBJECT_VM_COGNITION_OPERATION_SCHEMA:
            raise ValueError("unsupported subject_vm cognition operation schema")
        source = str(self.operation_source).strip()
        if not source:
            raise ValueError("subject_vm cognition operation source must be non-empty")
        rows = np.asarray(self.rows, dtype=np.int32)
        raw_ordinals = np.asarray(self.cognition_ordinals)
        if not np.issubdtype(raw_ordinals.dtype, np.integer):
            raise ValueError("subject_vm cognition operation ordinals must be integers")
        checked_ordinals = raw_ordinals.astype(np.int64, copy=False)
        emitted = np.asarray(self.emitted, dtype=bool)
        tokens = np.asarray(self.operation_tokens, dtype=np.float32)
        mask = np.asarray(self.query_coordinate_mask, dtype=bool)
        expected_rows = (int(row_count),)
        expected_tokens = (int(row_count), int(token_width))
        if rows.shape != expected_rows or np.unique(rows).size != rows.size:
            raise ValueError("subject_vm cognition operation rows are invalid")
        if checked_ordinals.shape != expected_rows:
            raise ValueError("subject_vm cognition operation ordinal shape mismatch")
        if np.any(checked_ordinals < 1) or np.any(
            checked_ordinals > SUBJECT_VM_COGNITION_OPERATION_MAX_ORDINAL
        ):
            raise ValueError("subject_vm cognition operation ordinal is outside bounded range")
        ordinals = checked_ordinals.astype(np.uint8, copy=True)
        if emitted.shape != expected_rows:
            raise ValueError("subject_vm cognition operation emitted mask shape mismatch")
        if tokens.shape != expected_tokens or mask.shape != expected_tokens:
            raise ValueError("subject_vm cognition operation token shape mismatch")
        if np.any(~np.isfinite(tokens)):
            raise ValueError("subject_vm cognition operation tokens must be finite")
        if int(row_count) and not np.any(mask):
            raise ValueError("subject_vm cognition operation requires query coordinates")
        entity_slots = (
            np.full(int(row_count), -1, dtype=np.int16)
            if self.entity_reference_slots is None
            else np.asarray(self.entity_reference_slots, dtype=np.int16)
        )
        entity_ids = (
            np.zeros(int(row_count), dtype=np.uint64)
            if self.entity_reference_entity_ids is None
            else np.asarray(self.entity_reference_entity_ids, dtype=np.uint64)
        )
        entity_subject_ids = (
            np.zeros(int(row_count), dtype=np.uint64)
            if self.entity_reference_subject_ids is None
            else np.asarray(self.entity_reference_subject_ids, dtype=np.uint64)
        )
        relation_slots = (
            np.full(int(row_count), -1, dtype=np.int16)
            if self.relation_reference_slots is None
            else np.asarray(self.relation_reference_slots, dtype=np.int16)
        )
        relation_event_ids = (
            np.zeros(int(row_count), dtype=np.uint64)
            if self.relation_reference_event_ids is None
            else np.asarray(self.relation_reference_event_ids, dtype=np.uint64)
        )
        relation_source_ids = (
            np.zeros(int(row_count), dtype=np.uint64)
            if self.relation_source_entity_ids is None
            else np.asarray(self.relation_source_entity_ids, dtype=np.uint64)
        )
        relation_target_ids = (
            np.zeros(int(row_count), dtype=np.uint64)
            if self.relation_target_entity_ids is None
            else np.asarray(self.relation_target_entity_ids, dtype=np.uint64)
        )
        relation_source_subject_ids = (
            np.zeros(int(row_count), dtype=np.uint64)
            if self.relation_source_subject_ids is None
            else np.asarray(self.relation_source_subject_ids, dtype=np.uint64)
        )
        relation_target_subject_ids = (
            np.zeros(int(row_count), dtype=np.uint64)
            if self.relation_target_subject_ids is None
            else np.asarray(self.relation_target_subject_ids, dtype=np.uint64)
        )
        objective_item_slots = (
            np.full(int(row_count), -1, dtype=np.int16)
            if self.objective_item_reference_slots is None
            else np.asarray(self.objective_item_reference_slots, dtype=np.int16)
        )
        objective_item_ids = (
            np.zeros(int(row_count), dtype=np.uint64)
            if self.objective_item_reference_ids is None
            else np.asarray(self.objective_item_reference_ids, dtype=np.uint64)
        )
        objective_item_target_ids = (
            np.zeros(int(row_count), dtype=np.uint64)
            if self.objective_item_target_entity_ids is None
            else np.asarray(self.objective_item_target_entity_ids, dtype=np.uint64)
        )
        objective_item_target_subjects = (
            np.zeros(int(row_count), dtype=np.uint64)
            if self.objective_item_target_subject_ids is None
            else np.asarray(self.objective_item_target_subject_ids, dtype=np.uint64)
        )
        objective_item_source_event_ids = (
            np.zeros(int(row_count), dtype=np.uint64)
            if self.objective_item_source_event_ids is None
            else np.asarray(self.objective_item_source_event_ids, dtype=np.uint64)
        )
        objective_item_source_event_ticks = (
            np.full(int(row_count), -1, dtype=np.int64)
            if self.objective_item_source_event_ticks is None
            else np.asarray(self.objective_item_source_event_ticks, dtype=np.int64)
        )
        objective_item_invalid = (
            np.zeros(int(row_count), dtype=bool)
            if self.objective_item_reference_invalid is None
            else np.asarray(self.objective_item_reference_invalid, dtype=bool)
        )
        entity_invalid = (
            np.zeros(int(row_count), dtype=bool)
            if self.entity_reference_invalid is None
            else np.asarray(self.entity_reference_invalid, dtype=bool)
        )
        relation_invalid = (
            np.zeros(int(row_count), dtype=bool)
            if self.relation_reference_invalid is None
            else np.asarray(self.relation_reference_invalid, dtype=bool)
        )
        structural_vectors = (
            entity_slots,
            entity_ids,
            entity_subject_ids,
            relation_slots,
            relation_event_ids,
            relation_source_ids,
            relation_target_ids,
            relation_source_subject_ids,
            relation_target_subject_ids,
            objective_item_slots,
            objective_item_ids,
            objective_item_target_ids,
            objective_item_target_subjects,
            objective_item_source_event_ids,
            objective_item_source_event_ticks,
            objective_item_invalid,
            entity_invalid,
            relation_invalid,
        )
        if any(value.shape != expected_rows for value in structural_vectors):
            raise ValueError(
                "subject_vm cognition operation structural reference shape mismatch"
            )
        entity_selected = entity_slots >= 0
        if np.any(entity_slots < -1):
            raise ValueError("subject_vm cognition operation entity slot is invalid")
        if np.any((entity_ids != 0) != entity_selected) or np.any(
            (entity_subject_ids != 0) != entity_selected
        ):
            raise ValueError(
                "subject_vm cognition operation entity reference is incomplete"
            )
        if np.any(entity_invalid & ~emitted) or np.any(entity_invalid & entity_selected):
            raise ValueError("invalid cognition operation entity reference is not fail-closed")
        relation_selected = relation_slots >= 0
        if np.any(relation_slots < -1):
            raise ValueError("subject_vm cognition operation relation slot is invalid")
        if np.any((relation_event_ids != 0) != relation_selected) or np.any(
            (relation_source_ids != 0) != relation_selected
        ) or np.any((relation_target_ids != 0) != relation_selected) or np.any(
            (relation_source_subject_ids != 0) != relation_selected
        ) or np.any((relation_target_subject_ids != 0) != relation_selected):
            raise ValueError(
                "subject_vm cognition operation relation reference is incomplete"
            )
        if np.any(
            relation_selected & (relation_source_ids == relation_target_ids)
        ):
            raise ValueError(
                "subject_vm cognition operation relation endpoints must differ"
            )
        if np.any(relation_invalid & ~emitted) or np.any(relation_invalid & relation_selected):
            raise ValueError("invalid cognition operation relation reference is not fail-closed")
        objective_item_selected = objective_item_slots >= 0
        if np.any(objective_item_slots < -1):
            raise ValueError("subject_vm cognition operation ObjectiveItem slot is invalid")
        if np.any((objective_item_ids != 0) != objective_item_selected):
            raise ValueError(
                "subject_vm cognition operation ObjectiveItem reference is incomplete"
            )
        if np.any((objective_item_target_ids != 0) != (objective_item_target_subjects != 0)):
            raise ValueError(
                "subject_vm cognition operation ObjectiveItem target is incomplete"
            )
        if np.any(~objective_item_selected & (objective_item_target_ids != 0)):
            raise ValueError(
                "unbound cognition operation ObjectiveItem cannot carry a target sidecar"
            )
        source_event_present = objective_item_source_event_ids != 0
        if np.any(source_event_present != (objective_item_source_event_ticks >= 0)) or np.any(
            (~source_event_present) & (objective_item_source_event_ticks != -1)
        ):
            raise ValueError(
                "subject_vm cognition operation ObjectiveItem source event address is incomplete"
            )
        if np.any(source_event_present & ~objective_item_selected):
            raise ValueError(
                "unbound cognition operation ObjectiveItem cannot carry a source event address"
            )
        if np.any(objective_item_invalid & ~emitted):
            raise ValueError(
                "silent cognition operation cannot carry an invalid ObjectiveItem reference"
            )
        if np.any(~emitted & (entity_selected | relation_selected | objective_item_selected)):
            raise ValueError(
                "silent cognition operation cannot carry structural references"
            )
        return SubjectVMCognitionOperationBatch(
            schema=self.schema,
            operation_source=source,
            tick=int(self.tick),
            rows=rows.copy(),
            cognition_ordinals=ordinals.copy(),
            emitted=emitted.copy(),
            operation_tokens=tokens.copy(),
            query_coordinate_mask=mask.copy(),
            entity_reference_slots=entity_slots.copy(),
            entity_reference_entity_ids=entity_ids.copy(),
            entity_reference_subject_ids=entity_subject_ids.copy(),
            relation_reference_slots=relation_slots.copy(),
            relation_reference_event_ids=relation_event_ids.copy(),
            relation_source_entity_ids=relation_source_ids.copy(),
            relation_target_entity_ids=relation_target_ids.copy(),
            relation_source_subject_ids=relation_source_subject_ids.copy(),
            relation_target_subject_ids=relation_target_subject_ids.copy(),
            objective_item_reference_slots=objective_item_slots.copy(),
            objective_item_reference_ids=objective_item_ids.copy(),
            objective_item_target_entity_ids=objective_item_target_ids.copy(),
            objective_item_target_subject_ids=objective_item_target_subjects.copy(),
            objective_item_source_event_ids=objective_item_source_event_ids.copy(),
            objective_item_source_event_ticks=objective_item_source_event_ticks.copy(),
            objective_item_reference_invalid=objective_item_invalid.copy(),
            entity_reference_invalid=entity_invalid.copy(),
            relation_reference_invalid=relation_invalid.copy(),
        )

    def as_recall_request(
        self, *, include_structural_references: bool = False
    ) -> SubjectVMThoughtEventRecallRequest:
        """Adapt emitted rows to Shared Recall.

        Entity/relation provenance remains opt-in so legacy graph-token requests
        retain their prior filtering semantics. An exact ObjectiveItem source
        event is different: when the graph selected one retained item, its
        already-owned source event identity is the requested memory address and
        must never be silently dropped back to a latent-similarity query.
        """
        normalized = self.normalized(
            row_count=int(np.asarray(self.rows).size),
            token_width=int(np.asarray(self.operation_tokens).shape[1]),
        )
        item_selected = normalized.objective_item_reference_ids != 0
        item_source_present = normalized.objective_item_source_event_ids != 0
        item_source_invalid = normalized.objective_item_reference_invalid | (
            item_selected & ~item_source_present
        )
        structural_invalid = (
            normalized.entity_reference_invalid | normalized.relation_reference_invalid
            if include_structural_references
            else np.zeros_like(normalized.emitted, dtype=bool)
        )
        return SubjectVMThoughtEventRecallRequest(
            query_schema=SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
            request_source=normalized.operation_source,
            requested=normalized.emitted.copy(),
            query_tokens=normalized.operation_tokens.copy(),
            query_coordinate_mask=normalized.query_coordinate_mask.copy(),
            excluded_event_ids=None,
            excluded_event_id_history=None,
            address_event_ids=normalized.objective_item_source_event_ids.copy(),
            address_event_ticks=normalized.objective_item_source_event_ticks.copy(),
            address_entity_ids=(
                normalized.entity_reference_entity_ids.copy()
                if include_structural_references
                else None
            ),
            address_entity_subject_ids=(
                normalized.entity_reference_subject_ids.copy()
                if include_structural_references
                else None
            ),
            address_relation_event_ids=(
                normalized.relation_reference_event_ids.copy()
                if include_structural_references
                else None
            ),
            address_invalid=(item_source_invalid | structural_invalid).copy(),
        )


@dataclass(frozen=True)
class SubjectVMCarriedRecallRequest:
    """One emitted Shared Recall request preserved for the next owner-matched activation."""

    source_tick: int
    rows: np.ndarray
    entity_ids: np.ndarray
    subject_ids: np.ndarray
    source_event_ids: np.ndarray
    request: SubjectVMThoughtEventRecallRequest
    carry_serial: int = 0

    def normalized(self, *, token_width: int) -> "SubjectVMCarriedRecallRequest":
        rows = np.asarray(self.rows, dtype=np.int32)
        entity_ids = np.asarray(self.entity_ids, dtype=np.uint64)
        subject_ids = np.asarray(self.subject_ids, dtype=np.uint64)
        source_event_ids = np.asarray(self.source_event_ids, dtype=np.uint64)
        count = int(rows.size)
        if entity_ids.shape != (count,) or subject_ids.shape != (count,):
            raise ValueError("subject_vm carried recall owner identity shape mismatch")
        if source_event_ids.shape != (count,):
            raise ValueError("subject_vm carried recall source event id shape mismatch")
        request = self.request.normalized(row_count=count, token_width=int(token_width))
        if int(self.carry_serial) < 0:
            raise ValueError("subject_vm carried recall serial must be non-negative")
        return SubjectVMCarriedRecallRequest(
            source_tick=int(self.source_tick),
            rows=rows.copy(),
            entity_ids=entity_ids.copy(),
            subject_ids=subject_ids.copy(),
            source_event_ids=source_event_ids.copy(),
            request=request,
            carry_serial=int(self.carry_serial),
        )

    def snapshot_state(self) -> dict[str, object]:
        normalized = self.normalized(token_width=int(np.asarray(self.request.query_tokens).shape[1]))
        payload = {
            "source_tick": int(normalized.source_tick),
            "rows": normalized.rows.tolist(),
            "entity_ids": normalized.entity_ids.astype(np.uint64).tolist(),
            "subject_ids": normalized.subject_ids.astype(np.uint64).tolist(),
            "source_event_ids": normalized.source_event_ids.astype(np.uint64).tolist(),
            "request": {
                "query_schema": normalized.request.query_schema,
                "request_source": normalized.request.request_source,
                "requested": normalized.request.requested.tolist(),
                "query_tokens": normalized.request.query_tokens.tolist(),
                "query_coordinate_mask": normalized.request.query_coordinate_mask.tolist(),
                "excluded_event_ids": normalized.request.excluded_event_ids.astype(np.uint64).tolist(),
            },
        }
        history = normalized.request.excluded_event_id_history
        if history is not None and history.shape[1]:
            payload["request"]["excluded_event_id_history"] = history.astype(np.uint64).tolist()
        if np.any(normalized.request.address_event_ids):
            payload["request"]["address_event_ids"] = normalized.request.address_event_ids.astype(np.uint64).tolist()
            payload["request"]["address_event_ticks"] = normalized.request.address_event_ticks.astype(np.int64).tolist()
        if np.any(normalized.request.address_entity_ids):
            payload["request"]["address_entity_ids"] = normalized.request.address_entity_ids.astype(np.uint64).tolist()
            payload["request"]["address_entity_subject_ids"] = normalized.request.address_entity_subject_ids.astype(np.uint64).tolist()
        if np.any(normalized.request.address_relation_event_ids):
            payload["request"]["address_relation_event_ids"] = normalized.request.address_relation_event_ids.astype(np.uint64).tolist()
        if np.any(normalized.request.address_invalid):
            payload["request"]["address_invalid"] = normalized.request.address_invalid.astype(bool).tolist()
        if int(normalized.carry_serial):
            payload["carry_serial"] = int(normalized.carry_serial)
        return payload

    @classmethod
    def from_snapshot(cls, payload: dict[str, object]) -> "SubjectVMCarriedRecallRequest":
        request_payload = payload.get("request")
        if not isinstance(request_payload, dict):
            raise ValueError("subject_vm carried recall snapshot request must be an object")
        request = SubjectVMThoughtEventRecallRequest(
            query_schema=str(request_payload.get("query_schema", "")),
            request_source=str(request_payload.get("request_source", "")),
            requested=np.asarray(request_payload.get("requested", []), dtype=bool),
            query_tokens=np.asarray(request_payload.get("query_tokens", []), dtype=np.float32),
            query_coordinate_mask=np.asarray(
                request_payload.get("query_coordinate_mask", []), dtype=bool
            ),
                excluded_event_ids=np.asarray(
                    request_payload.get("excluded_event_ids", []), dtype=np.uint64
                ),
                excluded_event_id_history=(
                    None
                    if "excluded_event_id_history" not in request_payload
                    else np.asarray(
                        request_payload.get("excluded_event_id_history", []),
                        dtype=np.uint64,
                    )
                ),
                address_event_ids=(
                    None
                    if "address_event_ids" not in request_payload
                    else np.asarray(request_payload.get("address_event_ids", []), dtype=np.uint64)
                ),
                address_event_ticks=(
                    None
                    if "address_event_ticks" not in request_payload
                    else np.asarray(request_payload.get("address_event_ticks", []), dtype=np.int64)
                ),
                address_entity_ids=(
                    None
                    if "address_entity_ids" not in request_payload
                    else np.asarray(request_payload.get("address_entity_ids", []), dtype=np.uint64)
                ),
                address_entity_subject_ids=(
                    None
                    if "address_entity_subject_ids" not in request_payload
                    else np.asarray(request_payload.get("address_entity_subject_ids", []), dtype=np.uint64)
                ),
                address_relation_event_ids=(
                    None
                    if "address_relation_event_ids" not in request_payload
                    else np.asarray(request_payload.get("address_relation_event_ids", []), dtype=np.uint64)
                ),
                address_invalid=(
                    None
                    if "address_invalid" not in request_payload
                    else np.asarray(request_payload.get("address_invalid", []), dtype=bool)
                ),
            )
        return cls(
            source_tick=int(payload.get("source_tick", -1)),
            rows=np.asarray(payload.get("rows", []), dtype=np.int32),
            entity_ids=np.asarray(payload.get("entity_ids", []), dtype=np.uint64),
            subject_ids=np.asarray(payload.get("subject_ids", []), dtype=np.uint64),
            source_event_ids=np.asarray(payload.get("source_event_ids", []), dtype=np.uint64),
            request=request,
            carry_serial=int(payload.get("carry_serial", 0)),
        )

def emit_graph_token_recall_request(
    tokens: "SubjectVMThoughtTokenBatch | None",
    *,
    cfg: "SubjectVMRecallRequestEmissionConfig",
    request_source: str = "graph-token-emission",
) -> SubjectVMThoughtEventRecallRequest | None:
    """Project one graph-produced token batch into an ephemeral Shared Recall request.

    The adapter only exposes graph state through a declared request gate and
    declared query coordinates. It performs no memory search and no second graph
    activation. ``request_source`` is provenance-only, consistent with LRQ0.
    """
    if not bool(cfg.enabled):
        return None
    if cfg.schema != SUBJECT_VM_RECALL_REQUEST_EMISSION_GRAPH_TOKEN_SCHEMA:
        return None
    if tokens is None:
        return None
    values = np.asarray(tokens.tokens, dtype=np.float32)
    emitted = np.asarray(tokens.emitted, dtype=bool)
    if values.ndim != 2 or emitted.shape != (values.shape[0],):
        raise ValueError("subject_vm graph-token recall request token batch shape mismatch")
    request_port = int(cfg.request_token_port)
    if request_port < 0 or request_port >= values.shape[1]:
        raise ValueError("subject_vm graph-token recall request control port is outside token width")
    requested = emitted & (values[:, request_port] >= float(cfg.request_threshold))
    coordinate_mask = np.zeros_like(values, dtype=bool)
    for raw_port in cfg.query_token_ports:
        port = int(raw_port)
        if port < 0 or port >= values.shape[1]:
            raise ValueError("subject_vm graph-token recall request query port is outside token width")
        coordinate_mask[:, port] = True
    return SubjectVMThoughtEventRecallRequest(
        query_schema=SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA,
        request_source=str(request_source),
        requested=requested.copy(),
        query_tokens=values.copy(),
        query_coordinate_mask=coordinate_mask,
        excluded_event_ids=None,
    )


def emit_graph_token_cognition_operation(
    tokens: "SubjectVMThoughtTokenBatch | None",
    *,
    cfg: "SubjectVMRecallRequestEmissionConfig",
    cognition_ordinal: int,
    operation_source: str = "graph-token-ordered-operation",
) -> SubjectVMCognitionOperationBatch | None:
    """Project a graph token into one ordered operation without stop/priority fields."""
    if not bool(cfg.enabled):
        return None
    if cfg.schema not in {
        SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_OPERATION_SCHEMA,
        SUBJECT_VM_RECALL_REQUEST_EMISSION_ORDERED_ADDRESSED_OPERATION_SCHEMA,
    }:
        return None
    if tokens is None:
        return None
    ordinal = int(cognition_ordinal)
    if not 1 <= ordinal <= SUBJECT_VM_COGNITION_OPERATION_MAX_ORDINAL:
        raise ValueError("subject_vm cognition operation ordinal is outside bounded range")
    values = np.asarray(tokens.tokens, dtype=np.float32)
    emitted = np.asarray(tokens.emitted, dtype=bool)
    rows = np.asarray(tokens.rows, dtype=np.int32)
    if values.ndim != 2 or emitted.shape != (values.shape[0],):
        raise ValueError("subject_vm ordered cognition operation token batch shape mismatch")
    coordinate_mask = np.zeros_like(values, dtype=bool)
    for raw_port in cfg.query_token_ports:
        port = int(raw_port)
        if port < 0 or port >= values.shape[1]:
            raise ValueError("subject_vm cognition operation query port is outside token width")
        coordinate_mask[:, port] = True
    return SubjectVMCognitionOperationBatch(
        schema=SUBJECT_VM_COGNITION_OPERATION_SCHEMA,
        operation_source=str(operation_source),
        tick=int(tokens.tick),
        rows=rows.copy(),
        cognition_ordinals=np.full(rows.size, ordinal, dtype=np.uint8),
        emitted=emitted.copy(),
        operation_tokens=values.copy(),
        query_coordinate_mask=coordinate_mask,
    ).normalized(row_count=int(rows.size), token_width=int(values.shape[1]))


__all__ = [
    "SUBJECT_VM_COGNITION_OPERATION_MAX_ORDINAL",
    "SUBJECT_VM_COGNITION_OPERATION_SCHEMA",
    "SUBJECT_VM_RECALL_REQUEST_LATENT_TOKEN_QUERY_SCHEMA",
    "SubjectVMCognitionOperationBatch",
    "SubjectVMThoughtEventRecallRequest",
    "SubjectVMCarriedRecallRequest",
    "emit_graph_token_cognition_operation",
    "emit_graph_token_recall_request",
]
