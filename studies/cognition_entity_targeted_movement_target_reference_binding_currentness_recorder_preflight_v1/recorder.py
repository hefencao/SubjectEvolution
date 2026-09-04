"""Study-local pre-bind target-reference/currentness recorder.

The context manager wraps production functions only to read their immutable inputs
and returned outputs. It never changes arguments, return values, ordering, RNG,
working-set state, policy, world settlement, or target selection.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any, Iterator

import numpy as np

from se.policy import Action
import se.subject_vm.runtime as subject_runtime_module
import se.runtime.entity_targeted_movement as movement_module


def _key(tick: int, ordinal: int, row: int) -> tuple[int, int, int]:
    return (int(tick), int(ordinal), int(row))


@dataclass
class TargetReferenceBindingCurrentnessRecorder:
    bind_calls: int = 0
    derive_calls: int = 0
    movement_calls: int = 0
    rows: dict[tuple[int, int, int], dict[str, Any]] = field(default_factory=dict)
    duplicate_bind_keys: int = 0
    derive_without_bind: int = 0
    movement_without_candidate: int = 0
    _pending_tick: int | None = None

    def observe_prebind(self, operation: Any, view: Any, activation_cfg: Any) -> None:
        tokens = np.asarray(operation.operation_tokens, dtype=np.float32)
        emitted = np.asarray(operation.emitted, dtype=bool)
        rows = np.asarray(operation.rows, dtype=np.int32)
        ordinals = np.asarray(operation.cognition_ordinals, dtype=np.int32)
        entity_ports = np.asarray(activation_cfg.entity_reference_token_ports, dtype=np.int32)
        action_ports = np.asarray(activation_cfg.candidate_action_token_ports, dtype=np.int32)
        entity_ids = np.asarray(view.entity_ids, dtype=np.uint64)
        entity_observed = np.asarray(view.entity_observed, dtype=bool)
        last_seen = np.asarray(view.entity_last_seen_ticks, dtype=np.int64)
        tick = int(operation.tick)
        if tokens.shape[0] != rows.size or entity_ids.shape[0] != rows.size:
            raise ValueError("pre-bind observer row alignment drift")
        for pos, row in enumerate(rows.tolist()):
            if not bool(emitted[pos]):
                continue
            k = _key(tick, int(ordinals[pos]), int(row))
            if k in self.rows:
                self.duplicate_bind_keys += 1
                raise ValueError(f"duplicate pre-bind cognition identity: {k}")
            ext_present = entity_ids[pos, 1:] != 0
            ext_current = ext_present & entity_observed[pos, 1:]
            entity_positive = tokens[pos, entity_ports] > 0.0
            entity_count = int(np.count_nonzero(entity_positive))
            action_positive = tokens[pos, action_ports] > 0.0
            action_count = int(np.count_nonzero(action_positive))
            action_id = int(np.argmax(action_positive)) if action_count == 1 else -1
            slot = int(np.argmax(entity_positive)) if entity_count == 1 else -1
            slot_present = bool(slot >= 0 and int(entity_ids[pos, slot]) != 0)
            slot_current = bool(slot_present and bool(entity_observed[pos, slot]))
            age = None
            if slot_present:
                age = int(tick - int(last_seen[pos, slot]))
                if age < 0:
                    raise ValueError("pre-bind selected reference is from the future")
            self.rows[k] = {
                "tick": tick,
                "cognition_ordinal": int(ordinals[pos]),
                "row": int(row),
                "move_social_action_token": bool(action_id == int(Action.MOVE_SOCIAL)),
                "action_token_count": action_count,
                "external_reference_any": bool(np.any(ext_present)),
                "current_external_reference_any": bool(np.any(ext_current)),
                "entity_token_count": entity_count,
                "entity_token_zero": entity_count == 0,
                "entity_token_single": entity_count == 1,
                "entity_token_multi": entity_count > 1,
                "selected_slot": slot,
                "selected_slot_self": slot == 0,
                "selected_slot_external": slot > 0,
                "selected_slot_present": slot_present,
                "selected_reference_current": slot_current,
                "selected_reference_retained_only": bool(slot_present and not slot_current),
                "selected_reference_age": age,
                "bound_entity": False,
                "bound_entity_id": 0,
                "candidate_emitted": False,
                "move_social_candidate": False,
                "move_social_target_bound_candidate": False,
                "movement_requested": False,
                "movement_current_observed": False,
                "movement_valid_target": False,
                "movement_target_is_self": False,
            }
        self.bind_calls += 1
        self._pending_tick = tick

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
            rec = self.rows[_key(tick, int(ordinals[pos]), int(row))]
            rec["bound_entity"] = bool(int(slots[pos]) >= 0 and int(ids[pos]) != 0)
            rec["bound_entity_id"] = int(ids[pos])

    def observe_candidates(self, batch: Any | None, *, tick: int) -> None:
        self.derive_calls += 1
        if batch is None:
            return
        normalized = batch.normalized()
        rows = np.asarray(normalized.rows, dtype=np.int32)
        ordinals = np.asarray(normalized.cognition_ordinals, dtype=np.int32)
        actions = np.asarray(normalized.action_ids, dtype=np.int16)
        slots = np.asarray(normalized.entity_reference_slots, dtype=np.int16)
        ids = np.asarray(normalized.entity_reference_entity_ids, dtype=np.uint64)
        for pos, row in enumerate(rows.tolist()):
            k = _key(tick, int(ordinals[pos]), int(row))
            rec = self.rows.get(k)
            if rec is None:
                self.derive_without_bind += 1
                continue
            rec["candidate_emitted"] = True
            rec["move_social_candidate"] = bool(int(actions[pos]) == int(Action.MOVE_SOCIAL))
            rec["move_social_target_bound_candidate"] = bool(
                rec["move_social_candidate"] and int(slots[pos]) >= 0 and int(ids[pos]) != 0
            )

    def observe_movement(self, intents: Any, plan: Any) -> None:
        self.movement_calls += 1
        route = getattr(intents, "candidate_route", None)
        ordinals_raw = getattr(intents, "cognition_ordinal", None)
        if route is None or ordinals_raw is None:
            return
        route = np.asarray(route, dtype=bool)
        ordinals = np.asarray(ordinals_raw, dtype=np.int32)
        rows = np.asarray(intents.carrier_index, dtype=np.int32)
        carrier_ids = np.asarray(intents.carrier_id, dtype=np.uint64)
        targets = np.asarray(intents.target_entity_id, dtype=np.uint64)
        requested = np.asarray(plan.requested, dtype=bool)
        current = np.asarray(plan.current_observed, dtype=bool)
        valid = np.asarray(plan.valid_target, dtype=bool)
        tick = int(intents.submit_tick)
        for pos in np.flatnonzero(route & (ordinals > 0)).tolist():
            k = _key(tick, int(ordinals[pos]), int(rows[pos]))
            rec = self.rows.get(k)
            if rec is None:
                self.movement_without_candidate += 1
                continue
            rec["movement_requested"] = bool(requested[pos])
            rec["movement_current_observed"] = bool(current[pos])
            rec["movement_valid_target"] = bool(valid[pos])
            rec["movement_target_is_self"] = bool(
                int(targets[pos]) != 0 and int(targets[pos]) == int(carrier_ids[pos])
            )

    def payload(self) -> dict[str, Any]:
        records = list(self.rows.values())
        def count(name: str) -> int:
            return int(sum(bool(row[name]) for row in records))
        move = [row for row in records if row["move_social_candidate"]]
        bound_move = [row for row in records if row["move_social_target_bound_candidate"]]
        ages = [int(row["selected_reference_age"]) for row in bound_move if row["selected_reference_age"] is not None]
        return {
            "bind_calls": int(self.bind_calls),
            "derive_calls": int(self.derive_calls),
            "movement_calls": int(self.movement_calls),
            "record_count": len(records),
            "duplicate_bind_keys": int(self.duplicate_bind_keys),
            "derive_without_bind": int(self.derive_without_bind),
            "movement_without_candidate": int(self.movement_without_candidate),
            "counts": {
                "external_reference_any": count("external_reference_any"),
                "current_external_reference_any": count("current_external_reference_any"),
                "entity_token_zero": count("entity_token_zero"),
                "entity_token_single": count("entity_token_single"),
                "entity_token_multi": count("entity_token_multi"),
                "selected_slot_present": count("selected_slot_present"),
                "selected_slot_self": count("selected_slot_self"),
                "selected_slot_external": count("selected_slot_external"),
                "selected_reference_current": count("selected_reference_current"),
                "selected_reference_retained_only": count("selected_reference_retained_only"),
                "bound_entity": count("bound_entity"),
                "candidate_emitted": count("candidate_emitted"),
                "move_social_candidate": count("move_social_candidate"),
                "move_social_target_bound_candidate": count("move_social_target_bound_candidate"),
                "movement_requested": count("movement_requested"),
                "movement_current_observed": count("movement_current_observed"),
                "movement_valid_target": count("movement_valid_target"),
                "movement_target_is_self": count("movement_target_is_self"),
            },
            "move_social_candidate_count": len(move),
            "target_bound_move_social_count": len(bound_move),
            "selected_reference_age_min": min(ages) if ages else None,
            "selected_reference_age_max": max(ages) if ages else None,
        }


@contextmanager
def record_target_reference_binding_currentness(
    recorder: TargetReferenceBindingCurrentnessRecorder | None = None,
) -> Iterator[TargetReferenceBindingCurrentnessRecorder]:
    rec = recorder or TargetReferenceBindingCurrentnessRecorder()
    original_bind = subject_runtime_module.bind_operation_references
    original_derive = subject_runtime_module.derive_action_candidates
    original_move = movement_module.mediate_current_observed_entity_targeted_move_social

    def wrapped_bind(operation, view, *, activation_cfg, accounting=None):
        rec.observe_prebind(operation, view, activation_cfg)
        out = original_bind(operation, view, activation_cfg=activation_cfg, accounting=accounting)
        rec.observe_postbind(out)
        return out

    def wrapped_derive(**kwargs):
        if rec._pending_tick is None:
            rec.derive_without_bind += 1
            return original_derive(**kwargs)
        tick = int(rec._pending_tick)
        out = original_derive(**kwargs)
        batch, accounting = out
        rec.observe_candidates(batch, tick=tick)
        rec._pending_tick = None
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
        rec._pending_tick = None


__all__ = [
    "TargetReferenceBindingCurrentnessRecorder",
    "record_target_reference_binding_currentness",
]
