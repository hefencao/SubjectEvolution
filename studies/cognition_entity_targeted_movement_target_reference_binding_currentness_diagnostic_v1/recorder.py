"""Streaming study-local target-reference binding/currentness recorder.

The wrapper observes immutable inputs/outputs of existing production seams. It
never alters arguments, return values, ordering, random streams, working-set
state, policy, movement, or settlement. Per-cognition records are held only
within the current world tick; the persisted payload is bounded aggregation.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import asdict, dataclass, field
from typing import Any, Iterator

import numpy as np

from se.policy import Action
import se.subject_vm.runtime as subject_runtime_module
import se.runtime.entity_targeted_movement as movement_module

REFERENCE_AGE_BUCKETS = 24
ACCOUNTING_FIELDS = (
    "rows_seen",
    "emitted_candidates",
    "silent_rows",
    "ambiguous_action_rows",
    "ambiguous_argument_rows",
    "objective_item_continuation_rows",
    "objective_item_continuation_drops",
    "objective_item_target_conflicts",
)

METRICS = (
    "move_social_candidate",
    "move_social_external_reference_any",
    "move_social_current_external_reference_any",
    "move_social_entity_token_zero",
    "move_social_entity_token_single",
    "move_social_entity_token_multi",
    "move_social_single_self_selection",
    "move_social_single_external_selection",
    "move_social_single_external_selected_present",
    "move_social_single_external_selected_empty",
    "move_social_direct_external_bound",
    "move_social_objective_item_external_bound",
    "move_social_other_external_bound",
    "move_social_external_bound",
    "move_social_self_bound",
    "move_social_external_bound_current",
    "move_social_external_bound_retained_only",
    "ordinary_match_move_social_unbound",
    "ordinary_match_move_social_external",
    "ordinary_match_move_social_self",
    "movement_requested",
    "movement_requested_external",
    "movement_requested_self",
    "movement_requested_external_prebind_current",
    "movement_requested_external_prebind_retained_only",
    "movement_current_observed",
    "movement_current_observed_external",
    "movement_valid_target",
    "movement_valid_external",
    "movement_invalid_external",
    "movement_requested_external_prebind_current_and_current",
    "movement_requested_external_prebind_current_but_not_current",
    "movement_requested_external_prebind_retained_and_current",
    "movement_requested_external_prebind_retained_and_not_current",
    "movement_target_is_self",
)


def _key(tick: int, ordinal: int, row: int) -> tuple[int, int, int]:
    return (int(tick), int(ordinal), int(row))


@dataclass
class TargetReferenceBindingCurrentnessAccumulator:
    bind_calls: int = 0
    derive_calls: int = 0
    movement_calls: int = 0
    counts: dict[str, int] = field(default_factory=lambda: {name: 0 for name in METRICS})
    first_hit_tick: dict[str, int | None] = field(default_factory=lambda: {name: None for name in METRICS})
    external_bound_age_histogram: list[int] = field(default_factory=lambda: [0] * REFERENCE_AGE_BUCKETS)
    requested_external_age_histogram: list[int] = field(default_factory=lambda: [0] * REFERENCE_AGE_BUCKETS)
    candidate_route_accounting_totals: dict[str, int] = field(
        default_factory=lambda: {name: 0 for name in ACCOUNTING_FIELDS}
    )
    duplicate_bind_keys: int = 0
    derive_without_bind: int = 0
    candidate_without_prebind: int = 0
    movement_without_candidate: int = 0
    stale_candidate_tick: int = 0
    prebind_left_unconsumed: int = 0
    candidate_records_flushed_without_route: int = 0
    max_pending_prebind_records: int = 0
    max_pending_candidate_records: int = 0
    _pending_prebind: dict[tuple[int, int, int], dict[str, Any]] = field(default_factory=dict)
    _candidate_records: dict[tuple[int, int, int], dict[str, Any]] = field(default_factory=dict)

    def _add(self, name: str, tick: int, value: int = 1) -> None:
        amount = int(value)
        if amount <= 0:
            return
        self.counts[name] += amount
        if self.first_hit_tick[name] is None:
            self.first_hit_tick[name] = int(tick)

    def _age(self, histogram: list[int], age: int) -> None:
        value = int(age)
        if not 0 <= value < REFERENCE_AGE_BUCKETS:
            raise ValueError(f"selected external reference age outside retained range: {value}")
        histogram[value] += 1

    def observe_prebind(self, operation: Any, view: Any, activation_cfg: Any) -> None:
        if self._pending_prebind:
            self.prebind_left_unconsumed += len(self._pending_prebind)
            raise ValueError("previous pre-bind records were not consumed by candidate derivation")
        tokens = np.asarray(operation.operation_tokens, dtype=np.float32)
        emitted = np.asarray(operation.emitted, dtype=bool)
        rows = np.asarray(operation.rows, dtype=np.int32)
        ordinals = np.asarray(operation.cognition_ordinals, dtype=np.int32)
        entity_ports = np.asarray(activation_cfg.entity_reference_token_ports, dtype=np.int32)
        entity_ids = np.asarray(view.entity_ids, dtype=np.uint64)
        entity_observed = np.asarray(view.entity_observed, dtype=bool)
        last_seen = np.asarray(view.entity_last_seen_ticks, dtype=np.int64)
        tick = int(operation.tick)
        if tokens.shape[0] != rows.size or entity_ids.shape[0] != rows.size:
            raise ValueError("pre-bind observer row alignment drift")
        for pos, row in enumerate(rows.tolist()):
            if not bool(emitted[pos]):
                continue
            key = _key(tick, int(ordinals[pos]), int(row))
            if key in self._pending_prebind:
                self.duplicate_bind_keys += 1
                raise ValueError(f"duplicate pre-bind cognition identity: {key}")
            external_present = entity_ids[pos, 1:] != 0
            external_current = external_present & entity_observed[pos, 1:]
            positive = tokens[pos, entity_ports] > 0.0
            token_count = int(np.count_nonzero(positive))
            selected_slot = int(np.argmax(positive)) if token_count == 1 else -1
            selected_present = bool(selected_slot >= 0 and int(entity_ids[pos, selected_slot]) != 0)
            selected_current = bool(selected_present and bool(entity_observed[pos, selected_slot]))
            selected_age = None
            if selected_present:
                selected_age = int(tick - int(last_seen[pos, selected_slot]))
                if selected_age < 0:
                    raise ValueError("selected working-set reference is from the future")
            self._pending_prebind[key] = {
                "tick": tick,
                "row": int(row),
                "ordinal": int(ordinals[pos]),
                "external_reference_any": bool(np.any(external_present)),
                "current_external_reference_any": bool(np.any(external_current)),
                "entity_token_count": token_count,
                "selected_slot": selected_slot,
                "selected_slot_self": selected_slot == 0,
                "selected_slot_external": selected_slot > 0,
                "selected_slot_present": selected_present,
                "selected_reference_current": selected_current,
                "selected_reference_retained_only": bool(selected_present and not selected_current),
                "selected_reference_age": selected_age,
                "slot_entity_ids": tuple(int(v) for v in entity_ids[pos].tolist()),
                "slot_observed": tuple(bool(v) for v in entity_observed[pos].tolist()),
                "slot_last_seen": tuple(int(v) for v in last_seen[pos].tolist()),
                "bound_entity": False,
                "bound_entity_id": 0,
                "bound_slot": -1,
                "bound_reference_current": False,
                "bound_reference_age": None,
                "binding_source": "none",
            }
        self.bind_calls += 1
        self.max_pending_prebind_records = max(self.max_pending_prebind_records, len(self._pending_prebind))

    def observe_postbind(self, bound_operation: Any) -> None:
        tick = int(bound_operation.tick)
        rows = np.asarray(bound_operation.rows, dtype=np.int32)
        ordinals = np.asarray(bound_operation.cognition_ordinals, dtype=np.int32)
        emitted = np.asarray(bound_operation.emitted, dtype=bool)
        slots = np.asarray(bound_operation.entity_reference_slots, dtype=np.int16)
        ids = np.asarray(bound_operation.entity_reference_entity_ids, dtype=np.uint64)
        for pos, row in enumerate(rows.tolist()):
            if not bool(emitted[pos]):
                continue
            record = self._pending_prebind.get(_key(tick, int(ordinals[pos]), int(row)))
            if record is None:
                raise ValueError("post-bind cognition identity missing pre-bind record")
            bound_slot = int(slots[pos])
            bound_id = int(ids[pos])
            bound = bool(bound_slot >= 0 and bound_id != 0)
            record["bound_entity"] = bound
            record["bound_entity_id"] = bound_id
            record["bound_slot"] = bound_slot
            if bound:
                slot_ids = record["slot_entity_ids"]
                slot_observed = record["slot_observed"]
                slot_last_seen = record["slot_last_seen"]
                if not 0 <= bound_slot < len(slot_ids) or int(slot_ids[bound_slot]) != bound_id:
                    raise ValueError("bound entity is not present in immutable pre-bind working-set view")
                record["bound_reference_current"] = bool(slot_observed[bound_slot])
                age = int(tick - int(slot_last_seen[bound_slot]))
                if age < 0:
                    raise ValueError("bound reference is from the future")
                record["bound_reference_age"] = age
                direct = (
                    int(record["entity_token_count"]) == 1
                    and int(record["selected_slot"]) == bound_slot
                    and bool(record["selected_slot_present"])
                )
                item_ids = np.asarray(bound_operation.objective_item_reference_ids, dtype=np.uint64)
                item_targets = np.asarray(
                    bound_operation.objective_item_target_entity_ids, dtype=np.uint64
                )
                item_continuation = bool(
                    int(item_ids[pos]) != 0 and int(item_targets[pos]) == bound_id
                )
                record["binding_source"] = (
                    "direct_entity_port"
                    if direct
                    else "objective_item_continuation"
                    if item_continuation
                    else "other"
                )

    def observe_candidates(self, batch: Any | None, accounting: Any, *, tick: int) -> None:
        self.derive_calls += 1
        if accounting is not None:
            payload = asdict(accounting)
            for name in ACCOUNTING_FIELDS:
                self.candidate_route_accounting_totals[name] += int(payload[name])
        if not self._pending_prebind:
            self.derive_without_bind += 1
            raise ValueError("candidate derivation occurred without pre-bind records")
        candidate_by_key: dict[tuple[int, int, int], tuple[int, int, int]] = {}
        if batch is not None:
            normalized = batch.normalized()
            rows = np.asarray(normalized.rows, dtype=np.int32)
            ordinals = np.asarray(normalized.cognition_ordinals, dtype=np.int32)
            actions = np.asarray(normalized.action_ids, dtype=np.int16)
            slots = np.asarray(normalized.entity_reference_slots, dtype=np.int16)
            ids = np.asarray(normalized.entity_reference_entity_ids, dtype=np.uint64)
            for pos, row in enumerate(rows.tolist()):
                candidate_by_key[_key(tick, int(ordinals[pos]), int(row))] = (
                    int(actions[pos]), int(slots[pos]), int(ids[pos])
                )
        for key, base in self._pending_prebind.items():
            candidate = candidate_by_key.get(key)
            if candidate is None:
                continue
            action_id, slot, entity_id = candidate
            if key[0] != int(tick):
                self.stale_candidate_tick += 1
                raise ValueError("candidate/pre-bind tick drift")
            row_record = {**base, "candidate_action": action_id, "candidate_slot": slot, "candidate_entity_id": entity_id}
            self._candidate_records[key] = row_record
            if action_id != int(Action.MOVE_SOCIAL):
                continue
            now = int(tick)
            self._add("move_social_candidate", now)
            if base["external_reference_any"]:
                self._add("move_social_external_reference_any", now)
            if base["current_external_reference_any"]:
                self._add("move_social_current_external_reference_any", now)
            token_count = int(base["entity_token_count"])
            if token_count == 0:
                self._add("move_social_entity_token_zero", now)
            elif token_count == 1:
                self._add("move_social_entity_token_single", now)
            else:
                self._add("move_social_entity_token_multi", now)
            if token_count == 1 and base["selected_slot_self"]:
                self._add("move_social_single_self_selection", now)
            if token_count == 1 and base["selected_slot_external"]:
                self._add("move_social_single_external_selection", now)
                if base["selected_slot_present"]:
                    self._add("move_social_single_external_selected_present", now)
                else:
                    self._add("move_social_single_external_selected_empty", now)
            target_bound = slot >= 0 and entity_id != 0
            if target_bound and slot > 0:
                self._add("move_social_external_bound", now)
                binding_source = str(base["binding_source"])
                if binding_source == "direct_entity_port":
                    self._add("move_social_direct_external_bound", now)
                elif binding_source == "objective_item_continuation":
                    self._add("move_social_objective_item_external_bound", now)
                else:
                    self._add("move_social_other_external_bound", now)
                age = base["bound_reference_age"]
                if age is None:
                    raise ValueError("external bound candidate lacks pre-bind reference age")
                self._age(self.external_bound_age_histogram, int(age))
                if base["bound_reference_current"]:
                    self._add("move_social_external_bound_current", now)
                else:
                    self._add("move_social_external_bound_retained_only", now)
            elif target_bound and slot == 0:
                self._add("move_social_self_bound", now)
            if bool(base["bound_entity"]) != bool(target_bound):
                raise ValueError("bound operation/candidate target identity drift")
        for key in candidate_by_key:
            if key not in self._pending_prebind:
                self.candidate_without_prebind += 1
                raise ValueError(f"candidate missing pre-bind identity: {key}")
        self._pending_prebind.clear()
        self.max_pending_candidate_records = max(self.max_pending_candidate_records, len(self._candidate_records))

    def observe_movement(self, intents: Any, plan: Any) -> None:
        self.movement_calls += 1
        route_raw = getattr(intents, "candidate_route", None)
        ordinals_raw = getattr(intents, "cognition_ordinal", None)
        candidate_action_raw = getattr(intents, "candidate_action_id", None)
        if route_raw is None or ordinals_raw is None or candidate_action_raw is None:
            self.candidate_records_flushed_without_route += len(self._candidate_records)
            self._candidate_records.clear()
            return
        route = np.asarray(route_raw, dtype=bool)
        ordinals = np.asarray(ordinals_raw, dtype=np.int32)
        candidate_action = np.asarray(candidate_action_raw, dtype=np.int16)
        rows = np.asarray(intents.carrier_index, dtype=np.int32)
        carrier_ids = np.asarray(intents.carrier_id, dtype=np.uint64)
        targets = np.asarray(intents.target_entity_id, dtype=np.uint64)
        action = np.asarray(intents.action, dtype=np.int16)
        requested = np.asarray(plan.requested, dtype=bool)
        current = np.asarray(plan.current_observed, dtype=bool)
        valid = np.asarray(plan.valid_target, dtype=bool)
        tick = int(intents.submit_tick)
        used: set[tuple[int, int, int]] = set()
        for pos in np.flatnonzero(route & (ordinals > 0)).tolist():
            key = _key(tick, int(ordinals[pos]), int(rows[pos]))
            record = self._candidate_records.get(key)
            if record is None:
                self.movement_without_candidate += 1
                raise ValueError(f"movement candidate route missing recorder identity: {key}")
            used.add(key)
            if int(candidate_action[pos]) != int(Action.MOVE_SOCIAL) or int(action[pos]) != int(Action.MOVE_SOCIAL):
                continue
            slot = int(record["candidate_slot"])
            target = int(record["candidate_entity_id"])
            if target == 0 or slot < 0:
                self._add("ordinary_match_move_social_unbound", tick)
            elif slot == 0:
                self._add("ordinary_match_move_social_self", tick)
            else:
                self._add("ordinary_match_move_social_external", tick)
            if bool(requested[pos]):
                self._add("movement_requested", tick)
                if target != 0 and target == int(carrier_ids[pos]):
                    self._add("movement_target_is_self", tick)
                if slot == 0 and target != 0:
                    self._add("movement_requested_self", tick)
                elif slot > 0 and target != 0:
                    self._add("movement_requested_external", tick)
                    age = record["bound_reference_age"]
                    if age is None:
                        raise ValueError("requested external target lacks pre-bind age")
                    self._age(self.requested_external_age_histogram, int(age))
                    if record["bound_reference_current"]:
                        self._add("movement_requested_external_prebind_current", tick)
                        if bool(current[pos]):
                            self._add("movement_requested_external_prebind_current_and_current", tick)
                        else:
                            self._add("movement_requested_external_prebind_current_but_not_current", tick)
                    else:
                        self._add("movement_requested_external_prebind_retained_only", tick)
                        if bool(current[pos]):
                            self._add("movement_requested_external_prebind_retained_and_current", tick)
                        else:
                            self._add("movement_requested_external_prebind_retained_and_not_current", tick)
                    if bool(current[pos]):
                        self._add("movement_current_observed_external", tick)
                    if bool(valid[pos]):
                        self._add("movement_valid_external", tick)
                    else:
                        self._add("movement_invalid_external", tick)
            if bool(current[pos]):
                self._add("movement_current_observed", tick)
            if bool(valid[pos]):
                self._add("movement_valid_target", tick)
        self.candidate_records_flushed_without_route += len(self._candidate_records) - len(used)
        self._candidate_records.clear()

    def assert_idle(self) -> None:
        if self._pending_prebind:
            raise RuntimeError("pre-bind records remain pending")
        if self._candidate_records:
            raise RuntimeError("candidate records remain pending")

    def payload(self) -> dict[str, Any]:
        self.assert_idle()
        return {
            "bind_calls": int(self.bind_calls),
            "derive_calls": int(self.derive_calls),
            "movement_calls": int(self.movement_calls),
            "counts": {name: int(self.counts[name]) for name in METRICS},
            "first_hit_tick": dict(self.first_hit_tick),
            "external_bound_age_histogram": [int(v) for v in self.external_bound_age_histogram],
            "requested_external_age_histogram": [int(v) for v in self.requested_external_age_histogram],
            "candidate_route_accounting_totals": {
                name: int(self.candidate_route_accounting_totals[name]) for name in ACCOUNTING_FIELDS
            },
            "alignment": {
                "duplicate_bind_keys": int(self.duplicate_bind_keys),
                "derive_without_bind": int(self.derive_without_bind),
                "candidate_without_prebind": int(self.candidate_without_prebind),
                "movement_without_candidate": int(self.movement_without_candidate),
                "stale_candidate_tick": int(self.stale_candidate_tick),
                "prebind_left_unconsumed": int(self.prebind_left_unconsumed),
            },
            "candidate_records_flushed_without_route": int(self.candidate_records_flushed_without_route),
            "max_pending_prebind_records": int(self.max_pending_prebind_records),
            "max_pending_candidate_records": int(self.max_pending_candidate_records),
        }


@contextmanager
def record_target_reference_binding_currentness(
    recorder: TargetReferenceBindingCurrentnessAccumulator | None = None,
) -> Iterator[TargetReferenceBindingCurrentnessAccumulator]:
    rec = recorder or TargetReferenceBindingCurrentnessAccumulator()
    original_bind = subject_runtime_module.bind_operation_references
    original_derive = subject_runtime_module.derive_action_candidates
    original_move = movement_module.mediate_current_observed_entity_targeted_move_social

    def wrapped_bind(operation, view, *, activation_cfg, accounting=None):
        rec.observe_prebind(operation, view, activation_cfg)
        out = original_bind(operation, view, activation_cfg=activation_cfg, accounting=accounting)
        rec.observe_postbind(out)
        return out

    def wrapped_derive(**kwargs):
        tick = None
        if rec._pending_prebind:
            tick = next(iter(rec._pending_prebind))[0]
        out = original_derive(**kwargs)
        if tick is None:
            rec.derive_without_bind += 1
            raise ValueError("derive wrapper has no pre-bind tick")
        batch, accounting = out
        rec.observe_candidates(batch, accounting, tick=int(tick))
        return batch, accounting

    def wrapped_move(**kwargs):
        out = original_move(**kwargs)
        _, _, plan = out
        rec.observe_movement(kwargs["intents"], plan)
        return out

    subject_runtime_module.bind_operation_references = wrapped_bind
    subject_runtime_module.derive_action_candidates = wrapped_derive
    movement_module.mediate_current_observed_entity_targeted_move_social = wrapped_move
    try:
        yield rec
    finally:
        subject_runtime_module.bind_operation_references = original_bind
        subject_runtime_module.derive_action_candidates = original_derive
        movement_module.mediate_current_observed_entity_targeted_move_social = original_move


__all__ = [
    "REFERENCE_AGE_BUCKETS",
    "ACCOUNTING_FIELDS",
    "METRICS",
    "TargetReferenceBindingCurrentnessAccumulator",
    "record_target_reference_binding_currentness",
]
