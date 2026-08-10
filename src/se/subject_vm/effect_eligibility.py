"""Bounded effect-conditioned attribution candidates.

This owner is deliberately narrower than credit assignment.  It can record only
an endogenous action event that *actually changed* one objective relation at the
moment that action settled.  It never consumes a later consequence, reward,
fitness, evaluator causal-provenance edge, or graph write request.

The relation identity is the action's own physical target (for example an
object ID) and therefore is known at effect settlement.  A later effect on the
same relation supersedes the earlier current-state candidate.  Expiry is fixed
and bounded.  The owner is an attribution-candidate substrate only; it does not
feed policy or Subject Graph activation by itself.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


EFFECT_CONDITIONED_ELIGIBILITY_SCHEMA = (
    "se-subject-vm-effect-conditioned-eligibility-candidate-v1"
)
OBJECT_CUSTODY_RELATION_KIND = 1


@dataclass(frozen=True)
class SubjectVMEffectEligibilityCandidate:
    event_id: int
    tick: int
    entity_id: int
    subject_id: int
    action_id: int
    relation_kind: int
    relation_id: int

    def age(self, tick: int) -> int:
        return int(tick) - int(self.tick)


@dataclass
class SubjectVMEffectEligibilityAccounting:
    observed_settlements: int = 0
    established_candidates: int = 0
    rejected_non_endogenous: int = 0
    rejected_no_state_change: int = 0
    superseded_candidates: int = 0
    expired_candidates: int = 0
    capacity_evictions: int = 0


class SubjectVMEffectEligibilityOwner:
    """Fixed-policy bounded action-effect candidate owner.

    This object deliberately has no method that accepts a delayed consequence.
    It cannot choose a candidate because an outcome later points at it.
    """

    def __init__(self, *, capacity_per_subject: int, max_age_ticks: int) -> None:
        if not 1 <= int(capacity_per_subject) <= 64:
            raise ValueError("effect eligibility capacity must be in [1, 64]")
        if not 1 <= int(max_age_ticks) <= 65535:
            raise ValueError("effect eligibility max_age_ticks must be in [1, 65535]")
        self.capacity_per_subject = int(capacity_per_subject)
        self.max_age_ticks = int(max_age_ticks)
        self.accounting = SubjectVMEffectEligibilityAccounting()
        self._by_subject: dict[int, dict[tuple[int, int], SubjectVMEffectEligibilityCandidate]] = {}

    @property
    def schema(self) -> str:
        return EFFECT_CONDITIONED_ELIGIBILITY_SCHEMA

    def observe_action_effect(
        self,
        *,
        event_id: int,
        tick: int,
        entity_id: int,
        subject_id: int,
        action_id: int,
        relation_kind: int,
        relation_id: int,
        endogenous: bool,
        success: bool,
        previous_state: tuple[int, ...],
        resulting_state: tuple[int, ...],
    ) -> SubjectVMEffectEligibilityCandidate | None:
        """Observe only immediate action settlement and maybe establish a candidate."""
        self.accounting.observed_settlements += 1
        if not bool(endogenous):
            self.accounting.rejected_non_endogenous += 1
            return None
        if int(event_id) <= 0 or int(tick) < 0 or int(entity_id) <= 0 or int(subject_id) <= 0:
            raise ValueError("effect eligibility endogenous settlement identity is invalid")
        if int(relation_kind) <= 0 or int(relation_id) <= 0:
            raise ValueError("effect eligibility relation identity is invalid")
        state_changed = bool(success) and tuple(previous_state) != tuple(resulting_state)
        if not state_changed:
            self.accounting.rejected_no_state_change += 1
            return None

        subject = int(subject_id)
        key = (int(relation_kind), int(relation_id))
        candidates = self._by_subject.setdefault(subject, {})
        previous = candidates.get(key)
        candidate = SubjectVMEffectEligibilityCandidate(
            event_id=int(event_id),
            tick=int(tick),
            entity_id=int(entity_id),
            subject_id=subject,
            action_id=int(action_id),
            relation_kind=key[0],
            relation_id=key[1],
        )
        if previous is not None and previous.event_id != candidate.event_id:
            self.accounting.superseded_candidates += 1
        candidates[key] = candidate
        if len(candidates) > self.capacity_per_subject:
            victim_key, _ = min(
                candidates.items(),
                key=lambda item: (
                    int(item[1].tick),
                    int(item[1].event_id),
                    int(item[0][0]),
                    int(item[0][1]),
                ),
            )
            if victim_key != key or len(candidates) > self.capacity_per_subject:
                del candidates[victim_key]
                self.accounting.capacity_evictions += 1
        self.accounting.established_candidates += 1
        return candidate

    def _expire_subject(self, subject_id: int, tick: int) -> None:
        candidates = self._by_subject.get(int(subject_id))
        if not candidates:
            return
        expired = [
            key
            for key, candidate in candidates.items()
            if candidate.age(int(tick)) > self.max_age_ticks
        ]
        for key in expired:
            del candidates[key]
            self.accounting.expired_candidates += 1
        if not candidates:
            self._by_subject.pop(int(subject_id), None)

    def candidates(self, *, subject_id: int, tick: int) -> tuple[SubjectVMEffectEligibilityCandidate, ...]:
        self._expire_subject(int(subject_id), int(tick))
        rows = tuple(self._by_subject.get(int(subject_id), {}).values())
        return tuple(
            sorted(
                rows,
                key=lambda value: (
                    int(value.tick),
                    int(value.event_id),
                    int(value.relation_kind),
                    int(value.relation_id),
                ),
            )
        )

    def candidate_for_relation(
        self, *, subject_id: int, tick: int, relation_kind: int, relation_id: int
    ) -> SubjectVMEffectEligibilityCandidate | None:
        self._expire_subject(int(subject_id), int(tick))
        return self._by_subject.get(int(subject_id), {}).get(
            (int(relation_kind), int(relation_id))
        )

    def snapshot_state(self) -> dict[str, Any]:
        rows = [
            asdict(candidate)
            for subject in sorted(self._by_subject)
            for candidate in sorted(
                self._by_subject[subject].values(),
                key=lambda value: (
                    int(value.tick),
                    int(value.event_id),
                    int(value.relation_kind),
                    int(value.relation_id),
                ),
            )
        ]
        return {
            "schema": self.schema,
            "capacity_per_subject": self.capacity_per_subject,
            "max_age_ticks": self.max_age_ticks,
            "accounting": asdict(self.accounting),
            "candidates": rows,
        }

    @classmethod
    def restore_state(cls, payload: dict[str, Any]) -> "SubjectVMEffectEligibilityOwner":
        if payload.get("schema") != EFFECT_CONDITIONED_ELIGIBILITY_SCHEMA:
            raise ValueError("unsupported effect eligibility snapshot schema")
        result = cls(
            capacity_per_subject=int(payload["capacity_per_subject"]),
            max_age_ticks=int(payload["max_age_ticks"]),
        )
        result.accounting = SubjectVMEffectEligibilityAccounting(**payload.get("accounting", {}))
        for row in payload.get("candidates", []):
            candidate = SubjectVMEffectEligibilityCandidate(**{k: int(v) for k, v in row.items()})
            result._by_subject.setdefault(candidate.subject_id, {})[
                (candidate.relation_kind, candidate.relation_id)
            ] = candidate
        return result

    def clone(self) -> "SubjectVMEffectEligibilityOwner":
        return self.restore_state(self.snapshot_state())

    def audit_payload(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "capacity_per_subject": self.capacity_per_subject,
            "max_age_ticks": self.max_age_ticks,
            "delayed_consequence_consumer": False,
            "objective_provenance_consumer": False,
            "reward_value_fitness_consumer": False,
            "subject_graph_input": False,
            "policy_input": False,
            "live_write_authorized": False,
            "accounting": asdict(self.accounting),
        }


__all__ = [
    "EFFECT_CONDITIONED_ELIGIBILITY_SCHEMA",
    "OBJECT_CUSTODY_RELATION_KIND",
    "SubjectVMEffectEligibilityAccounting",
    "SubjectVMEffectEligibilityCandidate",
    "SubjectVMEffectEligibilityOwner",
]
