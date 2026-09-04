"""Study-local cumulative natural entity-targeted movement funnel recorder.

This module deliberately owns observation only.  It delegates to the production
entity-targeted movement mediator, records stage masks/identities, and restores
only production-applied directions exactly like the frozen v0.529 bearing cut.
Nothing recorded here is returned to policy/world/runtime selection.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from typing import Callable, Iterator, Mapping

import numpy as np
import se.runtime.entity_targeted_movement as movement_module

STAGES = ("requested", "current_observed", "valid_target", "would_be_applied", "steering_changed", "invalid_target")


@dataclass
class FunnelAccumulator:
    calls: int = 0
    stage_counts: dict[str, int] = field(default_factory=lambda: {name: 0 for name in STAGES})
    first_hit_tick: dict[str, int | None] = field(default_factory=lambda: {name: None for name in STAGES})
    unique_pairs: dict[str, set[tuple[int, int]]] = field(default_factory=lambda: {name: set() for name in STAGES})
    structural_observations: dict[str, dict[str, int]] = field(
        default_factory=lambda: {name: {"same": 0, "different": 0, "unknown": 0} for name in STAGES}
    )
    restored_direction_rows: int = 0

    def observe(
        self,
        *,
        tick: int,
        masks: Mapping[str, np.ndarray],
        carrier_entity_ids: np.ndarray,
        target_entity_ids: np.ndarray,
        structural_signature_by_entity: Mapping[int, str] | None = None,
    ) -> None:
        self.calls += 1
        carriers = np.asarray(carrier_entity_ids, dtype=np.uint64)
        targets = np.asarray(target_entity_ids, dtype=np.uint64)
        if carriers.ndim != 1 or targets.ndim != 1 or carriers.shape != targets.shape:
            raise ValueError("funnel carrier/target identities must be aligned one-dimensional arrays")
        for name in STAGES:
            mask = np.asarray(masks[name], dtype=bool)
            if mask.shape != carriers.shape:
                raise ValueError(f"funnel mask shape drift: {name}")
            indices = np.flatnonzero(mask).tolist()
            self.stage_counts[name] += len(indices)
            if indices and self.first_hit_tick[name] is None:
                self.first_hit_tick[name] = int(tick)
            for index in indices:
                pair = (int(carriers[index]), int(targets[index]))
                self.unique_pairs[name].add(pair)
                if structural_signature_by_entity is None:
                    continue
                a = structural_signature_by_entity.get(pair[0])
                b = structural_signature_by_entity.get(pair[1])
                bucket = "unknown" if a is None or b is None else ("same" if a == b else "different")
                self.structural_observations[name][bucket] += 1

    @property
    def steering_effective(self) -> bool:
        return self.stage_counts["steering_changed"] > 0

    def payload(self) -> dict:
        return {
            "calls": int(self.calls),
            "stage_counts": {name: int(self.stage_counts[name]) for name in STAGES},
            "first_hit_tick": {name: self.first_hit_tick[name] for name in STAGES},
            "unique_pair_count": {name: len(self.unique_pairs[name]) for name in STAGES},
            "unique_pairs": {name: [list(pair) for pair in sorted(self.unique_pairs[name])] for name in STAGES},
            "structural_observations": {
                name: {key: int(value) for key, value in self.structural_observations[name].items()}
                for name in STAGES
            },
            "restored_direction_rows": int(self.restored_direction_rows),
            "steering_effective": bool(self.steering_effective),
        }


@contextmanager
def bearing_expression_cut_with_funnel(
    accumulator: FunnelAccumulator,
    *,
    structural_signature_provider: Callable[[], Mapping[int, str]] | None = None,
) -> Iterator[FunnelAccumulator]:
    """Observe the full production funnel while applying only the frozen bearing cut."""
    original = movement_module.mediate_current_observed_entity_targeted_move_social

    def wrapped(**kwargs):
        ordinary = kwargs["intents"]
        mediated, resolutions, plan = original(**kwargs)
        requested = np.asarray(plan.requested, dtype=bool)
        current = np.asarray(plan.current_observed, dtype=bool)
        valid = np.asarray(plan.valid_target, dtype=bool)
        applied = np.asarray(plan.applied, dtype=bool)
        ox = np.asarray(ordinary.direction_x, dtype=np.float32)
        oy = np.asarray(ordinary.direction_y, dtype=np.float32)
        px = np.asarray(mediated.direction_x, dtype=np.float32)
        py = np.asarray(mediated.direction_y, dtype=np.float32)
        changed = applied & ((px != ox) | (py != oy))
        masks = {
            "requested": requested,
            "current_observed": current,
            "valid_target": valid,
            "would_be_applied": applied,
            "steering_changed": changed,
            "invalid_target": requested & ~valid,
        }
        signatures = structural_signature_provider() if structural_signature_provider is not None else None
        accumulator.observe(
            tick=int(ordinary.submit_tick),
            masks=masks,
            carrier_entity_ids=np.asarray(ordinary.carrier_id, dtype=np.uint64),
            target_entity_ids=np.asarray(ordinary.target_entity_id, dtype=np.uint64),
            structural_signature_by_entity=signatures,
        )
        out_x, out_y = px.copy(), py.copy()
        out_x[applied], out_y[applied] = ox[applied], oy[applied]
        accumulator.restored_direction_rows += int(np.count_nonzero(applied))
        return replace(mediated, direction_x=out_x, direction_y=out_y), resolutions, plan

    movement_module.mediate_current_observed_entity_targeted_move_social = wrapped
    try:
        yield accumulator
    finally:
        movement_module.mediate_current_observed_entity_targeted_move_social = original


__all__ = ["FunnelAccumulator", "STAGES", "bearing_expression_cut_with_funnel"]
