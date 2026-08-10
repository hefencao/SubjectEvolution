"""SUBJ-OA1 subject-owned canonical-Action custody actuator.

The owner consumes only the already-selected canonical Action plus the ENV-D
subject-visible object mask/distance geometry.  It does not read raw object
material, stable object identity for selection, reward/value, lineage,
population, fitness, or Subject Graph state directly.  Stable object identity
is materialized only after an observable slot has been selected, so the world
can settle the physical transition against the authoritative object store.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from ..cfg import SimulationConfig
from ..env.object_custody import ObjectCustodyTransition
from ..env.object_observation import EncodedSensoryObservationBatch
from ..policy import PolicyDecision

SUBJECT_OBJECT_CUSTODY_ACTION_SCHEMA = "canonical-action-local-custody-transition-v1"
ACTION_COUNT = 8


@dataclass(frozen=True)
class SubjectObjectCustodyActionRequest:
    transition: np.ndarray
    selected_slot: np.ndarray
    target_object_id: np.ndarray
    mapped: np.ndarray
    base_action_success: np.ndarray
    contact_available: np.ndarray
    settlement_eligible: np.ndarray


@dataclass
class SubjectObjectCustodyActionSystem:
    schema: str
    action_map: tuple[int, ...]
    batches: int = 0
    subject_rows: int = 0
    mapped_rows: int = 0
    base_action_success_rows: int = 0
    contact_available_rows: int = 0
    settlement_attempt_rows: int = 0
    settlement_success_rows: int = 0
    settlement_contested_rows: int = 0
    settlement_contested_loss_rows: int = 0

    @classmethod
    def from_config(cls, cfg: SimulationConfig) -> "SubjectObjectCustodyActionSystem":
        return cls(
            schema=str(cfg.policy.subject_object_custody_action_schema),
            action_map=tuple(int(value) for value in cfg.policy.subject_object_custody_action_map),
        )

    @property
    def enabled(self) -> bool:
        return self.schema == SUBJECT_OBJECT_CUSTODY_ACTION_SCHEMA

    def snapshot_state(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "action_map": list(self.action_map),
            "batches": int(self.batches),
            "subject_rows": int(self.subject_rows),
            "mapped_rows": int(self.mapped_rows),
            "base_action_success_rows": int(self.base_action_success_rows),
            "contact_available_rows": int(self.contact_available_rows),
            "settlement_attempt_rows": int(self.settlement_attempt_rows),
            "settlement_success_rows": int(self.settlement_success_rows),
            "settlement_contested_rows": int(self.settlement_contested_rows),
            "settlement_contested_loss_rows": int(self.settlement_contested_loss_rows),
        }

    @classmethod
    def restore_state(cls, payload: dict[str, Any]) -> "SubjectObjectCustodyActionSystem":
        return cls(
            schema=str(payload["schema"]),
            action_map=tuple(int(value) for value in payload.get("action_map", (0,) * ACTION_COUNT)),
            batches=int(payload.get("batches", 0)),
            subject_rows=int(payload.get("subject_rows", 0)),
            mapped_rows=int(payload.get("mapped_rows", 0)),
            base_action_success_rows=int(payload.get("base_action_success_rows", 0)),
            contact_available_rows=int(payload.get("contact_available_rows", 0)),
            settlement_attempt_rows=int(payload.get("settlement_attempt_rows", 0)),
            settlement_success_rows=int(payload.get("settlement_success_rows", 0)),
            settlement_contested_rows=int(payload.get("settlement_contested_rows", 0)),
            settlement_contested_loss_rows=int(payload.get("settlement_contested_loss_rows", 0)),
        )

    def clone(self) -> "SubjectObjectCustodyActionSystem":
        return self.restore_state(self.snapshot_state())

    def record_request(self, request: SubjectObjectCustodyActionRequest) -> None:
        self.batches += 1
        self.subject_rows += int(request.transition.size)
        self.mapped_rows += int(np.count_nonzero(request.mapped))
        self.base_action_success_rows += int(np.count_nonzero(request.mapped & request.base_action_success))
        self.contact_available_rows += int(np.count_nonzero(request.mapped & request.contact_available))
        self.settlement_attempt_rows += int(np.count_nonzero(request.settlement_eligible))

    def record_settlement(self, *, success: bool, contested: bool, contested_loss: bool) -> None:
        self.settlement_success_rows += int(bool(success))
        self.settlement_contested_rows += int(bool(contested))
        self.settlement_contested_loss_rows += int(bool(contested_loss))

    def audit_payload(self) -> dict[str, Any]:
        return {
            **self.snapshot_state(),
            "enabled": self.enabled,
            "owner": "subject-canonical-action-custody-actuator-v1",
            "environment_observation_consumer": self.enabled,
            "canonical_action_consumer": self.enabled,
            "base_action_resolution_gate": self.enabled,
            "subject_graph_direct_consumer": False,
            "raw_object_material_consumer": False,
            "stable_object_id_subject_visible": False,
            "reward_or_utility_input": False,
            "lineage_group_population_fitness_outcome_input": False,
            "target_selector": "nearest-subject-visible-contact-slot-v1",
            "transition_vocabulary": ["none", "attached-exposed", "attached-contained", "release"],
            "action_map_is_value_table": False,
            "action_recode_audit_supported": True,
            "legacy_action_semantics_confound_resolved": False,
            "formal_capability_claim_authorized": False,
        }


def build_subject_object_custody_action_request(
    *,
    system: SubjectObjectCustodyActionSystem,
    decision: PolicyDecision,
    base_action_success: np.ndarray,
    observation: EncodedSensoryObservationBatch,
    contact_radius: float,
) -> SubjectObjectCustodyActionRequest:
    action = np.asarray(decision.action, dtype=np.int16)
    n = int(action.size)
    success = np.asarray(base_action_success, dtype=bool)
    if success.shape != (n,):
        raise ValueError("SUBJ-OA1 base-action resolution rows must align with policy decision")
    if observation.row_count != n:
        raise ValueError("SUBJ-OA1 observation rows must align with policy decision")
    amap = np.asarray(system.action_map, dtype=np.int16)
    if amap.shape != (ACTION_COUNT,):
        raise ValueError("SUBJ-OA1 action map width drift")
    if np.any(action < 0) or np.any(action >= ACTION_COUNT):
        raise ValueError("SUBJ-OA1 received action outside canonical action range")
    transition = amap[action]
    mapped = transition != int(ObjectCustodyTransition.NONE)
    physical_distance = (
        np.asarray(observation.relative_distance, dtype=np.float64)
        * np.asarray(observation.effective_radius, dtype=np.float64)[:, None]
    )
    contact_mask = np.asarray(observation.object_mask, dtype=bool) & (
        physical_distance <= float(contact_radius) + 1.0e-7
    )
    contact_available = contact_mask.any(axis=1)
    eligible = mapped & success & contact_available
    selected = np.full(n, -1, dtype=np.int16)
    rows = np.flatnonzero(eligible)
    if rows.size:
        # ENV-D slots are already ordered by objective distance.  argmax finds
        # the first True slot without exposing source_object_id to selection.
        selected[rows] = np.argmax(contact_mask[rows], axis=1).astype(np.int16)
    target = np.zeros(n, dtype=np.uint64)
    if rows.size:
        source_ids = np.asarray(observation.source_object_id, dtype=np.uint64)
        target[rows] = source_ids[rows, selected[rows]]
    request = SubjectObjectCustodyActionRequest(
        transition=transition.astype(np.int16, copy=False),
        selected_slot=selected,
        target_object_id=target,
        mapped=mapped,
        base_action_success=success,
        contact_available=contact_available,
        settlement_eligible=eligible,
    )
    system.record_request(request)
    return request


__all__ = [
    "ACTION_COUNT",
    "SUBJECT_OBJECT_CUSTODY_ACTION_SCHEMA",
    "SubjectObjectCustodyActionRequest",
    "SubjectObjectCustodyActionSystem",
    "build_subject_object_custody_action_request",
]
