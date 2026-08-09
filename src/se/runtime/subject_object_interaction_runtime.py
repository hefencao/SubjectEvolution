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
        """Synchronously settle explicit low-semantic subject/object intents.

        ENV-E2 intentionally leaves intent production outside policy and Subject
        Graph ownership.  Callers must submit explicit intents against the current
        host-authoritative state.  Material carried by a subject is represented by
        the existing ``EntityState.resource_store`` and is therefore already seen
        by the general movement load-burden mechanism on subsequent ticks.
        """
        if self.gpu_runtime is not None:
            self.sync_host_semantic_state()
        system = self.subject_object_interaction_system
        if not system.enabled:
            return settle_subject_object_interactions(
                cfg=self.cfg,
                system=system,
                entities=self.entities,
                object_store=self.environment.object_store,
                intents=intents,
                subject_store_room=np.zeros((self.entities.alive.size, 4), dtype=np.float64),
                tick=self.tick,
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
        )
        if self.gpu_runtime is not None:
            self.entity_device_version += 1
            self.gpu_runtime.sync_entity_from_host(
                self.entities, self.social, self.entity_device_version
            )
        return resolution


__all__ = ["SubjectObjectInteractionMixin", "SubjectObjectInteractionSystem"]
