"""Runtime phase for subject-owned endogenous ENV-E2 intents."""
from __future__ import annotations
import numpy as np
from ..subjects.object_interaction_intent import SubjectObjectIntentSystem, build_subject_object_intent_decision, materialize_subject_object_interaction_intents
from .resource_metabolism import resource_store_capacity_and_room

class SubjectObjectIntentMixin:
    def _initialize_subject_object_intent_owner(self) -> None:
        self.subject_object_intent_system = SubjectObjectIntentSystem.from_config(self.cfg)
        self.last_subject_object_intent_decision = None
        self.last_subject_object_interaction_intents = None
        self.last_subject_object_interaction_resolution = None

    def _settle_endogenous_subject_object_intents(self, *, info, active: np.ndarray) -> None:
        system=self.subject_object_intent_system
        if not system.enabled:
            self.last_subject_object_intent_decision=None; self.last_subject_object_interaction_intents=None; self.last_subject_object_interaction_resolution=None; return
        observation=getattr(info,'environment_observation',None)
        if observation is None: raise RuntimeError('enabled subject-object intent owner requires ENV-D observation batch')
        rows=np.asarray(active,dtype=np.int32)
        capacity,room=resource_store_capacity_and_room(self.entities,rows,self.cfg,genotype=self.entities.genotype[rows],gene_start=self.policy.physiology_gene_start(self.cfg),neutralize_store_allocation=self.resource_store_allocation_ablation_enabled)
        decision=build_subject_object_intent_decision(cfg=self.cfg,system=system,active=rows,stable_ids=self.entities.entity_id,genotype=self.entities.genotype,energy=self.entities.energy,resource_store=self.entities.resource_store,store_capacity=capacity,store_room=room,observation=observation,tick=self.tick)
        intents=materialize_subject_object_interaction_intents(decision=decision,observation=observation,active=rows,stable_ids=self.entities.entity_id,tick=self.tick)
        resolution=self._settle_subject_object_interactions(intents,origin='subject-intent-owner') if intents.size else None
        self.last_subject_object_intent_decision=decision; self.last_subject_object_interaction_intents=intents; self.last_subject_object_interaction_resolution=resolution

__all__=["SubjectObjectIntentMixin","SubjectObjectIntentSystem"]
