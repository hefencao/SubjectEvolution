"""Runtime owner for SUBJ-OA1 canonical-Action custody actuation."""
from __future__ import annotations

import numpy as np

from ..env.object_custody import ObjectCustodyTransitionFailure
from ..subjects.object_custody_action import (
    SubjectObjectCustodyActionSystem,
    build_subject_object_custody_action_request,
)


class SubjectObjectCustodyActionMixin:
    def _initialize_subject_object_custody_action_owner(self) -> None:
        self.subject_object_custody_action_system = SubjectObjectCustodyActionSystem.from_config(self.cfg)
        self.last_subject_object_custody_action_request = None
        self.last_subject_object_custody_action_results = None

    def _settle_subject_object_custody_actions(self, *, info, decision, resolutions) -> None:
        system = self.subject_object_custody_action_system
        if not system.enabled:
            self.last_subject_object_custody_action_request = None
            self.last_subject_object_custody_action_results = None
            return
        observation = getattr(info, "environment_observation", None)
        if observation is None:
            raise RuntimeError("enabled SUBJ-OA1 requires ENV-D observation batch")
        request = build_subject_object_custody_action_request(
            system=system,
            decision=decision,
            base_action_success=np.asarray(resolutions.success, dtype=bool),
            observation=observation,
            contact_radius=float(self.cfg.environment.environment_subject_object_contact_radius),
        )
        results = []
        rows = np.flatnonzero(request.settlement_eligible)
        active_rows = np.asarray(self.last_active, dtype=np.int32)
        if active_rows.size != request.transition.size:
            raise RuntimeError("SUBJ-OA1 active-row provenance drift")
        custody = self.environment.object_custody_system
        for local_row in rows.tolist():
            result = custody.settle_transition(
                cfg=self.cfg,
                store=self.environment.object_store,
                entities=self.entities,
                actor_row=int(active_rows[local_row]),
                object_id=int(request.target_object_id[local_row]),
                transition=int(request.transition[local_row]),
                tick=int(self.tick),
                contact_radius=float(self.cfg.environment.environment_subject_object_contact_radius),
            )
            contested_loss = bool(
                result.contested
                and not result.success
                and result.failure == ObjectCustodyTransitionFailure.CONTESTED_ACCESS_LOST
            )
            system.record_settlement(
                success=bool(result.success),
                contested=bool(result.contested),
                contested_loss=contested_loss,
            )
            results.append(result)
        self.last_subject_object_custody_action_request = request
        self.last_subject_object_custody_action_results = tuple(results)


__all__ = ["SubjectObjectCustodyActionMixin", "SubjectObjectCustodyActionSystem"]
