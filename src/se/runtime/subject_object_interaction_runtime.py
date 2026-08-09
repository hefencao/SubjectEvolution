"""Simulation-owned ENV-E2 subject/object interaction API."""
from __future__ import annotations

import numpy as np

from .resource_metabolism import resource_store_capacity_and_room
from .subject_object_interaction import (
    SubjectObjectInteractionIntentBatch,
    SubjectObjectInteractionResolutionBatch,
    SubjectObjectInteractionSystem,
    settle_subject_object_interactions,
)


class SubjectObjectInteractionMixin:
    def settle_subject_object_interactions(
        self, intents: SubjectObjectInteractionIntentBatch
    ) -> SubjectObjectInteractionResolutionBatch:
        """Settle explicit staging intents; this remains an intervention boundary."""
        return self._settle_subject_object_interactions(
            intents, origin="explicit-staging", sync_gpu=True
        )

    def _settle_subject_object_interactions(
        self, intents: SubjectObjectInteractionIntentBatch, *, origin: str, sync_gpu: bool = False
    ) -> SubjectObjectInteractionResolutionBatch:
        if sync_gpu and self.gpu_runtime is not None:
            self.sync_host_semantic_state()
        system = self.subject_object_interaction_system
        self.environment.sync_object_custody(self.entities)
        custody_system = self.environment.object_custody_system
        if not system.enabled:
            return settle_subject_object_interactions(
                cfg=self.cfg,
                system=system,
                entities=self.entities,
                object_store=self.environment.object_store,
                intents=intents,
                subject_store_room=np.zeros((self.entities.alive.size, 4), dtype=np.float64),
                tick=self.tick,
                origin=origin,
                custody_system=custody_system,
            )
        if not hasattr(self.entities, "resource_store"):
            raise RuntimeError("ENV-E2 requires subject raw resource_store state")
        all_rows = np.arange(self.entities.alive.size, dtype=np.int32)
        _capacity, room = resource_store_capacity_and_room(
            self.entities,
            all_rows,
            self.cfg,
            genotype=self.entities.genotype,
            gene_start=self.policy.physiology_gene_start(self.cfg),
            neutralize_store_allocation=self.resource_store_allocation_ablation_enabled,
        )
        resolution = settle_subject_object_interactions(
            cfg=self.cfg,
            system=system,
            entities=self.entities,
            object_store=self.environment.object_store,
            intents=intents,
            subject_store_room=room,
            tick=self.tick,
            origin=origin,
            custody_system=custody_system,
        )
        if sync_gpu and self.gpu_runtime is not None:
            self.entity_device_version += 1
            self.gpu_runtime.sync_entity_from_host(
                self.entities, self.social, self.entity_device_version
            )
        return resolution


__all__ = ["SubjectObjectInteractionMixin", "SubjectObjectInteractionSystem"]
