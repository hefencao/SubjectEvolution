"""The explicit proposal -> intent -> resolution boundary for world actions."""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from typing import Any
import numpy as np

from .policy import Action, PolicyDecision


class FailureReason(IntEnum):
    NONE = 0
    INVALID_TARGET = 1
    INSUFFICIENT_CAPACITY = 2
    INSUFFICIENT_RESOURCE = 3
    DISABLED_BY_INTERVENTION = 4
    INVALID_ARGUMENT = 5


@dataclass(frozen=True)
class ActionIntentBatch:
    """Read-only action requests produced from a stable observation snapshot."""

    intent_id: np.ndarray
    carrier_index: np.ndarray
    carrier_id: np.ndarray
    action: np.ndarray
    target_index: np.ndarray
    direction_x: np.ndarray
    direction_y: np.ndarray
    sampled_probability: np.ndarray
    submit_tick: int
    proposer_subject_id: np.ndarray | None = None
    controller_kind: np.ndarray | None = None
    contributor_subject_ids: np.ndarray | None = None
    contributor_controller_kinds: np.ndarray | None = None
    contribution_weights: np.ndarray | None = None
    heuristic_control: np.ndarray | None = None
    autonomy_control: np.ndarray | None = None
    # Stable target/argument/provenance sidecars for parameterized proposals.
    # Legacy policy intents continue to use ``target_index``; production
    # candidate routes fill these fields without changing the dense policy
    # arrays or introducing semantic labels.
    target_entity_id: np.ndarray | None = None
    argument_coordinates: np.ndarray | None = None
    argument_values: np.ndarray | None = None
    cognition_ordinal: np.ndarray | None = None
    candidate_action_id: np.ndarray | None = None
    candidate_route: np.ndarray | None = None
    policy_intent_id: np.ndarray | None = None
    # Optional explicit relation provenance carried by a graph candidate.
    # These fields are structural transport only; arbitration and settlement
    # do not infer or rank relations from them.
    relation_reference_slots: np.ndarray | None = None
    relation_reference_event_ids: np.ndarray | None = None
    relation_source_entity_ids: np.ndarray | None = None
    relation_target_entity_ids: np.ndarray | None = None
    relation_source_subject_ids: np.ndarray | None = None
    relation_target_subject_ids: np.ndarray | None = None


@dataclass
class ActionResolutionBatch:
    """The sole input accepted by the world-commit phase."""

    intent_id: np.ndarray
    success: np.ndarray
    failure_reason: np.ndarray
    resource_delta: np.ndarray
    internal_resource_delta: np.ndarray
    energy_cost: np.ndarray


def build_intents(
    active: np.ndarray,
    stable_ids: np.ndarray,
    decision: PolicyDecision,
    tick: int,
    *,
    proposer_subject_id: np.ndarray | None = None,
    controller_kind: np.ndarray | None = None,
    contributor_subject_ids: np.ndarray | None = None,
    contributor_controller_kinds: np.ndarray | None = None,
    contribution_weights: np.ndarray | None = None,
    heuristic_control: np.ndarray | None = None,
    autonomy_control: np.ndarray | None = None,
    parameterized_candidates: Any | None = None,
) -> ActionIntentBatch:
    """Turn policy output into stable, auditable action intents.

    Intent IDs use the carrier's stable ID plus the tick context.  They are
    never derived from the temporary dense array position.
    """
    carriers = np.asarray(active, dtype=np.int32)
    carrier_id = stable_ids[carriers].astype(np.uint64, copy=True)
    tick_bits = np.uint64((int(tick) << 32) & 0xFFFFFFFFFFFFFFFF)
    proposer = (
        np.asarray(proposer_subject_id, dtype=np.uint64)
        if proposer_subject_id is not None
        else None
    )
    kind = np.asarray(controller_kind, dtype=np.uint8) if controller_kind is not None else None
    contributors = (
        np.asarray(contributor_subject_ids, dtype=np.uint64)
        if contributor_subject_ids is not None
        else None
    )
    contributor_kinds = (
        np.asarray(contributor_controller_kinds, dtype=np.uint8)
        if contributor_controller_kinds is not None
        else None
    )
    weights = (
        np.asarray(contribution_weights, dtype=np.float32)
        if contribution_weights is not None
        else None
    )
    heuristic = np.asarray(heuristic_control, dtype=bool) if heuristic_control is not None else None
    autonomy = np.asarray(autonomy_control, dtype=bool) if autonomy_control is not None else None
    if proposer is not None and proposer.shape != carrier_id.shape:
        raise ValueError("proposer subject ids must align with active carriers")
    if kind is not None and kind.shape != carrier_id.shape:
        raise ValueError("controller kinds must align with active carriers")
    if contributors is not None and (contributors.ndim != 2 or contributors.shape[0] != carrier_id.size):
        raise ValueError("control contributors must have one row per active carrier")
    if contributor_kinds is not None and (
        contributors is None or contributor_kinds.shape != contributors.shape
    ):
        raise ValueError("contributor controller kinds must align with contributors")
    if weights is not None and (weights.ndim != 2 or weights.shape != (carrier_id.size, contributors.shape[1] if contributors is not None else 0)):
        raise ValueError("control contribution weights must align with contributors")
    if (contributors is None) != (weights is None):
        raise ValueError("control contributors and weights must be supplied together")
    if (contributors is None) != (contributor_kinds is None):
        raise ValueError("control contributors and controller kinds must be supplied together")
    if heuristic is not None and heuristic.shape != carrier_id.shape:
        raise ValueError("heuristic control flags must align with active carriers")
    if autonomy is not None and autonomy.shape != carrier_id.shape:
        raise ValueError("autonomy control flags must align with active carriers")
    target_indices = decision.selected_partner.astype(np.int32, copy=True)
    target_entity_ids = np.zeros(carrier_id.size, dtype=np.uint64)
    valid_target_indices = (
        (target_indices >= 0) & (target_indices < stable_ids.size)
    )
    if np.any(valid_target_indices):
        target_entity_ids[valid_target_indices] = np.asarray(
            stable_ids[target_indices[valid_target_indices]], dtype=np.uint64
        )
    intent_ids = carrier_id ^ tick_bits
    batch = ActionIntentBatch(
        intent_id=intent_ids,
        carrier_index=carriers,
        carrier_id=carrier_id,
        action=decision.action.astype(np.int16, copy=True),
        target_index=target_indices,
        direction_x=decision.direction_x.astype(np.float32, copy=True),
        direction_y=decision.direction_y.astype(np.float32, copy=True),
        sampled_probability=decision.probability.astype(np.float32, copy=True),
        submit_tick=tick,
        proposer_subject_id=proposer,
        controller_kind=kind,
        contributor_subject_ids=contributors,
        contributor_controller_kinds=contributor_kinds,
        contribution_weights=weights,
        heuristic_control=heuristic,
        autonomy_control=autonomy,
        target_entity_id=(target_entity_ids if parameterized_candidates is not None else None),
        policy_intent_id=(intent_ids.copy() if parameterized_candidates is not None else None),
    )
    if parameterized_candidates is None:
        return batch
    return merge_parameterized_candidates(batch, parameterized_candidates, stable_ids=stable_ids, tick=tick)


def _mix_u64(value: int) -> int:
    """Stable, non-random 64-bit mixing for parameterized intent identity."""

    value = (int(value) + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
    value = ((value ^ (value >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
    value = ((value ^ (value >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
    return (value ^ (value >> 31)) & 0xFFFFFFFFFFFFFFFF


def _parameterized_intent_id(
    *,
    carrier_id: int,
    tick: int,
    action_id: int,
    target_entity_id: int,
    cognition_ordinal: int,
    argument_coordinates: np.ndarray,
    argument_values: np.ndarray,
) -> np.uint64:
    """Build a stable identity from neutral proposal provenance."""

    value = _mix_u64(int(carrier_id) ^ ((int(tick) & 0xFFFFFFFF) << 32))
    for component in (
        int(action_id),
        int(target_entity_id),
        int(cognition_ordinal),
    ):
        value = _mix_u64(value ^ _mix_u64(component))
    for coordinate, argument_value in zip(
        np.asarray(argument_coordinates, dtype=np.int16).tolist(),
        np.asarray(argument_values, dtype=np.float32).tolist(),
        strict=True,
    ):
        value = _mix_u64(value ^ _mix_u64(int(coordinate) & 0xFFFF))
        value_bits = int(np.asarray(np.float32(argument_value)).view(np.uint32).item())
        value = _mix_u64(value ^ _mix_u64(value_bits))
    if value == 0:
        value = 1
    return np.uint64(value)


def merge_parameterized_candidates(
    policy_intents: ActionIntentBatch,
    candidates: Any,
    *,
    stable_ids: np.ndarray,
    tick: int,
) -> ActionIntentBatch:
    """Attach graph-produced parameterization to ordinary policy intents.

    The existing sampled Action remains the arbitration authority.  A graph
    candidate is admitted only when its canonical Action agrees with that
    ordinary policy proposal; a disagreement is retained as provenance in
    ``candidate_action_id`` but is not silently promoted to an Action selector.
    This keeps the route neutral and preserves every legacy actuator/trace
    contract while allowing target and bounded arguments to reach the world
    resolver when the ordinary proposal is compatible.
    """

    normalized = candidates.normalized()
    count = int(policy_intents.intent_id.size)
    rows = np.asarray(policy_intents.carrier_index, dtype=np.int32)
    stable = np.asarray(stable_ids, dtype=np.uint64)
    if rows.shape != (count,):
        raise ValueError("policy intent carrier rows must be one-dimensional")
    candidate_rows = np.asarray(normalized.rows, dtype=np.int32)
    if np.any(candidate_rows >= stable.size):
        raise ValueError("parameterized candidate row exceeds entity capacity")
    row_to_position = {int(row): index for index, row in enumerate(rows.tolist())}
    candidate_action_ids = np.full(count, -1, dtype=np.int16)
    candidate_route = np.zeros(count, dtype=bool)
    cognition_ordinal = np.zeros(count, dtype=np.int32)
    max_args = int(np.asarray(normalized.argument_coordinates).shape[1])
    argument_coordinates = np.full((count, max_args), -1, dtype=np.int16)
    argument_values = np.zeros((count, max_args), dtype=np.float32)
    relation_slots = np.full(count, -1, dtype=np.int16)
    relation_event_ids = np.zeros(count, dtype=np.uint64)
    relation_source_ids = np.zeros(count, dtype=np.uint64)
    relation_target_ids = np.zeros(count, dtype=np.uint64)
    relation_source_subject_ids = np.zeros(count, dtype=np.uint64)
    relation_target_subject_ids = np.zeros(count, dtype=np.uint64)
    if policy_intents.target_entity_id is None:
        target_entity_ids = np.zeros(count, dtype=np.uint64)
        policy_target_indices = np.asarray(
            policy_intents.target_index, dtype=np.int32
        )
        valid_policy_targets = (
            (policy_target_indices >= 0) & (policy_target_indices < stable.size)
        )
        if np.any(valid_policy_targets):
            target_entity_ids[valid_policy_targets] = stable[
                policy_target_indices[valid_policy_targets]
            ]
    else:
        target_entity_ids = np.asarray(
            policy_intents.target_entity_id, dtype=np.uint64
        ).copy()
    target_indices = np.asarray(policy_intents.target_index, dtype=np.int32).copy()
    intent_ids = np.asarray(policy_intents.intent_id, dtype=np.uint64).copy()
    candidate_action_array = np.asarray(normalized.action_ids, dtype=np.int16)
    if np.any(candidate_action_array < 0) or np.any(candidate_action_array >= len(Action)):
        raise ValueError("parameterized candidates must map to canonical Action ids")
    candidate_targets = np.asarray(normalized.entity_reference_entity_ids, dtype=np.uint64)
    candidate_args = np.asarray(normalized.argument_coordinates, dtype=np.int16)
    candidate_values = np.asarray(normalized.argument_values, dtype=np.float32)
    candidate_ordinals = np.asarray(normalized.cognition_ordinals, dtype=np.int32)
    for candidate_index, row_value in enumerate(candidate_rows.tolist()):
        position = row_to_position.get(int(row_value))
        if position is None:
            # Candidate emissions from a stale/foreign row set are not allowed
            # to address an owner or be inferred from dense position.
            continue
        candidate_action = int(candidate_action_array[candidate_index])
        candidate_action_ids[position] = np.int16(candidate_action)
        if candidate_action != int(policy_intents.action[position]):
            continue
        target_id = int(candidate_targets[candidate_index])
        slot = int(normalized.entity_reference_slots[candidate_index])
        if slot >= 0 and target_id == 0:
            # Production routes provide stable identity for every bound slot;
            # legacy unbound fixtures remain observable but cannot be admitted.
            continue
        if slot < 0 and target_id != 0:
            continue
        candidate_route[position] = True
        cognition_ordinal[position] = int(candidate_ordinals[candidate_index])
        target_entity_ids[position] = np.uint64(target_id)
        target_indices[position] = -1
        if target_id != 0:
            matches = np.flatnonzero(stable == np.uint64(target_id)).astype(np.int32)
            if matches.size == 1:
                target_indices[position] = int(matches[0])
        argument_coordinates[position] = candidate_args[candidate_index]
        argument_values[position] = candidate_values[candidate_index]
        relation_slots[position] = np.asarray(
            normalized.relation_reference_slots, dtype=np.int16
        )[candidate_index]
        relation_event_ids[position] = np.asarray(
            normalized.relation_reference_event_ids, dtype=np.uint64
        )[candidate_index]
        relation_source_ids[position] = np.asarray(
            normalized.relation_source_entity_ids, dtype=np.uint64
        )[candidate_index]
        relation_target_ids[position] = np.asarray(
            normalized.relation_target_entity_ids, dtype=np.uint64
        )[candidate_index]
        relation_source_subject_ids[position] = np.asarray(
            normalized.relation_source_subject_ids, dtype=np.uint64
        )[candidate_index]
        relation_target_subject_ids[position] = np.asarray(
            normalized.relation_target_subject_ids, dtype=np.uint64
        )[candidate_index]
        intent_ids[position] = _parameterized_intent_id(
            carrier_id=int(policy_intents.carrier_id[position]),
            tick=int(tick),
            action_id=candidate_action,
            target_entity_id=target_id,
            cognition_ordinal=int(candidate_ordinals[candidate_index]),
            argument_coordinates=candidate_args[candidate_index],
            argument_values=candidate_values[candidate_index],
        )
    return ActionIntentBatch(
        intent_id=intent_ids,
        carrier_index=policy_intents.carrier_index.copy(),
        carrier_id=policy_intents.carrier_id.copy(),
        action=policy_intents.action.copy(),
        target_index=target_indices,
        direction_x=policy_intents.direction_x.copy(),
        direction_y=policy_intents.direction_y.copy(),
        sampled_probability=policy_intents.sampled_probability.copy(),
        submit_tick=policy_intents.submit_tick,
        proposer_subject_id=None if policy_intents.proposer_subject_id is None else policy_intents.proposer_subject_id.copy(),
        controller_kind=None if policy_intents.controller_kind is None else policy_intents.controller_kind.copy(),
        contributor_subject_ids=None if policy_intents.contributor_subject_ids is None else policy_intents.contributor_subject_ids.copy(),
        contributor_controller_kinds=None if policy_intents.contributor_controller_kinds is None else policy_intents.contributor_controller_kinds.copy(),
        contribution_weights=None if policy_intents.contribution_weights is None else policy_intents.contribution_weights.copy(),
        heuristic_control=None if policy_intents.heuristic_control is None else policy_intents.heuristic_control.copy(),
        autonomy_control=None if policy_intents.autonomy_control is None else policy_intents.autonomy_control.copy(),
        target_entity_id=target_entity_ids,
        argument_coordinates=argument_coordinates,
        argument_values=argument_values,
        cognition_ordinal=cognition_ordinal,
        candidate_action_id=candidate_action_ids,
        candidate_route=candidate_route,
        policy_intent_id=(
            np.asarray(policy_intents.policy_intent_id, dtype=np.uint64).copy()
            if policy_intents.policy_intent_id is not None
            else np.asarray(policy_intents.intent_id, dtype=np.uint64).copy()
        ),
        relation_reference_slots=relation_slots,
        relation_reference_event_ids=relation_event_ids,
        relation_source_entity_ids=relation_source_ids,
        relation_target_entity_ids=relation_target_ids,
        relation_source_subject_ids=relation_source_subject_ids,
        relation_target_subject_ids=relation_target_subject_ids,
    )


def empty_resolutions(intents: ActionIntentBatch) -> ActionResolutionBatch:
    return ActionResolutionBatch(
        intent_id=intents.intent_id.copy(),
        success=np.ones(intents.intent_id.size, dtype=bool),
        failure_reason=np.full(intents.intent_id.size, FailureReason.NONE, dtype=np.uint8),
        resource_delta=np.zeros((intents.intent_id.size, 4), dtype=np.float32),
        internal_resource_delta=np.zeros(
            (intents.intent_id.size, 4), dtype=np.float32
        ),
        energy_cost=np.zeros(intents.intent_id.size, dtype=np.float32),
    )


def action_rows(intents: ActionIntentBatch, action: Action) -> np.ndarray:
    return np.flatnonzero(intents.action == int(action)).astype(np.int32)
