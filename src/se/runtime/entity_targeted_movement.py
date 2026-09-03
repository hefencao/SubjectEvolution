"""Default-off current-observed entity-targeted MOVE_SOCIAL mediation.

This owner does not choose an Action or a target.  It consumes only an existing
parameterized world intent after ordinary Action sampling and stable-target
materialization.  A stable target becomes physically actionable only while the
same identity is still present in the owner's current channel-loss-gated partner
observation.  Retained identity alone is never a position oracle.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
import numpy as np

from ..intents import ActionIntentBatch, ActionResolutionBatch, FailureReason
from ..policy import Action

CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCHEMA = (
    "current-observed-entity-targeted-move-social-v1"
)


@dataclass(frozen=True)
class CurrentObservedEntityTargetedMovementPlan:
    requested: np.ndarray
    current_observed: np.ndarray
    valid_target: np.ndarray
    applied: np.ndarray
    at_target: np.ndarray

    @property
    def requested_count(self) -> int:
        return int(np.count_nonzero(self.requested))

    @property
    def applied_count(self) -> int:
        return int(np.count_nonzero(self.applied))

    @property
    def invalid_target_count(self) -> int:
        return int(np.count_nonzero(self.requested & ~self.valid_target))

    @property
    def colocated_count(self) -> int:
        return int(np.count_nonzero(self.applied & self.at_target))


def _minimum_image(delta: np.ndarray, span: float) -> np.ndarray:
    values = np.asarray(delta, dtype=np.float64)
    if not np.isfinite(span) or span <= 0.0:
        raise ValueError("periodic movement span must be positive and finite")
    return (values + 0.5 * float(span)) % float(span) - 0.5 * float(span)


def _empty_plan(count: int) -> CurrentObservedEntityTargetedMovementPlan:
    return CurrentObservedEntityTargetedMovementPlan(
        requested=np.zeros(count, dtype=bool),
        current_observed=np.zeros(count, dtype=bool),
        valid_target=np.zeros(count, dtype=bool),
        applied=np.zeros(count, dtype=bool),
        at_target=np.zeros(count, dtype=bool),
    )


def mediate_current_observed_entity_targeted_move_social(
    *,
    schema: str,
    active_indices: np.ndarray,
    partner_entity_ids: np.ndarray | None,
    partner_mask: np.ndarray | None,
    world_entity_ids: np.ndarray,
    world_alive: np.ndarray,
    world_x: np.ndarray,
    world_y: np.ndarray,
    intents: ActionIntentBatch,
    resolutions: ActionResolutionBatch,
    world_width: float,
    world_height: float,
    periodic: bool,
) -> tuple[ActionIntentBatch, ActionResolutionBatch, CurrentObservedEntityTargetedMovementPlan]:
    """Apply one common host movement plan after ordinary conflict resolution.

    Invalid targeted rows become ``INVALID_TARGET`` and therefore never enter
    the existing world ``movers`` set.  Valid rows only replace movement
    direction; all ordinary movement/terrain/load/functional cost ownership is
    intentionally left downstream and unchanged.
    """
    count = int(intents.action.size)
    if schema == "disabled":
        return intents, resolutions, _empty_plan(count)
    if schema != CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCHEMA:
        raise ValueError(f"unsupported entity-targeted movement schema: {schema!r}")
    if resolutions.success.shape != (count,) or resolutions.failure_reason.shape != (count,):
        raise ValueError("movement resolution arrays must align with intents")

    routes = getattr(intents, "candidate_route", None)
    target_ids_raw = getattr(intents, "target_entity_id", None)
    if routes is None or target_ids_raw is None:
        return intents, resolutions, _empty_plan(count)
    route = np.asarray(routes, dtype=bool)
    target_ids = np.asarray(target_ids_raw, dtype=np.uint64)
    if route.shape != (count,) or target_ids.shape != (count,):
        raise ValueError("movement candidate route/target ids must align with intents")

    action = np.asarray(intents.action, dtype=np.int16)
    requested = (
        route
        & (action == int(Action.MOVE_SOCIAL))
        & (target_ids != np.uint64(0))
    )
    if not np.any(requested):
        return intents, resolutions, CurrentObservedEntityTargetedMovementPlan(
            requested=requested,
            current_observed=np.zeros(count, dtype=bool),
            valid_target=np.zeros(count, dtype=bool),
            applied=np.zeros(count, dtype=bool),
            at_target=np.zeros(count, dtype=bool),
        )

    active = np.asarray(active_indices, dtype=np.int32)
    carriers = np.asarray(intents.carrier_index, dtype=np.int32)
    target_rows = np.asarray(intents.target_index, dtype=np.int32)
    ids = np.asarray(world_entity_ids, dtype=np.uint64)
    alive = np.asarray(world_alive, dtype=bool)
    x = np.asarray(world_x, dtype=np.float64)
    y = np.asarray(world_y, dtype=np.float64)
    capacity = int(ids.size)
    if any(value.shape != (capacity,) for value in (alive, x, y)):
        raise ValueError("world entity identity/alive/position arrays must share capacity")
    if carriers.shape != (count,) or target_rows.shape != (count,):
        raise ValueError("movement carrier/target rows must align with intents")
    if np.any(carriers < 0) or np.any(carriers >= capacity):
        raise ValueError("movement carrier index out of bounds")
    if active.ndim != 1 or np.unique(active).size != active.size:
        raise ValueError("active movement rows must be unique and one-dimensional")
    position_by_carrier = {int(row): pos for pos, row in enumerate(active.tolist())}
    try:
        observation_rows = np.asarray(
            [position_by_carrier[int(row)] for row in carriers.tolist()], dtype=np.int32
        )
    except KeyError as error:
        raise ValueError("every movement intent carrier must occur in active rows") from error

    current_observed = np.zeros(count, dtype=bool)
    if partner_entity_ids is not None and partner_mask is not None:
        partner_ids = np.asarray(partner_entity_ids, dtype=np.uint64)
        visible = np.asarray(partner_mask, dtype=bool)
        if partner_ids.shape != visible.shape or partner_ids.ndim != 2:
            raise ValueError("partner identity/mask arrays must be aligned 2-D surfaces")
        if partner_ids.shape[0] != active.size:
            raise ValueError("partner observation rows must align with active rows")
        for index in np.flatnonzero(requested).tolist():
            row = int(observation_rows[index])
            current_observed[index] = bool(
                np.any(visible[row] & (partner_ids[row] == target_ids[index]))
            )

    in_bounds = (target_rows >= 0) & (target_rows < capacity)
    safe_targets = np.where(in_bounds, target_rows, 0).astype(np.int32)
    identity_exact = in_bounds & (ids[safe_targets] == target_ids)
    target_alive = in_bounds & alive[safe_targets]
    not_self = in_bounds & (safe_targets != carriers)
    valid_target = requested & current_observed & identity_exact & target_alive & not_self

    success = np.asarray(resolutions.success, dtype=bool).copy()
    failure = np.asarray(resolutions.failure_reason, dtype=np.uint8).copy()
    invalid = requested & ~valid_target
    success[invalid] = False
    failure[invalid] = np.uint8(FailureReason.INVALID_TARGET)

    out_x = np.asarray(intents.direction_x, dtype=np.float32).copy()
    out_y = np.asarray(intents.direction_y, dtype=np.float32).copy()
    applied = valid_target & success
    at_target = np.zeros(count, dtype=bool)
    rows = np.flatnonzero(applied)
    if rows.size:
        owner = carriers[rows]
        target = safe_targets[rows]
        rel_x = x[target] - x[owner]
        rel_y = y[target] - y[owner]
        if periodic:
            rel_x = _minimum_image(rel_x, world_width)
            rel_y = _minimum_image(rel_y, world_height)
        norm = np.hypot(rel_x, rel_y)
        colocated = norm <= 1.0e-12
        at_target[rows] = colocated
        nonzero = ~colocated
        if np.any(nonzero):
            target_rows_nonzero = rows[nonzero]
            out_x[target_rows_nonzero] = (
                rel_x[nonzero] / norm[nonzero]
            ).astype(np.float32)
            out_y[target_rows_nonzero] = (
                rel_y[nonzero] / norm[nonzero]
            ).astype(np.float32)
        if np.any(colocated):
            target_rows_zero = rows[colocated]
            out_x[target_rows_zero] = np.float32(0.0)
            out_y[target_rows_zero] = np.float32(0.0)

    return (
        replace(intents, direction_x=out_x, direction_y=out_y),
        replace(resolutions, success=success, failure_reason=failure),
        CurrentObservedEntityTargetedMovementPlan(
            requested=requested,
            current_observed=current_observed,
            valid_target=valid_target,
            applied=applied,
            at_target=at_target,
        ),
    )


__all__ = [
    "CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_SCHEMA",
    "CurrentObservedEntityTargetedMovementPlan",
    "mediate_current_observed_entity_targeted_move_social",
]


def mediate_simulation_current_observed_entity_targeted_move_social(
    simulation: object,
    active_indices: np.ndarray,
    information: object,
    intents: ActionIntentBatch,
    resolutions: ActionResolutionBatch,
    stats: object,
) -> tuple[ActionIntentBatch, ActionResolutionBatch]:
    """Apply the configured mediation at the thin Simulation orchestration seam.

    This wrapper intentionally owns no policy or world state. It gathers the
    already-computed current observation/world views, delegates to the pure
    mediator above, writes only step-local accounting, and returns the same
    mediated intent/resolution pair consumed by the existing world commit.
    """

    cfg = getattr(simulation, "cfg")
    schema = str(cfg.policy.subject_entity_targeted_movement_mediation_schema)
    if schema == "disabled":
        return intents, resolutions
    entities = getattr(simulation, "entities")
    mediated_intents, mediated_resolutions, plan = mediate_current_observed_entity_targeted_move_social(
        schema=schema,
        active_indices=active_indices,
        partner_entity_ids=getattr(information, "partner_entity_id", None),
        partner_mask=getattr(information, "partner_mask", None),
        world_entity_ids=entities.entity_id,
        world_alive=entities.alive,
        world_x=entities.x,
        world_y=entities.y,
        intents=intents,
        resolutions=resolutions,
        world_width=cfg.world.width,
        world_height=cfg.world.height,
        periodic=cfg.world.periodic,
    )
    stats.entity_targeted_move_social_requested = plan.requested_count
    stats.entity_targeted_move_social_applied = plan.applied_count
    stats.entity_targeted_move_social_invalid_target = plan.invalid_target_count
    stats.entity_targeted_move_social_colocated = plan.colocated_count
    return mediated_intents, mediated_resolutions
