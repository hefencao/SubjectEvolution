"""Pure mechanical prototype for current-observed entity-targeted MOVE_SOCIAL.

No Simulation owner is imported or instantiated here. The prototype models only
an intent-local world-action seam after stable target materialization.
"""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np

from se.intents import FailureReason
from se.policy import Action

_MOVE_SOCIAL = int(Action.MOVE_SOCIAL)


@dataclass(frozen=True)
class TargetedMovementPlan:
    requested: np.ndarray
    current_observed: np.ndarray
    valid: np.ndarray
    applied: np.ndarray
    at_target: np.ndarray
    success: np.ndarray
    failure_reason: np.ndarray
    direction_x: np.ndarray
    direction_y: np.ndarray


def _minimum_image(delta: np.ndarray, span: float) -> np.ndarray:
    values = np.asarray(delta, dtype=np.float64)
    if not np.isfinite(span) or span <= 0.0:
        raise ValueError("periodic span must be positive and finite")
    return (values + 0.5 * float(span)) % float(span) - 0.5 * float(span)


def plan_current_observed_entity_targeted_move_social(
    *,
    active_indices: np.ndarray,
    carrier_indices: np.ndarray,
    actions: np.ndarray,
    candidate_route: np.ndarray,
    target_entity_ids: np.ndarray,
    target_indices: np.ndarray,
    partner_entity_ids: np.ndarray,
    partner_mask: np.ndarray,
    world_entity_ids: np.ndarray,
    world_alive: np.ndarray,
    world_x: np.ndarray,
    world_y: np.ndarray,
    base_direction_x: np.ndarray,
    base_direction_y: np.ndarray,
    world_width: float,
    world_height: float,
    periodic: bool,
) -> TargetedMovementPlan:
    """Return one backend-neutral plan without mutating any supplied array.

    A targeted request exists only when an already-sampled MOVE_SOCIAL intent is
    a parameterized candidate route with a non-zero stable target. Current
    observation is an exact identity membership check against this owner's
    channel-loss-gated partner slots. Stable identity alone never grants bearing.
    """
    active = np.asarray(active_indices, dtype=np.int32)
    carriers = np.asarray(carrier_indices, dtype=np.int32)
    action = np.asarray(actions, dtype=np.int16)
    route = np.asarray(candidate_route, dtype=bool)
    target_ids = np.asarray(target_entity_ids, dtype=np.uint64)
    targets = np.asarray(target_indices, dtype=np.int32)
    partner_ids = np.asarray(partner_entity_ids, dtype=np.uint64)
    partner_visible = np.asarray(partner_mask, dtype=bool)
    entity_ids = np.asarray(world_entity_ids, dtype=np.uint64)
    alive = np.asarray(world_alive, dtype=bool)
    x = np.asarray(world_x, dtype=np.float64)
    y = np.asarray(world_y, dtype=np.float64)
    dx0 = np.asarray(base_direction_x, dtype=np.float32)
    dy0 = np.asarray(base_direction_y, dtype=np.float32)

    count = carriers.size
    one_d = (action, route, target_ids, targets, dx0, dy0)
    if any(v.shape != (count,) for v in one_d):
        raise ValueError("intent vectors must have one aligned row per carrier")
    if active.ndim != 1 or np.unique(active).size != active.size:
        raise ValueError("active indices must be unique one-dimensional rows")
    if partner_ids.shape != partner_visible.shape or partner_ids.ndim != 2:
        raise ValueError("partner identity/mask arrays must be aligned 2-D surfaces")
    if partner_ids.shape[0] != active.size:
        raise ValueError("partner observation rows must align with active indices")
    capacity = entity_ids.size
    if any(v.shape != (capacity,) for v in (alive, x, y)):
        raise ValueError("world identity/alive/position arrays must share capacity")
    if np.any(carriers < 0) or np.any(carriers >= capacity):
        raise ValueError("carrier index out of bounds")
    if np.unique(carriers).size != count:
        raise ValueError("intent carriers must be unique")

    position_by_carrier = {int(row): pos for pos, row in enumerate(active.tolist())}
    try:
        owner_obs_rows = np.asarray([position_by_carrier[int(row)] for row in carriers], dtype=np.int32)
    except KeyError as error:
        raise ValueError("every intent carrier must occur in active indices") from error

    requested = route & (action == _MOVE_SOCIAL) & (target_ids != np.uint64(0))
    current_observed = np.zeros(count, dtype=bool)
    for i in np.flatnonzero(requested).tolist():
        obs_row = int(owner_obs_rows[i])
        current_observed[i] = bool(
            np.any(partner_visible[obs_row] & (partner_ids[obs_row] == target_ids[i]))
        )

    target_in_bounds = (targets >= 0) & (targets < capacity)
    safe_targets = np.where(target_in_bounds, targets, 0).astype(np.int32)
    target_identity_exact = target_in_bounds & (entity_ids[safe_targets] == target_ids)
    target_alive = target_in_bounds & alive[safe_targets]
    not_self = target_in_bounds & (safe_targets != carriers)
    valid = requested & current_observed & target_identity_exact & target_alive & not_self

    out_x = dx0.copy()
    out_y = dy0.copy()
    at_target = np.zeros(count, dtype=bool)
    applied = np.zeros(count, dtype=bool)
    success = np.ones(count, dtype=bool)
    failure = np.full(count, int(FailureReason.NONE), dtype=np.uint8)

    invalid_requested = requested & ~valid
    success[invalid_requested] = False
    failure[invalid_requested] = np.uint8(FailureReason.INVALID_TARGET)

    valid_rows = np.flatnonzero(valid)
    if valid_rows.size:
        owner = carriers[valid_rows]
        target = safe_targets[valid_rows]
        rel_x = x[target] - x[owner]
        rel_y = y[target] - y[owner]
        if periodic:
            rel_x = _minimum_image(rel_x, world_width)
            rel_y = _minimum_image(rel_y, world_height)
        norm = np.hypot(rel_x, rel_y)
        at = norm <= 1.0e-12
        at_target[valid_rows] = at
        nonzero = ~at
        if np.any(nonzero):
            rows = valid_rows[nonzero]
            out_x[rows] = (rel_x[nonzero] / norm[nonzero]).astype(np.float32)
            out_y[rows] = (rel_y[nonzero] / norm[nonzero]).astype(np.float32)
        if np.any(at):
            rows = valid_rows[at]
            out_x[rows] = np.float32(0.0)
            out_y[rows] = np.float32(0.0)
        applied[valid_rows] = True

    return TargetedMovementPlan(
        requested=requested,
        current_observed=current_observed,
        valid=valid,
        applied=applied,
        at_target=at_target,
        success=success,
        failure_reason=failure,
        direction_x=out_x,
        direction_y=out_y,
    )


def validate_mediator_compatibility(*, entity_target_schema: str, object_movement_schema: str) -> None:
    """Freeze first-version precedence: two independent bearing mediators do not co-own one direction."""
    allowed = {"disabled", "current-observed-entity-targeted-move-social-v1"}
    if entity_target_schema not in allowed:
        raise ValueError("unsupported entity-targeted movement mediation schema")
    if entity_target_schema != "disabled" and object_movement_schema != "disabled":
        raise ValueError("entity-targeted and object-bearing movement mediators are mutually exclusive in v1")
