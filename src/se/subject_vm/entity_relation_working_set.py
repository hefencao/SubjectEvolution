"""Bounded value-neutral entity/relation references for Subject Graph cognition.

Stable identities remain structural sidecars.  The graph sees only masks,
normalized objective facts, staleness, and relation endpoint one-hots.  A
graph token may name a reference slot through configured structural token
ports, but this owner never ranks candidates or supplies a correct target.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import numpy as np

from .config import (
    SUBJECT_VM_CANDIDATE_RESULT_FEATURE_WIDTH,
    SUBJECT_VM_ENTITY_REFERENCE_FEATURE_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURE_WIDTH,
    SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURES_PER_SLOT,
    SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_SLOT_COUNT,
    SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_FEATURE_WIDTH,
    SubjectVMActivationConfig,
)
from .recall_request import SubjectVMCognitionOperationBatch


ENTITY_RELATION_WORKING_SET_SCHEMA_V1 = (
    "se-subject-vm-bounded-entity-relation-working-set-v1"
)
# The nested snapshot keeps its v1 identity so existing checkpoint consumers
# remain byte-compatible; candidate-result arrays are optional extensions.
ENTITY_RELATION_WORKING_SET_SCHEMA = ENTITY_RELATION_WORKING_SET_SCHEMA_V1
SUBJECT_VM_CANDIDATE_RESULT_ARGUMENT_WIDTH = 8
SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH = SUBJECT_VM_CANDIDATE_RESULT_ARGUMENT_WIDTH
SUBJECT_VM_OBJECTIVE_ITEM_ID_START = 1 << 48
SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_NONE = np.int8(0)
SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_INTERNAL = np.int8(1)
SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL = np.int8(2)
ENTITY_REFERENCE_FEATURE_NAMES = (
    "present",
    "observed-current",
    "objective-fact-present",
    "energy-ratio",
    "retained-reference",
    "staleness-fraction",
)


@dataclass
class SubjectVMEntityRelationWorkingSetAccounting:
    refresh_calls: int = 0
    refreshed_rows: int = 0
    observed_references: int = 0
    inserted_references: int = 0
    evicted_references: int = 0
    expired_references: int = 0
    dead_or_remapped_references: int = 0
    relation_writes: int = 0
    relation_evictions: int = 0
    relation_drops: int = 0
    candidate_reference_writes: int = 0
    candidate_reference_drops: int = 0
    candidate_result_writes: int = 0
    candidate_result_drops: int = 0
    candidate_result_expired: int = 0
    candidate_result_collisions: int = 0
    objective_item_writes: int = 0
    objective_item_updates: int = 0
    objective_item_drops: int = 0
    objective_item_expired: int = 0
    objective_item_evictions: int = 0
    objective_item_parent_drops: int = 0
    objective_item_relation_drops: int = 0
    objective_item_feedback_writes: int = 0
    objective_item_feedback_drops: int = 0
    objective_item_source_writes: int = 0
    objective_item_source_drops: int = 0
    resolved_entity_operations: int = 0
    ambiguous_entity_operations: int = 0
    resolved_relation_operations: int = 0
    ambiguous_relation_operations: int = 0
    resolved_objective_item_operations: int = 0
    ambiguous_objective_item_operations: int = 0


@dataclass(frozen=True)
class SubjectVMEntityRelationWorkingSetView:
    """One immutable row-aligned view reused by bounded cognition microsteps."""

    tick: int
    rows: np.ndarray
    owner_entity_ids: np.ndarray
    owner_subject_ids: np.ndarray
    entity_ids: np.ndarray
    subject_ids: np.ndarray
    entity_observed: np.ndarray
    entity_fact_present: np.ndarray
    entity_energy_ratio: np.ndarray
    entity_last_seen_ticks: np.ndarray
    relation_event_ids: np.ndarray
    relation_event_ticks: np.ndarray
    relation_source_slots: np.ndarray
    relation_target_slots: np.ndarray
    candidate_result_valid: np.ndarray
    candidate_result_feasible: np.ndarray
    candidate_result_residual: np.ndarray
    candidate_result_last_seen_ticks: np.ndarray
    candidate_result_action_ids: np.ndarray
    candidate_result_argument_coordinates: np.ndarray
    candidate_result_argument_values: np.ndarray
    candidate_result_cognition_ordinals: np.ndarray
    objective_item_valid: np.ndarray
    objective_item_identity: np.ndarray
    objective_item_parent_identity: np.ndarray
    objective_item_kind: np.ndarray
    objective_item_relation_reference_slots: np.ndarray
    objective_item_relation_event_ids: np.ndarray
    objective_item_target_entity_ids: np.ndarray
    objective_item_target_subject_ids: np.ndarray
    objective_item_feasible: np.ndarray
    objective_item_residual: np.ndarray
    objective_item_last_seen_ticks: np.ndarray
    objective_item_action_ids: np.ndarray
    objective_item_argument_coordinates: np.ndarray
    objective_item_argument_values: np.ndarray
    objective_item_cognition_ordinals: np.ndarray
    objective_item_emission_sequences: np.ndarray
    objective_item_source_event_ids: np.ndarray
    objective_item_source_event_ticks: np.ndarray
    objective_item_source_kinds: np.ndarray
    objective_item_feedback_valid: np.ndarray
    objective_item_feedback_event_ids: np.ndarray
    objective_item_feedback_ticks: np.ndarray
    objective_item_feedback_success: np.ndarray
    retention_ticks: int

    @property
    def row_count(self) -> int:
        return int(np.asarray(self.rows).size)

    @property
    def entity_capacity(self) -> int:
        return int(np.asarray(self.entity_ids).shape[1])

    @property
    def relation_capacity(self) -> int:
        return int(np.asarray(self.relation_event_ids).shape[1])

    def normalized(
        self,
        *,
        allow_parent_address_fail_closed: bool = False,
        allow_relation_address_fail_closed: bool = False,
    ) -> "SubjectVMEntityRelationWorkingSetView":
        """Return a validated immutable view.

        The ordinary path keeps the owner-side structural invariant that every
        retained parent identity is live in the same row. Neural parent-slot
        exposure uses the opt-in fail-closed path so a malformed/stale or
        ambiguous sidecar resolves to an all-zero parent segment instead of
        becoming an exception-driven signal. It does not weaken owner mutation
        or ``validate_owners()`` contracts.
        """

        if allow_parent_address_fail_closed and allow_relation_address_fail_closed:
            cache_name = "_normalized_parent_relation_address_fail_closed_cache"
        elif allow_parent_address_fail_closed:
            cache_name = "_normalized_parent_address_fail_closed_cache"
        elif allow_relation_address_fail_closed:
            cache_name = "_normalized_relation_address_fail_closed_cache"
        else:
            cache_name = "_normalized_cache"
        cached = getattr(self, cache_name, None)
        if cached is not None:
            return cached
        rows = np.asarray(self.rows, dtype=np.int32)
        owner_entities = np.asarray(self.owner_entity_ids, dtype=np.uint64)
        owner_subjects = np.asarray(self.owner_subject_ids, dtype=np.uint64)
        entity_ids = np.asarray(self.entity_ids, dtype=np.uint64)
        subject_ids = np.asarray(self.subject_ids, dtype=np.uint64)
        observed = np.asarray(self.entity_observed, dtype=bool)
        fact_present = np.asarray(self.entity_fact_present, dtype=bool)
        energy = np.asarray(self.entity_energy_ratio, dtype=np.float32)
        last_seen = np.asarray(self.entity_last_seen_ticks, dtype=np.int64)
        relation_ids = np.asarray(self.relation_event_ids, dtype=np.uint64)
        relation_ticks = np.asarray(self.relation_event_ticks, dtype=np.int64)
        relation_sources = np.asarray(self.relation_source_slots, dtype=np.int16)
        relation_targets = np.asarray(self.relation_target_slots, dtype=np.int16)
        result_valid = np.asarray(self.candidate_result_valid, dtype=bool)
        result_feasible = np.asarray(self.candidate_result_feasible, dtype=bool)
        result_residual = np.asarray(self.candidate_result_residual, dtype=np.float32)
        result_ticks = np.asarray(self.candidate_result_last_seen_ticks, dtype=np.int64)
        result_actions = np.asarray(self.candidate_result_action_ids, dtype=np.int16)
        result_coordinates = np.asarray(
            self.candidate_result_argument_coordinates, dtype=np.int16
        )
        result_values = np.asarray(
            self.candidate_result_argument_values, dtype=np.float32
        )
        result_ordinals = np.asarray(
            self.candidate_result_cognition_ordinals, dtype=np.int32
        )
        item_valid = np.asarray(self.objective_item_valid, dtype=bool)
        item_identity = np.asarray(self.objective_item_identity, dtype=np.uint64)
        item_parent = np.asarray(self.objective_item_parent_identity, dtype=np.uint64)
        item_kind = np.asarray(self.objective_item_kind, dtype=np.int16)
        item_relation_slots = np.asarray(
            self.objective_item_relation_reference_slots, dtype=np.int16
        )
        item_relation_ids = np.asarray(
            self.objective_item_relation_event_ids, dtype=np.uint64
        )
        item_targets = np.asarray(
            self.objective_item_target_entity_ids, dtype=np.uint64
        )
        item_target_subjects = np.asarray(
            self.objective_item_target_subject_ids, dtype=np.uint64
        )
        item_feasible = np.asarray(self.objective_item_feasible, dtype=bool)
        item_residual = np.asarray(self.objective_item_residual, dtype=np.float32)
        item_ticks = np.asarray(self.objective_item_last_seen_ticks, dtype=np.int64)
        item_actions = np.asarray(self.objective_item_action_ids, dtype=np.int16)
        item_coordinates = np.asarray(
            self.objective_item_argument_coordinates, dtype=np.int16
        )
        item_values = np.asarray(self.objective_item_argument_values, dtype=np.float32)
        item_ordinals = np.asarray(
            self.objective_item_cognition_ordinals, dtype=np.int32
        )
        item_sequences = np.asarray(
            self.objective_item_emission_sequences, dtype=np.uint64
        )
        item_source_event_ids = np.asarray(
            self.objective_item_source_event_ids, dtype=np.uint64
        )
        item_source_event_ticks = np.asarray(
            self.objective_item_source_event_ticks, dtype=np.int64
        )
        item_source_kinds = np.asarray(
            self.objective_item_source_kinds, dtype=np.int8
        )
        item_feedback_valid = np.asarray(
            self.objective_item_feedback_valid, dtype=bool
        )
        item_feedback_event_ids = np.asarray(
            self.objective_item_feedback_event_ids, dtype=np.uint64
        )
        item_feedback_ticks = np.asarray(
            self.objective_item_feedback_ticks, dtype=np.int64
        )
        item_feedback_success = np.asarray(
            self.objective_item_feedback_success, dtype=bool
        )
        count = int(rows.size)
        now = int(self.tick)
        if now < 0:
            raise ValueError("working-set tick must be non-negative")
        if rows.ndim != 1 or np.unique(rows).size != count:
            raise ValueError("working-set rows must be unique and one-dimensional")
        if owner_entities.shape != (count,) or owner_subjects.shape != (count,):
            raise ValueError("working-set owner identities must align with rows")
        if np.any(owner_entities == 0) or np.any(owner_subjects == 0):
            raise ValueError("working-set owners require positive stable identities")
        if entity_ids.ndim != 2 or entity_ids.shape[0] != count:
            raise ValueError("working-set entity references must align with rows")
        entity_shape = entity_ids.shape
        for name, value in (
            ("subject_ids", subject_ids),
            ("entity_observed", observed),
            ("entity_fact_present", fact_present),
            ("entity_energy_ratio", energy),
            ("entity_last_seen_ticks", last_seen),
        ):
            if value.shape != entity_shape:
                raise ValueError(f"working-set {name} shape mismatch")
        for name, value in (
            ("candidate_result_valid", result_valid),
            ("candidate_result_feasible", result_feasible),
            ("candidate_result_residual", result_residual),
            ("candidate_result_last_seen_ticks", result_ticks),
            ("candidate_result_action_ids", result_actions),
            ("candidate_result_cognition_ordinals", result_ordinals),
        ):
            if value.shape != entity_shape:
                raise ValueError(f"working-set {name} shape mismatch")
        expected_result_args = entity_shape + (SUBJECT_VM_CANDIDATE_RESULT_ARGUMENT_WIDTH,)
        if result_coordinates.shape != expected_result_args:
            raise ValueError("working-set candidate-result argument coordinates shape mismatch")
        if result_values.shape != expected_result_args:
            raise ValueError("working-set candidate-result argument values shape mismatch")
        if entity_shape[1] < 2:
            raise ValueError("working-set requires owner plus at least one external slot")
        present = entity_ids != 0
        if np.any((subject_ids != 0) != present):
            raise ValueError("working-set entity/subject references must appear together")
        if np.any(observed & ~present) or np.any(fact_present & ~present):
            raise ValueError("working-set masks cannot expose an empty entity slot")
        if np.any(last_seen[present] < 0) or np.any(last_seen[~present] != -1):
            raise ValueError("working-set entity ticks do not match slot occupancy")
        if np.any(last_seen[present] > now):
            raise ValueError("working-set entity reference cannot come from the future")
        if np.any(result_valid & ~present):
            raise ValueError("working-set candidate result cannot bind an empty entity slot")
        if np.any(~np.isfinite(result_residual)):
            raise ValueError("working-set candidate-result residuals must be finite")
        if np.any(result_ticks[result_valid] < 0) or np.any(result_ticks[~result_valid] != -1):
            raise ValueError("working-set candidate-result ticks do not match occupancy")
        if np.any(result_ticks[result_valid] > now):
            raise ValueError("working-set candidate result cannot come from the future")
        if np.any(result_valid & (result_actions < 0)) or np.any(
            ~result_valid & (result_actions != -1)
        ):
            raise ValueError("working-set candidate-result action identity is invalid")
        if np.any(~result_valid & result_feasible):
            raise ValueError("empty candidate-result records cannot be feasible")
        if np.any(~result_valid & (result_residual != 0.0)):
            raise ValueError("empty candidate-result records require zero residual")
        if np.any(result_valid & (result_ordinals <= 0)) or np.any(
            ~result_valid & (result_ordinals != 0)
        ):
            raise ValueError("working-set candidate-result cognition ordinal is invalid")
        result_arg_present = result_coordinates >= 0
        if np.any(result_coordinates < -1):
            raise ValueError("working-set candidate-result argument coordinate is invalid")
        if np.any(~np.isfinite(result_values)):
            raise ValueError("working-set candidate-result argument values must be finite")
        if np.any(result_values[~result_arg_present] != 0.0):
            raise ValueError("padded candidate-result arguments require zero values")
        if np.any((~result_valid)[..., None] & result_arg_present):
            raise ValueError("empty candidate-result records require empty arguments")
        if item_identity.ndim != 2 or item_identity.shape[0] != count:
            raise ValueError("working-set objective items must align with rows")
        item_shape = item_identity.shape
        for name, value in (
            ("objective_item_valid", item_valid),
            ("objective_item_parent_identity", item_parent),
            ("objective_item_kind", item_kind),
            ("objective_item_relation_reference_slots", item_relation_slots),
            ("objective_item_relation_event_ids", item_relation_ids),
            ("objective_item_target_entity_ids", item_targets),
            ("objective_item_target_subject_ids", item_target_subjects),
            ("objective_item_feasible", item_feasible),
            ("objective_item_residual", item_residual),
            ("objective_item_last_seen_ticks", item_ticks),
            ("objective_item_action_ids", item_actions),
            ("objective_item_cognition_ordinals", item_ordinals),
            ("objective_item_emission_sequences", item_sequences),
            ("objective_item_source_event_ids", item_source_event_ids),
            ("objective_item_source_event_ticks", item_source_event_ticks),
            ("objective_item_source_kinds", item_source_kinds),
            ("objective_item_feedback_valid", item_feedback_valid),
            ("objective_item_feedback_event_ids", item_feedback_event_ids),
            ("objective_item_feedback_ticks", item_feedback_ticks),
            ("objective_item_feedback_success", item_feedback_success),
        ):
            if value.shape != item_shape:
                raise ValueError(f"working-set {name} shape mismatch")
        expected_item_args = item_shape + (SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH,)
        if item_coordinates.shape != expected_item_args:
            raise ValueError("working-set objective-item argument coordinates shape mismatch")
        if item_values.shape != expected_item_args:
            raise ValueError("working-set objective-item argument values shape mismatch")
        item_present = item_identity != 0
        if np.any(item_valid != item_present):
            raise ValueError("working-set objective-item validity does not match identity")
        if (
            not allow_parent_address_fail_closed
            and np.any(item_parent[item_present] == item_identity[item_present])
        ):
            raise ValueError("working-set objective-item cannot parent itself")
        if np.any((item_targets != 0) != (item_target_subjects != 0)):
            raise ValueError("working-set objective-item target identities must appear together")
        if np.any(item_kind[item_present] < 0) or np.any(item_kind[~item_present] != 0):
            raise ValueError("working-set objective-item kind is invalid")
        relation_capacity = int(relation_ids.shape[1])
        relation_item_present = item_relation_ids != 0
        relation_item_slots_valid = (item_relation_slots >= 0) & (
            item_relation_slots < relation_capacity
        )
        if np.any(item_relation_slots < -1) or np.any(
            relation_item_present & ~relation_item_slots_valid
        ) or np.any((item_relation_slots == -1) & relation_item_present):
            if not allow_relation_address_fail_closed:
                raise ValueError("working-set objective-item relation address is invalid")
        if np.any(~item_present & relation_item_present) or np.any(
            ~item_present & (item_relation_slots != -1)
        ):
            if not allow_relation_address_fail_closed:
                raise ValueError("empty objective items require empty relation addresses")
        if np.any(~np.isfinite(item_residual)):
            raise ValueError("working-set objective-item residuals must be finite")
        if np.any(item_ticks[item_present] < 0) or np.any(item_ticks[~item_present] != -1):
            raise ValueError("working-set objective-item ticks do not match occupancy")
        if np.any(item_ticks[item_present] > now):
            raise ValueError("working-set objective item cannot come from the future")
        if np.any(item_actions[~item_present] != -1):
            raise ValueError("empty objective items require empty Action identities")
        if np.any(item_ordinals[~item_present] != 0):
            raise ValueError("empty objective items require empty cognition ordinals")
        if np.any(item_sequences[item_present] == 0) or np.any(item_sequences[~item_present] != 0):
            raise ValueError("working-set objective-item emission sequence is invalid")
        source_present = item_source_event_ids != 0
        if np.any(source_present & ~item_present):
            raise ValueError("working-set objective-item source cannot bind an empty item")
        if np.any(item_source_event_ticks[source_present] < 0) or np.any(
            item_source_event_ticks[~source_present] != -1
        ):
            raise ValueError("working-set objective-item source ticks do not match occupancy")
        if np.any(item_source_event_ticks[source_present] > now):
            raise ValueError("working-set objective-item source cannot come from the future")
        if np.any(~source_present & (item_source_kinds != SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_NONE)):
            raise ValueError("empty objective-item source requires no lifecycle kind")
        if np.any(
            source_present
            & ~np.isin(
                item_source_kinds,
                np.asarray(
                    [
                        SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_INTERNAL,
                        SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL,
                    ],
                    dtype=np.int8,
                ),
            )
        ):
            raise ValueError("working-set objective-item source lifecycle kind is invalid")
        feedback_present = item_feedback_event_ids != 0
        if np.any(item_feedback_valid != feedback_present):
            raise ValueError("working-set objective-item feedback validity does not match identity")
        if np.any(item_feedback_valid & ~item_present):
            raise ValueError("working-set objective-item feedback cannot bind an empty item")
        if np.any(item_feedback_ticks[item_feedback_valid] < 0) or np.any(
            item_feedback_ticks[~item_feedback_valid] != -1
        ):
            raise ValueError("working-set objective-item feedback ticks do not match occupancy")
        if np.any(item_feedback_ticks[item_feedback_valid] > now):
            raise ValueError("working-set objective-item feedback cannot come from the future")
        if np.any(item_feedback_success[~item_feedback_valid]):
            raise ValueError("empty objective-item feedback requires false success")
        item_arg_present = item_coordinates >= 0
        if np.any(item_coordinates < -1):
            raise ValueError("working-set objective-item argument coordinate is invalid")
        if np.any(~np.isfinite(item_values)):
            raise ValueError("working-set objective-item argument values must be finite")
        if np.any(item_values[~item_arg_present] != 0.0):
            raise ValueError("padded objective-item arguments require zero values")
        if np.any((~item_present)[..., None] & item_arg_present):
            raise ValueError("empty objective items require empty arguments")
        for batch_index in range(count):
            active_items = np.flatnonzero(item_present[batch_index])
            if active_items.size:
                if (
                    not allow_parent_address_fail_closed
                    and np.unique(item_identity[batch_index, active_items]).size
                    != active_items.size
                ):
                    raise ValueError("working-set objective-item identities must be unique")
                if np.unique(item_sequences[batch_index, active_items]).size != active_items.size:
                    raise ValueError("working-set objective-item emission sequences must be unique")
                if not allow_parent_address_fail_closed:
                    active_ids = {
                        int(value)
                        for value in item_identity[batch_index, active_items].tolist()
                    }
                    for item_slot in active_items.tolist():
                        parent_id = int(item_parent[batch_index, item_slot])
                        if parent_id != 0 and parent_id not in active_ids:
                            raise ValueError(
                                "working-set objective-item parent must be retained in the same row"
                            )
                source_ids = item_source_event_ids[batch_index, active_items]
                source_ids = source_ids[source_ids != 0]
                if np.unique(source_ids).size != source_ids.size:
                    raise ValueError(
                        "working-set objective-item source event identities must be unique"
                    )
        if np.any(~np.isfinite(energy)) or np.any(energy < 0.0):
            raise ValueError("working-set objective fact values must be finite and non-negative")
        if np.any(energy[~fact_present] != 0.0):
            raise ValueError("working-set missing objective facts require zero values")
        if not np.array_equal(entity_ids[:, 0], owner_entities) or not np.array_equal(
            subject_ids[:, 0], owner_subjects
        ):
            raise ValueError("working-set slot zero must bind the owner")
        if np.any(~observed[:, 0]) or np.any(~fact_present[:, 0]):
            raise ValueError("working-set owner reference must be current and fact-bearing")
        if relation_ids.ndim != 2 or relation_ids.shape[0] != count:
            raise ValueError("working-set relation references must align with rows")
        relation_shape = relation_ids.shape
        for name, value in (
            ("relation_event_ticks", relation_ticks),
            ("relation_source_slots", relation_sources),
            ("relation_target_slots", relation_targets),
        ):
            if value.shape != relation_shape:
                raise ValueError(f"working-set {name} shape mismatch")
        relation_present = relation_ids != 0
        if np.any(relation_ticks[relation_present] < 0) or np.any(
            relation_ticks[~relation_present] != -1
        ):
            raise ValueError("working-set relation ticks do not match occupancy")
        if np.any(relation_ticks[relation_present] > now):
            raise ValueError("working-set relation reference cannot come from the future")
        e = int(entity_shape[1])
        valid_endpoints = (
            (relation_sources >= 0)
            & (relation_sources < e)
            & (relation_targets >= 0)
            & (relation_targets < e)
            & (relation_sources != relation_targets)
        )
        if np.any(relation_present & ~valid_endpoints):
            raise ValueError("working-set relation endpoint is invalid")
        if np.any(~relation_present & ((relation_sources != -1) | (relation_targets != -1))):
            raise ValueError("empty working-set relations require empty endpoints")
        for batch_index in range(count):
            active_relations = np.flatnonzero(relation_present[batch_index])
            if active_relations.size:
                source_slots = relation_sources[batch_index, active_relations].astype(np.int32)
                target_slots = relation_targets[batch_index, active_relations].astype(np.int32)
                if np.any(~present[batch_index, source_slots]) or np.any(
                    ~present[batch_index, target_slots]
                ):
                    raise ValueError("working-set relation references an empty entity slot")
            active_items = np.flatnonzero(item_present[batch_index])
            for item_slot in active_items.tolist():
                relation_slot = int(item_relation_slots[batch_index, item_slot])
                if relation_slot < 0:
                    continue
                relation_id = int(item_relation_ids[batch_index, item_slot])
                matches_current = (
                    relation_slot < relation_capacity
                    and relation_id != 0
                    and int(relation_ids[batch_index, relation_slot]) == relation_id
                )
                if not matches_current and not allow_relation_address_fail_closed:
                    raise ValueError(
                        "working-set objective-item relation address is stale"
                    )
        retention = int(self.retention_ticks)
        if retention <= 0:
            raise ValueError("working-set retention must be positive")
        result = SubjectVMEntityRelationWorkingSetView(
            tick=now,
            rows=rows.copy(),
            owner_entity_ids=owner_entities.copy(),
            owner_subject_ids=owner_subjects.copy(),
            entity_ids=entity_ids.copy(),
            subject_ids=subject_ids.copy(),
            entity_observed=observed.copy(),
            entity_fact_present=fact_present.copy(),
            entity_energy_ratio=energy.copy(),
            entity_last_seen_ticks=last_seen.copy(),
            relation_event_ids=relation_ids.copy(),
            relation_event_ticks=relation_ticks.copy(),
            relation_source_slots=relation_sources.copy(),
            relation_target_slots=relation_targets.copy(),
            candidate_result_valid=result_valid.copy(),
            candidate_result_feasible=result_feasible.copy(),
            candidate_result_residual=result_residual.copy(),
            candidate_result_last_seen_ticks=result_ticks.copy(),
            candidate_result_action_ids=result_actions.copy(),
            candidate_result_argument_coordinates=result_coordinates.copy(),
            candidate_result_argument_values=result_values.copy(),
            candidate_result_cognition_ordinals=result_ordinals.copy(),
            objective_item_valid=item_valid.copy(),
            objective_item_identity=item_identity.copy(),
            objective_item_parent_identity=item_parent.copy(),
            objective_item_kind=item_kind.copy(),
            objective_item_relation_reference_slots=item_relation_slots.copy(),
            objective_item_relation_event_ids=item_relation_ids.copy(),
            objective_item_target_entity_ids=item_targets.copy(),
            objective_item_target_subject_ids=item_target_subjects.copy(),
            objective_item_feasible=item_feasible.copy(),
            objective_item_residual=item_residual.copy(),
            objective_item_last_seen_ticks=item_ticks.copy(),
            objective_item_action_ids=item_actions.copy(),
            objective_item_argument_coordinates=item_coordinates.copy(),
            objective_item_argument_values=item_values.copy(),
            objective_item_cognition_ordinals=item_ordinals.copy(),
            objective_item_emission_sequences=item_sequences.copy(),
            objective_item_source_event_ids=item_source_event_ids.copy(),
            objective_item_source_event_ticks=item_source_event_ticks.copy(),
            objective_item_source_kinds=item_source_kinds.copy(),
            objective_item_feedback_valid=item_feedback_valid.copy(),
            objective_item_feedback_event_ids=item_feedback_event_ids.copy(),
            objective_item_feedback_ticks=item_feedback_ticks.copy(),
            objective_item_feedback_success=item_feedback_success.copy(),
            retention_ticks=retention,
        )
        object.__setattr__(result, cache_name, result)
        return result

    def entity_reference_neural_values(self) -> np.ndarray:
        """Return the exact six neutral per-reference facts used by graph input."""

        cached = getattr(self, "_entity_reference_neural_cache", None)
        if cached is not None:
            return cached
        view = self.normalized()
        present = view.entity_ids != 0
        age = np.where(
            present,
            np.maximum(int(view.tick) - view.entity_last_seen_ticks, 0),
            0,
        )
        age_fraction = np.clip(
            age.astype(np.float32) / max(float(view.retention_ticks), 1.0),
            0.0,
            1.0,
        )
        result = np.stack(
            (
                present.astype(np.float32),
                view.entity_observed.astype(np.float32),
                view.entity_fact_present.astype(np.float32),
                view.entity_energy_ratio,
                (present & ~view.entity_observed).astype(np.float32),
                age_fraction,
            ),
            axis=2,
        )
        if result.shape[2] != SUBJECT_VM_ENTITY_REFERENCE_FEATURE_WIDTH:
            raise RuntimeError("working-set entity feature contract drifted")
        if np.any(~np.isfinite(result)):
            raise ValueError("working-set entity reference features must be finite")
        object.__setattr__(self, "_entity_reference_neural_cache", result)
        return result

    def neural_input_values(
        self, *, include_candidate_results: bool = False
    ) -> np.ndarray:
        """Return neutral features; stable identities never enter floats.

        Candidate-result facts are opt-in.  They expose only bounded presence,
        feasibility, signed residual and age; Action/argument identities stay
        in the structural sidecar and are never converted to neural values.
        """

        cache_name = "_neural_candidate_cache" if include_candidate_results else "_neural_cache"
        cached = getattr(self, cache_name, None)
        if cached is not None:
            return cached
        view = self.normalized()
        entity_features = view.entity_reference_neural_values()
        relation_present = view.relation_event_ids != 0
        relation_age = np.where(
            relation_present,
            np.maximum(int(view.tick) - view.relation_event_ticks, 0),
            0,
        )
        relation_age_fraction = np.clip(
            relation_age.astype(np.float32) / max(float(view.retention_ticks), 1.0),
            0.0,
            1.0,
        )
        e = view.entity_capacity
        relation_features = np.zeros(
            (view.row_count, view.relation_capacity, 2 + 2 * e),
            dtype=np.float32,
        )
        relation_features[:, :, 0] = relation_present.astype(np.float32)
        relation_features[:, :, 1] = relation_age_fraction
        for batch_index in range(view.row_count):
            for relation_slot in np.flatnonzero(relation_present[batch_index]).tolist():
                source = int(view.relation_source_slots[batch_index, relation_slot])
                target = int(view.relation_target_slots[batch_index, relation_slot])
                relation_features[batch_index, relation_slot, 2 + source] = 1.0
                relation_features[batch_index, relation_slot, 2 + e + target] = 1.0
        parts = [
            entity_features.reshape(view.row_count, -1),
            relation_features.reshape(view.row_count, -1),
        ]
        if include_candidate_results:
            result_age = np.where(
                view.candidate_result_valid,
                np.maximum(int(view.tick) - view.candidate_result_last_seen_ticks, 0),
                0,
            )
            result_age_fraction = np.clip(
                result_age.astype(np.float32) / max(float(view.retention_ticks), 1.0),
                0.0,
                1.0,
            )
            result_features = np.stack(
                (
                    view.candidate_result_valid.astype(np.float32),
                    (view.candidate_result_valid & view.candidate_result_feasible).astype(
                        np.float32
                    ),
                    np.clip(
                        np.where(
                            view.candidate_result_valid,
                            view.candidate_result_residual,
                            0.0,
                        ),
                        -1.0,
                        1.0,
                    ).astype(np.float32),
                    result_age_fraction,
                ),
                axis=2,
            )
            if result_features.shape[2] != SUBJECT_VM_CANDIDATE_RESULT_FEATURE_WIDTH:
                raise RuntimeError("working-set candidate-result feature contract drifted")
            parts.append(result_features.reshape(view.row_count, -1))
        result = np.concatenate(
            tuple(parts),
            axis=1,
        ).astype(np.float32, copy=False)
        if np.any(~np.isfinite(result)):
            raise ValueError("working-set neural features must be finite")
        object.__setattr__(self, cache_name, result)
        return result

    def neural_objective_item_values(
        self,
        *,
        include_world_feedback: bool = False,
        include_target_addresses: bool = False,
        include_parent_addresses: bool = False,
        include_candidate_context: bool = False,
        include_relation_context: bool = False,
    ) -> np.ndarray:
        """Return bounded neutral ObjectiveItem features in emission order.

        Item identity, parent/target identity, Action, arguments and ordinal are
        structural sidecars.  The graph receives only the four neutral facts
        ``present``, ``feasible``, signed residual and age.  The optional
        world-feedback extension adds only exact feedback presence, success and
        age; it does not expose event identity, failure labels or a score.  The
        optional target-address extension adds one-hot working-set entity-slot
        bindings per item.  The optional parent-address extension adds one-hot
        bindings to another retained ObjectiveItem slot.  Both expose only a
        structural slot position, never a stable identity or semantic role;
        unbound/invalid addresses remain zero.  The optional candidate-context
        extension adds bounded Action one-hot and argument coordinate/value
        blocks; invalid Action/argument fields remain zero.  The optional
        relation-context extension adds one-hot bindings to retained relation
        slots; stale, evicted or ambiguous relation sidecars remain zero.
        Empty capacity is represented by exact zero padding; no item is
        selected or compared.
        """

        cache_flags = "".join(
            flag
            for enabled, flag in (
                (include_world_feedback, "f"),
                (include_target_addresses, "t"),
                (include_parent_addresses, "p"),
                (include_candidate_context, "c"),
                (include_relation_context, "r"),
            )
            if enabled
        ) or "base"
        cache_name = f"_neural_objective_item_cache_{cache_flags}"
        cached = getattr(self, cache_name, None)
        if cached is not None:
            return cached
        view = self.normalized(
            allow_parent_address_fail_closed=include_parent_addresses,
            allow_relation_address_fail_closed=include_relation_context,
        )
        capacity = int(view.objective_item_identity.shape[1])
        if (
            int(SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURES_PER_SLOT)
            * int(SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_SLOT_COUNT)
            != int(SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURE_WIDTH)
        ):
            raise RuntimeError("working-set candidate-context argument width drifted")
        feature_width = int(SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH) + (
            int(SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_WIDTH)
            if include_world_feedback
            else 0
        ) + (int(view.entity_capacity) if include_target_addresses else 0) + (
            int(capacity) if include_parent_addresses else 0
        ) + (
            int(SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_FEATURE_WIDTH)
            if include_candidate_context
            else 0
        ) + (int(view.relation_capacity) if include_relation_context else 0)
        features = np.zeros(
            (view.row_count, capacity, feature_width),
            dtype=np.float32,
        )
        for batch_index in range(view.row_count):
            active = np.flatnonzero(view.objective_item_valid[batch_index])
            if active.size == 0:
                continue
            # Sequence is the only replay order.  It is monotonic per owner
            # and intentionally unrelated to residual magnitude/feasibility.
            order = active[
                np.argsort(
                    view.objective_item_emission_sequences[batch_index, active],
                    kind="stable",
                )
            ]
            active_count = min(int(order.size), capacity)
            slots = order[:active_count]
            age = np.maximum(
                int(view.tick)
                - view.objective_item_last_seen_ticks[batch_index, slots],
                0,
            )
            age_fraction = np.clip(
                age.astype(np.float32) / max(float(view.retention_ticks), 1.0),
                0.0,
                1.0,
            )
            features[batch_index, :active_count, 0] = 1.0
            features[batch_index, :active_count, 1] = view.objective_item_feasible[
                batch_index, slots
            ].astype(np.float32)
            features[batch_index, :active_count, 2] = np.clip(
                view.objective_item_residual[batch_index, slots], -1.0, 1.0
            )
            features[batch_index, :active_count, 3] = age_fraction
            if include_world_feedback:
                feedback_valid = view.objective_item_feedback_valid[batch_index, slots]
                feedback_age = np.maximum(
                    int(view.tick)
                    - view.objective_item_feedback_ticks[batch_index, slots],
                    0,
                )
                feedback_age_fraction = np.clip(
                    np.where(feedback_valid, feedback_age, 0).astype(np.float32)
                    / max(float(view.retention_ticks), 1.0),
                    0.0,
                    1.0,
                )
                start = int(SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH)
                features[batch_index, :active_count, start] = feedback_valid.astype(
                    np.float32
                )
                features[batch_index, :active_count, start + 1] = (
                    feedback_valid
                    & view.objective_item_feedback_success[batch_index, slots]
                ).astype(np.float32)
                features[batch_index, :active_count, start + 2] = feedback_age_fraction
            if include_target_addresses:
                target_start = int(SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH) + (
                    int(SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_WIDTH)
                    if include_world_feedback
                    else 0
                )
                target_ids = view.objective_item_target_entity_ids[
                    batch_index, slots
                ]
                target_subjects = view.objective_item_target_subject_ids[
                    batch_index, slots
                ]
                entity_ids = view.entity_ids[batch_index]
                entity_subjects = view.subject_ids[batch_index]
                for item_index, (target_id, target_subject) in enumerate(
                    zip(target_ids.tolist(), target_subjects.tolist(), strict=True)
                ):
                    if int(target_id) == 0 or int(target_subject) == 0:
                        continue
                    matches = np.flatnonzero(
                        (entity_ids == np.uint64(target_id))
                        & (entity_subjects == np.uint64(target_subject))
                        & (entity_ids != 0)
                    )
                    if matches.size == 1:
                        features[
                            batch_index,
                            item_index,
                            target_start + int(matches[0]),
                        ] = 1.0
            if include_parent_addresses:
                parent_start = int(SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH) + (
                    int(SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_WIDTH)
                    if include_world_feedback
                    else 0
                ) + (int(view.entity_capacity) if include_target_addresses else 0)
                parent_ids = view.objective_item_parent_identity[batch_index, slots]
                item_ids = view.objective_item_identity[batch_index, slots]
                for item_index, parent_id in enumerate(parent_ids.tolist()):
                    if int(parent_id) == 0:
                        continue
                    if np.uint64(parent_id) == item_ids[item_index]:
                        continue
                    matches = np.flatnonzero(item_ids == np.uint64(parent_id))
                    if matches.size != 1:
                        continue
                    # A stable item identity is owner-global.  Requiring the
                    # exact match to be unique across the complete view also
                    # prevents a malformed cross-row carry from rebinding to
                    # a coincident local slot.
                    global_matches = np.argwhere(
                        view.objective_item_identity == np.uint64(parent_id)
                    )
                    logical_slot = int(matches[0])
                    physical_slot = int(slots[logical_slot])
                    if global_matches.shape != (1, 2) or tuple(
                        global_matches[0].tolist()
                    ) != (batch_index, physical_slot):
                        continue
                    features[
                        batch_index,
                        item_index,
                        parent_start + logical_slot,
                    ] = 1.0
            if include_candidate_context:
                candidate_start = int(SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH) + (
                    int(SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_WIDTH)
                    if include_world_feedback
                    else 0
                ) + (int(view.entity_capacity) if include_target_addresses else 0) + (
                    int(capacity) if include_parent_addresses else 0
                )
                argument_start = (
                    candidate_start
                    + int(SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_WIDTH)
                )
                for item_index, physical_slot in enumerate(slots.tolist()):
                    action_id = int(
                        view.objective_item_action_ids[batch_index, physical_slot]
                    )
                    if 0 <= action_id < int(
                        SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ACTION_FEATURE_WIDTH
                    ):
                        features[batch_index, item_index, candidate_start + action_id] = 1.0
                    coordinates = view.objective_item_argument_coordinates[
                        batch_index, physical_slot
                    ]
                    values = view.objective_item_argument_values[
                        batch_index, physical_slot
                    ]
                    for argument_slot, coordinate_value in enumerate(coordinates.tolist()):
                        coordinate = int(coordinate_value)
                        if not 0 <= coordinate < int(
                            SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_SLOT_COUNT
                        ):
                            continue
                        block = argument_start + argument_slot * int(
                            SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_FEATURES_PER_SLOT
                        )
                        features[batch_index, item_index, block + coordinate] = 1.0
                        features[
                            batch_index,
                            item_index,
                            block
                            + int(SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_ARGUMENT_SLOT_COUNT),
                        ] = np.clip(float(values[argument_slot]), -1.0, 1.0)
            if include_relation_context:
                relation_start = int(SUBJECT_VM_OBJECTIVE_ITEM_FEATURE_WIDTH) + (
                    int(SUBJECT_VM_OBJECTIVE_ITEM_FEEDBACK_FEATURE_WIDTH)
                    if include_world_feedback
                    else 0
                ) + (int(view.entity_capacity) if include_target_addresses else 0) + (
                    int(capacity) if include_parent_addresses else 0
                ) + (
                    int(SUBJECT_VM_OBJECTIVE_ITEM_CANDIDATE_CONTEXT_FEATURE_WIDTH)
                    if include_candidate_context
                    else 0
                )
                relation_slots = view.objective_item_relation_reference_slots[
                    batch_index, slots
                ]
                relation_ids = view.objective_item_relation_event_ids[batch_index, slots]
                for item_index, (relation_slot, relation_id) in enumerate(
                    zip(relation_slots.tolist(), relation_ids.tolist(), strict=True)
                ):
                    relation_slot = int(relation_slot)
                    relation_id = int(relation_id)
                    if not 0 <= relation_slot < int(view.relation_capacity):
                        continue
                    if relation_id == 0 or int(
                        view.relation_event_ids[batch_index, relation_slot]
                    ) != relation_id:
                        continue
                    features[batch_index, item_index, relation_start + relation_slot] = 1.0
        result = features.reshape(view.row_count, -1)
        if np.any(~np.isfinite(result)):
            raise ValueError("working-set objective-item neural features must be finite")
        object.__setattr__(self, cache_name, result)
        return result


class SubjectVMEntityRelationWorkingSetOwner:
    """Host-authoritative bounded reference table with stable-owner checks."""

    def __init__(
        self,
        *,
        entity_capacity: int,
        relation_capacity: int,
        retention_ticks: int,
        row_capacity: int,
        objective_item_capacity: int = 0,
    ) -> None:
        if not 2 <= int(entity_capacity) <= 16:
            raise ValueError("working-set entity capacity must be in [2, 16]")
        if not 1 <= int(relation_capacity) <= 32:
            raise ValueError("working-set relation capacity must be in [1, 32]")
        if not 1 <= int(retention_ticks) <= 65535:
            raise ValueError("working-set retention must be in [1, 65535]")
        if int(row_capacity) <= 0:
            raise ValueError("working-set row capacity must be positive")
        if not 0 <= int(objective_item_capacity) <= 32:
            raise ValueError("working-set objective-item capacity must be in [0, 32]")
        self.entity_capacity = int(entity_capacity)
        self.relation_capacity = int(relation_capacity)
        self.retention_ticks = int(retention_ticks)
        self.row_capacity = int(row_capacity)
        self.objective_item_capacity = int(objective_item_capacity)
        r, e, q = self.row_capacity, self.entity_capacity, self.relation_capacity
        self.occupied = np.zeros(r, dtype=bool)
        self.owner_entity_id = np.zeros(r, dtype=np.uint64)
        self.owner_subject_id = np.zeros(r, dtype=np.uint64)
        self.entity_id = np.zeros((r, e), dtype=np.uint64)
        self.subject_id = np.zeros((r, e), dtype=np.uint64)
        self.entity_observed = np.zeros((r, e), dtype=bool)
        self.entity_fact_present = np.zeros((r, e), dtype=bool)
        self.entity_energy_ratio = np.zeros((r, e), dtype=np.float32)
        self.entity_last_seen_tick = np.full((r, e), -1, dtype=np.int64)
        self.relation_event_id = np.zeros((r, q), dtype=np.uint64)
        self.relation_event_tick = np.full((r, q), -1, dtype=np.int64)
        self.relation_source_slot = np.full((r, q), -1, dtype=np.int16)
        self.relation_target_slot = np.full((r, q), -1, dtype=np.int16)
        self.candidate_result_valid = np.zeros((r, e), dtype=bool)
        self.candidate_result_feasible = np.zeros((r, e), dtype=bool)
        self.candidate_result_residual = np.zeros((r, e), dtype=np.float32)
        self.candidate_result_last_seen_tick = np.full((r, e), -1, dtype=np.int64)
        self.candidate_result_action_id = np.full((r, e), -1, dtype=np.int16)
        self.candidate_result_argument_coordinate = np.full(
            (r, e, SUBJECT_VM_CANDIDATE_RESULT_ARGUMENT_WIDTH), -1, dtype=np.int16
        )
        self.candidate_result_argument_value = np.zeros(
            (r, e, SUBJECT_VM_CANDIDATE_RESULT_ARGUMENT_WIDTH), dtype=np.float32
        )
        self.candidate_result_cognition_ordinal = np.zeros((r, e), dtype=np.int32)
        item_capacity = self.objective_item_capacity
        self.objective_item_valid = np.zeros((r, item_capacity), dtype=bool)
        self.objective_item_identity = np.zeros((r, item_capacity), dtype=np.uint64)
        self.objective_item_parent_identity = np.zeros(
            (r, item_capacity), dtype=np.uint64
        )
        self.objective_item_kind = np.zeros((r, item_capacity), dtype=np.int16)
        self.objective_item_relation_reference_slot = np.full(
            (r, item_capacity), -1, dtype=np.int16
        )
        self.objective_item_relation_event_id = np.zeros(
            (r, item_capacity), dtype=np.uint64
        )
        self.objective_item_target_entity_id = np.zeros(
            (r, item_capacity), dtype=np.uint64
        )
        self.objective_item_target_subject_id = np.zeros(
            (r, item_capacity), dtype=np.uint64
        )
        self.objective_item_feasible = np.zeros((r, item_capacity), dtype=bool)
        self.objective_item_residual = np.zeros((r, item_capacity), dtype=np.float32)
        self.objective_item_last_seen_tick = np.full(
            (r, item_capacity), -1, dtype=np.int64
        )
        self.objective_item_action_id = np.full((r, item_capacity), -1, dtype=np.int16)
        self.objective_item_argument_coordinate = np.full(
            (r, item_capacity, SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH),
            -1,
            dtype=np.int16,
        )
        self.objective_item_argument_value = np.zeros(
            (r, item_capacity, SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH),
            dtype=np.float32,
        )
        self.objective_item_cognition_ordinal = np.zeros(
            (r, item_capacity), dtype=np.int32
        )
        self.objective_item_emission_sequence = np.zeros(
            (r, item_capacity), dtype=np.uint64
        )
        self.objective_item_source_event_id = np.zeros(
            (r, item_capacity), dtype=np.uint64
        )
        self.objective_item_source_event_tick = np.full(
            (r, item_capacity), -1, dtype=np.int64
        )
        self.objective_item_source_kind = np.zeros(
            (r, item_capacity), dtype=np.int8
        )
        self.objective_item_feedback_valid = np.zeros((r, item_capacity), dtype=bool)
        self.objective_item_feedback_event_id = np.zeros(
            (r, item_capacity), dtype=np.uint64
        )
        self.objective_item_feedback_tick = np.full(
            (r, item_capacity), -1, dtype=np.int64
        )
        self.objective_item_feedback_success = np.zeros((r, item_capacity), dtype=bool)
        self.next_objective_item_identity = np.uint64(SUBJECT_VM_OBJECTIVE_ITEM_ID_START)
        self.next_objective_item_emission_sequence = np.uint64(1)
        self.accounting = SubjectVMEntityRelationWorkingSetAccounting()

    @staticmethod
    def snapshot_array_names() -> tuple[str, ...]:
        return (
            "occupied",
            "owner_entity_id",
            "owner_subject_id",
            "entity_id",
            "subject_id",
            "entity_observed",
            "entity_fact_present",
            "entity_energy_ratio",
            "entity_last_seen_tick",
            "relation_event_id",
            "relation_event_tick",
            "relation_source_slot",
            "relation_target_slot",
            "candidate_result_valid",
            "candidate_result_feasible",
            "candidate_result_residual",
            "candidate_result_last_seen_tick",
            "candidate_result_action_id",
            "candidate_result_argument_coordinate",
            "candidate_result_argument_value",
            "candidate_result_cognition_ordinal",
            "objective_item_valid",
            "objective_item_identity",
            "objective_item_parent_identity",
            "objective_item_kind",
            "objective_item_relation_reference_slot",
            "objective_item_relation_event_id",
            "objective_item_target_entity_id",
            "objective_item_target_subject_id",
            "objective_item_feasible",
            "objective_item_residual",
            "objective_item_last_seen_tick",
            "objective_item_action_id",
            "objective_item_argument_coordinate",
            "objective_item_argument_value",
            "objective_item_cognition_ordinal",
            "objective_item_emission_sequence",
            "objective_item_source_event_id",
            "objective_item_source_event_tick",
            "objective_item_source_kind",
            "objective_item_feedback_valid",
            "objective_item_feedback_event_id",
            "objective_item_feedback_tick",
            "objective_item_feedback_success",
        )

    def _rows(self, rows: np.ndarray) -> np.ndarray:
        normalized = np.asarray(rows, dtype=np.int32)
        if normalized.ndim != 1 or (
            normalized.size
            and (
                np.any(normalized < 0)
                or np.any(normalized >= self.row_capacity)
                or np.unique(normalized).size != normalized.size
            )
        ):
            raise ValueError("working-set rows must be unique in-capacity indices")
        return normalized

    def initialize_rows(
        self, rows: np.ndarray, entity_ids: np.ndarray, subject_ids: np.ndarray
    ) -> None:
        normalized = self._rows(rows)
        entities = np.asarray(entity_ids, dtype=np.uint64)
        subjects = np.asarray(subject_ids, dtype=np.uint64)
        if entities.shape != normalized.shape or subjects.shape != normalized.shape:
            raise ValueError("working-set owner identities must align with rows")
        if np.any(entities == 0) or np.any(subjects == 0):
            raise ValueError("working-set owner identities must be positive")
        self.clear_rows(normalized)
        self.occupied[normalized] = True
        self.owner_entity_id[normalized] = entities
        self.owner_subject_id[normalized] = subjects
        self.entity_id[normalized, 0] = entities
        self.subject_id[normalized, 0] = subjects

    def _clear_relation_slots(self, row: int, slots: np.ndarray) -> None:
        if slots.size == 0:
            return
        if self.objective_item_capacity:
            for relation_slot in np.asarray(slots, dtype=np.int32).tolist():
                bound_items = np.flatnonzero(
                    self.objective_item_valid[row]
                    & (
                        self.objective_item_relation_reference_slot[row]
                        == int(relation_slot)
                    )
                )
                if bound_items.size:
                    self.objective_item_relation_reference_slot[
                        row, bound_items
                    ] = -1
                    self.objective_item_relation_event_id[row, bound_items] = 0
                    self.accounting.objective_item_relation_drops += int(
                        bound_items.size
                    )
        self.relation_event_id[row, slots] = 0
        self.relation_event_tick[row, slots] = -1
        self.relation_source_slot[row, slots] = -1
        self.relation_target_slot[row, slots] = -1

    def _clear_entity_slot(self, row: int, slot: int) -> None:
        if slot == 0:
            raise ValueError("working-set owner slot cannot be cleared independently")
        linked = np.flatnonzero(
            (self.relation_source_slot[row] == slot)
            | (self.relation_target_slot[row] == slot)
        )
        self._clear_relation_slots(row, linked)
        self.entity_id[row, slot] = 0
        self.subject_id[row, slot] = 0
        self.entity_observed[row, slot] = False
        self.entity_fact_present[row, slot] = False
        self.entity_energy_ratio[row, slot] = 0.0
        self.entity_last_seen_tick[row, slot] = -1
        self._clear_candidate_result_slot(row, slot)

    def _clear_candidate_result_slot(self, row: int, slot: int) -> None:
        self.candidate_result_valid[row, slot] = False
        self.candidate_result_feasible[row, slot] = False
        self.candidate_result_residual[row, slot] = 0.0
        self.candidate_result_last_seen_tick[row, slot] = -1
        self.candidate_result_action_id[row, slot] = -1
        self.candidate_result_argument_coordinate[row, slot] = -1
        self.candidate_result_argument_value[row, slot] = 0.0
        self.candidate_result_cognition_ordinal[row, slot] = 0

    def _clear_objective_item_source_binding(self, row: int, slot: int) -> None:
        self.objective_item_source_event_id[row, slot] = 0
        self.objective_item_source_event_tick[row, slot] = -1
        self.objective_item_source_kind[row, slot] = (
            SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_NONE
        )

    def _clear_objective_item_slot(self, row: int, slot: int) -> None:
        """Clear one ObjectiveItem and its structural continuation sidecars."""

        self.objective_item_valid[row, slot] = False
        self.objective_item_identity[row, slot] = 0
        self.objective_item_parent_identity[row, slot] = 0
        self.objective_item_kind[row, slot] = 0
        self.objective_item_relation_reference_slot[row, slot] = -1
        self.objective_item_relation_event_id[row, slot] = 0
        self.objective_item_target_entity_id[row, slot] = 0
        self.objective_item_target_subject_id[row, slot] = 0
        self.objective_item_feasible[row, slot] = False
        self.objective_item_residual[row, slot] = 0.0
        self.objective_item_last_seen_tick[row, slot] = -1
        self.objective_item_action_id[row, slot] = -1
        self.objective_item_argument_coordinate[row, slot] = -1
        self.objective_item_argument_value[row, slot] = 0.0
        self.objective_item_cognition_ordinal[row, slot] = 0
        self.objective_item_emission_sequence[row, slot] = 0
        self._clear_objective_item_source_binding(row, slot)
        self.objective_item_feedback_valid[row, slot] = False
        self.objective_item_feedback_event_id[row, slot] = 0
        self.objective_item_feedback_tick[row, slot] = -1
        self.objective_item_feedback_success[row, slot] = False

    def _allocate_objective_item_identity(self) -> int:
        value = int(self.next_objective_item_identity)
        if value < SUBJECT_VM_OBJECTIVE_ITEM_ID_START or value >= (1 << 64) - 1:
            raise OverflowError("working-set objective-item identity capacity exhausted")
        self.next_objective_item_identity = np.uint64(value + 1)
        return value

    def _allocate_objective_item_sequence(self) -> int:
        value = int(self.next_objective_item_emission_sequence)
        if value <= 0 or value >= (1 << 64) - 1:
            raise OverflowError("working-set objective-item emission sequence exhausted")
        self.next_objective_item_emission_sequence = np.uint64(value + 1)
        return value

    def _objective_item_locations(self, item_id: int) -> list[tuple[int, int]]:
        if int(item_id) == 0 or self.objective_item_capacity == 0:
            return []
        matches = np.argwhere(
            self.objective_item_valid
            & (self.objective_item_identity == np.uint64(item_id))
        )
        return [(int(row), int(slot)) for row, slot in matches.tolist()]

    def _expire_objective_items(
        self, rows: np.ndarray, *, tick: int, live: dict[int, int]
    ) -> None:
        """Expire invalid ObjectiveItems and descendants without rebinding."""

        if self.objective_item_capacity == 0:
            return
        now = int(tick)
        for row_value in np.asarray(rows, dtype=np.int32).tolist():
            row = int(row_value)
            active = self.objective_item_valid[row].copy()
            changed = True
            while changed:
                changed = False
                for slot in np.flatnonzero(active).tolist():
                    target_id = int(self.objective_item_target_entity_id[row, slot])
                    target_subject = int(self.objective_item_target_subject_id[row, slot])
                    stale_target = target_id != 0 and live.get(target_id) != target_subject
                    age = now - int(self.objective_item_last_seen_tick[row, slot])
                    expired = age >= self.retention_ticks
                    parent_id = int(self.objective_item_parent_identity[row, slot])
                    parent_missing = parent_id != 0 and not any(
                        int(self.objective_item_identity[row, parent_slot]) == parent_id
                        for parent_slot in np.flatnonzero(active).tolist()
                    )
                    if stale_target or expired or parent_missing:
                        if expired:
                            self.accounting.objective_item_expired += 1
                        elif parent_missing:
                            self.accounting.objective_item_parent_drops += 1
                        else:
                            self.accounting.objective_item_drops += 1
                        self._clear_objective_item_slot(row, slot)
                        active[slot] = False
                        changed = True

    def invalidate_dead_objective_item_targets(
        self, dead_entity_ids: np.ndarray, dead_subject_ids: np.ndarray
    ) -> None:
        """Invalidate ObjectiveItems whose stable target died in this transaction.

        This is an event-driven lifecycle operation, not a refresh. It deliberately
        does not apply retention expiry or rebind identities. Direct dead-target
        items are removed first; descendants whose parent identity then disappears
        are removed in subsequent passes using the existing parent-drop accounting.
        """

        entities = np.asarray(dead_entity_ids, dtype=np.uint64)
        subjects = np.asarray(dead_subject_ids, dtype=np.uint64)
        if entities.ndim != 1 or subjects.ndim != 1 or entities.shape != subjects.shape:
            raise ValueError("working-set dead target identities must be aligned vectors")
        if entities.size == 0 or self.objective_item_capacity == 0:
            return
        if np.any(entities == 0) or np.any(subjects == 0):
            raise ValueError("working-set dead target identities must be positive")
        dead = set(zip(map(int, entities.tolist()), map(int, subjects.tolist()), strict=True))
        for row in np.flatnonzero(self.occupied).tolist():
            active = self.objective_item_valid[row].copy()
            direct = [
                int(slot)
                for slot in np.flatnonzero(active).tolist()
                if (
                    int(self.objective_item_target_entity_id[row, slot]),
                    int(self.objective_item_target_subject_id[row, slot]),
                )
                in dead
            ]
            for slot in direct:
                self._clear_objective_item_slot(row, slot)
                active[slot] = False
                self.accounting.objective_item_drops += 1

            changed = True
            while changed:
                changed = False
                active_ids = {
                    int(self.objective_item_identity[row, slot])
                    for slot in np.flatnonzero(active).tolist()
                }
                for slot in np.flatnonzero(active).tolist():
                    parent_id = int(self.objective_item_parent_identity[row, slot])
                    if parent_id != 0 and parent_id not in active_ids:
                        self._clear_objective_item_slot(row, int(slot))
                        active[slot] = False
                        self.accounting.objective_item_parent_drops += 1
                        changed = True

    def _clear_objective_item_tree(self, row: int, slot: int) -> int:
        """Clear an item and retained descendants; return descendants cleared."""

        if not bool(self.objective_item_valid[row, slot]):
            return 0
        pending = [int(self.objective_item_identity[row, slot])]
        cleared_descendants = 0
        self._clear_objective_item_slot(row, slot)
        while pending:
            parent_id = pending.pop(0)
            children = np.flatnonzero(
                self.objective_item_valid[row]
                & (self.objective_item_parent_identity[row] == np.uint64(parent_id))
            )
            for child_slot in children.tolist():
                child_id = int(self.objective_item_identity[row, child_slot])
                self._clear_objective_item_slot(row, int(child_slot))
                pending.append(child_id)
                cleared_descendants += 1
        return cleared_descendants

    def clear_rows(self, rows: np.ndarray) -> None:
        normalized = self._rows(rows)
        for name in self.snapshot_array_names():
            array = getattr(self, name)
            if name in {
                "entity_last_seen_tick",
                "relation_event_tick",
                "relation_source_slot",
                "relation_target_slot",
                "candidate_result_last_seen_tick",
                "objective_item_last_seen_tick",
                "objective_item_relation_reference_slot",
                "objective_item_feedback_tick",
                "objective_item_source_event_tick",
            }:
                array[normalized] = -1
            elif name in {
                "candidate_result_action_id",
                "candidate_result_argument_coordinate",
                "objective_item_action_id",
                "objective_item_argument_coordinate",
            }:
                array[normalized] = -1
            else:
                array[normalized] = 0

    def move_rows(self, source_rows: np.ndarray, destination_rows: np.ndarray) -> None:
        sources = self._rows(source_rows)
        destinations = self._rows(destination_rows)
        if sources.shape != destinations.shape:
            raise ValueError("working-set move rows must align")
        if np.intersect1d(sources, destinations).size:
            raise ValueError("working-set move source/destination rows must differ")
        if np.any(~self.occupied[sources]) or np.any(self.occupied[destinations]):
            raise ValueError("working-set move requires occupied sources and empty destinations")
        for name in self.snapshot_array_names():
            array = getattr(self, name)
            array[destinations] = array[sources]
        self.clear_rows(sources)

    @staticmethod
    def _live_identity_map(
        alive: np.ndarray, entity_ids: np.ndarray, subject_ids: np.ndarray
    ) -> dict[int, int]:
        live = np.flatnonzero(np.asarray(alive, dtype=bool))
        entities = np.asarray(entity_ids, dtype=np.uint64)
        subjects = np.asarray(subject_ids, dtype=np.uint64)
        if entities.shape != subjects.shape or entities.ndim != 1:
            raise ValueError("working-set world identities must be aligned vectors")
        if np.any(entities[live] == 0) or np.any(subjects[live] == 0):
            raise ValueError("working-set live identities must be positive")
        live_entities = entities[live]
        if np.unique(live_entities).size != live_entities.size:
            raise ValueError("working-set live entity identities must be unique")
        return {
            int(entities[row]): int(subjects[row])
            for row in live.tolist()
        }

    def _validate_owner_rows(
        self,
        rows: np.ndarray,
        owner_entity_ids: np.ndarray,
        owner_subject_ids: np.ndarray,
    ) -> None:
        if np.any(~self.occupied[rows]):
            raise ValueError("working-set refresh requires initialized rows")
        if not np.array_equal(self.owner_entity_id[rows], owner_entity_ids) or not np.array_equal(
            self.owner_subject_id[rows], owner_subject_ids
        ):
            raise ValueError("working-set owner identity is stale")

    def _expire_candidate_results(self, rows: np.ndarray, *, tick: int) -> None:
        now = int(tick)
        for row in np.asarray(rows, dtype=np.int32).tolist():
            valid = self.candidate_result_valid[row]
            expired = np.flatnonzero(
                valid
                & ((now - self.candidate_result_last_seen_tick[row]) >= self.retention_ticks)
            )
            for slot in expired.tolist():
                self._clear_candidate_result_slot(int(row), int(slot))
            self.accounting.candidate_result_expired += int(expired.size)

    def refresh_observations(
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
        normalized = self._rows(rows)
        owner_entities = np.asarray(owner_entity_ids, dtype=np.uint64)
        owner_subjects = np.asarray(owner_subject_ids, dtype=np.uint64)
        owner_energy = np.asarray(owner_energy_ratio, dtype=np.float32)
        candidates = np.asarray(observed_entity_ids, dtype=np.uint64)
        candidate_energy = np.asarray(observed_energy_ratio, dtype=np.float32)
        mask = np.asarray(observed_mask, dtype=bool)
        count = int(normalized.size)
        if owner_entities.shape != (count,) or owner_subjects.shape != (count,):
            raise ValueError("working-set refresh owner identities must align")
        if (
            owner_energy.shape != (count,)
            or np.any(~np.isfinite(owner_energy))
            or np.any(owner_energy < 0.0)
        ):
            raise ValueError(
                "working-set owner energy facts must align, be finite and non-negative"
            )
        if candidates.ndim != 2 or candidates.shape[0] != count:
            raise ValueError("working-set observed references must align with rows")
        if candidate_energy.shape != candidates.shape or mask.shape != candidates.shape:
            raise ValueError("working-set observed fact arrays must align")
        if np.any(~np.isfinite(candidate_energy)) or np.any(candidate_energy < 0.0):
            raise ValueError("working-set observed energy facts must be finite and non-negative")
        if np.any(mask & (candidates == 0)) or np.any(~mask & (candidates != 0)):
            raise ValueError("working-set observed identity mask is inconsistent")
        if np.any(candidate_energy[~mask] != 0.0):
            raise ValueError("working-set masked observations require zero facts")
        self._validate_owner_rows(
            normalized, owner_entities, owner_subjects
        )
        now = int(tick)
        if now < 0:
            raise ValueError("working-set tick must be non-negative")
        live = self._live_identity_map(alive, world_entity_ids, world_subject_ids)
        if not all(
            live.get(int(owner_id)) == int(owner_subject)
            for owner_id, owner_subject in zip(
                owner_entities.tolist(), owner_subjects.tolist()
            )
        ):
            raise ValueError("working-set owner is not live at refresh")

        self.entity_id[normalized, 0] = owner_entities
        self.subject_id[normalized, 0] = owner_subjects
        self.entity_observed[normalized, :] = False
        self.entity_observed[normalized, 0] = True
        self.entity_fact_present[normalized, 0] = True
        self.entity_energy_ratio[normalized, 0] = owner_energy
        self.entity_last_seen_tick[normalized, 0] = np.int64(now)

        external_rows = normalized[:, None]
        external_cols = np.arange(1, self.entity_capacity, dtype=np.int32)[None, :]
        ext_ids = self.entity_id[external_rows, external_cols]
        ext_subjects = self.subject_id[external_rows, external_cols]
        present_ext = ext_ids != 0
        live_subject_lookup = np.array(
            [live.get(int(value), -1) for value in ext_ids.ravel().tolist()],
            dtype=np.int64,
        ).reshape(ext_ids.shape)
        live_ok_ext = live_subject_lookup == ext_subjects.astype(np.int64)
        ages_ext = now - self.entity_last_seen_tick[external_rows, external_cols]
        dead_ext = present_ext & ~live_ok_ext
        expired_ext = present_ext & live_ok_ext & (ages_ext >= self.retention_ticks)
        cleared_ext = dead_ext | expired_ext

        if np.any(cleared_ext):
            for batch_index, row in enumerate(normalized.tolist()):
                hit_slots = external_cols[0][cleared_ext[batch_index]]
                for slot in hit_slots.tolist():
                    self._clear_entity_slot(row, int(slot))
            self.accounting.dead_or_remapped_references += int(dead_ext.sum())
            self.accounting.expired_references += int(expired_ext.sum())

        seen: set[int] = set()
        for batch_index, row in enumerate(normalized.tolist()):
            owner_id = int(owner_entities[batch_index])
            seen.clear()
            for candidate_slot in range(candidates.shape[1]):
                if not bool(mask[batch_index, candidate_slot]):
                    continue
                entity_id = int(candidates[batch_index, candidate_slot])
                if entity_id == owner_id or entity_id in seen:
                    continue
                seen.add(entity_id)
                subject_id = live.get(entity_id)
                if subject_id is None:
                    raise ValueError("working-set observation refers to a stale entity identity")
                existing = np.flatnonzero(self.entity_id[row] == np.uint64(entity_id))
                if existing.size:
                    slot = int(existing[0])
                else:
                    empty = np.flatnonzero(self.entity_id[row, 1:] == 0) + 1
                    if empty.size:
                        slot = int(empty[0])
                    else:
                        external = np.arange(1, self.entity_capacity, dtype=np.int32)
                        ages = self.entity_last_seen_tick[row, external]
                        slot = int(external[int(np.argmin(ages))])
                        self._clear_entity_slot(row, slot)
                        self.accounting.evicted_references += 1
                    self.entity_id[row, slot] = np.uint64(entity_id)
                    self.subject_id[row, slot] = np.uint64(subject_id)
                    self.accounting.inserted_references += 1
                self.entity_observed[row, slot] = True
                self.entity_fact_present[row, slot] = True
                self.entity_energy_ratio[row, slot] = np.float32(
                    candidate_energy[batch_index, candidate_slot]
                )
                self.entity_last_seen_tick[row, slot] = np.int64(now)
                self.accounting.observed_references += 1

            relation_present = self.relation_event_id[row] != 0
            expired_relations = np.flatnonzero(
                relation_present
                & ((now - self.relation_event_tick[row]) >= self.retention_ticks)
            )
            self._clear_relation_slots(row, expired_relations)

        self._expire_candidate_results(normalized, tick=now)
        self._expire_objective_items(normalized, tick=now, live=live)

        self.accounting.refresh_calls += 1
        self.accounting.refreshed_rows += count
        return self.view(normalized, tick=now)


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
        """Retain one provenance-resolved identity per row without inventing facts.

        This is the neutral seam used by a recalled event or relation endpoint.
        The reference is refreshed at the current cognition tick; any historical
        age remains on the relation/event provenance rather than being rewritten
        as a current objective observation.
        """

        normalized = self._rows(rows)
        references = np.asarray(entity_ids, dtype=np.uint64)
        reference_subjects = np.asarray(subject_ids, dtype=np.uint64)
        mask = np.asarray(present, dtype=bool)
        expected = (normalized.size,)
        if (
            references.shape != expected
            or reference_subjects.shape != expected
            or mask.shape != expected
        ):
            raise ValueError("working-set retained entity references must align")
        if np.any(mask & ((references == 0) | (reference_subjects == 0))):
            raise ValueError(
                "working-set retained entity reference requires stable identities"
            )
        if np.any(~mask & ((references != 0) | (reference_subjects != 0))):
            raise ValueError(
                "masked working-set retained entity reference must be empty"
            )
        if np.any(~self.occupied[normalized]):
            raise ValueError(
                "working-set retained entity reference requires initialized rows"
            )
        now = int(tick)
        if now < 0:
            raise ValueError("working-set retained entity tick must be non-negative")
        live = self._live_identity_map(
            alive, world_entity_ids, world_subject_ids
        )
        for index, row in enumerate(normalized.tolist()):
            owner_id = int(self.owner_entity_id[row])
            owner_subject = int(self.owner_subject_id[row])
            if live.get(owner_id) != owner_subject:
                raise ValueError(
                    "working-set retained entity owner is not live"
                )
            if not bool(mask[index]):
                continue
            entity_id = int(references[index])
            subject_id = int(reference_subjects[index])
            if live.get(entity_id) != subject_id:
                raise ValueError(
                    "working-set retained entity identity is stale or remapped"
                )
            if entity_id == owner_id:
                self.entity_last_seen_tick[row, 0] = np.int64(now)
                continue
            existing = np.flatnonzero(
                self.entity_id[row] == np.uint64(entity_id)
            )
            if existing.size:
                slot = int(existing[0])
            else:
                empty = np.flatnonzero(self.entity_id[row, 1:] == 0) + 1
                if empty.size:
                    slot = int(empty[0])
                else:
                    external = np.arange(1, self.entity_capacity, dtype=np.int32)
                    ages = self.entity_last_seen_tick[row, external]
                    slot = int(external[int(np.argmin(ages))])
                    self._clear_entity_slot(row, slot)
                    self.accounting.evicted_references += 1
                self.entity_id[row, slot] = np.uint64(entity_id)
                self.subject_id[row, slot] = np.uint64(subject_id)
                self.entity_observed[row, slot] = False
                self.entity_fact_present[row, slot] = False
                self.entity_energy_ratio[row, slot] = np.float32(0.0)
                self.accounting.inserted_references += 1
            self.entity_last_seen_tick[row, slot] = np.int64(now)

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
        """Retain graph-produced candidate targets as neutral references.

        Candidate target identity is a structural sidecar, not a winner or a
        relation label.  The candidate residual itself remains on the normal
        objective-feedback ingress; this route only lets a later activation
        address the same live target through the existing bounded entity
        working set.  Invalid/dead/remapped targets are dropped by the caller
        contract rather than rebound to the owner row.
        """

        normalized = self._rows(rows)
        targets = np.asarray(target_entity_ids, dtype=np.uint64)
        subjects = np.asarray(target_subject_ids, dtype=np.uint64)
        mask = np.asarray(present, dtype=bool)
        expected = (normalized.size,)
        if targets.shape != expected or subjects.shape != expected or mask.shape != expected:
            raise ValueError("working-set candidate references must align")
        if np.any(mask & ((targets == 0) | (subjects == 0))):
            raise ValueError("working-set candidate reference requires stable identities")
        if np.any(~mask & ((targets != 0) | (subjects != 0))):
            raise ValueError("masked working-set candidate reference must be empty")
        now = int(tick)
        if now < 0:
            raise ValueError("working-set candidate reference tick must be non-negative")
        live = self._live_identity_map(alive, world_entity_ids, world_subject_ids)
        for index, row in enumerate(normalized.tolist()):
            if not self.occupied[row]:
                raise ValueError("working-set candidate reference requires initialized owner row")
            owner_id = int(self.owner_entity_id[row])
            owner_subject = int(self.owner_subject_id[row])
            if live.get(owner_id) != owner_subject:
                raise ValueError("working-set candidate owner is stale")
            if not bool(mask[index]):
                continue
            target_id = int(targets[index])
            target_subject = int(subjects[index])
            if target_id == owner_id:
                # A self-reference adds no addressable information and must not
                # consume an external working-set slot.
                continue
            if live.get(target_id) != target_subject:
                self.accounting.candidate_reference_drops += 1
                continue
            existing = np.flatnonzero(self.entity_id[row] == np.uint64(target_id))
            if existing.size:
                slot = int(existing[0])
            else:
                empty = np.flatnonzero(self.entity_id[row, 1:] == 0) + 1
                if empty.size:
                    slot = int(empty[0])
                else:
                    external = np.arange(1, self.entity_capacity, dtype=np.int32)
                    ages = self.entity_last_seen_tick[row, external]
                    slot = int(external[int(np.argmin(ages))])
                    self._clear_entity_slot(row, slot)
                    self.accounting.evicted_references += 1
                self.entity_id[row, slot] = np.uint64(target_id)
                self.subject_id[row, slot] = np.uint64(target_subject)
                self.entity_observed[row, slot] = False
                self.entity_fact_present[row, slot] = False
                self.entity_energy_ratio[row, slot] = np.float32(0.0)
                self.accounting.inserted_references += 1
            self.entity_last_seen_tick[row, slot] = np.int64(now)
            self.accounting.candidate_reference_writes += 1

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
        """Retain neutral candidate facts by their existing entity address.

        This extends the bounded entity working set rather than creating a
        semantic Goal store.  One latest result may occupy each entity slot;
        duplicate slots in one emission batch are rejected, never ranked.
        ``residuals`` remain signed Objective-Facts and are not interpreted as
        value, reward, priority or completion.
        """

        normalized = self._rows(rows)
        present_values = np.asarray(present, dtype=bool)
        feasible_values = np.asarray(feasible, dtype=bool)
        residual_values = np.asarray(residuals, dtype=np.float32)
        actions = np.asarray(action_ids, dtype=np.int16)
        slots = np.asarray(entity_reference_slots, dtype=np.int16)
        target_ids = np.asarray(entity_reference_entity_ids, dtype=np.uint64)
        coordinates = np.asarray(argument_coordinates, dtype=np.int16)
        values = np.asarray(argument_values, dtype=np.float32)
        ordinals = np.asarray(cognition_ordinals, dtype=np.int32)
        count = int(normalized.size)
        if any(
            value.shape != (count,)
            for value in (
                present_values,
                feasible_values,
                residual_values,
                actions,
                slots,
                target_ids,
                ordinals,
            )
        ):
            raise ValueError("working-set candidate-result scalar arrays must align")
        expected_args = (count, SUBJECT_VM_CANDIDATE_RESULT_ARGUMENT_WIDTH)
        if coordinates.shape != expected_args or values.shape != expected_args:
            raise ValueError("working-set candidate-result arguments must use bounded width")
        if np.any(~np.isfinite(residual_values)) or np.any(~np.isfinite(values)):
            raise ValueError("working-set candidate-result values must be finite")
        if np.any(present_values & (actions < 0)) or np.any(
            present_values & (ordinals <= 0)
        ):
            raise ValueError("working-set candidate-result identity is invalid")
        if np.any(coordinates < -1) or np.any(values[coordinates < 0] != 0.0):
            raise ValueError("working-set candidate-result argument padding is invalid")
        now = int(tick)
        if now < 0:
            raise ValueError("working-set candidate-result tick must be non-negative")
        written_slots: set[tuple[int, int]] = set()
        for index, row_value in enumerate(normalized.tolist()):
            row = int(row_value)
            if not self.occupied[row]:
                raise ValueError("working-set candidate result requires initialized owner row")
            if not bool(present_values[index]):
                continue
            slot = int(slots[index])
            target_id = int(target_ids[index])
            if slot < 0:
                # Unbound candidates are owner-local (for example a
                # reproduction feasibility result) and use slot zero.
                slot = 0
                if target_id != 0:
                    self.accounting.candidate_result_drops += 1
                    continue
            elif slot >= self.entity_capacity or target_id == 0:
                self.accounting.candidate_result_drops += 1
                continue
            if self.entity_id[row, slot] == 0 or (
                slot == 0
                and target_id not in {0, int(self.owner_entity_id[row])}
            ) or (slot > 0 and int(self.entity_id[row, slot]) != target_id):
                self.accounting.candidate_result_drops += 1
                continue
            key = (row, slot)
            if key in written_slots:
                self.accounting.candidate_result_collisions += 1
                continue
            written_slots.add(key)
            self.candidate_result_valid[row, slot] = True
            self.candidate_result_feasible[row, slot] = bool(feasible_values[index])
            self.candidate_result_residual[row, slot] = np.float32(residual_values[index])
            self.candidate_result_last_seen_tick[row, slot] = np.int64(now)
            self.candidate_result_action_id[row, slot] = np.int16(actions[index])
            self.candidate_result_argument_coordinate[row, slot] = coordinates[index]
            self.candidate_result_argument_value[row, slot] = values[index]
            self.candidate_result_cognition_ordinal[row, slot] = np.int32(ordinals[index])
            self.accounting.candidate_result_writes += 1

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
        """Append or update generic neutral ObjectiveItems in emission order.

        ``item_ids == 0`` requests a new owner-issued identity.  A non-zero
        identity must already exist in the same owner row; the owner never
        accepts externally invented identities.  Structural fields are
        immutable after creation, while neutral feasibility/residual/timestamp
        facts may be updated by an exact continuation handle.  Invalid parent,
        target or expired references are dropped without rebinding.
        """

        normalized = self._rows(rows)
        count = int(normalized.size)
        assigned_item_ids = np.zeros(count, dtype=np.uint64)
        item_values = np.asarray(item_ids, dtype=np.uint64)
        parent_values = np.asarray(parent_item_ids, dtype=np.uint64)
        kind_values = np.asarray(item_kinds, dtype=np.int16)
        target_values = np.asarray(target_entity_ids, dtype=np.uint64)
        target_subject_values = np.asarray(target_subject_ids, dtype=np.uint64)
        present_values = np.asarray(present, dtype=bool)
        feasible_values = np.asarray(feasible, dtype=bool)
        residual_values = np.asarray(residuals, dtype=np.float32)
        action_values = np.asarray(action_ids, dtype=np.int16)
        coordinates = np.asarray(argument_coordinates, dtype=np.int16)
        values = np.asarray(argument_values, dtype=np.float32)
        ordinals = np.asarray(cognition_ordinals, dtype=np.int32)
        relation_slots = (
            np.full(count, -1, dtype=np.int16)
            if relation_reference_slots is None
            else np.asarray(relation_reference_slots, dtype=np.int16)
        )
        relation_ids = (
            np.zeros(count, dtype=np.uint64)
            if relation_reference_event_ids is None
            else np.asarray(relation_reference_event_ids, dtype=np.uint64)
        )
        scalar_values = (
            item_values,
            parent_values,
            kind_values,
            target_values,
            target_subject_values,
            present_values,
            feasible_values,
            residual_values,
            action_values,
            ordinals,
        )
        if any(np.asarray(value).shape != (count,) for value in scalar_values):
            raise ValueError("working-set objective-item scalar arrays must align")
        if relation_slots.shape != (count,) or relation_ids.shape != (count,):
            raise ValueError("working-set objective-item relation addresses must align")
        expected_args = (count, SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH)
        if coordinates.shape != expected_args or values.shape != expected_args:
            raise ValueError("working-set objective-item arguments must use bounded width")
        if np.any(~np.isfinite(residual_values)) or np.any(~np.isfinite(values)):
            raise ValueError("working-set objective-item values must be finite")
        if np.any(kind_values < 0):
            raise ValueError("working-set objective-item kinds must be non-negative")
        if np.any(action_values < -1) or np.any(ordinals < 0):
            raise ValueError("working-set objective-item structural identity is invalid")
        if np.any(coordinates < -1) or np.any(values[coordinates < 0] != 0.0):
            raise ValueError("working-set objective-item argument padding is invalid")
        if np.any((target_values == 0) != (target_subject_values == 0)):
            # This branch is only a cheap scalar guard; the per-row check below
            # provides the fail-closed accounting for invalid target entries.
            raise ValueError("working-set objective-item target identities must appear together")
        now = int(tick)
        if now < 0:
            raise ValueError("working-set objective-item tick must be non-negative")
        live = self._live_identity_map(alive, world_entity_ids, world_subject_ids)
        self._expire_objective_items(normalized, tick=now, live=live)
        if self.objective_item_capacity == 0:
            self.accounting.objective_item_drops += int(np.count_nonzero(present_values))
            return assigned_item_ids

        for index, row_value in enumerate(normalized.tolist()):
            row = int(row_value)
            if not self.occupied[row]:
                raise ValueError("working-set objective item requires initialized owner row")
            owner_id = int(self.owner_entity_id[row])
            owner_subject = int(self.owner_subject_id[row])
            if live.get(owner_id) != owner_subject:
                raise ValueError("working-set objective-item owner is stale")
            if not bool(present_values[index]):
                if any(
                    (
                        int(item_values[index]) != 0,
                        int(parent_values[index]) != 0,
                        int(kind_values[index]) != 0,
                        int(target_values[index]) != 0,
                        int(target_subject_values[index]) != 0,
                        bool(feasible_values[index]),
                        float(residual_values[index]) != 0.0,
                        int(action_values[index]) != -1,
                        int(ordinals[index]) != 0,
                        bool(np.any(coordinates[index] >= 0)),
                        bool(np.any(values[index] != 0.0)),
                        int(relation_slots[index]) != -1,
                        int(relation_ids[index]) != 0,
                    )
                ):
                    raise ValueError("masked objective-item emission must be structurally empty")
                continue

            item_id = int(item_values[index])
            parent_id = int(parent_values[index])
            target_id = int(target_values[index])
            target_subject = int(target_subject_values[index])
            relation_slot = int(relation_slots[index])
            relation_id = int(relation_ids[index])
            relation_bound = (
                0 <= relation_slot < self.relation_capacity
                and relation_id != 0
                and int(self.relation_event_id[row, relation_slot]) == relation_id
            )
            if not relation_bound:
                if relation_slot != -1 or relation_id != 0:
                    self.accounting.objective_item_relation_drops += 1
                relation_slot = -1
                relation_id = 0
            if target_id == 0 or target_subject == 0:
                if target_id != 0 or target_subject != 0:
                    self.accounting.objective_item_drops += 1
                    continue
            elif live.get(target_id) != target_subject:
                self.accounting.objective_item_drops += 1
                continue

            locations = self._objective_item_locations(item_id)
            if item_id != 0:
                if len(locations) != 1 or locations[0][0] != row:
                    # An identity cannot be rebound across rows or created by
                    # the caller; both cases fail closed.
                    self.accounting.objective_item_drops += 1
                    continue
                slot = locations[0][1]
                existing_parent = int(self.objective_item_parent_identity[row, slot])
                existing_kind = int(self.objective_item_kind[row, slot])
                existing_target = int(self.objective_item_target_entity_id[row, slot])
                existing_target_subject = int(
                    self.objective_item_target_subject_id[row, slot]
                )
                existing_relation_slot = int(
                    self.objective_item_relation_reference_slot[row, slot]
                )
                existing_relation_id = int(
                    self.objective_item_relation_event_id[row, slot]
                )
                existing_action = int(self.objective_item_action_id[row, slot])
                existing_ordinal = int(self.objective_item_cognition_ordinal[row, slot])
                if (
                    parent_id != existing_parent
                    or int(kind_values[index]) != existing_kind
                    or relation_slot != existing_relation_slot
                    or relation_id != existing_relation_id
                    or target_id != existing_target
                    or target_subject != existing_target_subject
                    or int(action_values[index]) != existing_action
                    or int(ordinals[index]) != existing_ordinal
                    or not np.array_equal(
                        coordinates[index], self.objective_item_argument_coordinate[row, slot]
                    )
                    or not np.array_equal(
                        values[index], self.objective_item_argument_value[row, slot]
                    )
                ):
                    self.accounting.objective_item_drops += 1
                    continue
                if (
                    int(self.objective_item_source_event_id[row, slot]) != 0
                    and int(self.objective_item_source_event_tick[row, slot]) != now
                ):
                    # An exact source event belongs to the item write tick.  A
                    # later continuation refresh must not leave the old event
                    # looking like the source of the refreshed item.
                    self._clear_objective_item_source_binding(row, slot)
                    self.accounting.objective_item_source_drops += 1
                self.objective_item_feasible[row, slot] = bool(feasible_values[index])
                self.objective_item_residual[row, slot] = np.float32(residual_values[index])
                self.objective_item_last_seen_tick[row, slot] = np.int64(now)
                assigned_item_ids[index] = np.uint64(item_id)
                self.accounting.objective_item_updates += 1
                continue

            if parent_id != 0:
                parent_locations = self._objective_item_locations(parent_id)
                if len(parent_locations) != 1 or parent_locations[0][0] != row:
                    self.accounting.objective_item_parent_drops += 1
                    continue
            empty = np.flatnonzero(~self.objective_item_valid[row])
            if empty.size == 0:
                active_slots = np.flatnonzero(self.objective_item_valid[row])
                oldest_sequence = np.min(
                    self.objective_item_emission_sequence[row, active_slots]
                )
                oldest = active_slots[
                    self.objective_item_emission_sequence[row, active_slots]
                    == oldest_sequence
                ]
                slot = int(oldest[0])
                self.accounting.objective_item_evictions += 1
                self._clear_objective_item_tree(row, slot)
                # Parent eviction can invalidate the requested continuation;
                # do not silently attach the new item to a different parent.
                if parent_id != 0 and not self._objective_item_locations(parent_id):
                    self.accounting.objective_item_parent_drops += 1
                    continue
            else:
                slot = int(empty[0])

            new_id = self._allocate_objective_item_identity()
            sequence = self._allocate_objective_item_sequence()
            self.objective_item_valid[row, slot] = True
            self.objective_item_identity[row, slot] = np.uint64(new_id)
            self.objective_item_parent_identity[row, slot] = np.uint64(parent_id)
            self.objective_item_kind[row, slot] = np.int16(kind_values[index])
            self.objective_item_relation_reference_slot[row, slot] = np.int16(
                relation_slot
            )
            self.objective_item_relation_event_id[row, slot] = np.uint64(relation_id)
            self.objective_item_target_entity_id[row, slot] = np.uint64(target_id)
            self.objective_item_target_subject_id[row, slot] = np.uint64(target_subject)
            self.objective_item_feasible[row, slot] = bool(feasible_values[index])
            self.objective_item_residual[row, slot] = np.float32(residual_values[index])
            self.objective_item_last_seen_tick[row, slot] = np.int64(now)
            self.objective_item_action_id[row, slot] = np.int16(action_values[index])
            self.objective_item_argument_coordinate[row, slot] = coordinates[index]
            self.objective_item_argument_value[row, slot] = values[index]
            self.objective_item_cognition_ordinal[row, slot] = np.int32(ordinals[index])
            self.objective_item_emission_sequence[row, slot] = np.uint64(sequence)
            assigned_item_ids[index] = np.uint64(new_id)
            self.accounting.objective_item_writes += 1

        return assigned_item_ids

    def bind_objective_item_sources(
        self,
        *,
        rows: np.ndarray,
        item_ids: np.ndarray,
        event_ids: np.ndarray,
        event_ticks: np.ndarray,
        source_kinds: np.ndarray,
    ) -> np.ndarray:
        """Bind exact committed ThoughtEvent identities to owner-issued items.

        This is the second phase of the generic source carrier.  The caller
        must supply identities returned by the existing owners; this method
        never creates an item, searches by ordinal, or chooses a nearby event.
        """

        normalized = self._rows(rows)
        count = int(normalized.size)
        item_values = np.asarray(item_ids, dtype=np.uint64)
        event_values = np.asarray(event_ids, dtype=np.uint64)
        tick_values = np.asarray(event_ticks, dtype=np.int64)
        kind_values = np.asarray(source_kinds, dtype=np.int8)
        if any(
            value.shape != (count,)
            for value in (item_values, event_values, tick_values, kind_values)
        ):
            raise ValueError("working-set objective-item source arrays must align")
        bound = np.zeros(count, dtype=bool)
        if self.objective_item_capacity == 0:
            self.accounting.objective_item_source_drops += int(
                np.count_nonzero(item_values | event_values)
            )
            return bound
        valid_kinds = {
            int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_INTERNAL),
            int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL),
        }
        seen_item_ids: set[int] = set()
        seen_event_ids: set[int] = set()
        for index, row_value in enumerate(normalized.tolist()):
            row = int(row_value)
            item_id = int(item_values[index])
            event_id = int(event_values[index])
            source_tick = int(tick_values[index])
            source_kind = int(kind_values[index])
            if item_id == 0 and event_id == 0:
                if source_tick != -1 or source_kind != int(
                    SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_NONE
                ):
                    self.accounting.objective_item_source_drops += 1
                continue
            if item_id == 0 or event_id == 0 or source_tick < 0 or source_kind not in valid_kinds:
                self.accounting.objective_item_source_drops += 1
                continue
            if item_id in seen_item_ids or event_id in seen_event_ids:
                self.accounting.objective_item_source_drops += 1
                continue
            seen_item_ids.add(item_id)
            seen_event_ids.add(event_id)
            bound_event_slots = np.flatnonzero(
                self.objective_item_valid[row]
                & (self.objective_item_source_event_id[row] == np.uint64(event_id))
            )
            if bound_event_slots.size:
                if bound_event_slots.size != 1 or int(
                    self.objective_item_identity[row, int(bound_event_slots[0])]
                ) != item_id:
                    # An event identity is exact within its owner row.  Do not
                    # let a second item alias it, even across separate calls.
                    self.accounting.objective_item_source_drops += 1
                    continue
            locations = self._objective_item_locations(item_id)
            if len(locations) != 1 or locations[0][0] != row:
                self.accounting.objective_item_source_drops += 1
                continue
            slot = int(locations[0][1])
            if int(self.objective_item_last_seen_tick[row, slot]) != source_tick:
                self.accounting.objective_item_source_drops += 1
                continue
            existing_id = int(self.objective_item_source_event_id[row, slot])
            existing_tick = int(self.objective_item_source_event_tick[row, slot])
            existing_kind = int(self.objective_item_source_kind[row, slot])
            if existing_id != 0:
                if (
                    existing_id == event_id
                    and existing_tick == source_tick
                    and existing_kind == source_kind
                ):
                    bound[index] = True
                else:
                    self.accounting.objective_item_source_drops += 1
                continue
            self.objective_item_source_event_id[row, slot] = np.uint64(event_id)
            self.objective_item_source_event_tick[row, slot] = np.int64(source_tick)
            self.objective_item_source_kind[row, slot] = np.int8(source_kind)
            self.accounting.objective_item_source_writes += 1
            bound[index] = True
        return bound

    def reconcile_objective_item_sources(
        self,
        rows: np.ndarray,
        *,
        valid_event_ids_by_row: dict[int, np.ndarray | set[int]],
    ) -> int:
        """Clear source sidecars whose exact event is no longer retained."""

        normalized = self._rows(rows)
        cleared = 0
        if self.objective_item_capacity == 0:
            return cleared
        for row_value in normalized.tolist():
            row = int(row_value)
            valid_ids = {
                int(value)
                for value in valid_event_ids_by_row.get(row, ())
                if int(value) != 0
            }
            source_slots = np.flatnonzero(
                self.objective_item_valid[row]
                & (self.objective_item_source_event_id[row] != 0)
            )
            for slot in source_slots.tolist():
                if int(self.objective_item_source_event_id[row, slot]) in valid_ids:
                    continue
                self._clear_objective_item_source_binding(row, int(slot))
                self.accounting.objective_item_source_drops += 1
                cleared += 1
        return cleared

    def record_objective_item_feedback(
        self,
        *,
        rows: np.ndarray,
        parent_item_ids: np.ndarray,
        event_ids: np.ndarray,
        success: np.ndarray,
        tick: int,
    ) -> None:
        """Attach one ordinary world outcome to an existing ObjectiveItem.

        The parent item is an exact structural handle supplied by the
        candidate route.  This method never creates an item, rebinds it to a
        different row, or interprets success as value.  A same-tick later
        emission may refresh the factual context; older/future identities fail
        closed.
        """

        normalized = self._rows(rows)
        parent_values = np.asarray(parent_item_ids, dtype=np.uint64)
        event_values = np.asarray(event_ids, dtype=np.uint64)
        success_values = np.asarray(success, dtype=bool)
        count = int(normalized.size)
        if any(value.shape != (count,) for value in (parent_values, event_values, success_values)):
            raise ValueError("working-set objective-item feedback arrays must align")
        now = int(tick)
        if now < 0:
            raise ValueError("working-set objective-item feedback tick must be non-negative")
        if self.objective_item_capacity == 0:
            self.accounting.objective_item_feedback_drops += int(
                np.count_nonzero(parent_values)
            )
            return
        for index, row_value in enumerate(normalized.tolist()):
            parent_id = int(parent_values[index])
            event_id = int(event_values[index])
            if parent_id == 0:
                continue
            if event_id == 0 or not bool(self.occupied[int(row_value)]):
                self.accounting.objective_item_feedback_drops += 1
                continue
            locations = self._objective_item_locations(parent_id)
            if len(locations) != 1 or locations[0][0] != int(row_value):
                self.accounting.objective_item_feedback_drops += 1
                continue
            row, slot = locations[0]
            if now < int(self.objective_item_last_seen_tick[row, slot]):
                self.accounting.objective_item_feedback_drops += 1
                continue
            previous_tick = int(self.objective_item_feedback_tick[row, slot])
            if previous_tick > now:
                self.accounting.objective_item_feedback_drops += 1
                continue
            self.objective_item_feedback_valid[row, slot] = True
            self.objective_item_feedback_event_id[row, slot] = np.uint64(event_id)
            self.objective_item_feedback_tick[row, slot] = np.int64(now)
            self.objective_item_feedback_success[row, slot] = bool(success_values[index])
            self.accounting.objective_item_feedback_writes += 1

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
        """Record explicit provenance-bound relations; no endpoint is inferred."""

        normalized = self._rows(rows)
        event_values = np.asarray(event_ids, dtype=np.uint64)
        event_tick_values = np.asarray(event_ticks, dtype=np.int64)
        source_values = np.asarray(source_entity_ids, dtype=np.uint64)
        target_values = np.asarray(target_entity_ids, dtype=np.uint64)
        mask = np.asarray(present, dtype=bool)
        expected = (normalized.size,)
        if any(
            value.shape != expected
            for value in (
                event_values,
                event_tick_values,
                source_values,
                target_values,
                mask,
            )
        ):
            raise ValueError("working-set relation reference arrays must align")
        now = int(tick)
        if now < 0:
            raise ValueError("working-set relation tick must be non-negative")
        for index, row in enumerate(normalized.tolist()):
            if not bool(self.occupied[row]):
                raise ValueError(
                    "working-set relation reference requires an initialized owner row"
                )
            if not mask[index]:
                if any(
                    int(value[index]) != neutral
                    for value, neutral in (
                        (event_values, 0),
                        (event_tick_values, -1),
                        (source_values, 0),
                        (target_values, 0),
                    )
                ):
                    raise ValueError("masked relation reference must be structurally empty")
                continue
            event_id = int(event_values[index])
            event_tick = int(event_tick_values[index])
            source_id = int(source_values[index])
            target_id = int(target_values[index])
            if event_id <= 0 or source_id <= 0 or target_id <= 0 or source_id == target_id:
                raise ValueError("working-set relation requires positive distinct identities")
            if event_tick < 0 or event_tick > now:
                raise ValueError("working-set relation provenance tick is invalid")
            source = np.flatnonzero(self.entity_id[row] == np.uint64(source_id))
            target = np.flatnonzero(self.entity_id[row] == np.uint64(target_id))
            if source.size != 1 or target.size != 1:
                self.accounting.relation_drops += 1
                continue
            existing = np.flatnonzero(
                self.relation_event_id[row] == np.uint64(event_id)
            )
            if existing.size:
                slot = int(existing[0])
                if (
                    int(self.relation_event_tick[row, slot]) != event_tick
                    or int(self.relation_source_slot[row, slot]) != int(source[0])
                    or int(self.relation_target_slot[row, slot]) != int(target[0])
                ):
                    raise ValueError(
                        "working-set relation event provenance cannot be rebound"
                    )
            else:
                empty = np.flatnonzero(self.relation_event_id[row] == 0)
                if empty.size:
                    slot = int(empty[0])
                else:
                    oldest_tick = np.min(self.relation_event_tick[row])
                    oldest = np.flatnonzero(
                        self.relation_event_tick[row] == oldest_tick
                    )
                    oldest_ids = self.relation_event_id[row, oldest]
                    slot = int(oldest[int(np.argmin(oldest_ids))])
                    self.accounting.relation_evictions += 1
                    self._clear_relation_slots(row, np.asarray([slot], dtype=np.int32))
            self.relation_event_id[row, slot] = np.uint64(event_id)
            self.relation_event_tick[row, slot] = np.int64(event_tick)
            self.relation_source_slot[row, slot] = np.int16(source[0])
            self.relation_target_slot[row, slot] = np.int16(target[0])
            self.accounting.relation_writes += 1

    def view(
        self, rows: np.ndarray, *, tick: int
    ) -> SubjectVMEntityRelationWorkingSetView:
        normalized = self._rows(rows)
        if np.any(~self.occupied[normalized]):
            raise ValueError("working-set view requires initialized rows")
        return SubjectVMEntityRelationWorkingSetView(
            tick=int(tick),
            rows=normalized.copy(),
            owner_entity_ids=self.owner_entity_id[normalized].copy(),
            owner_subject_ids=self.owner_subject_id[normalized].copy(),
            entity_ids=self.entity_id[normalized].copy(),
            subject_ids=self.subject_id[normalized].copy(),
            entity_observed=self.entity_observed[normalized].copy(),
            entity_fact_present=self.entity_fact_present[normalized].copy(),
            entity_energy_ratio=self.entity_energy_ratio[normalized].copy(),
            entity_last_seen_ticks=self.entity_last_seen_tick[normalized].copy(),
            relation_event_ids=self.relation_event_id[normalized].copy(),
            relation_event_ticks=self.relation_event_tick[normalized].copy(),
            relation_source_slots=self.relation_source_slot[normalized].copy(),
            relation_target_slots=self.relation_target_slot[normalized].copy(),
            candidate_result_valid=self.candidate_result_valid[normalized].copy(),
            candidate_result_feasible=self.candidate_result_feasible[normalized].copy(),
            candidate_result_residual=self.candidate_result_residual[normalized].copy(),
            candidate_result_last_seen_ticks=self.candidate_result_last_seen_tick[normalized].copy(),
            candidate_result_action_ids=self.candidate_result_action_id[normalized].copy(),
            candidate_result_argument_coordinates=self.candidate_result_argument_coordinate[
                normalized
            ].copy(),
            candidate_result_argument_values=self.candidate_result_argument_value[
                normalized
            ].copy(),
            candidate_result_cognition_ordinals=self.candidate_result_cognition_ordinal[
                normalized
            ].copy(),
            objective_item_valid=self.objective_item_valid[normalized].copy(),
            objective_item_identity=self.objective_item_identity[normalized].copy(),
            objective_item_parent_identity=self.objective_item_parent_identity[
                normalized
            ].copy(),
            objective_item_kind=self.objective_item_kind[normalized].copy(),
            objective_item_relation_reference_slots=self.objective_item_relation_reference_slot[
                normalized
            ].copy(),
            objective_item_relation_event_ids=self.objective_item_relation_event_id[
                normalized
            ].copy(),
            objective_item_target_entity_ids=self.objective_item_target_entity_id[
                normalized
            ].copy(),
            objective_item_target_subject_ids=self.objective_item_target_subject_id[
                normalized
            ].copy(),
            objective_item_feasible=self.objective_item_feasible[normalized].copy(),
            objective_item_residual=self.objective_item_residual[normalized].copy(),
            objective_item_last_seen_ticks=self.objective_item_last_seen_tick[
                normalized
            ].copy(),
            objective_item_action_ids=self.objective_item_action_id[normalized].copy(),
            objective_item_argument_coordinates=self.objective_item_argument_coordinate[
                normalized
            ].copy(),
            objective_item_argument_values=self.objective_item_argument_value[
                normalized
            ].copy(),
            objective_item_cognition_ordinals=self.objective_item_cognition_ordinal[
                normalized
            ].copy(),
            objective_item_emission_sequences=self.objective_item_emission_sequence[
                normalized
            ].copy(),
            objective_item_source_event_ids=self.objective_item_source_event_id[
                normalized
            ].copy(),
            objective_item_source_event_ticks=self.objective_item_source_event_tick[
                normalized
            ].copy(),
            objective_item_source_kinds=self.objective_item_source_kind[normalized].copy(),
            objective_item_feedback_valid=self.objective_item_feedback_valid[
                normalized
            ].copy(),
            objective_item_feedback_event_ids=self.objective_item_feedback_event_id[
                normalized
            ].copy(),
            objective_item_feedback_ticks=self.objective_item_feedback_tick[
                normalized
            ].copy(),
            objective_item_feedback_success=self.objective_item_feedback_success[
                normalized
            ].copy(),
            retention_ticks=self.retention_ticks,
        ).normalized()

    def validate_owners(
        self, alive: np.ndarray, entity_ids: np.ndarray, subject_ids: np.ndarray
    ) -> None:
        live = np.asarray(alive, dtype=bool)
        entities = np.asarray(entity_ids, dtype=np.uint64)
        subjects = np.asarray(subject_ids, dtype=np.uint64)
        if live.shape != (self.row_capacity,) or entities.shape != live.shape or subjects.shape != live.shape:
            raise ValueError("working-set owner validation world arrays mismatch")
        if not np.array_equal(self.occupied, live):
            raise ValueError("working-set occupancy is stale")
        if not np.array_equal(self.owner_entity_id[live], entities[live]) or not np.array_equal(
            self.owner_subject_id[live], subjects[live]
        ):
            raise ValueError("working-set stable owner identity is stale")
        if self.objective_item_capacity:
            live_map = self._live_identity_map(live, entities, subjects)
            active = np.argwhere(self.objective_item_valid)
            for row, slot in active.tolist():
                target = int(self.objective_item_target_entity_id[row, slot])
                target_subject = int(self.objective_item_target_subject_id[row, slot])
                if target != 0 and live_map.get(target) != target_subject:
                    raise ValueError("working-set objective-item target identity is stale")
                parent = int(self.objective_item_parent_identity[row, slot])
                if parent != 0 and not any(
                    int(value) == parent
                    for value in self.objective_item_identity[row][
                        self.objective_item_valid[row]
                    ].tolist()
                ):
                    raise ValueError("working-set objective-item parent identity is stale")
                source_id = int(self.objective_item_source_event_id[row, slot])
                source_tick = int(self.objective_item_source_event_tick[row, slot])
                source_kind = int(self.objective_item_source_kind[row, slot])
                if source_id == 0:
                    if source_tick != -1 or source_kind != int(
                        SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_NONE
                    ):
                        raise ValueError(
                            "working-set objective-item source binding is not empty"
                        )
                elif (
                    source_tick < 0
                    or source_tick != int(self.objective_item_last_seen_tick[row, slot])
                    or source_kind
                    not in {
                        int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_INTERNAL),
                        int(SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL),
                    }
                ):
                    raise ValueError(
                        "working-set objective-item source binding is invalid"
                    )
                relation_slot = int(
                    self.objective_item_relation_reference_slot[row, slot]
                )
                relation_id = int(self.objective_item_relation_event_id[row, slot])
                if relation_slot < 0:
                    if relation_slot != -1 or relation_id != 0:
                        raise ValueError(
                            "working-set objective-item relation identity is invalid"
                        )
                elif (
                    relation_slot >= self.relation_capacity
                    or relation_id == 0
                    or int(self.relation_event_id[row, relation_slot]) != relation_id
                ):
                    raise ValueError(
                        "working-set objective-item relation identity is stale"
                    )
                feedback_valid = bool(self.objective_item_feedback_valid[row, slot])
                feedback_event = int(self.objective_item_feedback_event_id[row, slot])
                feedback_tick = int(self.objective_item_feedback_tick[row, slot])
                if feedback_valid != (feedback_event != 0):
                    raise ValueError("working-set objective-item feedback identity is invalid")
                if feedback_valid and (
                    feedback_tick < int(self.objective_item_last_seen_tick[row, slot])
                    or feedback_tick < 0
                ):
                    raise ValueError("working-set objective-item feedback tick is stale")

    def snapshot_state(self) -> dict[str, Any]:
        return {
            "schema": ENTITY_RELATION_WORKING_SET_SCHEMA,
            "entity_capacity": self.entity_capacity,
            "relation_capacity": self.relation_capacity,
            "retention_ticks": self.retention_ticks,
            "row_capacity": self.row_capacity,
            "objective_item_capacity": self.objective_item_capacity,
            "next_objective_item_identity": int(self.next_objective_item_identity),
            "next_objective_item_emission_sequence": int(
                self.next_objective_item_emission_sequence
            ),
            "arrays": {
                name: getattr(self, name).copy()
                for name in self.snapshot_array_names()
            },
            "accounting": asdict(self.accounting),
        }

    @classmethod
    def from_snapshot(
        cls, payload: dict[str, Any]
    ) -> "SubjectVMEntityRelationWorkingSetOwner":
        schema = payload.get("schema")
        if schema != ENTITY_RELATION_WORKING_SET_SCHEMA:
            raise ValueError("unsupported entity/relation working-set snapshot schema")
        owner = cls(
            entity_capacity=int(payload["entity_capacity"]),
            relation_capacity=int(payload["relation_capacity"]),
            retention_ticks=int(payload["retention_ticks"]),
            row_capacity=int(payload["row_capacity"]),
            objective_item_capacity=int(payload.get("objective_item_capacity", 0)),
        )
        arrays = payload.get("arrays")
        if not isinstance(arrays, dict):
            raise ValueError("working-set snapshot arrays must be an object")
        base_names = {
            "occupied",
            "owner_entity_id",
            "owner_subject_id",
            "entity_id",
            "subject_id",
            "entity_observed",
            "entity_fact_present",
            "entity_energy_ratio",
            "entity_last_seen_tick",
            "relation_event_id",
            "relation_event_tick",
            "relation_source_slot",
            "relation_target_slot",
        }
        objective_names = {
            name
            for name in owner.snapshot_array_names()
            if name.startswith("objective_item_")
            and not name.startswith("objective_item_feedback_")
        }
        optional_objective_names = {
            "objective_item_relation_reference_slot",
            "objective_item_relation_event_id",
            "objective_item_source_event_id",
            "objective_item_source_event_tick",
            "objective_item_source_kind",
        }
        required_objective_names = objective_names - optional_objective_names
        if owner.objective_item_capacity > 0 and not required_objective_names.issubset(arrays):
            missing = sorted(required_objective_names - set(arrays))
            raise ValueError(
                f"working-set snapshot missing objective-item arrays: {missing}"
            )
        for name in owner.snapshot_array_names():
            if name not in arrays and name in base_names:
                raise ValueError(f"working-set snapshot missing array {name!r}")
            if name not in arrays:
                # Older v1 snapshots predate candidate-result persistence and
                # the optional world-feedback context.  Those sidecars are
                # intentionally restored empty.
                continue
            target = getattr(owner, name)
            value = np.asarray(arrays[name], dtype=target.dtype)
            if value.shape != target.shape:
                raise ValueError(f"working-set snapshot array {name!r} shape mismatch")
            target[:] = value
        accounting_raw = payload.get("accounting", {})
        owner.accounting = SubjectVMEntityRelationWorkingSetAccounting(
            **{
                key: int(accounting_raw.get(key, default))
                for key, default in asdict(
                    SubjectVMEntityRelationWorkingSetAccounting()
                ).items()
            }
        )
        owner.next_objective_item_identity = np.uint64(
            int(payload.get("next_objective_item_identity", SUBJECT_VM_OBJECTIVE_ITEM_ID_START))
        )
        owner.next_objective_item_emission_sequence = np.uint64(
            int(payload.get("next_objective_item_emission_sequence", 1))
        )
        if int(owner.next_objective_item_identity) < SUBJECT_VM_OBJECTIVE_ITEM_ID_START or int(
            owner.next_objective_item_emission_sequence
        ) <= 0:
            raise ValueError("working-set objective-item allocator state is invalid")
        return owner

    def clone(self) -> "SubjectVMEntityRelationWorkingSetOwner":
        return type(self).from_snapshot(self.snapshot_state())

    def diagnostics(self) -> dict[str, Any]:
        return {
            "schema": ENTITY_RELATION_WORKING_SET_SCHEMA,
            "entity_capacity": self.entity_capacity,
            "relation_capacity": self.relation_capacity,
            "retention_ticks": self.retention_ticks,
            "occupied_rows": int(np.count_nonzero(self.occupied)),
            "retained_entity_references": int(np.count_nonzero(self.entity_id)),
            "retained_relation_references": int(
                np.count_nonzero(self.relation_event_id)
            ),
            "retained_candidate_results": int(
                np.count_nonzero(self.candidate_result_valid)
            ),
            "retained_objective_items": int(
                np.count_nonzero(self.objective_item_valid)
            ),
            "retained_objective_item_sources": int(
                np.count_nonzero(self.objective_item_source_event_id)
            ),
            "retained_objective_item_feedback": int(
                np.count_nonzero(self.objective_item_feedback_valid)
            ),
            "objective_item_capacity": self.objective_item_capacity,
            "objective_item_feedback_context": "schema-gated",
            "objective_item_emission_order": True,
            "stable_ids_in_neural_features": False,
            "adapter_candidate_ranking": False,
            "candidate_result_comparison": False,
            "accounting": asdict(self.accounting),
        }


def bind_operation_references(
    operation: SubjectVMCognitionOperationBatch,
    view: SubjectVMEntityRelationWorkingSetView,
    *,
    activation_cfg: SubjectVMActivationConfig,
    accounting: SubjectVMEntityRelationWorkingSetAccounting | None = None,
) -> SubjectVMCognitionOperationBatch:
    """Resolve exact-one graph structural emissions without ranking a winner."""

    normalized_view = view.normalized()
    normalized = operation.normalized(
        row_count=normalized_view.row_count,
        token_width=int(np.asarray(operation.operation_tokens).shape[1]),
    )
    if not np.array_equal(normalized.rows, normalized_view.rows):
        raise ValueError("cognition operation and working-set rows drifted")
    entity_ports = np.asarray(
        activation_cfg.entity_reference_token_ports, dtype=np.int32
    )
    relation_ports = np.asarray(
        activation_cfg.relation_reference_token_ports, dtype=np.int32
    )
    item_ports = np.asarray(
        activation_cfg.objective_item_reference_token_ports, dtype=np.int32
    )
    tokens = np.asarray(normalized.operation_tokens, dtype=np.float32)
    if entity_ports.shape != (normalized_view.entity_capacity,) or relation_ports.shape != (
        normalized_view.relation_capacity,
    ):
        raise ValueError("reference token ports do not match working-set capacities")
    if item_ports.size not in (0, int(normalized_view.objective_item_identity.shape[1])):
        raise ValueError("ObjectiveItem reference token ports do not match working-set capacity")
    if item_ports.size and np.any(item_ports < 0):
        raise ValueError("ObjectiveItem reference token ports must be non-negative")
    if item_ports.size and np.any(item_ports >= tokens.shape[1]):
        raise ValueError("ObjectiveItem reference token port is outside operation width")
    row_indices = np.arange(normalized_view.row_count)
    emitted = np.asarray(normalized.emitted, dtype=bool)
    entity_slots = np.full(normalized_view.row_count, -1, dtype=np.int16)
    entity_ids = np.zeros(normalized_view.row_count, dtype=np.uint64)
    subject_ids = np.zeros(normalized_view.row_count, dtype=np.uint64)
    relation_slots = np.full(normalized_view.row_count, -1, dtype=np.int16)
    relation_ids = np.zeros(normalized_view.row_count, dtype=np.uint64)
    relation_source_ids = np.zeros(normalized_view.row_count, dtype=np.uint64)
    relation_target_ids = np.zeros(normalized_view.row_count, dtype=np.uint64)
    relation_source_subject_ids = np.zeros(normalized_view.row_count, dtype=np.uint64)
    relation_target_subject_ids = np.zeros(normalized_view.row_count, dtype=np.uint64)
    entity_present = normalized_view.entity_ids != 0
    relation_present = normalized_view.relation_event_ids != 0

    entity_positive = tokens[:, entity_ports] > 0.0
    entity_counts = entity_positive.sum(axis=1)
    entity_single = emitted & (entity_counts == 1)
    entity_multi = emitted & (entity_counts > 1)
    entity_slot_guess = np.argmax(entity_positive, axis=1).astype(np.int16)
    entity_has_guess = entity_single.copy()
    bound_entities = np.zeros(normalized_view.row_count, dtype=bool)
    if np.any(entity_has_guess):
        bound_entities[entity_has_guess] = entity_present[
            row_indices[entity_has_guess], entity_slot_guess[entity_has_guess]
        ]
    entity_slots[bound_entities] = entity_slot_guess[bound_entities]
    if np.any(bound_entities):
        entity_ids[bound_entities] = normalized_view.entity_ids[
            row_indices[bound_entities], entity_slots[bound_entities]
        ]
        subject_ids[bound_entities] = normalized_view.subject_ids[
            row_indices[bound_entities], entity_slots[bound_entities]
        ]
    if accounting is not None:
        accounting.resolved_entity_operations += int(bound_entities.sum())
        accounting.ambiguous_entity_operations += int(entity_multi.sum())
    entity_invalid = entity_multi | (entity_single & ~bound_entities)

    relation_positive = tokens[:, relation_ports] > 0.0
    relation_counts = relation_positive.sum(axis=1)
    relation_single = emitted & (relation_counts == 1)
    relation_multi = emitted & (relation_counts > 1)
    relation_slot_guess = np.argmax(relation_positive, axis=1).astype(np.int16)
    bound_relations = np.zeros(normalized_view.row_count, dtype=bool)
    if np.any(relation_single):
        bound_relations[relation_single] = relation_present[
            row_indices[relation_single], relation_slot_guess[relation_single]
        ]
    relation_slots[bound_relations] = relation_slot_guess[bound_relations]
    if np.any(bound_relations):
        bound_rows = row_indices[bound_relations]
        bound_slots = relation_slots[bound_relations]
        relation_ids[bound_relations] = normalized_view.relation_event_ids[
            bound_rows, bound_slots
        ]
        source_slots = normalized_view.relation_source_slots[bound_rows, bound_slots]
        target_slots = normalized_view.relation_target_slots[bound_rows, bound_slots]
        relation_source_ids[bound_relations] = normalized_view.entity_ids[
            bound_rows, source_slots
        ]
        relation_target_ids[bound_relations] = normalized_view.entity_ids[
            bound_rows, target_slots
        ]
        relation_source_subject_ids[bound_relations] = normalized_view.subject_ids[
            bound_rows, source_slots
        ]
        relation_target_subject_ids[bound_relations] = normalized_view.subject_ids[
            bound_rows, target_slots
        ]
    if accounting is not None:
        accounting.resolved_relation_operations += int(bound_relations.sum())
        accounting.ambiguous_relation_operations += int(relation_multi.sum())
    relation_invalid = relation_multi | (relation_single & ~bound_relations)

    item_slots = np.full(normalized_view.row_count, -1, dtype=np.int16)
    item_ids = np.zeros(normalized_view.row_count, dtype=np.uint64)
    item_target_ids = np.zeros(normalized_view.row_count, dtype=np.uint64)
    item_target_subjects = np.zeros(normalized_view.row_count, dtype=np.uint64)
    item_source_event_ids = np.zeros(normalized_view.row_count, dtype=np.uint64)
    item_source_event_ticks = np.full(normalized_view.row_count, -1, dtype=np.int64)
    item_invalid = np.zeros(normalized_view.row_count, dtype=bool)
    if item_ports.size:
        item_positive = tokens[:, item_ports] > 0.0
        item_counts = item_positive.sum(axis=1)
        item_single = emitted & (item_counts == 1)
        item_multi = emitted & (item_counts > 1)
        # ObjectiveItem neural features are exposed in emission order, while
        # the bounded owner stores items in reusable physical slots.  The
        # token port therefore denotes a *logical* emission position; map it
        # back to the retained physical slot before exposing any structural
        # sidecar.  This keeps eviction/slot reuse from rebinding a logical
        # item to the newest occupant of an old slot.
        item_logical_position = np.argmax(item_positive, axis=1).astype(np.int16)
        item_present = normalized_view.objective_item_identity != 0
        bound_items = np.zeros(normalized_view.row_count, dtype=bool)
        item_invalid[item_multi] = True
        if np.any(item_single):
            for operation_position in np.flatnonzero(item_single).tolist():
                row = int(operation_position)
                active_slots = np.flatnonzero(item_present[row])
                active_slots = active_slots[
                    np.argsort(
                        normalized_view.objective_item_emission_sequences[row, active_slots],
                        kind="stable",
                    )
                ]
                logical_position = int(item_logical_position[row])
                if logical_position >= int(active_slots.size):
                    # Exactly one emitted logical port that has no retained
                    # item is an invalid continuation, not an ordinary
                    # candidate with the item silently removed.
                    item_invalid[row] = True
                    continue
                physical_slot = int(active_slots[logical_position])
                bound_items[row] = True
                item_slots[row] = np.int16(physical_slot)
        if np.any(bound_items):
            bound_rows = row_indices[bound_items]
            bound_slots = item_slots[bound_items]
            item_ids[bound_items] = normalized_view.objective_item_identity[
                bound_rows, bound_slots
            ]
            item_target_ids[bound_items] = normalized_view.objective_item_target_entity_ids[
                bound_rows, bound_slots
            ]
            item_target_subjects[bound_items] = normalized_view.objective_item_target_subject_ids[
                bound_rows, bound_slots
            ]
            item_source_event_ids[bound_items] = normalized_view.objective_item_source_event_ids[
                bound_rows, bound_slots
            ]
            item_source_event_ticks[bound_items] = normalized_view.objective_item_source_event_ticks[
                bound_rows, bound_slots
            ]
            # A continuation target may be carried into the ordinary
            # candidate route only through an already retained live entity
            # slot.  Resolve by exact stable identity; never infer a slot from
            # dense row position.  If absent, retain the item sidecar for
            # audit but leave the candidate address unbound so the consumer
            # fails closed.
            for operation_position in np.flatnonzero(bound_items).tolist():
                if entity_invalid[operation_position]:
                    # The row already carries a fail-closed entity reference
                    # (ambiguous or dead-slot emission).  Writing an item
                    # continuation address on top would produce an
                    # "invalid yet selected" contradiction; keep the address
                    # unbound and retain the item sidecar for audit.
                    continue
                target_id = int(item_target_ids[operation_position])
                if target_id == 0:
                    continue
                matches = np.flatnonzero(
                    entity_present[operation_position]
                    & (normalized_view.entity_ids[operation_position] == np.uint64(target_id))
                )
                if matches.size != 1:
                    continue
                target_slot = int(matches[0])
                direct_slot = int(entity_slots[operation_position])
                if direct_slot >= 0:
                    # The ordinary entity address and item target must agree;
                    # the candidate consumer performs the final fail-closed
                    # conflict check without selecting either side.
                    continue
                entity_slots[operation_position] = np.int16(target_slot)
                entity_ids[operation_position] = normalized_view.entity_ids[
                    operation_position, target_slot
                ]
                subject_ids[operation_position] = normalized_view.subject_ids[
                    operation_position, target_slot
                ]
        if accounting is not None:
            accounting.resolved_objective_item_operations += int(bound_items.sum())
            accounting.ambiguous_objective_item_operations += int(item_multi.sum())

    return SubjectVMCognitionOperationBatch(
        schema=normalized.schema,
        operation_source=normalized.operation_source,
        tick=normalized.tick,
        rows=normalized.rows.copy(),
        cognition_ordinals=normalized.cognition_ordinals.copy(),
        emitted=normalized.emitted.copy(),
        operation_tokens=normalized.operation_tokens.copy(),
        query_coordinate_mask=normalized.query_coordinate_mask.copy(),
        entity_reference_slots=entity_slots,
        entity_reference_entity_ids=entity_ids,
        entity_reference_subject_ids=subject_ids,
        relation_reference_slots=relation_slots,
        relation_reference_event_ids=relation_ids,
        relation_source_entity_ids=relation_source_ids,
        relation_target_entity_ids=relation_target_ids,
        relation_source_subject_ids=relation_source_subject_ids,
        relation_target_subject_ids=relation_target_subject_ids,
        objective_item_reference_slots=item_slots,
        objective_item_reference_ids=item_ids,
        objective_item_target_entity_ids=item_target_ids,
        objective_item_target_subject_ids=item_target_subjects,
        objective_item_source_event_ids=item_source_event_ids,
        objective_item_source_event_ticks=item_source_event_ticks,
        objective_item_reference_invalid=item_invalid,
        entity_reference_invalid=entity_invalid,
        relation_reference_invalid=relation_invalid,
    ).normalized(
        row_count=normalized_view.row_count,
        token_width=int(tokens.shape[1]),
    )


__all__ = [
    "ENTITY_REFERENCE_FEATURE_NAMES",
    "ENTITY_RELATION_WORKING_SET_SCHEMA_V1",
    "ENTITY_RELATION_WORKING_SET_SCHEMA",
    "SUBJECT_VM_CANDIDATE_RESULT_ARGUMENT_WIDTH",
    "SUBJECT_VM_OBJECTIVE_ITEM_ARGUMENT_WIDTH",
    "SUBJECT_VM_OBJECTIVE_ITEM_ID_START",
    "SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_NONE",
    "SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_INTERNAL",
    "SUBJECT_VM_OBJECTIVE_ITEM_SOURCE_KIND_FINAL",
    "SubjectVMEntityRelationWorkingSetAccounting",
    "SubjectVMEntityRelationWorkingSetOwner",
    "SubjectVMEntityRelationWorkingSetView",
    "bind_operation_references",
]
