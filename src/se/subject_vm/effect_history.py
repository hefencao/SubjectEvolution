"""Bounded history for effect-conditioned attribution candidates.

CAT-A2 deliberately keeps only the current candidate for each objective relation.
CAT-A7 needs a stricter *as-of interaction time* lookup because an ordinary OI1
interaction settles before same-tick OA1 custody actuation.  A later OA1 effect
must therefore not steal attribution from a consequence that already happened
on the same tick.

This wrapper preserves the CAT-A2 current-candidate API and stores only bounded
superseded candidates.  It does not consume delayed consequence values,
evaluator provenance, reward/value/fitness, Subject Graph state, or policy
outputs.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from .effect_eligibility import (
    EFFECT_CONDITIONED_ELIGIBILITY_SCHEMA,
    SubjectVMEffectEligibilityCandidate,
    SubjectVMEffectEligibilityOwner,
)

EFFECT_ELIGIBILITY_HISTORY_SCHEMA = "se-subject-vm-effect-conditioned-history-v1"


@dataclass(frozen=True)
class SubjectVMHistoricalEffectEligibilityEntry:
    candidate: SubjectVMEffectEligibilityCandidate
    superseded_tick: int


@dataclass
class SubjectVMEffectEligibilityHistoryAccounting:
    historical_supersessions: int = 0
    historical_expirations: int = 0
    historical_capacity_evictions: int = 0
    as_of_queries: int = 0
    as_of_matches: int = 0
    as_of_unbound: int = 0


class SubjectVMEffectEligibilityHistoryOwner:
    """CAT-A2 owner plus bounded superseded history.

    ``candidate_for_relation`` remains the CAT-A2 current-state lookup.
    ``candidate_for_relation_as_of_interaction`` is the CAT-A7 lookup and uses
    only relation identity plus interaction/reception time.
    """

    def __init__(self, *, capacity_per_subject: int, max_age_ticks: int) -> None:
        self.current = SubjectVMEffectEligibilityOwner(
            capacity_per_subject=capacity_per_subject,
            max_age_ticks=max_age_ticks,
        )
        self.capacity_per_subject = int(capacity_per_subject)
        self.max_age_ticks = int(max_age_ticks)
        # Derived, fixed bound: at most one full current-capacity worth of
        # supersessions per retained age step, plus the current step.
        self.history_capacity_per_subject = self.capacity_per_subject * (self.max_age_ticks + 1)
        self._history_by_subject: dict[int, list[SubjectVMHistoricalEffectEligibilityEntry]] = {}
        self.accounting = SubjectVMEffectEligibilityHistoryAccounting()

    @property
    def schema(self) -> str:
        return EFFECT_ELIGIBILITY_HISTORY_SCHEMA

    def _expire_history(self, *, subject_id: int, tick: int) -> None:
        subject_id = int(subject_id)
        values = self._history_by_subject.get(subject_id)
        if not values:
            return
        kept = [entry for entry in values if entry.candidate.age(int(tick)) <= self.max_age_ticks]
        self.accounting.historical_expirations += len(values) - len(kept)
        if kept:
            self._history_by_subject[subject_id] = kept
        else:
            self._history_by_subject.pop(subject_id, None)

    def _append_history(
        self,
        *,
        subject_id: int,
        candidate: SubjectVMEffectEligibilityCandidate,
        superseded_tick: int,
    ) -> None:
        values = self._history_by_subject.setdefault(int(subject_id), [])
        values.append(
            SubjectVMHistoricalEffectEligibilityEntry(
                candidate=candidate,
                superseded_tick=int(superseded_tick),
            )
        )
        values.sort(
            key=lambda entry: (
                int(entry.candidate.tick),
                int(entry.candidate.event_id),
                int(entry.candidate.relation_kind),
                int(entry.candidate.relation_id),
            )
        )
        while len(values) > self.history_capacity_per_subject:
            values.pop(0)
            self.accounting.historical_capacity_evictions += 1
        self.accounting.historical_supersessions += 1

    def observe_action_effect(self, **kwargs: Any) -> SubjectVMEffectEligibilityCandidate | None:
        subject_id = int(kwargs["subject_id"])
        tick = int(kwargs["tick"])
        relation_kind = int(kwargs["relation_kind"])
        relation_id = int(kwargs["relation_id"])
        self._expire_history(subject_id=subject_id, tick=tick)
        previous = self.current.candidate_for_relation(
            subject_id=subject_id,
            tick=tick,
            relation_kind=relation_kind,
            relation_id=relation_id,
        )
        candidate = self.current.observe_action_effect(**kwargs)
        if (
            candidate is not None
            and previous is not None
            and int(previous.event_id) != int(candidate.event_id)
        ):
            self._append_history(
                subject_id=subject_id,
                candidate=previous,
                superseded_tick=tick,
            )
        return candidate

    def candidates(self, **kwargs: Any) -> tuple[SubjectVMEffectEligibilityCandidate, ...]:
        return self.current.candidates(**kwargs)

    def candidate_for_relation(self, **kwargs: Any) -> SubjectVMEffectEligibilityCandidate | None:
        return self.current.candidate_for_relation(**kwargs)

    def historical_candidates(
        self, *, subject_id: int, tick: int
    ) -> tuple[SubjectVMHistoricalEffectEligibilityEntry, ...]:
        self._expire_history(subject_id=int(subject_id), tick=int(tick))
        return tuple(self._history_by_subject.get(int(subject_id), ()))

    def candidate_for_relation_as_of_interaction(
        self,
        *,
        subject_id: int,
        reception_tick: int,
        interaction_tick: int,
        relation_kind: int,
        relation_id: int,
    ) -> SubjectVMEffectEligibilityCandidate | None:
        """Return the candidate that was causally prior at interaction time.

        Ordinary OI1 settles before same-tick OA1.  Therefore an effect whose
        ``tick == interaction_tick`` is future with respect to the interaction
        and is never eligible.  A previous candidate superseded on that same
        tick remains valid for the earlier OI1 interaction.
        """

        subject_id = int(subject_id)
        reception_tick = int(reception_tick)
        interaction_tick = int(interaction_tick)
        relation_key = (int(relation_kind), int(relation_id))
        if interaction_tick >= reception_tick:
            raise ValueError("attribution reception must be later than interaction tick")
        self.accounting.as_of_queries += 1
        self._expire_history(subject_id=subject_id, tick=reception_tick)

        eligible: list[SubjectVMEffectEligibilityCandidate] = []
        current = self.current.candidate_for_relation(
            subject_id=subject_id,
            tick=reception_tick,
            relation_kind=relation_key[0],
            relation_id=relation_key[1],
        )
        if current is not None and int(current.tick) < interaction_tick:
            eligible.append(current)

        for entry in self._history_by_subject.get(subject_id, ()):
            candidate = entry.candidate
            if (int(candidate.relation_kind), int(candidate.relation_id)) != relation_key:
                continue
            # ``superseded_tick == interaction_tick`` is still valid because
            # OA1 supersession occurs after OI1 settlement within that tick.
            if int(candidate.tick) < interaction_tick <= int(entry.superseded_tick):
                eligible.append(candidate)

        if not eligible:
            self.accounting.as_of_unbound += 1
            return None
        selected = max(eligible, key=lambda value: (int(value.tick), int(value.event_id)))
        self.accounting.as_of_matches += 1
        return selected

    def snapshot_state(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "base_schema": EFFECT_CONDITIONED_ELIGIBILITY_SCHEMA,
            "capacity_per_subject": self.capacity_per_subject,
            "max_age_ticks": self.max_age_ticks,
            "history_capacity_per_subject": self.history_capacity_per_subject,
            "current": self.current.snapshot_state(),
            "history": {
                str(subject_id): [
                    {
                        "candidate": asdict(entry.candidate),
                        "superseded_tick": int(entry.superseded_tick),
                    }
                    for entry in entries
                ]
                for subject_id, entries in sorted(self._history_by_subject.items())
            },
            "accounting": asdict(self.accounting),
        }

    @classmethod
    def restore_state(cls, payload: dict[str, Any]) -> "SubjectVMEffectEligibilityHistoryOwner":
        if payload.get("schema") != EFFECT_ELIGIBILITY_HISTORY_SCHEMA:
            raise ValueError("unsupported effect eligibility history snapshot schema")
        owner = cls(
            capacity_per_subject=int(payload["capacity_per_subject"]),
            max_age_ticks=int(payload["max_age_ticks"]),
        )
        expected_history_capacity = owner.history_capacity_per_subject
        if int(payload.get("history_capacity_per_subject", expected_history_capacity)) != expected_history_capacity:
            raise ValueError("effect eligibility history capacity drift")
        owner.current = SubjectVMEffectEligibilityOwner.restore_state(payload["current"])
        owner._history_by_subject = {}
        for subject_id, rows in payload.get("history", {}).items():
            entries: list[SubjectVMHistoricalEffectEligibilityEntry] = []
            for row in rows:
                candidate = SubjectVMEffectEligibilityCandidate(
                    **{key: int(value) for key, value in row["candidate"].items()}
                )
                entries.append(
                    SubjectVMHistoricalEffectEligibilityEntry(
                        candidate=candidate,
                        superseded_tick=int(row["superseded_tick"]),
                    )
                )
            owner._history_by_subject[int(subject_id)] = entries
        owner.accounting = SubjectVMEffectEligibilityHistoryAccounting(**payload.get("accounting", {}))
        return owner

    def clone(self) -> "SubjectVMEffectEligibilityHistoryOwner":
        return type(self).restore_state(self.snapshot_state())

    def audit_payload(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "base_schema": self.current.schema,
            "capacity_per_subject": self.capacity_per_subject,
            "max_age_ticks": self.max_age_ticks,
            "history_capacity_per_subject": self.history_capacity_per_subject,
            "interaction_time_rule": "effect_tick < interaction_tick <= superseded_tick_if_any",
            "same_tick_oi1_before_oa1": True,
            "delayed_consequence_value_consumer": False,
            "objective_conditioning_event_identity_consumer": False,
            "reward_value_fitness_consumer": False,
            "subject_graph_input": False,
            "policy_input": False,
            "live_write_authorized": False,
            "accounting": asdict(self.accounting),
        }


__all__ = [
    "EFFECT_ELIGIBILITY_HISTORY_SCHEMA",
    "SubjectVMEffectEligibilityHistoryAccounting",
    "SubjectVMEffectEligibilityHistoryOwner",
    "SubjectVMHistoricalEffectEligibilityEntry",
]
