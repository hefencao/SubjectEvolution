"""Study-local bearing-only expression cut for entity-targeted MOVE_SOCIAL.

The production Simulation wrapper remains authoritative.  This context only wraps
its pure mediator dependency: production request/current-target validation,
INVALID_TARGET resolution, plan/accounting and target bearing are computed first;
then valid/applied rows have their direction restored to the ordinary pre-mediation
MOVE_SOCIAL direction.  No Action, target, observation, resolution or cost owner is
changed.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, replace
from typing import Iterator

import numpy as np

import se.runtime.entity_targeted_movement as movement_module


@dataclass
class BearingExpressionCutAudit:
    calls: int = 0
    requested_rows: int = 0
    current_observed_rows: int = 0
    valid_target_rows: int = 0
    would_be_applied_rows: int = 0
    restored_direction_rows: int = 0
    steering_changed_rows: int = 0
    invalid_target_rows: int = 0

    def payload(self) -> dict[str, int]:
        return {
            "calls": int(self.calls),
            "requested_rows": int(self.requested_rows),
            "current_observed_rows": int(self.current_observed_rows),
            "valid_target_rows": int(self.valid_target_rows),
            "would_be_applied_rows": int(self.would_be_applied_rows),
            "restored_direction_rows": int(self.restored_direction_rows),
            "steering_changed_rows": int(self.steering_changed_rows),
            "invalid_target_rows": int(self.invalid_target_rows),
        }


@contextmanager
def bearing_expression_cut() -> Iterator[BearingExpressionCutAudit]:
    """Temporarily cut only physical bearing expression after production mediation."""
    audit = BearingExpressionCutAudit()
    original = movement_module.mediate_current_observed_entity_targeted_move_social

    def _cut(**kwargs):
        ordinary = kwargs["intents"]
        mediated, resolutions, plan = original(**kwargs)
        applied = np.asarray(plan.applied, dtype=bool)
        requested = np.asarray(plan.requested, dtype=bool)
        current = np.asarray(plan.current_observed, dtype=bool)
        valid = np.asarray(plan.valid_target, dtype=bool)
        ordinary_x = np.asarray(ordinary.direction_x, dtype=np.float32)
        ordinary_y = np.asarray(ordinary.direction_y, dtype=np.float32)
        production_x = np.asarray(mediated.direction_x, dtype=np.float32)
        production_y = np.asarray(mediated.direction_y, dtype=np.float32)
        changed = applied & ((production_x != ordinary_x) | (production_y != ordinary_y))
        out_x = production_x.copy()
        out_y = production_y.copy()
        out_x[applied] = ordinary_x[applied]
        out_y[applied] = ordinary_y[applied]
        audit.calls += 1
        audit.requested_rows += int(np.count_nonzero(requested))
        audit.current_observed_rows += int(np.count_nonzero(current))
        audit.valid_target_rows += int(np.count_nonzero(valid))
        audit.would_be_applied_rows += int(np.count_nonzero(applied))
        audit.restored_direction_rows += int(np.count_nonzero(applied))
        audit.steering_changed_rows += int(np.count_nonzero(changed))
        audit.invalid_target_rows += int(np.count_nonzero(requested & ~valid))
        return replace(mediated, direction_x=out_x, direction_y=out_y), resolutions, plan

    movement_module.mediate_current_observed_entity_targeted_move_social = _cut
    try:
        yield audit
    finally:
        movement_module.mediate_current_observed_entity_targeted_move_social = original


__all__ = ["BearingExpressionCutAudit", "bearing_expression_cut"]
