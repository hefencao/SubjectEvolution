"""Study-local compatibility repair for the historical bearing-expression cut.

The production ActionIntentBatch legitimately permits ``target_entity_id=None``
when no parameterized candidate surface exists.  The historical observer only
used target IDs for changed-record logging but converted the optional field
unconditionally.  This copy preserves every production/cut semantic and treats
an absent optional target sidecar as zero for logging only.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from typing import Any, Iterator

import numpy as np
import se.runtime.entity_targeted_movement as movement_module


@dataclass
class BearingAudit:
    calls: int = 0
    requested_rows: int = 0
    current_observed_rows: int = 0
    valid_target_rows: int = 0
    would_be_applied_rows: int = 0
    steering_changed_rows: int = 0
    restored_direction_rows: int = 0
    invalid_target_rows: int = 0
    changed_records: list[dict[str, Any]] = field(default_factory=list)

    def payload(self) -> dict[str, Any]:
        return {
            "calls": int(self.calls),
            "requested_rows": int(self.requested_rows),
            "current_observed_rows": int(self.current_observed_rows),
            "valid_target_rows": int(self.valid_target_rows),
            "would_be_applied_rows": int(self.would_be_applied_rows),
            "steering_changed_rows": int(self.steering_changed_rows),
            "restored_direction_rows": int(self.restored_direction_rows),
            "invalid_target_rows": int(self.invalid_target_rows),
            "changed_records": list(self.changed_records),
        }


def _logging_targets(ordinary: Any, count: int) -> np.ndarray:
    raw = getattr(ordinary, "target_entity_id", None)
    if raw is None:
        return np.zeros(count, dtype=np.uint64)
    out = np.asarray(raw, dtype=np.uint64)
    if out.shape != (count,):
        raise ValueError("bearing observer target sidecar shape drift")
    return out


@contextmanager
def _wrap(*, restore: bool) -> Iterator[BearingAudit]:
    audit = BearingAudit()
    original = movement_module.mediate_current_observed_entity_targeted_move_social

    def wrapped(**kwargs):
        ordinary = kwargs["intents"]
        mediated, resolutions, plan = original(**kwargs)
        applied = np.asarray(plan.applied, dtype=bool)
        requested = np.asarray(plan.requested, dtype=bool)
        current = np.asarray(plan.current_observed, dtype=bool)
        valid = np.asarray(plan.valid_target, dtype=bool)
        ox = np.asarray(ordinary.direction_x, dtype=np.float32)
        oy = np.asarray(ordinary.direction_y, dtype=np.float32)
        px = np.asarray(mediated.direction_x, dtype=np.float32)
        py = np.asarray(mediated.direction_y, dtype=np.float32)
        changed = applied & ((px != ox) | (py != oy))
        carriers = np.asarray(ordinary.carrier_id, dtype=np.uint64)
        targets = _logging_targets(ordinary, int(carriers.size))
        for index in np.flatnonzero(changed).tolist():
            audit.changed_records.append(
                {
                    "intent_index": int(index),
                    "carrier_entity_id": int(carriers[index]),
                    "target_entity_id": int(targets[index]),
                    "ordinary_direction": [float(ox[index]), float(oy[index])],
                    "production_direction": [float(px[index]), float(py[index])],
                }
            )
        audit.calls += 1
        audit.requested_rows += int(np.count_nonzero(requested))
        audit.current_observed_rows += int(np.count_nonzero(current))
        audit.valid_target_rows += int(np.count_nonzero(valid))
        audit.would_be_applied_rows += int(np.count_nonzero(applied))
        audit.steering_changed_rows += int(np.count_nonzero(changed))
        audit.invalid_target_rows += int(np.count_nonzero(requested & ~valid))
        if not restore:
            return mediated, resolutions, plan
        out_x, out_y = px.copy(), py.copy()
        out_x[applied], out_y[applied] = ox[applied], oy[applied]
        audit.restored_direction_rows += int(np.count_nonzero(applied))
        return replace(mediated, direction_x=out_x, direction_y=out_y), resolutions, plan

    movement_module.mediate_current_observed_entity_targeted_move_social = wrapped
    try:
        yield audit
    finally:
        movement_module.mediate_current_observed_entity_targeted_move_social = original


@contextmanager
def bearing_expression_cut() -> Iterator[BearingAudit]:
    with _wrap(restore=True) as audit:
        yield audit


@contextmanager
def recording_bearing_expression() -> Iterator[BearingAudit]:
    with _wrap(restore=False) as audit:
        yield audit


__all__ = ["BearingAudit", "bearing_expression_cut", "recording_bearing_expression"]
