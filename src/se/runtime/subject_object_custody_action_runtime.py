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

    def _settle_subject_object_custody_actions(self, *, info, decision, resolutions, action_event_ids=None) -> None:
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
        rows = np.flatnonzero(request.settlement_eligible)
        active_rows = np.asarray(self.last_active, dtype=np.int32)
        event_ids = (
            np.zeros(request.transition.size, dtype=np.uint64)
            if action_event_ids is None
            else np.asarray(action_event_ids, dtype=np.uint64)
        )
        if active_rows.size != request.transition.size or event_ids.shape != request.transition.shape:
            raise RuntimeError("SUBJ-OA1 active-row provenance drift")
        if rows.size:
            results = self.environment.object_custody_system.settle_transition_batch(
                cfg=self.cfg,
                store=self.environment.object_store,
                entities=self.entities,
                actor_rows=active_rows[rows],
                object_ids=request.target_object_id[rows],
                transitions=request.transition[rows],
                tick=int(self.tick),
                contact_radius=float(self.cfg.environment.environment_subject_object_contact_radius),
                source_action_event_ids=event_ids[rows],
                source_action_event_ticks=np.full(rows.size, int(self.tick), dtype=np.int64),
            )
            for result in results:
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
        else:
            results = ()
        self.last_subject_object_custody_action_request = request
        self.last_subject_object_custody_action_results = tuple(results)


__all__ = ["SubjectObjectCustodyActionMixin", "SubjectObjectCustodyActionSystem"]
