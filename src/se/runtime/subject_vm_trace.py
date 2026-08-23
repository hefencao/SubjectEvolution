"""Narrow world-phase adapter for Subject VM token/objective-event records."""
from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np

from ..intents import ActionIntentBatch, ActionResolutionBatch
from ..subject_vm import (
    SubjectVMAssociationPhysicalCostBatch,
    SubjectVMObjectiveEventBatch,
)
from ..subject_vm.feedback_correspondence import (
    shuffle_subject_vm_feedback_consequence_correspondence,
    shuffle_subject_vm_feedback_correspondence,
)

if TYPE_CHECKING:
    from .sim import Simulation


@dataclass(frozen=True)
class SubjectVMObjectiveSnapshot:
    tick: int
    rows: np.ndarray
    event_ids: np.ndarray
    entity_ids: np.ndarray
    subject_ids: np.ndarray
    target_subject_ids: np.ndarray
    target_entity_ids: np.ndarray
    action_ids: np.ndarray
    sampled_probability: np.ndarray
    state: np.ndarray
    argument_coordinates: np.ndarray | None = None
    argument_values: np.ndarray | None = None
    relation_reference_slots: np.ndarray | None = None
    relation_reference_event_ids: np.ndarray | None = None
    relation_source_entity_ids: np.ndarray | None = None
    relation_target_entity_ids: np.ndarray | None = None
    relation_source_subject_ids: np.ndarray | None = None
    relation_target_subject_ids: np.ndarray | None = None


def _state(simulation: "Simulation", rows: np.ndarray) -> np.ndarray:
    ent = simulation.entities
    resource_store = getattr(ent, "resource_store", None)
    store = (
        np.zeros((rows.size, 4), dtype=np.float32)
        if resource_store is None
        else np.asarray(resource_store[rows], dtype=np.float32)
    )
    return np.column_stack(
        (
            ent.energy[rows],
            ent.integrity[rows],
            ent.fertility[rows],
            ent.x[rows],
            ent.y[rows],
            ent.vx[rows],
            ent.vy[rows],
            ent.information_store[rows],
            store,
        )
    ).astype(np.float32, copy=False)


def capture_subject_vm_objective_snapshot(
    simulation: "Simulation", intents: ActionIntentBatch
) -> SubjectVMObjectiveSnapshot | None:
    """Capture facts for token trace, evaluation, or one-step feedback ingress."""
    if not (
        simulation.subject_vm.has_pending_thought_tokens
        or simulation.subject_vm.has_active_evaluation_windows
        or simulation.subject_vm.feedback_ingress_enabled
        or simulation.subject_vm.prediction_enabled
    ):
        return None
    rows = np.asarray(intents.carrier_index, dtype=np.int32)
    targets = np.asarray(intents.target_index, dtype=np.int32)
    target_subject_ids = np.zeros(rows.size, dtype=np.uint64)
    target_entity_ids = np.zeros(rows.size, dtype=np.uint64)
    explicit_target_ids = getattr(intents, "target_entity_id", None)
    if explicit_target_ids is not None:
        explicit_target_ids = np.asarray(explicit_target_ids, dtype=np.uint64)
        if explicit_target_ids.shape != rows.shape:
            raise ValueError("intent target provenance must align with objective rows")
        target_entity_ids[:] = explicit_target_ids
    valid = (targets >= 0) & (targets < simulation.entities.alive.size)
    if np.any(valid):
        valid_rows = np.flatnonzero(valid)
        target_rows = targets[valid_rows]
        alive = simulation.entities.alive[target_rows]
        valid_rows = valid_rows[alive]
        target_rows = targets[valid_rows]
        if explicit_target_ids is None:
            target_subject_ids[valid_rows] = simulation.entities.primary_subject_id[
                target_rows
            ]
            target_entity_ids[valid_rows] = simulation.entities.entity_id[target_rows]
        else:
            matching = (
                simulation.entities.entity_id[target_rows]
                == explicit_target_ids[valid_rows]
            )
            valid_rows = valid_rows[matching]
            target_rows = target_rows[matching]
            target_subject_ids[valid_rows] = simulation.entities.primary_subject_id[
                target_rows
            ]
    relation_reference_slots = getattr(intents, "relation_reference_slots", None)
    relation_reference_event_ids = getattr(intents, "relation_reference_event_ids", None)
    relation_source_entity_ids = getattr(intents, "relation_source_entity_ids", None)
    relation_target_entity_ids = getattr(intents, "relation_target_entity_ids", None)
    relation_source_subject_ids = getattr(intents, "relation_source_subject_ids", None)
    relation_target_subject_ids = getattr(intents, "relation_target_subject_ids", None)
    relation_identity_fields = (
        relation_reference_slots,
        relation_reference_event_ids,
        relation_source_entity_ids,
        relation_target_entity_ids,
    )
    relation_subject_fields = (
        relation_source_subject_ids,
        relation_target_subject_ids,
    )
    if any(value is not None for value in relation_subject_fields) and not any(
        value is not None for value in relation_identity_fields
    ):
        raise ValueError("intent relation endpoint subjects require relation provenance")
    if any(value is not None for value in relation_identity_fields):
        if any(value is None for value in relation_identity_fields):
            raise ValueError("intent relation provenance fields must be supplied together")
        if any(value is None for value in relation_subject_fields):
            raise ValueError("intent relation endpoint subject fields must be supplied together")
        relation_reference_slots = np.asarray(relation_reference_slots, dtype=np.int16).copy()
        relation_reference_event_ids = np.asarray(
            relation_reference_event_ids, dtype=np.uint64
        ).copy()
        relation_source_entity_ids = np.asarray(
            relation_source_entity_ids, dtype=np.uint64
        ).copy()
        relation_target_entity_ids = np.asarray(
            relation_target_entity_ids, dtype=np.uint64
        ).copy()
        relation_source_subject_ids = np.asarray(
            relation_source_subject_ids, dtype=np.uint64
        ).copy()
        relation_target_subject_ids = np.asarray(
            relation_target_subject_ids, dtype=np.uint64
        ).copy()
        if any(
            value.shape != rows.shape
            for value in (
                relation_reference_slots,
                relation_reference_event_ids,
                relation_source_entity_ids,
                relation_target_entity_ids,
                relation_source_subject_ids,
                relation_target_subject_ids,
            )
        ):
            raise ValueError("intent relation provenance must align with objective rows")
        relation_selected = relation_reference_slots >= 0
        if np.any(relation_reference_slots < -1):
            raise ValueError("intent relation reference slots are invalid")
        if np.any((relation_reference_event_ids != 0) != relation_selected) or np.any(
            (relation_source_entity_ids != 0) != relation_selected
        ) or np.any((relation_target_entity_ids != 0) != relation_selected) or np.any(
            (relation_source_subject_ids != 0) != relation_selected
        ) or np.any((relation_target_subject_ids != 0) != relation_selected):
            raise ValueError("intent relation provenance is incomplete")
        if np.any(relation_selected & (relation_source_entity_ids == relation_target_entity_ids)):
            raise ValueError("intent relation endpoints must differ")
        for index in np.flatnonzero(relation_reference_slots >= 0).tolist():
            source_matches = np.flatnonzero(
                simulation.entities.alive
                & (simulation.entities.entity_id == relation_source_entity_ids[index])
            )
            target_matches = np.flatnonzero(
                simulation.entities.alive
                & (simulation.entities.entity_id == relation_target_entity_ids[index])
            )
            if (
                relation_reference_event_ids[index] == 0
                or relation_source_entity_ids[index] == relation_target_entity_ids[index]
                or source_matches.size != 1
                or target_matches.size != 1
                or relation_source_subject_ids[index]
                != simulation.entities.primary_subject_id[int(source_matches[0])]
                or relation_target_subject_ids[index]
                != simulation.entities.primary_subject_id[int(target_matches[0])]
            ):
                relation_reference_slots[index] = np.int16(-1)
                relation_reference_event_ids[index] = np.uint64(0)
                relation_source_entity_ids[index] = np.uint64(0)
                relation_target_entity_ids[index] = np.uint64(0)
                relation_source_subject_ids[index] = np.uint64(0)
                relation_target_subject_ids[index] = np.uint64(0)
                continue
            relation_source_subject_ids[index] = simulation.entities.primary_subject_id[
                int(source_matches[0])
            ]
            relation_target_subject_ids[index] = simulation.entities.primary_subject_id[
                int(target_matches[0])
            ]
            if (
                relation_source_subject_ids[index] == 0
                or relation_target_subject_ids[index] == 0
            ):
                relation_reference_slots[index] = np.int16(-1)
                relation_reference_event_ids[index] = np.uint64(0)
                relation_source_entity_ids[index] = np.uint64(0)
                relation_target_entity_ids[index] = np.uint64(0)
                relation_source_subject_ids[index] = np.uint64(0)
                relation_target_subject_ids[index] = np.uint64(0)
    return SubjectVMObjectiveSnapshot(
        tick=int(simulation.tick),
        rows=rows.copy(),
        event_ids=np.asarray(intents.intent_id, dtype=np.uint64).copy(),
        entity_ids=simulation.entities.entity_id[rows].astype(np.uint64, copy=True),
        subject_ids=simulation.entities.primary_subject_id[rows].astype(
            np.uint64, copy=True
        ),
        target_subject_ids=target_subject_ids,
        target_entity_ids=target_entity_ids,
        action_ids=np.asarray(intents.action, dtype=np.int16).copy(),
        sampled_probability=np.asarray(
            intents.sampled_probability, dtype=np.float32
        ).copy(),
        state=_state(simulation, rows).copy(),
        argument_coordinates=(
            None
            if getattr(intents, "argument_coordinates", None) is None
            else np.asarray(intents.argument_coordinates, dtype=np.int16).copy()
        ),
        argument_values=(
            None
            if getattr(intents, "argument_values", None) is None
            else np.asarray(intents.argument_values, dtype=np.float32).copy()
        ),
        relation_reference_slots=(
            None
            if relation_reference_slots is None
            else relation_reference_slots
        ),
        relation_reference_event_ids=(
            None
            if relation_reference_event_ids is None
            else relation_reference_event_ids
        ),
        relation_source_entity_ids=(
            None
            if relation_source_entity_ids is None
            else relation_source_entity_ids
        ),
        relation_target_entity_ids=(
            None
            if relation_target_entity_ids is None
            else relation_target_entity_ids
        ),
        relation_source_subject_ids=relation_source_subject_ids,
        relation_target_subject_ids=relation_target_subject_ids,
    )


def _periodic_delta(after: np.ndarray, before: np.ndarray, extent: float) -> np.ndarray:
    raw = np.asarray(after, dtype=np.float64) - np.asarray(before, dtype=np.float64)
    if extent <= 0.0:
        raise ValueError("subject_vm objective trace extent must be positive")
    return ((raw + 0.5 * extent) % extent - 0.5 * extent).astype(np.float32)


def commit_subject_vm_objective_events(
    simulation: "Simulation",
    snapshot: SubjectVMObjectiveSnapshot | None,
    resolutions: ActionResolutionBatch,
) -> SubjectVMAssociationPhysicalCostBatch | None:
    """Commit token/evaluation facts and/or overwrite one-step feedback state."""
    if snapshot is None:
        return None
    if int(snapshot.tick) != int(simulation.tick):
        raise ValueError("subject_vm objective snapshot tick mismatch")
    after = _state(simulation, snapshot.rows)
    delta = after - snapshot.state
    if simulation.cfg.world.periodic:
        delta[:, 3] = _periodic_delta(
            after[:, 3], snapshot.state[:, 3], simulation.cfg.world.width
        )
        delta[:, 4] = _periodic_delta(
            after[:, 4], snapshot.state[:, 4], simulation.cfg.world.height
        )
    objective_batch = SubjectVMObjectiveEventBatch(
        tick=int(simulation.tick),
        rows=snapshot.rows,
        event_ids=snapshot.event_ids,
        entity_ids=snapshot.entity_ids,
        subject_ids=snapshot.subject_ids,
        action_ids=snapshot.action_ids,
        target_subject_ids=snapshot.target_subject_ids,
        target_entity_ids=snapshot.target_entity_ids,
        success=np.asarray(resolutions.success, dtype=bool).copy(),
        failure_reason=np.asarray(resolutions.failure_reason, dtype=np.uint8).copy(),
        sampled_probability=snapshot.sampled_probability,
        objective_delta=np.asarray(delta, dtype=np.float32),
        resolution_resource_delta=np.asarray(resolutions.resource_delta, dtype=np.float32).copy(),
        resolution_internal_resource_delta=np.asarray(
            resolutions.internal_resource_delta, dtype=np.float32
        ).copy(),
        resolution_energy_cost=np.asarray(resolutions.energy_cost, dtype=np.float32).copy(),
        argument_coordinates=snapshot.argument_coordinates,
        argument_values=snapshot.argument_values,
        relation_reference_slots=snapshot.relation_reference_slots,
        relation_reference_event_ids=snapshot.relation_reference_event_ids,
        relation_source_entity_ids=snapshot.relation_source_entity_ids,
        relation_target_entity_ids=snapshot.relation_target_entity_ids,
        relation_source_subject_ids=snapshot.relation_source_subject_ids,
        relation_target_subject_ids=snapshot.relation_target_subject_ids,
    )
    feedback_batch = None
    if simulation.subject_vm_feedback_correspondence_ablation_enabled:
        feedback_batch, audit = shuffle_subject_vm_feedback_correspondence(
            objective_batch,
            stable_entity_ids=snapshot.entity_ids,
            seed=int(simulation.cfg.run.seed),
            tick=int(simulation.tick),
        )
        simulation.subject_vm_feedback_correspondence_eligible_rows_total += int(audit.eligible_rows)
        simulation.subject_vm_feedback_correspondence_permuted_rows_total += int(audit.permuted_rows)
        simulation.subject_vm_feedback_correspondence_fixed_points_total += int(audit.fixed_points)
    elif simulation.subject_vm_feedback_consequence_correspondence_ablation_enabled:
        feedback_batch, audit = shuffle_subject_vm_feedback_consequence_correspondence(
            objective_batch,
            stable_entity_ids=snapshot.entity_ids,
            seed=int(simulation.cfg.run.seed),
            tick=int(simulation.tick),
        )
        simulation.subject_vm_feedback_consequence_correspondence_eligible_rows_total += int(audit.eligible_rows)
        simulation.subject_vm_feedback_consequence_correspondence_permuted_rows_total += int(audit.permuted_rows)
        simulation.subject_vm_feedback_consequence_correspondence_fixed_points_total += int(audit.fixed_points)
    return simulation.subject_vm.commit_objective_events(
        objective_batch, feedback_batch=feedback_batch
    )


__all__ = [
    "SubjectVMObjectiveSnapshot",
    "capture_subject_vm_objective_snapshot",
    "commit_subject_vm_objective_events",
]
