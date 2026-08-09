"""Runtime owner for inherited ENV-D object-bearing movement mediation."""
from __future__ import annotations

import numpy as np

from ..subjects.object_movement_mediation import (
    SubjectObjectMovementMediationSystem,
    mediate_subject_object_movement,
)


class SubjectObjectMovementMixin:
    def _initialize_subject_object_movement_mediation(self) -> None:
        self.subject_object_movement_system = SubjectObjectMovementMediationSystem.from_config(self.cfg)
        self.last_subject_object_movement_decision = None

    def _mediate_subject_object_movement(self, *, info, active: np.ndarray, decision):
        system = self.subject_object_movement_system
        if not system.enabled:
            self.last_subject_object_movement_decision = None
            return decision
        observation = getattr(info, "environment_observation", None)
        if observation is None:
            raise RuntimeError("enabled SUBJ-OM1 requires ENV-D observation batch")
        mediated, movement = mediate_subject_object_movement(
            cfg=self.cfg,
            system=system,
            active=np.asarray(active, dtype=np.int32),
            stable_ids=self.entities.entity_id,
            genotype=self.entities.genotype,
            energy=self.entities.energy,
            resource_store=self.entities.resource_store,
            observation=observation,
            decision=decision,
            tick=self.tick,
        )
        self.last_subject_object_movement_decision = movement
        return mediated


__all__ = ["SubjectObjectMovementMixin", "SubjectObjectMovementMediationSystem"]
