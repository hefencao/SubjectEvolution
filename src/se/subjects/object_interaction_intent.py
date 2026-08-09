"""Inherited subject-owned intent generation for ENV-E2 interactions.

Consumes ENV-D encoded carrier observations plus objective subject body/store
state.  It deliberately does not read raw object material, stable object IDs,
lineage/group/population/outcome, Subject Graph, or reward/value labels.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from typing import Any

import numpy as np

from ..cfg import SimulationConfig
from ..env.object_observation import EncodedSensoryObservationBatch
from ..policy import ParametricPolicy
from ..random_api import RandomContext, Stream, categorical_from_logits
from ..runtime.subject_object_interaction import (
    SubjectObjectInteractionIntentBatch,
    SubjectObjectInteractionKind,
    build_subject_object_interaction_intents,
)

SUBJECT_OBJECT_INTENT_SCHEMA = "inherited-linear-local-object-intent-v1"


class SubjectObjectIntentChoice(IntEnum):
    NONE = 0
    CONTACT = 1
    TRANSFER = 2
    DEPOSIT = 3


@dataclass(frozen=True)
class SubjectObjectIntentDecision:
    choice: np.ndarray
    selected_slot: np.ndarray
    selected_channel: np.ndarray
    requested_amount: np.ndarray
    choice_probability: np.ndarray
    slot_probability: np.ndarray
    channel_probability: np.ndarray


@dataclass
class SubjectObjectIntentSystem:
    schema: str
    max_request_amount: float
    batches: int = 0
    subject_rows: int = 0
    visible_rows: int = 0
    no_visible_rows: int = 0
    generated_by_choice: np.ndarray | None = None
    generated_by_channel: np.ndarray | None = None
    requested_material_total: float = 0.0

    def __post_init__(self) -> None:
        self.generated_by_choice = (
            np.zeros(len(SubjectObjectIntentChoice), dtype=np.int64)
            if self.generated_by_choice is None
            else np.asarray(self.generated_by_choice, dtype=np.int64).copy()
        )
        self.generated_by_channel = (
            np.zeros(4, dtype=np.int64)
            if self.generated_by_channel is None
            else np.asarray(self.generated_by_channel, dtype=np.int64).copy()
        )

    @classmethod
    def from_config(cls, cfg: SimulationConfig) -> "SubjectObjectIntentSystem":
        return cls(
            schema=str(cfg.policy.subject_object_intent_schema),
            max_request_amount=float(cfg.policy.subject_object_intent_max_request_amount),
        )

    @property
    def enabled(self) -> bool:
        return self.schema == SUBJECT_OBJECT_INTENT_SCHEMA

    def snapshot_state(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "max_request_amount": float(self.max_request_amount),
            "batches": int(self.batches),
            "subject_rows": int(self.subject_rows),
            "visible_rows": int(self.visible_rows),
            "no_visible_rows": int(self.no_visible_rows),
            "generated_by_choice": self.generated_by_choice.copy(),
            "generated_by_channel": self.generated_by_channel.copy(),
            "requested_material_total": float(self.requested_material_total),
        }

    @classmethod
    def restore_state(cls, payload: dict[str, Any]) -> "SubjectObjectIntentSystem":
        return cls(
            schema=str(payload["schema"]),
            max_request_amount=float(payload["max_request_amount"]),
            batches=int(payload.get("batches", 0)),
            subject_rows=int(payload.get("subject_rows", 0)),
            visible_rows=int(payload.get("visible_rows", 0)),
            no_visible_rows=int(payload.get("no_visible_rows", 0)),
            generated_by_choice=np.asarray(payload.get("generated_by_choice", np.zeros(4)), dtype=np.int64),
            generated_by_channel=np.asarray(payload.get("generated_by_channel", np.zeros(4)), dtype=np.int64),
            requested_material_total=float(payload.get("requested_material_total", 0.0)),
        )

    def clone(self) -> "SubjectObjectIntentSystem":
        return SubjectObjectIntentSystem.restore_state(self.snapshot_state())

    def record(self, observation: EncodedSensoryObservationBatch, decision: SubjectObjectIntentDecision) -> None:
        self.batches += 1
        self.subject_rows += int(decision.choice.size)
        visible = np.asarray(observation.object_mask, dtype=bool).any(axis=1)
        n_visible = int(np.count_nonzero(visible))
        self.visible_rows += n_visible
        self.no_visible_rows += int(visible.size - n_visible)
        self.generated_by_choice += np.bincount(
            np.asarray(decision.choice, dtype=np.int64), minlength=len(SubjectObjectIntentChoice)
        )[: len(SubjectObjectIntentChoice)]
        material = np.isin(
            decision.choice,
            [int(SubjectObjectIntentChoice.TRANSFER), int(SubjectObjectIntentChoice.DEPOSIT)],
        )
        if np.any(material):
            self.generated_by_channel += np.bincount(
                np.asarray(decision.selected_channel[material], dtype=np.int64), minlength=4
            )[:4]
            self.requested_material_total += float(
                np.asarray(decision.requested_amount[material], dtype=np.float64).sum(dtype=np.float64)
            )

    def audit_payload(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "enabled": self.enabled,
            "owner": "subject-inherited-linear-router-v1",
            "environment_observation_consumer": self.enabled,
            "subject_graph_consumer": False,
            "raw_object_material_consumer": False,
            "stable_object_id_subject_visible": False,
            "reward_or_utility_input": False,
            "lineage_group_population_outcome_input": False,
            "choice_vocabulary": [x.name.lower() for x in SubjectObjectIntentChoice],
            "target_selection": "shared-inherited-slot-scorer-over-contact-reachable-encoded-object-v1",
            "material_channel_selection": "inherited-carrier-store-router-v1",
            "amount_selection": "inherited-bounded-request-fraction-v1",
            "physical_affordance_mask": "ENV-D-distance-times-effective-radius-within-ENV-E2-contact-radius",
            "max_request_amount": float(self.max_request_amount),
            "gene_count": int(ParametricPolicy.SUBJECT_OBJECT_INTENT_GENES) if self.enabled else 0,
            "batches": int(self.batches),
            "subject_rows": int(self.subject_rows),
            "visible_rows": int(self.visible_rows),
            "no_visible_rows": int(self.no_visible_rows),
            "generated_by_choice": self.generated_by_choice.tolist(),
            "generated_by_channel": self.generated_by_channel.tolist(),
            "requested_material_total": float(self.requested_material_total),
            "formal_capability_claim_authorized": False,
        }


def _sigmoid(value: np.ndarray) -> np.ndarray:
    clipped = np.clip(np.asarray(value, dtype=np.float64), -20.0, 20.0)
    return 1.0 / (1.0 + np.exp(-clipped))


def build_subject_object_intent_decision(
    *, cfg: SimulationConfig, system: SubjectObjectIntentSystem, active: np.ndarray,
    stable_ids: np.ndarray, genotype: np.ndarray, energy: np.ndarray,
    resource_store: np.ndarray, store_capacity: np.ndarray, store_room: np.ndarray,
    observation: EncodedSensoryObservationBatch, tick: int,
) -> SubjectObjectIntentDecision:
    rows = np.asarray(active, dtype=np.int32)
    n = int(rows.size)
    if not system.enabled:
        zeros = np.zeros(n, dtype=np.float32)
        return SubjectObjectIntentDecision(
            np.zeros(n, dtype=np.int16), np.full(n, -1, dtype=np.int16),
            np.full(n, -1, dtype=np.int16), zeros, np.ones(n, dtype=np.float32), zeros, zeros,
        )
    if observation.row_count != n:
        raise ValueError("subject-object intent observation rows must align with active subjects")
    gene_start = ParametricPolicy.subject_object_intent_gene_start(cfg)
    genes = np.asarray(genotype[rows, gene_start:gene_start + ParametricPolicy.SUBJECT_OBJECT_INTENT_GENES], dtype=np.float32)
    if genes.shape != (n, ParametricPolicy.SUBJECT_OBJECT_INTENT_GENES):
        raise ValueError("subject-object intent gene block width mismatch")

    ids = np.asarray(stable_ids[rows], dtype=np.uint64)
    capacity = np.maximum(np.asarray(store_capacity, dtype=np.float64), 1e-12)
    store = np.asarray(resource_store[rows], dtype=np.float64)
    room = np.asarray(store_room, dtype=np.float64)
    occupancy = np.clip(store / capacity, 0.0, 1.0)
    room_fraction = np.clip(room / capacity, 0.0, 1.0)
    store_total = occupancy.mean(axis=1)
    room_total = room_fraction.mean(axis=1)
    energy_fraction = np.clip(np.asarray(energy[rows], dtype=np.float64) / cfg.entities.max_energy, 0.0, 1.5)
    object_mask = np.asarray(observation.object_mask, dtype=bool)
    visible = object_mask.any(axis=1)
    physical_distance = np.asarray(observation.relative_distance, dtype=np.float64) * np.asarray(observation.effective_radius, dtype=np.float64)[:, None]
    contact_mask = object_mask & (physical_distance <= float(cfg.environment.environment_subject_object_contact_radius) + 1e-7)
    contact_reachable = contact_mask.any(axis=1)

    cursor = 0
    kw = ParametricPolicy.SUBJECT_OBJECT_INTENT_KIND_FEATURES * ParametricPolicy.SUBJECT_OBJECT_INTENT_KIND_COUNT
    kind_weights = genes[:, cursor:cursor+kw].reshape(n, ParametricPolicy.SUBJECT_OBJECT_INTENT_KIND_COUNT, ParametricPolicy.SUBJECT_OBJECT_INTENT_KIND_FEATURES)
    cursor += kw
    kind_features = np.column_stack((np.ones(n,dtype=np.float32), energy_fraction.astype(np.float32), store_total.astype(np.float32), room_total.astype(np.float32), contact_reachable.astype(np.float32)))
    kind_logits = np.sum(kind_weights * kind_features[:,None,:], axis=2, dtype=np.float32)
    kind_allowed = np.zeros_like(kind_logits, dtype=bool)
    kind_allowed[:, SubjectObjectIntentChoice.NONE] = True
    kind_allowed[:, SubjectObjectIntentChoice.CONTACT] = contact_reachable
    kind_allowed[:, SubjectObjectIntentChoice.TRANSFER] = contact_reachable & (room.sum(axis=1) > 1e-12)
    kind_allowed[:, SubjectObjectIntentChoice.DEPOSIT] = contact_reachable & (store.sum(axis=1) > 1e-12)
    ctx = RandomContext(cfg.run.seed, int(tick), phase=160, stream=Stream.SUBJECT_OBJECT_INTENT)
    choice, choice_probability, _ = categorical_from_logits(ctx, ids, kind_logits, temperature=cfg.policy.temperature, mask=kind_allowed, draw_index=0, validate_mask=False)
    choice = np.asarray(choice, dtype=np.int16)

    slot_weights = genes[:, cursor:cursor+ParametricPolicy.SUBJECT_OBJECT_INTENT_SLOT_FEATURES]
    cursor += ParametricPolicy.SUBJECT_OBJECT_INTENT_SLOT_FEATURES
    selected_slot = np.full(n, -1, dtype=np.int16); slot_probability = np.zeros(n, dtype=np.float32)
    slot_features = np.concatenate((np.ones((n,observation.capacity,1),dtype=np.float32), np.asarray(observation.encoded_object,dtype=np.float32), np.asarray(observation.relative_position,dtype=np.float32), np.asarray(observation.relative_distance,dtype=np.float32)[...,None]), axis=2)
    target_rows = np.flatnonzero((choice != int(SubjectObjectIntentChoice.NONE)) & contact_reachable)
    if target_rows.size:
        logits = np.sum(slot_features[target_rows] * slot_weights[target_rows,None,:], axis=2, dtype=np.float32)
        picked, prob, _ = categorical_from_logits(ctx, ids[target_rows], logits, temperature=cfg.policy.temperature, mask=contact_mask[target_rows], draw_index=1, validate_mask=False)
        selected_slot[target_rows] = np.asarray(picked,dtype=np.int16); slot_probability[target_rows]=np.asarray(prob,dtype=np.float32)

    cw = ParametricPolicy.SUBJECT_OBJECT_INTENT_CHANNEL_FEATURES * ParametricPolicy.SUBJECT_OBJECT_INTENT_CHANNELS
    channel_weights = genes[:,cursor:cursor+cw].reshape(n,ParametricPolicy.SUBJECT_OBJECT_INTENT_CHANNELS,ParametricPolicy.SUBJECT_OBJECT_INTENT_CHANNEL_FEATURES); cursor += cw
    amount_weights = genes[:,cursor:cursor+ParametricPolicy.SUBJECT_OBJECT_INTENT_AMOUNT_FEATURES]; cursor += ParametricPolicy.SUBJECT_OBJECT_INTENT_AMOUNT_FEATURES
    if cursor != ParametricPolicy.SUBJECT_OBJECT_INTENT_GENES: raise RuntimeError("subject-object intent gene layout drift")
    selected_channel=np.full(n,-1,dtype=np.int16); channel_probability=np.zeros(n,dtype=np.float32); requested_amount=np.zeros(n,dtype=np.float32)
    material_rows=np.flatnonzero(np.isin(choice,[int(SubjectObjectIntentChoice.TRANSFER),int(SubjectObjectIntentChoice.DEPOSIT)]) & (selected_slot>=0))
    if material_rows.size:
        selected_carrier=np.asarray(observation.encoded_object,dtype=np.float32)[material_rows,selected_slot[material_rows]]
        channel_logits=channel_weights[material_rows,:,0] + np.einsum('mcf,mf->mc',channel_weights[material_rows,:,1:5],selected_carrier,optimize=False)
        channel_logits += channel_weights[material_rows,:,5] * occupancy[material_rows]
        channel_allowed=np.ones_like(channel_logits,dtype=bool)
        is_transfer=choice[material_rows]==int(SubjectObjectIntentChoice.TRANSFER)
        if np.any(is_transfer): channel_allowed[is_transfer]=room[material_rows[is_transfer]]>1e-12
        if np.any(~is_transfer): channel_allowed[~is_transfer]=store[material_rows[~is_transfer]]>1e-12
        ch,cp,_=categorical_from_logits(ctx,ids[material_rows],channel_logits.astype(np.float32),temperature=cfg.policy.temperature,mask=channel_allowed,draw_index=2,validate_mask=False)
        selected_channel[material_rows]=np.asarray(ch,dtype=np.int16); channel_probability[material_rows]=np.asarray(cp,dtype=np.float32)
        amount_features=np.column_stack((np.ones(material_rows.size,dtype=np.float32),energy_fraction[material_rows].astype(np.float32),store_total[material_rows].astype(np.float32)))
        requested_amount[material_rows]=(float(system.max_request_amount)*_sigmoid(np.sum(amount_weights[material_rows]*amount_features,axis=1,dtype=np.float32))).astype(np.float32)

    decision=SubjectObjectIntentDecision(choice,selected_slot,selected_channel,requested_amount,np.asarray(choice_probability,dtype=np.float32),slot_probability,channel_probability)
    system.record(observation,decision)
    return decision


def materialize_subject_object_interaction_intents(*, decision: SubjectObjectIntentDecision, observation: EncodedSensoryObservationBatch, active: np.ndarray, stable_ids: np.ndarray, tick: int) -> SubjectObjectInteractionIntentBatch:
    choice=np.asarray(decision.choice,dtype=np.int16); emit_rows=np.flatnonzero(choice!=int(SubjectObjectIntentChoice.NONE))
    if emit_rows.size==0:
        return build_subject_object_interaction_intents(entity_ids=stable_ids,subject_indices=np.empty(0,dtype=np.int32),object_ids=np.empty(0,dtype=np.uint64),kinds=np.empty(0,dtype=np.int16),material_channels=np.empty(0,dtype=np.int16),requested_amounts=np.empty(0,dtype=np.float32),tick=tick)
    slots=np.asarray(decision.selected_slot[emit_rows],dtype=np.int16)
    if np.any(slots<0): raise RuntimeError("non-NONE subject-object intent is missing a selected object slot")
    object_ids=np.asarray(observation.source_object_id,dtype=np.uint64)[emit_rows,slots]
    kinds=np.empty(emit_rows.size,dtype=np.int16)
    kinds[choice[emit_rows]==int(SubjectObjectIntentChoice.CONTACT)]=int(SubjectObjectInteractionKind.CONTACT)
    kinds[choice[emit_rows]==int(SubjectObjectIntentChoice.TRANSFER)]=int(SubjectObjectInteractionKind.TRANSFER)
    kinds[choice[emit_rows]==int(SubjectObjectIntentChoice.DEPOSIT)]=int(SubjectObjectInteractionKind.DEPOSIT)
    material=np.isin(choice[emit_rows],[int(SubjectObjectIntentChoice.TRANSFER),int(SubjectObjectIntentChoice.DEPOSIT)])
    channels=np.full(emit_rows.size,-1,dtype=np.int16); channels[material]=decision.selected_channel[emit_rows][material]
    amounts=np.zeros(emit_rows.size,dtype=np.float32); amounts[material]=decision.requested_amount[emit_rows][material]
    return build_subject_object_interaction_intents(entity_ids=stable_ids,subject_indices=np.asarray(active,dtype=np.int32)[emit_rows],object_ids=object_ids,kinds=kinds,material_channels=channels,requested_amounts=amounts,tick=tick)

__all__=["SUBJECT_OBJECT_INTENT_SCHEMA","SubjectObjectIntentChoice","SubjectObjectIntentDecision","SubjectObjectIntentSystem","build_subject_object_intent_decision","materialize_subject_object_interaction_intents"]
