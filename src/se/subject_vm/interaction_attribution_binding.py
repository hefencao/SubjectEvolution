"""Non-oracle binding from received interaction events to historical effects.

The binder consumes only A6 reception metadata that already existed for
internal routing (receiver subject, objective relation, interaction tick) plus
a bounded effect-history owner.  It does not read evaluator conditioning event
identity, requester damage, failure reason, reward/value/fitness, or Subject
Graph state.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Protocol

import numpy as np

from .effect_eligibility import OBJECT_CUSTODY_RELATION_KIND
from .effect_history import SubjectVMEffectEligibilityHistoryOwner

INTERACTION_ATTRIBUTION_BINDING_SCHEMA = "as-of-interaction-effect-binding-v1"


class InteractionReceptionBatchLike(Protocol):
    tick: int
    event_ids: np.ndarray
    relation_ids: np.ndarray
    receiver_subject_ids: np.ndarray
    interaction_ticks: np.ndarray

    @property
    def size(self) -> int: ...


@dataclass(frozen=True)
class SubjectVMInteractionAttributionBindingBatch:
    tick: int
    reception_event_ids: np.ndarray
    relation_ids: np.ndarray
    receiver_subject_ids: np.ndarray
    interaction_ticks: np.ndarray
    candidate_event_ids: np.ndarray
    candidate_action_ids: np.ndarray
    candidate_effect_ticks: np.ndarray

    @property
    def size(self) -> int:
        return int(self.reception_event_ids.size)


@dataclass
class SubjectVMInteractionAttributionBindingAccounting:
    observed_receptions: int = 0
    bound_receptions: int = 0
    unbound_receptions: int = 0


class SubjectVMInteractionAttributionBinder:
    def __init__(self) -> None:
        self.accounting = SubjectVMInteractionAttributionBindingAccounting()

    def bind(
        self,
        *,
        reception: InteractionReceptionBatchLike,
        effect_history_owner: SubjectVMEffectEligibilityHistoryOwner,
    ) -> SubjectVMInteractionAttributionBindingBatch:
        tick = int(reception.tick)
        n = int(reception.size)
        candidate_event_ids = np.zeros(n, dtype=np.uint64)
        candidate_action_ids = np.full(n, -1, dtype=np.int32)
        candidate_effect_ticks = np.full(n, -1, dtype=np.int64)
        for index in range(n):
            self.accounting.observed_receptions += 1
            candidate = effect_history_owner.candidate_for_relation_as_of_interaction(
                subject_id=int(reception.receiver_subject_ids[index]),
                reception_tick=tick,
                interaction_tick=int(reception.interaction_ticks[index]),
                relation_kind=OBJECT_CUSTODY_RELATION_KIND,
                relation_id=int(reception.relation_ids[index]),
            )
            if candidate is None:
                self.accounting.unbound_receptions += 1
                continue
            candidate_event_ids[index] = np.uint64(candidate.event_id)
            candidate_action_ids[index] = np.int32(candidate.action_id)
            candidate_effect_ticks[index] = np.int64(candidate.tick)
            self.accounting.bound_receptions += 1
        return SubjectVMInteractionAttributionBindingBatch(
            tick=tick,
            reception_event_ids=np.asarray(reception.event_ids, dtype=np.uint64).copy(),
            relation_ids=np.asarray(reception.relation_ids, dtype=np.uint64).copy(),
            receiver_subject_ids=np.asarray(reception.receiver_subject_ids, dtype=np.uint64).copy(),
            interaction_ticks=np.asarray(reception.interaction_ticks, dtype=np.int64).copy(),
            candidate_event_ids=candidate_event_ids,
            candidate_action_ids=candidate_action_ids,
            candidate_effect_ticks=candidate_effect_ticks,
        )

    def audit_payload(self) -> dict[str, Any]:
        return {
            "schema": INTERACTION_ATTRIBUTION_BINDING_SCHEMA,
            "selector_inputs": [
                "a6-receiver-subject-id-internal-routing",
                "a6-relation-id-internal-routing",
                "a6-interaction-tick-internal-routing",
                "bounded-effect-history-owner",
            ],
            "carrier_value_selector_input": False,
            "conditioning_event_identity_selector_input": False,
            "requester_identity_selector_input": False,
            "requester_damage_selector_input": False,
            "failure_reason_selector_input": False,
            "reward_value_fitness_selector_input": False,
            "subject_graph_consumer": False,
            "policy_consumer": False,
            "credit_magnitude_or_sign": False,
            "modulation_or_live_write": False,
            "accounting": asdict(self.accounting),
        }


__all__ = [
    "INTERACTION_ATTRIBUTION_BINDING_SCHEMA",
    "SubjectVMInteractionAttributionBinder",
    "SubjectVMInteractionAttributionBindingAccounting",
    "SubjectVMInteractionAttributionBindingBatch",
]
