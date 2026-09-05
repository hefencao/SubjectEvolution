"""Unified, bounded ThoughtEvent arena for Subject VM T1.

T1 stores the same graph-produced continuous token used by the existing
Subject VM trace, but keeps an immutable pre-action event core separate from
Objective-Fact, action, value, and modulation records.  The arena is not read
by activation in T1 and therefore cannot affect policy, random draws, or world
state.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import numpy as np

from .association import rank_token_similarity_candidates
from .config import SubjectVMConfig
from .recall_request import SubjectVMThoughtEventRecallRequest
from .ports import SUBJECT_VM_INPUT_PORTS

THOUGHT_EVENT_ARENA_SCHEMA_V1 = "se-subject-vm-thought-event-arena-t1-v1"
THOUGHT_EVENT_ARENA_SCHEMA_V2 = "se-subject-vm-thought-event-arena-t1-v2"
THOUGHT_EVENT_ARENA_SCHEMA_V3 = "se-subject-vm-thought-event-arena-t1-v3"
THOUGHT_EVENT_ARENA_SCHEMA = "se-subject-vm-thought-event-arena-t1-v4"
THOUGHT_EVENT_FINAL_COGNITION_ORDINAL = np.uint8(255)
THOUGHT_EVENT_ENTITY_TAG_CAPACITY = 4
THOUGHT_EVENT_RELATION_TAG_CAPACITY = 4
THOUGHT_EVENT_INTERNAL_DOMAIN_BIT = np.uint64(1 << 63)
THOUGHT_EVENT_INTERNAL_MAX_ENTITY_ID = (1 << 31) - 1
THOUGHT_EVENT_INTERNAL_MAX_TICK = (1 << 28) - 1
THOUGHT_EVENT_INTERNAL_MAX_ORDINAL = 15


def make_internal_thought_event_ids(
    entity_ids: np.ndarray, *, tick: int, cognition_ordinal: int
) -> np.ndarray:
    """Build deterministic same-tick internal ThoughtEvent identities.

    Bit 63 is reserved for this bounded internal-cognition domain. The remaining
    bits injectively pack a 31-bit stable entity id, 28-bit world tick, and
    4-bit cognition ordinal. Enabling intermediate persistence therefore fails
    closed when those explicit bounds are exceeded rather than relying on a
    probabilistic hash collision assumption.
    """
    ids = np.asarray(entity_ids, dtype=np.uint64)
    now = int(tick)
    ordinal = int(cognition_ordinal)
    if ids.ndim != 1 or np.any(ids == 0) or np.any(ids > THOUGHT_EVENT_INTERNAL_MAX_ENTITY_ID):
        raise OverflowError("internal ThoughtEvent entity IDs must be in [1, 2^31-1]")
    if not 0 <= now <= THOUGHT_EVENT_INTERNAL_MAX_TICK:
        raise OverflowError("internal ThoughtEvent tick exceeds 28-bit bounded identity range")
    if not 1 <= ordinal <= THOUGHT_EVENT_INTERNAL_MAX_ORDINAL:
        raise ValueError("internal ThoughtEvent cognition ordinal must be in [1, 15]")
    packed = (
        THOUGHT_EVENT_INTERNAL_DOMAIN_BIT
        | (ids << np.uint64(32))
        | (np.uint64(now) << np.uint64(4))
        | np.uint64(ordinal)
    )
    if np.unique(packed).size != packed.size:
        raise RuntimeError("internal ThoughtEvent identity packing is not unique")
    return packed.astype(np.uint64, copy=False)


@dataclass(frozen=True)
class SubjectVMThoughtEventAppendBatch:
    """One committed batch of immutable ThoughtEvent cores.

    Parent arrays use a fixed-width prefix.  Zero IDs after ``parent_count``
    are padding, not parents.  T1 runtime emissions use zero parents; the
    explicit contract is present so later recall stages do not need a second
    event representation.
    """

    tick: int
    rows: np.ndarray
    event_ids: np.ndarray
    entity_ids: np.ndarray
    subject_ids: np.ndarray
    emitted: np.ndarray
    tokens: np.ndarray
    parent_count: np.ndarray
    parent_event_ids: np.ndarray
    parent_weights: np.ndarray
    address_keys: np.ndarray | None = None
    cognition_ordinals: np.ndarray | None = None


@dataclass(frozen=True)
class SubjectVMThoughtEventRecallSelectionBatch:
    """One deterministic latest-prior-event selection aligned with rows."""

    tick: int
    rows: np.ndarray
    selected: np.ndarray
    event_ids: np.ndarray
    event_ticks: np.ndarray
    raw_tokens: np.ndarray
    recalled_tokens: np.ndarray
    content_mode: str
    similarities: np.ndarray | None = None
    request_source: str = ""
    query_schema: str = ""
    # Optional R4 multi-evidence payload.  Legacy selectors leave these as
    # ``None`` and retain their exact one-event shapes/semantics.
    multi_event_ids: np.ndarray | None = None
    multi_event_ticks: np.ndarray | None = None
    recalled_token_block: np.ndarray | None = None


@dataclass
class SubjectVMThoughtEventRecallAccounting:
    recall_calls: int = 0
    requested_rows: int = 0
    candidate_slots_scanned: int = 0
    selected_events: int = 0
    read_coordinates: int = 0
    ingress_paths: int = 0
    inherited_births: int = 0
    mutated_births: int = 0
    port_mutations: int = 0
    gate_mutations: int = 0
    routing_mutations: int = 0
    neutralized_recall_paths: int = 0
    neutralized_edges: int = 0
    structure_maintenance_path_ticks: int = 0
    structure_maintenance_routed_edge_ticks: int = 0
    structure_configured_path_ticks: int = 0
    structure_disabled_row_ticks: int = 0
    structure_ingress_coordinate_ticks: int = 0
    structure_gate_quanta_ticks: int = 0
    structure_edge_gate_quanta_ticks: int = 0
    structure_bandwidth_quanta_ticks: int = 0
    structure_cross_region_edge_ticks: int = 0
    counted_search_cost_units: int = 0
    counted_read_cost_units: int = 0
    counted_ingress_cost_units: int = 0
    counted_birth_mutation_cost_units: int = 0
    counted_structure_maintenance_cost_units: int = 0
    counted_structure_active_path_cost_units: int = 0
    counted_structure_ingress_coordinate_cost_units: int = 0
    counted_structure_gate_cost_units: int = 0
    counted_structure_routing_cost_units: int = 0
    counted_structure_bandwidth_cost_units: int = 0
    counted_structure_cross_region_cost_units: int = 0
    counted_structure_neutralization_cost_units: int = 0
    last_recall_tick: int = -1


@dataclass
class SubjectVMRecallEvidenceLifecycleAccounting:
    """Conditional accounting for the opt-in bounded request/carry owner."""

    carried_rows: int = 0
    consumed_events: int = 0
    history_evictions: int = 0
    history_drops: int = 0
    expiry_drops: int = 0
    identity_drops: int = 0
    tick_gap_drops: int = 0
    overflow_drops: int = 0
    counted_cost_units: int = 0


@dataclass
class SubjectVMThoughtEventAccounting:
    emitted_events: int = 0
    expired_events: int = 0
    overwritten_events: int = 0
    parent_links: int = 0
    reactivation_events: int = 0
    counted_emission_cost_units: int = 0
    counted_parent_link_cost_units: int = 0
    counted_retention_cost_units: int = 0
    last_advance_tick: int = -1
    last_event_tick: int = -1


class SubjectVMThoughtEventArena:
    """Per-subject bounded arena with immutable token cores and parent DAG IDs."""

    def __init__(self, cfg: SubjectVMConfig, entity_capacity: int) -> None:
        if not cfg.thought_event_enabled:
            raise ValueError("SubjectVMThoughtEventArena requires enabled T1 config")
        self.cfg = cfg
        self.entity_capacity = int(entity_capacity)
        self.capacity = int(cfg.thought_event.capacity_per_subject)
        self.token_width = int(cfg.trace.token_width)
        self.address_width = len(SUBJECT_VM_INPUT_PORTS)
        self.max_parent_count = int(cfg.thought_event.max_parent_count)
        self.retention_ticks = int(cfg.thought_event.retention_ticks)
        e, c, w, p = (
            self.entity_capacity,
            self.capacity,
            self.token_width,
            self.max_parent_count,
        )

        self.write_cursor = np.zeros(e, dtype=np.uint32)
        self.event_count = np.zeros(e, dtype=np.uint32)
        self.last_accounted_tick = np.full(e, -1, dtype=np.int64)
        self.event_valid = np.zeros((e, c), dtype=bool)
        self.event_id = np.zeros((e, c), dtype=np.uint64)
        self.event_tick = np.full((e, c), -1, dtype=np.int64)
        self.cognition_ordinal = np.zeros((e, c), dtype=np.uint8)
        self.expiry_tick = np.full((e, c), -1, dtype=np.int64)
        self.entity_id = np.zeros((e, c), dtype=np.uint64)
        self.subject_id = np.zeros((e, c), dtype=np.uint64)
        self.token = np.zeros((e, c, w), dtype=np.float32)
        self.address_key = np.zeros((e, c, self.address_width), dtype=np.float32)
        self.parent_count = np.zeros((e, c), dtype=np.uint8)
        self.parent_event_id = np.zeros((e, c, p), dtype=np.uint64)
        self.parent_weight = np.zeros((e, c, p), dtype=np.float32)
        self.child_reference_count = np.zeros((e, c), dtype=np.uint32)
        self.reactivation_count = np.zeros((e, c), dtype=np.uint32)
        self.last_reactivated_tick = np.full((e, c), -1, dtype=np.int64)
        self.event_entity_tags = np.zeros((e, c, THOUGHT_EVENT_ENTITY_TAG_CAPACITY), dtype=np.uint64)
        self.event_relation_ids = np.zeros(
            (e, c, THOUGHT_EVENT_RELATION_TAG_CAPACITY), dtype=np.uint64
        )
        self.event_relation_ticks = np.full(
            (e, c, THOUGHT_EVENT_RELATION_TAG_CAPACITY), -1, dtype=np.int64
        )
        self.event_relation_source_ids = np.zeros(
            (e, c, THOUGHT_EVENT_RELATION_TAG_CAPACITY), dtype=np.uint64
        )
        self.event_relation_target_ids = np.zeros(
            (e, c, THOUGHT_EVENT_RELATION_TAG_CAPACITY), dtype=np.uint64
        )
        self.event_relation_source_subject_ids = np.zeros(
            (e, c, THOUGHT_EVENT_RELATION_TAG_CAPACITY), dtype=np.uint64
        )
        self.event_relation_target_subject_ids = np.zeros(
            (e, c, THOUGHT_EVENT_RELATION_TAG_CAPACITY), dtype=np.uint64
        )
        # Diagnostic only; kept outside the historical accounting payload so
        # legacy frozen reports remain byte-compatible.
        self._ancestry_cascade_events = 0

    @property
    def ancestry_cascade_events(self) -> int:
        return int(self._ancestry_cascade_events)

    @staticmethod
    def snapshot_array_names() -> tuple[str, ...]:
        return (
            "write_cursor",
            "event_count",
            "last_accounted_tick",
            "event_valid",
            "event_id",
            "event_tick",
            "cognition_ordinal",
            "expiry_tick",
            "entity_id",
            "subject_id",
            "token",
            "address_key",
            "parent_count",
            "parent_event_id",
            "parent_weight",
            "child_reference_count",
            "reactivation_count",
            "last_reactivated_tick",
            "event_entity_tags",
            "event_relation_ids",
            "event_relation_ticks",
            "event_relation_source_ids",
            "event_relation_target_ids",
            "event_relation_source_subject_ids",
            "event_relation_target_subject_ids",
        )

    def allocated_nbytes(self) -> int:
        return int(sum(getattr(self, name).nbytes for name in self.snapshot_array_names()))

    def _rows(self, rows: np.ndarray) -> np.ndarray:
        normalized = np.asarray(rows, dtype=np.int32)
        if normalized.ndim != 1:
            raise ValueError("subject_vm ThoughtEvent rows must be one-dimensional")
        if normalized.size and (
            np.any(normalized < 0)
            or np.any(normalized >= self.entity_capacity)
            or np.unique(normalized).size != normalized.size
        ):
            raise ValueError(
                "subject_vm ThoughtEvent rows must be unique in-capacity indices"
            )
        return normalized

    def clear_rows(self, rows: np.ndarray) -> None:
        normalized = self._rows(rows)
        if normalized.size == 0:
            return
        for name in self.snapshot_array_names():
            array = getattr(self, name)
            if name in {
                "last_accounted_tick",
                "event_tick",
                "expiry_tick",
                "last_reactivated_tick",
                "event_relation_ticks",
            }:
                array[normalized] = -1
            else:
                array[normalized] = 0

    initialize_rows = clear_rows

    def move_rows(self, source_rows: np.ndarray, destination_rows: np.ndarray) -> None:
        sources = self._rows(source_rows)
        destinations = self._rows(destination_rows)
        if sources.shape != destinations.shape:
            raise ValueError("subject_vm ThoughtEvent compaction rows must match")
        if sources.size == 0:
            return
        if np.intersect1d(sources, destinations).size:
            raise ValueError("subject_vm ThoughtEvent compaction rows must be disjoint")
        for name in self.snapshot_array_names():
            array = getattr(self, name)
            array[destinations] = array[sources]
        self.clear_rows(sources)

    def _clear_slot(self, row: int, slot: int) -> None:
        if self.event_valid[row, slot]:
            count = int(self.parent_count[row, slot])
            for parent_id in self.parent_event_id[row, slot, :count].tolist():
                parent_slot = self._event_slot(row, int(parent_id))
                if parent_slot is not None and self.child_reference_count[row, parent_slot] > 0:
                    self.child_reference_count[row, parent_slot] -= np.uint32(1)
        self.event_valid[row, slot] = False
        self.event_id[row, slot] = 0
        self.event_tick[row, slot] = -1
        self.cognition_ordinal[row, slot] = 0
        self.expiry_tick[row, slot] = -1
        self.entity_id[row, slot] = 0
        self.subject_id[row, slot] = 0
        self.token[row, slot] = 0.0
        self.address_key[row, slot] = 0.0
        self.parent_count[row, slot] = 0
        self.parent_event_id[row, slot] = 0
        self.parent_weight[row, slot] = 0.0
        self.child_reference_count[row, slot] = 0
        self.reactivation_count[row, slot] = 0
        self.last_reactivated_tick[row, slot] = -1
        self.event_entity_tags[row, slot] = 0
        self.event_relation_ids[row, slot] = 0
        self.event_relation_ticks[row, slot] = -1
        self.event_relation_source_ids[row, slot] = 0
        self.event_relation_target_ids[row, slot] = 0
        self.event_relation_source_subject_ids[row, slot] = 0
        self.event_relation_target_subject_ids[row, slot] = 0

    def _descendant_first_eviction_order(
        self, row: int, root_slots: np.ndarray
    ) -> list[int]:
        """Return an ancestry-safe clear order for age-expired roots.

        A parent may reach its age ceiling before a child that still retains
        the parent's immutable identity.  Clearing that parent in isolation
        would leave a dangling ancestry edge.  Build the bounded reverse
        index from the retained rows and clear every descendant before its
        expired ancestor.  Descendants removed by this cascade are not
        reported as age-expired; the arena diagnostic counter makes the early,
        fail-closed eviction observable without changing legacy accounting
        payloads.
        """

        valid = self.event_valid[int(row)]
        children_by_parent: dict[int, list[int]] = {}
        for child_slot in np.flatnonzero(valid).tolist():
            count = int(self.parent_count[int(row), child_slot])
            child_parent_ids = self.parent_event_id[
                int(row), child_slot, :count
            ]
            for parent_id in child_parent_ids.tolist():
                parent_key = int(parent_id)
                if parent_key != 0:
                    children_by_parent.setdefault(parent_key, []).append(child_slot)

        seen: set[int] = set()
        order: list[int] = []
        for root_slot in sorted(int(slot) for slot in np.asarray(root_slots).tolist()):
            if root_slot in seen or not valid[root_slot]:
                continue
            stack: list[tuple[int, bool]] = [(root_slot, False)]
            while stack:
                slot, postorder = stack.pop()
                if not valid[slot]:
                    continue
                if postorder:
                    order.append(slot)
                    continue
                if slot in seen:
                    continue
                seen.add(slot)
                stack.append((slot, True))
                event_key = int(self.event_id[int(row), slot])
                for child_slot in reversed(children_by_parent.get(event_key, ())):
                    if child_slot not in seen:
                        stack.append((child_slot, False))
        return order

    def _strict_ancestry_lifecycle(self, row: int) -> bool:
        """Whether this row uses the ancestry-safe ordered lifecycle.

        Final-only ThoughtEvent chains remain a legacy fallback for frozen
        T1--T8 controls.  Ordered cognition explicitly enables the strict
        owner; a row carrying an intermediate cognition ordinal also opts
        into it, so a directly constructed ordered chain cannot silently use
        the legacy dangling-parent behavior.
        """

        if bool(self.cfg.thought_event.recall.cognitive_microstep.enabled):
            return True
        valid = self.event_valid[int(row)]
        return bool(
            np.any(
                valid
                & (
                    self.cognition_ordinal[int(row)]
                    != THOUGHT_EVENT_FINAL_COGNITION_ORDINAL
                )
            )
        )

    def _event_slot(self, row: int, event_id: int) -> int | None:
        matches = np.flatnonzero(
            self.event_valid[int(row)]
            & (self.event_id[int(row)] == np.uint64(event_id))
        )
        if matches.size == 0:
            return None
        if matches.size != 1:
            raise ValueError("subject_vm ThoughtEvent identity is duplicated within a subject")
        return int(matches[0])

    def event_slot(self, row: int, event_id: int) -> int | None:
        """Return the retained slot for an exact event identity.

        Consumers that receive a selected event must resolve the selected
        identity itself.  Looking up the newest slot is unsafe when a query
        selects an older event and a newer event has since been committed.
        This small public seam keeps that lifecycle rule in the arena owner
        rather than making adapters reach into the private storage helper.
        """

        normalized = self._rows(np.asarray([row], dtype=np.int32))
        return self._event_slot(int(normalized[0]), int(event_id))

    def advance_rows(
        self,
        rows: np.ndarray,
        *,
        tick: int,
        accounting: SubjectVMThoughtEventAccounting,
    ) -> None:
        """Accrue count-only retention cost and enforce the hard age ceiling."""
        normalized = self._rows(rows)
        now = int(tick)
        for row in normalized.tolist():
            previous = int(self.last_accounted_tick[row])
            if previous > now:
                raise ValueError("subject_vm ThoughtEvent tick moved backwards")
            if previous >= 0 and now > previous:
                valid = self.event_valid[row]
                if np.any(valid):
                    billable_end = np.minimum(
                        now,
                        self.expiry_tick[row, valid].astype(np.int64) + 1,
                    )
                    durations = np.maximum(0, billable_end - previous)
                    event_ticks = int(np.sum(durations, dtype=np.int64))
                    accounting.counted_retention_cost_units += event_ticks * int(
                        self.cfg.thought_event.retention_per_event_tick_cost_units
                    )
            expired_slots = np.flatnonzero(
                self.event_valid[row] & (now > self.expiry_tick[row])
            )
            if expired_slots.size:
                if self._strict_ancestry_lifecycle(row):
                    eviction_order = self._descendant_first_eviction_order(
                        row, expired_slots
                    )
                else:
                    # Frozen final-only controls retain their historical
                    # byte behavior; ordered cognition uses the strict
                    # descendant-first contract above.
                    eviction_order = [int(slot) for slot in expired_slots.tolist()]
                for slot in eviction_order:
                    self._clear_slot(row, int(slot))
                accounting.expired_events += int(expired_slots.size)
                self._ancestry_cascade_events += int(
                    len(eviction_order) - int(expired_slots.size)
                )
                self.event_count[row] = np.uint32(
                    np.count_nonzero(self.event_valid[row])
                )
            self.last_accounted_tick[row] = np.int64(now)
        if normalized.size:
            accounting.last_advance_tick = now

    def _validate_batch(self, batch: SubjectVMThoughtEventAppendBatch) -> int:
        rows = self._rows(batch.rows)
        count = int(rows.size)
        for value in (
            batch.event_ids,
            batch.entity_ids,
            batch.subject_ids,
            batch.emitted,
            batch.parent_count,
        ):
            if np.asarray(value).shape != (count,):
                raise ValueError("subject_vm ThoughtEvent vectors must align with rows")
        if np.asarray(batch.tokens).shape != (count, self.token_width):
            raise ValueError("subject_vm ThoughtEvent token width mismatch")
        parent_shape = (count, self.max_parent_count)
        if np.asarray(batch.parent_event_ids).shape != parent_shape:
            raise ValueError("subject_vm ThoughtEvent parent identity width mismatch")
        if np.asarray(batch.parent_weights).shape != parent_shape:
            raise ValueError("subject_vm ThoughtEvent parent weight width mismatch")
        if np.any(~np.isfinite(np.asarray(batch.tokens, dtype=np.float64))):
            raise ValueError("subject_vm ThoughtEvent tokens must be finite")
        if batch.cognition_ordinals is not None:
            ordinals = np.asarray(batch.cognition_ordinals, dtype=np.uint8)
            if ordinals.shape != (count,):
                raise ValueError("subject_vm ThoughtEvent cognition ordinals must align with rows")
        if batch.address_keys is not None:
            address_keys = np.asarray(batch.address_keys, dtype=np.float32)
            if address_keys.shape != (count, self.address_width):
                raise ValueError("subject_vm ThoughtEvent address key width mismatch")
            if np.any(~np.isfinite(address_keys)):
                raise ValueError("subject_vm ThoughtEvent address keys must be finite")
        if np.any(
            np.abs(np.asarray(batch.tokens, dtype=np.float64))
            > float(self.cfg.trace.token_clip) + 1e-6
        ):
            raise ValueError("subject_vm ThoughtEvent token exceeds trace clip")
        if np.any(~np.isfinite(np.asarray(batch.parent_weights, dtype=np.float64))):
            raise ValueError("subject_vm ThoughtEvent parent weights must be finite")
        parent_count = np.asarray(batch.parent_count, dtype=np.int64)
        if np.any(parent_count < 0) or np.any(parent_count > self.max_parent_count):
            raise ValueError("subject_vm ThoughtEvent parent count exceeds capacity")
        return count

    def append(
        self,
        batch: SubjectVMThoughtEventAppendBatch,
        *,
        owner_entity_ids: np.ndarray,
        owner_subject_ids: np.ndarray,
        accounting: SubjectVMThoughtEventAccounting,
    ) -> None:
        count = self._validate_batch(batch)
        rows = self._rows(batch.rows)
        self.advance_rows(rows, tick=int(batch.tick), accounting=accounting)
        emitted = np.asarray(batch.emitted, dtype=bool)
        event_ids = np.asarray(batch.event_ids, dtype=np.uint64)
        entity_ids = np.asarray(batch.entity_ids, dtype=np.uint64)
        subject_ids = np.asarray(batch.subject_ids, dtype=np.uint64)
        tokens = np.asarray(batch.tokens, dtype=np.float32)
        address_keys = (
            np.zeros((count, self.address_width), dtype=np.float32)
            if batch.address_keys is None
            else np.asarray(batch.address_keys, dtype=np.float32)
        )
        parent_counts = np.asarray(batch.parent_count, dtype=np.int64)
        parent_ids = np.asarray(batch.parent_event_ids, dtype=np.uint64)
        parent_weights = np.asarray(batch.parent_weights, dtype=np.float32)
        cognition_ordinals = (
            np.full(count, THOUGHT_EVENT_FINAL_COGNITION_ORDINAL, dtype=np.uint8)
            if batch.cognition_ordinals is None
            else np.asarray(batch.cognition_ordinals, dtype=np.uint8)
        )
        if np.any(emitted & (cognition_ordinals == 0)):
            raise ValueError("emitted subject_vm ThoughtEvent requires non-zero cognition ordinal")

        emitted_ids = event_ids[emitted]
        if emitted_ids.size and (
            np.any(emitted_ids == 0) or np.unique(emitted_ids).size != emitted_ids.size
        ):
            raise ValueError("subject_vm ThoughtEvent IDs must be unique and non-zero")
        existing_ids = self.event_id[self.event_valid]
        if emitted_ids.size and np.intersect1d(existing_ids, emitted_ids).size:
            raise ValueError("subject_vm ThoughtEvent ID was already committed")

        owner_entities = np.asarray(owner_entity_ids, dtype=np.uint64)
        owner_subjects = np.asarray(owner_subject_ids, dtype=np.uint64)
        for index in range(count):
            if not emitted[index]:
                continue
            row = int(rows[index])
            if entity_ids[index] != owner_entities[row]:
                raise ValueError("subject_vm ThoughtEvent entity owner mismatch")
            if subject_ids[index] != owner_subjects[row]:
                raise ValueError("subject_vm ThoughtEvent subject owner mismatch")
            parent_count = int(parent_counts[index])
            active_parent_ids = parent_ids[index, :parent_count]
            active_parent_weights = parent_weights[index, :parent_count]
            if np.any(parent_ids[index, parent_count:] != 0):
                raise ValueError("subject_vm ThoughtEvent parent IDs must use a prefix")
            if np.any(parent_weights[index, parent_count:] != 0.0):
                raise ValueError("subject_vm ThoughtEvent parent weights must use a prefix")
            if parent_count and (
                np.any(active_parent_ids == 0)
                or np.unique(active_parent_ids).size != parent_count
                or np.any(active_parent_weights == 0.0)
                or np.any(np.abs(active_parent_weights) > 64.0)
            ):
                raise ValueError("subject_vm ThoughtEvent parent prefix is invalid")

            parent_slots: list[int] = []
            for parent_id in active_parent_ids.tolist():
                if int(parent_id) == int(event_ids[index]):
                    raise ValueError("subject_vm ThoughtEvent cannot reference itself")
                parent_slot = self._event_slot(row, int(parent_id))
                if parent_slot is None:
                    raise ValueError(
                        "subject_vm ThoughtEvent parent must be a retained event of the same subject"
                    )
                parent_tick = int(self.event_tick[row, parent_slot])
                parent_ordinal = int(self.cognition_ordinal[row, parent_slot])
                child_tick = int(batch.tick)
                child_ordinal = int(cognition_ordinals[index])
                if parent_tick > child_tick or (
                    parent_tick == child_tick and parent_ordinal >= child_ordinal
                ):
                    raise ValueError(
                        "subject_vm ThoughtEvent parent must precede child in (tick, cognition_ordinal) order"
                    )
                parent_slots.append(parent_slot)

            # A child may not evict a direct parent or any retained ancestor
            # that is still referenced by another retained child. Otherwise a
            # bounded same-tick chain could be truncated immediately on commit.
            start_slot = int(self.write_cursor[row] % self.capacity)
            protected_slots = set(parent_slots)
            referenced_parent_ids: set[int] = set()
            for child_slot in np.flatnonzero(self.event_valid[row]).tolist():
                child_parent_count = int(self.parent_count[row, child_slot])
                referenced_parent_ids.update(
                    int(value)
                    for value in self.parent_event_id[row, child_slot, :child_parent_count].tolist()
                    if int(value) != 0
                )
            for parent_id in referenced_parent_ids:
                retained_parent_slot = self._event_slot(row, parent_id)
                if retained_parent_slot is not None:
                    protected_slots.add(retained_parent_slot)
            slot = next(
                (
                    (start_slot + offset) % self.capacity
                    for offset in range(self.capacity)
                    if (start_slot + offset) % self.capacity not in protected_slots
                ),
                None,
            )
            if slot is None:
                raise ValueError(
                    "subject_vm ThoughtEvent capacity cannot preserve active causal ancestry"
                )
            slot = int(slot)
            if self.event_valid[row, slot]:
                accounting.overwritten_events += 1
            self._clear_slot(row, slot)
            self.event_valid[row, slot] = True
            self.event_id[row, slot] = event_ids[index]
            self.event_tick[row, slot] = np.int64(batch.tick)
            self.cognition_ordinal[row, slot] = cognition_ordinals[index]
            self.expiry_tick[row, slot] = np.int64(
                int(batch.tick) + self.retention_ticks
            )
            self.entity_id[row, slot] = entity_ids[index]
            self.subject_id[row, slot] = subject_ids[index]
            self.token[row, slot] = tokens[index]
            self.address_key[row, slot] = address_keys[index]
            self.parent_count[row, slot] = np.uint8(parent_count)
            if parent_count:
                self.parent_event_id[row, slot, :parent_count] = active_parent_ids
                self.parent_weight[row, slot, :parent_count] = active_parent_weights
                for parent_slot in parent_slots:
                    self.child_reference_count[row, parent_slot] += np.uint32(1)
                    self.reactivation_count[row, parent_slot] += np.uint32(1)
                    self.last_reactivated_tick[row, parent_slot] = np.int64(batch.tick)
                accounting.parent_links += parent_count
                accounting.reactivation_events += len(parent_slots)
                accounting.counted_parent_link_cost_units += parent_count * int(
                    self.cfg.thought_event.parent_link_cost_units
                )
            self.write_cursor[row] = np.uint32((slot + 1) % self.capacity)
            self.event_count[row] = np.uint32(np.count_nonzero(self.event_valid[row]))
            accounting.emitted_events += 1
            accounting.counted_emission_cost_units += int(
                self.cfg.thought_event.emission_base_cost_units
            ) + self.token_width * int(
                self.cfg.thought_event.emission_per_coordinate_cost_units
            )
            accounting.last_event_tick = int(batch.tick)

    def select_latest_prior(
        self,
        rows: np.ndarray,
        *,
        tick: int,
        accounting: SubjectVMThoughtEventRecallAccounting,
        eligible: np.ndarray | None = None,
    ) -> SubjectVMThoughtEventRecallSelectionBatch:
        """Select one latest retained event from a strictly earlier tick.

        T3 deliberately has no learned query and consumes no random numbers.
        Two non-identity content modes are declared experimental controls; the
        selected parent identity and age stay unchanged.
        """
        recall_cfg = self.cfg.thought_event.recall
        if not recall_cfg.enabled:
            raise RuntimeError("subject_vm ThoughtEvent forward recall is not enabled")
        normalized = self._rows(rows)
        now = int(tick)
        count = int(normalized.size)
        selected = np.zeros(count, dtype=bool)
        eligible_mask = (
            np.ones(count, dtype=bool)
            if eligible is None
            else np.asarray(eligible, dtype=bool)
        )
        if eligible_mask.shape != (count,):
            raise ValueError("subject_vm ThoughtEvent recall eligible mask must align with rows")
        event_ids = np.zeros(count, dtype=np.uint64)
        event_ticks = np.full(count, -1, dtype=np.int64)
        raw_tokens = np.zeros((count, self.token_width), dtype=np.float32)
        latest_allowed_tick = now - int(recall_cfg.min_age_ticks)
        for index, row in enumerate(normalized.tolist()):
            if not eligible_mask[index]:
                continue
            candidates = np.flatnonzero(
                self.event_valid[row]
                & (self.event_tick[row] <= np.int64(latest_allowed_tick))
            )
            if candidates.size == 0:
                continue
            ticks = self.event_tick[row, candidates]
            newest_tick = np.max(ticks)
            newest = candidates[ticks == newest_tick]
            ordinals = self.cognition_ordinal[row, newest]
            newest_ordinal = np.max(ordinals)
            newest = newest[ordinals == newest_ordinal]
            ids = self.event_id[row, newest]
            slot = int(newest[int(np.argmax(ids))])
            selected[index] = True
            event_ids[index] = self.event_id[row, slot]
            event_ticks[index] = self.event_tick[row, slot]
            raw_tokens[index] = self.token[row, slot]

        mode = str(recall_cfg.content_mode)
        if mode == "identity":
            recalled = raw_tokens.copy()
        elif mode == "rotate-one-coordinate-control":
            recalled = np.roll(raw_tokens, shift=1, axis=1)
        elif mode == "zero-content-control":
            recalled = np.zeros_like(raw_tokens)
        elif mode == "deterministic-cross-subject-shuffle-control":
            recalled = raw_tokens.copy()
            indices = np.flatnonzero(selected)
            if indices.size > 1:
                keys = event_ids[indices].astype(np.uint64, copy=True)
                with np.errstate(over="ignore"):
                    keys ^= np.uint64(now) * np.uint64(0x9E3779B97F4A7C15)
                    keys ^= keys >> np.uint64(30)
                    keys *= np.uint64(0xBF58476D1CE4E5B9)
                    keys ^= keys >> np.uint64(27)
                order = indices[np.argsort(keys, kind="stable")]
                sources = np.roll(order, 1)
                recalled[order] = raw_tokens[sources]
            elif indices.size == 1:
                recalled[indices] = 0.0
        else:  # configuration validation should make this unreachable
            raise ValueError("unsupported subject_vm ThoughtEvent recall content mode")
        recalled[~selected] = 0.0

        accounting.recall_calls += 1
        accounting.requested_rows += count
        eligible_count = int(np.count_nonzero(eligible_mask))
        accounting.candidate_slots_scanned += eligible_count * self.capacity
        accounting.selected_events += int(np.count_nonzero(selected))
        accounting.read_coordinates += int(np.count_nonzero(selected)) * self.token_width
        accounting.counted_search_cost_units += (
            eligible_count
            * self.capacity
            * int(recall_cfg.search_per_slot_cost_units)
        )
        accounting.counted_read_cost_units += int(np.count_nonzero(selected)) * (
            int(recall_cfg.read_base_cost_units)
            + self.token_width * int(recall_cfg.read_per_coordinate_cost_units)
        )
        accounting.last_recall_tick = now
        return SubjectVMThoughtEventRecallSelectionBatch(
            tick=now,
            rows=normalized.copy(),
            selected=selected,
            event_ids=event_ids,
            event_ticks=event_ticks,
            raw_tokens=raw_tokens,
            recalled_tokens=recalled,
            content_mode=mode,
        )

    def select_fact_addressed_prior(
        self,
        rows: np.ndarray,
        *,
        tick: int,
        current_address_keys: np.ndarray,
        accounting: SubjectVMThoughtEventRecallAccounting,
        eligible: np.ndarray | None = None,
    ) -> SubjectVMThoughtEventRecallSelectionBatch:
        """Select one strict-prior memory by current pre-action fact similarity.

        Address keys are value-neutral memory lookup metadata.  Coordinate zero
        is the constant-one input and is excluded from cosine similarity.
        Similarity never becomes value, reward, confidence, or Action strength.
        """
        recall_cfg = self.cfg.thought_event.recall
        normalized = self._rows(rows)
        keys = np.asarray(current_address_keys, dtype=np.float32)
        if keys.shape != (normalized.size, self.address_width):
            raise ValueError("subject_vm current recall address key shape mismatch")
        if np.any(~np.isfinite(keys)):
            raise ValueError("subject_vm current recall address key must be finite")
        now = int(tick)
        count = int(normalized.size)
        selected = np.zeros(count, dtype=bool)
        eligible_mask = np.ones(count, dtype=bool) if eligible is None else np.asarray(eligible, dtype=bool)
        if eligible_mask.shape != (count,):
            raise ValueError("subject_vm ThoughtEvent recall eligible mask must align with rows")
        event_ids = np.zeros(count, dtype=np.uint64)
        event_ticks = np.full(count, -1, dtype=np.int64)
        raw_tokens = np.zeros((count, self.token_width), dtype=np.float32)
        latest_allowed_tick = now - int(recall_cfg.min_age_ticks)
        for index, row in enumerate(normalized.tolist()):
            if not eligible_mask[index]:
                continue
            query = keys[index].astype(np.float64, copy=True)
            query[0] = 0.0
            query_norm = float(np.linalg.norm(query))
            if query_norm == 0.0:
                continue
            candidates = np.flatnonzero(
                self.event_valid[row]
                & (self.event_tick[row] <= np.int64(latest_allowed_tick))
            )
            if candidates.size == 0:
                continue
            candidate_keys = self.address_key[row, candidates].astype(
                np.float64, copy=True
            )
            candidate_keys[:, 0] = 0.0
            candidate_norms = np.linalg.norm(candidate_keys, axis=1)
            nonzero = candidate_norms > 0.0
            if not np.any(nonzero):
                continue
            candidates = candidates[nonzero]
            candidate_keys = candidate_keys[nonzero]
            candidate_norms = candidate_norms[nonzero]
            scores = (candidate_keys @ query) / (candidate_norms * query_norm)
            best_score = float(np.max(scores))
            score_ties = np.isclose(scores, best_score, rtol=0.0, atol=1e-12)
            tied = candidates[score_ties]
            tied_ticks = self.event_tick[row, tied]
            newest_tick = np.max(tied_ticks)
            newest = tied[tied_ticks == newest_tick]
            tied_ordinals = self.cognition_ordinal[row, newest]
            newest_ordinal = np.max(tied_ordinals)
            newest = newest[tied_ordinals == newest_ordinal]
            newest_ids = self.event_id[row, newest]
            slot = int(newest[int(np.argmax(newest_ids))])
            selected[index] = True
            event_ids[index] = self.event_id[row, slot]
            event_ticks[index] = self.event_tick[row, slot]
            raw_tokens[index] = self.token[row, slot]
        mode = str(recall_cfg.content_mode)
        if mode == "identity":
            recalled = raw_tokens.copy()
        elif mode == "rotate-one-coordinate-control":
            recalled = np.roll(raw_tokens, shift=1, axis=1)
        elif mode == "zero-content-control":
            recalled = np.zeros_like(raw_tokens)
        elif mode == "deterministic-cross-subject-shuffle-control":
            recalled = raw_tokens.copy()
            indices = np.flatnonzero(selected)
            if indices.size > 1:
                keys2 = event_ids[indices].astype(np.uint64, copy=True)
                with np.errstate(over="ignore"):
                    keys2 ^= np.uint64(now) * np.uint64(0x9E3779B97F4A7C15)
                    keys2 ^= keys2 >> np.uint64(30)
                    keys2 *= np.uint64(0xBF58476D1CE4E5B9)
                    keys2 ^= keys2 >> np.uint64(27)
                order = indices[np.argsort(keys2, kind="stable")]
                sources = np.roll(order, 1)
                recalled[order] = raw_tokens[sources]
            elif indices.size == 1:
                recalled[indices] = 0.0
        else:
            raise ValueError("unsupported subject_vm ThoughtEvent recall content mode")
        recalled[~selected] = 0.0
        accounting.recall_calls += 1
        accounting.requested_rows += count
        eligible_count = int(np.count_nonzero(eligible_mask))
        accounting.candidate_slots_scanned += eligible_count * self.capacity
        accounting.selected_events += int(np.count_nonzero(selected))
        accounting.read_coordinates += int(np.count_nonzero(selected)) * self.token_width
        accounting.counted_search_cost_units += eligible_count * self.capacity * int(recall_cfg.search_per_slot_cost_units)
        accounting.counted_read_cost_units += int(np.count_nonzero(selected)) * (int(recall_cfg.read_base_cost_units) + self.token_width * int(recall_cfg.read_per_coordinate_cost_units))
        accounting.last_recall_tick = now
        return SubjectVMThoughtEventRecallSelectionBatch(
            tick=now, rows=normalized.copy(), selected=selected, event_ids=event_ids,
            event_ticks=event_ticks, raw_tokens=raw_tokens, recalled_tokens=recalled, content_mode=mode
        )

    def select_latent_token_query_prior(
        self,
        rows: np.ndarray,
        *,
        tick: int,
        request: SubjectVMThoughtEventRecallRequest,
        accounting: SubjectVMThoughtEventRecallAccounting,
        eligible: np.ndarray | None = None,
    ) -> SubjectVMThoughtEventRecallSelectionBatch:
        """Select one strict-prior ThoughtEvent from a partial latent-token query.

        The query is branch-produced, but selection remains owned here.
        ``request_source`` is carried only as provenance and never enters the
        cosine score or deterministic tie-break.  The coordinate mask is
        value-neutral address structure; no coordinate is named goal/desire.
        """
        recall_cfg = self.cfg.thought_event.recall
        normalized = self._rows(rows)
        normalized_request = request.normalized(
            row_count=int(normalized.size), token_width=int(self.token_width)
        )
        now = int(tick)
        count = int(normalized.size)
        selected = np.zeros(count, dtype=bool)
        event_ids = np.zeros(count, dtype=np.uint64)
        event_ticks = np.full(count, -1, dtype=np.int64)
        raw_tokens = np.zeros((count, self.token_width), dtype=np.float32)
        similarities = np.zeros(count, dtype=np.float32)
        eligible_mask = (
            np.ones(count, dtype=bool)
            if eligible is None
            else np.asarray(eligible, dtype=bool)
        )
        if eligible_mask.shape != (count,):
            raise ValueError("subject_vm ThoughtEvent recall eligible mask must align with rows")
        requested = np.asarray(normalized_request.requested, dtype=bool) & eligible_mask
        latest_allowed_tick = now - int(recall_cfg.min_age_ticks)
        for index, row in enumerate(normalized.tolist()):
            if not requested[index]:
                continue
            valid = self.event_valid[row].copy()
            valid &= self.event_tick[row] <= np.int64(latest_allowed_tick)
            excluded_event_ids = {int(normalized_request.excluded_event_ids[index])}
            history = normalized_request.excluded_event_id_history
            if history is not None and history.shape[1]:
                excluded_event_ids.update(
                    int(value) for value in history[index].tolist()
                )
            excluded_event_ids.discard(0)
            for excluded_event_id in excluded_event_ids:
                valid &= self.event_id[row] != np.uint64(excluded_event_id)
            # Structural addresses are an explicit provenance intersection,
            # never a semantic selector.  Any unresolved/ambiguous address
            # fails closed; a supplied entity and relation address must both
            # be present on the same historical event.
            if bool(normalized_request.address_invalid[index]):
                continue
            entity_address = int(normalized_request.address_entity_ids[index])
            if entity_address:
                valid &= (
                    self.event_entity_tags[row] == np.uint64(entity_address)
                ).any(axis=1)
            relation_address = int(normalized_request.address_relation_event_ids[index])
            if relation_address:
                valid &= (
                    self.event_relation_ids[row] == np.uint64(relation_address)
                ).any(axis=1)
            exact_event_id = int(normalized_request.address_event_ids[index])
            if exact_event_id:
                valid &= self.event_id[row] == np.uint64(exact_event_id)
                valid &= self.event_tick[row] == np.int64(
                    normalized_request.address_event_ticks[index]
                )
                exact_slots = np.flatnonzero(valid)
                if exact_slots.size != 1:
                    continue
                slot = int(exact_slots[0])
                selected[index] = True
                event_ids[index] = self.event_id[row, slot]
                event_ticks[index] = self.event_tick[row, slot]
                raw_tokens[index] = self.token[row, slot]
                # Exact identity lookup deliberately bypasses cosine ranking;
                # zero here means "not scored", not low confidence.
                similarities[index] = np.float32(0.0)
                continue
            if not np.any(valid):
                continue
            ranked = rank_token_similarity_candidates(
                query_token=normalized_request.query_tokens[index],
                historical_tokens=self.token[row],
                event_valid=valid,
                event_ticks=self.event_tick[row],
                event_ids=self.event_id[row],
                event_ordinals=self.cognition_ordinal[row],
                coordinate_mask=normalized_request.query_coordinate_mask[index],
                tie_break="latest",
            )
            if not ranked:
                continue
            best = ranked[0]
            if float(best.similarity) < float(recall_cfg.query_similarity_threshold):
                continue
            slot = int(best.slot)
            selected[index] = True
            event_ids[index] = self.event_id[row, slot]
            event_ticks[index] = self.event_tick[row, slot]
            raw_tokens[index] = self.token[row, slot]
            similarities[index] = np.float32(best.similarity)

        mode = str(recall_cfg.content_mode)
        if mode == "identity":
            recalled = raw_tokens.copy()
        elif mode == "rotate-one-coordinate-control":
            recalled = np.roll(raw_tokens, shift=1, axis=1)
        elif mode == "zero-content-control":
            recalled = np.zeros_like(raw_tokens)
        elif mode == "deterministic-cross-subject-shuffle-control":
            recalled = raw_tokens.copy()
            indices = np.flatnonzero(selected)
            if indices.size > 1:
                keys2 = event_ids[indices].astype(np.uint64, copy=True)
                with np.errstate(over="ignore"):
                    keys2 ^= np.uint64(now) * np.uint64(0x9E3779B97F4A7C15)
                    keys2 ^= keys2 >> np.uint64(30)
                    keys2 *= np.uint64(0xBF58476D1CE4E5B9)
                    keys2 ^= keys2 >> np.uint64(27)
                order = indices[np.argsort(keys2, kind="stable")]
                sources = np.roll(order, 1)
                recalled[order] = raw_tokens[sources]
            elif indices.size == 1:
                recalled[indices] = 0.0
        else:
            raise ValueError("unsupported subject_vm ThoughtEvent recall content mode")
        recalled[~selected] = 0.0

        requested_count = int(np.count_nonzero(requested))
        accounting.recall_calls += 1
        accounting.requested_rows += requested_count
        accounting.candidate_slots_scanned += requested_count * self.capacity
        accounting.selected_events += int(np.count_nonzero(selected))
        accounting.read_coordinates += int(np.count_nonzero(selected)) * self.token_width
        accounting.counted_search_cost_units += (
            requested_count * self.capacity * int(recall_cfg.search_per_slot_cost_units)
        )
        accounting.counted_read_cost_units += int(np.count_nonzero(selected)) * (
            int(recall_cfg.read_base_cost_units)
            + self.token_width * int(recall_cfg.read_per_coordinate_cost_units)
        )
        accounting.last_recall_tick = now
        return SubjectVMThoughtEventRecallSelectionBatch(
            tick=now,
            rows=normalized.copy(),
            selected=selected,
            event_ids=event_ids,
            event_ticks=event_ticks,
            raw_tokens=raw_tokens,
            recalled_tokens=recalled,
            content_mode=mode,
            similarities=similarities,
            request_source=normalized_request.request_source,
            query_schema=normalized_request.query_schema,
        )

    def latest_slot(self, row: int) -> int | None:
        normalized = self._rows(np.asarray([row], dtype=np.int32))
        valid = np.flatnonzero(self.event_valid[int(normalized[0])])
        if valid.size == 0:
            return None
        row_index = int(normalized[0])
        ticks = self.event_tick[row_index, valid]
        newest_tick = np.max(ticks)
        newest = valid[ticks == newest_tick]
        ordinals = self.cognition_ordinal[row_index, newest]
        newest_ordinal = np.max(ordinals)
        newest = newest[ordinals == newest_ordinal]
        ids = self.event_id[row_index, newest]
        return int(newest[int(np.argmax(ids))])

    def validate_owners(
        self,
        alive: np.ndarray,
        entity_ids: np.ndarray,
        subject_ids: np.ndarray,
    ) -> None:
        alive_mask = np.asarray(alive, dtype=bool)
        for row in np.flatnonzero(np.any(self.event_valid, axis=1)).tolist():
            if not alive_mask[row]:
                raise ValueError("dead row retained subject_vm ThoughtEvents")
            valid = self.event_valid[row]
            if np.any(self.entity_id[row, valid] != np.uint64(entity_ids[row])):
                raise ValueError("subject_vm ThoughtEvent entity identity drift")
            if np.any(self.subject_id[row, valid] != np.uint64(subject_ids[row])):
                raise ValueError("subject_vm ThoughtEvent subject identity drift")

    def validate_internal(self) -> None:
        valid = self.event_valid
        if np.any(self.event_id[valid] == 0):
            raise ValueError("valid subject_vm ThoughtEvent requires non-zero identity")
        if np.any(self.event_tick[valid] < 0):
            raise ValueError("valid subject_vm ThoughtEvent requires a tick")
        if np.any(self.cognition_ordinal[valid] == 0):
            raise ValueError("valid subject_vm ThoughtEvent requires a cognition ordinal")
        if np.any(
            self.expiry_tick[valid]
            != self.event_tick[valid] + np.int64(self.retention_ticks)
        ):
            raise ValueError("subject_vm ThoughtEvent expiry contract drifted")
        if np.any(~np.isfinite(self.token[valid])):
            raise ValueError("subject_vm ThoughtEvent token contains non-finite values")
        counts = self.parent_count.astype(np.int64)
        if np.any(counts > self.max_parent_count):
            raise ValueError("subject_vm ThoughtEvent parent count drifted")
        expected_child_reference_count = np.zeros_like(self.child_reference_count)
        for row, slot in zip(*np.nonzero(valid), strict=True):
            count = int(counts[row, slot])
            if np.any(self.parent_event_id[row, slot, :count] == 0):
                raise ValueError("subject_vm ThoughtEvent active parent ID is zero")
            if np.any(self.parent_event_id[row, slot, count:] != 0):
                raise ValueError("subject_vm ThoughtEvent parent padding is non-zero")
            if np.any(self.parent_weight[row, slot, count:] != 0.0):
                raise ValueError("subject_vm ThoughtEvent weight padding is non-zero")
            if np.any(~np.isfinite(self.parent_weight[row, slot, :count])):
                raise ValueError("subject_vm ThoughtEvent parent weight is non-finite")
            strict_lifecycle = self._strict_ancestry_lifecycle(int(row))
            for parent_id in self.parent_event_id[row, slot, :count].tolist():
                parent_key = int(parent_id)
                if parent_key == int(self.event_id[row, slot]):
                    raise ValueError("subject_vm ThoughtEvent cannot reference itself")
                parent_slot = self._event_slot(row, parent_key)
                if parent_slot is None:
                    if strict_lifecycle:
                        raise ValueError(
                            "subject_vm ThoughtEvent active parent identity is missing"
                        )
                    continue
                expected_child_reference_count[row, parent_slot] += np.uint32(1)
            relation_ids = self.event_relation_ids[row, slot]
            relation_ticks = self.event_relation_ticks[row, slot]
            relation_sources = self.event_relation_source_ids[row, slot]
            relation_targets = self.event_relation_target_ids[row, slot]
            relation_source_subjects = self.event_relation_source_subject_ids[row, slot]
            relation_target_subjects = self.event_relation_target_subject_ids[row, slot]
            relation_present = relation_ids != 0
            if np.any(relation_ticks[relation_present] < 0) or np.any(
                relation_ticks[relation_present] > self.event_tick[row, slot]
            ):
                raise ValueError("subject_vm ThoughtEvent relation provenance tick is invalid")
            if np.any(relation_sources[relation_present] == 0) or np.any(
                relation_targets[relation_present] == 0
            ) or np.any(
                relation_sources[relation_present]
                == relation_targets[relation_present]
            ):
                raise ValueError("subject_vm ThoughtEvent relation endpoints are invalid")
            if np.any(relation_source_subjects[relation_present] == 0) or np.any(
                relation_target_subjects[relation_present] == 0
            ):
                raise ValueError("subject_vm ThoughtEvent relation endpoint subjects are invalid")
            if np.unique(relation_ids[relation_present]).size != int(
                np.count_nonzero(relation_present)
            ):
                raise ValueError("subject_vm ThoughtEvent relation provenance ids are duplicated")
            if np.any(~relation_present & (relation_ticks != -1)) or np.any(
                ~relation_present & ((relation_sources != 0) | (relation_targets != 0))
            ):
                raise ValueError("subject_vm ThoughtEvent relation provenance padding is non-zero")
            if np.any(
                ~relation_present
                & ((relation_source_subjects != 0) | (relation_target_subjects != 0))
            ):
                raise ValueError(
                    "subject_vm ThoughtEvent relation endpoint subject padding is non-zero"
                )
        if np.any(~np.isfinite(self.address_key)):
            raise ValueError("subject_vm ThoughtEvent address key is non-finite")
        invalid = ~valid
        if np.any(self.address_key[invalid] != 0.0):
            raise ValueError("invalid subject_vm ThoughtEvent retained address key")
        if np.any(self.event_id[invalid] != 0):
            raise ValueError("invalid subject_vm ThoughtEvent retained identity")
        if np.any(self.cognition_ordinal[invalid] != 0):
            raise ValueError("invalid subject_vm ThoughtEvent retained cognition ordinal")
        if np.any(self.event_relation_ids[invalid] != 0) or np.any(
            self.event_relation_ticks[invalid] != -1
        ) or np.any(self.event_relation_source_ids[invalid] != 0) or np.any(
            self.event_relation_target_ids[invalid] != 0
        ) or np.any(self.event_relation_source_subject_ids[invalid] != 0) or np.any(
            self.event_relation_target_subject_ids[invalid] != 0
        ):
            raise ValueError("invalid subject_vm ThoughtEvent retained relation provenance")
        if np.any(self.parent_count[invalid] != 0) or np.any(
            self.parent_event_id[invalid] != 0
        ) or np.any(self.parent_weight[invalid] != 0.0):
            raise ValueError("invalid subject_vm ThoughtEvent retained ancestry")
        if np.any(self.child_reference_count[invalid] != 0):
            raise ValueError("invalid subject_vm ThoughtEvent retained child references")
        if not np.array_equal(
            self.child_reference_count, expected_child_reference_count
        ):
            raise ValueError("subject_vm ThoughtEvent child reference counts drifted")
        expected_counts = valid.sum(axis=1, dtype=np.uint32)
        if not np.array_equal(self.event_count, expected_counts):
            raise ValueError("subject_vm ThoughtEvent event_count drifted")

    def snapshot_state(self) -> dict[str, Any]:
        self.validate_internal()
        return {
            "schema": THOUGHT_EVENT_ARENA_SCHEMA,
            "entity_capacity": self.entity_capacity,
            "capacity_per_subject": self.capacity,
            "token_width": self.token_width,
            "address_width": self.address_width,
            "max_parent_count": self.max_parent_count,
            "retention_ticks": self.retention_ticks,
            "arrays": {
                name: getattr(self, name).copy() for name in self.snapshot_array_names()
            },
        }

    @classmethod
    def from_snapshot(
        cls,
        cfg: SubjectVMConfig,
        entity_capacity: int,
        payload: dict[str, Any],
    ) -> "SubjectVMThoughtEventArena":
        schema = payload.get("schema")
        if schema not in {
            THOUGHT_EVENT_ARENA_SCHEMA,
            THOUGHT_EVENT_ARENA_SCHEMA_V3,
            THOUGHT_EVENT_ARENA_SCHEMA_V2,
            THOUGHT_EVENT_ARENA_SCHEMA_V1,
        }:
            raise ValueError("unsupported subject_vm ThoughtEvent arena schema")
        result = cls(cfg, entity_capacity)
        expected = (
            result.entity_capacity,
            result.capacity,
            result.token_width,
            result.max_parent_count,
            result.retention_ticks,
        )
        actual = (
            int(payload.get("entity_capacity", -1)),
            int(payload.get("capacity_per_subject", -1)),
            int(payload.get("token_width", -1)),
            int(payload.get("max_parent_count", -1)),
            int(payload.get("retention_ticks", -1)),
        )
        if actual != expected:
            raise ValueError("subject_vm ThoughtEvent checkpoint capacity mismatch")
        if schema in {THOUGHT_EVENT_ARENA_SCHEMA, THOUGHT_EVENT_ARENA_SCHEMA_V3} and int(
            payload.get("address_width", -1)
        ) != result.address_width:
            raise ValueError("subject_vm ThoughtEvent checkpoint address width mismatch")
        arrays = payload.get("arrays")
        if not isinstance(arrays, dict):
            raise ValueError("subject_vm ThoughtEvent checkpoint arrays are missing")
        for name in result.snapshot_array_names():
            if name not in arrays:
                if name == "address_key" and schema == THOUGHT_EVENT_ARENA_SCHEMA_V1:
                    continue
                if name == "cognition_ordinal" and schema in {THOUGHT_EVENT_ARENA_SCHEMA_V1, THOUGHT_EVENT_ARENA_SCHEMA_V2}:
                    continue
                if name == "event_entity_tags":
                    continue  # pre-R4 checkpoints carry no entity tags; zeros default
                if name in {
                    "event_relation_ids",
                    "event_relation_ticks",
                    "event_relation_source_ids",
                    "event_relation_target_ids",
                    "event_relation_source_subject_ids",
                    "event_relation_target_subject_ids",
                } and schema != THOUGHT_EVENT_ARENA_SCHEMA:
                    continue  # pre-relation-provenance checkpoints default to empty
                raise ValueError(
                    f"subject_vm ThoughtEvent checkpoint is missing array {name}"
                )
            expected_array = getattr(result, name)
            restored = np.asarray(arrays[name], dtype=expected_array.dtype)
            if restored.shape != expected_array.shape:
                raise ValueError(
                    f"subject_vm ThoughtEvent checkpoint shape mismatch for {name}"
                )
            setattr(result, name, restored.copy())
        if schema in {
            THOUGHT_EVENT_ARENA_SCHEMA_V1,
            THOUGHT_EVENT_ARENA_SCHEMA_V2,
            THOUGHT_EVENT_ARENA_SCHEMA_V3,
        }:
            result.cognition_ordinal[result.event_valid] = THOUGHT_EVENT_FINAL_COGNITION_ORDINAL
        result.validate_internal()
        return result

    def clone(self) -> "SubjectVMThoughtEventArena":
        return type(self).from_snapshot(
            self.cfg, self.entity_capacity, self.snapshot_state()
        )

    def tag_event_entities(
        self,
        row: int,
        event_id: int,
        entity_ids,
    ) -> None:
        """Attach up to THOUGHT_EVENT_ENTITY_TAG_CAPACITY stable entity ids."""

        slot = self._event_slot(int(row), int(event_id))
        if slot is None:
            raise ValueError("entity tagging requires a retained event")
        values = np.asarray(entity_ids, dtype=np.uint64)
        if values.size > THOUGHT_EVENT_ENTITY_TAG_CAPACITY:
            raise ValueError("entity tag capacity exceeded")
        if np.any(values == 0):
            raise ValueError("entity tags must be positive stable ids")
        # Tagging is a replacement operation.  Clear the bounded sidecar first
        # so a shorter re-tag cannot retain stale identities from the previous
        # event/provenance write.
        self.event_entity_tags[int(row), slot] = 0
        self.event_entity_tags[int(row), slot, : values.size] = values

    def tag_event_relations(
        self,
        row: int,
        event_id: int,
        *,
        relation_event_ids,
        relation_event_ticks,
        source_entity_ids,
        target_entity_ids,
        source_subject_ids,
        target_subject_ids,
    ) -> None:
        """Attach explicit objective relation provenance to one retained event.

        Relation endpoints are copied only when supplied by an ordinary
        provenance owner.  This sidecar does not infer edges from co-occurring
        entity tags and cannot be rebound after the event has been tagged.
        """

        slot = self._event_slot(int(row), int(event_id))
        if slot is None:
            raise ValueError("relation tagging requires a retained event")
        relation_ids = np.asarray(relation_event_ids, dtype=np.uint64)
        relation_ticks = np.asarray(relation_event_ticks, dtype=np.int64)
        sources = np.asarray(source_entity_ids, dtype=np.uint64)
        targets = np.asarray(target_entity_ids, dtype=np.uint64)
        source_subjects = np.asarray(source_subject_ids, dtype=np.uint64)
        target_subjects = np.asarray(target_subject_ids, dtype=np.uint64)
        if any(
            value.ndim != 1
            or value.size > THOUGHT_EVENT_RELATION_TAG_CAPACITY
            for value in (
                relation_ids,
                relation_ticks,
                sources,
                targets,
                source_subjects,
                target_subjects,
            )
        ) or not (
            relation_ids.size
            == relation_ticks.size
            == sources.size
            == targets.size
            == source_subjects.size
            == target_subjects.size
        ):
            raise ValueError("relation provenance arrays must be bounded and aligned")
        if (
            np.any(relation_ids == 0)
            or np.any(sources == 0)
            or np.any(targets == 0)
            or np.any(source_subjects == 0)
            or np.any(target_subjects == 0)
        ):
            raise ValueError("relation provenance identities must be positive")
        if np.any(sources == targets):
            raise ValueError("relation provenance endpoints must differ")
        event_tick = int(self.event_tick[int(row), slot])
        if np.any(relation_ticks < 0) or np.any(relation_ticks > event_tick):
            raise ValueError("relation provenance tick must not be in the future")
        if np.unique(relation_ids).size != relation_ids.size:
            raise ValueError("relation provenance event ids must be unique")

        old_ids = self.event_relation_ids[int(row), slot]
        old_ticks = self.event_relation_ticks[int(row), slot]
        old_sources = self.event_relation_source_ids[int(row), slot]
        old_targets = self.event_relation_target_ids[int(row), slot]
        old_source_subjects = self.event_relation_source_subject_ids[int(row), slot]
        old_target_subjects = self.event_relation_target_subject_ids[int(row), slot]
        new_ids = np.zeros(THOUGHT_EVENT_RELATION_TAG_CAPACITY, dtype=np.uint64)
        new_ticks = np.full(THOUGHT_EVENT_RELATION_TAG_CAPACITY, -1, dtype=np.int64)
        new_sources = np.zeros(THOUGHT_EVENT_RELATION_TAG_CAPACITY, dtype=np.uint64)
        new_targets = np.zeros(THOUGHT_EVENT_RELATION_TAG_CAPACITY, dtype=np.uint64)
        new_source_subjects = np.zeros(
            THOUGHT_EVENT_RELATION_TAG_CAPACITY, dtype=np.uint64
        )
        new_target_subjects = np.zeros(
            THOUGHT_EVENT_RELATION_TAG_CAPACITY, dtype=np.uint64
        )
        new_ids[: relation_ids.size] = relation_ids
        new_ticks[: relation_ticks.size] = relation_ticks
        new_sources[: sources.size] = sources
        new_targets[: targets.size] = targets
        new_source_subjects[: source_subjects.size] = source_subjects
        new_target_subjects[: target_subjects.size] = target_subjects
        if np.any(old_ids != 0) and not (
            np.array_equal(old_ids, new_ids)
            and np.array_equal(old_ticks, new_ticks)
            and np.array_equal(old_sources, new_sources)
            and np.array_equal(old_targets, new_targets)
            and np.array_equal(old_source_subjects, new_source_subjects)
            and np.array_equal(old_target_subjects, new_target_subjects)
        ):
            raise ValueError("relation provenance cannot be rebound")
        self.event_relation_ids[int(row), slot] = new_ids
        self.event_relation_ticks[int(row), slot] = new_ticks
        self.event_relation_source_ids[int(row), slot] = new_sources
        self.event_relation_target_ids[int(row), slot] = new_targets
        self.event_relation_source_subject_ids[int(row), slot] = new_source_subjects
        self.event_relation_target_subject_ids[int(row), slot] = new_target_subjects

    def event_relation_provenance(self, row: int, event_id: int) -> tuple[np.ndarray, ...]:
        """Return exact-event relation sidecars for a selected event."""

        slot = self._event_slot(int(row), int(event_id))
        if slot is None:
            return tuple(
                array.copy()
                for array in (
                    np.zeros(THOUGHT_EVENT_RELATION_TAG_CAPACITY, dtype=np.uint64),
                    np.full(THOUGHT_EVENT_RELATION_TAG_CAPACITY, -1, dtype=np.int64),
                    np.zeros(THOUGHT_EVENT_RELATION_TAG_CAPACITY, dtype=np.uint64),
                    np.zeros(THOUGHT_EVENT_RELATION_TAG_CAPACITY, dtype=np.uint64),
                    np.zeros(THOUGHT_EVENT_RELATION_TAG_CAPACITY, dtype=np.uint64),
                    np.zeros(THOUGHT_EVENT_RELATION_TAG_CAPACITY, dtype=np.uint64),
                )
            )
        return (
            self.event_relation_ids[int(row), slot].copy(),
            self.event_relation_ticks[int(row), slot].copy(),
            self.event_relation_source_ids[int(row), slot].copy(),
            self.event_relation_target_ids[int(row), slot].copy(),
            self.event_relation_source_subject_ids[int(row), slot].copy(),
            self.event_relation_target_subject_ids[int(row), slot].copy(),
        )

    def event_slots_tagged_with(self, row: int, entity_id: int, *, before_tick: int, excluded_ids=()):
        """Retained strict-prior slots tagged with entity_id, newest first."""

        excluded = {int(v) for v in excluded_ids}
        candidates = np.flatnonzero(
            (self.event_entity_tags[int(row)] == np.uint64(entity_id)).any(axis=1)
            & self.event_valid[int(row)]
            & (self.event_tick[int(row)] < int(before_tick))
        )
        ordered = sorted(
            candidates.tolist(),
            key=lambda slot: (
                -int(self.event_tick[row, slot]),
                -int(self.cognition_ordinal[row, slot]),
                int(self.event_id[row, slot]),
            ),
        )
        return [sl for sl in ordered if int(self.event_id[row, sl]) not in excluded]

    def select_multi_evidence_events(
        self,
        row: int,
        *,
        tick: int,
        k: int,
        visited_ids=(),
        entity_tag: int | None = None,
    ):
        """R4 bounded ordered strict-prior selection (newest-first, deterministic).

        Excludes visited ids, optionally filters by an entity tag, never
        falls back to latest-prior on zero matches, and consumes no random
        numbers.  Returns a list of ``(event_id, tick, slot)`` with at most
        ``k`` entries.
        """

        if int(k) <= 0:
            raise ValueError("multi-evidence selection requires positive k")
        excluded = {int(v) for v in visited_ids}
        candidates = np.flatnonzero(
            self.event_valid[int(row)]
            & (self.event_tick[int(row)] < int(tick))
        )
        if entity_tag is not None:
            tagged = (
                self.event_entity_tags[int(row)] == np.uint64(entity_tag)
            ).any(axis=1)
            candidates = candidates[tagged[candidates]]
        ordered = sorted(
            candidates.tolist(),
            key=lambda sl: (
                -int(self.event_tick[row, sl]),
                -int(self.cognition_ordinal[row, sl]),
                int(self.event_id[row, sl]),
            ),
        )
        results = []
        for sl in ordered:
            eid = int(self.event_id[row, sl])
            if eid in excluded:
                continue
            results.append((eid, int(self.event_tick[row, sl]), sl))
            if len(results) >= int(k):
                break
        return results

    def _multi_recall_content(
        self,
        raw_block: np.ndarray,
        event_ids: np.ndarray,
        *,
        tick: int,
    ) -> np.ndarray:
        """Apply the existing neutral recall content controls per event."""

        raw = np.asarray(raw_block, dtype=np.float32)
        ids = np.asarray(event_ids, dtype=np.uint64)
        if raw.ndim != 3 or raw.shape[0:2] != ids.shape or raw.shape[2] != self.token_width:
            raise ValueError("subject_vm multi-evidence token block shape mismatch")
        selected = ids != 0
        mode = str(self.cfg.thought_event.recall.content_mode)
        if mode == "identity":
            recalled = raw.copy()
        elif mode == "rotate-one-coordinate-control":
            recalled = np.roll(raw, shift=1, axis=2)
        elif mode == "zero-content-control":
            recalled = np.zeros_like(raw)
        elif mode == "deterministic-cross-subject-shuffle-control":
            recalled = raw.copy()
            active = np.flatnonzero(np.any(selected, axis=1))
            if active.size > 1:
                keys = ids[active, 0].astype(np.uint64, copy=True)
                with np.errstate(over="ignore"):
                    keys ^= np.uint64(int(tick)) * np.uint64(0x9E3779B97F4A7C15)
                    keys ^= keys >> np.uint64(30)
                    keys *= np.uint64(0xBF58476D1CE4E5B9)
                    keys ^= keys >> np.uint64(27)
                order = active[np.argsort(keys, kind="stable")]
                recalled[order] = raw[np.roll(order, 1)]
            elif active.size == 1:
                recalled[active[0]] = 0.0
        else:
            raise ValueError("unsupported subject_vm ThoughtEvent recall content mode")
        recalled[~selected] = 0.0
        return recalled

    def _build_multi_recall_selection(
        self,
        *,
        rows: np.ndarray,
        tick: int,
        event_slots: list[list[int]],
        similarities: np.ndarray | None = None,
        request_source: str = "",
        query_schema: str = "",
    ) -> SubjectVMThoughtEventRecallSelectionBatch:
        normalized = self._rows(rows)
        k = int(self.cfg.thought_event.recall.multi_evidence_max_results)
        if k <= 0:
            raise ValueError("multi-evidence selection requires positive configured K")
        count = int(normalized.size)
        ids = np.zeros((count, k), dtype=np.uint64)
        ticks = np.full((count, k), -1, dtype=np.int64)
        raw_block = np.zeros((count, k, self.token_width), dtype=np.float32)
        for index, row in enumerate(normalized.tolist()):
            for slot_index, slot in enumerate(event_slots[index][:k]):
                ids[index, slot_index] = self.event_id[row, slot]
                ticks[index, slot_index] = self.event_tick[row, slot]
                raw_block[index, slot_index] = self.token[row, slot]
        selected = ids[:, 0] != 0
        primary_ids = ids[:, 0].copy()
        primary_ticks = ticks[:, 0].copy()
        primary_raw = raw_block[:, 0].copy()
        recalled_block = self._multi_recall_content(raw_block, ids, tick=int(tick))
        primary_recalled = recalled_block[:, 0].copy()
        return SubjectVMThoughtEventRecallSelectionBatch(
            tick=int(tick),
            rows=normalized.copy(),
            selected=selected,
            event_ids=primary_ids,
            event_ticks=primary_ticks,
            raw_tokens=primary_raw,
            recalled_tokens=primary_recalled,
            content_mode=str(self.cfg.thought_event.recall.content_mode),
            similarities=(None if similarities is None else np.asarray(similarities, dtype=np.float32)),
            request_source=str(request_source),
            query_schema=str(query_schema),
            multi_event_ids=ids,
            multi_event_ticks=ticks,
            recalled_token_block=recalled_block.reshape(count, k * self.token_width),
        )

    def select_multi_evidence_fact_addressed_prior(
        self,
        rows: np.ndarray,
        *,
        tick: int,
        current_address_keys: np.ndarray,
        accounting: SubjectVMThoughtEventRecallAccounting,
        eligible: np.ndarray | None = None,
    ) -> SubjectVMThoughtEventRecallSelectionBatch:
        """Select up to K fact-addressed strict-prior events by existing cosine order."""

        normalized = self._rows(rows)
        keys = np.asarray(current_address_keys, dtype=np.float32)
        if keys.shape != (normalized.size, self.address_width):
            raise ValueError("subject_vm current recall address key shape mismatch")
        eligible_mask = np.ones(normalized.size, dtype=bool) if eligible is None else np.asarray(eligible, dtype=bool)
        if eligible_mask.shape != (normalized.size,):
            raise ValueError("subject_vm ThoughtEvent recall eligible mask must align with rows")
        now = int(tick)
        latest_allowed_tick = now - int(self.cfg.thought_event.recall.min_age_ticks)
        event_slots: list[list[int]] = []
        similarity_values = np.zeros(normalized.size, dtype=np.float32)
        for index, row in enumerate(normalized.tolist()):
            chosen: list[tuple[float, int, int, int, int]] = []
            if eligible_mask[index]:
                query = keys[index].astype(np.float64, copy=True)
                query[0] = 0.0
                query_norm = float(np.linalg.norm(query))
                if query_norm > 0.0:
                    candidates = np.flatnonzero(
                        self.event_valid[row]
                        & (self.event_tick[row] <= np.int64(latest_allowed_tick))
                    )
                    candidate_keys = self.address_key[row, candidates].astype(np.float64, copy=True)
                    if candidates.size:
                        candidate_keys[:, 0] = 0.0
                        norms = np.linalg.norm(candidate_keys, axis=1)
                        for local, candidate_norm in enumerate(norms.tolist()):
                            if candidate_norm == 0.0:
                                continue
                            score = float(np.dot(candidate_keys[local], query) / (candidate_norm * query_norm))
                            slot = int(candidates[local])
                            chosen.append(
                                (
                                    score,
                                    int(self.event_tick[row, slot]),
                                    int(self.cognition_ordinal[row, slot]),
                                    int(self.event_id[row, slot]),
                                    slot,
                                )
                            )
            chosen.sort(key=lambda item: (-item[0], -item[1], -item[2], -item[3]))
            event_slots.append([item[4] for item in chosen])
            if chosen:
                similarity_values[index] = np.float32(chosen[0][0])
        selected_count = sum(min(len(value), int(self.cfg.thought_event.recall.multi_evidence_max_results)) for value in event_slots)
        accounting.recall_calls += 1
        accounting.requested_rows += int(np.count_nonzero(eligible_mask))
        accounting.candidate_slots_scanned += int(np.count_nonzero(eligible_mask)) * self.capacity
        accounting.selected_events += int(selected_count)
        accounting.read_coordinates += int(selected_count) * self.token_width
        accounting.counted_search_cost_units += int(np.count_nonzero(eligible_mask)) * self.capacity * int(self.cfg.thought_event.recall.search_per_slot_cost_units)
        accounting.counted_read_cost_units += int(selected_count) * (
            int(self.cfg.thought_event.recall.read_base_cost_units)
            + self.token_width * int(self.cfg.thought_event.recall.read_per_coordinate_cost_units)
        )
        accounting.last_recall_tick = now
        return self._build_multi_recall_selection(
            rows=normalized,
            tick=now,
            event_slots=event_slots,
            similarities=similarity_values,
            query_schema="fact-addressed-multi-evidence",
        )

    def select_multi_evidence_latent_token_query_prior(
        self,
        rows: np.ndarray,
        *,
        tick: int,
        request: SubjectVMThoughtEventRecallRequest,
        accounting: SubjectVMThoughtEventRecallAccounting,
        eligible: np.ndarray | None = None,
    ) -> SubjectVMThoughtEventRecallSelectionBatch:
        """Select up to K latent-query events using the existing rank primitive."""

        normalized = self._rows(rows)
        normalized_request = request.normalized(row_count=int(normalized.size), token_width=int(self.token_width))
        eligible_mask = np.ones(normalized.size, dtype=bool) if eligible is None else np.asarray(eligible, dtype=bool)
        if eligible_mask.shape != (normalized.size,):
            raise ValueError("subject_vm ThoughtEvent recall eligible mask must align with rows")
        requested = np.asarray(normalized_request.requested, dtype=bool) & eligible_mask
        latest_allowed_tick = int(tick) - int(self.cfg.thought_event.recall.min_age_ticks)
        event_slots: list[list[int]] = []
        similarities = np.zeros(normalized.size, dtype=np.float32)
        for index, row in enumerate(normalized.tolist()):
            if not requested[index]:
                event_slots.append([])
                continue
            valid = self.event_valid[row] & (self.event_tick[row] <= np.int64(latest_allowed_tick))
            excluded_event_ids = {int(normalized_request.excluded_event_ids[index])}
            history = normalized_request.excluded_event_id_history
            if history is not None and history.shape[1]:
                excluded_event_ids.update(
                    int(value) for value in history[index].tolist()
                )
            excluded_event_ids.discard(0)
            for excluded in excluded_event_ids:
                valid &= self.event_id[row] != np.uint64(excluded)
            if bool(normalized_request.address_invalid[index]):
                event_slots.append([])
                continue
            entity_address = int(normalized_request.address_entity_ids[index])
            if entity_address:
                valid &= (
                    self.event_entity_tags[row] == np.uint64(entity_address)
                ).any(axis=1)
            relation_address = int(normalized_request.address_relation_event_ids[index])
            if relation_address:
                valid &= (
                    self.event_relation_ids[row] == np.uint64(relation_address)
                ).any(axis=1)
            exact_event_id = int(normalized_request.address_event_ids[index])
            if exact_event_id:
                valid &= self.event_id[row] == np.uint64(exact_event_id)
                valid &= self.event_tick[row] == np.int64(
                    normalized_request.address_event_ticks[index]
                )
                exact_slots = np.flatnonzero(valid)
                event_slots.append(
                    [int(exact_slots[0])] if exact_slots.size == 1 else []
                )
                # Exact identity lookup is intentionally unscored.
                similarities[index] = np.float32(0.0)
                continue
            ranked = rank_token_similarity_candidates(
                query_token=normalized_request.query_tokens[index],
                historical_tokens=self.token[row],
                event_valid=valid,
                event_ticks=self.event_tick[row],
                event_ids=self.event_id[row],
                event_ordinals=self.cognition_ordinal[row],
                coordinate_mask=normalized_request.query_coordinate_mask[index],
                tie_break="latest",
            )
            ranked = tuple(
                candidate
                for candidate in ranked
                if float(candidate.similarity) >= float(self.cfg.thought_event.recall.query_similarity_threshold)
            )
            event_slots.append([int(candidate.slot) for candidate in ranked])
            if ranked:
                similarities[index] = np.float32(ranked[0].similarity)
        selected_count = sum(min(len(value), int(self.cfg.thought_event.recall.multi_evidence_max_results)) for value in event_slots)
        requested_count = int(np.count_nonzero(requested))
        accounting.recall_calls += 1
        accounting.requested_rows += requested_count
        accounting.candidate_slots_scanned += requested_count * self.capacity
        accounting.selected_events += int(selected_count)
        accounting.read_coordinates += int(selected_count) * self.token_width
        accounting.counted_search_cost_units += requested_count * self.capacity * int(self.cfg.thought_event.recall.search_per_slot_cost_units)
        accounting.counted_read_cost_units += int(selected_count) * (
            int(self.cfg.thought_event.recall.read_base_cost_units)
            + self.token_width * int(self.cfg.thought_event.recall.read_per_coordinate_cost_units)
        )
        accounting.last_recall_tick = int(tick)
        return self._build_multi_recall_selection(
            rows=normalized,
            tick=int(tick),
            event_slots=event_slots,
            similarities=similarities,
            request_source=normalized_request.request_source,
            query_schema=normalized_request.query_schema,
        )

    def diagnostics(self) -> dict[str, Any]:
        return {
            "schema": THOUGHT_EVENT_ARENA_SCHEMA,
            "capacity_per_subject": self.capacity,
            "token_width": self.token_width,
            "address_width": self.address_width,
            "max_parent_count": self.max_parent_count,
            "retention_ticks": self.retention_ticks,
            "allocated_nbytes": self.allocated_nbytes(),
            "stored_events": int(np.count_nonzero(self.event_valid)),
            "stored_parent_links": int(np.sum(self.parent_count, dtype=np.uint64)),
            "stored_relation_provenance": int(
                np.count_nonzero(self.event_relation_ids)
            ),
            "relation_provenance_inferred": False,
            "objective_fact_fields": False,
            "action_fields": False,
            "forward_recall_enabled": bool(self.cfg.thought_event_recall_enabled),
            "runtime_feedback_enabled": bool(self.cfg.thought_event_recall_enabled),
            "recall_schema": self.cfg.thought_event.recall.schema,
            "recall_content_mode": self.cfg.thought_event.recall.content_mode,
            "counted_cost_only": True,
        }


__all__ = [
    "THOUGHT_EVENT_ARENA_SCHEMA",
    "THOUGHT_EVENT_ARENA_SCHEMA_V1",
    "THOUGHT_EVENT_ARENA_SCHEMA_V2",
    "THOUGHT_EVENT_ARENA_SCHEMA_V3",
    "THOUGHT_EVENT_ENTITY_TAG_CAPACITY",
    "THOUGHT_EVENT_RELATION_TAG_CAPACITY",
    "THOUGHT_EVENT_FINAL_COGNITION_ORDINAL",
    "THOUGHT_EVENT_INTERNAL_DOMAIN_BIT",
    "THOUGHT_EVENT_INTERNAL_MAX_ENTITY_ID",
    "THOUGHT_EVENT_INTERNAL_MAX_TICK",
    "THOUGHT_EVENT_INTERNAL_MAX_ORDINAL",
    "make_internal_thought_event_ids",
    "SubjectVMThoughtEventAccounting",
    "SubjectVMThoughtEventAppendBatch",
    "SubjectVMThoughtEventArena",
    "SubjectVMThoughtEventRecallAccounting",
    "SubjectVMThoughtEventRecallSelectionBatch",
]
