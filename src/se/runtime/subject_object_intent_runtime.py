"""Runtime phase for subject-owned endogenous ENV-E2 intents."""
from __future__ import annotations
import numpy as np
from ..subjects.object_interaction_intent import SubjectObjectIntentSystem, build_subject_object_intent_decision, materialize_subject_object_interaction_intents
from ..subjects.object_interaction_event import build_carrier_side_object_interaction_events, ReceivedObjectInteractionEventBatch
from ..subjects.object_interaction_consequence import build_carrier_side_object_interaction_consequence_content, CarrierSideObjectInteractionConsequenceBatch
from ..subject_vm.config import SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SIGNED_CARRIER_SCHEMA
from .resource_metabolism import resource_store_capacity_and_room

class SubjectObjectIntentMixin:
    def _initialize_subject_object_intent_owner(self) -> None:
        self.subject_object_intent_system = SubjectObjectIntentSystem.from_config(self.cfg)
        self.last_subject_object_intent_decision = None
        self.last_subject_object_interaction_intents = None
        self.last_subject_object_interaction_resolution = None
        self.last_subject_object_interaction_event_batch = ReceivedObjectInteractionEventBatch.empty(self.entities.alive.size)
        self.last_subject_object_interaction_consequence_batch = CarrierSideObjectInteractionConsequenceBatch.empty(self.entities.alive.size)

    def _settle_endogenous_subject_object_intents(self, *, info, active: np.ndarray) -> None:
        system=self.subject_object_intent_system
        if not system.enabled:
            self.last_subject_object_intent_decision=None; self.last_subject_object_interaction_intents=None; self.last_subject_object_interaction_resolution=None
            self.last_subject_object_interaction_event_batch=ReceivedObjectInteractionEventBatch.empty(self.entities.alive.size)
            self.last_subject_object_interaction_consequence_batch=CarrierSideObjectInteractionConsequenceBatch.empty(self.entities.alive.size)
            return
        observation=getattr(info,'environment_observation',None)
        if observation is None: raise RuntimeError('enabled subject-object intent owner requires ENV-D observation batch')
        rows=np.asarray(active,dtype=np.int32)
        capacity,room=resource_store_capacity_and_room(self.entities,rows,self.cfg,genotype=self.entities.genotype[rows],gene_start=self.policy.physiology_gene_start(self.cfg),neutralize_store_allocation=self.resource_store_allocation_ablation_enabled)
        decision=build_subject_object_intent_decision(cfg=self.cfg,system=system,active=rows,stable_ids=self.entities.entity_id,genotype=self.entities.genotype,energy=self.entities.energy,resource_store=self.entities.resource_store,store_capacity=capacity,store_room=room,observation=observation,tick=self.tick)
        intents=materialize_subject_object_interaction_intents(decision=decision,observation=observation,active=rows,stable_ids=self.entities.entity_id,tick=self.tick)
        resolution=self._settle_subject_object_interactions(intents,origin='subject-intent-owner') if intents.size else None
        event_batch=build_carrier_side_object_interaction_events(
            intents=intents, resolution=resolution, entities=self.entities, origin='subject-intent-owner'
        )
        consequence_batch = CarrierSideObjectInteractionConsequenceBatch.empty(self.entities.alive.size)
        reception_batch = event_batch
        if self.subject_vm.interaction_event_reception_enabled and (
            self.subject_vm.interaction_event_reception_carrier_schema
            == SUBJECT_VM_INTERACTION_EVENT_RECEPTION_SIGNED_CARRIER_SCHEMA
        ):
            consequence_batch = build_carrier_side_object_interaction_consequence_content(
                intents=intents, resolution=resolution, entities=self.entities, origin='subject-intent-owner'
            )
            reception_batch = consequence_batch
        self.subject_vm.enqueue_interaction_events(reception_batch, settle_tick=self.tick)
        self.last_subject_object_intent_decision=decision; self.last_subject_object_interaction_intents=intents; self.last_subject_object_interaction_resolution=resolution
        self.last_subject_object_interaction_event_batch=event_batch
        self.last_subject_object_interaction_consequence_batch=consequence_batch

__all__=["SubjectObjectIntentMixin","SubjectObjectIntentSystem"]
