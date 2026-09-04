"""Study-local post-step request-formation funnel recorder.

Reads existing current-tick SubjectVM candidate/accounting and canonical intent
provenance only. It never wraps, patches, ranks, selects, or writes runtime state.
"""
from __future__ import annotations
from dataclasses import asdict, dataclass, field
from typing import Any
import numpy as np
from se.policy import Action

STAGES = (
    "operation_emitted",
    "candidate_emitted_any",
    "move_social_candidate",
    "move_social_target_bound_candidate",
    "ordinary_move_social_match",
    "candidate_route_target_bound",
    "requested",
)
ACCOUNTING_FIELDS = (
    "rows_seen", "emitted_candidates", "silent_rows", "ambiguous_action_rows",
    "ambiguous_argument_rows", "objective_item_continuation_rows",
    "objective_item_continuation_drops", "objective_item_target_conflicts",
)

@dataclass
class RequestFormationAccumulator:
    calls: int = 0
    stage_counts: dict[str, int] = field(default_factory=lambda: {k: 0 for k in STAGES})
    first_hit_tick: dict[str, int | None] = field(default_factory=lambda: {k: None for k in STAGES})
    accounting_totals: dict[str, int] = field(default_factory=lambda: {k: 0 for k in ACCOUNTING_FIELDS})
    candidate_route_any_rows: int = 0

    def observe(self, simulation: Any, *, tick: int | None = None) -> dict[str, int]:
        runtime = simulation.subject_vm
        operation = runtime.last_emitted_cognition_operation
        accounting = runtime.last_candidate_route_accounting
        candidates = runtime.last_emitted_action_candidates
        intents = simulation.last_intents
        now = int(simulation.tick if tick is None else tick)

        if operation is None and (accounting is not None or candidates is not None):
            raise ValueError("no-operation tick retained candidate state")
        if candidates is not None and accounting is None:
            raise ValueError("candidate batch missing same-tick route accounting")

        emitted_operation_rows = 0
        if operation is not None:
            emitted = np.asarray(operation.emitted, dtype=bool)
            emitted_operation_rows = int(np.count_nonzero(emitted))

        candidate_count = move_social_count = target_bound_count = 0
        ordinary_match_count = route_target_count = 0
        if candidates is not None:
            c = candidates.normalized()
            rows = np.asarray(c.rows, dtype=np.int32)
            actions = np.asarray(c.action_ids, dtype=np.int16)
            slots = np.asarray(c.entity_reference_slots, dtype=np.int16)
            targets = np.asarray(c.entity_reference_entity_ids, dtype=np.uint64)
            candidate_count = int(rows.size)
            is_move = actions == int(Action.MOVE_SOCIAL)
            target_bound = is_move & (slots >= 0) & (targets != 0)
            move_social_count = int(np.count_nonzero(is_move))
            target_bound_count = int(np.count_nonzero(target_bound))
            if intents is not None:
                intent_rows = np.asarray(intents.carrier_index, dtype=np.int32)
                row_to_intent = {int(r): i for i, r in enumerate(intent_rows.tolist())}
                iaction = np.asarray(intents.action, dtype=np.int16)
                route = (
                    np.zeros(intent_rows.size, dtype=bool)
                    if intents.candidate_route is None
                    else np.asarray(intents.candidate_route, dtype=bool)
                )
                itarget = (
                    np.zeros(intent_rows.size, dtype=np.uint64)
                    if intents.target_entity_id is None
                    else np.asarray(intents.target_entity_id, dtype=np.uint64)
                )
                candidate_action = (
                    np.full(intent_rows.size, -1, dtype=np.int16)
                    if intents.candidate_action_id is None
                    else np.asarray(intents.candidate_action_id, dtype=np.int16)
                )
                self.candidate_route_any_rows += int(np.count_nonzero(route))
                for ci in np.flatnonzero(target_bound).tolist():
                    ii = row_to_intent.get(int(rows[ci]))
                    if ii is None:
                        continue
                    action_match = (
                        int(iaction[ii]) == int(Action.MOVE_SOCIAL)
                        and int(candidate_action[ii]) == int(Action.MOVE_SOCIAL)
                    )
                    if action_match:
                        ordinary_match_count += 1
                        if bool(route[ii]) and int(itarget[ii]) == int(targets[ci]):
                            route_target_count += 1

        requested_count = 0
        if intents is not None and intents.candidate_route is not None and intents.target_entity_id is not None:
            route = np.asarray(intents.candidate_route, dtype=bool)
            iaction = np.asarray(intents.action, dtype=np.int16)
            itarget = np.asarray(intents.target_entity_id, dtype=np.uint64)
            requested_count = int(np.count_nonzero(route & (iaction == int(Action.MOVE_SOCIAL)) & (itarget != 0)))

        observed = {
            "operation_emitted": emitted_operation_rows,
            "candidate_emitted_any": candidate_count,
            "move_social_candidate": move_social_count,
            "move_social_target_bound_candidate": target_bound_count,
            "ordinary_move_social_match": ordinary_match_count,
            "candidate_route_target_bound": route_target_count,
            "requested": requested_count,
        }
        # These are intended as a monotone request-formation funnel.
        values = [observed[k] for k in STAGES]
        if any(b > a for a, b in zip(values, values[1:])):
            raise ValueError(f"request-formation stage monotonicity drift: {observed}")
        self.calls += 1
        for name, value in observed.items():
            self.stage_counts[name] += int(value)
            if value > 0 and self.first_hit_tick[name] is None:
                self.first_hit_tick[name] = now
        if accounting is not None:
            payload = asdict(accounting)
            for name in ACCOUNTING_FIELDS:
                self.accounting_totals[name] += int(payload[name])
        return observed

    def payload(self) -> dict:
        return {
            "calls": int(self.calls),
            "stage_counts": {k: int(self.stage_counts[k]) for k in STAGES},
            "first_hit_tick": dict(self.first_hit_tick),
            "accounting_totals": {k: int(self.accounting_totals[k]) for k in ACCOUNTING_FIELDS},
            "candidate_route_any_rows": int(self.candidate_route_any_rows),
        }

__all__ = ["RequestFormationAccumulator", "STAGES", "ACCOUNTING_FIELDS"]
